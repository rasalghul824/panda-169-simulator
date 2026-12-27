#!/usr/bin/env bash
# Versione per Windows: strumenti/windows.sh [cartella d'uscita]. Fa una cartella con OfficinaClasseA.exe e OfficinaClasseA.pck: vanno tenuti insieme.
# Servono gli export templates della stessa versione di Godot (di quelli basta windows_release_x86_64.exe).
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
USCITA="$(realpath -m "${1:-/tmp/officina_classe_a_windows}")/OfficinaClasseA"
rm -rf "$USCITA"; mkdir -p "$USCITA"
"$GODOT" --headless --path game --import >/dev/null 2>&1
"$GODOT" --headless --path game --export-release Windows "$USCITA/OfficinaClasseA.exe" 2>&1 | grep -E "ERROR|error" || true
[ -s "$USCITA/OfficinaClasseA.exe" ] && [ -s "$USCITA/OfficinaClasseA.pck" ] || { echo "esportazione non riuscita"; exit 1; }
ls -lh "$USCITA"
