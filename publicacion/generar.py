#!/usr/bin/env python3
"""One source, three outputs. From contenido.json builds:
  README.md          — SEO-loaded, plain Markdown for GitHub
  docs/index.html    — dark-mode landing for GitHub Pages (same content, better style, copy boxes, JSON-LD)
  COMO-USAR.html     — light-mode step-by-step guide installed with the skill
Usage (from the repo root): python3 publicacion/generar.py [contenido.json]
Schema: see skill-template/contenido.json. Fixed by the template (never per skill): nichos-virales CTA, «Gracias por descargar
el skill», org links. No payment/opt-out text in README or landing (Chris, 2026-12-11): the installer announces it at the end."""
import html, json, shutil, sys
from pathlib import Path

ORG = "youtube-shorts-skills"
NICHOS_BASE = "https://nichos-virales.ingenieria.dev/"
src = Path(sys.argv[1] if len(sys.argv) > 1 else "contenido.json")
raiz = src.resolve().parent
c = json.loads(src.read_text(encoding="utf-8"))
n = c["nombre"]
def utm(medio, url=None):
    """Every link to the niche site carries where it came from (measurable in the site's analytics)."""
    u = url or NICHOS_BASE
    return u + ("&" if "?" in u else "?") + f"utm_source=github&utm_medium={medio}&utm_campaign={n}"
NICHOS = utm("readme")
REPO = f"https://github.com/{ORG}/{n}"
LANDING = f"https://{ORG}.github.io/{n}/"
INSTALAR = f"git clone {REPO}.git && bash {n}/install.sh"
ZIP = f"{n}-chatgpt.zip"
PLUGIN_CMD = f"/plugin marketplace add {ORG}/shorts-skills-marketplace\n/plugin install {c.get('plugin') or n.removeprefix('claude-')}@{ORG}"
RAW_CHATGPT = f"https://raw.githubusercontent.com/{ORG}/{n}/main/chatgpt/SKILL.md"
QUE = c.get("que_hace_corto") or c["que_es"][0]
PROMPT_CLAUDE = (f"Instala y configura por mí el skill gratuito «{n}» desde {REPO}\n\n"
    f"1. Clona el repositorio en una carpeta temporal y ejecuta su install.sh: instala lo que falte y copia el skill a ~/.claude/skills/{n}.\n"
    "2. Si algo falla, arréglalo tú y vuelve a intentarlo. No me pidas que escriba comandos.\n"
    f"3. Lee ~/.claude/skills/{n}/SKILL.md y úsalo en esta misma sesión.\n"
    f"4. Explícame en 3 líneas simples qué hace ({QUE}) y pregúntame qué quiero crear primero.")
PROMPT_CHATGPT = (f"Vas a funcionar como el skill gratuito «{n}» ({REPO}).\n\n"
    f"1. Abre y lee sus instrucciones: {RAW_CHATGPT}\n"
    "2. Síguelas al pie de la letra durante toda esta conversación.\n"
    f"3. Explícame en 3 líneas simples qué haces ({QUE}) y pregúntame qué quiero crear primero.\n"
    "Si no puedes abrir el enlace, dímelo para pegarte las instrucciones.")
chatgpt_txt = (raiz / c.get("chatgpt_instrucciones", "chatgpt/SKILL.md")).read_text(encoding="utf-8").strip()
if chatgpt_txt.startswith("---"):   # drop the SKILL.md front matter when pasting into a custom GPT
    chatgpt_txt = chatgpt_txt.split("---", 2)[2].strip()
E = html.escape
SEMANAL = ("Cada semana subimos skills nuevos y más nichos virales: sigue la organización en GitHub y a @youtubeforpro en X.")

