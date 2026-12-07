// Equipo calculado: nota = suma de (stat del objeto × peso de esa stat). Sin opiniones: mismos datos, misma lista.
// Datos: data/objetos.json (tools/actualizar_objetos.py). Se carga solo al abrir la vista Equipo.
const eq={datos:null,bando:guardado("codex-bando")||"",pvpgear:false,lista:0};
const STATS={0:"Fuerza",1:"Agilidad",2:"Aguante",3:"Intelecto",4:"Sanación",5:"Poder con hechizos",6:"Daño Arcano",7:"Daño de Fuego",8:"Daño de Escarcha",9:"Daño Sagrado",10:"Daño de Naturaleza",11:"Daño de Sombras",12:"Penetración de hechizos",13:"Espíritu",14:"Poder de ataque",15:"P. de ataque a distancia",16:"P. de ataque feral",17:"Golpe",18:"Crítico",19:"Celeridad",20:"Penetración de armadura",21:"Pericia",22:"Defensa",23:"Índice de bloqueo",24:"Valor de bloqueo",25:"Esquiva",26:"Parada",27:"Armadura",28:"Armadura extra",29:"Salud",30:"Maná",31:"Maná/5 s",37:"Daño físico",38:"Armadura",39:"Salud/5 s",mh:"DPS del arma",oh:"DPS de la mano izquierda",rd:"DPS a distancia"};
const PCT={17:10,18:14}; // puntos de índice por cada 1 %, comprobado con los tooltips de Wowhead
const RANURAS=[[1,"Cabeza"],[2,"Cuello"],[3,"Hombros"],[4,"Espalda"],[5,"Pecho"],[6,"Muñecas"],[7,"Manos"],[8,"Cintura"],[9,"Piernas"],[10,"Pies"],[11,"Anillos (llevas dos)"],[12,"Abalorios (llevas dos)"]];
const ARMAS={"2h":"Dos manos","1h":"Mano derecha",dual:"Mano izquierda",esc:"Escudo",mano:"Mano izquierda (objeto)"};
const SUF={"of the Eagle":"del águila","of the Bear":"del oso","of the Monkey":"del mono","of the Tiger":"del tigre","of the Owl":"del búho","of the Whale":"de la ballena","of the Gorilla":"del gorila","of the Falcon":"del halcón","of the Boar":"del jabalí","of the Wolf":"del lobo"};
function pesosDe(L,pvp){ // en PvP, el Aguante vale al menos 0,8 × la stat principal (regla de Codex, a la vista en la web)
  const p={...L.pesos}; if(pvp) p[2]=Math.max(p[2]||0,+(.8*Math.max(p[0]||0,p[1]||0,p[4]||0,p[5]||0)).toFixed(3)); return p;
}
const suma=(s,p)=>{let n=0;for(const k in s) n+=s[k]*(p[k]||0);return n};
function puntuar(o,p,arma){ // mejor versión del objeto (con su mejor sufijo, si lo tiene)
  let s=o.s||{}, n=suma(s,p), suf=null;
  if(o.R){let m=-1;for(const i of o.R[1]){const [nom,a]=eq.datos.sufijos[i],t={};for(const k in a) t[k]=Math.round(a[k]*o.R[0]/10000);const v=suma(t,p);if(v>m+1e-9){m=v;suf={nom,t}}}
    if(m>0){n+=m;s={...s};for(const k in suf.t) s[k]=(s[k]||0)+suf.t[k]}else suf=null}
  if(arma&&o.d) n+=o.d*(p[arma]||0);
  return {o,n,s,suf};
}
function puede(o,cid,nivel){
  const C=eq.datos.clases[cid];
  if(o.l>nivel||o.c&&!o.c.includes(cid)||eq.bando&&o.f&&o.f!==+eq.bando||o.p&&!eq.pvpgear) return false;
  if(o.t<=10&&o.a){ // malla (cazador y chamán) y placas (guerrero y paladín) desde el nivel 40
    if(o.a>C.armadura||o.a===C.armadura&&C.armadura>=3&&nivel<40) return false}
  if(o.t===13) return o.w in C.armas&&(o.h!==4||!!C.armas[o.w]);
  if(o.t===14) return C.distancia.includes(o.r);
  return true;
}
const enArma=(o,k)=>{const [q,solo]=k.split(" "); if(solo==="daga"&&o.w!==2) return false;
  return q==="2h"?o.h===4:q==="esc"?o.w===7:q==="mano"?o.w===5:q==="dual"?(o.h===2||o.h===3)&&o.w!==7&&o.w!==5:(o.h===1||o.h===2)&&o.w!==7&&o.w!==5};
