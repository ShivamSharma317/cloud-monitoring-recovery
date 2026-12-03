# Failure experiment evidence

The experiment runner measures pod replacement, scale-up, invalid-image detection and rollback, selector mismatch, zero-replica alerting, restoration and bounded HTTP load. It restores the image, replica count and selector in finally blocks. Start with two ready endpoints, a healthy Prometheus target, and a Prometheus loopback port-forward at port 19090.

Live Kubernetes trial count: 0. The cluster bootstrap failed before the app was scheduled. No Kubernetes timing or availability result is claimed.
