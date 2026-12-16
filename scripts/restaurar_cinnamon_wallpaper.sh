#!/usr/bin/env bash
set -Eeuo pipefail

PROJETO="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"

TARGET="/usr/share/cinnamon-screensaver/monitorView.py"
BACKUP="/var/backups/cinnamon-screensaver-monitorView-20261216-104231.py"
SOURCE="$PROJETO/backups/cinnamon-screensaver/monitorView-video-v2.py"
ORIGINAL="$PROJETO/backups/cinnamon-screensaver/monitorView-original.py"

MODO="restaurar"

if [[ "${1:-}" == "--dry-run" ]]; then
    MODO="simular"
elif [[ $# -gt 0 ]]; then
    echo "Uso: $0 [--dry-run]" >&2
    exit 2
fi

if [[ "$EUID" -ne 0 ]]; then
    exec sudo -- "$0" "$@"
fi

[[ -f "$TARGET" ]] || {
    echo "ERRO: destino não encontrado." >&2
    exit 1
}

[[ -f "$BACKUP" && -f "$SOURCE" && -f "$ORIGINAL" ]] || {
    echo "ERRO: algum arquivo de recuperação está ausente." >&2
    exit 1
}

cmp -s "$BACKUP" "$ORIGINAL" || {
    echo "ERRO: backup não corresponde ao original conhecido." >&2
    exit 1
}

if cmp -s "$TARGET" "$BACKUP"; then
    echo "O original já está instalado. Nenhuma alteração necessária."
    exit 0
fi

cmp -s "$TARGET" "$SOURCE" || {
    echo "ERRO: destino não corresponde à V2 conhecida."
    echo "Restauração interrompida para proteger alterações desconhecidas."
    exit 1
}

if [[ "$MODO" == "simular" ]]; then
    echo "SIMULAÇÃO: restauração validada."
    echo "Backup: $BACKUP"
    echo "Destino: $TARGET"
    echo "Nenhum arquivo do sistema foi alterado."
    exit 0
fi

TEMPORARIO="$(mktemp "${TARGET}.rollback.XXXXXX")"
trap 'rm -f -- "$TEMPORARIO"' EXIT

install -o root -g root -m 644 "$BACKUP" "$TEMPORARIO"
mv -f -- "$TEMPORARIO" "$TARGET"

cmp -s "$BACKUP" "$TARGET" || {
    echo "ERRO: restauração não foi validada." >&2
    exit 1
}

echo "Arquivo original restaurado."
stat -c '%A %U:%G %s bytes %n' "$TARGET"
