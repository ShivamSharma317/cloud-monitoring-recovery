"""Collect bounded diagnostic fields for the local health-api deployment."""
import json
import subprocess
from datetime import datetime, timezone

CONTEXT = "kind-devops-lab"


def kubectl(*args, namespace="default"):
    context = subprocess.check_output(["kubectl", "config", "current-context"], text=True, timeout=10).strip()
    if context != CONTEXT:
        raise RuntimeError("Select the kind-devops-lab context first")
    return subprocess.check_output(["kubectl", "--context", CONTEXT, "-n", namespace, *args], text=True, timeout=30)


def collect():
    dep = json.loads(kubectl("get", "deployment/health-api", "-o", "json"))
    pods = json.loads(kubectl("get", "pods", "-l", "app=health-api", "-o", "json"))["items"]
    events = json.loads(kubectl("get", "events", "-o", "json"))["items"]
    # Export bounded counts and reasons. Application log lines can contain request data.
    summaries = []
    for pod in pods:
        name = pod["metadata"]["name"]
        try:
            log_count = len(kubectl("logs", name, "--tail=20").splitlines())
        except subprocess.CalledProcessError:
            log_count = None
        summaries.append({"name": name, "phase": pod["status"]["phase"], "sampled_log_lines": log_count})
    relevant = [e for e in events if e["involvedObject"]["name"].startswith("health-api")]
    return {"utc": datetime.now(timezone.utc).isoformat(), "desired": dep["spec"]["replicas"],
            "available": dep["status"].get("availableReplicas", 0), "pods": summaries,
            "recent_reasons": [e.get("reason") for e in relevant[-10:]]}


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
