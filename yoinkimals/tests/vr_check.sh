#!/bin/bash
# usage: tests/vr_check.sh <godot> [seen.png]   saves what the headset display really shows
#   needs: apt install monado-service libopenxr1-monado mesa-vulkan-drivers xvfb
cd "$(dirname "$0")/.."
if [ -z "$INNER" ]; then INNER=1 exec timeout 50 xvfb-run -a -s "-screen 0 1280x720x24" "$0" "$@"; fi
export XDG_RUNTIME_DIR=$(mktemp -d) SIMULATED_ENABLE=1 SIMULATED_LEFT=simple SIMULATED_RIGHT=simple XRT_COMPOSITOR_FORCE_XCB=1 VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
chmod 700 "$XDG_RUNTIME_DIR"; mkfifo "$XDG_RUNTIME_DIR/in"; exec 3<>"$XDG_RUNTIME_DIR/in"
monado-service <&3 > /tmp/monado.log 2>&1 & S=$!
for i in $(seq 100); do [ -S "$XDG_RUNTIME_DIR/monado_comp_ipc" ] && break; sleep 0.1; done
XR_RUNTIME_JSON=/usr/share/openxr/1/openxr_monado.json timeout 32 "$1" --path . --rendering-driver opengl3 --audio-driver Dummy res://tests/vr_check.tscn > /tmp/vrgame.log 2>&1 & G=$!
[ -n "$2" ] && { ffmpeg -y -loglevel error -f x11grab -framerate 2 -video_size 1280x720 -t 11 -i "$DISPLAY" -vf "scale=426:-1,tile=5x5" -frames:v 1 "$2"; }
wait $G
kill $S; grep -E "^VR|SCRIPT|ERROR|shader" /tmp/vrgame.log | sort | uniq -c
