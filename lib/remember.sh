#!/bin/bash
# saves what the job wrote (data and episodes only) in the repo
git config user.name tribe-bot; git config user.email tribe-bot@users.noreply.github.com
git add data episodes engine/ep; git diff --cached --quiet && exit 0; git commit -qm "$1"
for i in 1 2 3; do git pull -q --rebase && git push -q && exit 0; sleep 5; done; exit 1
