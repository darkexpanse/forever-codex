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
- `data/general.json` es la pestaña General: `trucos`, `consumibles` (con capas), `raciales`, `legado`, `zonas`, `honor`, `doble_espec` y `fuentes`.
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

## Arnés de parche (vale para todas las clases y para General)

Las reglas están en `data/arnes.json` y la web las enseña en General → Revisión de parche. `tools/arnes.py` las comprueba y `comprobar.py` lo ejecuta: si falla, no se publica.

- Cada sección publicada lleva su fecha en `revision` (`guia`, que incluye las fichas de `pvp.json`, `guia_pvp`, `enfrentamientos`, `macros`, `mascotas`, `instructor`, `exoticos`; en General, `trucos`, `consumibles`, `raciales`, `legado`, `zonas`, `honor` y `doble_espec`). Esa fecha no puede ser anterior al último hotfix que le afecta: el que nombra la clase, o uno de «Todas» o «Varias».
- **Cuando metas un hotfix en `meta.json`, en la misma pasada** repasa contra él cada sección afectada: busca en el texto lo que toca (habilidades, objetos, cifras), corrige o añade el aviso y luego actualiza la fecha. Poner la fecha sin repasar es mentir: no lo hagas.
- Cada exótico y cada truco lleva `estado` (`vigente`, `cambiado`, `desfasado` o `sin_confirmar`) y `revisado`. Si es `cambiado` o `desfasado`, `parche` dice qué cambió y cuándo. Lo desfasado no se borra: se deja con su explicación, porque la gente lo seguirá leyendo en guías viejas.
- La `clave` de cada build solo nombra talentos que la build lleva, y si da rango («4/5»), es el que lleva. Las alternativas van en `por_que` o entre paréntesis empezando por «o».
- `retirados`: talentos y hechizos que ya no existen. Ningún texto los nombra salvo para decir que ya no están. Si un parche quita otro, añádelo.
- La web pone en cada sección «Revisado el …» y `revisar_web.py` falla si falta o si está atrasada.

## Mínimos de calidad (desde el 19 dic, a partir de la guía de mago)

La guía de Arcano se rehízo el 19 dic y sirve de vara de medir. Estos mínimos valen para las 9 clases. `comprobar.py` los enseña como `aviso:` (no bloquean el push); en cada revisión completa, quita al menos tres avisos, empezando por las clases con más.

1. **Orden de leveo de fuente antes que regla de Codex.** Antes de dejar una ruta con «Orden: regla de Codex», busca un orden publicado punto a punto: guías de creadores en Mobalytics (`mobalytics.gg/wow-forever/classes/...`), Wowhead, vídeos con el orden en la descripción. WebFetch no abre las guías de creadores de Mobalytics: ábrelas con navegador (`get_page_text`). Si aparece, añádela con su fuente, séllala con `sellar.py --ruta`, júzgala con la rúbrica y recomiéndala con motivo si rinde antes (en Arcano, Missile Barrage a 15 en vez de a 24-26 decidió el cambio). La de reparto de fuente con orden de Codex queda como alternativa.
2. **«Cómo se juega» del leveo recomendado**, como mínimo:
   - `prioridad` con 4 líneas o más y **por tramos de nivel** cuando la rotación cambia al abrir un talento («antes del 20…», «desde el 27…»);
   - `area` (cómo se farmea en grupo o con tanque);
   - en `nota`: stats para subir (no son las de 60) y, si la fuente lo da, un objeto o encantamiento barato que marque la diferencia.
