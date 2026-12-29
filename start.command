#!/bin/bash
cd "$(dirname "$0")" || exit 1
[ -d .venv ] || python3 -m venv .venv
. .venv/bin/activate
pip install -q -r requirements.txt || { read -r -p "Install failed. Press Enter"; exit 1; }
OPEN_BROWSER=1 python3 app.py
