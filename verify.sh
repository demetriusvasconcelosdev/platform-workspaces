#!/usr/bin/env bash
set -euo pipefail
fn=crossplane/function.yaml
if [[ $# -gt 0 ]]; then fn="$1"; fi
for request in examples/*.yaml; do
  crossplane render -x "$request" crossplane/composition.yaml "$fn" | python verify.py | kubeconform -strict -summary
done
