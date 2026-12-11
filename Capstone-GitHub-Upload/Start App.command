#!/bin/bash
cd "$(dirname "$0")" || exit 1
set -e
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3,12) else "Install Python 3.12 or later and reopen this launcher.")'
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
exec .venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
