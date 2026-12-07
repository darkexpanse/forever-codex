# Forever Codex

Guía condensada de **WoW: Forever**, por clase y del nivel 1 al 60:

- Leveo con talentos por tramos de nivel, en dos versiones: **PvE** y **PvP de mundo**.
- Guía por especialización y actividad, con talentos nivel a nivel, cómo se juega y equipo calculado.
- Builds de nivel 60 por especialización.
- PvP en campos de batalla y PvP de mundo abierto.
- Instructor, equipo, stats y profesiones.
- Builds exóticas y objetos raros.
- Fuentes, con autor y fecha.

Web: https://darkexpanse.github.io/forever-codex/

Clases: las 9 (druida, sacerdote, cazador, guerrero, mago, pícaro, brujo, paladín y chamán).

## De dónde sale cada recomendación

- **Simulación.** En Raid, las especializaciones de daño se miden con el simulador de [wowsims/forever](https://github.com/wowsims/forever): mismo equipo, mismo combate y misma semilla para todas las builds. La web enseña el daño de cada una, lo que aporta cada talento y si el motor ha encontrado una variante mejor. Las cifras están en `data/evidencia.json` y se pueden repetir con `tools/motor/`.
- **Fuentes y consenso.** Lo que publican guías, creadores y los datos de uso de los mejores jugadores. Cada reparto está sellado contra su fuente en `data/sellos.json`.
- **Juicio de IA.** Donde no hay nada que medir (PvP, leveo, mazmorras), una rúbrica escrita y con versión (`data/criterios.json`) dice qué se mira en cada actividad. Los juicios van marcados como tales en la web; nunca se presentan como una medida.

Las builds que hace la propia IA de Codex llevan la etiqueta «IA» y su evidencia. Donde hay varias builds, la web señala la recomendada y explica por qué, pero no la elige por ti.

Se actualiza sola con una tarea programada: comprueba a diario si hay parche y hace una revisión completa cada 3 días. El criterio de curación está en [CURACION.md](CURACION.md) y las fuentes vigiladas, en [fuentes.md](fuentes.md).

Para verla en local: `python3 -m http.server` y abre http://localhost:8000

Árboles de talentos: [wowsims/forever](https://github.com/wowsims/forever) (MIT). `python3 tools/comprobar.py` verifica que las builds se pueden poner en el juego.

Para repetir las medidas: `python3 tools/motor/preparar.py`, `python3 tools/motor/evidencia.py sanidad`, `python3 tools/motor/evidencia.py medir` y `python3 tools/motor/recomendar.py`. Reglas y umbrales, en [CURACION.md](CURACION.md).
