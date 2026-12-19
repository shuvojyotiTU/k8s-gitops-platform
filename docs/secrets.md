# Secrets in a GitOps setup

Never commit plain Kubernetes `Secret` objects. Three common options:

| Option | How it works | Good for |
|---|---|---|
| External Secrets Operator | A `ExternalSecret` in Git points to Key Vault / Vault / AWS Secrets Manager. The operator creates the `Secret`. | Teams with a central secret store |
| Sealed Secrets | You encrypt a secret with the cluster's public key. The encrypted file is safe in Git. | Small teams, no external store |
| SOPS + age | Files are encrypted in Git. A controller or CI step decrypts. | Simple, works offline |

Rules that apply to all of them: rotate on a schedule, scope secrets per namespace, and never print them in CI logs.
