#!/usr/bin/env python3
"""Regenera data/arboles.json desde un clon de github.com/wowsims/forever (licencia MIT).

  git clone --depth 1 --filter=blob:none --no-checkout https://github.com/wowsims/forever /tmp/wowsims
  python3 tools/actualizar_arboles.py /tmp/wowsims
"""
import json, pathlib, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CLASES = {
    "druida": ("druid", ["Equilibrio", "Feral", "Restauración"]),
    "sacerdote": ("priest", ["Disciplina", "Sagrado", "Sombras"]),
    "cazador": ("hunter", ["Bestias", "Puntería", "Supervivencia"]),
    "guerrero": ("warrior", ["Armas", "Furia", "Protección"]),
    "mago": ("mage", ["Arcano", "Fuego", "Escarcha"]),
    "picaro": ("rogue", ["Asesinato", "Combate", "Sutileza"]),
    "brujo": ("warlock", ["Aflicción", "Demonología", "Destrucción"]),
    "paladin": ("paladin", ["Sagrado", "Protección", "Reprensión"]),
    "chaman": ("shaman", ["Elemental", "Mejora", "Restauración"]),
}


def main(repo):
    git = lambda *a: subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True, text=True).stdout
    iconos = {s["id"]: s["icon"] for s in json.loads(git("show", "HEAD:assets/database/db.json"))["spellIcons"]}
    commit, fecha = git("log", "-1", "--format=%h %cs").split()
    sal = {"fuente": "https://github.com/wowsims/forever", "commit": commit, "fecha": fecha, "clases": {}}
    for cid, (en, nombres) in CLASES.items():
        arboles = json.loads(git("show", f"HEAD:ui/sim/talents/trees/{en}.json"))
        assert len(arboles) == 3, f"{cid}: se esperaban 3 árboles"
        sal["clases"][cid] = []
        for nombre, a in zip(nombres, arboles):
            ts = []
            for t in sorted(a["talents"], key=lambda t: (t["location"]["rowIdx"], t["location"]["colIdx"])):
                x = {"n": t["fancyName"], "f": t["location"]["rowIdx"], "c": t["location"]["colIdx"],
                     "max": t["maxPoints"], "id": t["spellId"], "ico": iconos.get(t["spellId"], "")}
                if p := t.get("prereqLocation"):
                    x["pre"] = [p["rowIdx"], p["colIdx"]]
                ts.append(x)
            sal["clases"][cid].append({"nombre": nombre, "en": a["name"], "talentos": ts})
    (RAIZ / "data/arboles.json").write_text(json.dumps(sal, ensure_ascii=False, separators=(",", ":")).replace('{"nombre"', '\n{"nombre"') + "\n", encoding="utf-8")
    print(f"arboles.json regenerado desde wowsims {commit} ({fecha})")


if __name__ == "__main__":
    main(sys.argv[1])
