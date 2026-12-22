#!/usr/bin/env python3
"""Genera data/objetos.json desde un clon de github.com/wowsims/forever (MIT). No se edita a mano.

  python3 tools/actualizar_objetos.py /tmp/wowsims      (mismo clon que actualizar_arboles.py)

Entra un objeto si está en la fase actual del juego y tiene origen conocido, o si es botín de mundo con
sufijo aleatorio. Los pesos de stats se leen de los presets del simulador; donde no los publica se usan los
escritos aquí (PROPIOS: LANZA, SANA y los de ESPEC sin archivo), que la web enseña como «pesos de Codex».
"""
import json, pathlib, re, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CLASE = dict(Warrior="guerrero", Paladin="paladin", Hunter="cazador", Rogue="picaro", Priest="sacerdote",
             Shaman="chaman", Mage="mago", Warlock="brujo", Druid="druida")
NUM = {1: "guerrero", 2: "paladin", 3: "cazador", 4: "picaro", 5: "sacerdote", 7: "chaman", 8: "mago", 9: "brujo", 11: "druida"}
PROF = {1: "Alquimia", 2: "Herrería", 3: "Encantamiento", 4: "Ingeniería", 5: "Herboristería", 6: "Inscripción", 8: "Peletería", 9: "Minería", 10: "Desuello", 11: "Sastrería"}
REP = {4: "Neutral", 5: "Amistoso", 6: "Honorable", 7: "Venerado", 8: "Exaltado"}
LANZA = dict(SpellDamage=1, HitRating=1.15, CritRating=.7, HasteRating=.9, Intellect=.23)
SANA = dict(HealingPower=1, MP5=.6, HasteRating=.5, Intellect=.35, CritRating=.3, Spirit=.3)
# (clase, espec): [(título, archivo de presets, constante) o (título, None, pesos propios)], combinaciones de armas
# armas: 2h dos manos · 1h una mano · dual segunda arma · esc escudo · mano objeto de mano izquierda · daga solo dagas
CAST = [["2h"], ["1h", "mano"]]
ESPEC = {
    ("druida", "feral"): ([("Gato", "druid/feral_ep.ts", "CatEp"), ("Oso", "druid/feralbear/ep.ts", "BearEp")], [["2h"], ["1h", "mano"]]),
    ("druida", "equilibrio"): ([("Daño", "druid/balance/presets.ts", "DefaultEpWeights")], CAST),
    ("druida", "restauracion"): ([("Sanación", None, SANA)], CAST),
    ("sacerdote", "disciplina"): ([("Sanación", "priest/healer/presets.ts", "DiscSingleTargetEpWeights")], CAST),
    ("sacerdote", "sagrado"): ([("Sanación", "priest/healer/presets.ts", "HolySingleTargetEpWeights")], CAST),
    ("sacerdote", "sombras"): ([("Daño", "priest/dps/presets.ts", "ShadowEpWeights")], CAST),
    ("cazador", "bestias"): ([("A distancia", "hunter/dps/presets.ts", "TurretEpWeights")], [["2h"], ["1h", "dual"]]),
    ("cazador", "punteria"): ([("A distancia", "hunter/dps/presets.ts", "TurretEpWeights")], [["2h"], ["1h", "dual"]]),
    ("cazador", "supervivencia"): ([("Cuerpo a cuerpo", "hunter/dps/presets.ts", "MeleeEpWeights"), ("Alternando", "hunter/dps/presets.ts", "WeaveEpWeights")], [["2h"], ["1h", "dual"]]),
    ("guerrero", "armas"): ([("Daño", "warrior/dps/presets.ts", "PreBiSArmsEpWeights")], [["2h"]]),
    ("guerrero", "furia"): ([("Daño", "warrior/dps/presets.ts", "PreBiSFuryEpWeights")], [["1h", "dual"]]),
    ("guerrero", "proteccion"): ([("Tanque", "warrior/protection/presets.ts", "PreBiSBalancedEpWeights")], [["1h", "esc"]]),
    ("mago", "arcano"): ([("Daño", None, {**LANZA, "ArcaneDamage": .8})], CAST),
    ("mago", "fuego"): ([("Daño", None, {**LANZA, "FireDamage": .95})], CAST),
    ("mago", "escarcha"): ([("Daño", None, {**LANZA, "FrostDamage": 1})], CAST),
    ("picaro", "asesinato"): ([("Daño", "rogue/dps/presets.ts", "EP_PRESET_ASSASSINATION")], [["1h daga", "dual daga"]]),
    ("picaro", "combate"): ([("Daño", "rogue/dps/presets.ts", "EP_PRESET_COMBAT_SINISTER")], [["1h", "dual"]]),
    ("picaro", "sutileza"): ([("Daño", "rogue/dps/presets.ts", "EP_PRESET_SUBTLETY")], [["1h", "dual"]]),
    ("brujo", "afliccion"): ([("Daño", None, {**LANZA, "ShadowDamage": 1})], CAST),
    ("brujo", "demonologia"): ([("Daño", None, {**LANZA, "ShadowDamage": .5, "FireDamage": .5})], CAST),
    ("brujo", "destruccion"): ([("Daño", None, {**LANZA, "FireDamage": .9})], CAST),
    ("paladin", "sagrado"): ([("Sanación", None, {**SANA, "CritRating": .6, "Spirit": .05})], [["1h", "esc"], ["1h", "mano"], ["2h"]]),
    ("paladin", "proteccion"): ([("Tanque", None, dict(Stamina=1.15, Strength=.6, Agility=.5, ExpertiseRating=1.5, HitRating=.4, DefenseRating=.45, BlockValue=.6, SpellDamage=.5, HolyDamage=.5, Intellect=.2, Armor=.07, BonusArmor=.07, MainHandDps=1))], [["1h", "esc"]]),
    ("paladin", "reprension"): ([("Daño", "paladin/retribution/presets.ts", "UnsealedWrathEpWeights")], [["2h"]]),
    ("chaman", "elemental"): ([("Daño", "shaman/elemental/presets.ts", "DefaultEpWeights")], [["1h", "esc"], ["1h", "mano"], ["2h"]]),
    ("chaman", "mejora"): ([("Daño", "shaman/enhancement/presets.ts", "PreRaidEpWeights")], [["2h"]]),
    ("chaman", "restauracion"): ([("Sanación", None, {**SANA, "Spirit": .05})], [["1h", "esc"], ["1h", "mano"], ["2h"]]),
}


