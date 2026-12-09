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
            if not pag.evaluate("!!state.ev && !!state.juicios && !!state.criterios && !!state.arnes"):
                mal.append("no cargan la evidencia, los juicios o la rúbrica")
            secs = pag.evaluate("['general', ...state.meta.clases].flatMap(c => secsDe(c).map(s => c + '/' + s[0]))")
            builds = pag.evaluate("state.meta.clases.flatMap(c => rutasDe(c).filter(x => x.L || x.B).flatMap(x => ['talentos/60', 'juego/60', 'equipo/37', 'porque/60'].map(v => `${c}/guia/${x.id}/${v.split('/')[1]}/${v.split('/')[0]}`)))")
            modos = pag.evaluate("state.meta.clases.flatMap(c => state.clases[c].especs.flatMap(e => [`${c}/guia/${e.id}`, ...Object.keys(MODOS).map(m => `${c}/guia/${e.id}/${m}`)]))")
            for r in secs + modos + builds:
                n += 1
                pag.goto(f"{base}#{r}"); pag.wait_for_timeout(15)
                if r.endswith("equipo"): pag.wait_for_selector(".ran", timeout=8000)
                texto = pag.inner_text("#view")
                if len(texto) < 60 or any(x in texto for x in ("undefined", "[object", "NaN")): mal.append(f"{modo} {r}: contenido vacío o roto")
                if pag.evaluate("document.documentElement.scrollWidth > innerWidth"): mal.append(f"{modo} {r}: se sale de la pantalla")
                if r in secs and not r.endswith(("/fuentes", "/arnes")) and (pag.locator(".arnes.ok").count() != 1 or pag.locator(".arnes.ko").count()):
                    mal.append(f"{modo} {r}: no enseña que está revisada contra el parche actual (arnés)")
                if r.endswith("talentos") and pag.locator(".tal.max").count() < 5: mal.append(f"{modo} {r}: árbol sin puntos")
            mal += pag.evaluate("""state.meta.clases.flatMap(c => rutasDe(c).filter(x => x.L || x.B).filter(x => {const o = ordenDe(c, x.id);
                return o.length !== 51 || !legal(talentosDe(c), o)}).map(x => `${c} ${x.id}: no suma 51 puntos legales`))""")
            # donde hay varias builds: una (y solo una) lleva la insignia de recomendada, hay motivo y ninguna viene elegida
            for r in pag.evaluate("state.meta.clases.flatMap(c => state.clases[c].especs.flatMap(e => Object.keys(e.modos).filter(m => e.modos[m].length > 1).map(m => `${c}/guia/${e.id}/${m}`)))"):
                n += 1
                pag.goto("about:blank"); pag.goto(f"{base}#{r}"); pag.wait_for_selector(".pasos")
                estrella, empate = pag.locator(".paso-b .rec:not(.alt):not(.ia):not(.emp)").count(), pag.locator(".paso-b .rec.emp").count()
                if not (estrella == 1 and empate == 0 or estrella == 0 and empate >= 2): mal.append(f"{modo} {r}: tiene que haber una build recomendada a la vista, o un empate entre dos o más")
                if pag.locator(".recbox").count() != 1 or len(pag.inner_text(".recbox")) < 60: mal.append(f"{modo} {r}: falta el motivo de la recomendación")
                if pag.evaluate("calc.ruta !== null"): mal.append(f"{modo} {r}: hay varias builds y una viene elegida")
                if pag.evaluate("document.documentElement.scrollWidth > innerWidth"): mal.append(f"{modo} {r}: se sale de la pantalla")
            # las builds de IA se ven como tales en el botón, en Talentos y en Por qué
            for r in pag.evaluate("state.meta.clases.flatMap(c => rutasDe(c).filter(x => esIA(x.b)).map(x => `${c}/guia/${x.id}/60/`))"):
                n += 1
                for v in ("talentos", "juego", "porque"):
                    pag.goto(f"{base}#{r}{v}"); pag.wait_for_selector("#gv")
                    if pag.locator("#gv .etq.ia").count() < 1: mal.append(f"{modo} {r}{v}: build de IA sin su etiqueta")
                if pag.locator(".paso-b .rec.ia, .gt .rec.ia").count() < 1: mal.append(f"{modo} {r}: build de IA sin marca en el botón")
            # al entrar sin haber elegido nada, la web no puede traer una build puesta
            pag.evaluate("localStorage.clear()"); pag.goto("about:blank"); pag.goto(base); pag.wait_for_selector(".pasos")
            if pag.evaluate("calc.ruta !== null || calc.espec !== null"): mal.append(f"{modo}: entra con una build ya elegida")
        nav.close()
    for m in dict.fromkeys(mal): print("✗", m)
    print(f"{len(set(mal))} fallos" if mal else f"Web correcta: {n} páginas revisadas")
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
