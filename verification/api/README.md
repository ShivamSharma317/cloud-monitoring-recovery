# Secure CI/CD for a Kubernetes health API

A FastAPI service exposes health, readiness and Prometheus metrics. GitHub Actions tests and scans each change. A trusted local Jenkins agent can build an immutable deployment tag, enforce the same vulnerability gate and roll the application out to kind.

```mermaid
flowchart LR
  G[Git commit] --> CI[GitHub Actions tests and Trivy]
  G --> J[Jenkins on a trusted local agent]
  J --> T[pytest and Docker build]
  T --> S[Trivy severity gate]
  S --> K[kind cluster]
  K --> H[HTTP smoke test]
```

The test suite covered all 29 application statements. Hosted CI rejected the initial image, then passed the remediated image with zero HIGH or CRITICAL findings in the recorded scan. [CI evidence and results](docs/results.md)

## Run the application

In Ubuntu with Python 3.14 and Docker Desktop WSL integration:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest --cov=app
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

GET /health and /ready both return an OK status. The application has no downstream dependency. /docs provides the interactive API. /metrics exports request counts by route template, method and status, and a latency histogram by route. One worker owns the in-memory counters. Stop the foreground server with Ctrl+C.

## Build, scan and deploy

```bash
docker build -t health-api:1.0 .
mkdir -p reports
trivy image --severity HIGH,CRITICAL --exit-code 1 --format json --output reports/trivy.json health-api:1.0
```

Inspect the scan exit status before deployment. Review affected packages, fix versions and upstream base-image updates if the gate fails. The Ubuntu command-line tools for this lab include kind 0.33.0, kubectl 1.37.2 and Trivy 0.76.2. The Dockerfile pins separate Chainguard build and runtime images by digest. Only application dependencies and source are copied into the runtime. No AWS credentials are involved.

With a passing scan, enough free space on the physical Docker disk, and the trusted local cluster:

```bash
kind create cluster --name devops-lab --wait 120s
kubectl config current-context
kubectl --context kind-devops-lab create secret generic health-api-demo --from-literal=demo=local-example --dry-run=client -o yaml | kubectl --context kind-devops-lab apply -f -
bash scripts/deploy.sh 1.0
kubectl --context kind-devops-lab get pods,svc,deploy
```

The ConfigMap supplies a public service name. The optional Secret illustrates environment injection. The Deployment requests two pods, sets CPU and memory bounds and checks the ready and health endpoints. Each container runs as UID 10001, drops capabilities and has a read-only root filesystem. The ClusterIP Service selects the pods and exposes its named HTTP port to other cluster workloads. The deployment script checks the context, loads the requested image, applies the manifests with the chosen tag, waits for rollout and probes via a temporary loopback port-forward.

## CI, Jenkins and recovery

The workflow uses read-only repository permissions and archives JUnit and scan reports. For Jenkins, run an authenticated local controller bound to 127.0.0.1. Use a dedicated trusted agent labeled `portfolio-local` with these tools on PATH and a kubeconfig scoped to the lab. Create a Pipeline from SCM using the Jenkinsfile and a trusted branch. Run manually first. Its image tag includes commit and build number. Docker access is privileged. Untrusted pull requests belong on isolated CI runners.

Use `kubectl --context kind-devops-lab rollout history deployment/health-api` to inspect revisions. If a rollout fails and a healthy predecessor was recorded, the script restores its image and reports the failed build. Once both projects finish, remove only the dedicated local kind cluster after saving evidence. See [verified results](docs/results.md) and [progress](PROGRESS.md).
