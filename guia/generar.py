#!/usr/bin/env python3
"""Genera COMO-USAR.html (modo claro) desde guia.json con la plantilla de la organización.
Uso: python3 guia/generar.py guia/guia.json COMO-USAR.html
guia.json: {"nombre","titulo","subtitulo","pasos":[{"titulo","texto","bloques":[{"codigo","etiqueta"}],"nota"}]}
«texto» y «nota» aceptan HTML simple (<a>, <code>, <strong>); «codigo» va escapado y con botón Copiar.
El cierre «Inicia con tu primer nicho → nichos-virales.ingenieria.dev» y «Gracias por descargar el skill» son fijos."""
import html, json, sys
from pathlib import Path
src, dst = sys.argv[1], sys.argv[2]
g = json.loads(Path(src).read_text(encoding="utf-8"))
plantilla = (Path(__file__).parent / "plantilla.html").read_text(encoding="utf-8")
pasos, n_bloque = [], 0
for i, p in enumerate(g["pasos"], 1):
    partes = [f'    <li class="paso">\n      <h2><span class="n" aria-hidden="true">{i}</span>{html.escape(p["titulo"])}</h2>']
    if p.get("texto"):
        partes.append(f'      <p>{p["texto"]}</p>')
    for b in p.get("bloques", []):
        n_bloque += 1
        partes.append(f'      <div class="bloque"><pre id="c{n_bloque}">{html.escape(b["codigo"])}</pre>'
                      f'<button class="copiar" data-copiar="c{n_bloque}" aria-label="Copiar {html.escape(b.get("etiqueta", "bloque"))}">Copiar</button></div>')
    if p.get("nota"):
        partes.append(f'      <p class="nota">{p["nota"]}</p>')
    partes.append("    </li>")
    pasos.append("\n".join(partes))
out = (plantilla.replace("{{NOMBRE}}", html.escape(g["nombre"])).replace("{{TITULO}}", html.escape(g["titulo"]))
       .replace("{{SUBTITULO}}", g["subtitulo"]).replace("{{PASOS}}", "\n\n".join(pasos)))
Path(dst).write_text(out, encoding="utf-8")
print(f"✓ {dst} · {len(pasos)} pasos · {n_bloque} bloques para copiar")
