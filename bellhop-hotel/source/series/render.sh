#!/bin/bash
# render.sh PARTS OUTDIR FACEDIR VOICEDIR W H SAMPLES JOBS THREADS   draws every shot of the given parts, skips frames that exist
H=$(cd "$(dirname "$0")"; pwd); P=$1; shift; J=$7; export THREADS=$8 PY=${PY:-python3} H A="$1 $2 $3 $4 $5 $6"; mkdir -p "$1"
"$PY" - "$P" <<E2 | xargs -P$J -I{} sh -c '$PY -W ignore $H/series.py {} $A > '"$1"'/{}.log 2>&1; grep -h DONE '"$1"'/{}.log || { echo FAIL {}; grep -E "Error|line" '"$1"'/{}.log | tail -3; }'
import sys; sys.path.insert(0,"$H"); import shots
for p in sys.argv[1].split(','):
    for s in shots.PARTS[int(p)]:
        if s['fps']: print(s['name']); [print(c[0]) for c in s['fx'].get('cuts',())]
E2
