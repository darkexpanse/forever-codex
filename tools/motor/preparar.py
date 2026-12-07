#!/usr/bin/env python3
"""Deja listo el simulador para el motor de evidencia: el binario publicado de wowsimcli y un clon de wowsims/forever
en la misma versión. No compila nada (el proyecto pide Go 1.27 y descargas que una sesión en la nube no tiene).

  python3 tools/motor/preparar.py            descarga o actualiza en ~/ext (o en $CODEX_EXT)
  python3 tools/motor/preparar.py --estado   solo dice qué hay

Hace falta acceso a github.com. Tarda uno o dos minutos la primera vez.
"""
import io, os, pathlib, stat, subprocess, sys, urllib.request, zipfile

EXT = pathlib.Path(os.environ.get("CODEX_EXT", pathlib.Path.home() / "ext"))
CLON, BIN = EXT / "wowsims", EXT / "simbin" / "wowsimcli"
REPO = "https://github.com/wowsims/forever"
# lo que lee el motor y los otros tools (árboles, objetos): nada más, para que el clon sea pequeño
RUTAS = ["/ui/specs/**", "/ui/sim/talents/trees/*", "/ui/features/settings/model/consumables_auto_gen.ts", "/assets/database/*", "/sim/**", "/proto/*"]


def sh(*a, cwd=None):
    r = subprocess.run(a, cwd=cwd, capture_output=True, text=True)
    if r.returncode: sys.exit(f"falló {' '.join(a)}:\n{r.stderr[-800:]}")
    return r.stdout.strip()


def estado():
    v = sh(str(BIN), "version") if BIN.exists() else None
    c = sh("git", "describe", "--tags", "--always", cwd=CLON) if (CLON / ".git").exists() else None
    print(f"wowsimcli: {v or 'no está'} · clon: {c or 'no está'} · carpeta: {EXT}")
    return v, c


def main():
    if "--estado" in sys.argv: return 0 if all(estado()) else 1
    BIN.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(f"{REPO}/releases/latest/download/wowsimcli_linux_amd64.zip", timeout=120) as r:
        zipfile.ZipFile(io.BytesIO(r.read())).extract("wowsimcli", BIN.parent)
    BIN.chmod(BIN.stat().st_mode | stat.S_IEXEC)
    v = sh(str(BIN), "version")
    if not (CLON / ".git").exists():
        sh("git", "clone", "--filter=blob:none", "--no-checkout", REPO, str(CLON))
    sh("git", "fetch", "--tags", "origin", cwd=CLON)
    sh("git", "sparse-checkout", "set", "--no-cone", *RUTAS, cwd=CLON)
    sh("git", "checkout", "-q", "--detach", v, cwd=CLON)   # el clon, en la etiqueta de la versión del binario
    estado()
    print("Ahora: python3 tools/motor/evidencia.py sanidad")


if __name__ == "__main__":
    sys.exit(main())
