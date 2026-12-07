#!/usr/bin/env python3
"""Motor de evidencia de Forever Codex: mide las builds de PvE con el simulador de wowsims y busca variantes mejores.

  python3 tools/motor/evidencia.py sanidad              comprueba que el puente reproduce los presets publicados
  python3 tools/motor/evidencia.py medir [clase[/espec]]  mide, desglosa talento a talento y busca; escribe data/evidencia.json
  python3 tools/motor/evidencia.py medir --pendientes   solo lo que cambió (versión del simulador, escenario o builds)
  python3 tools/motor/evidencia.py mazmorras [--pendientes]   las mismas builds contra cuatro enemigos, donde la rotación usa área
  --minutos=N en medir y mazmorras: no empieza otra especialización pasado ese tiempo; se sigue en la pasada siguiente
  python3 tools/motor/evidencia.py resumen              tabla de lo que hay medido

Antes: python3 tools/motor/preparar.py (descarga wowsimcli y clona wowsims en la misma versión).
Qué mide y qué no, umbrales y reglas de sustitución: CURACION.md, «Motor de evidencia».
"""
import copy, datetime, functools, hashlib, json, math, pathlib, re, subprocess, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sim, escenarios as E
from comprobar import DATA, leer, norm

EN = {"druida": "druid", "sacerdote": "priest", "cazador": "hunter", "guerrero": "warrior", "mago": "mage", "picaro": "rogue", "brujo": "warlock", "paladin": "paladin", "chaman": "shaman"}
SALIDA = DATA / "evidencia.json"
# ---- método (si cambias algo aquí, sube METODO["version"] y explica el cambio en CURACION.md) ----
METODO = {
    "version": 1,
    "iter_medida": 10000,        # cada build candidata, en cada escenario
    "iter_confirmacion": 25000,  # por semilla, para dar por buena una variante
    "semillas": [20261207, 77003],
    "error_cribado_pct": 0.10,   # error típico buscado al cribar cambios de un punto
    "paso_min_pct": 0.15,        # ganancia mínima para aceptar un cambio de un punto durante la búsqueda
    "publicar_pct": 0.30,        # ganancia mínima confirmada para publicar la variante como alternativa
    "recomendar_pct": 1.00,      # ganancia mínima confirmada para que pase a ser la recomendada
    "z_min": 4.0,                # la ganancia confirmada tiene que ser al menos z_min veces su error típico
    "rondas_max": 5,
    "seg_por_medida": 4,         # tope de tiempo de cada medida de cribado
}


# ---- escenario de mazmorra (va aparte: cambiarlo no obliga a repetir las medidas de banda) ----
MAZMORRA = {
    "version": 1,
    "enemigos": 4, "nivel": 60, "duracion": 35, "variacion": 5,   # una tirada normal: cuatro enemigos de nivel 60 que duran medio minuto
    "iter": 6000,
    "area_min_pct": 20,   # parte mínima del daño que tiene que caer fuera del primer enemigo...
    "sube_min_pct": 15,   # ...y lo mínimo que tiene que subir el daño de 1 a 4 enemigos para dar por bueno que la rotación usa área
}


def de_mazmorra(s, enemigos=None):
    """El escenario de banda convertido en una tirada de mazmorra: varios enemigos de nivel 60, combate corto y sin
    los bufos, perjuicios ni consumibles de banda (solo quedan los aceites, piedras y venenos del arma)."""
    s = copy.deepcopy(s)
    t = copy.deepcopy(s["encounter"]["targets"][0]); t["level"] = MAZMORRA["nivel"]
    s["encounter"].update(duration=MAZMORRA["duracion"], durationVariation=MAZMORRA["variacion"], targets=[copy.deepcopy(t) for _ in range(enemigos or MAZMORRA["enemigos"])])
    for q in ("raidBuffs", "partyBuffs", "debuffs"): s[q] = {}
    s["player"]["buffs"] = {}
    s["player"]["consumables"] = {q: v for q, v in s["player"].get("consumables", {}).items() if "Imbue" in q}
    return s


