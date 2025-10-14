#!/usr/bin/env bash
# Simple build script to produce a single-file executable using PyInstaller
# Usage: ./scripts/build.sh
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT_DIR"

# Create and activate venv
python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt pyinstaller

# Remove previous builds
rm -rf build dist __pycache__

# Build single file executable; include templates and static dirs
pyinstaller --onefile \
  --name AutoTyper \
  --add-data "templates:templates" \
  --add-data "static:static" \
  app.py

echo "Build complete. Executable is in ./dist/AutoTyper"
