#!/bin/zsh
set -eu
cd "$(dirname "$0")"
CAMPUS_CPU=1 .venv/bin/python src/guard.py 'output/中山大学东校园_2026.blend' -P src/atlas_render.py
.venv/bin/python src/guard.py -P src/finish.py -- --source checks/orthographic/plates --dir checks/orthographic --frames 1322 --samples 144 --bits 16 --prefilter Fast --force
.venv/bin/python src/guard.py --prep src/guide.py
