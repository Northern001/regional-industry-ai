# Local deployment and operations

This is a reproducible Phase-1 demo, not a production deployment.

## Windows

```bat
cd /d D:\Downloads\Qoderfile\ClawHunt\regional-industry-ai
py -3 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\generate_sites.py
.venv\Scripts\python scripts\generate_ip_sample.py
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\python run.py --host 127.0.0.1 --port 8000
```

In a second terminal:

```bat
.venv\Scripts\python scripts\smoke_test.py --base http://127.0.0.1:8000
```

## POSIX

```sh
cd regional-industry-ai
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/generate_sites.py
python scripts/generate_ip_sample.py
python -m unittest discover -s tests -v
python run.py --host 127.0.0.1 --port 8000
```

In a second terminal: `python scripts/smoke_test.py --base http://127.0.0.1:8000`.

Python 3.11+ is required. ffmpeg built with `libflite` and `libx264`, plus ffprobe, must be in `PATH` only for regenerating/probing the sample film; the checked-in MP4 can be served without them. PyYAML is the sole Python package dependency. No Node build, database or network AI credential is needed.

For a trusted LAN demo only, `--host 0.0.0.0` exposes the unauthenticated in-memory service; do not use that mode with real data. Stop with Ctrl+C. Restarting resets orders, CRM and newly added assets; YAML/JSON fixtures and generated static/IP artifacts remain on disk.
