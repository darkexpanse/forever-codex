#!/usr/bin/env python3
"""Comprueba que las builds de la guía se pueden poner de verdad en el juego.

Reglas: un punto por nivel desde el 10 (51 a nivel 60), 5 puntos por fila en las filas de
arriba del mismo árbol, requisito al máximo y ningún talento por encima de su rango máximo.
Revisa las rutas de leveo (en orden) y las builds que llevan `arbol` (reparto completo).
Sale con código 1 si hay errores: no publiques hasta que salga «Todo correcto».
"""
import json, pathlib, re, sys
import arnes

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
leer = lambda n: json.loads((DATA / f"{n}.json").read_text(encoding="utf-8"))
norm = lambda s: re.sub(r"[^a-z]", "", s.lower())
nums = lambda s: [int(x) for x in re.findall(r"\d+", str(s))]


def codigo_arbol(arboles, arbol):
    n = {norm(k): v for k, v in arbol.items()}
    return "-".join("".join(str(n.get(norm(t["n"]), 0)) for t in a["talentos"]).rstrip("0") for a in arboles)


def codigo_orden(arboles, L):
    """Orden punto a punto: «árbol.fila.columna×puntos» seguidos."""
    pos = {norm(t["n"]): f"{i}{t['f']}{t['c']}" for i, a in enumerate(arboles) for t in a["talentos"]}
    out, r = [], {}
    for t in L["tramos"]:
        for d in t.get("detalle", []):
            k, m = norm(d["talento"]), nums(d["rango"])[-1]
            out.append(f"{pos.get(k, '???')}x{m - r.get(k, 0)}"); r[k] = m
    return " ".join(out)


def tramos_de(c, i):
    return c["leveo"].get(i) or next(b for e in c["especs"] for l in e["modos"].values() for b in l if b["id"] == i and "tramos" in b)


def sellos(cid, arboles, c):
    """Toda build tiene que estar sellada contra su fuente (tools/sellar.py)."""
    S, casos = leer("sellos"), []
    bs = [(f"{e['id']}/{m} «{b['titulo']}»", b) for e in c["especs"] for m, l in e["modos"].items() for b in l]
    bs += [(f"tarjeta «{x.get('spec') or x['nombre']}»", x) for x in [*c["pve60"], *c["pvp_bg"]["builds"], *c["pvp_mundo"]["builds"]]]
    bs += [(f"leveo {m}", L) for m, L in c["leveo"].items()]
    for n, b in bs:
        if "arbol" in b:
            s = S["repartos"].get(cid, {}).get(codigo_arbol(arboles, b["arbol"]))
            if not s: casos.append((f"sello {n}", ["el reparto no coincide con ningún sello"]))
            # una build de fuente no puede apoyarse en un sello de IA, ni una de IA en uno de fuente
            elif s.get("origen", "fuente") != b.get("origen", "fuente") and not (b.get("origen") and "origen" not in s):
                casos.append((f"sello {n}", [f"la build es de origen «{b.get('origen', 'fuente')}» y su sello, de «{s.get('origen', 'fuente')}»"]))
        if "tramos" in b:
            s = S["rutas"].get(cid, {}).get(codigo_orden(arboles, b))
            if not s: casos.append((f"sello {n}", ["el orden de leveo no coincide con ningún sello"]))
            elif s.get("origen", "fuente") != b.get("origen", "fuente"): casos.append((f"sello {n}", [f"el orden es de origen «{b.get('origen', 'fuente')}» y su sello, de «{s.get('origen', 'fuente')}»"]))
    return casos


class Build:
    def __init__(self, arboles):
        self.t = {norm(t["n"]): (i, t) for i, a in enumerate(arboles) for t in a["talentos"]}
        self.pos = {(i, t["f"], t["c"]): k for k, (i, t) in self.t.items()}
        self.r = dict.fromkeys(self.t, 0)

    def total(self):
        return sum(self.r.values())

    def reparto(self):
        return [sum(v for k, v in self.r.items() if self.t[k][0] == i) for i in range(3)]

    def pega(self, k):
        """Motivo por el que no se puede poner un punto en k, o None."""
        i, t = self.t[k]
        if self.r[k] >= t["max"]:
            return f"pasa del máximo ({t['max']})"
        arriba = sum(v for q, v in self.r.items() if self.t[q][0] == i and self.t[q][1]["f"] < t["f"])
        if arriba < 5 * t["f"]:
            return f"la fila {t['f'] + 1} pide {5 * t['f']} puntos encima y hay {arriba}"
        if "pre" in t:
            q = self.pos[(i, *t["pre"])]
            if self.r[q] < self.t[q][1]["max"]:
                return f"falta completar {self.t[q][1]['n']}"