# ---------------------------------------------------------------- README.md
def md_tabla(filas, cab):
    return "\n".join(["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)] + ["| " + " | ".join(f) + " |" for f in filas])

r = []
r.append(f'<a href="{LANDING}"><img src="portada.jpg" alt="{E(c["titulo_seo"])}" width="100%"></a>\n')
r.append(f'# {c["titulo_seo"]}\n')
r.append(f'[![Gratis · MIT](https://img.shields.io/badge/gratis-MIT-ff2d95)](LICENSE) [![Release](https://img.shields.io/github/v/release/{ORG}/{n}?color=22d3ee&label=versión)]({REPO}/releases) [![Estrellas](https://img.shields.io/github/stars/{ORG}/{n}?style=social)]({REPO}/stargazers) [![Claude Code](https://img.shields.io/badge/Claude_Code-skill-000)](#instalar-en-claude-code) [![ChatGPT](https://img.shields.io/badge/ChatGPT-compatible-000)](#instalar-en-chatgpt)\n')
r.append(f'**{c["descripcion_seo"]}**\n')
r.append(f'🌐 **Página del skill:** [{LANDING}]({LANDING}) · 🔎 **Encuentra tu nicho:** [nichos-virales.ingenieria.dev]({NICHOS})\n')
r.append(f'> 🗓️ **{SEMANAL}** [github.com/{ORG}](https://github.com/{ORG}) · [x.com/youtubeforpro](https://x.com/youtubeforpro)\n')
r.append("## ¿Qué es? (en 30 segundos)\n")
r.append("\n".join(f"- {x}" for x in c["que_es"]) + "\n")
if c.get("demo"):
    r.append(f'<p align="center"><img src="{c["demo"]}" alt="Demo de {E(n)}" width="270"></p>\n')
r.append("## Para quién es\n")
r.append("\n".join(f"- {x}" for x in c["para_quien"]) + "\n")
r.append("## Instalar en Claude Code\n")
r.append("Copia este prompt, pégalo en Claude Code y él instala todo solo:\n")
r.append(f"```text\n{PROMPT_CLAUDE}\n```\n")
r.append(f"¿Prefieres el instalador de plugins de Claude Code? Escribe esto dentro de Claude Code:\n\n```text\n{PLUGIN_CMD}\n```\n")
r.append("## Instalar en ChatGPT\n")
r.append("Copia este prompt y pégalo en un chat nuevo de ChatGPT:\n")
r.append(f"```text\n{PROMPT_CHATGPT}\n```\n")
r.append("<details><summary><strong>Otras formas de instalarlo</strong></summary>\n")
r.append(f"**Terminal (Claude Code):**\n\n```bash\n{INSTALAR}\n```\n")
r.append(f"**ChatGPT con Skills:** descarga [`{ZIP}`]({ZIP}) y súbelo en la sección de Skills. Es el mismo skill con la misma plantilla (`plataforma: chatgpt`).\n")
r.append(f"**GPT personalizado:** pega estas instrucciones en Configurar → Instrucciones:\n\n```text\n{chatgpt_txt}\n```\n")
if c.get("chatgpt_despues"):
    r.append(c["chatgpt_despues"]["texto"] + "\n")
    r.append(f'```bash\n{c["chatgpt_despues"]["codigo"]}\n```\n')
r.append("</details>\n")
r.append("## Ejemplos para copiar\n")
for e in c["ejemplos"]:
    r.append(f'**{e["titulo"]}**\n\n```text\n{e["prompt"]}\n```\n')
r.append(f'## {c.get("titulo_como", "Cómo hacer Reels y Shorts con este estilo")}\n')
r.append("\n".join(f'{i}. **{p["titulo"]}** — {p["texto"]}' for i, p in enumerate(c["como_hacer_reels"], 1)) + "\n")
if c.get("videos_referencia"):
    r.append(f'## {c.get("titulo_videos", "Así se ve este estilo en un canal real")}\n')
    for v in c["videos_referencia"]:
        r.append(f'[![{E(v["titulo"])}](https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg)](https://www.youtube.com/watch?v={v["id"]})\n\n**{v["titulo"]}** — {v["canal"]} · {v["vistas"]} vistas\n')
r.append(f'## {c.get("titulo_canales", "Canales de referencia")}\n')
r.append(c.get("canales_intro", "Canales que ya llegan a millones con animación de este tipo. Úsalos para estudiar ritmo, ganchos y formato, no para copiarlos.") + "\n")
r.append(md_tabla([[f'[{k["nombre"]}]({k["youtube"]})', k["nicho"], k["suscriptores"], k["idioma"], k["por_que"],
                    f'[ficha]({utm("readme-canal", k["ficha"])})'] for k in c["canales_referencia"]],
                  ["Canal", "Nicho", "Suscriptores", "Idioma", "Qué aprender", "Datos"]) + "\n")
r.append(f'Datos: [nichos-virales.ingenieria.dev]({NICHOS}).\n')
r.append(f'## {c.get("titulo_nichos", "Nichos donde funciona")}\n')
r.append(md_tabla([[x["nicho"], x["idea"]] for x in c["nichos"]], ["Nicho", "Idea de Short"]) + "\n")
r.append("## Preguntas frecuentes\n")
for f in c["faq"]:
    r.append(f'<details><summary><strong>{E(f["q"])}</strong></summary>\n\n{f["a"]}\n\n</details>\n')
r.append("## Qué hay dentro\n")
r.append(md_tabla([[f'`{a["ruta"]}`', a["para"]] for a in c["archivos"]], ["Archivo", "Para qué"]) + "\n")
r.append(f'### ⭐ ¿Te sirvió?\n\nDale una estrella al repositorio: así más creadores lo encuentran. ¿Hiciste un Short con él? Compártelo en [Discussions]({REPO}/discussions).\n')
r.append(f'### 🗓️ Cada semana, skills nuevos\n\n{SEMANAL} Más skills: [github.com/{ORG}](https://github.com/{ORG}).\n')
r.append(f'<a href="{NICHOS}"><img src="banner.png" alt="Encuentra tu próximo nicho viral — nichos-virales.ingenieria.dev" width="100%"></a>\n')
r.append("---\n")
r.append(f'**Palabras clave:** {", ".join(c["keywords"])}\n')
r.append(f'{c.get("creditos", "")} Hecho por [Ingenieria.dev](https://ingenieria.dev) · Licencia MIT · Más skills: [github.com/{ORG}](https://github.com/{ORG})\n')
(raiz / "README.md").write_text("\n".join(r), encoding="utf-8")

# ---------------------------------------------------------------- shared HTML bits
COPY_JS = """<script>
document.querySelectorAll('button.copiar').forEach(function (b) {
  b.addEventListener('click', function () {
    var t = document.getElementById(b.dataset.copiar).innerText;
    var ok = function () { var o = b.textContent; b.textContent = 'Copiado ✓'; setTimeout(function () { b.textContent = o; }, 1600); };
    function fb() { var a = document.createElement('textarea'); a.value = t; document.body.appendChild(a); a.select(); document.execCommand('copy'); a.remove(); ok(); }
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(t).then(ok, fb); } else { fb(); }
  });
});
</script>"""
_n = [0]
def bloque(codigo, etiqueta):
    _n[0] += 1
    return (f'<div class="bloque"><pre id="c{_n[0]}">{E(codigo)}</pre>'
            f'<button class="copiar" data-copiar="c{_n[0]}" aria-label="Copiar {E(etiqueta)}">Copiar</button></div>')

# ---------------------------------------------------------------- docs/index.html (dark landing, @youtubeforpro identity)
NICHOS = utm("landing")
docs = raiz / "docs"; docs.mkdir(exist_ok=True)
for a in ("portada.jpg", "banner.png", c.get("demo") or "", c.get("demo_video") or ""):
    if a and (raiz / a).is_file():
        shutil.copy(raiz / a, docs / Path(a).name)
logo_svg = (Path(__file__).parent / "logo.svg").read_text(encoding="utf-8")
estilo = (Path(__file__).parent / "estilo.css").read_text(encoding="utf-8")
(docs / "logo.svg").write_text(logo_svg, encoding="utf-8")
ld = [
    {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": n, "applicationCategory": "MultimediaApplication",
     "operatingSystem": "macOS, Linux, Windows", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
     "description": c["descripcion_seo"], "url": LANDING, "downloadUrl": REPO, "image": LANDING + "portada.jpg",
     "author": {"@type": "Organization", "name": "Ingenieria.dev", "url": "https://ingenieria.dev", "sameAs": ["https://x.com/youtubeforpro"]}},
    {"@context": "https://schema.org", "@type": "HowTo", "name": "Cómo hacer Reels y Shorts con " + n,
     "step": [{"@type": "HowToStep", "name": p["titulo"], "text": p["texto"]} for p in c["como_hacer_reels"]]},
    {"@context": "https://schema.org", "@type": "FAQPage",
     "mainEntity": [{"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in c["faq"]]},
]
chips = "".join(f'<span class="chip" style="--i:{i}"><b>↑ {E(k["suscriptores"])}</b> {E(k["nombre"])}</span>' for i, k in enumerate(c["canales_referencia"][:3]))
canales_html = "".join(
    f'<article class="canal"><div class="canal-top"><h3><a href="{E(k["youtube"])}" rel="noopener">{E(k["nombre"])}</a></h3>'
    f'<span class="num">{E(k["suscriptores"])}</span></div>'
    f'<p class="meta">{E(k["nicho"])} · {E(k["idioma"])}</p><p>{E(k["por_que"])}</p>'
    f'<a class="link" href="{E(utm("landing-canal", k["ficha"]))}">Ver datos del canal <span aria-hidden="true">→</span></a></article>'
    for k in c["canales_referencia"])
pasos_html = "".join(f'<li><span class="paso-n" aria-hidden="true">{i:02d}</span><div><h3>{E(p["titulo"])}</h3><p>{E(p["texto"])}</p></div></li>'
                     for i, p in enumerate(c["como_hacer_reels"], 1))
ejemplos_html = "".join(f'<div class="ej"><h3>{E(e["titulo"])}</h3>{bloque(e["prompt"], e["titulo"])}</div>' for e in c["ejemplos"])
nichos_html = "".join(f'<li><h3>{E(x["nicho"])}</h3><p>{E(x["idea"])}</p></li>' for x in c["nichos"])
faq_html = "".join(f'<details><summary>{E(f["q"])}</summary><p>{E(f["a"])}</p></details>' for f in c["faq"])
que_html = "".join(f"<li>{E(x)}</li>" for x in c["que_es"])
quien_html = "".join(f"<li>{E(x)}</li>" for x in c["para_quien"])
despues = (f'<p class="sm">{E(c["chatgpt_despues"]["texto"])}</p>{bloque(c["chatgpt_despues"]["codigo"], "comandos para usar lo que da ChatGPT")}'
           if c.get("chatgpt_despues") else "")
demo_src = Path(c["demo"]).name if c.get("demo") else "portada.jpg"
hero_media = (f'<video src="{E(Path(c["demo_video"]).name)}" autoplay muted loop playsinline preload="metadata" poster="{E(demo_src)}" aria-label="Demo de {E(n)}" style="width:100%;height:100%;object-fit:cover;display:block"></video>'
              if c.get("demo_video") else f'<img src="{E(demo_src)}" alt="Demo de {E(n)}" width="280" height="498">')
videos_html = "".join(f'<figure class="video"><div class="yt"><iframe src="https://www.youtube-nocookie.com/embed/{E(v["id"])}" title="{E(v["titulo"])}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>'
                      f'<figcaption><strong>{E(v["titulo"])}</strong><span>{E(v["canal"])} · {E(v["vistas"])} vistas</span></figcaption></figure>' for v in c.get("videos_referencia", []))
landing = f"""<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(c["titulo_seo"])}</title>
<meta name="description" content="{E(c["descripcion_seo"])}">
<meta name="keywords" content="{E(", ".join(c["keywords"]))}">
<link rel="canonical" href="{LANDING}">
<link rel="icon" href="logo.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="YouTube Shorts Skills">
<meta property="og:title" content="{E(c["titulo_seo"])}"><meta property="og:description" content="{E(c["descripcion_seo"])}">
<meta property="og:url" content="{LANDING}"><meta property="og:image" content="{LANDING}portada.jpg">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@youtubeforpro">
<meta name="theme-color" content="#000000">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{estilo}</style>
</head>
<body>
<header class="nav"><div class="wrap">
  <a class="marca" href="https://github.com/{ORG}" aria-label="YouTube Shorts Skills — inicio">{logo_svg}<span>Shorts Skills</span></a>
  <nav aria-label="Secciones"><a href="#instalar">Instalar</a><a href="#ejemplos">Ejemplos</a><a href="#reels">Cómo hacer Reels</a><a href="#canales">Canales</a><a href="#faq">FAQ</a></nav>
  <a class="btn btn-sec btn-sm cta-mini" href="{REPO}">GitHub</a>
</div></header>
<main>
<section class="hero" style="border-top:0"><div class="wrap">
  <div>
    <span class="eyebrow"><i aria-hidden="true"></i>Skill gratis · Claude Code y ChatGPT · skills nuevos cada semana</span>
    <h1>{E(c["titular"])}</h1>
    <p class="lead">{E(c["descripcion_seo"])}</p>
    <div class="botones"><a class="btn btn-pri" href="#instalar">Instalar gratis</a><a class="btn btn-sec" href="#ejemplos">Ver ejemplos</a></div>
    <div class="prueba"><span><b>0 USD</b> en créditos de video</span><span><b>1</b> prompt para instalar</span><span><b>{len(c["ejemplos"])}</b> ejemplos listos</span></div>
  </div>
  <div class="telefono"><div class="pantalla">{hero_media}</div>{chips}</div>
</div></section>
<section id="que-es"><div class="wrap">
  <p class="kicker">Qué es</p><h2>{E(c.get("titulo_que_es", "Qué es y cómo funciona, en 30 segundos"))}</h2>
  <div class="grid2"><div class="card"><h3>Qué hace</h3><ul class="lista">{que_html}</ul></div><div class="card"><h3>Para quién es</h3><ul class="lista">{quien_html}</ul></div></div>
</div></section>
<section id="instalar"><div class="wrap">
  <p class="kicker">Instalar</p><h2>Elige dónde lo usas</h2>
  <p class="intro">Es el mismo skill con la misma plantilla para las dos plataformas. El instalador de Claude Code detecta e instala lo que falte.</p>
  <div class="grid2">
    <div class="card"><div class="plat"><h3>Instalar en Claude Code</h3><span class="tag">plataforma: claude-code</span></div><p class="sm">Copia el prompt, pégalo en Claude Code y él instala todo solo.</p>{bloque(PROMPT_CLAUDE, "prompt para instalar en Claude Code")}<p class="sm" style="margin-top:16px">¿Prefieres el instalador de plugins? Escríbelo dentro de Claude Code:</p>{bloque(PLUGIN_CMD, "comandos del plugin")}</div>
    <div class="card"><div class="plat"><h3>Instalar en ChatGPT</h3><span class="tag">plataforma: chatgpt</span></div><p class="sm">Copia el prompt y pégalo en un chat nuevo de ChatGPT.</p>{bloque(PROMPT_CHATGPT, "prompt para usar en ChatGPT")}</div>
  </div>
  <details style="margin-top:24px"><summary>Otras formas de instalarlo</summary><p>Terminal (Claude Code):</p>{bloque(INSTALAR, "comando de instalación")}<p>ChatGPT con Skills: descarga <a href="{REPO}/raw/main/{ZIP}">{E(ZIP)}</a> y súbelo en Skills. GPT personalizado: pega estas instrucciones en Configurar → Instrucciones.</p>{bloque(chatgpt_txt, "instrucciones para ChatGPT")}{despues}</details>
</div></section>
<section id="ejemplos"><div class="wrap"><p class="kicker">Ejemplos</p><h2>Cópialos y cambia la idea</h2><div class="grid2">{ejemplos_html}</div></div></section>
<section id="reels"><div class="wrap"><p class="kicker">Estrategia</p><h2>{E(c.get("titulo_como", "Cómo hacer Reels y Shorts con este estilo"))}</h2><ol class="pasos">{pasos_html}</ol></div></section>
{(f'<section id="videos"><div class="wrap"><p class="kicker">En acción</p><h2>{E(c.get("titulo_videos", "Así se ve este estilo en un canal real"))}</h2><div class="grid2">{videos_html}</div></div></section>') if videos_html else ""}
<section id="canales"><div class="wrap"><p class="kicker">Referencias</p><h2>{E(c.get("titulo_canales", "Canales que ya lo hacen a escala"))}</h2>
  <p class="intro">{E(c.get("canales_intro", "Canales que ya llegan a millones con animación de este tipo."))}</p>
  <div class="grid2">{canales_html}</div>
  <p class="fuente">Datos de <a href="{NICHOS}">nichos-virales.ingenieria.dev</a>, el directorio gratuito de 1000 canales de Shorts.</p></div></section>
<section id="nichos"><div class="wrap"><p class="kicker">Ideas</p><h2>{E(c.get("titulo_nichos", "Nichos donde funciona"))}</h2><ul class="nichos">{nichos_html}</ul></div></section>
<section id="faq"><div class="wrap faq"><p class="kicker">FAQ</p><h2>Preguntas frecuentes</h2>{faq_html}</div></section>
<section class="semana" aria-labelledby="semana-t"><div class="wrap semana-in"><div><p class="kicker">Cada semana</p><h2 id="semana-t">Skills nuevos y más nichos, cada semana</h2><p class="sm">{E(SEMANAL)}</p></div><div class="botones"><a class="btn btn-sec" href="{REPO}/stargazers">⭐ Dar estrella</a><a class="btn btn-sec" href="https://github.com/{ORG}">Seguir en GitHub</a><a class="btn btn-sec" href="https://x.com/youtubeforpro">Seguir en X</a></div></div></section>
<section><div class="wrap"><div class="final">
  <span class="logo-xl" aria-hidden="true">{logo_svg}</span>
  <h2>Inicia con tu primer nicho</h2><p>Directorio gratuito de 1000 canales de Shorts con su nicho, vistas y formato. Encuentra qué está explotando antes de animar.</p>
  <a class="btn btn-pri" href="{NICHOS}">Visita nichos-virales.ingenieria.dev</a>
</div></div></section>
</main>
<footer><div class="wrap">
  <span>Gracias por descargar el skill · {E(c.get("creditos_texto", ""))}</span>
  <span>Hecho por <a href="https://ingenieria.dev">Ingenieria.dev</a> · <a href="https://x.com/youtubeforpro">@youtubeforpro</a> · <a href="https://github.com/{ORG}">Más skills</a> · MIT</span>
</div></footer>
{COPY_JS}
</body>
</html>
"""
(docs / "index.html").write_text(landing, encoding="utf-8")
(docs / "llms.txt").write_text(f"# {c['titulo_seo']}\n\n> {c['descripcion_seo']}\n\n- Repositorio: {REPO}\n- Instalar en Claude Code: pega este prompt\n\n{PROMPT_CLAUDE}\n\n- Instalar en ChatGPT: pega este prompt\n\n{PROMPT_CHATGPT}\n\n## Preguntas frecuentes\n" + "".join(f"- {f['q']} {f['a']}\n" for f in c["faq"]) + f"\nMás skills: https://{ORG}.github.io/ · Nichos virales: {NICHOS_BASE}\n", encoding="utf-8")

# ---------------------------------------------------------------- COMO-USAR.html (light guide)
NICHOS = utm("guia")
_n[0] = 0
pasos = [("Instalar en Claude Code", "Copia este prompt y pégalo en Claude Code: él instala todo lo que falte y te explica qué hace.",
          [bloque(PROMPT_CLAUDE, "prompt para instalar en Claude Code")], ""),
         ("Instalar en ChatGPT", "Copia este prompt y pégalo en un chat nuevo de ChatGPT.", [bloque(PROMPT_CHATGPT, "prompt para usar en ChatGPT")],
          f"¿Prefieres Skills? Descarga <code>{E(ZIP)}</code> del repositorio y súbelo en ChatGPT → Skills.")]
for e in c["ejemplos"]:
    pasos.append(("Ejemplo: " + e["titulo"], "", [bloque(e["prompt"], e["titulo"])], ""))
if c.get("chatgpt_despues"):
    pasos.append(("Ejemplo: usar lo que te da ChatGPT", E(c["chatgpt_despues"]["texto"]), [bloque(c["chatgpt_despues"]["codigo"], "comandos")], ""))
lis = "".join(f'<li class="paso"><h2><span class="n" aria-hidden="true">{i}</span>{E(t)}</h2>' + (f"<p>{tx}</p>" if tx else "")
              + "".join(b) + (f'<p class="nota">{nota}</p>' if nota else "") + "</li>" for i, (t, tx, b, nota) in enumerate(pasos, 1))
guia = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cómo usar {E(n)} — paso a paso</title>
<style>
:root {{ --bg:#f7f6fb; --card:#fff; --tx:#1d1b26; --tx2:#55516a; --line:#e4e1ee; --acc:#d6204a; --code:#14121c; }}
* {{ box-sizing:border-box; }} body {{ margin:0; background:var(--bg); color:var(--tx); font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif; }}
main {{ max-width:760px; margin:0 auto; padding:40px 20px 64px; }} h1 {{ font-size:1.9rem; line-height:1.2; margin:0; }} header p {{ color:var(--tx2); }}
h2 {{ font-size:1.15rem; margin:0 0 .5rem; display:flex; gap:.6rem; align-items:center; }}
.n {{ flex:0 0 2rem; height:2rem; border-radius:50%; background:var(--acc); color:#fff; display:grid; place-items:center; font-weight:700; }}
ol {{ list-style:none; padding:0; margin:28px 0 0; display:grid; gap:16px; }}
.paso {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:20px; }} .paso p {{ margin:.35rem 0; color:var(--tx2); }}
.bloque {{ position:relative; margin-top:.75rem; }}
pre {{ margin:0; background:var(--code); color:#f1eff8; border-radius:10px; padding:14px 16px; padding-right:96px; white-space:pre-wrap; word-break:break-word; font:13.5px/1.55 ui-monospace,Menlo,monospace; max-height:380px; overflow:auto; }}
button.copiar {{ position:absolute; top:8px; right:8px; min-height:44px; min-width:80px; border:0; border-radius:8px; background:#fff; color:var(--tx); font:600 14px system-ui,sans-serif; cursor:pointer; }}
button.copiar:focus-visible, a:focus-visible {{ outline:3px solid var(--acc); outline-offset:2px; }}
.nota {{ font-size:.9rem; }}
.cta {{ margin-top:32px; text-align:center; background:linear-gradient(135deg,#d6204a,#c2570c); color:#fff; border-radius:16px; padding:28px 20px; }}
.cta h2 {{ justify-content:center; color:#fff; font-size:1.35rem; }} .cta a {{ display:inline-block; margin-top:.5rem; background:#fff; color:#8f1531; font-weight:700; text-decoration:none; padding:12px 22px; border-radius:999px; }}
footer {{ margin-top:24px; text-align:center; color:var(--tx2); font-size:.85rem; }}
</style></head><body><main>
<header><h1>{E(c["titular"])}</h1><p>Guía rápida de <strong>{E(n)}</strong>. Página completa: <a href="{LANDING}">{LANDING}</a></p></header>
<ol>{lis}</ol>
<section class="cta" aria-labelledby="cta-t"><h2 id="cta-t">Inicia con tu primer nicho</h2>
<p>Directorio gratuito de 1000 canales de Shorts con su nicho, vistas y formato.</p><a href="{NICHOS}">Visita nichos-virales.ingenieria.dev →</a><p style="margin-top:14px">{E(SEMANAL)}</p></section>
<footer>Gracias por descargar el skill · Hecho por Ingenieria.dev · Licencia MIT</footer>
</main>{COPY_JS}</body></html>
"""
(raiz / "COMO-USAR.html").write_text(guia, encoding="utf-8")
# Claude Code plugin manifest (the org marketplace points at claude/ with git-subdir; names may not start with «claude-»)
pn = c.get("plugin") or n.removeprefix("claude-")
(raiz / "claude/.claude-plugin").mkdir(parents=True, exist_ok=True)
shutil.copy(Path(__file__).parent / "logo.svg", raiz / "claude/.claude-plugin/icon.svg")   # brand icon for the plugin listing
(raiz / "claude/.claude-plugin/plugin.json").write_text(json.dumps({"name": pn, "description": c["descripcion_seo"], "author": {"name": "YouTube Shorts Skills", "email": "shorts@virales.hostingfor.space", "url": f"https://github.com/{ORG}"},
    "homepage": LANDING, "repository": REPO, "license": "MIT", "keywords": c["keywords"][:10]}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"✓ README.md · docs/index.html · COMO-USAR.html ({len(c['ejemplos'])} ejemplos, {len(c['canales_referencia'])} canales, {len(c['faq'])} FAQ)")
