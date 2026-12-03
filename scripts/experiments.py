"""Run opt-in, bounded experiments on the health-api Deployment in kind-devops-lab."""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from incident_report import kubectl


def wait_for(probe, timeout):
    start = time.monotonic()
    while time.monotonic() - start < timeout:
        if probe():
            return round(time.monotonic() - start, 2)
        time.sleep(2)
    raise TimeoutError("Observation deadline exceeded")


def query(expr):
    url = "http://127.0.0.1:19090/api/v1/query?" + urlencode({"query": expr})
    with urlopen(url, timeout=5) as reply:
        return json.load(reply)["data"]["result"]


def endpoints():
    slices = json.loads(kubectl("get", "endpointslices", "-l", "kubernetes.io/service-name=health-api", "-o", "json"))
    return sum(e.get("conditions", {}).get("ready") is True
               for item in slices["items"] for e in (item.get("endpoints") or []))


def service_http():
    probe = (
        "from urllib.request import urlopen\n"
        "try:\n print(urlopen('http://health-api.default.svc:8000/health',timeout=2).status)\n"
        "except OSError:\n print(0)"
    )
    return int(kubectl("exec", "deploy/incident-receiver", "--", "/usr/bin/python", "-c",
                       probe, namespace="monitoring").strip())


def patch_selector(selector):
    kubectl("patch", "svc/health-api", "--type=json", "-p", json.dumps([
        {"op": "replace", "path": "/spec/selector", "value": selector}]))


def scale(n):
    kubectl("scale", "deployment/health-api", f"--replicas={n}")


def run():
    deployment = json.loads(kubectl("get", "deployment/health-api", "-o", "json"))
    count = deployment["spec"]["replicas"]
    if count < 2 or endpoints() < 2:
        raise RuntimeError("Two healthy service endpoints are required")
    image = deployment["spec"]["template"]["spec"]["containers"][0]["image"]
    selector = json.loads(kubectl("get", "svc/health-api", "-o", "json"))["spec"]["selector"]
    if not query('up{service="health-api"} == 1'):
        raise RuntimeError("Prometheus must report a healthy app target")
    results = {"baseline_http": service_http()}
    if results["baseline_http"] != 200:
        raise RuntimeError("Baseline HTTP probe failed")
    replacement = subprocess.check_output([sys.executable, str(Path(__file__).with_name("recovery_test.py"))], text=True, timeout=150)
    results["replacement"] = json.loads(replacement)
    try:
        scale(count + 1)
        results["scale_up_seconds"] = wait_for(lambda: endpoints() == count + 1, 120)
    finally:
        scale(count)
        wait_for(lambda: endpoints() == count, 120)
    try:
        start = time.monotonic()
        kubectl("set", "image", "deployment/health-api", "health-api=health-api:missing-portfolio-test")
        def failed_pull():
            pods = json.loads(kubectl("get", "pods", "-l", "app=health-api", "-o", "json"))
            return any(c.get("state", {}).get("waiting", {}).get("reason") in {"ErrImagePull", "ImagePullBackOff"}
                       for p in pods["items"] for c in p["status"].get("containerStatuses", []))
        wait_for(failed_pull, 120)
        results["failed_image_detected_seconds"] = round(time.monotonic() - start, 2)
    finally:
        start = time.monotonic()
        kubectl("set", "image", "deployment/health-api", "health-api=" + image)
        wait_for(lambda: json.loads(kubectl("get", "deployment/health-api", "-o", "json"))["status"].get("updatedReplicas") == count and endpoints() == count, 120)
        results["rollback_seconds"] = round(time.monotonic() - start, 2)
    try:
        patch_selector({"app": "portfolio-no-match"})
        results["selector_failure_seconds"] = wait_for(lambda: endpoints() == 0, 60)
    finally:
        patch_selector(selector)
        wait_for(lambda: endpoints() == count, 60)
    alert = 'ALERTS{alertname="HealthApiNoTargets",alertstate="firing"}'
    try:
        start = time.monotonic()
        scale(0)
        wait_for(lambda: endpoints() == 0, 60)
        results["outage_http"] = service_http()
        if results["outage_http"] == 200:
            raise RuntimeError("Outage probe unexpectedly succeeded")
        wait_for(lambda: bool(query(alert)), 480)
        results["alert_detection_seconds"] = round(time.monotonic() - start, 2)
    finally:
        start = time.monotonic()
        scale(count)
        wait_for(lambda: endpoints() == count, 120)
        results["endpoints_restored_seconds"] = round(time.monotonic() - start, 2)
        wait_for(lambda: service_http() == 200, 60)
        results["http_recovery_seconds"] = round(time.monotonic() - start, 2)
    wait_for(lambda: not query(alert), 180)
    results["alert_resolved_seconds_since_restore"] = round(time.monotonic() - start, 2)
    # Start a new port-forward after outage; the previous backing pod was removed.
    with subprocess.Popen(["kubectl", "--context", "kind-devops-lab", "-n", "default", "port-forward",
                           "svc/health-api", "18082:8000"], stdout=subprocess.DEVNULL) as forward:
        try:
            def healthy():
                if forward.poll() is not None:
                    raise RuntimeError("Lab port-forward failed")
                try:
                    with urlopen("http://127.0.0.1:18082/health", timeout=2) as r:
                        return r.status == 200
                except OSError:
                    return False
            wait_for(healthy, 20)
            results["successful_load_requests"] = sum(healthy() for _ in range(40))
            if results["successful_load_requests"] != 40:
                raise RuntimeError("Controlled load included unsuccessful requests")
        finally:
            forward.terminate()
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-local-lab", action="store_true", required=True)
    parser.parse_args()
    print(json.dumps(run(), indent=2))
