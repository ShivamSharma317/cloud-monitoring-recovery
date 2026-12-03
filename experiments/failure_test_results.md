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
