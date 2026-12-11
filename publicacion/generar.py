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
NICHOS = "https://nichos-virales.ingenieria.dev/"
src = Path(sys.argv[1] if len(sys.argv) > 1 else "contenido.json")
raiz = src.resolve().parent
c = json.loads(src.read_text(encoding="utf-8"))
n = c["nombre"]
REPO = f"https://github.com/{ORG}/{n}"
LANDING = f"https://{ORG}.github.io/{n}/"
INSTALAR = f"git clone {REPO}.git && bash {n}/install.sh"
ZIP = f"{n}-chatgpt.zip"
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
r.append(f"```bash\n{INSTALAR}\n```\n")
r.append(c.get("nota_instalar", "Instala solo lo que falte, copia el skill a `~/.claude/skills/` y te deja la guía `COMO-USAR.html`. "
                                "Luego abre una sesión nueva de Claude Code.") + "\n")
r.append("## Instalar en ChatGPT\n")
r.append(f"El mismo skill, con la misma plantilla, en `chatgpt/` (`plataforma: chatgpt`; el de Claude dice `plataforma: claude-code`).\n")
r.append(f"1. Descarga [`{ZIP}`]({ZIP}) y súbelo en ChatGPT en la sección de **Skills**.\n"
         "2. Si tu cuenta aún no tiene Skills, pega estas instrucciones en un GPT personalizado (Configurar → Instrucciones):\n")
r.append(f"```text\n{chatgpt_txt}\n```\n")
if c.get("chatgpt_despues"):
    r.append(c["chatgpt_despues"]["texto"] + "\n")
    r.append(f'```bash\n{c["chatgpt_despues"]["codigo"]}\n```\n')
r.append("## Ejemplos para copiar\n")
for e in c["ejemplos"]:
    r.append(f'**{e["titulo"]}**\n\n```text\n{e["prompt"]}\n```\n')
r.append(f'## Cómo hacer Reels y Shorts con este estilo\n')
r.append("\n".join(f'{i}. **{p["titulo"]}** — {p["texto"]}' for i, p in enumerate(c["como_hacer_reels"], 1)) + "\n")
r.append("## Canales de referencia\n")
r.append(c.get("canales_intro", "Canales que ya llegan a millones con animación de este tipo. Úsalos para estudiar ritmo, ganchos y formato, no para copiarlos.") + "\n")
r.append(md_tabla([[f'[{k["nombre"]}]({k["youtube"]})', k["nicho"], k["suscriptores"], k["idioma"], k["por_que"],
                    f'[ficha]({k["ficha"]})'] for k in c["canales_referencia"]],
                  ["Canal", "Nicho", "Suscriptores", "Idioma", "Qué aprender", "Datos"]) + "\n")
r.append(f'Datos: [nichos-virales.ingenieria.dev]({NICHOS}).\n')
r.append("## Nichos donde funciona\n")
r.append(md_tabla([[x["nicho"], x["idea"]] for x in c["nichos"]], ["Nicho", "Idea de Short"]) + "\n")
r.append("## Preguntas frecuentes\n")
for f in c["faq"]:
    r.append(f'<details><summary><strong>{E(f["q"])}</strong></summary>\n\n{f["a"]}\n\n</details>\n')
r.append("## Qué hay dentro\n")
r.append(md_tabla([[f'`{a["ruta"]}`', a["para"]] for a in c["archivos"]], ["Archivo", "Para qué"]) + "\n")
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
docs = raiz / "docs"; docs.mkdir(exist_ok=True)
for a in ("portada.jpg", "banner.png", c.get("demo") or ""):
    if a and (raiz / a).is_file():
        shutil.copy(raiz / a, docs / Path(a).name)
