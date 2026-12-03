# Verified results — 2026-12-02

Ubuntu WSL, Python 3.14.4, Docker Desktop Linux engine 29.9.1. One pytest run passed six tests and covered all 29 application statements. A separate disposable intentionally failing test returned exit code 1. The Python test client emitted an HTTPX deprecation warning.

The built image measured 205,098,129 bytes using docker image inspect. A loopback HTTP request returned {"status":"ok"} after startup, and docker exec id reported UID/GID 10001. These are local runner measurements.

kind attempted Kubernetes v1.37.0. kubeadm failed to create the administrator role binding because the local API server refused the connection on port 6443. kind cleaned its failed node. Docker storage resides on the nearly full Windows C: drive. Live Kubernetes rollout, pod replacement and rollback timings have no verified values. Hosted CI was subsequently verified below. Local delivery testing continued in a dedicated Linux VM.

## Hosted CI verification

The [initial run](https://github.com/ShivamSharma317/secure-cicd-kubernetes/actions/runs/47024210141) blocked a working image with **59 HIGH findings**. Some Debian base packages had no available fixed version. The Dockerfile was changed to a multi-stage build using separate pinned Chainguard build and runtime images. Runtime dependencies are copied without the build environment.

The [remediation run](https://github.com/ShivamSharma317/secure-cicd-kubernetes/actions/runs/47024756354) passed all stages in **53 seconds** (job start to completion). Its archived Trivy JSON contained **zero HIGH or CRITICAL findings** on the scanned image. Results depend on the image and database date. An [isolated intentional failure](https://github.com/ShivamSharma317/secure-cicd-kubernetes/actions/runs/47024493569) also stopped the workflow at pytest. The temporary branch was removed after collecting evidence.
