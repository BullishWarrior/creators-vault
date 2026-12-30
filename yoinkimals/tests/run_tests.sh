#!/bin/sh
# usage: tests/run_tests.sh <godot>   runs the groups in parallel
cd "$(dirname "$0")/.."; for t in move arms monster rules safe hunt; do timeout 100 "$1" --headless --xr-mode off --fixed-fps 72 --path . res://tests/run_tests.tscn -- $t > "/tmp/yk_$t.log" 2>&1 & done; wait
for t in move arms monster rules safe hunt; do echo "== $t"; grep -E '^(PASS|FAIL|RESULT)|SCRIPT ERROR|^ERROR|at: .*res://|\[0\]' "/tmp/yk_$t.log" | uniq -c | sed 's/^ *1 //' | head -${2:-40}; done
