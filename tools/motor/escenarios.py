#!/usr/bin/env python3
"""Escenarios de simulación: con qué equipo, rotación, consumibles y bufos se mide cada especialización.

Salen de los presets que publica wowsims/forever en ui/specs. Donde el preset es un .siml o un .build.json se lee tal cual.
Donde solo existe en TypeScript (mago, pícaro, guerrero y druida feral) está transcrito aquí a mano, campo a campo, y
`FUENTES_TS` apunta los archivos de los que sale: si cambian, evidencia.py avisa y hay que repasar la transcripción.
"""
import copy, functools, hashlib, json, re
import sim

S = "ui/specs/"


@functools.cache
def _consumibles():
    t = (sim.CLON / "ui/features/settings/model/consumables_auto_gen.ts").read_text()
    return {n: int(i) for n, i in re.findall(r"export const (\w+) = \{ id: (\d+)", t)}


def C(n):
    return _consumibles()[n]


def _json(r):
    return json.loads((sim.CLON / S / r).read_text())


@functools.cache
def _combate():
    """El combate por defecto de la web del simulador: 180 s ± 5 contra un jefe de nivel 63."""
    return sim.leer_siml(S + "priest/dps/defaults.siml")["encounter"]


def _manual(clase, campo, opciones, raza, equipo, apl, talentos, consumibles, raid, perso, debuffs, grupo=None, otros=None):
    p = {"race": raza, "class": clase, "equipment": equipo, "consumables": consumibles, "buffs": perso, campo: {"options": opciones},
         "talentsString": talentos, "rotation": apl, "reactionTimeMs": 150, "reactionTimeMaxMs": 350, **(otros or {})}
    return {"raidBuffs": raid, "partyBuffs": grupo or {}, "debuffs": debuffs, "player": p, "encounter": copy.deepcopy(_combate())}


def _ocultar(apl, grupos):
    """Lo que hace la rotación «simple» de la web: esconder o enseñar grupos enteros de la APL."""
    apl = copy.deepcopy(apl)
    for a in apl["priorityList"]:
        g = a.get("action", {}).get("groupReference", {}).get("groupName")
        if g in grupos: a["hide"] = grupos[g]
        if not a.get("hide"): a.pop("hide", None)
    return apl


def _variables(apl, valores):
    apl = copy.deepcopy(apl)
    for v in apl["valueVariables"]:
        if v["name"] in valores: v["value"] = {"const": {"val": valores[v["name"]]}}
    return apl


# ---------- transcritos de TypeScript ----------
FUENTES_TS = {
    "mago": ["mage/dps/presets.ts", "mage/dps/spec.ts"],
    "picaro": ["rogue/dps/presets.ts", "rogue/dps/spec.ts"],
    "guerrero": ["warrior/dps/presets.ts", "warrior/dps/spec.ts", "warrior/shared/presets.ts"],
    "druida": ["druid/feralcat/presets.ts", "druid/feralcat/spec.ts"],
}


def _mago(equipo, apl, talentos, imbue, distancia=20):
    cons = {"flaskId": C("FlaskOfSupremePower"), "foodId": C("LobsterStew"), "mhImbueId": C("WizardOil"), "mhWeaponImbueId": C(imbue), "resourcePotId": C("MajorManaPotion"),
            "elixirIds": [C("GreaterArcaneElixir"), C("ElixirOfTheWhale"), C("GreaterMagebloodElixir"), C("ElixirOfThePhalanx")],
            # v1.0.118: el preset suma el pergamino explosivo de escarcha y el familiar gato
            "explosiveId": C("ScrollOfGreaterCryoblast"), "extraIds": [C("ScrollOfCatFamiliar")]}
    return _manual("ClassMage", "mage", {"classOptions": {"defaultMageArmor": "MageArmorMageArmor"}}, "RaceHuman",
                   _json(f"mage/dps/gear_sets/{equipo}.gear.json"), _json(f"mage/dps/apls/{apl}.apl.json"), talentos, cons,
                   {"prayerOfSpirit": True, "arcaneIntellect": True, "markOfTheWild": True, "powerWordFortitude": True, "moonkinAura": True},
                   {"greaterBlessingOfKings": True, "greaterBlessingOfWisdom": 1}, {"curseOfElements": True, "judgementOfWisdom": True},
                   {"manaSpringTotem": 2, "manaTideTotems": 1, "darkInspiration": 5},
                   {"channelClipDelayMs": 100, "channelClipDelayMaxMs": 250, "distanceFromTarget": distancia, "profession1": "Engineering", "profession2": "Tailoring"})


