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