def medir_maz(clase, eid, cadena, enemigos=None):
    r = sim.correr(sim.peticion(de_mazmorra(E.escenario(clase, eid, cadena), enemigos), None, MAZMORRA["iter"], METODO["semillas"][0]))
    p = r[3]["raidMetrics"]["parties"][0]["players"][0]
    nom, tot, fuera, area = nombres(clase)[0], 0, 0, {}
    for u in [p] + p.get("pets", []):
        for a in u["actions"]:
            d = [x.get("damage", 0) for x in a["targets"]]
            tot += sum(d); fuera += sum(d[1:])
            if sum(d[1:]) > 0: area[nom.get(a["id"].get("spellId"), "golpes repartidos")] = area.get(nom.get(a["id"].get("spellId"), "golpes repartidos"), 0) + sum(d[1:])
    return r[0], r[1], 100 * fuera / (tot or 1), [k for k, v in sorted(area.items(), key=lambda kv: -kv[1]) if v > 0.03 * tot]


def evaluar_maz(clase, espec, log=print):
    """Mide las mismas builds candidatas en una tirada de mazmorra, pero solo donde la rotación del preset usa área."""
    escs, out, builds = [e for e in E.ESCENARIOS[clase] if espec in e["para"]], {}, []
    for e in escs:   # ¿la rotación de este escenario sabe pelear contra varios?
        cad = E._base(clase, e["id"])[1]["player"]["talentsString"]
        m4, _, fuera, area = medir_maz(clase, e["id"], cad)
        m1 = medir_maz(clase, e["id"], cad, 1)[0]
        vale = fuera >= MAZMORRA["area_min_pct"] and m4 >= m1 * (1 + MAZMORRA["sube_min_pct"] / 100)
        out[e["id"]] = {"vale": vale, "uno": round(m1), "varios": round(m4), "fuera_pct": round(fuera), "area": area}
        log(f"    {e['id']}: 1 enemigo {m1:.0f}, {MAZMORRA['enemigos']} enemigos {m4:.0f}, {fuera:.0f} % fuera del primero {area} -> {'vale' if vale else 'no vale'}")
    for cad in candidatas(clase, espec):
        if pega(clase, de_sim(clase, cad)): continue
        eid = propio(clase, espec, cad)
        d = {e["id"]: medir_maz(clase, e["id"], cad)[:2] for e in escs if out[e["id"]]["vale"] and (not eid or e["id"] == eid)}
        if d:
            mejor = max(d, key=lambda k: d[k][0])
            builds.append({"codigo": cad, "escenario": mejor, "dps": {k: [round(m, 1), round(x, 1)] for k, (m, x) in d.items()}})
    builds.sort(key=lambda b: -b["dps"][b["escenario"]][0])
    return {"fecha": datetime.date.today().isoformat(), "huella": huella_maz(clase, espec), "rotaciones": out, "builds": builds}


def huella_maz(clase, espec):
    return hashlib.sha256(json.dumps([huella(clase, espec), MAZMORRA], sort_keys=True).encode()).hexdigest()[:16]


class Reloj:
    """Presupuesto de tiempo de una pasada: `--minutos N` deja de empezar especializaciones cuando se cumple."""
    def __init__(self, args):
        self.t0, self.tope = time.time(), next((float(a.split("=")[1]) * 60 for a in args if a.startswith("--minutos=")), None)

    def queda(self):
        return self.tope is None or time.time() - self.t0 < self.tope


def cmd_mazmorras(args):
    pend, reloj, ev = "--pendientes" in args, Reloj(args), cargar()
    filtro = next((a for a in args if not a.startswith("--")), "")
    for clase, espec in especs_simulables():
        k = f"{clase}/{espec}"
        if filtro and not (k == filtro or clase == filtro) or k not in ev["especs"] or not E.transcripcion_al_dia(clase): continue
        if pend and ev["especs"][k].get("mazmorra", {}).get("huella") == huella_maz(clase, espec): continue
        if not reloj.queda():
            print(f"Se acabó el tiempo de esta pasada: queda pendiente desde {k}. Vuelve a lanzarlo con --pendientes."); break
        t = time.time(); print(f"== {k}", flush=True)
        ev["especs"][k]["mazmorra"] = evaluar_maz(clase, espec, lambda s: print(s, flush=True))
        guardar(ev)
        print(f"   {time.time() - t:.0f} s", flush=True)


# ---------- talentos: árbol de Codex <-> cadena del simulador ----------
@functools.cache
def _arboles():
    return leer("arboles")["clases"]