def _picaro(equipo, talentos, punalada=False, veneno_mh="instant"):
    # v1.0.95: frasco de precisión, Elixir of Minor Force, Juju Power y piedras elementales; Combate y Sutileza Death Mark
    # llevan Deadly Poison en la mano principal («Deadly MH»), Mutilate e Instant MH como antes.
    mh, oh = ("InstantPoisonVI", "DeadlyPoisonIV") if veneno_mh == "instant" else ("DeadlyPoisonIV", "InstantPoisonVI")
    cons = {"flaskId": C("FlaskOfNaturalPrecision"), "elixirIds": [C("ElixirOfTheMongoose"), C("ElixirOfGreaterFortitude"), C("ElixirOfMinorForce")],
            "extraIds": [C("JujuMight"), C("JujuPower"), C("GroundScorpokAssay"), C("DragonbreathChili")],
            "foodId": C("SwiftstrikeSteak"), "offensivePotId": C("MajorFrenzyPotion"), "conjuredId": C("ThistleTea"), "mhImbueId": C("ElementalSharpeningStone"), "ohImbueId": C("ElementalSharpeningStone"),
            "mhWeaponImbueId": C(mh), "ohWeaponImbueId": C(oh)}
    apl = _variables(_json("rogue/dps/apls/default.apl.json"), {"Start In Stealth": "false", "Use Backstab": "true" if punalada else "false", "Use Expose Armor": "false"})
    return _manual("ClassRogue", "rogue", {"classOptions": {}}, "RaceHuman", _json(f"rogue/dps/gear_sets/{equipo}/{equipo}_preraid.gear.json"), apl, talentos, cons,
                   {"markOfTheWild": True, "strengthOfEarthTotem": 1, "windfuryTotem": True, "battleShout": 1, "leaderOfThePack": True, "graceOfAirTotem": 1, "powerWordFortitude": True},
                   {"greaterBlessingOfKings": True, "greaterBlessingOfMight": 1}, {"curseOfRecklessness": True, "giftOfArthas": True, "sunderArmor": True, "curseOfElements": True},
                   otros={"distanceFromTarget": 5})


def _picaro_snd(s, talentos):
    """Como la web de wowsims (v1.0.95, derivedSettings de spec.ts): Slice and Dice solo con Improved Slice and Dice 3/3
    (sexto dígito del árbol de Asesinato)."""
    a = talentos.split("-")[0]
    con = len(a) > 5 and a[5] == "3"
    s["player"]["rotation"] = _variables(s["player"]["rotation"], {"Use Slice and Dice": "true" if con else "false"})
    return s


def _guerrero(equipo, apl, talentos, dos_manos):
    cons = {"flaskId": C("FlaskOfNaturalAggression"), "foodId": C("SmokedDesertDumplings"), "explosiveId": C("SAFTCleverDynamite"), "mhImbueId": C("ElementalSharpeningStone"),
            "extraIds": [C("GoblinSapperCharge"), C("JujuPower"), C("JujuMight"), C("BoglingRoot"), C("ROIDS"), C("DragonbreathChili")],
            "elixirIds": [C("ElixirOfTheMongoose")], "resourcePotId": C("MightyRagePotion")}
    if not dos_manos: cons["ohImbueId"] = C("ElementalSharpeningStone")   # v1.0.95: piedra elemental en las dos manos
    # rotación «simple» por defecto: ayuda con Sunder Armor, sin Recklessness, con cambio de actitud, Overpower, Rend y Hamstring
    rot = _ocultar(_json(f"warrior/dps/apls/{apl}.apl.json"), {"Recklessness ON/OFF": True, "Stance Dance ON/OFF": False, "Sunder Armor": False, "Sunder Armor: Refresh": True,
                                                               "Overpower Weaving": False, "Rend Weave ON/OFF": False, "Hamstring Weave ON/OFF": False})
    op = {"classOptions": {"queueDelay": 250, "startingRage": 50, "useBattleShout": True, "defaultStance": "WarriorStanceBerserker", "stanceSnapshot": True}}
    return _manual("ClassWarrior", "dpsWarrior", op, "RaceOrc", _json(f"warrior/dps/gear_sets/{equipo}.gear.json"), rot, talentos, cons,
                   {"powerWordFortitude": True, "markOfTheWild": True, "strengthOfEarthTotem": 1, "windfuryTotem": True, "graceOfAirTotem": 1, "leaderOfThePack": True},
                   {"greaterBlessingOfKings": True, "greaterBlessingOfMight": 1},
                   {"giftOfArthas": True, "exposeArmor": True, "faerieFire": True, "sunderArmor": True, "curseOfRecklessness": True},
                   otros={"profession1": "Engineering", "profession2": "Blacksmithing", "distanceFromTarget": 25})


