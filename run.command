#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
python check.py
echo '$ whoami'
whoami
echo '$ date'
date
echo "ID 2026201139 | Mirzə İmanov | M656a"
