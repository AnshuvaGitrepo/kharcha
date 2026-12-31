#!/bin/bash
# Builds Kharcha.apk: aapt2 -> javac -> d8 -> zipalign -> apksigner
# Works in Git Bash on Windows and in bash on Linux/macOS.
#
# Settings (environment variables):
#   ANDROID_SDK      Android SDK folder (default: $ANDROID_HOME, then %LOCALAPPDATA%/Android/Sdk, then /opt/android)
#   BUILD_TOOLS_VER  build-tools version (default 36.0.0)
#   PLATFORM         platform folder (default android-36)
#   KHARCHA_KEY      signing keystore (default: android/build/key.jks)
#   KHARCHA_ALIAS    key alias (default: kharcha)
#   KHARCHA_KS_PASS  keystore password; if unset, apksigner asks for it
#
# The keystore must be the original release key (cert SHA-256 c5f5601c...0e650261).
# This script never creates a key: a new key would make every update fail to install.
set -euo pipefail

cd "$(dirname "$0")"
LOCAL_SDK=""
[ -n "${LOCALAPPDATA:-}" ] && LOCAL_SDK="$(cygpath -u "$LOCALAPPDATA" 2>/dev/null || echo "$LOCALAPPDATA")/Android/Sdk"
for cand in "${ANDROID_SDK:-}" "${ANDROID_HOME:-}" "${ANDROID_SDK_ROOT:-}" "$LOCAL_SDK" /opt/android; do
  if [ -n "$cand" ] && [ -d "$cand" ]; then SDK="$cand"; break; fi
done
: "${SDK:?Android SDK not found - set ANDROID_SDK}"
BT="$SDK/build-tools/${BUILD_TOOLS_VER:-36.0.0}"
JAR="$SDK/platforms/${PLATFORM:-android-36}/android.jar"
KEY="${KHARCHA_KEY:-build/key.jks}"
ALIAS="${KHARCHA_ALIAS:-kharcha}"
[ -d "$BT" ]  || { echo "Missing build-tools: $BT"; exit 1; }
[ -f "$JAR" ] || { echo "Missing platform: $JAR"; exit 1; }
[ -f "$KEY" ] || { echo "Signing key not found: $KEY (set KHARCHA_KEY). Use the original release key - do not create a new one."; exit 1; }
command -v javac >/dev/null || { echo "javac not found - install JDK 17+"; exit 1; }

# Windows ships build tools as .exe/.bat; pick whichever exists
tool() { for ext in "" .exe .bat; do [ -f "$BT/$1$ext" ] && { echo "$BT/$1$ext"; return; }; done; echo "Missing tool: $1" >&2; exit 1; }
AAPT2=$(tool aapt2); D8=$(tool d8); ZIPALIGN=$(tool zipalign); APKSIGNER=$(tool apksigner)
SEP=":"; case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) SEP=";";; esac

rm -rf build/out; mkdir -p build/out/{res,classes,dex}
M=app/src/main
"$AAPT2" compile --dir $M/res -o build/out/res.zip
"$AAPT2" link -I "$JAR" --manifest $M/AndroidManifest.xml -A $M/assets -o build/out/unsigned.apk --java build/out/gen build/out/res.zip --auto-add-overlay
javac -source 8 -target 8 -bootclasspath "$JAR" -nowarn -Xlint:-options -cp "$JAR$SEP$BT/core-lambda-stubs.jar" -d build/out/classes $(find $M/java build/out/gen -name '*.java')
(cd build/out/classes && jar cf ../classes.jar .)
"$D8" --min-api 24 --lib "$JAR" --output build/out/dex build/out/classes.jar
# add classes.dex at the APK root (Python, since zip is not in Git Bash)
python - build/out/unsigned.apk build/out/dex/classes.dex <<'PY'
import sys, zipfile
with zipfile.ZipFile(sys.argv[1], 'a', zipfile.ZIP_DEFLATED) as z:
    z.write(sys.argv[2], 'classes.dex')
PY
"$ZIPALIGN" -f -p 4 build/out/unsigned.apk build/out/aligned.apk
SIGN_PASS=()
[ -n "${KHARCHA_KS_PASS:-}" ] && SIGN_PASS=(--ks-pass env:KHARCHA_KS_PASS --key-pass env:KHARCHA_KS_PASS)
"$APKSIGNER" sign --ks "$KEY" --ks-key-alias "$ALIAS" "${SIGN_PASS[@]}" --out Kharcha.apk build/out/aligned.apk
"$APKSIGNER" verify --print-certs Kharcha.apk | head -3
ls -la Kharcha.apk