def _gato(equipo, talentos, carpeta="feralcat"):
    cons = {"flaskId": C("FlaskOfNaturalAggression"), "foodId": C("SwiftstrikeSteak"), "conjuredId": C("DemonicRune"), "explosiveId": C("EZThroDarkBomb"), "mhImbueId": C("DenseWeightstone"),
            "extraIds": [C("JujuMight"), C("GroundScorpokAssay"), C("GoblinSapperCharge"), C("JujuPower"), C("RumseyRumBlackLabel"), C("DragonbreathChili")],
            "elixirIds": [C("ElixirOfTheMongoose"), C("ElixirOfThePhalanx"), C("GreaterMagebloodElixir"), C("GiftOfArthas"), C("ElixirOfMinorForce"), C("GreaterArcaneElixir"), C("ElixirOfFirePower")],
            "swapMhImbueId": C("DenseWeightstone"), "resourcePotId": C("MajorManaPotion"), "offensivePotId": C("MightyRagePotion")}
    return _manual("ClassDruid", "feralCatDruid", {"assumeBleedActive": True}, "RaceNightElf", sim.leer_siml(S + f"druid/{carpeta}/gear_sets/{equipo}.gear.siml"),
                   sim.leer_siml(S + "druid/feralcat/apls/adaptive.apl.siml"), talentos, cons,
                   {"arcaneIntellect": True, "prayerOfSpirit": True, "markOfTheWild": True, "powerWordFortitude": True, "strengthOfEarthTotem": 1, "graceOfAirTotem": 1, "windfuryTotem": True, "battleShout": 1},
                   {"greaterBlessingOfKings": True, "greaterBlessingOfMight": 1}, {"judgementOfWisdom": True, "sunderArmor": True, "giftOfArthas": True, "vindication": True},
                   {"manaSpringTotem": "TristateEffectRegular"},
                   {"profession1": "Engineering", "profession2": "Enchanting", "distanceFromTarget": 25, "enableItemSwap": True,
                    "itemSwap": {"items": [{"id": 9449, "enchant": 1896} if i == 14 else {} for i in range(17)]}})


@functools.cache
def _campos(clase_en):
    return [[x["fieldName"] for x in a["talents"]] for a in json.loads((sim.CLON / f"ui/sim/talents/trees/{clase_en}.json").read_text())]


def rango(clase_en, talentos, campo):
    """Puntos que lleva una cadena de talentos en el talento `campo` (nombre del simulador)."""
    for arbol, cad in zip(_campos(clase_en), (talentos.split("-") + ["", ""])[:3]):
        if campo in arbol:
            i = arbol.index(campo)
            return int(cad[i]) if i < len(cad) else 0
    raise KeyError(campo)


def _ret_rotacion(s, talentos):
    """La rotación «simple» de Reprensión depende de los talentos (spec.ts, simpleRotation): se rehace para cada build."""
    hs, soc, uw = (rango("paladin", talentos, c) for c in ("holyShock", "sealOfCommand", "unsealedWrath"))
    apl = sim.leer_siml(S + f"paladin/retribution/apls/{'holy_shock' if hs else 'default'}.apl.siml")
    s["player"]["rotation"] = _variables(apl, {"Has assigned judgement": "true", "Pull range": "25", "Delay Major CDs": "0s",
                                               "Max Seal of Command Stacks": "3", "Max Seal of Righteousness Stacks": "1",
                                               "Use Seal of Command": "true" if soc else "false", "Use Seal of Righteousness": "true" if (uw or not soc) else "false"})
    return s