@functools.cache
def _orden_sim(clase):
    return [[t["fancyName"] for t in a["talents"]] for a in json.loads((sim.CLON / f"ui/sim/talents/trees/{EN[clase]}.json").read_text())]


@functools.cache
def _campo(clase):
    return {t["fancyName"]: t["fieldName"] for a in json.loads((sim.CLON / f"ui/sim/talents/trees/{EN[clase]}.json").read_text()) for t in a["talents"]}


def a_sim(clase, arbol):
    n = {norm(k): v for k, v in arbol.items() if v}
    return "-".join("".join(str(n.get(norm(t), 0)) for t in a).rstrip("0") for a in _orden_sim(clase)).rstrip("-")


def de_sim(clase, cadena):
    return {t: int(x) for a, c in zip(_orden_sim(clase), (cadena.split("-") + ["", ""])[:3]) for t, x in zip(a, c) if x != "0"}


def pega(clase, arbol, total=51):
    """Por qué no se puede poner este reparto en el juego, o None."""
    n, tot = {norm(k): v for k, v in arbol.items() if v}, 0
    for a in _arboles()[clase]:
        pos = {(t["f"], t["c"]): t for t in a["talentos"]}
        for t in a["talentos"]:
            r = n.get(norm(t["n"]), 0)
            if not r: continue
            tot += r
            if r > t["max"]: return f"{t['n']} pasa del máximo"
            if sum(n.get(norm(x["n"]), 0) for x in a["talentos"] if x["f"] < t["f"]) < 5 * t["f"]: return f"{t['n']}: faltan puntos encima"
            if "pre" in t and n.get(norm(pos[tuple(t["pre"])]["n"]), 0) < pos[tuple(t["pre"])]["max"]: return f"{t['n']}: falta su requisito"
    if total is not None and tot != total: return f"suma {tot} puntos"
    if len(n) != sum(1 for a in _arboles()[clase] for t in a["talentos"] if norm(t["n"]) in n): return "talento desconocido"


@functools.cache
def modelado(clase):
    """Talentos que el código del simulador lee. Los que no lee no cambian nada de lo que mide."""
    go = "\n".join(p.read_text() for p in (sim.CLON / "sim" / EN[clase]).rglob("*.go") if not p.name.endswith("_test.go"))
    return {n: bool(re.search(r"Talents\.%s\b" % (c[0].upper() + c[1:]), go)) for n, c in _campo(clase).items()}


# ---------- medidas ----------
_cache = {}


def medir(clase, eid, cadena, n, semilla):
    k = (clase, eid, cadena, n, semilla)
    if k not in _cache:
        _cache[k] = sim.dps(E.escenario(clase, eid, cadena), None, n, semilla)[:2]
    return _cache[k]


def confirmar(clase, eid, cadena):
    r = [medir(clase, eid, cadena, METODO["iter_confirmacion"], s) for s in METODO["semillas"]]
    return sum(m for m, _ in r) / len(r), math.sqrt(sum(e * e for _, e in r)) / len(r)


def candidatas(clase, espec):
    """Repartos que se miden: los de la guía (banda y mazmorras) y los presets de wowsims de esa especialización."""
    c, out = leer(clase), {}
    e = next(x for x in c["especs"] if x["id"] == espec)
    for modo in ("raid", "mazmorras"):
        for b in e["modos"].get(modo, []):
            if "arbol" in b and b.get("papel") not in ("tanque", "sanador") and not b.get("origen"): out.setdefault(a_sim(clase, b["arbol"]), {"guia": [], "preset": []})["guia"].append(b["id"])
    for esc in E.ESCENARIOS[clase]:
        if espec in esc["para"] and esc["para"][0] == espec:
            out.setdefault(E._base(clase, esc["id"])[1]["player"]["talentsString"].rstrip("-"), {"guia": [], "preset": []})["preset"].append(esc["preset"])
    for cad in E.PRESETS_EXTRA.get(clase, {}).get(espec, []):
        out.setdefault(cad, {"guia": [], "preset": []})["preset"].append(f"{EN[clase]} (otro preset)")
    return out


def propio(clase, espec, cad):
    """Si el reparto es el preset de un escenario, se mide jugando así y no con el equipo y la rotación de otro."""
    return next((e["id"] for e in E.ESCENARIOS[clase] if espec in e["para"] and E._base(clase, e["id"])[1]["player"]["talentsString"].rstrip("-") == cad), None)


