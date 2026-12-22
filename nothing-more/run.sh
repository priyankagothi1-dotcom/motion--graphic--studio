#!/bin/bash
# quiet preview helper: run.sh OUT FRAMES SCALE SAMPLES
python3 -W ignore film.py "$@" 2>&1 | grep -E '^[A-E] [0-9]|Error|error|line|\^' | grep -v CUEW
