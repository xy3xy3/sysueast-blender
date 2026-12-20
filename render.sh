#!/bin/zsh
set -eu
cd "$(dirname "$0")"
exec .venv/bin/python -u src/chunks.py 'output/中山大学东校园_2026.blend' --split --gpu-denoise --quality 96 --boost 2:112,3:112,5:120,6:112,7:112,8:104,15:112,16:104,22:104,23:104 --rt ON --perf HIGH --batch 18 --tile 2048 --shutter .42 --bits 16 "$@"
