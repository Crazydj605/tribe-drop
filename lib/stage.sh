#!/bin/bash
# bash lib/stage.sh e020  checks an episode file and draws 3 moments of every shot: out/e020.look1.jpg, look2.jpg ... (guessed voice timing). No keys are passed on to it.
cd "$(dirname "$0")/.."; [[ "$1" =~ ^e[0-9]{3,5}$ ]] || exit 1; mkdir -p out
run() { env -i PATH="$PATH" HOME="$HOME" NO_GPU="$NO_GPU" "$@"; }
run node lib/lint.mjs "$1" && run node lib/lines.mjs "$1" && run python3 lib/fake.py "$1" && run timeout 900 node render.mjs "$1" --look 2>&1 | tail -4; s=${PIPESTATUS[0]}; ls out/$1.look*.jpg 2>/dev/null; exit $s