3. **Macros:** al menos 5 por clase, sacadas de guías (de clase, de PvP o de leveo) y con la fuente entre paréntesis en `para`: foco (oveja, corte, cura), parar lo que lanzas, ráfaga en un botón con `/use 13` y `/use 14`, al ratón y los procs propios de la clase. Las de una sola especialización empiezan `para` con su nombre («Arcano: …»).
4. **Efectos contra los datos del juego.** Cualquier cifra o efecto de un talento que escribas en `prioridad`, `nota`, `por_que`, `errores` o tarjetas se comprueba en `assets/database/tooltips.json` del clon de wowsims (`spells → <id>`, con `x` por rango; el id está en `arboles.json`). Las guías a veces mezclan textos: en Arcano, una decía que Improved Channeling da golpe y en realidad evita perder tiempo de lanzamiento al recibir daño. Si el dato de la guía no cuadra con el juego, manda el juego.
5. **Requisitos entre talentos.** Si un talento pide otro (`pre` en `arboles.json`), dilo en el `por_que` del tramo donde se coge, en las rutas que lo saltan o lo retrasan.
6. **Qué cambia al 60.** La web lo calcula sola en las rutas de leveo (Guía → leveo → «Al llegar al 60»): compara la ruta con la build recomendada de Raid (leveo PvE) o de BG (leveo PvP). Si sale «Mueves 20 o más puntos» y hay una ruta de fuente que acaba más cerca, menciónalo en el juicio.
7. **Doble especialización en pareja.** En `general.json → doble_espec`, cada clase da su combinación por defecto y, si una fuente o el uso lo respalda, una segunda pareja con para qué sirve cada mitad (solo por el mundo, en grupo, mazmorra, BG).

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
- Prioridad ahora: sustituir los «criterio de Codex» de PvP por lo que publiquen jugadores de 60, y el orden de leveo de Equilibrio, Puntería y Fuego (el reparto es de fuente; el orden, de Codex). Arcano ya tiene ruta de fuente desde el 19 dic: la de MrRonit (Mobalytics), punto a punto; la de Maxroll con orden de Codex queda como alternativa.
- Escribe los talentos y habilidades con su nombre en inglés: la web los enseña en castellano con `glosario.json`, sacado de Wowhead en español. Si aparece uno nuevo, añádelo ahí.

## Guía, sellos y equipo calculado

- La pestaña **Guía** (`guia.js`, `evidencia.js`) va así: especialización → qué vas a hacer → build → nivel, con Talentos, Cómo se juega, Equipo y Por qué (la evidencia de la recomendación). Sale de `especs`. Los seis modos (`leveo`, `leveo_pvp`, `mazmorras`, `raid`, `bg`, `mundo`) son obligatorios en las 27. Las tarjetas de `pve60`, `pvp_bg` y `pvp_mundo` salen en «Otras builds». La web nunca entra con una build elegida.
- **Sellos** (`data/sellos.json`): cada reparto y cada orden de leveo está registrado con su fuente. Si cambias una build, `comprobar.py` falla hasta que la selles con `tools/sellar.py`, copiando el código de la fuente. Sella solo lo que hayas visto publicado; nunca para que pase el comprobador.
- **Equipo** (`data/objetos.json`, `equipo.js`): lo calcula una fórmula. No se edita a mano ni se recomiendan objetos a ojo. En cada revisión completa, regenéralo con `python3 tools/actualizar_objetos.py <clon de wowsims>` (el mismo clon que los árboles). El equipo de raid entrará solo cuando wowsims lo pase a la fase actual. Si el simulador publica pesos donde ahora usamos los de Codex (`PROPIOS`: mago, brujo, paladín Sagrado y Protección, druida y chamán Restauración), cambia esa línea de `ESPEC` para leerlos de allí.
- **Etiquetas:** Comprobado (lo verifica un programa), Calculado (fórmula), Fuente (lo publica alguien), Opinión (criterio de Codex), Simulado (medido con wowsims), IA (build o búsqueda hecha por la IA de Codex), Juicio de IA (rúbrica) y Consenso (varias fuentes o datos de uso). La web las pone sola según `fuente`, `origen` y los datos del motor: si hay criterio propio, la palabra «Codex» tiene que estar en `fuente`.
- **Recomendada:** donde hay varias builds, una lleva la insignia «★ Recomendada» y debajo sale el motivo. La web no la elige por el jugador: `revisar_web.py` falla si alguna build viene puesta.

## Motor de evidencia (obligatorio en cada revisión completa y después de cada parche)

Codex no se limita a copiar builds: las mide donde se puede medir y las juzga con una rúbrica escrita donde no. Cada recomendación de la web dice de cuál de las dos cosas sale.

**Qué se puede medir y qué no.**

