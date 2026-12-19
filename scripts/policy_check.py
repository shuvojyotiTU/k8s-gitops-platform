#!/usr/bin/env python3
"""Fails when a rendered workload breaks the baseline rules this platform requires.

Rules (per container): resource requests and limits, no privilege escalation, read-only root filesystem,
drop ALL capabilities, no :latest image tag. Per pod: runAsNonRoot.
Usage: python3 scripts/policy_check.py            (renders all overlays itself)
       kustomize build <dir> | python3 scripts/policy_check.py --stdin
"""
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
WORKLOADS = {"Deployment", "StatefulSet", "DaemonSet"}


def check_workload(doc):
    problems = []
    name = f"{doc['kind']}/{doc['metadata']['name']}"
    pod = doc["spec"]["template"]["spec"]
    if not pod.get("securityContext", {}).get("runAsNonRoot"):
        problems.append(f"{name}: pod must set securityContext.runAsNonRoot=true")
    for c in pod.get("containers", []):
        cname = f"{name}/{c['name']}"
        image = c.get("image", "")
        if ":" not in image.rsplit("/", 1)[-1] or image.endswith(":latest"):
            problems.append(f"{cname}: image must have a pinned tag (not latest)")
        res = c.get("resources", {})
        for section in ("requests", "limits"):
            for key in ("cpu", "memory"):
                if key not in res.get(section, {}):
                    problems.append(f"{cname}: missing resources.{section}.{key}")
        sc = c.get("securityContext", {})
        if sc.get("allowPrivilegeEscalation") is not False:
            problems.append(f"{cname}: allowPrivilegeEscalation must be false")
        if sc.get("readOnlyRootFilesystem") is not True:
            problems.append(f"{cname}: readOnlyRootFilesystem must be true")
        if "ALL" not in sc.get("capabilities", {}).get("drop", []):
            problems.append(f"{cname}: must drop ALL capabilities")
    return problems


def check_documents(text):
    problems = []
    for doc in yaml.safe_load_all(text):
        if doc and doc.get("kind") in WORKLOADS:
            problems += check_workload(doc)
    return problems


def main():
    if "--stdin" in sys.argv:
        problems = check_documents(sys.stdin.read())
    else:
        problems = []
        for overlay in sorted((ROOT / "apps").glob("*/overlays/*")):
            out = subprocess.run(["kustomize", "build", str(overlay)], check=True, capture_output=True, text=True)
            problems += [f"[{overlay.name}] {p}" for p in check_documents(out.stdout)]
    if "--stdin" not in sys.argv and not list((ROOT / "apps").glob("*/overlays/*")):
        problems.append("no overlays found, nothing was checked")
    for p in problems:
        print("FAIL", p)
    print("policy check:", "FAILED" if problems else "ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
