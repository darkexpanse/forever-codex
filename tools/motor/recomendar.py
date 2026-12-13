#!/usr/bin/env python3
"""Convierte la evidencia en lo que ve el jugador: qué build recomienda Codex en cada actividad y las variantes de IA.

  python3 tools/motor/recomendar.py            aplica (idempotente): data/juicios.json, data/<clase>.json y data/sellos.json
  python3 tools/motor/recomendar.py --ver      solo enseña lo que cambiaría

1. Builds que pone el motor en Raid, con su sello, y que retira si dejan de cumplir:
   - `<espec>-preset`: el preset de wowsims, si mide más que todas las builds de la guía por encima del umbral. Es de fuente.
   - `<espec>-ia`: la variante que encontró la búsqueda (data/evidencia.json → «variante»). Origen «ia-sim», con su evidencia.
2. Recomendaciones: una por especialización y actividad. Las automáticas (simulación o build única) se rehacen
   siempre; las manuales (consenso o juicio) se conservan y se exige que existan donde hay varias builds.
Reglas y umbrales: CURACION.md, «Motor de evidencia». No necesita el simulador: solo lee data/.
"""
import datetime, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from comprobar import DATA, PASIVAS, codigo_arbol, codigo_sim, leer, norm

HOY = datetime.date.today().isoformat()
MODOS = ("leveo", "leveo_pvp", "mazmorras", "raid", "bg", "mundo")
PAPELES = {"tanque": ("Si vas a tanquear", "tanque"), "sanador": ("Si vas a sanar", "sanador"), "bandera": ("Si llevas la bandera", "bandera")}
def num(x, d=0):
    """Como lo escribe la web: coma decimal y punto de millar solo a partir de 10 000."""
    s = f"{x:,.{d}f}" if abs(x) >= 10000 else f"{x:.{d}f}"
    return s.replace(",", "·").replace(".", ",").replace("·", ".")
def escribir(n, d):
    """Las clases van con sangría de 2 y sin salto final, como están; el resto, con sangría de 1."""
    clase = n in leer("meta")["clases"]
    (DATA / f"{n}.json").write_text(json.dumps(d, ensure_ascii=False, indent=2 if clase else 1) + ("" if clase else "\n"), encoding="utf-8")


def de_sim(orden, cadena):
    return {t: int(x) for a, c in zip(orden, (cadena.split("-") + ["", ""])[:3]) for t, x in zip(a, c) if x != "0"}