- **Raid, daño a un objetivo:** las 19 especializaciones de daño con preset (las de `tools/motor/escenarios.py`), a nivel 60 y con equipo previo a banda.
- **Mazmorras:** una tirada de cuatro enemigos de nivel 60 que dura 35 s, sin bufos ni consumibles de banda (`MAZMORRA` en `evidencia.py`). Solo se da por buena donde la rotación del preset usa área de verdad: el motor lo comprueba rotación por rotación (al menos un 20 % del daño fuera del primer enemigo y un 15 % más de daño con cuatro que con uno). Donde no, la web dice «no medida»; no escribas una cifra a mano.
- **Tanques:** el simulador los ejecuta y da amenaza y daño recibido por segundo (probado con el preset de paladín Protección), pero el motor todavía no los ordena: son dos cifras que tiran en sentidos opuestos y falta decidir cómo se comparan. Los presets de guerrero Protección y de oso están en TypeScript y habría que transcribirlos como los demás.
- **No se mide:** leveo (el simulador solo trabaja a nivel 60), PvP y sanadores. Ahí mandan las fuentes y la rúbrica (`data/criterios.json`). Nunca se presenta un juicio como si fuera una medida.

### Pasos (en este orden)

1. `python3 tools/motor/preparar.py` (menos de un minuto; necesita github.com). Descarga el binario publicado `wowsimcli` y deja un clon de wowsims en esa misma versión en `~/ext` (o en `$CODEX_EXT`). Ese clon sirve también para `actualizar_arboles.py` y `actualizar_objetos.py`. No intentes compilar el simulador.
2. `python3 tools/motor/evidencia.py sanidad` (unos 2 minutos). Comprueba que el puente da lo mismo que el simulador leyendo sus presets él solo, que todos los presets son legales y que la transcripción de los presets de TypeScript sigue al día. **Si falla, no midas ni cambies recomendaciones**: apúntalo en el resumen y sigue con el resto de la revisión.
3. `python3 tools/motor/evidencia.py medir --pendientes --minutos=20`, en segundo plano. Solo mide lo que ha cambiado: versión del simulador, método, escenarios o builds de la guía. Guarda `data/evidencia.json` después de cada especialización y, pasado el tiempo, no empieza otra: lo que falte se mide en la pasada siguiente con la misma orden. Después, `python3 tools/motor/evidencia.py mazmorras --pendientes --minutos=5` (todo de cero son unos 4 minutos).
   - **Presupuesto.** Una versión nueva del simulador obliga a medirlo todo: unos 45 minutos con 2 núcleos (Destrucción sola, 7). No lo hagas en una pasada: 20 minutos por revisión y se termina en tres. La comprobación diaria de parches no mide nada; solo la revisión completa.
   - Mientras una especialización esté a medias entre dos versiones, su evidencia es la antigua: `recomendar.py` no cambia nada de ella hasta que se mida, y en el resumen de la pasada dices cuáles quedan.
4. `python3 tools/motor/recomendar.py --ver` para leer lo que va a cambiar, y luego sin `--ver`. Rehace las recomendaciones automáticas, publica o retira las builds del motor (`<espec>-preset` y `<espec>-ia`) y las sella.
5. Lee `git diff data/` entero. Cada cambio de recomendación tiene que poder explicarse con una cifra de `data/evidencia.json` o con un juicio escrito.
6. `python3 tools/comprobar.py` y `python3 tools/revisar_web.py`, como siempre.

### «Cómo se juega» tiene que contar lo que se ha medido

Con cada build el motor guarda lo que el simulador pulsa de verdad (`evidencia.json → uso`: usos por minuto y parte del daño de cada habilidad, y los efectos que mantiene). La web lo enseña debajo de la prioridad.

- `comprobar.py` **falla** si una habilidad que el simulador usa 2 o más veces por minuto no sale en `apertura`, `prioridad`, `area` o `nota` de una build de raid medida. Arréglalo escribiendo la habilidad en la prioridad, mirando la rotación (`ui/specs/<clase>/…/apls/`) para saber cuándo se usa. Si es un efecto pasivo que nadie pulsa (un veneno, un sangrado), añádelo a `PASIVAS` en `comprobar.py`.
- `comprobar.py` **avisa** si el texto manda usar algo que el simulador no usa nunca con esa build. Quítalo, o di en `nota` que el simulador no lo usa. Si es un bufo de antes del combate o un recurso de emergencia, va a `NO_SE_PULSAN`.
- Las builds que añade el motor (`-preset`, `-ia`) no copian el texto de otra. Nacen con la lista de usos del simulador (`juego_auto`). En la misma pasada, escribe su `apertura` y `prioridad` a partir de esa lista y de la rotación, y pon `"juego_revisado": true`: así `recomendar.py` conserva tu texto mientras no cambie el reparto.

