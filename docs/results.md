# Results on December 3, 2026

Five Python tests passed, including HTTP log redaction. Helm rendered 136 Kubernetes objects from the pinned kube-prometheus-stack 94.4.0 chart. The project defines six alert rules and six Grafana panels.

## Live recovery validation

The [successful hosted acceptance run](https://github.com/ShivamSharma317/cloud-monitoring-recovery/actions/runs/47107904347) built the real Project 2 image, deployed Kubernetes and monitoring, and completed seven controlled actions. See the [experiment table](../experiments/failure_test_results.md), raw JSON and receiver events. One trial measured pod replacement at 3.74 seconds, missing-target alert detection at 113.01 seconds and HTTP recovery at 2.78 seconds. These are individual observations, not availability guarantees or averages.

The missing-target rule was exercised end to end through Prometheus, Alertmanager and the receiver, including resolution. The other five rules are configured and loaded; this report does not claim that all six thresholds were independently fault-tested. A separate local receiver test accepted synthetic firing and resolved events with HTTP 204.

## Local dashboard validation

A separate Ubuntu 24.04 VM ran kind 0.33.0 / Kubernetes 1.37.0 and the same monitoring stack. All six dashboard queries returned finite values through Grafana's Prometheus data source. Two API replicas were available. The final screenshot and panel sample JSON are captured on the hosted acceptance runner and identified separately from these local observations. Values fluctuate with load.

The VM uses four virtual CPUs and 5.5 GiB RAM. Concurrent build and monitoring startup caused control-plane restarts and the first Helm wait exceeded ten minutes. The pods subsequently became ready; scrape definitions, rules and dashboard were applied successfully. Hosted recovery timings above must not be presented as this VM's performance.

## Final acceptance

Three independent hosted trials passed. Median pod replacement was 2.73 seconds (range 2.52–3.74), median missing-target detection 97.15 seconds (96.90–113.01), and median HTTP recovery 2.78 seconds (2.78–2.80). All three trials recorded firing and resolved notifications; 120/120 bounded load requests succeeded.

The [final run](https://github.com/ShivamSharma317/cloud-monitoring-recovery/actions/runs/47124074336) checked every dashboard query and rejected screenshots with empty panels before capturing [Grafana](grafana.png). [Panel samples](panel-samples.json) preserve the associated measurements. The complete experiment table records methods, individual trials and ranges.

Local restoration finished with Grafana 3/3 ready and zero restarts under the optional slow-VM startup override. In-cluster checks returned HTTP 200 from both Grafana `/api/health` and the application `/health`. The override allows bounded initialization and does not change alert thresholds or the hosted experiment setup.
