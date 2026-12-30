#!/bin/sh
# usage: tests/shots.sh <godot> <out dir> [lobby|hall|pit|cross|him]
cd "$(dirname "$0")/.." && exec timeout 90 xvfb-run -a "$1" --path . --xr-mode off --rendering-driver opengl3 --audio-driver Dummy --fixed-fps 60 res://tests/shots.tscn -- "$2" $3
