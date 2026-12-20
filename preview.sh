#!/bin/zsh
set -e
cd "$(dirname "$0")"
exec .venv/bin/python src/guard.py -P src/assemble.py -- "$@"
