#!/usr/bin/env python3
"""Portada (16:9) y ejemplo (9:16) de un skill: imágenes estáticas generadas, siempre con el estilo de la marca.
Motor: Hugging Face PRO (HF_TOKEN_2, FLUX.1-dev) → si falla o no hay crédito, Kie nano-banana-2 (2K, ~0.04 USD c/u).
Uso (en la raíz del repo): python3 publicacion/imagenes.py [contenido.json] [--solo portada|ejemplo] [--motor hf|kie]
contenido.json → "imagenes": {"portada": "<escena>", "ejemplo": "<escena>"}  (solo la escena: el estilo lo pone este script)
Guarda portada.jpg y ejemplo.jpg, archiva los originales en ~/Documents/Generate/kie/<fecha>_<skill>-portada/ y los registra."""
import datetime as dt, json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path

MEDIO = "Ultra polished 3D render, Blender Cycles look, cinematic studio lighting"
MARCA = ("pure black background with a faint grid, "
          "glossy black reflective floor, neon hot pink (#ff2d95) and electric cyan (#22d3ee) accents, high-end product render, "
          "sharp, premium, no text, no letters, no logos, no watermark")
ESTILO = f"{MEDIO}, {MARCA}"
SALIDAS = {"portada": ("16:9", (1344, 768), 1280), "ejemplo": ("9:16", (768, 1344), 720)}

def env(k):
    if os.environ.get(k): return os.environ[k]
    m = re.search(rf"^{k}=(.+)$", (Path.home() / ".claude/.env").read_text(), re.M)
    return m.group(1).strip().strip('"') if m else ""

def por_hf(prompt, wh, destino):
    from huggingface_hub import InferenceClient
    img = InferenceClient(provider="auto", api_key=env("HF_TOKEN_2")).text_to_image(prompt, model="black-forest-labs/FLUX.1-dev", width=wh[0], height=wh[1])
    img.save(destino); return "HuggingFace/FLUX.1-dev"

def por_kie(prompt, aspecto, destino):
    h = {"Authorization": f"Bearer {env('KIE_API_KEY')}", "Content-Type": "application/json"}
    body = json.dumps({"model": "nano-banana-2", "input": {"prompt": prompt, "aspect_ratio": aspecto, "resolution": "2K", "output_format": "png"}}).encode()
    r = json.load(urllib.request.urlopen(urllib.request.Request("https://api.kie.ai/api/v1/jobs/createTask", body, h)))
    tid = r["data"]["taskId"]
    for _ in range(60):
        time.sleep(5)
        s = json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.kie.ai/api/v1/jobs/recordInfo?taskId={tid}", headers=h)))["data"]
        if s.get("state") == "success":
            urllib.request.urlretrieve(json.loads(s["resultJson"])["resultUrls"][0], destino); return "Kie.ai/nano-banana-2"
        if s.get("state") == "fail": raise RuntimeError(s.get("failMsg"))
    raise TimeoutError("Kie no terminó en 5 min")

args = [a for a in sys.argv[1:] if not a.startswith("--")]
solo = sys.argv[sys.argv.index("--solo") + 1] if "--solo" in sys.argv else None   # regenerate only portada or ejemplo
motor_forzado = sys.argv[sys.argv.index("--motor") + 1] if "--motor" in sys.argv else None   # hf | kie
src = Path(args[0] if args and args[0] not in ("portada", "ejemplo", "hf", "kie") else "contenido.json"); raiz = src.resolve().parent
c = json.loads(src.read_text(encoding="utf-8")); n = c["nombre"]
arch = Path.home() / "Documents/Generate/kie" / f"{dt.date.today()}_{n}-portada"; arch.mkdir(parents=True, exist_ok=True)
for nombre, (aspecto, wh, ancho) in SALIDAS.items():
    if solo and nombre != solo: continue
    escena = (c.get("imagenes") or {}).get(nombre)
    if not escena: sys.exit(f"✗ falta imagenes.{nombre} en {src}")
    medio = (c.get("imagenes") or {}).get("medio")   # e.g. «crisp pixel art, 16-bit, limited palette» for non-3D skills
    prompt = f"{medio + ', ' + MARCA if medio else ESTILO}. {escena}"; png = arch / f"{nombre}.png"
    try:
        if motor_forzado == "kie": raise RuntimeError("se pidió Kie")
        motor = por_hf(prompt, wh, png)
    except Exception as e:
        print(f"  Hugging Face no pudo ({str(e)[:120]}) → Kie"); motor = por_kie(prompt, aspecto, png)
    (arch / f"{nombre}.json").write_text(json.dumps({"motor": motor, "prompt": prompt}, ensure_ascii=False, indent=1))
    subprocess.run(["magick", str(png), "-resize", f"{ancho}x", "-quality", "86", str(raiz / f"{nombre}.jpg")], check=True)
    subprocess.run([str(Path.home() / ".claude/scripts/register-generation.sh"), "--skill", "shorts-skills", "--service", motor, "--type", "image",
                    "--title", f"{n} {nombre}", "--prompt", escena[:200], "--project-dir", str(arch), "--file", str(png)], capture_output=True)
    print(f"✓ {nombre}.jpg · {motor} · original en {png}")
print("Revisa las dos imágenes antes de publicar.")
