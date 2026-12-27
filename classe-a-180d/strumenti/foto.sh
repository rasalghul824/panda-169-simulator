#!/usr/bin/env bash
# Screenshot del gioco senza schermo: strumenti/foto.sh nome --vista=disco_freno_ant --variante=usurato --azione
# Usa Forward+; senza scheda grafica serve il driver software (apt install mesa-vulkan-drivers).
# MOTORE=gl_compatibility prova i dispositivi senza Vulkan. DOVE=/tmp cambia la cartella d'uscita.
set -euo pipefail
cd "$(dirname "$0")/.."
n="$1"; shift
m="${MOTORE:-forward_plus}"
d=vulkan; [ "$m" = gl_compatibility ] && d=opengl3
xvfb-run -a -s "-screen 0 1280x720x24" timeout "${LIMITE:-300}" "${GODOT:-godot}" --path game --rendering-method "$m" --rendering-driver "$d" --audio-driver Dummy \
	-- --foto="${DOVE:-$PWD/docs/img}/$n.png" "$@" 2>&1 | grep -E "SCRIPT|SHADER|ERROR|No loader" | head -12 || true