def vecinos(clase, arbol):
    """Talentos a los que se puede quitar un punto y talentos a los que se puede añadir uno sin romper el árbol."""
    quita, pon = [], []
    for a in _arboles()[clase]:
        for t in a["talentos"]:
            r = arbol.get(t["n"], 0)
            if r and not pega(clase, {**arbol, t["n"]: r - 1}, None): quita.append(t["n"])
            if r < t["max"] and not pega(clase, {**arbol, t["n"]: r + 1}, None): pon.append(t["n"])
    return quita, pon


def buscar(clase, eid, cadena, log=print):
    """Búsqueda local: en cada ronda mide lo que cuesta quitar cada punto y lo que da añadir cada uno, y prueba
    de verdad los mejores cambios 1 por 1. Para cuando ningún cambio gana más que el umbral."""
    t0 = time.time()
    m0, e0 = medir(clase, eid, cadena, 4000, METODO["semillas"][0] + 1)
    n = int(min(8000, max(1500, (e0 * math.sqrt(4000) / (m0 * METODO["error_cribado_pct"] / 100)) ** 2)))
    n = max(1000, min(n, int(4000 * METODO["seg_por_medida"] / (time.time() - t0))))   # las specs lentas de simular se criban con menos combates y más ruido
    s, pasos, arbol, probados = METODO["semillas"][0], [], de_sim(clase, cadena), 0
    for ronda in range(METODO["rondas_max"]):
        base, eb = medir(clase, eid, a_sim(clase, arbol), n, s)
        quita, pon = vecinos(clase, arbol)
        cq = {t: medir(clase, eid, a_sim(clase, {**arbol, t: arbol[t] - 1}), n, s)[0] - base for t in quita}
        cp = {t: medir(clase, eid, a_sim(clase, {**arbol, t: arbol.get(t, 0) + 1}), n, s)[0] - base for t in pon}
        pares = sorted(((cq[q] + cp[p], q, p) for q in quita for p in pon if q != p
                        and not pega(clase, {**arbol, q: arbol[q] - 1, p: arbol.get(p, 0) + (1 if p != q else 0)})), reverse=True)[:14]
        mejor, ruido = None, 3 * eb * 1.41
        probados += len(quita) + len(pon) + len(pares)
        for _, q, p in pares:
            nuevo = {**arbol, q: arbol[q] - 1, p: arbol.get(p, 0) + 1}
            d = medir(clase, eid, a_sim(clase, nuevo), n, s)[0] - base
            if d > max(METODO["paso_min_pct"] / 100 * base, ruido) and (not mejor or d > mejor[0]): mejor = (d, q, p, nuevo)
        if not mejor: break
        d, q, p, arbol = mejor
        arbol = {k: v for k, v in arbol.items() if v}
        # «utilidad»: quitar ese punto no cambia el daño medido, así que el simulador no sabe lo que se pierde
        pasos.append({"quita": q, "pon": p, "gana": round(d, 1), "utilidad": abs(cq[q]) <= ruido})
        log(f"      ronda {ronda + 1}: -{q} +{p}  {d:+.1f} dps")
    return a_sim(clase, arbol), pasos, n, probados


def desglose(clase, eid, cadena, n):
    """Lo que se pierde al quitar cada talento entero de la build."""
    s, arbol = METODO["semillas"][0], de_sim(clase, cadena)
    base, eb = medir(clase, eid, cadena, n, s)
    mod, out = modelado(clase), []
    for t, r in arbol.items():
        d = medir(clase, eid, a_sim(clase, {k: v for k, v in arbol.items() if k != t}), n, s)[0] - base if mod.get(t) else 0.0
        out.append({"n": t, "r": r, "pct": round(100 * d / base, 2), "modelado": bool(mod.get(t))})
    return sorted(out, key=lambda x: x["pct"]), round(100 * eb * 1.41 / base, 2)


@functools.cache
def nombres(clase):
    """id de hechizo -> nombre en inglés: la base de datos de wowsims y los datos generados de la clase."""
    n = {s["id"]: s["name"] for s in json.loads((sim.CLON / "assets/database/db.json").read_text())["spellIcons"]}
    propios = set()
    for f in (sim.CLON / "sim" / EN[clase]).rglob("spell_data_auto_gen.go"):
        for nom, ids in re.findall(r"^\s+(\w+):\s+spelldata\.Ranked\(([\d, ]+)\)", f.read_text(), re.M):
            for i in map(int, ids.split(",")):
                propios.add(i)
                n.setdefault(i, re.sub(r"(?<=[a-z])(?=[A-Z])", " ", nom).replace(" Triggered", ""))
    return n, propios


