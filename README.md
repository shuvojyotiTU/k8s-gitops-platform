# k8s-gitops-platform

A GitOps setup for Kubernetes with **Argo CD**, **Kustomize** and a security baseline. Everything that runs in the cluster
is described in this repository; Argo CD makes the cluster match it.

It runs locally on `kind` (3 nodes) and works the same on any cluster (k3s, kubeadm, AKS, EKS).

## What it shows

* **App of apps.** One `root` application creates all others from `argocd/apps/`.
* **Environments with overlays.** `apps/webapp/base` plus `overlays/dev` and `overlays/prod` (replicas, limits, autoscaling).
* **Different sync policy per environment.** Dev syncs automatically with self-heal. Prod changes only through a reviewed pull request and a manual sync.
* **Security baseline in the manifests.** Non-root, read-only filesystem, all capabilities dropped, seccomp, default-deny network policy,
  namespace Pod Security `restricted`, quotas and limit ranges.
* **Reliability.** Readiness and liveness probes, zero-unavailable rolling update, PodDisruptionBudget, HPA, topology spread.
* **CI that blocks bad changes.** Render, schema-check with `kubeconform`, and a policy check (`scripts/policy_check.py`).

## Layout

```
argocd/        root app, AppProject, one Application per app/environment
apps/webapp/   base manifests and dev/prod overlays
platform/      namespaces, quotas, default-deny network policies
bootstrap/     kind cluster config
scripts/       bootstrap.sh, validate.sh, policy_check.py
```

```mermaid
flowchart LR
  dev[Developer] -->|pull request| git[(Git: main)]
  git -->|CI: render, kubeconform, policy check| git
  argo[Argo CD] -->|watches| git
  argo -->|auto sync| devns[webapp-dev]
  argo -->|manual sync after review| prodns[webapp-prod]
```

## Run it

```bash
# needs: docker, kind, kubectl. Fork this repo first and use your fork's URL.
REPO_URL=https://github.com/shuvojyotiTU/k8s-gitops-platform.git ./scripts/bootstrap.sh
kubectl -n argocd port-forward svc/argocd-server 8080:443
```

Validate locally without a cluster (needs `kustomize`, `kubeconform`, Python with PyYAML):

```bash
./scripts/validate.sh
python3 scripts/policy_check.py
```

## Day-to-day workflow

1. Change a manifest or overlay on a branch and open a pull request.
2. CI renders every overlay, validates schemas and runs the policy check.
3. After merge, Argo CD syncs dev automatically. Check the app is healthy.
4. Promote by syncing `webapp-prod` in Argo CD (or enable auto-sync for prod if your team allows it).
5. Roll back by reverting the commit. Git history is the audit trail.

## Design decisions

* **Kustomize instead of Helm for this app.** The app is small and the differences between environments are small.
  Overlays are easier to review than templated values. Helm is a good fit for third-party charts.
* **Sync waves** make sure namespaces exist before apps.
* **No secrets in Git.** Use External Secrets, Sealed Secrets or SOPS. See `docs/secrets.md`.
* **Pinned image tags.** The policy check rejects `latest`.

## Status and limits

Manifests are rendered and schema-validated in CI (`kubeconform`), and the policy check was tested with a failing example.
I did not run the cluster in this repository's current state: the bootstrap script and the Argo CD applications are untested
against a live cluster. The `shuvojyotiTU` repository URL must be replaced with your fork (the bootstrap script does this for you).
