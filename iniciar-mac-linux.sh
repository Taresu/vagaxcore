#!/usr/bin/env bash
# Old name of iniciar-linux.sh, kept so commands and shortcuts made before 1.0.1 still work.
DIR="$(cd "$(dirname "$0")" && pwd)"
if [ -f "$DIR/app/iniciar-linux.sh" ]; then
  exec bash "$DIR/app/iniciar-linux.sh" "$@"
fi
exec bash "$DIR/iniciar-linux.sh" "$@"
