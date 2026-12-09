// Trucos y cacharros (data/general.json → trucos). El nivel y el bando se recuerdan en este navegador.
const CAT={huir:"Huir y perseguir",control:"Quitarte el control",fuera:"Dejar fuera al rival",aguantar:"Aguantar y pegar más",engano:"Sigilo y engaño",viajar:"Caer, nadar y cruzar"};
const tru={nivel:60,bando:"",cat:"",solo:"",...(()=>{try{return JSON.parse(localStorage.getItem("codex-trucos"))||{}}catch{return {}}})()};
function truco(k,v){tru[k]=k==="nivel"?Math.min(60,Math.max(1,+v||60)):v;try{localStorage.setItem("codex-trucos",JSON.stringify(tru))}catch{} $("#trl").innerHTML=listaTrucos()}
function listaTrucos(){
  const L=state.clases.general.trucos.items.filter(x=>x.nivel<=tru.nivel&&(!x.bando||!tru.bando||x.bando===tru.bando)&&(!tru.cat||x.cat===tru.cat)&&(!tru.solo||(tru.solo==="libre"?!/Ingeniero|Herrero|auxilios/.test(x.quien):x[tru.solo])));
  const carta=x=>`<article class="card tr"><div class="trc">${x.ico?`<img loading="lazy" src="https://wow.zamimg.com/images/wow/icons/medium/${esc(x.ico)}.jpg" alt="" onerror="this.remove()">`:""}<div><h4><a class="q${x.q}" href="https://www.wowhead.com/forever/es/item=${x.i}" target="_blank" rel="noopener" data-wowhead="item=${x.i}&domain=es.forever&dataEnv=16" data-wh-rename-link="false">${esc(state.idioma==="en"?x.en:x.nombre)}</a></h4>
    <div class="rol">Nivel ${x.nivel} · ${esc(x.quien)} · ${esc(x.cd)}</div></div></div>
    <div class="trm">${x.top?`<span class="pn me">★ Imprescindible</span>`:""}${x.bando?`<span class="pn ${x.bando==="H"?"ko":"az"}">Solo ${x.bando==="H"?"Horda":"Alianza"}</span>`:""}${x.nuevo?`<span class="pn ok">Nuevo en Forever</span>`:""}${x.rara?`<span class="pn ra">Poco conocido</span>`:""}${estadoHtml(x)}</div>
    <p>${tx(x.que)}</p><div class="trt"><b>Truco:</b> ${tx(x.truco)}</div>${parcheHtml(x)}<p class="small"><b>Dónde:</b> ${esc(x.donde)}${x.url?` · <a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(host(x.url))}</a>`:""}</p></article>`;
  return `<p class="small">${L.length} cosas que puedes usar.</p>`+(Object.entries(CAT).map(([k,n])=>{const l=L.filter(x=>x.cat===k).sort((a,b)=>b.top-a.top||a.nivel-b.nivel);return l.length?`<h3>${n}</h3><div class="grid">${l.map(carta).join("")}</div>`:""}).join("")||`<p>Nada con esos filtros. Prueba a subir el nivel o a quitar alguno.</p>`);
}
function pintarTrucos(T){
  const sel=(k,n,o)=>`<label>${n}<select onchange="truco('${k}',this.value)">${o.map(([v,t])=>`<option value="${v}"${tru[k]===v?" selected":""}>${t}</option>`).join("")}</select></label>`;
  return `<h3>Combos que ganan peleas</h3><div class="twrap"><table class="simt pvpt"><thead><tr><th>Combo</th><th>Qué hacer</th></tr></thead><tbody>${T.combos.map(c=>`<tr><td class="b">${esc(c.nombre)}</td><td>${tx(c.pasos)}<div class="small">${tx(c.nota)} <a href="${esc(c.url)}" target="_blank" rel="noopener">Fuente</a></div></td></tr>`).join("")}</tbody></table></div>
  <h3>Todos los cacharros</h3><p>${esc(T.intro)}</p>
  <div class="trf"><label>Tu nivel<input type="number" min="1" max="60" inputmode="numeric" value="${tru.nivel}" onchange="truco('nivel',this.value);this.value=tru.nivel"></label>${sel("bando","Bando",[["","Los dos"],["A","Alianza"],["H","Horda"]])}${sel("cat","Para qué",[["","Todo"],...Object.entries(CAT)])}${sel("solo","Enseñar",[["","Todo"],["top","Imprescindibles"],["libre","Sin profesión"],["nuevo","Nuevo en Forever"],["rara","Poco conocido"]])}</div>
  <div id="trl">${listaTrucos()}</div>
  <h3>Ventajas fuera del combate</h3><ul class="tips">${T.extras.map(x=>`<li>${esc(x)}</li>`).join("")}</ul><p class="small">Fuente: <a href="${esc(T.extras_url)}" target="_blank" rel="noopener">${esc(host(T.extras_url))}</a></p>
  <h3>Antes de usarlos</h3><ul class="tips">${T.reglas.map(x=>`<li>${esc(x)}</li>`).join("")}</ul>
  <p class="small">Efectos, niveles y reutilización comprobados en Wowhead el ${fmtFecha(T.fecha)}; cada objeto se repasa con cada parche. Si el objeto no pide nivel, el que ves es aproximado: cuándo puedes conseguirlo.</p>`;
}
