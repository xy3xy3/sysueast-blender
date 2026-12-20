#!/bin/zsh
# Rebuild the meshes and a separate copy of the packed film rig from the local assets.
set -eu
cd "$(dirname "$0")"
mkdir -p build/{maps,logs,parts} output checks
python_bin=.venv/bin/python
destination=${1:-build/东校园重建.blend}
for part in survey ground academic north west residential monument avenue context grove traffic walkers life sequence; do
  "$python_bin" src/guard.py --prep "src/$part.py"
done
"$python_bin" src/guard.py --inspect footprints
"$python_bin" src/guard.py --prep src/coverage.py
"$python_bin" src/guard.py --prep src/guide.py
"$python_bin" src/guard.py --score
CAMPUS_CPU=1 ./preview.sh --movie --save "$destination" --size 1920 --samples 96 --style spring
"$python_bin" src/guard.py "$destination" -P src/audit_scene.py
