#!/usr/bin/env bash
# Creates a local kind cluster, installs Argo CD and applies the root application.
# Usage: REPO_URL=https://github.com/<you>/k8s-gitops-platform.git ./scripts/bootstrap.sh
set -euo pipefail

: "${REPO_URL:?Set REPO_URL to your fork of this repository}"
ARGOCD_VERSION="${ARGOCD_VERSION:-v2.13.2}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

for tool in kind kubectl; do
  command -v "$tool" >/dev/null || { echo "missing: $tool" >&2; exit 1; }
done

kind get clusters | grep -qx gitops || kind create cluster --name gitops --config "$ROOT/bootstrap/kind-config.yaml"

kubectl create namespace argocd --dry-run=client -o yaml | kubectl apply -f -
kubectl apply -n argocd --server-side -f "https://raw.githubusercontent.com/argoproj/argo-cd/${ARGOCD_VERSION}/manifests/install.yaml"
kubectl -n argocd rollout status deploy/argocd-server --timeout=300s

# Point the manifests at your repository, then bootstrap.
sed "s#https://github.com/shuvojyotiTU/k8s-gitops-platform.git#${REPO_URL}#g" "$ROOT/argocd/projects/platform.yaml" | kubectl apply -f -
sed "s#https://github.com/shuvojyotiTU/k8s-gitops-platform.git#${REPO_URL}#g" "$ROOT/argocd/root.yaml" | kubectl apply -f -

echo "Initial admin password:"
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d; echo
echo "UI: kubectl -n argocd port-forward svc/argocd-server 8080:443"
