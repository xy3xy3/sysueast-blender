#!/bin/zsh
# Optional smaller copy. The primary master is left untouched.
set -eu
cd "$(dirname "$0")"
for pass_no in 1 2; do
    .venv/bin/python src/guard.py --prep -u src/editor.py --portable-pass "$pass_no"
done
.venv/bin/python src/guard.py --prep src/verify_video.py output/分享版/东校园_1080p.mp4 --dir checks/share
.venv/bin/python src/guard.py --prep src/guide.py
