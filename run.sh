#!/bin/bash
# Tests the project, opens the browser and starts the app.
cd "$(dirname "$0")" || exit 1
python3 -m unittest discover -s tests -t . || exit 1
(sleep 2; open http://127.0.0.1:8000) &
python3 app.py
