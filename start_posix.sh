#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/generate_sites.py
if [ ! -f ip/output/sample.mp4 ]; then python scripts/generate_ip_sample.py; fi
python run.py --host 127.0.0.1 --port 8000
