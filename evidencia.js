// Evidencia: por qué Codex recomienda una build. Simulación (data/evidencia.json), recomendaciones y juicios
// (data/juicios.json) y la rúbrica con la que se juzga (data/criterios.json). Usa esc, tx, etq, nom, state y calc.
Object.assign(ETQ,{
  sim:["Simulado","Medido con el simulador de wowsims: mismo equipo, mismo combate y misma semilla para todas las builds"],
  ia:["IA","Lo ha hecho la IA de Codex, no una fuente: mira la evidencia en «Por qué»"],
  juicio:["Juicio de IA","Criterio de la IA de Codex aplicando una rúbrica escrita. No es una medida"],
  cons:["Consenso","Varias fuentes independientes o datos de uso publicados"]});
const TIPO_REC={simulacion:"sim",resultados:"fuente",consenso:"cons",juicio:"juicio",unica:"fuente"};
const num=(n,d=0)=>n.toLocaleString("es-ES",{minimumFractionDigits:d,maximumFractionDigits:d});
const pct=n=>(n>0?"+":n<0?"−":"")+num(Math.abs(n),Math.abs(n)<10?1:0)+" %";
const minus=s=>s[0].toLowerCase()+s.slice(1);
const recDe=(cid,e,m)=>state.juicios?.recomendaciones?.[`${cid}/${e}/${m}`];
const evDe=(cid,e)=>state.ev?.especs?.[`${cid}/${e}`];
const esIA=b=>/^ia-/.test(b?.origen||"");
const nombreBuild=(cid,id)=>{const x=rutasDe(cid).find(y=>y.id===id);return x?x.n:id};

const codSim=(o,arbol)=>o.map(a=>a.map(t=>arbol[t]||0).join("").replace(/0+$/,"")).join("-").replace(/-+$/,"");
function medidaDe(cid,x){ // lo que mide el simulador para esta build, buscándola por su reparto
  const r=evDe(cid,x.e); if(!r||!x.b?.arbol) return null;
  const c=codSim(r.orden_talentos,x.b.arbol), v=r.variante;
  return r.builds.find(b=>b.codigo===c)||(v&&v.estado!=="descartada"&&v.codigo===c?{codigo:c,escenario:v.escenario,dps:{[v.escenario]:v.dps_despues},uso:v.uso,ia:true}:null);
}
const nombresDe=(cid,e,r,cod)=>[...new Set(rutasDe(cid).filter(y=>y.e===e&&y.m!=="otras"&&y.b.arbol&&codSim(r.orden_talentos,y.b.arbol)===cod).map(y=>y.n))];
function pintarUso(cid,x){ // en «Cómo se juega»: lo que pulsa de verdad el simulador con esta build
  const m=medidaDe(cid,x), u=m?.uso, r=evDe(cid,x.e); if(!u||!["raid","mazmorras"].includes(x.m)) return "";
  const sc=r.escenarios.find(e=>e.id===u.escenario), H=u.habilidades.filter(h=>h.pm>=0.3||h.pct>=1), E=u.efectos.filter(e=>e.pct<100);
  return `<section class="espec"><h3>Lo que hace el simulador con esta build</h3><p class="etqs">${etq("sim",sc?sc.nombre+", un objetivo":"un objetivo")}</p>
    <div class="twrap"><table class="simt"><thead><tr><th>Habilidad</th><th class="n">Usos por minuto</th><th class="n">Parte del daño</th></tr></thead><tbody>
    ${H.map(h=>`<tr><td>${esc_(h)}</td><td class="n">${num(h.pm,1)}</td><td class="n">${h.pct>=0.5?num(h.pct,0)+" %":"—"}</td></tr>`).join("")}</tbody></table></div>
    ${E.length?`<p class="small"><b>Efectos que mantiene:</b> ${E.map(e=>`${esc(nom(e.n))} ${e.pct} % del combate`).join(" · ")}.</p>`:""}
    <p class="small">Sale de simular el combate, no de una guía: sirve para comprobar que la prioridad de arriba es la que se ha medido. Los venenos, sangrados y golpes extra cuentan como «usos» aunque no los pulses. El resto del daño son golpes y disparos automáticos.${x.m==="mazmorras"?" Medido contra un solo objetivo: con varios enemigos cambia.":""}</p></section>`;
}
const esc_=h=>esc(nom(h.n))+(h.mascota?` <small>(${esc(h.mascota)})</small>`:"");
function insignias(cid,x){ // lo que se ve en el botón de cada build: nunca la elige, solo la señala
  const r=recDe(cid,x.e,x.m);
  const emp=r?.empate&&[r.id,...r.empate].includes(x.id);
  return (emp?` <span class="rec emp" title="Empatada en el simulador con otra build. Abajo tienes las cifras.">≈ Empate</span>`:r&&r.id===x.id?` <span class="rec" title="La que recomienda Codex. Abajo tienes el motivo.">★ Recomendada</span>`:"")
    +(r?.papeles?.some(p=>p.id===x.id&&p.id!==r.id)?` <span class="rec alt" title="Recomendada para otro papel">★ ${esc(r.papeles.find(p=>p.id===x.id).corto)}</span>`:"")
    +(esIA(x.b)?` <span class="rec ia" title="${ETQ.ia[1]}">IA</span>`:"");
}
function motivoRec(cid,e,m){ // debajo de la lista de builds
  const r=recDe(cid,e,m); if(!r||r.tipo==="unica"&&!r.papeles&&!r.motivo) return "";
  return `<div class="recbox">${etq(TIPO_REC[r.tipo]||"op")} <b>${r.empate?"Codex no ve ganadora.":`Codex recomienda «${esc(nombreBuild(cid,r.id))}».`}</b> ${tx(r.motivo)}
    ${(r.papeles||[]).filter(p=>p.id!==r.id).map(p=>`<br><b>${esc(p.si)}:</b> «${esc(nombreBuild(cid,p.id))}».`).join("")}
    <span class="small">No se elige sola: toca la que quieras. ${r.fecha?`Revisado el ${fmtFecha(r.fecha)}.`:""}</span></div>`;
}

