#!/usr/bin/env bash
# Rigenera tutti i pezzi e lancia ogni test. Se godot non e' nel PATH: GODOT=/percorso/godot strumenti/test.sh
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
python3 blender/motore.py | grep creato
python3 blender/cambio.py | grep creato
python3 blender/comandi.py | grep creato
python3 blender/elettrico.py | grep creato
python3 blender/raffreddamento.py | grep creato
python3 blender/clima.py | grep creato
python3 blender/clima_fili.py | grep creato
python3 blender/alimentazione.py | grep creato
python3 blender/scarico.py | grep creato
python3 blender/scocca.py | grep creato
python3 blender/carrozzeria.py | grep creato
python3 blender/aria.py | grep creato
python3 blender/plancia.py | grep creato
python3 blender/cellula.py | grep creato
python3 blender/porte.py | grep creato
python3 blender/interni.py | grep creato
python3 blender/attrezzi.py | grep creato
for f in blender/parti/*.py; do python3 "$f" | grep creato; done
python3 strumenti/campi.py | grep attenzione || true  # sporco e smussi dipendono dalla forma dei pezzi
# Un processo per file: tutti insieme superano 8 GB di memoria.
for f in tests/test_*.py; do echo "$f"; python3 -m pytest -q "$f"; done
"$GODOT" --headless --path game --import >/dev/null 2>&1
"$GODOT" --headless --path game -s res://test/esegui_test.gd
"$GODOT" --headless --path game -s res://test/solo_elettrico.gd
"$GODOT" --headless --path game -s res://test/solo_diagnosi.gd
"$GODOT" --headless --path game -s res://test/solo_lavoro.gd
"$GODOT" --headless --path game -s res://test/solo_teoria.gd
"$GODOT" --headless --path game -s res://test/solo_suoni.gd
"$GODOT" --headless --path game -s res://test/solo_casi.gd
"$GODOT" --headless --path game -s res://test/solo_esame.gd
"$GODOT" --headless --path game -s res://test/solo_scuola.gd
"$GODOT" --headless --path game -s res://test/solo_elettrica.gd
"$GODOT" --headless --path game -s res://test/prova_tocco.gd
"$GODOT" --headless --path game -s res://test/solo_gioco.gd  # rifa' dati/smontaggi.json se le viste sono cambiate
