#!/bin/zsh
# Encode in a separate step. Use an alternate path when comparing grading choices.
set -eu
cd "$(dirname "$0")"
destination=${1:-output/中山大学东校园 · 2026.mp4}
.venv/bin/python src/guard.py --prep -u src/editor.py --target "$destination"
.venv/bin/python src/guard.py --prep src/cover.py
.venv/bin/python src/guard.py --prep src/contact.py
.venv/bin/python src/guard.py --prep -u src/verify_video.py "$destination"
