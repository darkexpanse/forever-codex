// Ficha PvP (data/pvp.json): qué te mata, qué lo resuelve, aperturas y plan contra cada clase.
const NOTA={b:["Buena","ok"],i:["Igualada","me"],m:["Mala","ko"]};
function pintarFicha(c,x){
  const f=state.pvp?.especs?.[`${c.id}/${x.e}`]; if(!f) return "";
  const e=c.especs.find(y=>y.id===x.e), tabla=(cab,filas)=>`<div class="twrap"><table class="simt pvpt"><thead><tr>${cab.map(t=>`<th>${t}</th>`).join("")}</tr></thead><tbody>${filas.join("")}</tbody></table></div>`;
  return `<section class="espec ficha"><h3>Qué mata a ${esc(e.nombre)}</h3><ol class="tips">${f.mata.map(z=>`<li>${tx(z)}</li>`).join("")}</ol>
    <h3>Qué lo resuelve</h3>${tabla(["Necesitas","Talentos"],f.resuelve.map(([a,b])=>`<tr><td class="b">${tx(a)}</td><td>${tx(b)}</td></tr>`))}<p class="small"><b>Fuera:</b> ${tx(f.fuera)}</p>
    <h3>Aperturas</h3>${tabla(["Cuándo","Qué pulsar"],f.apertura.map(([a,b])=>`<tr><td class="b">${tx(a)}</td><td>${tx(b)}</td></tr>`))}
    <h3>Contra quién</h3>${tabla(["Rival","Pelea","Plan"],Object.entries(f.contra).map(([r,[n,p]])=>`<tr><td class="b">${esc(state.clases[r]?.nombre||r)}</td><td><span class="pn ${NOTA[n][1]}">${NOTA[n][0]}</span></td><td>${tx(p)}</td></tr>`))}
    <div class="box"><b>Ten en cuenta:</b> ${tx(f.duda)}</div>
    <p>¿Te falta algo contra uno de estos? <a href="#general/trucos" onclick="ir('general','trucos');return false">Trucos y cacharros</a>: pociones, abalorios y rarezas para cualquier clase.</p>
    <p class="small">${etq("juicio")} Los planes son criterio de la IA de Codex con el texto real de los talentos${f.url?`; los puntos débiles, de <a href="${esc(f.url)}" target="_blank" rel="noopener">Forever Battlegrounds</a>`:""}. ${fmtFecha(state.pvp.fecha)}.</p></section>`;
}
// Guía PvP de una clase (data/<clase>.json → guia_pvp). Los enfrentamientos salen de la misma lista que su pestaña.
function pintarGuiaPvp(c){
  const G=c.guia_pvp, R=rutasDe(c.id), t=s=>`${Math.floor(s/60)}:${String(s%60).padStart(2,"0")}`;
  const tb=(cab,f)=>`<div class="twrap"><table class="simt pvpt"><thead><tr>${cab.map(x=>`<th>${esc(x)}</th>`).join("")}</tr></thead><tbody>${f.map(r=>`<tr>${r.map((x,i)=>`<td${i?"":` class="b"`}>${tx(x)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
  const B=[...G.bloques];B.splice(G.bloques.findIndex(b=>b.s>2000),0,{t:"Contra cada clase",s:1960,cab:["Rival","Plan"],f:c.enfrentamientos.vs.map(e=>[e.contra,e.plan])});
  const L=[{t:"Qué build",s:60},...B];
  return `<div class="gp"><h2>${esc(G.titulo)}</h2><p>${tx(G.idea)}</p>
    <p class="small">Resumen del vídeo de <a href="${esc(G.url)}" target="_blank" rel="noopener">${esc(G.autor)}</a> (${fmtFecha(G.fecha)}), con los tiempos comprobados en los datos del juego. Cada apartado enlaza a su minuto.</p>
    <div class="gpi">${L.map((b,i)=>`<button class="stab" onclick="document.getElementById('gp${i}').scrollIntoView()">${esc(b.t)}</button>`).join("")}</div>
    ${L.map((b,i)=>`<div class="gph"><h3 id="gp${i}">${esc(b.t)}</h3><a href="${esc(G.url)}&t=${b.s}s" target="_blank" rel="noopener">Verlo en el vídeo, ${t(b.s)}</a></div>${i?(b.f?tb(b.cab,b.f):`<ul class="tips">${b.lista.map(x=>`<li>${tx(x)}</li>`).join("")}</ul>`)
      :`<div class="twrap"><table class="simt pvpt"><thead><tr><th>Para</th><th>Build</th></tr></thead><tbody>${G.builds.map(([p,n,q])=>{const x=R.find(y=>y.n===n);return `<tr><td class="b">${esc(p)}</td><td><b>${tx(n.replace(/ \(.*/,""))}</b> <span class="pill">${esc(q)}</span><div class="small">${tx(x.b.por_que)}</div><button class="verarbol" onclick="verEnArbol('${x.id}')">Ver talentos</button></td></tr>`}).join("")}</tbody></table></div>`}`).join("")}</div>`;
}
