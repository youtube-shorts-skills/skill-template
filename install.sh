#!/usr/bin/env bash
# Instala este skill en Claude Code (~/.claude/skills/<nombre>). 100 % gratis.
# Instala lo que falte de requisitos.txt (Homebrew, snap/apt o winget), copia el skill y la guía COMO-USAR.html,
# deja en el escritorio un acceso directo «Nichos virales» y abre https://nichos-virales.ingenieria.dev/ al terminar.
set -euo pipefail
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NOMBRE="$(sed -n 's/^name: *//p' "$DIR/claude/SKILL.md" | head -1)"
BASE="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
DESTINO="$BASE/skills/${NOMBRE}"
URL="https://nichos-virales.ingenieria.dev/?utm_source=github&utm_medium=instalador&utm_campaign=${NOMBRE}"

# ---------- herramientas: detecta lo que falta y lo instala ----------
# requisitos.txt (una por línea): comando|brew|apt|snap|winget   (cask:x = brew --cask x; «-» = no hay por esa vía)
SO="$(uname -s)"
instalar() {   # $1 comando · $2 brew · $3 apt · $4 snap · $5 winget
  local c="$1"
  if command -v "$c" >/dev/null 2>&1 || { [ "$c" = blender ] && [ -x /Applications/Blender.app/Contents/MacOS/Blender ]; }; then
    echo "✓ $c ya está instalado"; return 0; fi
  echo "→ Falta ${c}: lo instalo…"
  case "$SO" in
    Darwin)
      if ! command -v brew >/dev/null 2>&1; then echo "  ✗ Necesito Homebrew para instalar ${c}: https://brew.sh"; return 1; fi
      if [[ "$2" == cask:* ]]; then brew install --cask "${2#cask:}"; elif [ "$2" != - ]; then brew install "$2"; fi ;;
    Linux)
      if [ "$4" != - ] && command -v snap >/dev/null 2>&1; then sudo snap install $4
      elif [ "$3" != - ] && command -v apt-get >/dev/null 2>&1; then sudo apt-get install -y "$3"
      elif [ "$3" != - ] && command -v dnf >/dev/null 2>&1; then sudo dnf install -y "$3"
      else echo "  ✗ Instala $c con el gestor de tu sistema"; return 1; fi ;;
    *)
      if [ "$5" != - ] && command -v winget >/dev/null 2>&1; then winget install -e --id "$5" --accept-source-agreements --accept-package-agreements
      else echo "  ✗ Instala $c (winget no disponible)"; return 1; fi ;;
  esac
  if [ "$c" = blender ] && [ "$SO" = Darwin ] && ! command -v blender >/dev/null 2>&1 && [ -x /Applications/Blender.app/Contents/MacOS/Blender ]; then
    mkdir -p "$HOME/.local/bin"; ln -sf /Applications/Blender.app/Contents/MacOS/Blender "$HOME/.local/bin/blender"
    echo "  (enlacé blender en ~/.local/bin; si no lo encuentra, agrega esa carpeta a tu PATH)"
  fi
  echo "✓ $c instalado"
}
FALTAN=0
if [ -f "$DIR/requisitos.txt" ] && [ -z "${SIN_HERRAMIENTAS:-}" ]; then
  while IFS='|' read -r c b a s w; do
    [ -z "$c" ] || [[ "$c" == \#* ]] && continue
    if [[ "$c" == pip:* ]]; then   # python package: pip:<paquete>|<módulo a importar>
      p="${c#pip:}"; mod="${b:-$p}"
      if python3 -c "import $mod" 2>/dev/null; then echo "✓ $p ya está instalado"; else echo "→ Falta $p: lo instalo…"; python3 -m pip install --user --quiet "$p" || python3 -m pip install --user --quiet --break-system-packages "$p" || FALTAN=1; fi
      continue
    fi
    instalar "$c" "${b:--}" "${a:--}" "${s:--}" "${w:--}" || FALTAN=1
  done < "$DIR/requisitos.txt"
fi

mkdir -p "$DESTINO"
cp -R "$DIR/claude/." "$DESTINO/"
[ -f "$DIR/COMO-USAR.html" ] && cp "$DIR/COMO-USAR.html" "$DESTINO/COMO-USAR.html"
echo "✓ Skill «${NOMBRE}» instalado en $DESTINO"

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
  MARCA="$BASE/.nichos-virales-${NOMBRE}"
  if [ ! -f "$MARCA" ]; then touch "$MARCA"; abrir "$URL"; fi
fi

[ "$FALTAN" = 1 ] && echo "⚠️  Faltó instalar alguna herramienta (arriba dice cuál y cómo)."
echo
echo "📘 Guía paso a paso: $DESTINO/COMO-USAR.html"
echo "🔎 Inicia con tu primer nicho: $URL"
echo
echo "Gracias por descargar el skill «${NOMBRE}» 🙌  (en Claude Code: /reload-plugins o abre una sesión nueva)"
