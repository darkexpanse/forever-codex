#!/usr/bin/env python3
"""Arnés de parche: reglas que cumple todo lo que publica la web, sea de la clase que sea.

Las reglas están en data/arnes.json (la web las enseña en General → Revisión de parche). Aquí se comprueban:
  1. Cada sección publicada lleva la fecha de su última revisión (`revision` en el JSON de la clase o de General),
     y esa fecha no es anterior al último hotfix que le afecta. Un hotfix afecta a una clase si la nombra,
     y a todo (General incluido) si dice «Todas» o «Varias».
  2. Cada exótico y cada truco lleva `estado` (vigente, cambiado, desfasado o sin_confirmar), `revisado` con la
     misma regla de fechas y, si cambió o ya no vale, `parche`: qué cambió y cuándo. Los exóticos llevan fuente enlazada.
  3. Nada publicado nombra un talento o hechizo retirado (`retirados`) salvo para decir que ya no está.
  4. Ninguna fecha de revisión es futura.
  5. El resumen de cada build (`clave`) solo nombra talentos que la build lleva, y con el rango que lleva.
comprobar.py lo ejecuta: si falla, no se publica.
"""
import datetime, json, pathlib, re, sys, unicodedata

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
leer = lambda n: json.loads((DATA / f"{n}.json").read_text(encoding="utf-8"))
llano = lambda s: unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()
ESTADOS = {"vigente", "cambiado", "desfasado", "sin_confirmar"}
SEC_CLASE = ["guia", "guia_pvp", "razas", "enfrentamientos", "macros", "mascotas", "instructor", "exoticos"]
SEC_GEN = ["trucos", "consumibles", "raciales", "legado", "zonas", "honor", "doble_espec"]
POR_ELEMENTO = {"exoticos": lambda c: c["exoticos"], "trucos": lambda c: c["trucos"]["items"]}


def umbral(meta, nombre=None):
    """Fecha del último hotfix que afecta a la clase `nombre` (None = General) y qué dice."""
    hs = [h for h in meta["hotfixes"] if re.match(r"(todas|varias)", llano(h["clase"]))
          or nombre and llano(nombre) in llano(h["clase"])]
    return max(hs, key=lambda h: h["fecha"]) if hs else {"fecha": "0000-00-00", "clase": "", "cambio": ""}


def textos(o, campo=""):
    if isinstance(o, str): yield campo, o
    elif isinstance(o, list):
        for x in o: yield from textos(x, campo)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in ("arbol", "tramos", "detalle", "url", "fuente", "revision", "parche"): yield from textos(v, k)


def revisar(cid, c, meta, A):
    hoy, errores = datetime.date.today().isoformat(), []
    secs = SEC_GEN if cid == "general" else SEC_CLASE
    u = umbral(meta, None if cid == "general" else c["nombre"])
    R = c.get("revision", {})
    for s in secs:
        if s not in c and s not in ("guia", "razas"): continue  # la Guía sale de `especs`, `leveo`, las tarjetas y pvp.json
        if s in POR_ELEMENTO:
            for x in POR_ELEMENTO[s](c):
                n = x.get("nombre")
                if x.get("estado") not in ESTADOS: errores.append(f"{s} «{n}»: falta `estado` (vigente, cambiado, desfasado o sin_confirmar)")
                if x.get("estado") in ("cambiado", "desfasado") and not x.get("parche"): errores.append(f"{s} «{n}»: dice que cambió pero no explica qué en `parche`")
                f = x.get("revisado", "")
                if f < u["fecha"]: errores.append(f"{s} «{n}»: revisado {f or 'nunca'}, anterior al hotfix del {u['fecha']} ({u['clase']})")
                if f > hoy: errores.append(f"{s} «{n}»: fecha de revisión futura")
                if s == "exoticos" and not str(x.get("fuente", "")).startswith("http"): errores.append(f"{s} «{n}»: sin fuente enlazada")
        f = R.get(s, "")
        if s not in POR_ELEMENTO or f:
            if f < u["fecha"]: errores.append(f"{s}: revisada {f or 'nunca'}, anterior al hotfix del {u['fecha']} ({u['clase']}). Repásala contra ese hotfix y pon la fecha en `revision`.")
            if f > hoy: errores.append(f"{s}: fecha de revisión futura")
    if cid != "general":  # razas: solo las que pueden ser la clase, y fuentes conocidas
        Z = leer("razas"); Rc = Z["clases"].get(cid)
        if not Rc: errores.append("razas: falta la clase en data/razas.json")
        else:
            fs = {f["id"] for f in Z["fuentes"]}
            for act in ("pve", "pvp"):
                for s, L in Rc.get(act, {}).items():
                    if s not in fs: errores.append(f"razas {act}: fuente desconocida {s}")
                    for b, gr in L.items():
                        for r in sum(gr, []):
                            if r not in Rc[b]: errores.append(f"razas {act} {s}: {r} no puede ser esta clase en {b}")
    if cid != "general":
        T = sorted({t["n"] for s in leer("arboles")["clases"][cid] for t in s["talentos"]}, key=len, reverse=True)
        bs = [("pve60", b) for b in c.get("pve60", [])] + [("bg", b) for b in c.get("pvp_bg", {}).get("builds", [])] + [("mundo", b) for b in c.get("pvp_mundo", {}).get("builds", [])]
        for w, b in bs:
            if not b.get("arbol"): continue
            txt = re.sub(r"\((?:o|u|or)\s[^)]*\)", "", b.get("clave", "") or "")  # alternativas entre paréntesis
            for t in T:
                pat = r"(?<![A-Za-z'])" + re.escape(t) + r"(?![A-Za-z'])"
                for mm in re.finditer(pat + r"(?:\s+(\d)/\d)?", txt):
                    n = b["arbol"].get(t, 0)
                    if not n: errores.append(f"{w} «{b.get('nombre') or b.get('spec')}»: la clave nombra {t} y la build no lo lleva")
                    elif mm.group(1) and int(mm.group(1)) != n: errores.append(f"{w} «{b.get('nombre') or b.get('spec')}»: la clave dice {t} {mm.group(1)} y la build lleva {n}")
                txt = re.sub(pat, "#", txt)
    otros = [("pvp", leer("pvp")["especs"])] if cid != "general" else []
    for campo, t in [x for o in [c] + [v for _, v in otros] for x in textos(o if o is c else {k: w for k, w in o.items() if k.startswith(cid + "/")})]:
        for r in A["retirados"]:
            if r["n"] in t and not re.search(A["si_dice_que_ya_no"], llano(t)):
                errores.append(f"nombra {r['n']}, retirado el {r['desde']}, sin decir que ya no está: «{t[:90]}…»")
    return errores


def main():
    meta, A = leer("meta"), leer("arnes")
    mal = 0
    for cid in ["general"] + meta["clases"]:
        e = revisar(cid, leer(cid), meta, A)
        if e: mal += 1; print(f"✗ arnés · {cid}"); [print("    " + x) for x in e]
    print("Arnés cumplido" if not mal else f"Arnés: {mal} con fallos")
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
