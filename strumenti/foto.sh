#!/usr/bin/env bash
# Screenshot del gioco senza schermo: strumenti/foto.sh nome --vista=pinza_freno_ant --variante=usata --azione
set -euo pipefail
cd "$(dirname "$0")/.."
n="$1"; shift
xvfb-run -a -s "-screen 0 1280x720x24" "${GODOT:-godot}" --path game --rendering-driver opengl3 --audio-driver Dummy \
	-- --foto="$PWD/docs/img/$n.png" "$@" 2>&1 | grep -E "SCRIPT|No loader" | head -5 || true
