"""Check a loopback health URL and emit one JSON record per observation."""
import argparse
import json
from datetime import datetime, timezone
import time
from urllib.request import urlopen


def monitor(url, samples, interval, threshold):
    failures = 0
    for index in range(samples):
        try:
            with urlopen(url, timeout=3) as response:
                healthy = response.status == 200 and json.load(response).get("status") == "ok"
        except (OSError, ValueError):
            healthy = False
        failures = 0 if healthy else failures + 1
        print(json.dumps({"utc": datetime.now(timezone.utc).isoformat(),
                          "healthy": healthy, "consecutive_failures": failures}), flush=True)
        if failures >= threshold:
            return 1
        if index + 1 < samples:
            time.sleep(interval)
    return int(failures > 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000/health")
    parser.add_argument("--samples", type=int, default=3)
    parser.add_argument("--interval", type=float, default=2)
    parser.add_argument("--threshold", type=int, default=2)
    args = parser.parse_args()
    if min(args.samples, args.threshold) < 1 or args.interval < 0:
        parser.error("Provide positive counts and a nonnegative interval")
    raise SystemExit(monitor(args.url, args.samples, args.interval, args.threshold))