def ruta(arboles, L):
    b, err = Build(arboles), []
    for tramo in L["tramos"]:
        for d in tramo.get("detalle", []):
            k = norm(d["talento"])
            if k not in b.t:
                err.append(f"{d['talento']}: no existe en el árbol"); continue
            ns, meta = nums(d["niveles"]), nums(d["rango"])[-1]
            ini, n = 10 + b.total(), meta - b.r[k]
            if n < 1 or ns[0] != ini or ns[-1] != ini + n - 1:
                err.append(f"{d['talento']} ({d['niveles']}, {d['rango']}): los niveles no cuadran, tocaría empezar en {ini}")
            for _ in range(n):
                if p := b.pega(k):
                    err.append(f"nivel {10 + b.total()}, {d['talento']}: {p}")
                b.r[k] += 1
    if b.total() != 51:
        err.append(f"suma {b.total()} puntos, no 51")
    if b.reparto() != nums(L["puntos_final"]):
        err.append(f"el reparto real es {b.reparto()} y puntos_final dice {L['puntos_final']}")
    return err


def completa(arboles, x):
    b, err = Build(arboles), []
    falta = {}
    for n, r in x["arbol"].items():
        if norm(n) in b.t: falta[norm(n)] = r
        else: err.append(f"{n}: no existe en el árbol")
    while any(falta.values()):
        k = next((k for k, v in falta.items() if v and not b.pega(k)), None)
        if not k:
            err += [f"{b.t[k][1]['n']}: {b.pega(k)}" for k, v in falta.items() if v]; break
        b.r[k] += 1; falta[k] -= 1
    if not err and (b.total() != 51 or b.reparto() != nums(x["puntos"])[:3]):
        err.append(f"el reparto real es {b.reparto()} ({b.total()} puntos) y la tarjeta dice {x['puntos']}")
    return err


def menciones(arboles, c, b, bs):
    """Lo que se manda pulsar tiene que estar en el árbol: ningún talento que la build no lleve."""
    L = b if "tramos" in b else c["leveo"].get(b.get("ruta")) or next((x for *_, x in bs if x["id"] == b.get("ruta")), {})
    lleva = {norm(n) for n in b.get("arbol", {})} | {norm(d["talento"]) for t in L.get("tramos", []) for d in t["detalle"]}
    talentos = {t["n"] for a in arboles for t in a["talentos"]}
    nombres = sorted(talentos | {x["en"] for x in leer("glosario")["lista"]}, key=len, reverse=True)  # «Bane of Agony» no es «Bane»
    rx = re.compile(r"(?<![A-Za-z])(" + "|".join(map(re.escape, nombres)) + r")(?![A-Za-z])")
    return [f"manda usar {n} y la build no lo lleva: «{f}»" for k in ("apertura", "prioridad", "area")
            for f in b.get(k, []) for n in rx.findall(f) if n in talentos and norm(n) not in lleva]


def especs(arboles, c):
    """Páginas de especialización: árboles, rutas y enlaces a tarjetas que existan."""
    casos, bs = [], [(e["id"], m, b) for e in c.get("especs", []) for m, l in e["modos"].items() for b in l]
    ids = [b["id"] for *_, b in bs]
    rutas = set(c["leveo"]) | {b["id"] for *_, b in bs if "tramos" in b}
    tarjetas = {f"{s}:{x.get('spec') or x.get('nombre')}" for s, l in (("pve60", c["pve60"]), ("pvp_bg", c["pvp_bg"]["builds"]), ("pvp_mundo", c["pvp_mundo"]["builds"])) for x in l}
    for x in [*c["pve60"], *c["pvp_bg"]["builds"], *c["pvp_mundo"]["builds"]]:
        if "equivale" in x and x["equivale"] not in ids:
            casos.append((f"tarjeta {x.get('spec') or x['nombre']}", [f"equivale apunta a {x['equivale']}, que no existe"]))
    for e, m, b in bs:
        err = [] if {"arbol", "ruta", "tramos"} & set(b) else ["no tiene árbol, ruta ni tramos: no saldría la calculadora"]
        if ids.count(b["id"]) > 1: err.append("id repetido")
        if "ruta" in b and b["ruta"] not in rutas: err.append(f"no existe la ruta {b['ruta']}")
        err += [f"no existe la tarjeta {t}" for t in b.get("tarjetas", []) if t not in tarjetas]
        if "arbol" in b: err += completa(arboles, b)
        err += menciones(arboles, c, b, bs)
        if "tramos" in b: err += ruta(arboles, {**b, "puntos_final": b["puntos"]})
        casos.append((f"especs {e}/{m} «{b['titulo']}»", err))
    return casos


