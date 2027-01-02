#!/bin/bash
# tools/ends.sh name : start and end of every shot, four sheets
cd "$(dirname "$0")/.."; for r in 1-15 16-30 31-45 46-60; do python3 tools/sheet.py out/$1_${r%%-*}.jpg .02,.97 $r --w=360 --cols=8 | grep -v jpg; done; echo ok
