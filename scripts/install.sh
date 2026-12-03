#!/usr/bin/env bash
set -euo pipefail
[[ $(kubectl config current-context) == kind-devops-lab ]]
k=(kubectl --context kind-devops-lab)
"${k[@]}" -n default rollout status deployment/health-api --timeout=90s
"${k[@]}" create namespace monitoring --dry-run=client -o yaml | "${k[@]}" apply -f -
"${k[@]}" -n monitoring create configmap receiver-code --from-file=monitoring/receiver.py --dry-run=client -o yaml | "${k[@]}" apply -f -
"${k[@]}" apply -f monitoring/receiver.yaml
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts --force-update
helm upgrade --install monitoring prometheus-community/kube-prometheus-stack --version 94.4.0 --kube-context kind-devops-lab --namespace monitoring -f monitoring/values.yaml --wait --timeout 10m
"${k[@]}" apply -f monitoring/service-monitor.yaml -f monitoring/alert-rules.yaml
"${k[@]}" -n monitoring create configmap health-api-dashboard --from-file=dashboards/infrastructure-dashboard.json --dry-run=client -o yaml | "${k[@]}" apply -f -
"${k[@]}" -n monitoring label configmap health-api-dashboard grafana_dashboard=1 --overwrite