def uso(clase, eid, cadena, n=2000):
    """Qué pulsa de verdad el simulador con esa build: usos por minuto y parte del daño de cada habilidad, y cuánto
    tiempo tiene activos los efectos de la clase. Sirve para comprobar que «Cómo se juega» cuenta lo mismo."""
    r = sim.correr(sim.peticion(E.escenario(clase, eid, cadena), None, n, METODO["semillas"][0]))[3]
    nom, propios = nombres(clase)
    dur, its = r["avgIterationDuration"], r["iterationsDone"]
    def filas(u, pet=None):
        out = []
        for a in u["actions"]:
            i = a["id"]
            k = i.get("spellId") or i.get("itemId") or 0
            casts, dano = sum(x.get("casts", 0) for x in a["targets"]) / its, sum(x.get("damage", 0) for x in a["targets"]) / its
            out.append({"id": k, "n": nom.get(k) if i.get("spellId") else None, "pm": casts / dur * 60, "d": dano, "clase": k in propios and bool(i.get("spellId")), "mascota": pet})
        return out
    p = r["raidMetrics"]["parties"][0]["players"][0]
    F = filas(p) + [x for q in p.get("pets", []) for x in filas(q, q.get("name") or "mascota")]
    total = sum(x["d"] for x in F) or 1
    junt = {}
    for x in F:   # los rangos y etiquetas de una misma habilidad, juntos
        if not x["n"]: continue
        j = junt.setdefault((x["n"], x["mascota"]), {"n": x["n"], "pm": 0, "pct": 0, "clase": False, **({"mascota": x["mascota"]} if x["mascota"] else {})})
        j["pm"] += x["pm"]; j["pct"] += 100 * x["d"] / total; j["clase"] |= x["clase"]
    hab = sorted(({**j, "pm": round(j["pm"], 1), "pct": round(j["pct"], 1)} for j in junt.values() if j["pm"] >= 0.3 or j["pct"] >= 1), key=lambda j: -j["pct"])
    aur = {}
    for a in p["auras"]:
        k = a["id"].get("spellId")
        if k in propios and nom.get(k): aur[nom[k]] = max(aur.get(nom[k], 0), round(100 * a.get("uptimeSecondsAvg", 0) / dur))
    return {"escenario": eid, "habilidades": hab, "usadas": sorted({j["n"] for j in junt.values() if j["pm"] > 0.05 or j["pct"] > 0.05}), "efectos": [{"n": k, "pct": v} for k, v in sorted(aur.items(), key=lambda kv: -kv[1]) if 10 <= v]}