def main(repo):
    git = lambda *a: subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True, text=True).stdout
    ver = lambda f: git("show", f"HEAD:{f}")
    commit, fecha = git("log", "-1", "--format=%h %cs").split()
    enum = lambda n, t=ver("proto/common.proto"): {a[len(n):]: int(b) for a, b in re.findall(r"(\w+)\s*=\s*(\d+)", re.search(r"enum " + n + r" \{(.*?)\n\}", t, re.S)[1])}
    STAT, ARM, WEP, RAN = enum("Stat"), enum("ArmorType"), enum("WeaponType"), enum("RangedWeaponType")
    ESPECIAL = {"MainHandDps": "mh", "OffHandDps": "oh", "RangedDps": "rd"}

    cap = ver("ui/sim/player/classes/capabilities_auto_gen.ts")
    bloque = lambda n: dict(re.findall(r"\[Class\.Class(\w+)\]: \[(.*?)\],?\n", re.sub(r"\n\t\t+", "", re.search(n + r"[^=]*= \{(.*?)\n\};", cap, re.S)[1]) + "\n"))
    clases = {}
    for en, es in CLASE.items():
        clases[es] = {
            "armadura": max(ARM[x] for x in re.findall(r"ArmorType\.ArmorType(\w+)", bloque("CLASS_ARMOR_TYPES")[en])),
            "armas": {WEP[w]: int(b == "true") for w, b in re.findall(r"WeaponType\.WeaponType(\w+),\s*canUseTwoHand: (\w+)", bloque("CLASS_WEAPON_TYPES")[en])},
            "distancia": [RAN[x] for x in re.findall(r"RangedWeaponType\.RangedWeaponType(\w+)", bloque("CLASS_RANGED_WEAPON_TYPES")[en])]}

    def pesos(archivo, const):
        t = ver(f"ui/specs/{archivo}")
        i = re.search(r"const " + const + r"\b[^=]*=", t).end()
        fin = re.search(r"\nexport |\nconst |\Z", t[i:]).start()
        return {a: float(b) for a, b in re.findall(r"(?:Stat\.Stat|PseudoStat\.PseudoStat)(\w+)\]?:\s*(-?[\d.]+)", t[i:i + fin])}

    especs = {}
    for (c, e), (listas, armas) in ESPEC.items():
        L = []
        for titulo, archivo, p in listas:
            crudo = pesos(archivo, p) if archivo else p
            assert len(crudo) > 4, (c, e, titulo)
            L.append({"titulo": titulo, "origen": "wowsims" if archivo else "codex",
                      "pesos": {str(STAT[k]) if k in STAT else ESPECIAL[k]: round(v, 3) for k, v in crudo.items() if (k in STAT or k in ESPECIAL) and v}})
        especs.setdefault(c, {})[e] = {"listas": L, "armas": armas}

    D = json.loads(ver("assets/database/db.json"))
    zona, npc, fac = ({x["id"]: x["name"] for x in D[k]} for k in ("zones", "npcs", "factions"))
    def origen(s):
        k, v = next(iter(s.items())); z = zona.get(v.get("zoneId"), "")
        if k == "drop": return ", ".join(x for x in ({"Trash": "Enemigos normales"}.get(npc.get(v.get("npcId")), npc.get(v.get("npcId"))) or v.get("category") or v.get("otherName", "").replace("World Drop", "Botín de mundo"), z) if x) or "Botín"
        if k == "quest": return f"Misión: {v.get('name', '?')}" + (f", {z}" if z else "")
        if k == "soldBy": return f"Vende {v.get('npcName') or npc.get(v.get('npcId'), '?')}" + (f", {z}" if z else "")
        if k == "crafted": return f"Fabricado: {PROF.get(v.get('profession'), 'profesión')}"
        if k == "rep": return f"Reputación: {fac.get(v.get('repFactionId'), '?')}, {REP.get(v.get('repLevel'), '?')}"
        return "Recompensa de PvP"
    suf, obj = {}, []
    sufs = {s["id"]: s for s in D["randomSuffixes"]}
    for x in D["items"]:
        F, o = x.get("sources", []), x["scalingOptions"]["0"]
        if x["phase"] != 1 or not x.get("type") or not (F or x.get("randomSuffixOptions")): continue
        y = {"i": x["id"], "n": x["name"], "t": x["type"], "q": x["quality"], "l": min(60, max(x.get("reqLvl", 1), o.get("ilvl", 65) - 5))}
        # muchas recompensas de misión piden nivel 1 o ninguno: cuenta el nivel de objeto menos 5, que es lo normal en el juego
        if y["l"] > x.get("reqLvl", 0) + 2: y["sl"] = 1
        for a, b in (("a", "armorType"), ("w", "weaponType"), ("h", "handType"), ("r", "rangedWeaponType"), ("f", "factionRestriction"), ("v", "weaponSpeed"), ("ico", "icon")):
            if x.get(b): y[a] = x[b]
        if o.get("weaponDamageMax") and x.get("weaponSpeed"): y["d"] = round((o["weaponDamageMin"] + o["weaponDamageMax"]) / 2 / x["weaponSpeed"], 1)  # como en el tooltip
        if o.get("stats"): y["s"] = {k: v for k, v in o["stats"].items() if v}
        if x.get("classAllowlist"): y["c"] = [NUM[n] for n in x["classAllowlist"] if n in NUM]
        if x.get("itemEffects"): y["x"] = 1
        if x.get("unique"): y["u"] = 1
        # bando: solo si TODAS las formas de conseguirlo son de la misma facción
        b = {next(iter(s.values())).get("faction", 0) for s in F}
        if not y.get("f") and len(b) == 1 and b != {0}: y["f"] = b.pop()
        if F and all("pvp" in s for s in F): y["p"] = 1
        y["o"] = list(dict.fromkeys(origen(s) for s in F))[:2] or ["Botín de mundo o subasta"]
        if x.get("randomSuffixOptions") and o.get("randPropPoints"):
            y["R"] = [o["randPropPoints"], x["randomSuffixOptions"]]
            for i in x["randomSuffixOptions"]:
                st = sufs[i].get("stats") or sufs[i].get("unitStats", {}).get("stats", [])   # desde v1.0.95, bajo unitStats
                suf[i] = [sufs[i]["name"], {str(k): v for k, v in enumerate(st) if v}]
        obj.append(y)
    obj.sort(key=lambda y: y["i"])
    sal = {"fuente": "https://github.com/wowsims/forever", "commit": commit, "fecha": fecha, "clases": clases, "especs": especs, "sufijos": suf}
    txt = json.dumps(sal, ensure_ascii=False, separators=(",", ":"), sort_keys=True)[:-1] + ',"objetos":[\n' + ",\n".join(json.dumps(y, ensure_ascii=False, separators=(",", ":")) for y in obj) + "\n]}\n"
    (RAIZ / "data/objetos.json").write_text(txt, encoding="utf-8")
    print(f"{len(obj)} objetos desde wowsims {commit} ({fecha}), {len(txt) // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1])
