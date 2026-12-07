#!/usr/bin/env python3
"""Abre la web en local y recorre todo: pestañas, especializaciones, modos y builds de la calculadora,
en PC y en móvil. Sale con código 1 si algo da error, se queda vacío, se sale de la pantalla o no tiene árbol.

Necesita Playwright (pip install playwright --break-system-packages) y Chrome o Chromium.
"""
import functools, http.server, pathlib, shutil, sys, threading
from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent


class Mudo(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def main():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Mudo, directory=RAIZ))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base, mal, n = f"http://127.0.0.1:{srv.server_port}/", [], 0
    chrome = next((p for p in map(shutil.which, ("google-chrome", "chromium", "chromium-browser")) if p), None)
    with sync_playwright() as p:
        nav = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        for modo, kw in (("PC", dict(viewport=dict(width=1200, height=900))),
                         ("móvil", dict(viewport=dict(width=390, height=844), is_mobile=True, has_touch=True))):
            pag = nav.new_context(**kw).new_page()
            pag.on("pageerror", lambda e: mal.append(f"{modo} {pag.url.split('#')[-1]}: {e}"))
            pag.goto(base); pag.wait_for_selector("#view *")
            if not pag.evaluate("!!state.arboles && state.glos.length > 600"):
                mal.append("no cargan los árboles o el glosario")
            rutas = pag.evaluate("""[...['general', ...state.meta.clases].flatMap(c => secsDe(c).map(s => c + '/' + s[0])),
                ...state.meta.clases.flatMap(c => state.clases[c].especs.flatMap(e => Object.keys(e.modos).map(m => `${c}/especs/${e.id}/${m}`)))]""")
            for r in rutas:
                n += 1
                pag.goto(f"{base}#{r}"); pag.wait_for_timeout(40)
                texto = pag.inner_text("#view")
                if len(texto) < 60 or "undefined" in texto or "[object" in texto: mal.append(f"{modo} {r}: contenido vacío o roto")
                if pag.evaluate("document.documentElement.scrollWidth > innerWidth"): mal.append(f"{modo} {r}: se sale de la pantalla")
                if r.count("/") == 3 and not pag.query_selector(".minis"): mal.append(f"{modo} {r}: sin árbol")
            mal += pag.evaluate("""state.meta.clases.flatMap(c => rutasDe(c).filter(x => {const o = ordenDe(c, x.id);
                return o.length !== 51 || !legal(talentosDe(c), o)}).map(x => `calculadora ${c} ${x.id}: no suma 51 puntos legales`))""")
        nav.close()
    for m in dict.fromkeys(mal): print("✗", m)
    print(f"{len(set(mal))} fallos" if mal else f"Web correcta: {n} páginas revisadas")
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
