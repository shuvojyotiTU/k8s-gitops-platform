# Troubleshooting

| Symptom | Check | Fix |
|---|---|---|
| Application `OutOfSync` | `argocd app diff webapp-dev` | Commit the intended change or sync |
| Application `Degraded` | `kubectl -n webapp-dev describe pod`, events | Probe failing, image not found, quota exceeded |
| Pod `CreateContainerConfigError` | Missing ConfigMap/Secret key | Check names after kustomize name changes |
| Pod rejected by admission | Pod Security `restricted` message | Add `runAsNonRoot`, drop capabilities, set seccomp |
| `exceeded quota` | `kubectl describe resourcequota -n webapp-dev` | Lower requests or raise the quota in `platform/namespaces` |
| Traffic blocked | `kubectl get networkpolicy -n webapp-dev` | Add an allow rule; default is deny |
| Change reverted by itself | `selfHeal` is on | The change was made with kubectl, not Git. Make it in Git |
| HPA shows `<unknown>` | metrics-server missing | Install metrics-server (on kind use `--kubelet-insecure-tls`) |
