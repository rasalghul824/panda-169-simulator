#!/usr/bin/env bash
# Rigenera i pezzi e lancia ogni prova. Se godot non e' nel PATH: GODOT=/percorso/godot strumenti/test.sh
# Con dei nomi rigenera solo quei pezzi: strumenti/test.sh disco_freno_ant
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
pezzi=("$@")
[ $# -gt 0 ] || for f in blender/parti/*.py; do pezzi+=("$(basename "$f" .py)"); done
for p in "${pezzi[@]}"; do python3 "blender/parti/$p.py" | grep creato; done
python3 strumenti/campi.py "${pezzi[@]}" | grep attenzione || true  # sporco e smussi dipendono dalla forma dei pezzi
# Un processo per file: tutti insieme possono finire la memoria.
for f in tests/test_*.py; do echo "$f"; python3 -m pytest -q "$f"; done
"$GODOT" --headless --path game --import >/dev/null 2>&1
for p in esegui_test prova_lavoro prova_gioco prova_tocco; do
	echo "== $p"
	"$GODOT" --headless --path game -s "res://test/$p.gd"
done
