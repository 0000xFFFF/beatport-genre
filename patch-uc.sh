#!/usr/bin/env bash
set -euo pipefail

VENV=".venv"
PYTHON="$VENV/bin/python"

if [[ ! -x "$PYTHON" ]]; then
    echo "Error: $PYTHON not found. Create your virtual environment first."
    exit 1
fi

echo "Installing looseversion..."
"$PYTHON" -m pip install looseversion

PATCHER=$(find "$VENV/lib" \
    -path '*/site-packages/undetected_chromedriver/patcher.py' \
    -print -quit)

if [[ -z "$PATCHER" ]]; then
    echo "Error: undetected_chromedriver/patcher.py not found."
    exit 1
fi

"$PYTHON" - "$PATCHER" <<'PY'
import sys
from pathlib import Path

path = Path(sys.argv[1])
content = path.read_text()

old = "from distutils.version import LooseVersion"
new = "from looseversion import LooseVersion"

if new in content:
    print("Already patched.")
elif old in content:
    path.write_text(content.replace(old, new))
    print(f"Patched: {path}")
else:
    print("Error: Could not find the expected distutils import.")
    sys.exit(1)
PY

echo "Done."
