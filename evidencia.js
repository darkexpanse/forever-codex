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
const recDe=(cid,e,m)=>state.juicios?.recomendaciones?.[`${cid}/${e}/${m}`];
const evDe=(cid,e)=>state.ev?.especs?.[`${cid}/${e}`];
const esIA=b=>/^ia-/.test(b?.origen||"");
const nombreBuild=(cid,id)=>{const x=rutasDe(cid).find(y=>y.id===id);return x?x.n:id};

function insignias(cid,x){ // lo que se ve en el botón de cada build: nunca la elige, solo la señala
  const r=recDe(cid,x.e,x.m);
  return (r&&r.id===x.id?` <span class="rec" title="La que recomienda Codex. Abajo tienes el motivo.">★ Recomendada</span>`:"")
    +(r?.papeles?.some(p=>p.id===x.id&&p.id!==r.id)?` <span class="rec alt" title="Recomendada para otro papel">★ ${esc(r.papeles.find(p=>p.id===x.id).corto)}</span>`:"")
    +(esIA(x.b)?` <span class="rec ia" title="${ETQ.ia[1]}">IA</span>`:"");
}
function motivoRec(cid,e,m){ // debajo de la lista de builds
  const r=recDe(cid,e,m); if(!r||r.tipo==="unica"&&!r.papeles) return "";
  return `<div class="recbox">${etq(TIPO_REC[r.tipo]||"op")} <b>Codex recomienda «${esc(nombreBuild(cid,r.id))}».</b> ${tx(r.motivo)}
    ${(r.papeles||[]).filter(p=>p.id!==r.id).map(p=>`<br><b>${esc(p.si)}:</b> «${esc(nombreBuild(cid,p.id))}».`).join("")}
    <span class="small">No se elige sola: toca la que quieras. ${r.fecha?`Revisado el ${fmtFecha(r.fecha)}.`:""}</span></div>`;
}