def _siml(defaults, build=None):
    base = sim.leer_siml(S + defaults)
    return sim.cargar_build(base, sim.leer_siml(S + build)) if build else base


def _build_json(r):
    b = _json(r)
    s = {k: b[k] for k in ("raidBuffs", "partyBuffs", "debuffs", "player") if k in b}
    s["encounter"] = b.get("encounter") or copy.deepcopy(_combate())
    for k in ("potions", "conjuredItems"): s["player"].get("consumables", {}).pop(k, None)   # listas de la web, no del personaje
    return s


# clase de Codex -> escenarios. `para`: especializaciones de Codex que se miden con él.
ESCENARIOS = {
    "cazador": [
        dict(id="bm", nombre="Bestias, torreta", para=["bestias"], preset="hunter/dps/builds/bm.siml", f=lambda: _siml("hunter/dps/defaults.siml", "hunter/dps/builds/bm.siml")),
        dict(id="mm", nombre="Puntería, torreta", para=["punteria"], preset="hunter/dps/builds/mm.siml", f=lambda: _siml("hunter/dps/defaults.siml", "hunter/dps/builds/mm.siml")),
        dict(id="sv", nombre="Supervivencia a distancia", para=["supervivencia"], preset="hunter/dps/builds/sv.siml", f=lambda: _siml("hunter/dps/defaults.siml", "hunter/dps/builds/sv.siml")),
        dict(id="sv_weave", nombre="Supervivencia alternando cuerpo a cuerpo", para=["supervivencia"], preset="hunter/dps/builds/sv_weave.siml", f=lambda: _siml("hunter/dps/defaults.siml", "hunter/dps/builds/sv_weave.siml")),
        dict(id="sv_melee", nombre="Supervivencia cuerpo a cuerpo", para=["supervivencia"], preset="hunter/dps/builds/sv_melee.siml", f=lambda: _siml("hunter/dps/defaults.siml", "hunter/dps/builds/sv_melee.siml")),
    ],
    "druida": [
        dict(id="gato", nombre="Felino", para=["feral"], preset="druid/feralcat (Cat)", f=lambda: _gato("cat", "050021-53200032123012125001-055")),
        dict(id="gato_hibrido", nombre="Felino con equipo híbrido", para=["feral"], preset="druid/feralcat (Hybrid)", f=lambda: _gato("hybrid", "050012-50230302123110125011-055", "feralbear")),
        dict(id="equilibrio", nombre="Equilibrio", para=["equilibrio"], preset="druid/balance/defaults.siml", f=lambda: _siml("druid/balance/defaults.siml")),
    ],
    "sacerdote": [dict(id="sombras", nombre="Sombras", para=["sombras"], preset="priest/dps/defaults.siml", f=lambda: _siml("priest/dps/defaults.siml"))],
    "paladin": [
        dict(id="ret_uw", nombre="Reprensión, Unsealed Wrath", para=["reprension"], preset="paladin/retribution/builds/unsealed_wrath.siml", f=lambda: _siml("paladin/retribution/defaults.siml", "paladin/retribution/builds/unsealed_wrath.siml"), ajuste=_ret_rotacion),
        dict(id="ret_hs", nombre="Reprensión, Holy Shock", para=["reprension"], preset="paladin/retribution/builds/holy_shock.siml", f=lambda: _siml("paladin/retribution/defaults.siml", "paladin/retribution/builds/holy_shock.siml"), ajuste=_ret_rotacion),
    ],
    "chaman": [
        dict(id="elemental", nombre="Elemental", para=["elemental"], preset="shaman/elemental/defaults.siml", f=lambda: _siml("shaman/elemental/defaults.siml")),
        dict(id="mejora", nombre="Mejora", para=["mejora"], preset="shaman/enhancement/defaults.siml", f=lambda: _siml("shaman/enhancement/defaults.siml")),
    ],
    "brujo": [
        dict(id="aff_wrack", nombre="Aflicción, Wrack", para=["afliccion"], preset="warlock/dps/builds/aff_wrack.build.json", f=lambda: _build_json("warlock/dps/builds/aff_wrack.build.json")),
        dict(id="demo_sombra", nombre="Demonología, marca de sombra", para=["demonologia"], preset="warlock/dps/builds/demo_shadow_brand.build.json", f=lambda: _build_json("warlock/dps/builds/demo_shadow_brand.build.json")),
        dict(id="demo_fuego", nombre="Demonología, marca de fuego", para=["demonologia"], preset="warlock/dps/builds/demo_fire_brand.build.json", f=lambda: _build_json("warlock/dps/builds/demo_fire_brand.build.json")),
        dict(id="destro", nombre="Destrucción", para=["destruccion"], preset="warlock/dps/builds/destro.build.json", f=lambda: _build_json("warlock/dps/builds/destro.build.json")),
    ],
    "mago": [
        dict(id="arcano", nombre="Arcano", para=["arcano"], preset="mage/dps (Arcane)", f=lambda: _mago("preraid", "arcane", "050205223101311531-5500003-003", "ScrollOfImbuePrecision")),
        dict(id="arcano_fuego", nombre="Arcano con relleno de fuego", para=["arcano"], preset="mage/dps (Arcane Fire)", f=lambda: _mago("preraid", "arcaneFireFill", "050205203100311531-525000012001-003", "ScrollOfImbuePrecision")),
        dict(id="fuego", nombre="Fuego", para=["fuego"], preset="mage/dps (Fire)", f=lambda: _mago("preraidFire", "deepFire", "0502052001001-55500001230133031-003", "ScrollOfImbueGreaterFlame")),
        dict(id="ffb", nombre="Fuego y Escarcha (FFB)", para=["fuego", "escarcha"], preset="mage/dps (FFB)", f=lambda: _mago("preraidFire", "ffb", "-5550000123011303-2035010311013002", "ScrollOfImbueGreaterFlame")),
        dict(id="escarcha", nombre="Escarcha", para=["escarcha"], preset="mage/dps (Frost Incin)", f=lambda: _mago("preraidFrost", "frost", "203205-3-053500031121331251", "ScrollOfImbueGreaterFrost")),
    ],
    "picaro": [
        dict(id="mutilar", nombre="Asesinato, Mutilate", para=["asesinato"], preset="rogue/dps (Mutilate, Pre-raid)", f=lambda: _picaro("muti", "00530311231251031-32030302020103-001"), ajuste=_picaro_snd),
        dict(id="combate_ss", nombre="Combate, Sinister Strike", para=["combate"], preset="rogue/dps (Combat Sinister Strike, Pre-raid)", f=lambda: _picaro("sinister", "00530320201-3200132202012321551", veneno_mh="deadly"), ajuste=_picaro_snd),
        dict(id="combate_bs", nombre="Combate, Backstab", para=["combate"], preset="rogue/dps (Combat Backstab, Pre-raid)", f=lambda: _picaro("backstab", "005303002-3203030202012321351-005", True, veneno_mh="deadly"), ajuste=_picaro_snd),
        dict(id="hemo", nombre="Sutileza, Hemorrhage", para=["sutileza"], preset="rogue/dps (Subtlety Death Mark, Pre-raid)", f=lambda: _picaro("hemo", "005320012-320002-025210231321101151", veneno_mh="deadly"), ajuste=_picaro_snd),
    ],
    "guerrero": [
        dict(id="furia", nombre="Furia, dos armas", para=["furia"], preset="warrior/dps (Fury)", f=lambda: _guerrero("prebis_fury", "fury", "30303213102-050530035122100231", False)),
        dict(id="furia_2m", nombre="Furia, arma de dos manos", para=["furia"], preset="warrior/dps (Fury 2H)", f=lambda: _guerrero("prebis_fury_2h", "fury_2h", "30303213032-050500350122110231", True)),
        dict(id="armas", nombre="Armas", para=["armas"], preset="warrior/dps (Arms)", f=lambda: _guerrero("prebis_arms", "arms", "30303213132215201-05050005012-1", True)),
    ],
}

