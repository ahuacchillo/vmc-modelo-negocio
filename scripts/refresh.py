#!/usr/bin/env python3
"""Refresca reference/*.md desde las fuentes oficiales de VMC Subastas.

Uso:  python3 scripts/refresh.py            # refresca todo
      python3 scripts/refresh.py terminos   # solo una fuente

Idempotente: sobrescribe siempre los mismos archivos, para que `git diff`
muestre exactamente qué cambió en los T&C / centro de ayuda.
"""
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENV = ROOT / "scripts" / ".venv"
UA = "Mozilla/5.0 (compatible; vmc-modelo-negocio/1.0; sync interno SUBASTOP)"
# Si la extracción devuelve menos texto que esto, asumimos cascarón SPA.
SPA_UMBRAL = 800


def bootstrap():
    """Re-ejecuta el script dentro de scripts/.venv con las deps instaladas."""
    py = VENV / "bin" / "python"
    if sys.prefix == str(VENV):
        return
    if not py.exists():
        print("[setup] creando venv en scripts/.venv ...")
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
        subprocess.run([str(VENV / "bin" / "pip"), "-q", "install",
                        "requests", "trafilatura"], check=True)
    os.execv(str(py), [str(py), __file__, *sys.argv[1:]])


bootstrap()

import requests          # noqa: E402
import trafilatura       # noqa: E402


def render_spa(url):
    """Fallback para SPAs: renderiza con Playwright headless (instala si falta)."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("[setup] instalando playwright (fallback SPA) ...")
        pip = str(VENV / "bin" / "pip")
        subprocess.run([pip, "-q", "install", "playwright"], check=True)
        subprocess.run([str(VENV / "bin" / "playwright"), "install", "chromium"], check=True)
        from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(user_agent=UA)
        page.goto(url, wait_until="networkidle", timeout=60_000)
        html = page.content()
        b.close()
    return html


def fetch_md(url):
    """Devuelve (markdown, modo). Prueba server-side; cae a Playwright si es SPA."""
    html = requests.get(url, headers={"User-Agent": UA}, timeout=45).text
    md = extract(html)
    if md and len(md) >= SPA_UMBRAL:
        return md, "requests"
    print(f"[spa] {url}: HTML crudo sin contenido útil -> Playwright")
    md = extract(render_spa(url))
    if not md:
        raise SystemExit(f"[error] no se pudo extraer contenido de {url}")
    return md, "playwright"


def extract(html):
    """Contenido principal a Markdown (descarta nav/header/footer/cookies)."""
    return trafilatura.extract(
        html, output_format="markdown", include_links=False,
        include_comments=False, include_tables=True, favor_recall=True,
    )


def sync_terminos(url):
    md, modo = fetch_md(url)
    return md, modo, 1


def sync_ayuda(url):
    """El centro de ayuda es un índice + N artículos: los concatena en un solo doc."""
    html = requests.get(url, headers={"User-Agent": UA}, timeout=45).text
    rutas = list(dict.fromkeys(re.findall(r'href="(/categorias/[^"#?]+)"', html)))
    if not rutas:  # índice vacío => SPA: re-descubrir sobre el DOM renderizado
        print("[spa] centro de ayuda: índice sin enlaces -> Playwright")
        html = render_spa(url)
        rutas = list(dict.fromkeys(re.findall(r'href="(/categorias/[^"#?]+)"', html)))
    if not rutas:
        raise SystemExit("[error] no se encontraron artículos en el centro de ayuda")

    base = url.rstrip("/")
    partes = ["# Centro de Ayuda — VMC Subastas", "",
              f"Índice: {len(rutas)} artículos.", ""]
    modo_global = "requests"
    for ruta in rutas:
        art_url = base + ruta
        md, modo = fetch_md(art_url)
        if modo == "playwright":
            modo_global = "playwright"
        cat, slug = ruta.strip("/").split("/")[1:3]
        # El título va del slug (la primera línea del artículo suele ser un saludo
        # o un banner de video, inútil para citar).
        titulo = slug.replace("-", " ").capitalize()
        partes += [f"## [{cat}] {titulo}", "", f"Fuente: {art_url}", "",
                   md.strip(), ""]
        print(f"  · {ruta} ({len(md)} car.)")
    return "\n".join(partes), modo_global, len(rutas)


FUENTES = {
    "terminos": {
        "titulo": "Términos y Condiciones",
        "url": "https://www.vmcsubastas.com/condiciones-y-terminos",
        "archivo": "reference/terminos-y-condiciones.md",
        "sync": sync_terminos,
    },
    "ayuda": {
        "titulo": "Centro de Ayuda",
        "url": "https://centro-de-ayuda-vmc.vercel.app/",
        "archivo": "reference/centro-de-ayuda.md",
        "sync": sync_ayuda,
    },
}


def main():
    pedidas = sys.argv[1:] or list(FUENTES)
    desconocidas = [k for k in pedidas if k not in FUENTES]
    if desconocidas:
        raise SystemExit(f"[error] fuente desconocida: {desconocidas}. Opciones: {list(FUENTES)}")

    sj = ROOT / "sources.json"
    estado = json.loads(sj.read_text()) if sj.exists() else {"fuentes": {}}
    hoy = date.today().isoformat()

    for clave in pedidas:
        f = FUENTES[clave]
        print(f"[sync] {f['titulo']} <- {f['url']}")
        md, modo, n = f["sync"](f["url"])
        destino = ROOT / f["archivo"]
        cabecera = (f"<!-- Generado por scripts/refresh.py el {hoy} desde {f['url']}\n"
                    f"     NO editar a mano: se sobrescribe en cada refresh. -->\n\n")
        destino.parent.mkdir(exist_ok=True)
        destino.write_text(cabecera + md.strip() + "\n", encoding="utf-8")
        secciones = [l for l in md.splitlines() if l.startswith(("#", "##"))]
        estado["fuentes"][clave] = {
            "titulo": f["titulo"], "url": f["url"], "archivo": f["archivo"],
            "ultimo_sync": hoy, "modo_ingesta": modo,
            "documentos": n, "secciones": len(secciones),
            "caracteres": len(md),
        }
        print(f"[ok] {f['archivo']}: {len(md)} car., {len(secciones)} encabezados ({modo})")

    estado["ultimo_sync"] = hoy
    sj.write_text(json.dumps(estado, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[ok] sources.json actualizado ({hoy}). Commitea reference/ y sources.json.")


if __name__ == "__main__":
    main()