def evaluar(clase, espec, log=print):
    escs = [e for e in E.ESCENARIOS[clase] if espec in e["para"]]
    cand, S0 = candidatas(clase, espec), METODO["semillas"][0]
    builds = []
    for cad, o in cand.items():
        if p := pega(clase, de_sim(clase, cad)):
            log(f"    ! {cad}: {p}"); continue
        d = {e["id"]: medir(clase, e["id"], cad, METODO["iter_medida"], S0) for e in escs}
        mejor = propio(clase, espec, cad) or max(d, key=lambda k: d[k][0])
        builds.append({"codigo": cad, "guia": o["guia"], "preset": o["preset"], "escenario": mejor,
                       "dps": {k: [round(m, 1), round(x, 1)] for k, (m, x) in d.items()}})
        log(f"    {cad:44s} {' '.join(f'{k}={m:.0f}' for k, (m, _) in d.items())}  guía={o['guia']} preset={bool(o['preset'])}")
    for b in builds: b["uso"] = uso(clase, b["escenario"], b["codigo"])
    builds.sort(key=lambda b: -b["dps"][b["escenario"]][0])
    top = builds[0]
    eid = top["escenario"]
    final, pasos, n, probados = buscar(clase, eid, top["codigo"], log)
    tal, ruido = desglose(clase, eid, top["codigo"], n)
    r = {"fecha": datetime.date.today().isoformat(), "huella": huella(clase, espec), "orden_talentos": _orden_sim(clase),
         "escenarios": [{"id": e["id"], "nombre": e["nombre"], "preset": e["preset"]} for e in escs],
         "builds": builds, "mejor_fuente": top["codigo"], "cambios_probados": probados, "iter_cribado": n, "talentos": {"codigo": top["codigo"], "escenario": eid, "ruido_pct": ruido, "lista": tal}}
    if pasos:
        (ma, ea), (mb, eb) = confirmar(clase, eid, top["codigo"]), confirmar(clase, eid, final)
        g, z = 100 * (mb - ma) / ma, (mb - ma) / math.sqrt(ea * ea + eb * eb)
        ciegos = sorted({p["quita"] for p in pasos if p["utilidad"]})
        estado = "descartada" if g < METODO["publicar_pct"] or z < METODO["z_min"] else "alternativa" if g < METODO["recomendar_pct"] or ciegos else "recomendada"
        r["variante"] = {"codigo": final, "desde": top["codigo"], "escenario": eid, "pasos": pasos, "dps_antes": [round(ma, 1), round(ea, 2)], "dps_despues": [round(mb, 1), round(eb, 2)],
                         "uso": uso(clase, eid, final), "gana_pct": round(g, 2), "z": round(z, 1), "iteraciones": METODO["iter_confirmacion"] * len(METODO["semillas"]), "no_medidos": ciegos, "estado": estado}
        log(f"    variante {final}: {g:+.2f} % (z={z:.1f}) -> {estado}")
    return r


def huella(clase, espec):
    """Cambia si cambia algo de lo que depende la medida: simulador, método, escenarios o builds candidatas."""
    h = hashlib.sha256(json.dumps([sim.version(), METODO, sorted(candidatas(clase, espec)), E.huella_ts(clase),
                                   [hashlib.sha256(json.dumps(E._base(clase, e["id"])[1], sort_keys=True).encode()).hexdigest() for e in E.ESCENARIOS[clase] if espec in e["para"]]], sort_keys=True).encode())
    return h.hexdigest()[:16]


def especs_simulables():
    return [(c, s) for c, l in E.ESCENARIOS.items() for s in dict.fromkeys(e["para"][0] for e in l)]


def cargar():
    return json.loads(SALIDA.read_text(encoding="utf-8")) if SALIDA.exists() else {"especs": {}, "historial": []}


