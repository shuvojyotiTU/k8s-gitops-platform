#!/usr/bin/env bash
# Renders every kustomization and validates the result against the Kubernetes schemas.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
K8S_VERSION="${K8S_VERSION:-1.31.0}"

fail=0
for dir in "$ROOT"/apps/webapp/overlays/* "$ROOT"/platform/namespaces; do
  echo "== $dir"
  kustomize build "$dir" | kubeconform -strict -summary -kubernetes-version "$K8S_VERSION" - || fail=1
done

echo "== argocd (CRDs: schema not available offline, only YAML syntax is checked)"
for f in "$ROOT"/argocd/*.yaml "$ROOT"/argocd/*/*.yaml; do
  python3 -c "import sys, yaml; list(yaml.safe_load_all(open(sys.argv[1])))" "$f" || fail=1
done
exit $fail