ORIGENES = {"ia-sim": "variante hecha por el motor de simulación", "ia-juicio": "propuesta de la IA por rúbrica"}
TIPOS = ("simulacion", "resultados", "consenso", "juicio", "unica")
MODOS6 = ("leveo", "leveo_pvp", "mazmorras", "raid", "bg", "mundo")


def motor(cid, arboles, c):
    """Evidencia, recomendaciones y builds de IA: nada de IA sin su prueba, y una recomendación por actividad."""
    casos, falta = [], [n for n in ("evidencia", "juicios", "criterios") if not (DATA / f"{n}.json").exists()]
    if falta: return [("motor", [f"falta data/{n}.json" for n in falta])]
    EV, J, K = leer("evidencia"), leer("juicios"), leer("criterios")
    talentos = {norm(t["n"]) for a in arboles for t in a["talentos"]}
    for e in c["especs"]:
        r = EV["especs"].get(f"{cid}/{e['id']}")
        if r:   # lo medido tiene que poder ponerse en el juego
            cods = [b["codigo"] for b in r["builds"]] + ([r["variante"]["codigo"]] if r.get("variante") else [])
            for cod in cods:
                arbol = {t: int(x) for a, s in zip(r["orden_talentos"], (cod.split("-") + ["", ""])[:3]) for t, x in zip(a, s) if x != "0"}
                err = completa(arboles, {"arbol": arbol, "puntos": "/".join(str(sum(arbol.get(t["n"], 0) for t in a["talentos"])) for a in arboles)})
                if err: casos.append((f"evidencia {e['id']} {cod}", err))
        for m in MODOS6:
            L, k = e["modos"].get(m, []), f"{cid}/{e['id']}/{m}"
            ids, err, rec = {b["id"]: b for b in L}, [], J["recomendaciones"].get(k)
            for b in L:
                o = b.get("origen")
                if o is None: continue
                if o not in ORIGENES: err.append(f"{b['id']}: origen «{o}» desconocido")
                if "IA" not in b.get("fuente", "") or not b.get("evidencia") or not b.get("aviso"): err.append(f"{b['id']}: una build de IA lleva «IA» en la fuente, `evidencia` y `aviso`")
                v = (r or {}).get("variante")
                if o == "ia-sim" and not (v and v["estado"] != "descartada" and "arbol" in b and
                                          {norm(t): x for t, x in b["arbol"].items()} == {norm(t): int(x) for a, s in zip(r["orden_talentos"], (v["codigo"].split("-") + ["", ""])[:3]) for t, x in zip(a, s) if x != "0"}):
                    err.append(f"{b['id']}: no coincide con una variante aceptada de data/evidencia.json")
                if o == "ia-juicio" and f"{cid}/{b['id']}" not in J["builds"]: err.append(f"{b['id']}: una propuesta por rúbrica necesita su juicio escrito en data/juicios.json → builds")
            if L and not rec: err.append("no tiene recomendación: python3 tools/motor/recomendar.py")
            elif L:
                if rec["id"] not in ids: err.append(f"recomienda «{rec['id']}», que no está en esta actividad")
                if rec.get("tipo") not in TIPOS: err.append(f"tipo de recomendación desconocido: {rec.get('tipo')}")
                if len(L) > 1 and rec.get("tipo") != "unica" and not rec.get("motivo"): err.append("hay varias builds y la recomendación no dice por qué")
                if not rec.get("auto") and rec.get("criterios") != K["version"]: err.append(f"el juicio manual es de la rúbrica v{rec.get('criterios')} y la actual es la v{K['version']}: repásalo")
                x = ids.get(rec["id"], {})
                if x.get("origen") == "ia-sim" and (r or {}).get("variante", {}).get("estado") != "recomendada": err.append("recomienda una variante de IA que no pasa el umbral para sustituir a la de fuente")
                if x.get("origen") == "ia-juicio" and any("origen" not in b for b in L) and (m not in ("bg", "mundo", "leveo_pvp") or rec.get("auto")): err.append("una propuesta de la IA solo pasa por delante de una de fuente en PvP y con motivo escrito a mano")
                err += [f"empate con «{i}»: no está en esta actividad" for i in rec.get("empate", []) if i not in ids]
                err += [f"papel de «{p['id']}»: no está en esta actividad" for p in rec.get("papeles", []) if p["id"] not in ids]
            for b in L:
                j = J["builds"].get(f"{cid}/{b['id']}")
                if not j: continue
                crit = {x["id"] for x in K["actividades"][m]["criterios"]}
                err += [f"juicio de {b['id']}: criterio «{q}» no existe en {m}" for q in j.get("notas", {}) if q not in crit]
                err += [f"juicio de {b['id']}: nota «{v[0]}» no válida" for v in j.get("notas", {}).values() if v[0] not in K["notas_posibles"]]
                err += [f"juicio de {b['id']}: {x['n']} no existe en el árbol" for x in j.get("talentos", []) if norm(x["n"]) not in talentos]
                if j.get("veredicto", "buena") not in ("buena", "mejorable", "dudosa"): err.append(f"juicio de {b['id']}: veredicto «{j.get('veredicto')}» no válido")
                if j.get("criterios") != K["version"]: err.append(f"juicio de {b['id']}: es de la rúbrica v{j.get('criterios')}, la actual es la v{K['version']}")
            if err: casos.append((f"motor {e['id']}/{m}", err))
    # fichas PvP
    P = leer("pvp")["especs"]
    for e in c["especs"]:
        f, err = P.get(f"{cid}/{e['id']}"), []
        if not f: casos.append((f"ficha PvP {e['id']}", ["falta en data/pvp.json"])); continue
        if not (f["mata"] and f["resuelve"] and f["apertura"]): err.append("falta qué te mata, qué lo resuelve o la apertura")
        if set(f["contra"]) != set(leer("meta")["clases"]): err.append("tiene que haber un plan contra cada una de las 9 clases")
        if any(v[0] not in "bim" for v in f["contra"].values()): err.append("las notas son b, i o m")
        llevan = {norm(t) for m in ("bg", "mundo") for b in e["modos"][m] for t, r in b.get("arbol", {}).items() if r}
        txt = " ".join(y for x in f["resuelve"] for y in x)
        for t in sorted((t["n"] for a in arboles for t in a["talentos"]), key=len, reverse=True):
            if t in txt:
                txt = txt.replace(t, "")
                if llevan and norm(t) not in llevan: err.append(f"«{t}» resuelve algo, pero ninguna build de PvP lo lleva")
        if err: casos.append((f"ficha PvP {e['id']}", err))
    return casos