Si `sanidad` o `medir` dicen que wowsims ha cambiado un preset de TypeScript (mago, pícaro, guerrero o druida feral), abre el archivo que nombran, compáralo con la función correspondiente de `escenarios.py`, corrige lo que haya cambiado y actualiza `TS_VISTO`. Si no lo ves claro, deja esa clase sin medir y dilo en el resumen.

### Reglas para cambiar una recomendación

Orden de pruebas, de más a menos fuerte: **resultados reales** con muestra (registros de banda, porcentaje de victorias) > **simulación** > **consenso de fuentes** > **juicio de IA**. Está escrito en `data/criterios.json → orden_de_pruebas`.

- **Raid, especializaciones de daño.** Se recomienda la build de la guía que más mide, cada una jugada con su propio preset (equipo y rotación).
- **Empates.** Menos de un **1 %** de diferencia con el mismo equipo y rotación, o menos de un **3 %** entre builds medidas con equipos distintos, es un empate: la web no pone estrella, enseña «≈ Empate» en las dos y las cifras. Entre empatadas no se cambia la que había.
- **Preset de wowsims que nadie tenía en la guía.** Si mide un 1 % más que la mejor de la guía, el motor lo añade como `<espec>-preset`. Es una build de fuente (wowsims la publica) y puede ser la recomendada.
- **Mazmorras.** La medida de mazmorra no cambia sola la recomendación: se cuenta en el motivo y, si una build de Raid mide un 3 % más en la misma tirada, la web lo avisa. Es una tirada suelta (no cuenta maná entre tiradas ni control), así que el cambio de build lo decides tú con un juicio escrito.
- **Variante de IA** (`<espec>-ia`, origen `ia-sim`): la búsqueda cambia puntos de uno en uno a partir de la mejor build medida. Se confirma con 50 000 combates por build (dos semillas) y la ganancia tiene que ser al menos 4 veces su error.
  - menos de 0,3 %: no se publica;
  - de 0,3 % a 1 %, o si quita puntos de un talento que no cambia el daño medido (utilidad: el simulador no sabe lo que se pierde): se publica como **alternativa**, nunca como recomendada;
  - 1 % o más moviendo solo puntos entre talentos de daño: pasa a ser la **recomendada**.
- **Cuando haya resultados reales** (las bandas abren el 10 dic): si los registros de una fuente contradicen al simulador con muestra suficiente, mandan los registros. Cambia la recomendación a mano en `data/juicios.json` con `"tipo": "resultados"`, sin `auto`, y cita la fuente y la muestra en `motivo`.
- **Donde no hay simulación** y hay varias builds: recomendación manual en `data/juicios.json → recomendaciones`, con `tipo` `consenso` o `juicio`, `criterios` (versión de la rúbrica), `fecha` y un `motivo` que cite datos o criterios concretos. `comprobar.py` falla si falta.
- **Builds para papeles distintos** (tanquear, sanar, llevar la bandera) llevan `"papel"` y no compiten: sale una recomendada por papel.
- **Una propuesta de la IA sin simulación en PvE** (origen `ia-juicio`; para PvP manda la sección «Fichas PvP») es siempre alternativa mientras haya una build de fuente en esa actividad. Necesita su juicio escrito (abajo), `evidencia`, `aviso` y sellarse con `python3 tools/sellar.py --origen ia-juicio …`. Solo puede ser la recomendada donde no hay ninguna build de fuente o la de fuente ya no se puede poner tras un parche.
- **Nunca** se sella como de una fuente algo que no has visto publicado, y nunca se quita la etiqueta de IA a una build de IA. Si una fuente publica después el mismo reparto, se vuelve a sellar con esa fuente y entonces sí deja de ser de IA.

### Registro y vuelta atrás

- Las cifras están en `data/evidencia.json` (versión del simulador, método, combates, margen). Cada cambio de recomendación se apunta solo en `data/juicios.json → historial` (fecha, dónde, antes, después, tipo y motivo).
- Un commit por tanda de cambios del motor, con las especializaciones en el mensaje.
- Para deshacer: `git revert` de ese commit. Si lo que estaba mal era la medida (escenario o método), corrige la causa, sube `METODO["version"]` en `evidencia.py` y vuelve a medir; no edites `evidencia.json` a mano.
- Si cambias umbrales o iteraciones, cámbialos en `METODO`, sube su versión y explica el porqué aquí.

