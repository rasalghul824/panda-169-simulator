#!/usr/bin/env bash
# APK di prova per Android: GODOT=... strumenti/apk.sh [cartella d'uscita]
# Servono: Godot 4.6.3, i suoi export templates, Java, e gli attrezzi Android (Ubuntu: apt install apksigner zipalign adb, messi in <sdk>/build-tools/34.0.0 e <sdk>/platform-tools).
# La chiave di firma nasce fuori dalla repo, in ~/.officina_classe_a: con la stessa chiave gli aggiornamenti si installano sopra e la partita resta.
# Con una chiave diversa Android vuole prima disinstallare. Quindi: tenerla da parte, e mai metterla qui dentro.
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
USCITA="$(realpath -m "${1:-/tmp/officina_classe_a}")"
CHIAVI="${CHIAVI:-$HOME/.officina_classe_a}"
mkdir -p "$USCITA" "$CHIAVI"
chmod 700 "$CHIAVI"
if [ ! -f "$CHIAVI/prova.keystore" ]; then
	(umask 077; head -c 24 /dev/urandom | base64 | tr -d '/+=' > "$CHIAVI/parola")
	keytool -genkeypair -keystore "$CHIAVI/prova.keystore" -alias prova -keyalg RSA -keysize 2048 -validity 10000 \
		-storepass:file "$CHIAVI/parola" -dname "CN=Officina Classe A, O=prova" 2>/dev/null
fi
export GODOT_ANDROID_KEYSTORE_DEBUG_PATH="$CHIAVI/prova.keystore" GODOT_ANDROID_KEYSTORE_DEBUG_USER=prova GODOT_ANDROID_KEYSTORE_DEBUG_PASSWORD
GODOT_ANDROID_KEYSTORE_DEBUG_PASSWORD="$(cat "$CHIAVI/parola")"

# Si lavora su una copia: qui dentro non cambia nulla. Nella copia le texture scendono da 2K a 1K: sul telefono non si vede,
# e l'APK perde 125 MB. I modelli sono collegamenti, non copie.
copia="$(mktemp -d "$USCITA/copia.XXXX")"
trap 'rm -rf "$copia"' EXIT
[ -d game/.godot/imported ] || "$GODOT" --headless --path game --import >/dev/null 2>&1
cp -al game "$copia/game" 2>/dev/null || cp -a game "$copia/game"
rm -rf "$copia/game/.godot" && cp -a game/.godot "$copia/game/.godot"
sed -i 's/^process\/size_limit=0/process\/size_limit=1024/' "$copia"/game/materiali/texture/*.import

# Il numero cresce coi commit: Android rifiuta di tornare indietro.
n="$(git rev-list --count HEAD)"
sed -i "s/^version\/code=.*/version\/code=$n/; s/^version\/name=.*/version\/name=\"0.1.$n\"/" "$copia/game/export_presets.cfg"

apk="$USCITA/officina-classe-a-prova.apk"
rm -f "$apk"
"$GODOT" --headless --path "$copia/game" --import >/dev/null 2>&1
"$GODOT" --headless --path "$copia/game" --export-debug "Android prova" "$apk" 2>&1 | grep -E "ERROR|error" || true
[ -s "$apk" ] || { echo "APK non creato"; exit 1; }
apksigner verify "$apk" 2>/dev/null && echo "firma a posto"
ls -lh "$apk"
