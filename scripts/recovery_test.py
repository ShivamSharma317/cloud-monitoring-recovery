"""Measure replacement of one local lab pod once, from delete to new Ready UID."""
import json
import time
from incident_report import kubectl


def ready_pods():
    pods = json.loads(kubectl("get", "pods", "-l", "app=health-api", "-o", "json"))["items"]
    return {p["metadata"]["uid"]: p["metadata"]["name"] for p in pods
            if not p["metadata"].get("deletionTimestamp") and
            any(c["type"] == "Ready" and c["status"] == "True" for c in p["status"].get("conditions", []))}


if __name__ == "__main__":
    before = ready_pods()
    if len(before) < 2:
        raise SystemExit("Two ready replicas required")
    start = time.monotonic()
    kubectl("delete", "pod", next(iter(before.values())), "--wait=false")
    while time.monotonic() - start < 120:
        after = ready_pods()
        if len(after) >= len(before) and after.keys() - before.keys():
            print(json.dumps({"ready_before": len(before), "ready_after": len(after),
                              "replacement_seconds": round(time.monotonic() - start, 2)}))
            break
        time.sleep(1)
    else:
        raise SystemExit("Replacement did not become ready in 120 seconds")
