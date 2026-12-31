#!/bin/bash
# tools/shots.sh pos name : one picture of every shot at pos in three sheets, two at a time
cd "$(dirname "$0")/.."; for r in 1-20 21-40 41-60; do python3 tools/sheet.py out/$2_${r%%-*}.jpg $1 $r --w=432 --cols=7 2>&1 | grep -v jpg; done; echo ok
