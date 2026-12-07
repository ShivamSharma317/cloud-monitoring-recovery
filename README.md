# Health API monitoring and recovery

The Prometheus Operator discovers the Project 2 Service through a ServiceMonitor. Prometheus evaluates six alert rules and Grafana displays six panels. Alertmanager sends firing and resolved notifications to a cluster-local receiver that records only alert name and state.

```mermaid
flowchart LR
  API[Two health-api replicas] -->|HTTP metrics| P[Prometheus]
  K[Kubernetes state and resource metrics] --> P
  P --> G[Grafana dashboard]
  P --> A[Alertmanager]
  A --> R[Local incident receiver]
```

## Setup

Prerequisites: Ubuntu Linux or WSL, Python 3, Docker, kind, kubectl and Helm. The tested toolchain used kind 0.33.0, kubectl 1.37.2 and Helm 4.3.2. Complete the [Project 2 deployment](https://github.com/ShivamSharma317/secure-cicd-kubernetes#build-scan-and-deploy) first. Use the trusted `kind-devops-lab` context with the Project 2 application already running. The receiver reuses the loaded `health-api:1.0` image. From Ubuntu in this repository:

```bash
bash scripts/install.sh
kubectl --context kind-devops-lab -n monitoring get pods,svc
kubectl --context kind-devops-lab -n monitoring port-forward svc/monitoring-grafana 3000:80
```

The installer pins kube-prometheus-stack 94.4.0, provisions the receiver code as a ConfigMap, applies the scrape and alert definitions, and imports the dashboard through Grafana's dashboard sidecar. Retention is six hours. The receiver is a ClusterIP service. Obtain Grafana's generated credentials privately from the local Kubernetes Secret. Stop a foreground port-forward with Ctrl+C.

## Interpret the dashboard

The CPU and memory panels divide usage by the app's configured limits. Available and desired replicas are separate series. The API supplies request rate, the fraction of requests returning a 5xx status, and a histogram-based 95th percentile latency. Open the dashboard titled **Health API infrastructure**. The Kubernetes signals require a live cluster and labeled metrics.

## Verify and exercise

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
python scripts/incident_report.py
kubectl --context kind-devops-lab -n default port-forward svc/health-api 8000:8000
```

In a second terminal, run `python3 scripts/health_monitor.py` for timestamped observations. The reporter checks the context before every kubectl call, limits log collection, and exports event reasons and bounded HTTP status counts. The health monitor exits with an error when consecutive failures reach its threshold or its final sample is unhealthy.

Use the [incident runbook](docs/incident-runbook.md) for controlled experiments. Kubernetes replaces pods. The Python scripts observe, diagnose and time the lab. For cleanup, review the monitoring resources and Helm release, uninstall the release and remove only project-owned objects after evidence is saved. Inspect retained storage and CRDs. Delete the shared kind cluster only when both projects are finished. See [results](docs/results.md) and [experiment status](experiments/failure_test_results.md).

## Measured recovery

Across three verified kind trials, median deleted-pod replacement was **2.73 s** (2.52–3.74 s), and median HTTP recovery was **2.78 s** (2.78–2.80 s) after restoring replicas from zero. The receiver recorded both firing and resolved notifications. [Experiment timings and raw records](experiments/failure_test_results.md)

## Reproduce the acceptance experiment

Use a disposable `kind-devops-lab` cluster with the API and this stack installed. The experiment deliberately interrupts this lab's API and restores its original replica count, image and selector.

```bash
kubectl --context kind-devops-lab -n monitoring port-forward svc/monitoring-kube-prometheus-prometheus 19090:9090
# In another terminal, from this repository:
python3 scripts/experiments.py --run-local-lab > trial.json
kubectl --context kind-devops-lab -n monitoring logs deploy/incident-receiver --tail=80
```

The hosted evidence was produced on the `verification/integrated-lab` branch, which contains the acceptance workflow and a snapshot of the tested API. It avoids requiring cross-repository credentials for the private repositories. That snapshot is test input; ongoing application development belongs in Project 2.

![Six panels backed by live Prometheus data](docs/grafana.png)

See the [file guide](docs/file-guide.md) for each configuration file and diagnostic script.

## Slow nested VM

If Grafana's first database initialization exceeds its normal health-check window, use the optional local override after the standard installation:

```bash
helm upgrade monitoring prometheus-community/kube-prometheus-stack --version 94.4.0 --kube-context kind-devops-lab --namespace monitoring -f monitoring/values.yaml -f monitoring/values-slow-vm.yaml --wait --timeout 15m
```

This allows up to ten minutes for startup before liveness checking begins and avoids running two Grafana replicas during an update. Grafana can be briefly unavailable during that update. It does not change application alert thresholds or the hosted experiment configuration. The nested VM is substantially slower than the hosted runner; allow initialization to finish before opening the dashboard.
