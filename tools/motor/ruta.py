#!/usr/bin/env python3
"""Escribe una ruta de leveo juzgada por la IA (origen «ia-juicio») o una build alternativa, a partir de un JSON corto.

  python3 tools/motor/ruta.py propuesta.json [--ver]

propuesta.json:
  {"clase": "cazador", "espec": "punteria", "modo": "leveo_pvp",
   "id": "mm-mundo-lv",                 build que se sustituye (misma id) o id nueva para añadir una alternativa
   "titulo": "…", "base": "mm-mundo-lv",  al añadir: título y build de la que hereda «Cómo se juega» si no se da otro
   "orden": [["Hawk Eye", 3], ["Lethal Attacks", 5], …],   talento y rango al que llega en ese paso; tiene que sumar 51
   "por_que": {"10-19": "…", "20-29": "…"},                 una frase por tramo: qué buscas tener a ese nivel
   "evidencia": "qué cambia respecto a lo que había y por qué", "arbol_de": "de qué fuente sale el reparto final",
   "juicio": {"veredicto": "…", "resumen": "…", "notas": {criterio: [nota, motivo]}, "talentos": [{"n": …, "por": …}]}}
  Con "arbol": {…} en lugar de "orden" crea una build de reparto final (BG, mundo).

Comprueba que el orden se puede poner en el juego, escribe la build con su etiqueta de IA, la sella con origen
«ia-juicio» y guarda el juicio. Reglas: CURACION.md, «Rúbrica y juicios».
"""
import datetime, json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from comprobar import DATA, codigo_arbol, codigo_orden, completa, leer, norm, ruta

HOY = datetime.date.today().isoformat()
TRAMOS = [(10, 19), (20, 29), (30, 39), (40, 49), (50, 60)]


def tramos(arboles, orden, por_que):
    nombres = {norm(t["n"]): t["n"] for a in arboles for t in a["talentos"]}
    r, nivel, pasos = {}, 10, []
    for talento, meta in orden:
        n = nombres[norm(talento)]
        for _ in range(meta - r.get(n, 0)):
            r[n] = r.get(n, 0) + 1
            pasos.append((nivel, n, r[n])); nivel += 1
    out = []
    for a, b in TRAMOS:
        det = []
        for lv, n, rg in (p for p in pasos if a <= p[0] <= b):
            if det and det[-1]["talento"] == n: det[-1]["_fin"], det[-1]["_r1"] = lv, rg
            else: det.append({"talento": n, "_ini": lv, "_fin": lv, "_r0": rg, "_r1": rg})
        det = [{"niveles": str(d["_ini"]) if d["_ini"] == d["_fin"] else f"{d['_ini']}-{d['_fin']}", "talento": d["talento"],
                "rango": str(d["_r1"]) if d["_r0"] == d["_r1"] else f"{d['_r0']}→{d['_r1']}", "codex": True} for d in det]
        out.append({"niveles": f"{a}-{b}", "talentos": " · ".join(f"{d['talento']} {d['rango']}" for d in det), "detalle": det, "por_que": por_que.get(f"{a}-{b}", ""), "nota": ""})
    return out


def main(args):
    P, ver = json.loads(pathlib.Path(args[0]).read_text(encoding="utf-8")), "--ver" in args
    cl, A, K = P["clase"], leer("arboles")["clases"][P["clase"]], leer("criterios")["version"]
    c, S, J = leer(cl), leer("sellos"), leer("juicios")
    e = next(x for x in c["especs"] if x["id"] == P["espec"])
    L = e["modos"][P["modo"]]
    vieja = next((b for b in L if b["id"] == P["id"]), None)
    base = vieja or next(b for m in e["modos"].values() for b in m if b["id"] == P["base"])
    b = {"id": P["id"], "titulo": P.get("titulo") or base["titulo"], "origen": "ia-juicio"}
    if "orden" in P:
        b["tramos"] = tramos(A, P["orden"], P.get("por_que", {}))
        tot = [sum(int(d["rango"].split("→")[-1]) - (int(d["rango"].split("→")[0]) - 1 if "→" in d["rango"] else int(d["rango"]) - 1) for t in b["tramos"] for d in t["detalle"] if norm(d["talento"]) in {norm(x["n"]) for x in a["talentos"]}) for a in A]
        b["puntos"] = " / ".join(map(str, tot))
        err = ruta(A, {**b, "puntos_final": b["puntos"]})
        S["rutas"].setdefault(cl, {})[codigo_orden(A, b)] = {"fuente": f"Codex IA · juicio (rúbrica v{K})", "url": "data/juicios.json", "visto": HOY, "origen": "ia-juicio"}
    else:
        b["arbol"] = P["arbol"]
        b["puntos"] = " / ".join(str(sum(P["arbol"].get(t["n"], 0) for t in a["talentos"])) for a in A)
        err = completa(A, b)
        S["repartos"].setdefault(cl, {})[codigo_arbol(A, b["arbol"])] = {"fuente": f"Codex IA · juicio (rúbrica v{K})", "url": "data/juicios.json", "visto": HOY, "origen": "ia-juicio"}
    if err: sys.exit("No se puede poner en el juego:\n  " + "\n  ".join(err))
    for q in ("apertura", "prioridad", "area"):
        if P.get(q) or base.get(q): b[q] = P.get(q) or base[q]
    b["nota"] = P.get("nota", "")
    b["evidencia"], b["aviso"] = P["evidencia"], P.get("aviso", "Orden puesto por la IA de Codex con su rúbrica: ninguna fuente lo publica así." if "orden" in P else "Propuesta de la IA de Codex con su rúbrica: ninguna fuente la publica y no está probada.")
    if P.get("arbol_de"): b["arbol_de"] = P["arbol_de"]
    b["fuente"] = P.get("fuente") or (f"Árbol: {P.get('arbol_de', 'Codex')} · Orden y juego: Codex IA (juicio, rúbrica v{K})" if "orden" in P else f"Codex IA · juicio (rúbrica v{K})")
    b = {k: v for k, v in b.items() if v != ""}
    e["modos"][P["modo"]] = [b if x["id"] == P["id"] else x for x in L] if vieja else L + [b]
    J["builds"][f"{cl}/{P['id']}"] = {"criterios": K, "fecha": HOY, **P["juicio"]}
    print(f"{cl}/{P['espec']}/{P['modo']} «{b['titulo']}» {b['puntos']}: {'sustituye a la que había' if vieja else 'se añade como alternativa'}")
    if ver: return
    (DATA / f"{cl}.json").write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "sellos.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (DATA / "juicios.json").write_text(json.dumps(J, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
