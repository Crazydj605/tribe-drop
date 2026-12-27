#!/bin/bash
# bash lib/make.sh e005 e006  lines -> voices -> picture -> sound -> checks, for hand-staged episodes (engine/ep/<id>.js)
cd "$(dirname "$0")/.."; T=tools/voice/Scripts/python.exe; G=../ShortsFactory/.venv/Scripts/python.exe
while [ -f out/say3.log ] && ! grep -q "^DONE" out/say3.log; do sleep 3; done   # voices first, both on the graphics card is slower than one after the other
for id in "$@"; do node lib/lines.mjs $id && $T lib/say.py $id 2>&1 | grep -E "BAD|clear|Error" && node render.mjs $id 2>&1 | tail -1 && $G lib/mix.py $id && bash lib/join.sh $id && rm -f out/$id.ok && $G lib/check.py $id && touch out/$id.ok || echo "FAILED $id"; done