function mejores(cid,nivel,p,filtro,arma,n=3){
  return eq.datos.objetos.filter(o=>filtro(o)&&puede(o,cid,nivel)).map(o=>puntuar(o,p,arma)).filter(x=>x.n>0)
    .sort((a,b)=>b.n-a.n||a.o.l-b.o.l||a.o.i-b.o.i).slice(0,n); // a igual nota, el de menos nivel; si no, por número de objeto
}
function equipoDe(cid,espec,lista,nivel,pvp){
  const E=eq.datos.especs[cid][espec], L=E.listas[lista]||E.listas[0], p=pesosDe(L,pvp);
  const ran=RANURAS.map(([t,n])=>({n,l:mejores(cid,nivel,p,o=>o.t===t,null,t>10?4:3)}));
  const combos=E.armas.map(k=>{const r=k.map(q=>({n:ARMAS[q.split(" ")[0]],l:mejores(cid,nivel,p,o=>o.t===13&&enArma(o,q),q.startsWith("dual")?"oh":"mh",q.startsWith("dual")?4:3)}));
    if(k.length>1&&k[1].startsWith("dual")&&r[0].l[0]?.o.u) r[1].l=r[1].l.filter(x=>x.o.i!==r[0].l[0].o.i); // un arma única no va en las dos manos
    r.forEach(x=>x.l=x.l.slice(0,3));
    return {r,n:r.reduce((s,x)=>s+(x.l[0]?.n||0),0)}}).filter(x=>x.n>0).sort((a,b)=>b.n-a.n);
  const dist={n:cid==="cazador"?"Arma a distancia":"A distancia, varita o reliquia",l:mejores(cid,nivel,p,o=>o.t===14,"rd")};
  return {L,p,ran:[...ran,dist],combos};
}
function filaObjeto(x,top){const o=x.o, st=Object.entries(x.s).filter(([k,v])=>STATS[k]&&k!=="27"&&!(k==="15"&&x.s[14]===v)).map(([k,v])=>PCT[k]?`+${(v/PCT[k]).toFixed(1).replace(".",",")} % de ${STATS[k]}`:`+${v} ${STATS[k]}`);
  return `<div class="ob">${o.ico?`<img loading="lazy" src="https://wow.zamimg.com/images/wow/icons/medium/${esc(o.ico)}.jpg" alt="" onerror="this.remove()">`:`<span class="sinimg"></span>`}
  <div><a class="q${o.q}" href="https://www.wowhead.com/forever/es/item=${o.i}" target="_blank" rel="noopener" data-wowhead="item=${o.i}&domain=es.forever&dataEnv=16" data-wh-rename-link="${state.idioma!=="en"}">${esc(o.n)}</a>${x.suf?` <span class="q${o.q}">${esc(state.idioma==="en"?x.suf.nom:SUF[x.suf.nom]||x.suf.nom)}</span>`:""}
  <small>Nivel ${o.l}${o.sl?" aprox.":""}${o.d?` · ${o.d} DPS`:""}${st.length?` · ${st.join(", ")}`:""}</small><small>${o.o.map(esc).join(" · ")}${o.f?` · ${o.f===1?"Alianza":"Horda"}`:""}${o.x?` · <b title="Su efecto no entra en la nota">efecto especial</b>`:""}</small></div>
  <span class="pun" title="Nota respecto al mejor de la ranura">${Math.round(x.n/top*100)}%</span></div>`}
