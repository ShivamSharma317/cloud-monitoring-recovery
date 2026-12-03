#!/usr/bin/env bash
set -euo pipefail
tag=${1:?Supply the local image tag}
[[ $tag =~ ^[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,127}$ && $tag != latest ]]
context=kind-devops-lab
[[ $(kubectl config current-context) == "$context" ]]
k=(kubectl --context "$context" -n default)
work=$(mktemp -d)
forward_pid=
cleanup() {
  if [[ -n $forward_pid ]]; then kill "$forward_pid" 2>/dev/null || true; fi
  rm -f "$work"/{deployment.yaml,service.yaml,configmap.yaml,kustomization.yaml,forward.log}
  rmdir "$work"
}
trap cleanup EXIT
previous=
if "${k[@]}" get deploy health-api >/dev/null 2>&1 && "${k[@]}" rollout status deployment/health-api --timeout=5s; then
  previous=$("${k[@]}" get deploy health-api -o jsonpath='{.spec.template.spec.containers[0].image}')
fi
kind load docker-image "health-api:$tag" --name devops-lab
cp kubernetes/*.yaml "$work/"
cat > "$work/kustomization.yaml" <<EOF
resources: [deployment.yaml, service.yaml, configmap.yaml]
images:
  - name: health-api
    newTag: "$tag"
EOF
"${k[@]}" apply -k "$work"
if ! "${k[@]}" rollout status deployment/health-api --timeout=120s; then
  if [[ -n $previous ]]; then
    "${k[@]}" set image deployment/health-api "health-api=$previous"
    "${k[@]}" rollout status deployment/health-api --timeout=120s
  fi
  exit 1
fi
"${k[@]}" port-forward service/health-api :8000 >"$work/forward.log" 2>&1 &
forward_pid=$!
for attempt in {1..30}; do
  port=$(sed -nE 's/^Forwarding from 127\.0\.0\.1:([0-9]+).*/\1/p' "$work/forward.log" | head -1)
  if [[ -n $port ]] && curl --max-time 2 -fsS "http://127.0.0.1:$port/health"; then exit 0; fi
  sleep 1
done
exit 1