logo_svg = (Path(__file__).parent / "logo.svg").read_text(encoding="utf-8")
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
    f'<a class="link" href="{E(k["ficha"])}">Ver datos del canal <span aria-hidden="true">→</span></a></article>'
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
:root {{
  color-scheme: dark;
  --bg:#000; --s1:#0d0d12; --s2:#15151c; --line:rgba(255,255,255,.08); --line2:rgba(255,255,255,.14);
  --tx:#f5f5f7; --tx2:#a7a7b3; --pink:#ff2d95; --cyan:#22d3ee; --grad:linear-gradient(100deg,#ff2d95,#22d3ee);
  --r1:10px; --r2:16px; --r3:24px;
  --font:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
}}
* {{ box-sizing:border-box; }}
html {{ background:var(--bg); scroll-behavior:smooth; }}
body {{ margin:0; color:var(--tx); font:16px/1.6 var(--font); -webkit-font-smoothing:antialiased; }}
::selection {{ background:var(--pink); color:#fff; }}
a {{ color:var(--tx); }}
:focus-visible {{ outline:2px solid var(--cyan); outline-offset:3px; border-radius:8px; }}
.wrap {{ max-width:1120px; margin:0 auto; padding:0 24px; }}
/* nav */
.nav {{ position:sticky; top:0; z-index:10; background:rgba(0,0,0,.82); backdrop-filter:saturate(1.4) blur(12px); border-bottom:1px solid var(--line); }}
.nav .wrap {{ display:flex; align-items:center; gap:24px; height:64px; }}
.marca {{ display:flex; align-items:center; gap:10px; text-decoration:none; font-weight:700; letter-spacing:-.01em; margin-right:auto; white-space:nowrap; }}
.marca svg {{ width:32px; height:32px; flex:none; }}
.nav nav {{ display:flex; gap:20px; overflow-x:auto; }}
.nav nav a {{ color:var(--tx2); text-decoration:none; font-size:14px; white-space:nowrap; padding:8px 0; }}
.nav .cta-mini {{ flex:none; }}
/* buttons */
.btn {{ display:inline-flex; align-items:center; justify-content:center; gap:8px; min-height:48px; padding:0 22px; border-radius:999px; font-weight:600; font-size:15px; text-decoration:none; white-space:nowrap; }}
.btn-pri {{ background:var(--grad); color:#fff; }}
.btn-sec {{ border:1px solid var(--line2); color:var(--tx); background:transparent; }}
.btn-sm {{ min-height:40px; padding:0 16px; font-size:14px; }}
/* hero */
.hero {{ padding:96px 0 72px; }}
.hero .wrap {{ display:grid; grid-template-columns:1.15fr .85fr; gap:64px; align-items:center; }}
.eyebrow {{ display:inline-flex; gap:8px; align-items:center; font-size:13px; font-weight:600; color:var(--tx2); border:1px solid var(--line2); border-radius:999px; padding:6px 14px; margin-bottom:24px; }}
.eyebrow i {{ width:8px; height:8px; border-radius:50%; background:var(--pink); }}
h1 {{ font-size:clamp(40px,6vw,68px); line-height:1.02; letter-spacing:-.035em; font-weight:800; margin:0 0 24px; text-transform:uppercase; }}
h1 .acento {{ color:var(--pink); }}
.lead {{ font-size:19px; color:var(--tx2); max-width:56ch; margin:0 0 32px; }}
.botones {{ display:flex; gap:12px; flex-wrap:wrap; }}
.prueba {{ display:flex; gap:24px; margin-top:40px; color:var(--tx2); font-size:14px; flex-wrap:wrap; }}
.prueba b {{ color:var(--tx); font-variant-numeric:tabular-nums; }}
.telefono {{ position:relative; justify-self:center; }}
.telefono .pantalla {{ width:280px; aspect-ratio:9/16; border-radius:36px; border:8px solid #1d1d26; overflow:hidden; background:var(--s1);
  box-shadow:0 0 0 1px var(--line2), 0 30px 80px rgba(255,45,149,.18); }}
.telefono img {{ width:100%; height:100%; object-fit:cover; display:block; }}
.chip {{ position:absolute; font-size:13px; background:rgba(13,13,18,.92); border:1px solid var(--line2); border-radius:12px; padding:8px 12px; white-space:nowrap; }}
.chip b {{ color:var(--cyan); font-variant-numeric:tabular-nums; margin-right:4px; }}
.chip:nth-of-type(1) {{ top:12%; left:-46%; }} .chip:nth-of-type(2) {{ top:46%; right:-40%; }} .chip:nth-of-type(3) {{ bottom:10%; left:-38%; }}
/* sections */
section {{ padding:96px 0; border-top:1px solid var(--line); }}
.kicker {{ font-size:13px; font-weight:600; letter-spacing:.08em; text-transform:uppercase; color:var(--cyan); margin:0 0 12px; }}
h2 {{ font-size:clamp(30px,4vw,44px); line-height:1.08; letter-spacing:-.025em; font-weight:800; margin:0 0 16px; }}
.intro {{ color:var(--tx2); font-size:17px; max-width:64ch; margin:0 0 40px; }}
h3 {{ font-size:17px; line-height:1.3; margin:0 0 8px; font-weight:700; letter-spacing:-.01em; }}
.sm {{ color:var(--tx2); font-size:15px; margin:0 0 12px; }}
.grid2 {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:24px; align-items:start; }}
.grid3 {{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:16px; }}
.card {{ background:var(--s1); border:1px solid var(--line); border-radius:var(--r3); padding:32px; min-width:0; }}
ul.lista {{ list-style:none; padding:0; margin:0; display:grid; gap:14px; }}
ul.lista li {{ padding-left:28px; position:relative; color:var(--tx2); }}
ul.lista li::before {{ content:""; position:absolute; left:0; top:.55em; width:12px; height:12px; border-radius:4px; background:var(--grad); }}
.plat {{ display:flex; align-items:center; gap:10px; margin-bottom:8px; }}
.plat .tag {{ font-size:12px; font-weight:600; color:var(--tx2); border:1px solid var(--line2); border-radius:999px; padding:2px 10px; }}
/* code */
.bloque {{ position:relative; margin:12px 0 0; }}
pre {{ margin:0; background:#06060a; color:#e9e9f1; border:1px solid var(--line); border-radius:var(--r2); padding:16px 18px; padding-right:96px;
  white-space:pre-wrap; word-break:break-word; font:13.5px/1.6 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; max-height:360px; overflow:auto; }}
button.copiar {{ position:absolute; top:10px; right:10px; min-height:36px; min-width:76px; padding:0 12px; border-radius:var(--r1); border:1px solid var(--line2);
  background:var(--s2); color:var(--tx); font:600 13px var(--font); cursor:pointer; }}
.ej {{ background:var(--s1); border:1px solid var(--line); border-radius:var(--r3); padding:24px; min-width:0; }}
/* steps */
ol.pasos {{ list-style:none; padding:0; margin:0; display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:16px; }}
ol.pasos li {{ display:flex; gap:20px; background:var(--s1); border:1px solid var(--line); border-radius:var(--r2); padding:24px; }}
.paso-n {{ font-size:28px; font-weight:800; line-height:1; color:var(--pink); font-variant-numeric:tabular-nums; flex:none; width:44px; }}
ol.pasos p, .canal p, ul.nichos p {{ margin:0; color:var(--tx2); font-size:15px; }}
/* channels */
.canal {{ background:var(--s1); border:1px solid var(--line); border-radius:var(--r2); padding:24px; display:flex; flex-direction:column; gap:8px; min-width:0; }}
.canal-top {{ display:flex; justify-content:space-between; align-items:baseline; gap:12px; }}
.canal-top h3 {{ margin:0; }} .canal-top a {{ text-decoration:none; }}
.canal .num {{ font-size:22px; font-weight:800; font-variant-numeric:tabular-nums; color:var(--cyan); white-space:nowrap; }}
.canal .meta {{ font-size:13px; }}
.link {{ margin-top:auto; padding-top:8px; font-size:14px; font-weight:600; color:var(--tx); text-decoration:none; }}
.fuente {{ color:var(--tx2); font-size:14px; margin-top:24px; }}
ul.nichos {{ list-style:none; padding:0; margin:0; display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:16px; }}
ul.nichos li {{ background:var(--s1); border:1px solid var(--line); border-radius:var(--r2); padding:24px; }}
/* faq */
.faq {{ max-width:800px; }}
details {{ border-bottom:1px solid var(--line); }}
summary {{ cursor:pointer; list-style:none; padding:20px 40px 20px 0; font-weight:600; font-size:17px; position:relative; }}
summary::-webkit-details-marker {{ display:none; }}
summary::after {{ content:"+"; position:absolute; right:4px; top:16px; font-size:24px; color:var(--tx2); }}
details[open] summary::after {{ content:"–"; }}
details p {{ color:var(--tx2); margin:0 0 20px; max-width:68ch; }}
/* final cta */
.semana-in {{ display:flex; justify-content:space-between; align-items:center; gap:24px; flex-wrap:wrap; }}
.final {{ text-align:center; background:var(--s1); border:1px solid var(--line); border-radius:var(--r3); padding:64px 24px; position:relative; overflow:hidden; }}
.final::before {{ content:""; position:absolute; inset:0 0 auto; height:3px; background:var(--grad); }}
.final .logo-xl {{ width:72px; height:72px; margin:0 auto 20px; display:block; }}
.final p {{ color:var(--tx2); max-width:56ch; margin:0 auto 28px; }}
.aviso {{ font-size:13px; color:var(--tx2); max-width:72ch; margin:28px auto 0 !important; }}
footer {{ padding:40px 0 64px; color:var(--tx2); font-size:14px; border-top:1px solid var(--line); }}
footer .wrap {{ display:flex; justify-content:space-between; gap:16px; flex-wrap:wrap; }}
footer a {{ color:var(--tx2); }}
@media (max-width:960px) {{
  .hero .wrap {{ grid-template-columns:1fr; gap:48px; }} .hero {{ padding-top:64px; }}
  .chip:nth-of-type(1) {{ left:-30%; }} .chip:nth-of-type(2) {{ right:-28%; }} .chip:nth-of-type(3) {{ left:-26%; }}
  .grid3, ul.nichos {{ grid-template-columns:repeat(2,minmax(0,1fr)); }}
}}
@media (max-width:720px) {{
  .nav nav {{ display:none; }} section {{ padding:64px 0; }}
  .grid2, .grid3, ul.nichos, ol.pasos {{ grid-template-columns:1fr; }}
  .card {{ padding:24px; }} .chip {{ display:none; }} .telefono .pantalla {{ width:240px; }}
}}
@media (hover:hover) and (pointer:fine) {{
  .btn-sec:hover, button.copiar:hover {{ border-color:var(--cyan); }} .nav nav a:hover, .link:hover {{ color:var(--cyan); }}
  .btn, button.copiar {{ transition:border-color .12s, color .12s; }}
}}
@media (prefers-reduced-motion:reduce) {{ html {{ scroll-behavior:auto; }} * {{ transition:none !important; }} }}
</style>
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
    <div class="prueba"><span><b>0 USD</b> en créditos de video</span><span><b>1</b> comando para instalar</span><span><b>{len(c["ejemplos"])}</b> ejemplos listos</span></div>
  </div>
  <div class="telefono"><div class="pantalla"><img src="{E(demo_src)}" alt="Demo: Short 3D hecho con {E(n)}" width="280" height="498"></div>{chips}</div>
</div></section>
<section id="que-es"><div class="wrap">
  <p class="kicker">Qué es</p><h2>Animación 3D por código, explicada en 30 segundos</h2>
  <div class="grid2"><div class="card"><h3>Qué hace</h3><ul class="lista">{que_html}</ul></div><div class="card"><h3>Para quién es</h3><ul class="lista">{quien_html}</ul></div></div>
</div></section>
<section id="instalar"><div class="wrap">
  <p class="kicker">Instalar</p><h2>Elige dónde lo usas</h2>
  <p class="intro">Es el mismo skill con la misma plantilla para las dos plataformas. El instalador de Claude Code detecta e instala lo que falte.</p>
  <div class="grid2">
    <div class="card"><div class="plat"><h3>Instalar en Claude Code</h3><span class="tag">plataforma: claude-code</span></div><p class="sm">Un comando en tu terminal. Después abre una sesión nueva de Claude Code.</p>{bloque(INSTALAR, "comando de instalación")}</div>
    <div class="card"><div class="plat"><h3>Instalar en ChatGPT</h3><span class="tag">plataforma: chatgpt</span></div><p class="sm">Descarga <a href="{REPO}/raw/main/{ZIP}">{E(ZIP)}</a> y súbelo en ChatGPT → Skills. ¿Tu cuenta no tiene Skills? Pega esto en un GPT personalizado:</p>{bloque(chatgpt_txt, "instrucciones para ChatGPT")}{despues}</div>
  </div>
</div></section>
<section id="ejemplos"><div class="wrap"><p class="kicker">Ejemplos</p><h2>Cópialos y cambia la idea</h2><div class="grid2">{ejemplos_html}</div></div></section>
<section id="reels"><div class="wrap"><p class="kicker">Estrategia</p><h2>Cómo hacer Reels y Shorts con este estilo</h2><ol class="pasos">{pasos_html}</ol></div></section>
<section id="canales"><div class="wrap"><p class="kicker">Referencias</p><h2>Canales que ya lo hacen a escala</h2>
  <p class="intro">{E(c.get("canales_intro", "Canales que ya llegan a millones con animación de este tipo."))}</p>
  <div class="grid2">{canales_html}</div>
  <p class="fuente">Datos de <a href="{NICHOS}">nichos-virales.ingenieria.dev</a>, el directorio gratuito de 1000 canales de Shorts.</p></div></section>
<section id="nichos"><div class="wrap"><p class="kicker">Ideas</p><h2>Nichos donde funciona</h2><ul class="nichos">{nichos_html}</ul></div></section>
<section id="faq"><div class="wrap faq"><p class="kicker">FAQ</p><h2>Preguntas frecuentes</h2>{faq_html}</div></section>
<section class="semana" aria-labelledby="semana-t"><div class="wrap semana-in"><div><p class="kicker">Cada semana</p><h2 id="semana-t">Skills nuevos y más nichos, cada semana</h2><p class="sm">{E(SEMANAL)}</p></div><div class="botones"><a class="btn btn-sec" href="https://github.com/{ORG}">Seguir en GitHub</a><a class="btn btn-sec" href="https://x.com/youtubeforpro">Seguir en X</a></div></div></section>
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

# ---------------------------------------------------------------- COMO-USAR.html (light guide)
_n[0] = 0
pasos = [("Instalar en Claude Code", "Un solo comando. Si te falta alguna herramienta, el instalador la detecta y la instala por ti.",
          [bloque(INSTALAR, "comando de instalación")], "Luego abre una sesión nueva de Claude Code (o escribe <code>/reload-plugins</code>)."),
         ("Instalar en ChatGPT", f"Descarga <code>{E(ZIP)}</code> del repositorio y súbelo en ChatGPT en la sección de <strong>Skills</strong>. "
          "Si tu cuenta aún no tiene Skills, pega estas instrucciones en un GPT personalizado:", [bloque(chatgpt_txt, "instrucciones para ChatGPT")], "")]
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
print(f"✓ README.md · docs/index.html · COMO-USAR.html ({len(c['ejemplos'])} ejemplos, {len(c['canales_referencia'])} canales, {len(c['faq'])} FAQ)")
