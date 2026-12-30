#!/bin/sh
# usage: tests/run_tests.sh <godot> [group ...]   checks the scripts load, then runs the groups four at a time
cd "$(dirname "$0")/.."; G="$1"; shift; ALL="${*:-fight him drop hunt bots move walk monster rules lobby desk color arms}"
E=$(timeout 20 "$G" --headless --xr-mode off --path . --check-only --script res://tests/run_tests.gd 2>&1 | grep -A1 "SCRIPT ERROR"); [ -n "$E" ] && { echo "$E"; exit 1; }
echo $ALL | tr ' ' '\n' | xargs -P4 -I{} sh -c "timeout 110 '$G' --headless --xr-mode off --fixed-fps 72 --path . res://tests/run_tests.tscn -- {} > /tmp/yk_{}.log 2>&1 || true"
for t in $ALL; do echo "== $t"; grep -E '^(PASS|FAIL|RESULT)|SCRIPT ERROR|^ERROR|at: .*res://|\[0\]' "/tmp/yk_$t.log" | uniq -c | sed 's/^ *1 //' | head -45; done