# efectos que el simulador apunta como «usos» pero que no pulsa nadie: no se exige nombrarlos en la prioridad.
# Si el comprobador pide una habilidad que en realidad es pasiva, añádela aquí; si se pulsa, escríbela en el texto.
PASIVAS = {"Deadly Poison", "Instant Poison", "Deep Wound", "Ignite", "Windfury Totem", "Lacerating Strikes", "Blood Fury"}
# nombres que salen en los textos y que el simulador no «usa» porque son efectos, bufos de antes del combate o recursos de emergencia
NO_SE_PULSAN = {"Clearcasting", "Auto Shot", "Demonic Brand", "Lightning Shield", "Innervate", "Dark Sacrifice"}
USO_MIN = 2.0   # usos por minuto a partir de los cuales una habilidad tiene que salir en «Cómo se juega»


def codigo_sim(orden, arbol):
    n = {norm(k): v for k, v in arbol.items() if v}
    return "-".join("".join(str(n.get(norm(t), 0)) for t in a).rstrip("0") for a in orden).rstrip("-")


def juego(cid, c, avisos):
    """«Cómo se juega» de las builds de raid medidas tiene que contar lo que el simulador hace de verdad."""
    EV, casos = leer("evidencia"), []
    glos = sorted({x["en"] for x in leer("glosario")["lista"]} | set(EV.get("conocidas", {}).get(cid, [])), key=len, reverse=True)
    rx = re.compile(r"(?<![A-Za-z])(" + "|".join(map(re.escape, glos)) + r")(?![A-Za-z])")
    for e in c["especs"]:
        r = EV["especs"].get(f"{cid}/{e['id']}")
        if not r: continue
        usos = {b["codigo"]: b.get("uso") for b in r["builds"]}
        if r.get("variante"): usos[r["variante"]["codigo"]] = r["variante"].get("uso")
        for b in e["modos"]["raid"]:
            u = "arbol" in b and usos.get(codigo_sim(r["orden_talentos"], b["arbol"]))
            if not u: continue
            texto = " ".join(f for q in ("apertura", "prioridad", "area") for f in b.get(q, [])) + " " + b.get("nota", "")
            dichas = set(rx.findall(texto))
            err = [f"el simulador usa {h['n']} {str(h['pm']).replace('.', ',')} veces por minuto y «Cómo se juega» no la nombra"
                   for h in u["habilidades"] if not h.get("mascota") and h["pm"] >= USO_MIN and h["n"] not in PASIVAS and h["n"] not in dichas]
            if err: casos.append((f"juego {e['id']}/raid «{b['titulo']}»", err))
            orden = set(rx.findall(" ".join(f for q in ("apertura", "prioridad") for f in b.get(q, []))))
            avisos += [f"{cid} {b['id']}: el texto manda usar {n} y el simulador no la usa nunca con esta build" for n in sorted(orden)
                       if n in EV.get("conocidas", {}).get(cid, []) and n not in u["usadas"] and n not in NO_SE_PULSAN and n not in {x["n"] for x in u["efectos"]}]
    return casos


