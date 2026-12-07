#!/usr/bin/env python3
"""Registro de builds selladas: data/sellos.json.

Cada build de la web (reparto u orden de leveo) tiene que estar aquí con su código exacto, su fuente y la fecha
en que se vio. comprobar.py falla si una build no coincide con ningún sello: nadie puede cambiar un punto sin volver a la fuente.

  python3 tools/sellar.py druida 050022-53200032123012125001-055 "wowsims" https://github.com/wowsims/forever
      añade un reparto: un dígito por talento, en el orden de arboles.json, tal como lo publica la fuente
  python3 tools/sellar.py --ruta druida feral-lv "Maxroll vía Timesaver" https://timesaver.gg/...
      sella el orden de leveo que tiene ahora esa build (id de especs, o pve/pvp), después de compararlo con la fuente
"""
import datetime, json, sys
from comprobar import DATA, codigo_orden, codigo_arbol, leer, norm, tramos_de


def main(a):
    S = json.loads((DATA / "sellos.json").read_text(encoding="utf-8")) if (DATA / "sellos.json").exists() else {"repartos": {}, "rutas": {}}
    hoy = datetime.date.today().isoformat()
    if a[0] == "--ruta":
        _, c, i, f, u = a
        k, d = codigo_orden(leer("arboles")["clases"][c], tramos_de(leer(c), i)), S["rutas"]
    else:
        c, k, f, u = a
        A = leer("arboles")["clases"][c]
        p = (k.split("-") + ["", ""])[:3]
        arbol = {t["n"]: int(x) for s, y in zip(A, p) for t, x in zip(s["talentos"], y)}
        k, d = codigo_arbol(A, arbol), S["repartos"]
        assert sum(arbol.values()) == 51, "no suma 51 puntos"
    d.setdefault(c, {})[k] = {"fuente": f, "url": u, "visto": hoy}
    (DATA / "sellos.json").write_text(json.dumps(S, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("sellado", c, k)


if __name__ == "__main__":
    main(sys.argv[1:])
