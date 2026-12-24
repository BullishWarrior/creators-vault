#!/bin/sh
# Needs Blender 4.x (with numpy) and a Python with numpy, scipy, pillow, scikit-image.
# Headless Linux also needs libegl1 and libgl1-mesa-dri.
set -e
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
mkdir -p out/meshes out/frames
rm -f out/meshes/*.npz
"$PY" sculpt_v3.py "$PWD/out/meshes"
blender -b --python-exit-code 1 -P build_ferdie_v3.py -- "$PWD/out/frames" "$PWD/out/meshes"
"$PY" compose_ink.py "$PWD/out/frames"
# contact sheet lands in out/ferdie_ink_sheet.png