### Rúbrica y juicios (lo que no se puede simular)

- Una alternativa `ia-juicio` que gana un talento activo o que cambia una habilidad tiene que decir en `prioridad` cómo se usa, y en `aviso` si contradice lo que más se juega.
- `data/criterios.json` es la vara de medir de cada actividad: criterios, peso (clave, importante, secundario) y la regla para comparar. Si cambias un criterio o un peso, sube `version`: `comprobar.py` obligará a repasar todos los juicios manuales.
- Un **juicio** se guarda en `data/juicios.json → builds → "<clase>/<id de build>"`: `criterios`, `fecha`, `veredicto` (`buena`, `mejorable` o `dudosa`), `resumen` (una frase), `notas` (por criterio: `fuerte`, `correcta` o `floja`, y el motivo), `talentos` (talento a talento, una línea de por qué), `orden` (en leveo: qué tienes a 20, 30 y 40, que importa más que el árbol final) y `sin_determinar` (talentos cuyo efecto no has podido confirmar). Solo criterios de esa actividad y talentos del árbol: el comprobador lo mira.
- **Qué hace cada talento:** las descripciones del juego están en el clon de wowsims, en `assets/db_inputs/spell_store_inputs.json` (gzip; `Descriptions` por id de hechizo, con los valores en `Effects`; el id de cada talento está en `data/arboles.json`). El código de `sim/<clase>/talents*.go` dice cómo lo aplica el simulador. Ojo: algunos valores salen del rango 1 o a cero; no cites una cifra que no cuadre. Si no puedes determinar un efecto, dilo en `sin_determinar`; no rellenes.
- Hoy están juzgadas las builds de leveo, leveo PvP, campos de batalla y mundo de las 27 especializaciones. **En cada revisión completa:** juzga toda build nueva de esas actividades; repasa los juicios de las clases que haya tocado un parche (un talento que cambia puede volver mala una build o innecesaria una alternativa); y, si sobra tiempo, los seis más antiguos.
- **Corregir una build.** Si al juzgar ves una mejora concreta que puedes defender con lo que hace cada talento, escríbela como propuesta y pásala por `python3 tools/motor/ruta.py propuesta.json` (el formato está al principio del archivo): crea la build con origen `ia-juicio`, comprueba que se puede poner en el juego, la sella y guarda su juicio. `evidencia` tiene que decir exactamente qué cambia, por qué y qué se pierde. Si no ves mejora, di en el juicio que la build está bien; no inventes cambios para que parezca que has hecho algo.
- **Rutas de leveo sin orden de fuente** («Orden: regla de Codex»): la regla fija es un orden mecánico. Puedes sustituirlo entero por un orden juzgado (misma id, mismo reparto final salvo que justifiques otro) con `ruta.py`; queda etiquetado como juicio de IA. Si el orden mecánico ya es el que pondrías, déjalo y explica por qué en el juicio.
- Si al juzgar ves que una build de la guía es claramente peor que otra publicada por una fuente, añade la de la fuente y cambia la recomendación con su motivo.

## Fichas PvP (lo que decide en BG, mundo y leveo PvP)

En PvP no gana quien más daño hace, sino quien tiene respuesta a lo que le mata. Por eso `data/pvp.json` lleva una ficha de cada especialización: `mata`, `resuelve` (necesidad y talentos), `fuera`, `apertura` (cuándo y qué pulsar), `contra` (nota `b`, `i` o `m` y plan para las 9 clases) y `duda`. Nada de simulador.

- Orden de trabajo: 1) busca qué mata hoy a esa especialización (Forever Battlegrounds, creadores y guías de PvP); 2) mira los tres árboles enteros con el texto real de los talentos; 3) elige los que lo resuelven y quita los que solo sirven contra jefes; 4) ajusta las builds de `bg`, `mundo` y `leveo_pvp`; 5) compara con lo que más se juega y explica la diferencia.
- Si una fuente de PvP ya publica una build que lo resuelve, usa esa y séllala con su fuente. Si no, haz una `ia-juicio`. En PvP la IA **sí** puede recomendar la suya por delante de la publicada, con motivo escrito a mano en `data/juicios.json` que diga cuándo es mejor la otra. En PvE, no.
- Después de un parche, repasa primero las fichas de las clases tocadas. En cada revisión completa, repasa tres fichas, empezando por las más antiguas. Pendientes de contrastar con Forever Battlegrounds: las que no tienen `url`.
- `comprobar.py` falla si falta una ficha, un plan o si «resuelve» cita un talento que ninguna build de PvP lleva.

