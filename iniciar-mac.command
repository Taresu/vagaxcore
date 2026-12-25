#!/usr/bin/env bash
# Double-click launcher for macOS (Finder opens .command files in the Terminal).
DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -f "$DIR/app/iniciar-mac-linux.sh" ]; then
  exec bash "$DIR/app/iniciar-mac-linux.sh" "$@"
fi
exec bash "$DIR/iniciar-mac-linux.sh" "$@"
