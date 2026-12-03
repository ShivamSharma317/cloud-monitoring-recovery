# Health API incident runbook

1. Confirm `kubectl config current-context` returns `kind-devops-lab`. Use the default namespace for the app and monitoring for the observability stack.
2. Run `python3 scripts/incident_report.py`. Compare desired and available replicas, pod phases and event reasons. Use `kubectl --context kind-devops-lab describe pod POD` for the event timeline. Inspect bounded logs locally before sharing anything.
3. If pods are healthy but the service has no ready endpoints, compare the Service selector with the pod labels. Restore the version-controlled Service manifest. If an updated pod cannot pull its image, restore the known-good local image and wait for rollout.
4. In Prometheus, query `up{service="health-api"}` and inspect the six portfolio rules. A missing target differs from a discovered target whose scrape fails. Check the ClusterIP receiver with `kubectl -n monitoring logs deploy/incident-receiver --tail=30`.
5. Restore the original replica count and verify HTTP 200, ready endpoints, targets UP and alert resolution. A pod replacement can leave the service available throughout.
6. Run experiments only while the local lab is disposable and idle. Start a loopback port-forward from the monitoring Prometheus service to 19090, verify it returns the app metric, then run `python3 scripts/experiments.py --run-local-lab`. Capture stdout for a completed trial. Report detection time separately from recovery time.
