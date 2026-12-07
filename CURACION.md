# Cómo se cura Forever Codex

Este archivo es el manual que sigue la tarea programada cada vez que actualiza la guía. Si cambias el criterio, cámbialo aquí.

## Objetivo

Condensar mucha información buena en tablas claras. Cada dato tiene que llevar quién lo dice y cuándo. Ser útil importa más que ser exhaustivo.

## Orden de búsqueda en cada pasada

1. **Oficial.** Primero los hotfixes y parches de Blizzard (news.blizzard.com, foros oficiales EU/US, posts de Kaivax). Qué cambió y desde qué fecha.
2. **Creadores de contenido.** Streamers, youtubers, jugadores de guilds top de raid y gente de PvP conocida. Busca sus guías escritas, sus vídeos y sus builds publicadas. La lista viva está en `fuentes.md`: amplíala con quien citen las guías serias o con quien la comunidad trate como referencia, y quita a quien deje de publicar o se quede desfasado.
3. **Guías serias.** Icy Veins, Warcraft Tavern, Wowhead, Mobalytics, Method, Skill Capped y Rankedboost (para builds con número de versión del juego).
4. **Comunidad, para lo exótico.** Reddit (r/classicwow y los subreddits de Forever), foros oficiales, Discords de clase y comentarios de Wowhead. Objetos raros, builds poco vistas, interacciones o bugs útiles.

## Reglas de calidad

- **Cruzar fuentes.** Una build sale como recomendada si la respaldan al menos dos fuentes serias, o un creador de referencia más una guía. Si solo la usa una persona, va como alternativa con su nombre.
- **Etiquetar la confianza.** «Confirmado» (oficial, o probado y reportado por varias fuentes), «sin verificar» (teoría de guías, sobre todo a nivel 40+ mientras nadie haya llegado) y «sin confirmar» (solo Reddit o foros).
- **Fecha.** Cada dato lleva la fecha de su fuente. Lo que tenga más de dos parches encima se marca como posiblemente desfasado.
- **Conflictos a la vista.** Si dos fuentes buenas no coinciden, se ponen las dos opciones con lo que gana y lo que pierde cada una.
- **Condensar.** Una línea de «por qué» por talento o build, y nada de copiar párrafos de las guías.
- **Respetar el contenido ajeno.** Se parafrasea y se enlaza; nunca se copian textos ni imágenes.
- **Agnóstica.** Nada de personajes concretos ni datos personales.

## Qué hacer si hay parche o hotfix

1. Poner `data/meta.json → aviso` en `"nivel": "alerta"`, con título, resumen y en `afecta` las clases tocadas.
2. Añadir el hotfix arriba de `hotfixes`, con su impacto en una línea.
3. Revisar las secciones afectadas de cada clase, actualizar builds y marcar los cambios en `aviso` de la tarjeta afectada.
4. Cuando ya no haya nada pendiente de revisar, volver a `"nivel": "info"`.

## Estructura de datos

- `data/meta.json`: aviso de parche, lista de hotfixes y clases activas.
- `data/<clase>.json`: `leveo.pve` y `leveo.pvp` (tramos de 10 niveles), `pve60`, `pvp_bg`, `pvp_mundo`, `instructor`, `equipo`, `exoticos` y `fuentes`.
- Cada clase lleva además `enfrentamientos` (huida y plan contra las otras 8), `macros` y, el cazador, `mascotas` (por raza y para después).
- `data/general.json` es la pestaña General: `consumibles` (con capas), `raciales`, `legado`, `zonas`, `honor`, `doble_espec` y `fuentes`.
- `data/glosario.json` tiene los nombres en castellano (`en`, `es`, `verificado`). En cada revisión completa, comprueba contra es.wowhead.com (sección Forever o Classic) los que estén en `verificado: false`, márcalos `true` o corrígelos, y añade los talentos y hechizos nuevos que aparezcan en la guía.
- Para añadir una clase: crea `data/<clase>.json` con el mismo esquema y añádela a `meta.json → clases`.

## Orden de leveo punto a punto

