#!/usr/bin/env bash
set -Eeuo pipefail

PROJETO="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"

SOURCE="$PROJETO/backups/cinnamon-screensaver/monitorView-video-v2.py"
TARGET="/usr/share/cinnamon-screensaver/monitorView.py"
BACKUP="/var/backups/cinnamon-screensaver-monitorView-20261216-104231.py"

MODO="instalar"

if [[ "${1:-}" == "--dry-run" ]]; then
    MODO="simular"
elif [[ $# -gt 0 ]]; then
    echo "Uso: $0 [--dry-run]" >&2
    exit 2
fi

if [[ "$EUID" -ne 0 ]]; then
    exec sudo -- "$0" "$@"
fi

falhar() {
    echo "ERRO: $*" >&2
    exit 1
}

[[ -f "$SOURCE" ]] || falhar "Arquivo V2 não encontrado."
[[ -f "$TARGET" ]] || falhar "Arquivo do Cinnamon não encontrado."
[[ -f "$BACKUP" ]] || falhar "Backup independente não encontrado."

cmp -s "$BACKUP" "$TARGET" ||
    falhar "O arquivo do sistema mudou desde o backup."

/usr/bin/python3 - "$SOURCE" <<'PY'
import sys
from pathlib import Path

arquivo = Path(sys.argv[1])
compile(arquivo.read_bytes(), str(arquivo), "exec")
print("Sintaxe Python validada.")
PY

if [[ "$MODO" == "simular" ]]; then
    echo "SIMULAÇÃO: todas as verificações passaram."
    echo "Origem: $SOURCE"
    echo "Destino: $TARGET"
    echo "Backup: $BACKUP"
    echo "Nenhum arquivo do sistema foi alterado."
    exit 0
fi

TEMPORARIO="$(mktemp "${TARGET}.wallpaper-ascii.XXXXXX")"
trap 'rm -f -- "$TEMPORARIO"' EXIT

install -o root -g root -m 644 "$SOURCE" "$TEMPORARIO"

cmp -s "$SOURCE" "$TEMPORARIO" ||
    falhar "Cópia temporária inválida."

mv -f -- "$TEMPORARIO" "$TARGET"

cmp -s "$SOURCE" "$TARGET" ||
    falhar "Verificação da instalação falhou."

echo "Instalação concluída."
stat -c '%A %U:%G %s bytes %n' "$TARGET"
