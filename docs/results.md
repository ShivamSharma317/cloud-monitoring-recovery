# Results on 2026-12-02

Five Python tests passed, including a redaction check for HTTP log samples. Helm rendered 136 Kubernetes objects from kube-prometheus-stack 94.4.0 with the project values. Six dashboard panels and six alert rules are defined. A loopback-only receiver test returned HTTP 204 for a synthetic firing event and a synthetic resolved event. This tested the receiver's HTTP and log behavior. Kubernetes-backed scrape, panel and recovery measurements are pending.

December 3 follow-up: the hosted Kubernetes acceptance run deployed the application and monitoring stack and completed the failure suite. The receiver recorded firing and resolved events. See [the experiment table](../experiments/failure_test_results.md) for all measured outcomes.