def variantes(ev, ver):
    """Publica o retira las builds `<espec>-preset` y `<espec>-ia` según la evidencia."""
    A, S, cambios = leer("arboles")["clases"], leer("sellos"), []
    sim, M = ev["simulador"], ev["metodo"]
    for k, r in sorted(ev["especs"].items()):
        clase, espec = k.split("/")
        c = leer(clase)
        e = next(x for x in c["especs"] if x["id"] == espec)
        raid, v, top = e["modos"]["raid"], r.get("variante"), r["builds"][0]
        # versión con la que se midió esta especialización: si su medida es anterior al simulador actual, se conserva la que ya ponía la guía
        vieja_v = [m.group(0) for x in raid if x.get("puesta_por") == "motor" or x.get("origen") == "ia-sim" for m in [re.search(r"v\d+\.\d+\.\d+", x.get("fuente", ""))] if m]
        sv = sim["version"] if r["fecha"] >= sim["fecha"] or not vieja_v else vieja_v[0]
        propias = [b for b in raid if not b.get("puesta_por") and b.get("origen") != "ia-sim"]
        d = lambda b: b["dps"][b["escenario"]][0]
        pts = lambda arbol: " / ".join(str(sum(arbol.get(t["n"], 0) for t in a["talentos"])) for a in A[clase])
        def juego(i, arbol, u):
            """«Cómo se juega» de una build del motor: el texto repasado a mano si lo hay (`juego_revisado`) y, si no, la lista
            de lo que pulsa el simulador con esa build, por daño. Nunca se copia el texto de otra build."""
            vieja = next((b for b in raid if b["id"] == i), None)
            if vieja and vieja.get("juego_revisado") and vieja.get("arbol") == arbol:
                return {q: vieja[q] for q in ("apertura", "prioridad", "area", "juego_revisado") if q in vieja}
            hab = [h for h in u["habilidades"] if not h.get("mascota") and h["n"] not in PASIVAS and h["pm"] >= 1]
            return {"prioridad": [f"{h['n']}: unas {num(h['pm'], 1)} veces por minuto" + (f" ({num(h['pct'], 0)} % del daño)." if h["pct"] >= 1 else ".") for h in hab],
                    "juego_auto": "Lista sacada de lo que pulsa el simulador con esta build, ordenada por daño. Falta repasarla a mano."}
        nuevas = {}
        # 1) el preset de wowsims, si ninguna build de la guía lo iguala
        guia = [b for b in r["builds"] if any(i in b["guia"] for i in (x["id"] for x in propias))]
        if not set(top["guia"]) & {x["id"] for x in propias} and top["preset"] and (not guia or d(top) >= d(guia[0]) * (1 + M["recomendar_pct"] / 100)):
            arbol, base = de_sim(r["orden_talentos"], top["codigo"]), propias[0]
            esc = next(x for x in r["escenarios"] if x["id"] == top["escenario"])
            nuevas[f"{espec}-preset"] = {"id": f"{espec}-preset", "titulo": "Preset del simulador", "puesta_por": "motor", "puntos": pts(arbol), "arbol": arbol, **juego(f"{espec}-preset", arbol, top["uso"]),
                "nota": f"La añade el motor de Codex: es el reparto que trae wowsims para «{esc['nombre']}» y mide más que las builds que había en la guía"
                        + (f" ({num(d(top))} dps frente a {num(d(guia[0]))} de «{next(x['titulo'] for x in propias if x['id'] in guia[0]['guia'])}»)." if guia else "."),
                "aviso": "Sale de un simulador, no de partidas: los primeros registros de banda (Timesaver, 12 dic) comparan especializaciones, no builds.",
                "fuente": f"wowsims (preset del simulador, {sv}) · Juego: rotación del simulador, resumida por Codex"}
            S["repartos"].setdefault(clase, {}).setdefault(codigo_arbol(A[clase], arbol), {"fuente": f"wowsims (preset del simulador, {sv})", "url": sim["url"], "visto": r["fecha"]})
        # 2) la variante de la búsqueda
        if v and v["estado"] != "descartada":
            arbol = de_sim(r["orden_talentos"], v["codigo"])
            ids = next(x for x in r["builds"] if x["codigo"] == v["desde"])["guia"]
            base = next((b for b in propias if b["id"] in ids), nuevas.get(f"{espec}-preset") or propias[0])
            pasos = "; ".join(f"1 punto de {p['quita']} a {p['pon']}" for p in v["pasos"])
            nuevas[f"{espec}-ia"] = {"id": f"{espec}-ia", "titulo": "Variante del motor", "origen": "ia-sim", "puntos": pts(arbol), "arbol": arbol, **juego(f"{espec}-ia", arbol, v["uso"]),
                "nota": f"Sale de «{base['titulo']}» y el simulador la juega con la misma rotación.",
                "evidencia": f"Sale de «{base['titulo']}» moviendo {pasos}. En el simulador hace un {num(v['gana_pct'], 2)} % más de daño a un objetivo "
                             f"({num(v['dps_antes'][0])} → {num(v['dps_despues'][0])} dps, con {num(v['iteraciones'])} combates por build)."
                             + (f" Quita puntos de {', '.join(v['no_medidos'])}, que no cambian el daño medido: el simulador no sabe lo que pierdes fuera de esa cifra." if v["no_medidos"] else ""),
                "aviso": "Hecha por la IA de Codex con el simulador: ninguna fuente la publica y nadie la ha probado en banda.",
                "fuente": f"Codex IA · simulación con wowsims {sv}"}
            S["repartos"].setdefault(clase, {})[codigo_arbol(A[clase], arbol)] = {"fuente": f"Codex IA · simulación (wowsims {sv})", "url": "data/evidencia.json", "visto": r["fecha"], "origen": "ia-sim"}
        for i, n in nuevas.items():   # los avisos de parche que se añadieron a mano a una build del motor no se pierden al rehacerla
            va = next((x.get("aviso", "") for x in raid if x["id"] == i), "")
            j = va.find(" Anunciado para el ")
            if j >= 0 and "aviso" in n and va[j:] not in n["aviso"]: n["aviso"] += va[j:]
        viejas = {b["id"]: b for b in raid if b not in propias}
        if nuevas != viejas:
            for i in sorted(set(nuevas) | set(viejas)):
                if nuevas.get(i) != viejas.get(i): cambios.append(f"{k}: {'retira' if i not in nuevas else 'publica' if i not in viejas else 'actualiza'} «{i}»")
            e["modos"]["raid"] = propias + list(nuevas.values())
            if not ver: escribir(clase, c)
    # sellos de IA que ya no usa ninguna build
    vivos = {(cl, codigo_arbol(A[cl], b["arbol"])) for cl in leer("meta")["clases"] for e in leer(cl)["especs"] for l in e["modos"].values() for b in l if "arbol" in b}
    for cl, d in S["repartos"].items():
        for cod in [cod for cod, s in d.items() if s.get("origen") == "ia-sim" and (cl, cod) not in vivos]: d.pop(cod)
    if not ver: (DATA / "sellos.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return cambios


def mazmorra(ev, r, e, b):
    """Lo que dice la medida de mazmorra de la build de Mazmorras, y si alguna de Raid la supera con claridad."""
    z, Z = r.get("mazmorra"), ev.get("mazmorra", {})
    if not z: return ""
    if not z["builds"]: return "Sin medida de mazmorra: con varios enemigos, la rotación del preset de wowsims no usa habilidades de área, así que la cifra no valdría."
    cod = codigo_sim(r["orden_talentos"], b["arbol"])
    yo = next((x for x in z["builds"] if x["codigo"] == cod), None)
    if not yo: return ""
    d = lambda x: x["dps"][x["escenario"]][0]
    mot = f"Medida en una tirada de mazmorra ({Z['enemigos']} enemigos de nivel {Z['nivel']}, {Z['duracion']} s, sin bufos de banda): {num(d(yo))} dps."
    otras = {codigo_sim(r["orden_talentos"], x["arbol"]): x["titulo"] for x in e["modos"]["raid"] if "arbol" in x and not x.get("papel")}
    mejor = next((x for x in z["builds"] if x["codigo"] in otras and x["codigo"] != cod), None)
    if mejor and d(mejor) >= d(yo) * 1.03:
        mot += (f" Ojo: «{otras[mejor['codigo']]}», de Raid, mide un {num(100 * (d(mejor) / d(yo) - 1), 0)} % más en esa misma tirada ({num(d(mejor))})."
                " La medida es de una tirada suelta: no cuenta el maná entre tiradas, el control ni lo que aguantas.")
    return mot


def recomendaciones(ev, ver):
    J = leer("juicios") if (DATA / "juicios.json").exists() else {"version": 1, "recomendaciones": {}, "builds": {}, "historial": []}
    K, M = leer("criterios")["version"], ev["metodo"]
    viejas, nuevas, pend, cambios = J["recomendaciones"], {}, [], []
    for clase in leer("meta")["clases"]:
        c = leer(clase)
        for e in c["especs"]:
            r = ev["especs"].get(f"{clase}/{e['id']}")
            dps = {i: (b["dps"][b["escenario"]], b) for b in (r["builds"] if r else []) for i in b["guia"]}
            v = (r or {}).get("variante")
            if v and v["estado"] != "descartada": dps[f"{e['id']}-ia"] = ([v["dps_despues"][0], v["dps_despues"][1]], None)
            if r and any(b["id"] == f"{e['id']}-preset" for b in e["modos"]["raid"]): dps.setdefault(f"{e['id']}-preset", (r["builds"][0]["dps"][r["builds"][0]["escenario"]], None))
            for m in MODOS:
                L, k = e["modos"][m], f"{clase}/{e['id']}/{m}"
                C = [b for b in L if not b.get("papel")] or L
                C = [b for b in C if b.get("origen") != "ia-sim" or (v or {}).get("estado") == "recomendada"] or C
                fuente = [b for b in C if b.get("origen") != "ia-juicio"]
                solo_ia = len(fuente) == 1 and len(C) > 1   # una de fuente y propuestas de la IA por rúbrica: la de fuente sigue delante
                C = fuente or C
                tit = {b["id"]: b["titulo"] for b in L}
                ant = viejas.get(k)
                medidas = sorted((b["id"] for b in C if b["id"] in dps), key=lambda i: -dps[i][0][0])
                if m == "raid" and medidas:
                    i = medidas[0]
                    if ant and ant.get("auto") and ant["id"] in medidas and ant["id"] != i and dps[i][0][0] < dps[ant["id"]][0][0] * (1 + M["publicar_pct"] / 100):
                        i = ant["id"]   # no se cambia de recomendada por una diferencia que no llega al umbral
                    esc = lambda x: dps[x][1]["escenario"] if dps[x][1] else None
                    dif = lambda x: 100 * (dps[i][0][0] / dps[x][0][0] - 1)
                    # empate: menos de un 1 % con el mismo equipo y rotación, o menos de un 3 % si cada una se mide con los suyos
                    emp = [x for x in medidas if x != i and abs(dif(x)) < (M["recomendar_pct"] if esc(x) == esc(i) else 3 * M["recomendar_pct"])]
                    if emp:
                        if ant and ant.get("auto") and ant["id"] in emp + [i]: i, emp = ant["id"], sorted(set(emp + [i]) - {ant["id"]})   # entre empatadas no se cambia la que había
                        mot = "Empate en el simulador: " + ", ".join(f"«{tit[x]}» {num(dps[x][0][0])} dps" for x in [i] + emp) + ". La diferencia es menor que lo que cambia el equipo o el margen de la medida: elige por el equipo que tengas."
                    elif len(medidas) > 1:
                        o = next(x for x in medidas if x != i)
                        mot = f"Es la que más daño hace en el simulador: {num(dps[i][0][0])} dps a un objetivo, un {num(dif(o), 1)} % más que «{tit[o]}» ({num(dps[o][0][0])})."
                    else:
                        mot = f"Medida en el simulador: {num(dps[i][0][0])} dps a un objetivo."
                    if v and v["estado"] == "alternativa" and any(b["id"] == f"{e['id']}-ia" for b in L):
                        mot += f" La variante del motor gana un {num(v['gana_pct'], 1)} %: poco o a costa de talentos que el simulador no mide, así que queda como alternativa."
                    elif not v or v["estado"] == "descartada":
                        mot += f" El motor probó {r['cambios_probados']} cambios de un punto y ninguno pasa el umbral para publicarse."
                    rec = {"id": i, "tipo": "simulacion", "motivo": mot, "auto": True, **({"empate": emp} if emp else {})}
                elif ant and not ant.get("auto") and ant["id"] in tit and ant.get("criterios") == K:
                    rec = ant   # lo decidido a mano (ficha PvP, consenso o resultados) manda sobre lo automático
                elif len(C) == 1:
                    rec = {"id": C[0]["id"], "tipo": "unica", "auto": True, "motivo": "Es la que publica la fuente. La otra es una propuesta de la IA de Codex hecha con la rúbrica: queda como alternativa hasta que una fuente o resultados reales la respalden. Lo que cambia y por qué está en su pestaña «Por qué»." if solo_ia
                                     else "Es la build general de esta actividad; las otras son para un papel concreto." if len(L) > 1 else ""}
                    if m == "mazmorras" and r and "arbol" in C[0]: rec["motivo"] = mazmorra(ev, r, e, C[0])
                else:
                    pend.append(k); continue
                pap = [{"si": PAPELES[b["papel"]][0], "corto": PAPELES[b["papel"]][1], "id": b["id"]} for b in L if b.get("papel") and b["id"] != rec["id"]]
                if pap: rec["papeles"] = pap
                else: rec.pop("papeles", None)
                igual = ant and {q: x for q, x in ant.items() if q != "fecha"} == {q: x for q, x in rec.items() if q != "fecha"}
                rec["fecha"] = ant["fecha"] if igual else rec.get("fecha") if not rec.get("auto") else HOY
                if ant and ant["id"] != rec["id"]:
                    cambios.append(f"{k}: «{ant['id']}» → «{rec['id']}» ({rec['tipo']})")
                    J["historial"].append({"fecha": HOY, "donde": k, "antes": ant["id"], "despues": rec["id"], "tipo": rec["tipo"], "motivo": rec["motivo"]})
                nuevas[k] = rec
    J["recomendaciones"], J["criterios"] = dict(sorted(nuevas.items())), K
    ids = {f"{cl}/{b['id']}" for cl in leer("meta")["clases"] for e in leer(cl)["especs"] for l in e["modos"].values() for b in l}
    J["builds"] = {k: x for k, x in J.get("builds", {}).items() if k in ids}
    if not ver: escribir("juicios", J)
    return cambios, pend


def main():
    ver = "--ver" in sys.argv
    ev = leer("evidencia")
    cv = variantes(ev, ver)
    cr, pend = recomendaciones(leer("evidencia"), ver)
    for x in cv + cr: print(("cambiaría: " if ver else "cambio: ") + x)
    for k in pend: print(f"✗ {k}: hay varias builds y falta el juicio manual (data/juicios.json → recomendaciones, con «criterios» al día)")
    print("Sin cambios" if not cv + cr + pend else "")
    return 1 if pend else 0


if __name__ == "__main__":
    sys.exit(main())