# presets de wowsims que comparten escenario con otro: se miden como builds candidatas
PRESETS_EXTRA = {
    "mago": {"fuego": ["0502052011001-54500001230133031-003", "0502052001002-54500001230133031-003"], "escarcha": ["2032250100003--053500001121331251"]},
    "picaro": {"combate": ["00530320241001-320013220201232115"], "sutileza": ["0053031121135102-02-0052030313210001"]},
    "chaman": {"elemental": ["5500331013001351-04-053150001001"]},
}


@functools.cache
def _base(clase, eid):
    e = next(e for e in ESCENARIOS[clase] if e["id"] == eid)
    return e, e["f"]()


def escenario(clase, eid, talentos=None):
    """Los ajustes del escenario con los talentos pedidos (o los del preset) y la rotación que les toca."""
    e, s = _base(clase, eid)
    s = copy.deepcopy(s)
    if talentos is not None: s["player"]["talentsString"] = talentos
    return e["ajuste"](s, s["player"]["talentsString"]) if "ajuste" in e else s


# huella de esos archivos el día que se transcribieron (wowsims v1.0.33). Si wowsims los cambia, `transcripcion_al_dia`
# falla: compara el archivo nuevo con las funciones _mago, _picaro, _guerrero y _gato, corrige lo que haya cambiado
# (talentos del preset, consumibles, bufos, equipo, rotación) y apunta aquí la huella nueva.
# v1.0.68 (16 dic): guerrero cambia los talentos de Furia (el punto de Enrage va a Spearing Strike; desaparece el preset
# «Fury Dragonkin/Giant») y de Armas (Enrage y Reckless Swings), transcritos arriba. Mago solo cambia el equipo por defecto
# de sus builds al de banda; aquí se sigue midiendo con el previo a banda, como el resto de clases (método del motor).
# v1.0.95 (19 dic): pícaro pasa sus equipos a carpetas (el previo a banda es <equipo>/<equipo>_preraid, el mismo archivo),
# cambia consumibles (frasco de precisión, Minor Force, Juju Power, piedras elementales), pone Deadly Poison en la mano
# principal de Combate y Sutileza, cambia el preset de Sutileza Death Mark («No Slice») y decide Slice and Dice por
# Improved Slice and Dice 3/3 (`_picaro_snd`). Guerrero solo cambia las piedras a Elemental Sharpening Stone.
# Los equipos «BiS» nuevos de pícaro y guerrero no se usan: se sigue midiendo con el previo a banda.
# v1.0.156 (26 dic): guerrero oculta en la interfaz el preset «Fury 2H» (lo comenta en presets.ts y spec.ts) y cambia el
# encantamiento de los guantes del previo a banda (8207 → 2563), que se lee del .gear.json. Los archivos de Fury 2H
# (fury_2h.apl.json, prebis_fury_2h.gear.json y el reparto 30303213032-050500350122110231) siguen en el repo: furia_2m
# se sigue midiendo con ellos, como escenario de Codex para la Furia a dos manos. Furia y Armas no cambian de talentos.
# v1.0.182 (1 ene 2027): el felino pasa a Night Elf (OtherDefaults.race), su equipo por defecto es «Phase 1» (de banda; aquí
# se sigue midiendo con el previo a banda, cat.gear.siml) y el equipo híbrido se muda a druid/feralbear/gear_sets/hybrid.gear.siml
# (lo usa el preset de oso; el reparto «Hybrid» sigue en presets.ts del felino): gato_hibrido lo lee de ahí. El combate nuevo
# del felino (140 s ± 70, humanoide, zona encantada) no se copia: todas las especializaciones se miden con el combate común.
# Mago (FrostSettings a 28 m, que ninguna build usa) y pícaro (pesos de estadísticas nuevos) no cambian nada de lo transcrito.
TS_VISTO = {"mago": "88e1b19a1863", "picaro": "2a9baa6dab82", "guerrero": "b5903f5b3902", "druida": "6e74f1ecf9e3"}


def transcripcion_al_dia(clase):
    return clase not in FUENTES_TS or huella_ts(clase) == TS_VISTO[clase]


def huella_ts(clase):
    h = hashlib.sha256()
    for r in FUENTES_TS.get(clase, []): h.update((sim.CLON / S / r).read_bytes())
    return h.hexdigest()[:12] if clase in FUENTES_TS else None
