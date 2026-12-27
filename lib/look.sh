#!/bin/bash
# bash lib/look.sh e006 [e007]  stills spread over the whole episode -> out/<id>.sheet.jpg  (3 moments a shot)
cd "$(dirname "$0")/.."; for id in "$@"; do node render.mjs $id --sheet 0.1 1 2>&1 | grep -iE "error|no (voice|word|drawing)" ; T=$(node -e "const e=JSON.parse(require('fs').readFileSync('out/$id.events.json'));console.log(e.shots.flatMap(s=>[.12,.5,.92].map(q=>(s.t+(s.end-s.t)*q).toFixed(2))).join(','))"); node render.mjs $id --sheet $T 10 2>&1 | grep -v "^$" | tail -2; done
