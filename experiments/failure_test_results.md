# Controlled failure experiments

On December 3, 2026 a single hosted kind trial deployed the real API, installed the monitoring stack and verified HTTP 200 before introducing faults. The runner restored the image, replica count and selector. [Successful workflow](https://github.com/ShivamSharma317/cloud-monitoring-recovery/actions/runs/47107904347) · [Raw measurements](hosted-trial.json) · [Receiver events](receiver-events.txt)

| Experiment | Observation |
|---|---|
| Delete one ready pod | Two ready replicas before and after. Replacement ready in 3.74 s. |
| Scale from two replicas to three | Three ready endpoints in 2.35 s. Original count restored. |
| Roll out a missing image | Pull failure detected in 2.49 s. Restoring the previous image and verifying desired replica state took 0.46 s. |
| Break the service selector | Zero ready endpoints detected in 0.11 s. Original selector restored. |
| Scale to zero | In-cluster HTTP probe failed. The missing-target alert was observed firing after 113.01 s. |
| Restore two replicas | Endpoints recovered in 2.53 s and HTTP 200 in 2.78 s. The alert cleared 14.82 s after restore began. The receiver logged firing and resolved. |
| Send bounded load | All 40 HTTP requests succeeded. |

These durations describe one trial and include observation overhead. The selector timing starts after the patch returns. The script encodes a connection failure as zero in the evidence file; zero is not an HTTP response code.

## Independent repeat

A [second successful hosted run](https://github.com/ShivamSharma317/cloud-monitoring-recovery/actions/runs/47122584017) repeated the experiment on a fresh cluster. Pod replacement took 2.73 s, missing-target detection 97.15 s and HTTP recovery 2.78 s. All 40 load requests succeeded. [Raw second trial](hosted-trial-2.json) and [receiver events](receiver-events-2.txt) are retained separately; the table above describes the first trial.

## Three-trial summary

The [third successful run](https://github.com/ShivamSharma317/cloud-monitoring-recovery/actions/runs/47124074336) also verified populated Grafana panels and captured the [actual dashboard](../docs/grafana.png). [Third trial](hosted-trial-3.json) · [Receiver events](receiver-events-3.txt)

| Observation | Median, n=3 | Range |
|---|---:|---:|
| Deleted pod replacement ready | 2.73 s | 2.52–3.74 s |
| Scale to three replicas | 2.35 s | 2.28–2.37 s |
| Failed image detected | 2.49 s | 2.39–2.72 s |
| Restore previous image | 0.46 s | 0.43–0.48 s |
| Broken selector detected | 0.11 s | 0.09–0.12 s |
| Missing-target alert firing | 97.15 s | 96.90–113.01 s |
| Endpoints restored | 2.53 s | 2.52–2.54 s |
| HTTP recovered after restore | 2.78 s | 2.78–2.80 s |
| Alert cleared after restore | 14.82 s | 14.82–14.84 s |

Each trial ran on a fresh hosted kind cluster. All 120 bounded load requests succeeded across the three trials. The rapid failed-image restoration reused still-healthy replicas; it is different from the explicit revision rollback measured by Project 2 on the local VM. These small samples characterize the lab only.
