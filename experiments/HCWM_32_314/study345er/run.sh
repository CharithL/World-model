#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
sha256sum -c sources.sha256
python3 -u test_audit.py
python3 -u audit.py "$1"
(cd "$1" && sha256sum -c manifest.sha256)
