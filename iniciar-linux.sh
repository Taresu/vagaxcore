#!/usr/bin/env bash
set -euo pipefail

# Opened by double click, the window closes with the script, so an error must wait to be read.
wait_after_error() {
  code=$?
  if [ "$code" -ne 0 ] && [ "$code" -ne 130 ] && [ -t 0 ]; then
    echo
    echo "O VagaXcore foi encerrado com erro (codigo $code). Veja a mensagem acima."
    read -r -p "Aperte Enter para fechar. " _ || true
  fi
  exit "$code"
}
trap wait_after_error EXIT

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$SCRIPT_DIR"
if [ "$(basename "$SCRIPT_DIR")" = "app" ] && [ -f "$SCRIPT_DIR/pyproject.toml" ]; then
  ROOT_DIR="$(dirname "$SCRIPT_DIR")"
fi
cd "$ROOT_DIR"
PROJECT_DIR="$ROOT_DIR"
if [ -f "$ROOT_DIR/app/pyproject.toml" ]; then
  PROJECT_DIR="$ROOT_DIR/app"
fi

echo "=================================================="
echo "  VagaXcore - Inicio rapido (macOS / Linux)"
echo "=================================================="
echo

UV_CMD=""
if command -v uv >/dev/null 2>&1; then
  UV_CMD="uv"
elif [ -x "$HOME/.local/bin/uv" ]; then
  UV_CMD="$HOME/.local/bin/uv"
fi

if [ -n "$UV_CMD" ]; then
  echo "[1/3] O uv (gerenciador rapido de Python) ja esta instalado."
else
  echo "[1/3] Instalando o uv (gerenciador rapido de Python)..."
  # A fixed version, so a change to the latest installer never reaches this script unseen.
  curl -LsSf https://astral.sh/uv/0.14.0/install.sh | sh
  if [ -x "$HOME/.local/bin/uv" ]; then
    UV_CMD="$HOME/.local/bin/uv"
  elif command -v uv >/dev/null 2>&1; then
    UV_CMD="uv"
  fi
fi

if [ -z "$UV_CMD" ]; then
  echo "Nao foi possivel localizar o uv automaticamente."
  echo "Instale em: https://docs.astral.sh/uv/getting-started/installation/"
  exit 1
fi

echo "[2/3] Preparando o ambiente local..."
# --inexact keeps optional extras that were installed by hand.
# --frozen installs exactly what uv.lock lists and never rewrites it.
"$UV_CMD" sync --inexact --frozen --project "$PROJECT_DIR"

echo "[3/3] Abrindo o VagaXcore. O navegador abre quando ele estiver pronto."
echo "Mantenha esta janela aberta enquanto usar o navegador. Para encerrar: Ctrl+C."
echo
if [ -z "${VAGAXCORE_NO_BROWSER:-}" ]; then
  # The server opens the browser when it is ready, on the port it really uses.
  export VAGAXCORE_OPEN_BROWSER=1
fi

if [ ! -t 0 ]; then
  # Started by a service or a script: be replaced, so signals reach the app directly.
  exec "$UV_CMD" run --no-sync --project "$PROJECT_DIR" vxcore serve "$@"
fi
# An update may replace this file while the app runs, so bash must read all that is left before starting it.
{
  "$UV_CMD" run --no-sync --project "$PROJECT_DIR" vxcore serve "$@"
  exit
}
