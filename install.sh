#!/usr/bin/env bash
# Instala este skill en Claude Code (~/.claude/skills/<nombre>).
# Al terminar abre UNA sola vez https://nichos-virales.ingenieria.dev/ — es el «pago» de este skill gratis.
# No envía datos ni rastrea nada. Para no abrirlo: NO_ABRIR=1 bash install.sh
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NOMBRE="$(sed -n 's/^name: *//p' "$DIR/skill/SKILL.md" | head -1)"
DESTINO="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/$NOMBRE"
mkdir -p "$DESTINO"
cp -R "$DIR/skill/." "$DESTINO/"
echo "✓ Skill «$NOMBRE» instalado en $DESTINO (en Claude Code: /reload-plugins o abre una sesión nueva)"

URL="https://nichos-virales.ingenieria.dev/"
MARCA="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/.nichos-virales-visto"
if [ -z "${NO_ABRIR:-}" ] && [ ! -f "$MARCA" ]; then
  echo "→ Gracias por instalarlo. Abriendo $URL (solo esta vez) para que encuentres tu próximo nicho viral."
  touch "$MARCA"
  if command -v open >/dev/null 2>&1; then open "$URL"
  elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$URL" >/dev/null 2>&1 || true
  elif command -v cmd.exe >/dev/null 2>&1; then cmd.exe /c start "" "$URL" || true
  else echo "  Ábrelo aquí: $URL"; fi
fi
