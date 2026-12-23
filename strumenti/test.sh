#!/usr/bin/env bash
# Rigenera tutti i pezzi e lancia ogni test. Se godot non e' nel PATH: GODOT=/percorso/godot strumenti/test.sh
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
python3 blender/motore.py | grep creato
for f in blender/parti/*.py; do python3 "$f" | grep creato; done
python3 -m pytest -q tests
"$GODOT" --headless --path game --import >/dev/null 2>&1
"$GODOT" --headless --path game -s res://test/esegui_test.gd