def guardar(ev):
    commit = subprocess.run(["git", "-C", str(sim.CLON), "log", "-1", "--format=%h %cs"], capture_output=True, text=True).stdout.split()
    ev["simulador"] = {"nombre": "wowsims/forever", "url": "https://github.com/wowsims/forever", "version": sim.version(), "commit": commit[0], "fecha": commit[1]}
    ev["metodo"], ev["mazmorra"] = METODO, MAZMORRA
    # nombres de las habilidades y talentos que el simulador conoce de cada clase: para saber si un texto nombra algo que nunca usa
    ev["conocidas"] = {c: sorted({nombres(c)[0][i] for i in nombres(c)[1] if i in nombres(c)[0]}) for c in E.ESCENARIOS}
    ev["combate"] = "Un objetivo, jefe de nivel 63, 180 s ± 5, con los consumibles, bufos y perjuicios de banda del preset de wowsims. Equipo: el conjunto previo a banda de cada preset."
    SALIDA.write_text(json.dumps(ev, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def cmd_medir(args):
    pend, reloj = "--pendientes" in args, Reloj(args)
    filtro = next((a for a in args if not a.startswith("--")), "")
    ev = cargar()
    for clase, espec in especs_simulables():
        k = f"{clase}/{espec}"
        if filtro and not (k == filtro or clase == filtro): continue
        if not E.transcripcion_al_dia(clase):
            print(f"✗ {k}: wowsims ha cambiado {', '.join(E.FUENTES_TS[clase])}. Repasa la transcripción de tools/motor/escenarios.py y actualiza TS_VISTO; hasta entonces no se mide.", flush=True); continue
        if pend and ev["especs"].get(k, {}).get("huella") == huella(clase, espec): continue
        if not reloj.queda():
            print(f"Se acabó el tiempo de esta pasada: queda pendiente desde {k}. Vuelve a lanzarlo con --pendientes."); break
        t = time.time(); print(f"== {k}", flush=True)
        maz = ev["especs"].get(k, {}).get("mazmorra")
        ev["especs"][k] = evaluar(clase, espec, lambda s: print(s, flush=True))
        if maz: ev["especs"][k]["mazmorra"] = maz   # se rehace con `mazmorras --pendientes`
        guardar(ev)
        print(f"   {time.time() - t:.0f} s", flush=True)


def cmd_uso(_):
    """Rellena «uso» en lo ya medido, sin volver a medir el daño."""
    ev = cargar()
    for k, r in sorted(ev["especs"].items()):
        clase, espec = k.split("/")
        for b in r["builds"]: b["escenario"] = propio(clase, espec, b["codigo"]) or b["escenario"]
        r["builds"].sort(key=lambda b: -b["dps"][b["escenario"]][0])
        for b in r["builds"]: b["uso"] = uso(clase, b["escenario"], b["codigo"])
        if r.get("variante"): r["variante"]["uso"] = uso(clase, r["variante"]["escenario"], r["variante"]["codigo"])
        print(k, flush=True)
    guardar(ev)


def cmd_sanidad(_):
    """1) El puente da lo mismo que el simulador leyendo el preset él solo. 2) Todos los presets son legales y dan un DPS creíble."""
    mal = 0
    for clase, eid, ruta in (("cazador", "mm", "ui/specs/hunter/dps/builds/mm.siml"), ("cazador", "bm", "ui/specs/hunter/dps/builds/bm.siml"), ("sacerdote", "sombras", "ui/specs/priest/dps/defaults.siml")):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            sim.cli("sim", "--infile", ruta, "--outfile", f"{d}/o.json")
            x = json.loads(pathlib.Path(f"{d}/o.json").read_text())["raidMetrics"]["dps"]
        a, ea = x["avg"], x["stdev"] / math.sqrt(x["aggregatorData"]["n"])
        b, eb = medir(clase, eid, E._base(clase, eid)[1]["player"]["talentsString"], 25000, 5)
        z = abs(a - b) / math.sqrt(ea * ea + eb * eb)
        print(f"{'✓' if z < 4 else '✗'} {clase}/{eid}: simulador solo {a:.1f} ± {ea:.1f}, puente {b:.1f} ± {eb:.1f} (z={z:.1f})"); mal += z >= 4
    for clase, l in E.ESCENARIOS.items():
        for e in l:
            cad = E._base(clase, e["id"])[1]["player"]["talentsString"]
            p, (m, x) = pega(clase, de_sim(clase, cad)), medir(clase, e["id"], cad, 2000, 5)
            vacio = medir(clase, e["id"], "", 2000, 5)[0]
            ok = not p and 500 < m < 2500 and vacio < 0.9 * m and a_sim(clase, de_sim(clase, cad)) == cad.rstrip("-")
            print(f"{'✓' if ok else '✗'} {clase}/{e['id']}: {m:.0f} dps con el preset, {vacio:.0f} sin talentos{'  ILEGAL: ' + p if p else ''}"); mal += not ok
    for clase in E.FUENTES_TS:
        ok = E.transcripcion_al_dia(clase)
        print(f"{'✓' if ok else '✗'} {clase}: la transcripción de los presets de TypeScript {'sigue al día' if ok else 'está desfasada (mira TS_VISTO en escenarios.py)'}"); mal += not ok
    print("Sanidad correcta" if not mal else f"{mal} comprobaciones fallan: no te fíes de las medidas")
    return 1 if mal else 0


def cmd_resumen(_):
    ev = cargar()
    print(f"simulador {ev.get('simulador', {}).get('version')} · método v{ev.get('metodo', {}).get('version')}")
    for k, r in sorted(ev["especs"].items()):
        b, v = r["builds"][0], r.get("variante")
        print(f"{k:24s} {b['dps'][b['escenario']][0]:7.1f} ({b['escenario']})  builds={len(r['builds'])}" + (f"  variante {v['gana_pct']:+.2f} % z={v['z']} {v['estado']}" if v else ""))


if __name__ == "__main__":
    a = sys.argv[1:] or ["resumen"]
    sys.exit({"medir": cmd_medir, "mazmorras": cmd_mazmorras, "uso": cmd_uso, "sanidad": cmd_sanidad, "resumen": cmd_resumen}[a[0]](a[1:]) or 0)
