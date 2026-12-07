#!/usr/bin/env python3
"""Puente con el simulador de wowsims/forever (wowsimcli).

Monta la misma petición que monta la web del simulador para un jugador solo (sim_request.go, individualSimRequest):
el jugador en el primero de cinco grupos, con los bufos de banda y de grupo, los perjuicios y el combate del preset.
Solo cambia lo que Codex quiere medir: los talentos, las iteraciones y la semilla.
"""
import copy, json, math, os, pathlib, subprocess, tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent.parent
EXT = pathlib.Path(os.environ.get("CODEX_EXT", pathlib.Path.home() / "ext"))
CLON, CLI = EXT / "wowsims", EXT / "simbin" / "wowsimcli"


def cli(*args, entrada=None):
    r = subprocess.run([str(CLI), *args], cwd=CLON, input=entrada, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"wowsimcli {' '.join(args)}: {r.stderr.strip()[-600:]}")
    return r.stdout


def version():
    return cli("version").strip()


def leer_siml(ruta):
    """Un .siml del clon como protojson (IndividualSimSettings, EquipmentSpec o APLRotation)."""
    return json.loads(cli("siml", "parse", "-json", str(ruta)))


def cargar_build(base, build):
    """Una build de preset encima de los valores por defecto de su spec: lo mismo que hace LoadBuild (sim/siml/build.go)."""
    s, p, bp = copy.deepcopy(base), None, build.get("player", {})
    p = s.setdefault("player", {})
    if bp.get("rotation") and bp["rotation"].get("type", "TypeAPL") != "TypeAuto": p["rotation"] = bp["rotation"]
    for k in ("equipment", "talentsString", "consumables", "buffs"):
        if bp.get(k): p[k] = bp[k]
    p["enableItemSwap"] = bool(bp.get("itemSwap") and bp.get("enableItemSwap"))
    if bp.get("itemSwap"): p["itemSwap"] = bp["itemSwap"]
    for k in ("partyBuffs", "raidBuffs", "debuffs"):
        if k in build: s[k] = build[k]
    if "encounter" in build:
        s["encounter"], s["tanks"], s["targetDummies"] = build["encounter"], build.get("tanks", []), build.get("targetDummies", 0)
        if bp.get("healingModel"): p["healingModel"] = bp["healingModel"]
    spec = next((k for k, v in bp.items() if isinstance(v, dict) and "options" in v), None)
    if spec:
        for k in [k for k, v in p.items() if isinstance(v, dict) and ("options" in v or k == spec) and k not in ("consumables", "buffs")]: p.pop(k)
        p[spec] = bp[spec]
        p["distanceFromTarget"], p["inFrontOfTarget"] = bp.get("distanceFromTarget", 0), bp.get("inFrontOfTarget", False)
        for k in ("race", "profession1", "profession2"):
            if bp.get(k): p[k] = bp[k]
        if bp.get("reactionTimeMs"): p["reactionTimeMs"], p["reactionTimeMaxMs"] = bp["reactionTimeMs"], bp.get("reactionTimeMaxMs", 0)
        if bp.get("channelClipDelayMs") or bp.get("channelClipDelayMaxMs"):
            p["channelClipDelayMs"], p["channelClipDelayMaxMs"] = bp.get("channelClipDelayMs", 0), bp.get("channelClipDelayMaxMs", 0)
    return s


def peticion(s, talentos=None, iteraciones=3000, semilla=1):
    p = copy.deepcopy(s.get("player", {}))
    if talentos is not None: p["talentsString"] = talentos
    if "Enchanting" not in (p.get("profession1"), p.get("profession2")):   # los anillos solo se encantan con Encantamiento
        for i in (10, 11):
            it = p.get("equipment", {}).get("items", [])
            if i < len(it) and it[i]: it[i].pop("enchant", None)
    raid = {"parties": [{"players": [p], "buffs": s.get("partyBuffs", {})}, {}, {}, {}, {}],
            "buffs": s.get("raidBuffs", {}), "debuffs": s.get("debuffs", {})}
    if s.get("tanks"): raid["tanks"] = s["tanks"]
    if s.get("targetDummies"): raid["targetDummies"] = s["targetDummies"]
    return {"raid": raid, "encounter": s["encounter"], "simOptions": {"iterations": iteraciones, "randomSeed": str(semilla)}, "type": "SimTypeIndividual"}


def correr(pet):
    """Devuelve (dps medio, error típico de la media, iteraciones, resultado completo)."""
    with tempfile.TemporaryDirectory() as d:
        (pathlib.Path(d) / "in.json").write_text(json.dumps(pet))
        cli("sim", "--infile", f"{d}/in.json", "--outfile", f"{d}/out.json")
        r = json.loads((pathlib.Path(d) / "out.json").read_text())
    if r.get("error"): raise RuntimeError(str(r["error"].get("message", r["error"]))[:3000])
    m = r["raidMetrics"]["dps"]
    n = m["aggregatorData"]["n"]
    return m["avg"], m["stdev"] / math.sqrt(n), n, r


def dps(s, talentos=None, iteraciones=3000, semilla=1):
    return correr(peticion(s, talentos, iteraciones, semilla))[:3]