function pintarPorque(c,x){
  const cid=c.id, modo=x.m==="otras"?null:x.m, r=modo&&recDe(cid,x.e,modo), ev=evDe(cid,x.e), J=state.juicios?.builds?.[`${cid}/${x.id}`], K=state.criterios?.actividades?.[modo];
  const med=medidaDe(cid,x), S=state.ev?.simulador, M=state.ev?.metodo;
  let h=`<section class="espec"><p class="etqs">${esIA(x.b)?etq("ia",x.b.origen==="ia-sim"?"variante hecha por el motor de simulación":"propuesta por juicio"):etq("fuente",(x.b.arbol_de||x.b.fuente||"").replace(/^Árbol: |^Ruta: |^Build: /,"").split(" · ")[0])}
    ${med?etq("sim","daño a un objetivo, nivel 60"):""}${J?etq("juicio","rúbrica v"+J.criterios):""}</p>`;
  if(r?.empate&&[r.id,...r.empate].includes(x.id)) h+=`<div class="box"><b>≈ Empatada con otra build.</b> ${tx(r.motivo)}</div>`;
  else if(r) h+=r.id===x.id&&r.tipo!=="unica"?`<div class="box"><b>★ Es la que recomienda Codex para ${esc(minus(MODOS[modo]))}.</b> ${tx(r.motivo)}</div>`
    :r.tipo==="unica"&&!r.papeles&&rutasDe(cid).filter(y=>y.e===x.e&&y.m===modo).length<2?`<p>Es la única build de la guía para esto: no hay nada que comparar. ${tx(r.motivo||"")}</p>`
    :`<div class="box">Para ${esc(minus(MODOS[modo]))} Codex recomienda <b>«${esc(nombreBuild(cid,r.id))}»</b>. ${tx(r.motivo)}${(r.papeles||[]).filter(p=>p.id===x.id).map(p=>`<br><b>Esta es la recomendada ${esc(p.si.toLowerCase())}.</b>`).join("")}</div>`;
  if(esIA(x.b)&&x.b.evidencia) h+=`<p>${tx(x.b.evidencia)}</p>`;
  h+=`</section>`;
  if(ev&&modo==="mazmorras") h+=pintarMaz(cid,x,ev);
  if(ev&&(med||["raid","mazmorras"].includes(modo))) h+=pintarSim(cid,x,ev,med,S,M);
  else if(["raid","mazmorras"].includes(modo)) h+=`<section class="espec"><h3>Simulación</h3><p class="small">El simulador no mide esta especialización todavía (sanadores y tanques no tienen una cifra única de daño). Aquí la recomendación sale de fuentes y de la rúbrica.</p></section>`;
  else if(modo) h+=`<section class="espec"><h3>Simulación</h3><p class="small">No hay simulador para ${esc(minus(MODOS[modo]))}: nadie puede medir con un número el control, la huida o el ritmo de leveo. Aquí manda lo que publican las fuentes y, para ordenarlas, la rúbrica de abajo.</p></section>`;
  const VER={buena:["Buena como está","fuerte"],mejorable:["Mejorable","floja"],dudosa:["Dudosa","floja"]};
  if(J?.veredicto) h+=`<section class="espec"><h3>Juicio de Codex</h3><p class="etqs">${etq("juicio","rúbrica v"+J.criterios+", "+fmtFecha(J.fecha))}</p>
    <div class="box"><span class="nota ${VER[J.veredicto][1]}">${VER[J.veredicto][0]}.</span> ${tx(J.resumen||"")}</div>
    ${J.orden?`<p><b>${x.L?"El orden, por niveles":"Nota"}:</b> ${tx(J.orden)}</p>`:""}
    ${J.sin_determinar?`<p class="small"><b>Sin determinar:</b> ${tx(J.sin_determinar)}</p>`:""}</section>`;
  if(K) h+=`<section class="espec"><h3>Con qué vara se mide: ${esc(minus(K.nombre))}</h3><p>${esc(K.pregunta)}</p>
    <div class="rub">${K.criterios.map(k=>{const n=J?.notas?.[k.id];return `<div><p><b>${esc(k.nombre)}</b> <span class="peso ${k.peso}">${k.peso}</span></p><p class="small">${esc(k.mira)}</p>${n?`<p><span class="nota ${n[0]}">${n[0][0].toUpperCase()+n[0].slice(1)}.</span> ${tx(n[1])}</p>`:""}</div>`}).join("")}</div>
    ${J?.talentos?.length?`<h4>Talento a talento</h4><ul class="tips">${J.talentos.map(t=>`<li><b>${esc(nom(t.n))}</b>: ${tx(t.por)}</li>`).join("")}</ul>`:""}
    <p class="small">${J?`${etq("juicio")} Escrito por la IA de Codex el ${fmtFecha(J.fecha)} con la rúbrica v${J.criterios}. Es criterio razonado, no una medida.`:`Todavía no hay un juicio escrito talento a talento para esta build: se escribe en las revisiones completas, empezando por donde hay varias builds entre las que elegir.`}
    ${esc(state.criterios.regla)}</p></section>`;
  return h;
}
function pintarMaz(cid,x,ev){ // la medida de mazmorra: varios enemigos, combate corto, sin bufos de banda
  const z=ev.mazmorra, Z=state.ev.mazmorra; if(!z) return "";
  const R=ev.escenarios.map(e=>({...e,...z.rotaciones[e.id]})), yo=x.b.arbol&&codSim(ev.orden_talentos,x.b.arbol);
  const rot=`<details><summary>¿La rotación del simulador usa área?</summary><div class="twrap"><table class="simt"><thead><tr><th>Forma de jugar</th><th class="n">1 enemigo</th><th class="n">${Z.enemigos} enemigos</th><th class="n">Daño fuera del primero</th><th>Con qué</th></tr></thead><tbody>
    ${R.map(e=>`<tr><td>${esc(e.nombre)}</td><td class="n">${num(e.uno)}</td><td class="n">${num(e.varios)}</td><td class="n">${e.fuera_pct} %</td><td>${e.vale?e.area.map(n=>esc(nom(n))).join(", "):"<b>no vale</b>: "+(e.area.length?"reparte efectos pero no sube el daño":"no usa ninguna habilidad de área")}</td></tr>`).join("")}</tbody></table></div>
    <p class="small">Solo se da por buena una rotación si al menos el ${Z.area_min_pct} % del daño cae fuera del primer enemigo y el total sube un ${Z.sube_min_pct} % o más al pasar de 1 a ${Z.enemigos}. Para repetirlo: <code>python3 tools/motor/evidencia.py mazmorras ${esc(cid)}/${esc(x.e)}</code>.</p></details>`;
  if(!z.builds.length) return `<section class="espec"><h3>Simulación: tirada de mazmorra</h3><p><b>No medida.</b> Con ${Z.enemigos} enemigos delante, la rotación que trae wowsims para esta especialización no usa área, así que una cifra aquí engañaría. La recomendación sale de las fuentes.</p>${rot}</section>`;
  const p=z.builds[0].dps[z.builds[0].escenario][0];
  return `<section class="espec"><h3>Simulación: tirada de mazmorra</h3><p class="etqs">${etq("sim",`${Z.enemigos} enemigos de nivel ${Z.nivel}, ${Z.duracion} s, sin bufos ni consumibles de banda`)}</p>
    <div class="twrap"><table class="simt"><thead><tr><th>Build</th><th class="n">Forma de jugar</th><th class="n">Daño por segundo</th><th class="n">Frente a la primera</th></tr></thead><tbody>
    ${z.builds.map(b=>{const d=b.dps[b.escenario][0];return `<tr class="${b.codigo===yo?"yo":""}"><td>${esc(nombresDe(cid,x.e,ev,b.codigo).join(", ")||"Otro preset de wowsims")}</td><td class="n">${esc(ev.escenarios.find(e=>e.id===b.escenario).nombre)}</td><td class="n b">${num(d)}</td><td class="n">${d===p?"la que más":pct(100*(d-p)/p)}</td></tr>`}).join("")}</tbody></table></div>
    <p class="small">Es una tirada suelta: no cuenta el maná ni la vida entre tiradas, el control, ni lo que aguantas si el tanque pierde un enemigo. Menos de un 3 % de diferencia es un empate.</p>${rot}</section>`;
}
function pintarSim(cid,x,ev,med,S,M){
  const E=ev.escenarios, top=ev.builds[0], mejor=top.dps[top.escenario][0], v=ev.variante, T=ev.talentos, propio=med&&T.codigo===med.codigo;
  const L=[...ev.builds,...(v&&v.estado!=="descartada"?[{codigo:v.codigo,escenario:v.escenario,dps:{[v.escenario]:v.dps_despues},ia:true}]:[])].sort((a,b)=>b.dps[b.escenario][0]-a.dps[a.escenario][0]);
  const fila=b=>{const n=nombresDe(cid,x.e,ev,b.codigo).join(", ")||"Otro preset de wowsims", m=b.dps[b.escenario];
    return `<tr class="${med&&b.codigo===med.codigo?"yo":""}"><td>${esc(n)}${b.ia?" "+etq("ia"):""}</td>${E.map(e=>`<td class="n${e.id===b.escenario?" b":""}">${b.dps[e.id]?num(b.dps[e.id][0]):"—"}</td>`).join("")}<td class="n">${b===L[0]?"la que más":pct(100*(m[0]-L[0].dps[L[0].escenario][0])/L[0].dps[L[0].escenario][0])}</td></tr>`};
  const max=Math.max(...T.lista.map(t=>-t.pct),1);
  return `<section class="espec"><h3>Simulación: daño a un objetivo${x.m==="mazmorras"?" (jefes)":""}</h3>
    ${med?"":`<p class="small">Esta build no está medida como build de daño en banda. Estas son las de su especialización:</p>`}
    <div class="twrap"><table class="simt"><thead><tr><th>Build</th>${E.map(e=>`<th class="n" title="${esc(e.preset)}">${esc(e.nombre)}</th>`).join("")}<th class="n">Frente a la primera</th></tr></thead><tbody>${L.map(fila).join("")}</tbody></table></div>
    <p class="small">Daño por segundo. Cada columna es una forma de jugar con su equipo y su rotación (los presets de wowsims); en negrita, la suya. Diferencias de menos de un 1 %, o de menos de un 3 % entre columnas distintas (cambia el equipo), son un empate. Margen de error de cada cifra: ±${num(Math.max(...ev.builds.flatMap(b=>Object.values(b.dps).map(d=>d[1])))*2,0)} dps.</p>
    ${v?`<div class="box">${etq("ia","búsqueda del motor")} ${v.estado==="descartada"
        ?`El motor probó ${num(ev.cambios_probados)} cambios de un punto a partir de la mejor build. Lo mejor que encontró gana ${pct(v.gana_pct)}: no llega al mínimo del ${num(M.publicar_pct,1)} % para publicarse.`
        :`Partiendo de «${esc(nombresDe(cid,x.e,ev,v.desde)[0]||"la que más mide")}», el motor encontró una variante que hace <b>${pct(v.gana_pct)}</b> más daño (${num(v.dps_antes[0])} → ${num(v.dps_despues[0])} dps, ±${num(v.dps_despues[1]*2,1)}; ${num(v.iteraciones)} combates simulados por build). Cambios: ${v.pasos.map(p=>`quita 1 de <b>${esc(nom(p.quita))}</b> y lo pone en <b>${esc(nom(p.pon))}</b>`).join("; ")}.
          ${v.no_medidos.length?` Ojo: quitar puntos de ${v.no_medidos.map(n=>esc(nom(n))).join(", ")} no cambia el daño medido, así que el simulador no sabe lo que pierdes fuera de esa cifra (control, defensa, movilidad).`:""}
          ${v.estado==="recomendada"?" Pasa el umbral para ser la recomendada.":` ${v.gana_pct<M.recomendar_pct?`Gana menos del ${num(M.recomendar_pct,0)} %`:"Quita talentos de utilidad que el simulador no sabe valorar"}: queda como alternativa, no sustituye a la de la fuente.`}`}</div>`
      :`<p class="small">${etq("ia","búsqueda del motor")} El motor probó ${num(ev.cambios_probados)} cambios de un punto a partir de la mejor build y ninguno gana más del ${num(M.paso_min_pct,2)} %: no hay variante que publicar.</p>`}
    <h4>Qué aporta cada talento${propio?"":` (medido sobre «${esc(nombresDe(cid,x.e,ev,T.codigo)[0]||"la que más mide")}»)`}</h4>
    <div class="tval">${T.lista.map(t=>`<div><span>${esc(nom(t.n))} <small>${t.r}</small></span>${t.modelado?`<i><b style="width:${Math.max(0,-t.pct)/max*100}%"></b></i><em>${Math.abs(t.pct)<=T.ruido_pct?"≈ 0":pct(-t.pct)}</em>`:`<i></i><em class="nm" title="El simulador no lee este talento: no puede decir cuánto vale">no lo mide</em>`}</div>`).join("")}</div>
    <p class="small">Daño que pierde la build si quitas ese talento entero. Por debajo de ±${num(T.ruido_pct,2)} % es ruido. Un «≈ 0» no significa inútil: defensa, control, recursos fuera de combate o bufos al grupo no salen en una cifra de daño propio.</p>
    <details><summary>Cómo está medido y cómo repetirlo</summary><p class="small">${esc(state.ev.combate)} Simulador: <a href="${esc(S.url)}" target="_blank" rel="noopener">${esc(S.nombre)}</a> ${esc(S.version)} (${fmtFecha(S.fecha)}). ${num(M.iter_medida)} combates por build y forma de jugar; las variantes se confirman con ${num(M.iter_confirmacion*M.semillas.length)}. Medido el ${fmtFecha(ev.fecha)}.
      Para repetirlo: <code>python3 tools/motor/preparar.py</code> y <code>python3 tools/motor/evidencia.py medir ${esc(cid)}/${esc(x.e)}</code>. Límites: un solo objetivo, nivel 60, equipo previo a banda, rotación del preset; no mide mazmorras con grupos de enemigos, ni PvP, ni leveo.</p></details></section>`;
}