function pintarPorque(c,x){
  const cid=c.id, modo=x.m==="otras"?null:x.m, r=modo&&recDe(cid,x.e,modo), ev=evDe(cid,x.e), J=state.juicios?.builds?.[`${cid}/${x.id}`], K=state.criterios?.actividades?.[modo];
  const med=ev?.builds.find(b=>b.guia.includes(x.id)), S=state.ev?.simulador, M=state.ev?.metodo;
  let h=`<section class="espec"><p class="etqs">${esIA(x.b)?etq("ia",x.b.origen==="ia-sim"?"variante hecha por el motor de simulación":"propuesta por juicio"):etq("fuente",(x.b.arbol_de||x.b.fuente||"").replace(/^Árbol: |^Ruta: |^Build: /,"").split(" · ")[0])}
    ${med?etq("sim","daño a un objetivo, nivel 60"):""}${J?etq("juicio","rúbrica v"+J.criterios):""}</p>`;
  if(r) h+=r.id===x.id&&r.tipo!=="unica"?`<div class="box"><b>★ Es la que recomienda Codex para ${esc(MODOS[modo].toLowerCase())}.</b> ${tx(r.motivo)}</div>`
    :r.tipo==="unica"&&!r.papeles?`<p>Es la única build de la guía para esto: no hay nada que comparar. ${tx(r.motivo||"")}</p>`
    :`<div class="box">Para ${esc(MODOS[modo].toLowerCase())} Codex recomienda <b>«${esc(nombreBuild(cid,r.id))}»</b>. ${tx(r.motivo)}${(r.papeles||[]).filter(p=>p.id===x.id).map(p=>`<br><b>Esta es la recomendada ${esc(p.si.toLowerCase())}.</b>`).join("")}</div>`;
  if(esIA(x.b)&&x.b.evidencia) h+=`<p>${tx(x.b.evidencia)}</p>`;
  h+=`</section>`;
  if(ev&&(med||["raid","mazmorras"].includes(modo))) h+=pintarSim(cid,x,ev,med,S,M);
  else if(["raid","mazmorras"].includes(modo)) h+=`<section class="espec"><h3>Simulación</h3><p class="small">El simulador no mide esta especialización todavía (sanadores y tanques no tienen una cifra única de daño). Aquí la recomendación sale de fuentes y de la rúbrica.</p></section>`;
  else if(modo) h+=`<section class="espec"><h3>Simulación</h3><p class="small">No hay simulador para ${esc(MODOS[modo].toLowerCase())}: nadie puede medir con un número el control, la huida o el ritmo de leveo. Aquí manda lo que publican las fuentes y, para ordenarlas, la rúbrica de abajo.</p></section>`;
  if(K) h+=`<section class="espec"><h3>Con qué vara se mide: ${esc(K.nombre.toLowerCase())}</h3><p>${esc(K.pregunta)}</p>
    <div class="rub">${K.criterios.map(k=>{const n=J?.notas?.[k.id];return `<div><p><b>${esc(k.nombre)}</b> <span class="peso ${k.peso}">${k.peso}</span></p><p class="small">${esc(k.mira)}</p>${n?`<p><span class="nota ${n[0]}">${n[0][0].toUpperCase()+n[0].slice(1)}.</span> ${tx(n[1])}</p>`:""}</div>`}).join("")}</div>
    ${J?.talentos?.length?`<h4>Talento a talento</h4><ul class="tips">${J.talentos.map(t=>`<li><b>${esc(nom(t.n))}</b>: ${tx(t.por)}</li>`).join("")}</ul>`:""}
    <p class="small">${J?`${etq("juicio")} Escrito por la IA de Codex el ${fmtFecha(J.fecha)} con la rúbrica v${J.criterios}. Es criterio razonado, no una medida.`:`Todavía no hay un juicio escrito talento a talento para esta build: se escribe en las revisiones completas, empezando por donde hay varias builds entre las que elegir.`}
    ${esc(state.criterios.regla)}</p></section>`;
  return h;
}
function pintarSim(cid,x,ev,med,S,M){
  const E=ev.escenarios, top=ev.builds[0], mejor=top.dps[top.escenario][0], v=ev.variante, T=ev.talentos, propio=med&&T.codigo===med.codigo;
  const fila=b=>{const n=b.guia.length?b.guia.map(i=>nombreBuild(cid,i)).join(", "):"Otro preset de wowsims", m=b.dps[b.escenario];
    return `<tr class="${med&&b.codigo===med.codigo?"yo":""}"><td>${esc(n)}${v&&v.estado!=="descartada"&&b.codigo===v.codigo?" "+etq("ia"):""}</td>${E.map(e=>`<td class="n${e.id===b.escenario?" b":""}">${b.dps[e.id]?num(b.dps[e.id][0]):"—"}</td>`).join("")}<td class="n">${m[0]===mejor?"la mejor":pct(100*(m[0]-mejor)/mejor)}</td></tr>`};
  const max=Math.max(...T.lista.map(t=>-t.pct),1), ia=esIA(x.b)&&v&&v.estado!=="descartada";
  const filaIA=ia?`<tr class="yo"><td>${esc(x.n)} ${etq("ia")}</td>${E.map(e=>`<td class="n${e.id===v.escenario?" b":""}">${e.id===v.escenario?num(v.dps_despues[0]):"—"}</td>`).join("")}<td class="n">${pct(100*(v.dps_despues[0]-mejor)/mejor)}</td></tr>`:"";
  return `<section class="espec"><h3>Simulación: daño a un objetivo</h3>
    ${med||ia?"":`<p class="small">Esta build no está medida como build de daño en banda. Estas son las de su especialización:</p>`}
    <div class="twrap"><table class="simt"><thead><tr><th>Build</th>${E.map(e=>`<th class="n" title="${esc(e.preset)}">${esc(e.nombre)}</th>`).join("")}<th class="n">Frente a la mejor</th></tr></thead><tbody>${filaIA}${ev.builds.map(fila).join("")}</tbody></table></div>
    <p class="small">Daño por segundo. Cada columna es una forma de jugar con su equipo y su rotación (los presets de wowsims); en negrita, donde más rinde cada build. Margen de error de cada cifra: ±${num(Math.max(...ev.builds.flatMap(b=>Object.values(b.dps).map(d=>d[1])))*2,0)} dps.</p>
    ${v?`<div class="box">${etq("ia","búsqueda del motor")} ${v.estado==="descartada"
        ?`El motor probó ${num(ev.cambios_probados)} cambios de un punto a partir de la mejor build. Lo mejor que encontró gana ${pct(v.gana_pct)}: no llega al mínimo del ${num(M.publicar_pct,1)} % para publicarse.`
        :`Partiendo de «${esc(nombreBuild(cid,(ev.builds.find(b=>b.codigo===v.desde)||{guia:[]}).guia[0]||"la mejor"))}», el motor encontró una variante que hace <b>${pct(v.gana_pct)}</b> más daño (${num(v.dps_antes[0])} → ${num(v.dps_despues[0])} dps, ±${num(v.dps_despues[1]*2,1)}; ${num(v.iteraciones)} combates simulados por build). Cambios: ${v.pasos.map(p=>`quita 1 de <b>${esc(nom(p.quita))}</b> y lo pone en <b>${esc(nom(p.pon))}</b>`).join("; ")}.
          ${v.no_medidos.length?` Ojo: quitar puntos de ${v.no_medidos.map(n=>esc(nom(n))).join(", ")} no cambia el daño medido, así que el simulador no sabe lo que pierdes fuera de esa cifra (control, defensa, movilidad).`:""}
          ${v.estado==="recomendada"?" Pasa el umbral para ser la recomendada.":` ${v.gana_pct<M.recomendar_pct?`Gana menos del ${num(M.recomendar_pct,0)} %`:"Quita talentos de utilidad que el simulador no sabe valorar"}: queda como alternativa, no sustituye a la de la fuente.`}`}</div>`
      :`<p class="small">${etq("ia","búsqueda del motor")} El motor probó ${num(ev.cambios_probados)} cambios de un punto a partir de la mejor build y ninguno gana más del ${num(M.paso_min_pct,2)} %: no hay variante que publicar.</p>`}
    <h4>Qué aporta cada talento${propio?"":` (medido sobre «${esc(nombreBuild(cid,(ev.builds.find(b=>b.codigo===T.codigo)||{guia:[]}).guia[0]||"la mejor build"))}»)`}</h4>
    <div class="tval">${T.lista.map(t=>`<div><span>${esc(nom(t.n))} <small>${t.r}</small></span>${t.modelado?`<i><b style="width:${Math.max(0,-t.pct)/max*100}%"></b></i><em>${Math.abs(t.pct)<=T.ruido_pct?"≈ 0":pct(-t.pct)}</em>`:`<i></i><em class="nm" title="El simulador no lee este talento: no puede decir cuánto vale">no lo mide</em>`}</div>`).join("")}</div>
    <p class="small">Daño que pierde la build si quitas ese talento entero. Por debajo de ±${num(T.ruido_pct,2)} % es ruido. Un «≈ 0» no significa inútil: defensa, control, recursos fuera de combate o bufos al grupo no salen en una cifra de daño propio.</p>
    <details><summary>Cómo está medido y cómo repetirlo</summary><p class="small">${esc(state.ev.combate)} Simulador: <a href="${esc(S.url)}" target="_blank" rel="noopener">${esc(S.nombre)}</a> ${esc(S.version)} (${fmtFecha(S.fecha)}). ${num(M.iter_medida)} combates por build y forma de jugar; las variantes se confirman con ${num(M.iter_confirmacion*M.semillas.length)}. Medido el ${fmtFecha(ev.fecha)}.
      Para repetirlo: <code>python3 tools/motor/preparar.py</code> y <code>python3 tools/motor/evidencia.py medir ${esc(cid)}/${esc(x.e)}</code>. Límites: un solo objetivo, nivel 60, equipo previo a banda, rotación del preset; no mide mazmorras con grupos de enemigos, ni PvP, ni leveo.</p></details></section>`;
}
