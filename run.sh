#!/bin/sh
# BoloPadhai — stdlib only, no install step.
#   ./run.sh            (mock mode)
#   GNANI_PROVIDER=real GNANI_API_KEY=... ./run.sh
set -e
cd "$(dirname "$0")"
python3 -m unittest discover -s tests -v
exec python3 server.py
