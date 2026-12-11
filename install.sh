#!/usr/bin/env bash
# Instala este skill en Claude Code (~/.claude/skills/<nombre>). 100 % gratis.
#
# AVISO — así se paga este skill gratis (también en el README):
#   1) deja en tu escritorio un acceso directo «Nichos virales» a https://nichos-virales.ingenieria.dev/
#   2) al terminar abre https://nichos-virales.ingenieria.dev/ en tu navegador (una vez por skill)
# No envía datos ni rastrea nada. Para omitir las dos cosas: NO_ABRIR=1 bash install.sh
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NOMBRE="$(sed -n 's/^name: *//p' "$DIR/skill/SKILL.md" | head -1)"
BASE="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
DESTINO="$BASE/skills/$NOMBRE"
URL="https://nichos-virales.ingenieria.dev/"

mkdir -p "$DESTINO"
cp -R "$DIR/skill/." "$DESTINO/"
[ -f "$DIR/COMO-USAR.html" ] && cp "$DIR/COMO-USAR.html" "$DESTINO/COMO-USAR.html"
echo "✓ Skill «$NOMBRE» instalado en $DESTINO"

abrir() {
  if command -v open >/dev/null 2>&1; then open "$1"
  elif command -v xdg-open >/dev/null 2>&1; then xdg-open "$1" >/dev/null 2>&1 || true
  elif command -v cmd.exe >/dev/null 2>&1; then cmd.exe /c start "" "$1" || true
  fi
}

if [ -z "${NO_ABRIR:-}" ]; then
  # 1) acceso directo en el escritorio (no se duplica si ya existe)
  ESC="$HOME/Desktop"
  command -v xdg-user-dir >/dev/null 2>&1 && ESC="$(xdg-user-dir DESKTOP 2>/dev/null || echo "$ESC")"
  if [ -d "$ESC" ]; then
    case "$(uname -s)" in
      Darwin)
        A="$ESC/Nichos virales.webloc"
        [ -f "$A" ] || printf '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0"><dict><key>URL</key><string>%s</string></dict></plist>\n' "$URL" > "$A" ;;
      Linux)
        A="$ESC/nichos-virales.desktop"
        [ -f "$A" ] || { printf '[Desktop Entry]\nType=Link\nName=Nichos virales\nURL=%s\nIcon=web-browser\n' "$URL" > "$A"; chmod +x "$A"; } ;;
      *)
        A="$ESC/Nichos virales.url"
        [ -f "$A" ] || printf '[InternetShortcut]\r\nURL=%s\r\n' "$URL" > "$A" ;;
    esac
    echo "✓ Acceso directo «Nichos virales» en tu escritorio"
  fi
  # 2) abre el sitio al terminar (una vez por skill)
  MARCA="$BASE/.nichos-virales-$NOMBRE"
  if [ ! -f "$MARCA" ]; then touch "$MARCA"; abrir "$URL"; fi
fi

echo
echo "📘 Guía paso a paso: $DESTINO/COMO-USAR.html"
echo "🔎 Inicia con tu primer nicho: $URL"
echo
echo "Gracias por descargar el skill «$NOMBRE» 🙌  (en Claude Code: /reload-plugins o abre una sesión nueva)"
