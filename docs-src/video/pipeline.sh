#!/bin/bash
# Records the app, renders the video tutorial. Output: build/work/video/Kharcha Video Tutorial v<version>.mp4
# Needs: python (playwright, numpy, opencv, pillow), ffmpeg; run app-ui/assemble.py first.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$SRC/../.." && pwd)"
VER=$(grep -o 'versionName="[^"]*"' "$ROOT/android/app/src/main/AndroidManifest.xml" | cut -d'"' -f2)
# first Python that really runs (on Windows "python3" can be the Microsoft Store placeholder)
PY=$(for c in python3 python; do command -v "$c" >/dev/null && "$c" -c "import sys" >/dev/null 2>&1 && { echo "$c"; break; }; done)
[ -n "$PY" ] || { echo "Python not found"; exit 1; }
mkdir -p "$ROOT/build/work/video"; cd "$ROOT/build/work/video"
rm -f shots/*.jpg; "$PY" "$SRC/record.py" > record.log 2>&1
rm -rf seg; "$PY" "$SRC/render.py" > render.log 2>&1
cd seg; ffmpeg -y -loglevel error -f concat -safe 0 -i list.txt -c copy joined.tmp.mp4 && mv joined.tmp.mp4 joined.mp4
ffmpeg -y -loglevel error -i joined.mp4 -i taps.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 96k -shortest -movflags +faststart ../t.tmp.mp4
mv ../t.tmp.mp4 "../Kharcha Video Tutorial v$VER.mp4"; echo DONE > ../pipeline.done