## Guía PvP de clase (`<clase>.json` → `guia_pvp`)

De momento, solo druida: el vídeo de MMARKERS del 2 dic resumido con nuestras palabras y en nuestro orden. `bloques` son tablas (`cab`, `f`) o listas (`lista`), y `s` es el segundo del vídeo. `builds` apunta por nombre a tarjetas de `pvp_bg` y `pvp_mundo`. «Contra cada clase» sale de `enfrentamientos`. Los tiempos de reutilización se comprueban en los datos del juego. Si un parche toca algo o MMARKERS publica otra guía, actualízala. Se puede hacer lo mismo con otra clase cuando haya un vídeo o guía igual de completo: la pestaña sale sola.

## Razas (`data/razas.json`)

Cada clase tiene su pestaña Razas: las razas que pueden ser esa clase, por bando, en tres listas (PvE, PvP y leveo), con ★ en la mejor. El orden no se escribe a mano: `razas.js` lo calcula con las listas de las fuentes (3 puntos si va primera, 2 si va segunda, 1 si va más abajo) y desempata con la clasificación general. El leveo sale de esa clasificación. En cada revisión completa mira si alguna fuente ha actualizado su lista, o si hay otra con fecha posterior al último cambio de raciales, y cópiala tal cual: grupos en orden, y varias razas en un grupo si empatan. Si un hotfix toca raciales, revisa el orden y las notas y pon la fecha en `revision.razas` de cada clase. El arnés comprueba que cada raza puede ser esa clase y que la fuente existe.

## Trucos y cacharros (`general.json` → `trucos`)

Pociones, abalorios y rarezas que dan ventaja a cualquiera. En cada revisión completa busca novedades en las guías de PvP de los creadores, Reddit y foros, y mira en `spell_store_inputs.json` y `db.json` de wowsims los objetos con botón de uso que nadie comenta (`rara`). Cada objeto lleva su id de Wowhead, nivel, bando, reutilización, truco y dónde sale. El efecto tiene que estar confirmado en Wowhead o en los datos del juego; un combo que nadie ha probado lo dice. Si un parche toca uno, corrígelo o quítalo. Nada de bugs, exploits ni automatizaciones.

## Repaso final (obligatorio antes de cada push)

Hazlo cuando creas que ya has terminado, leyendo el `git diff` entero como si lo hubiera escrito otra persona:

1. **Datos contra la fuente.** Vuelve a abrir la fuente de cada cifra, reparto, talento y fecha que hayas cambiado y compáralos. Lo que no puedas volver a ver escrito se quita o se marca «sin verificar».
2. **Coherencia.** Si cambia una build o una habilidad, busca su nombre en todo `data/`: tarjetas, `especs`, leveo, macros, enfrentamientos y `general.json` no pueden contradecirse.
3. **Textos contra el árbol.** Lo que se manda pulsar tiene que llevarlo la build. El comprobador mira apertura, prioridad y área; `nota`, `errores` y las tarjetas, míralos tú.
4. **Anuncios caducados.** Busca «anunciado» y «abren el»: si la fecha ya ha pasado, confirma en una fuente si está activo y cambia el texto. Si no hay confirmación, déjalo como anunciado.
5. **Pruebas.** `python3 tools/comprobar.py` y `python3 tools/revisar_web.py` tienen que salir sin fallos. Si has tocado builds de `raid` o `mazmorras` de una especialización de daño, antes pasa el motor (`evidencia.py medir --pendientes` y `recomendar.py`). Si algo falla y no sabes arreglarlo, deshaz ese cambio y publica el resto.
6. **Después del push**, comprueba con `git status -sb` que `main` está al día con `origin/main`.

Sin navegador para leer los códigos de Timesaver, Skill Capped o Rankedboost, no toques los `arbol` que salen de ellos: apunta en el resumen qué build habría que actualizar. Los de wowsims sí se pueden leer clonando su repo.
