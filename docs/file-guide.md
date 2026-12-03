# File guide

| File or directory | Purpose |
|---|---|
| `monitoring/values.yaml` | Configures the pinned Helm chart, six-hour metric retention and local alert routing. |
| `monitoring/service-monitor.yaml` | Tells Prometheus which labeled Service and named port expose application metrics. |
| `monitoring/alert-rules.yaml` | Defines six conditions, severity labels and delays before alerts fire. |
| `monitoring/receiver.yaml` | Runs the local notification receiver and exposes it only inside the cluster. |
| `monitoring/receiver.py` | Accepts notifications and records only alert names and states. |
| `dashboards/infrastructure-dashboard.json` | Defines six Grafana panels and their PromQL queries. |
| `scripts/install.sh` | Checks the cluster context, installs Helm resources and applies the project-specific resources. |
| `scripts/health_monitor.py` | Samples HTTP health with timeouts and a consecutive-failure threshold. |
| `scripts/incident_report.py` | Collects bounded, sanitized read-only Kubernetes diagnostic evidence. |
| `scripts/recovery_test.py` | Measures replacement of a deliberately deleted lab pod. |
| `scripts/experiments.py` | Runs opt-in failure scenarios, measures observations and restores original configuration. |
| `tests/` | Exercises diagnostic behavior with mocked HTTP and subprocess calls. |
| `experiments/` | Preserves trial measurements and actual firing/resolved receiver events. |

Helm packages the monitoring components. A ServiceMonitor and PrometheusRule are custom Kubernetes resource types installed by the Prometheus Operator. Labels connect these objects to the correct Prometheus instance. A missing label can leave valid YAML undiscovered, so verify live targets after applying configuration.

PromQL `rate` needs multiple samples and a time window. Immediately after new pods start, a graph can briefly show no data even when the API is healthy. Wait for scrapes and check the target before treating a blank panel as an outage. CPU and memory panels divide usage by configured limits; latency is a histogram estimate, not the slowest individual request.