- `leveo.pve` y `leveo.pvp` de cada clase llevan `tramos` con `detalle` (nivel o rango de niveles, talento, rango acumulado). Fuente principal: la calculadora de Timesaver (https://timesaver.gg/tools/wow-forever/talent-calculator/<clase>/<spec>), que publica el orden 10-60 de Maxroll, Method e Icy Veins comprobado contra los árboles del juego. Cruza con Kami Labs (orden de Mobalytics) y con Method.
- Si una fuente cambia el orden, regenera los `detalle` completos (51 puntos, 10 por tramo y 11 en 50-60) y comprueba que el reparto final por árbol coincide con `puntos_final`.
- Lo que añada Codex (por ejemplo, un punto que la fuente no lista) va con `"codex": true` y se explica en la `nota` del tramo.
- Mago: Timesaver no publica orden por niveles; desde el 4 dic se usa el orden punto a punto de la guía de <Progress> en Mobalytics (18/0/33, igual que el reparto final de Maxroll). Kami Labs (12/0/39) queda como alternativa.

## Secciones que hay que mantener vivas

- **Enfrentamientos:** ahora son una síntesis de Codex. Sustitúyelos por lo que publiquen creadores de PvP y guías (Skill Capped, Kargoz, streamers de PvP de mundo) en cuanto haya material de nivel 60.
- **Zonas calientes:** añade las zonas nuevas que la comunidad señale como puntos de campeo.
- **Mascotas:** confirma los tiempos de aparición y las velocidades de ataque que vengan de la beta.
- **Consumibles:** comprueba si los cachivaches de ingeniería funcionan en el mundo de Forever.
- **Raciales:** aplica cualquier ajuste nuevo de Blizzard.

## Calculadora y comprobador (obligatorio antes de cada push)

- **Antes de cada commit que toque `data/`**, ejecuta `python3 tools/comprobar.py`. Si no sale «Todo correcto», arréglalo o deja la build como estaba: no se publica una ruta que el juego no permite.
- `data/arboles.json` son los árboles de talentos que pinta la calculadora (`calc.js`). No lo edites a mano. En cada revisión completa, y siempre que un parche mueva, añada o quite talentos, regenéralo con `tools/actualizar_arboles.py` (las instrucciones están al principio del archivo) y vuelve a pasar el comprobador.
- Los nombres de talento de `detalle` y `arbol` tienen que coincidir con los de `arboles.json`.
- **Builds de 60 completas:** cuando una fuente publique los 51 puntos, añade a la tarjeta `"arbol": {"Talento": rango, …}` con el reparto entero. Así sale en la calculadora. Si la fuente no da los 51, no rellenes los que faltan: deja la tarjeta sin `arbol`. Completar las que faltan es prioridad en cada revisión.

## Páginas de especialización (`especs`)

- Las 9 clases las tienen. **Todos los modos llevan `arbol`, `ruta` o `tramos`**, también BG y mundo: así sale la calculadora en todos. El comprobador falla si falta.
- Cada especialización lleva `resumen`, `stats`, `errores` y `modos` (`leveo`, `mazmorras`, `raid`, `bg`, `mundo`). Cada modo es una lista de builds con `id` único, `titulo`, `fuente` y lo que haya de: `puntos`, `arbol` (51 puntos), `tramos` (ruta punto a punto), `ruta` (`pve`, `pvp` o el `id` de una build con `tramos`), `tarjetas` (`"pvp_bg:Nombre exacto"`), `apertura`, `prioridad`, `area`, `nota`, `aviso` y `hueco`.
- `tarjetas` enlaza con las tarjetas de PvE y PvP por su nombre: si renombras una, cambia también el enlace. El comprobador avisa.
- Si no hay fuente, se pone `hueco` y se dice. Lo que sea criterio propio se marca en `fuente` como «criterio de Codex» y se sustituye en cuanto haya fuente.
- Los árboles y prioridades de PvE salen de los presets de wowsims (`ui/specs/<clase>/`). Las bandas abren el 10 dic: a partir de ahí, contrasta `raid` con registros y guías de gente que las haya jugado y quita los avisos de simulación.
- **De dónde sacar los 51 puntos:** los enlaces «Open in calculator» de Timesaver (`timesaver.gg/tools/wow-forever/talent-calculator/<clase>`, parámetro `b=`) y los de Wowhead en las guías de Skill Capped llevan un dígito por talento, árbol a árbol, en el orden de `arboles.json` (fila y columna). Rankedboost los trae en los datos de su página. Hay que leerlos con navegador.
- Las tarjetas de PvE y PvP llevan `arbol` con `arbol_de` (de qué fuente salen los 51 puntos y qué cambia) o, si nadie los publica, `equivale` con el `id` de la build parecida. Si cambias el reparto de una tarjeta, cambia también su `arbol`.
- Prioridad ahora: sustituir los «criterio de Codex» de PvP por lo que publiquen jugadores de 60, y el orden de leveo de Equilibrio, Puntería, Arcano y Fuego (el reparto es de fuente; el orden, de Codex).
- Escribe los talentos y habilidades con su nombre en inglés: la web los enseña en castellano con `glosario.json`, sacado de Wowhead en español. Si aparece uno nuevo, añádelo ahí.

## Guía, sellos y equipo calculado

- La pestaña **Guía** (`guia.js`) va así: especialización → qué vas a hacer → build → nivel, con Talentos, Cómo se juega y Equipo. Sale de `especs`. Los seis modos (`leveo`, `leveo_pvp`, `mazmorras`, `raid`, `bg`, `mundo`) son obligatorios en las 27. Las tarjetas de `pve60`, `pvp_bg` y `pvp_mundo` salen en «Otras builds». La web nunca entra con una build elegida.
- **Sellos** (`data/sellos.json`): cada reparto y cada orden de leveo está registrado con su fuente. Si cambias una build, `comprobar.py` falla hasta que la selles con `tools/sellar.py`, copiando el código de la fuente. Sella solo lo que hayas visto publicado; nunca para que pase el comprobador.
- **Equipo** (`data/objetos.json`, `equipo.js`): lo calcula una fórmula. No se edita a mano ni se recomiendan objetos a ojo. En cada revisión completa, regenéralo con `python3 tools/actualizar_objetos.py <clon de wowsims>` (el mismo clon que los árboles). El equipo de raid entrará solo cuando wowsims lo pase a la fase actual. Si el simulador publica pesos donde ahora usamos los de Codex (`PROPIOS`: mago, brujo, paladín Sagrado y Protección, druida y chamán Restauración), cambia esa línea de `ESPEC` para leerlos de allí.
- **Etiquetas:** Comprobado (lo verifica un programa), Calculado (fórmula), Fuente (lo publica alguien) y Opinión (criterio de Codex). La web las pone sola según el campo `fuente`: si hay criterio propio, la palabra «Codex» tiene que estar ahí.

## Repaso final (obligatorio antes de cada push)

Hazlo cuando creas que ya has terminado, leyendo el `git diff` entero como si lo hubiera escrito otra persona:

1. **Datos contra la fuente.** Vuelve a abrir la fuente de cada cifra, reparto, talento y fecha que hayas cambiado y compáralos. Lo que no puedas volver a ver escrito se quita o se marca «sin verificar».
2. **Coherencia.** Si cambia una build o una habilidad, busca su nombre en todo `data/`: tarjetas, `especs`, leveo, macros, enfrentamientos y `general.json` no pueden contradecirse.
3. **Textos contra el árbol.** Lo que se manda pulsar tiene que llevarlo la build. El comprobador mira apertura, prioridad y área; `nota`, `errores` y las tarjetas, míralos tú.
4. **Anuncios caducados.** Busca «anunciado» y «abren el»: si la fecha ya ha pasado, confirma en una fuente si está activo y cambia el texto. Si no hay confirmación, déjalo como anunciado.
5. **Pruebas.** `python3 tools/comprobar.py` y `python3 tools/revisar_web.py` tienen que salir sin fallos. Si algo falla y no sabes arreglarlo, deshaz ese cambio y publica el resto.
6. **Después del push**, comprueba con `git status -sb` que `main` está al día con `origin/main`.

Sin navegador para leer los códigos de Timesaver, Skill Capped o Rankedboost, no toques los `arbol` que salen de ellos: apunta en el resumen qué build habría que actualizar. Los de wowsims sí se pueden leer clonando su repo.