async function pintarEquipo(){
  const d=$("#eq"); if(!d) return;
  if(!eq.datos){ if(eq.cargando) return; d.innerHTML=`<p>Cargando objetos…</p>`; eq.cargando=true;
    try{const r=await fetch("data/objetos.json",{cache:"no-cache"}); if(!r.ok) throw 0; eq.datos=await r.json()}catch(e){if($("#eq")) $("#eq").innerHTML=`<p>No se han podido cargar los objetos. <button class="stab" onclick="pintarEquipo()">Reintentar</button></p>`;return}finally{eq.cargando=false}
    return pintarEquipo()}
  const E=eq.datos.especs[calc.clase][calc.espec]; if(eq.lista>=E.listas.length) eq.lista=0;
  const modo=calc.modo==="mia"||calc.modo==="otras"?!!eq.pvp:["leveo_pvp","bg","mundo"].includes(calc.modo), q=equipoDe(calc.clase,calc.espec,eq.lista,calc.nivel,modo);
  const ran=(r,x="")=>r.l.length?`<section class="ran"><h4>${r.n}${x}</h4>${r.l.map(y=>filaObjeto(y,r.l[0].n)).join("")}</section>`:"";
  d.innerHTML=`<p class="etqs">${etq("ok","los objetos existen en Forever y tu clase puede llevarlos")} ${etq("calc","la lista sale de una fórmula")} ${q.L.origen==="wowsims"?etq("fuente","pesos del simulador wowsims"):etq("op","pesos de Codex: el simulador no los publica")}${modo?" "+etq("op","en PvP, Aguante a 0,8 de tu stat principal"):""}</p>
  <div class="eqh">${E.listas.length>1?`<div class="toggle" style="margin:0">${E.listas.map((l,i)=>`<button aria-pressed="${i===eq.lista}" onclick="eq.lista=${i};pintarEquipo()">${esc(l.titulo)}</button>`).join("")}</div>`:""}
    <label>Facción <select onchange="eq.bando=this.value;guardado('codex-bando',this.value);pintarEquipo()">${[["","Las dos"],["1","Alianza"],["2","Horda"]].map(([v,n])=>`<option value="${v}"${v===eq.bando?" selected":""}>${n}</option>`).join("")}</select></label>
    <label><input type="checkbox" ${eq.pvpgear?"checked":""} onchange="eq.pvpgear=this.checked;pintarEquipo()"> Incluir recompensas de PvP</label>
    ${["mia","otras"].includes(calc.modo)?`<label><input type="checkbox" ${eq.pvp?"checked":""} onchange="eq.pvp=this.checked;pintarEquipo()"> Es para PvP</label>`:""}</div>
  <p>Lo mejor que puedes llevar a nivel <b>${calc.nivel}</b>, por ranura. Mueve el nivel y cambia solo.</p>
  <h3>Armas</h3>${q.combos.map((k,i)=>`${q.combos.length>1?`<p class="small">${i?`Opción ${i+1}: ${Math.round(k.n/q.combos[0].n*100)}% de la mejor`:"<b>La mejor combinación</b>"}</p>`:""}<div class="eqg">${k.r.map(r=>ran(r)).join("")}</div>`).join("")||"<p>Nada con nota a este nivel.</p>"}
  <h3>Armadura y accesorios</h3><div class="eqg">${q.ran.map(r=>ran(r)).join("")}</div>
  <details><summary>Cómo se calcula y qué no tiene en cuenta</summary>
    <p class="small">Nota = cada stat del objeto × su peso. Pesos: ${Object.entries(q.p).filter(([,v])=>v).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`${STATS[k]||k} ${v}`).join(" · ")}.</p>
    <ul class="small"><li>Los pesos son de nivel 60; subiendo de nivel orientan, pero no son exactos.</li><li>No cuenta topes: si ya vas al tope de Golpe, más Golpe no te da nada.</li><li>No cuenta efectos especiales ni bonus de conjunto. Por eso faltan muchos abalorios.</li><li>No sale el equipo de raid: aún no está en los datos. Entrará solo cuando lo esté.</li><li>«Aprox.»: el objeto pide menos nivel del que hace falta para conseguirlo (suele ser de misión). Se usa su nivel de objeto menos 5.</li></ul></details>
  <p class="small">Datos: <a href="${esc(eq.datos.fuente)}" target="_blank" rel="noopener">wowsims</a> (${fmtFecha(eq.datos.fecha)}), ${eq.datos.objetos.length} objetos.</p>`;
}