MIN_MACROS, MIN_PRIO_LEVEO = 5, 4


def calidad(cid, c, avisos):
    """Avisos (no bloquean): lo que le falta a una clase para llegar al nivel de la guía de mago (CURACION.md, «Mínimos de calidad»)."""
    J = leer("juicios")["recomendaciones"]
    if len(c.get("macros", {}).get("lista", [])) < MIN_MACROS:
        avisos.append(f"{cid}: {len(c.get('macros', {}).get('lista', []))} macros; el mínimo son {MIN_MACROS}, sacadas de guías")
    for e in c["especs"]:
        for m in ("leveo", "leveo_pvp"):
            for b in e["modos"].get(m, []):
                if "tramos" in b and re.search(r"(regla|criterio) de Codex", b.get("fuente", "")) and "Orden" in b.get("fuente", "") + b.get("nota", ""):
                    avisos.append(f"{cid} {b['id']}: el orden de leveo es de Codex; busca uno publicado punto a punto (Mobalytics, Wowhead, vídeos)")
        rec = J.get(f"{cid}/{e['id']}/leveo", {}).get("id")
        b = next((x for x in e["modos"].get("leveo", []) if x["id"] == rec), None)
        if b and (len(b.get("prioridad", [])) < MIN_PRIO_LEVEO or not b.get("area")):
            avisos.append(f"{cid} {b['id']}: «Cómo se juega» del leveo recomendado se queda corto (prioridad por tramos de nivel, área, stats de leveo)")


def main():
    A, mal, n, avisos = leer("arboles")["clases"], 0, 0, []
    for cid in leer("meta")["clases"]:
        c = leer(cid)
        casos = [(f"leveo {m}", ruta(A[cid], L)) for m, L in c["leveo"].items()]
        for sec, bs in (("pve60", c["pve60"]), ("pvp_bg", c["pvp_bg"]["builds"]), ("pvp_mundo", c["pvp_mundo"]["builds"])):
            casos += [(f"{sec} «{x.get('spec') or x['nombre']}»", completa(A[cid], x)) for x in bs if "arbol" in x]
        casos += especs(A[cid], c) + sellos(cid, A[cid], c) + motor(cid, A[cid], c)
        if (DATA / "evidencia.json").exists(): casos += juego(cid, c, avisos)
        calidad(cid, c, avisos)
        faltan = [f"{e['id']}/{m}" for e in c["especs"] for m in ("leveo", "leveo_pvp", "mazmorras", "raid", "bg", "mundo") if not e["modos"].get(m)]
        if faltan: casos.append(("modos", [f"sin ninguna build: {', '.join(faltan)}"]))
        casos.append(("arnés de parche", arnes.revisar(cid, c, leer("meta"), leer("arnes"))))
        for nombre, err in casos:
            n += 1
            if err:
                mal += 1
                print(f"✗ {cid} · {nombre}"); [print(f"    {e}") for e in err]
    e = arnes.revisar("general", leer("general"), leer("meta"), leer("arnes")); n += 1
    if e: mal += 1; print("✗ general · arnés de parche"); [print(f"    {x}") for x in e]
    for a in avisos: print("aviso:", a)
    print(f"{mal} de {n} builds con errores" if mal else f"Todo correcto: {n} builds comprobadas")
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
