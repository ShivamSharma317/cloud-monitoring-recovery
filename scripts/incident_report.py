"""Collect bounded diagnostic fields for the local health-api deployment."""
import json
import re
import subprocess
from datetime import datetime, timezone

CONTEXT = "kind-devops-lab"


def kubectl(*args, namespace="default"):
    context = subprocess.check_output(["kubectl", "config", "current-context"], text=True, timeout=10).strip()
    if context != CONTEXT:
        raise RuntimeError("Select the kind-devops-lab context first")
    return subprocess.check_output(["kubectl", "--context", CONTEXT, "-n", namespace, *args], text=True, timeout=30)


def summarize_logs(text):
    """Keep HTTP outcome counts only; omit URLs, client addresses and free text."""
    counts = {}
    for line in text.splitlines()[-20:]:
        match = re.search(r' HTTP/[0-9.]+" ([1-5][0-9]{2})(?: |$)', line)
        if match:
            status = match.group(1)
            counts[status] = counts.get(status, 0) + 1
    return {"sampled_lines": len(text.splitlines()[-20:]), "http_status_counts": counts}


def collect():
    dep = json.loads(kubectl("get", "deployment/health-api", "-o", "json"))
    pods = json.loads(kubectl("get", "pods", "-l", "app=health-api", "-o", "json"))["items"]
    events = json.loads(kubectl("get", "events", "-o", "json"))["items"]
    # Export bounded counts and reasons. Application log lines can contain request data.
    summaries = []
    for pod in pods:
        name = pod["metadata"]["name"]
        try:
            logs = summarize_logs(kubectl("logs", name, "--tail=20"))
        except subprocess.CalledProcessError:
            logs = None
        summaries.append({"name": name, "phase": pod["status"]["phase"], "log_summary": logs})
    relevant = [e for e in events if e["involvedObject"]["name"].startswith("health-api")]
    return {"utc": datetime.now(timezone.utc).isoformat(), "desired": dep["spec"]["replicas"],
            "available": dep["status"].get("availableReplicas", 0), "pods": summaries,
            "recent_reasons": [e.get("reason") for e in relevant[-10:]]}


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
