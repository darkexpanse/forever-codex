// Calculadora de talentos. Datos: data/arboles.json. Usa $, esc, state, glosMap e ir() de index.html.
const ABC="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
const calc={clase:null,ruta:"pve",orden:[],nivel:60,msg:"",sel:null,quitar:false,timer:null};
const nrm=s=>s.toLowerCase().replace(/[^a-z]/g,"");
const tactil=matchMedia("(hover: none)").matches;
const guardado=(k,v)=>{try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}};

function talentosDe(cid){ // lista plana: el índice de cada talento es también su letra en los enlaces
  const A=state.arboles.clases[cid];
  return A.plano??=A.flatMap((a,i)=>a.talentos.map(t=>({...t,a:i})));
}
const contar=(T,orden)=>{const r=T.map(()=>0);orden.forEach(i=>r[i]++);return r};
function pega(T,r,i){ // por qué no se puede poner un punto en i ("" si se puede)
  const t=T[i];
  if(r[i]>=t.max) return `${nom(t.n)} ya está al máximo.`;
  const arriba=T.reduce((s,q,j)=>s+(q.a===t.a&&q.f<t.f?r[j]:0),0);
  if(arriba<5*t.f) return `${nom(t.n)} pide ${5*t.f} puntos en las filas de arriba (llevas ${arriba}).`;
  if(t.pre){const j=T.findIndex(q=>q.a===t.a&&q.f===t.pre[0]&&q.c===t.pre[1]);
    if(r[j]<T[j].max) return `${nom(t.n)} pide antes ${nom(T[j].n)} al máximo.`;}
  return "";
}
function legal(T,orden){const r=T.map(()=>0);return orden.length<=51&&orden.every(i=>T[i]&&!pega(T,r,i)&&++r[i])}

function ordenLeveo(T,L){
  const o=[],r=T.map(()=>0);
  for(const tr of L.tramos) for(const d of tr.detalle||[]){
    const i=T.findIndex(t=>nrm(t.n)===nrm(d.talento)), meta=+d.rango.match(/\d+/g).pop();
    if(i<0) continue;
    while(r[i]<meta){o.push(i);r[i]++}
  }
  return o;
}
function ordenBuild(T,arbol){ // reparto final -> un orden posible, empezando por el árbol con más puntos
  const falta=T.map(t=>arbol[t.n]||0), peso=[0,0,0], r=T.map(()=>0), o=[];
  T.forEach((t,i)=>peso[t.a]+=falta[i]);
  const prio=T.map((_,i)=>i).sort((x,y)=>peso[T[y].a]-peso[T[x].a]||T[x].a-T[y].a||x-y);
  for(;;){const i=prio.find(i=>falta[i]&&!pega(T,r,i)); if(i===undefined) return o; o.push(i);r[i]++;falta[i]--}
}
function rutasDe(cid){
  const c=state.clases[cid];
  const R=[["pve","Leveo PvE",c.leveo.pve.titulo],["pvp","Leveo PvP de mundo",c.leveo.pvp.titulo]].map(([id,n,t])=>({id,n,t,L:c.leveo[id]}));
  [["r","PvE 60",c.pve60],["b","BG",c.pvp_bg.builds],["m","Mundo",c.pvp_mundo.builds]].forEach(([p,n,bs])=>bs.forEach((b,i)=>{
    if(b.arbol) R.push({id:p+i,g:"Otras builds",n:`${n}: ${b.spec||b.nombre} (${b.puntos})`,t:`${b.spec||b.nombre} (${b.puntos})`,B:b})}));
  for(const e of c.especs||[]) for(const [m,l] of Object.entries(e.modos)) for(const b of l){
    const ya=b.arbol&&R.find(r=>r.B&&r.g!=="Otras builds"&&JSON.stringify(r.B.arbol)===JSON.stringify(b.arbol));
    if(b.tramos) R.push({id:b.id,g:e.nombre,n:`${b.titulo} (${b.puntos})`,t:b.titulo,L:b});
    else if(b.arbol) R.push({id:b.id,g:e.nombre,n:`${MODOS[m]}: ${b.titulo} (${b.puntos})`,t:b.titulo,B:b,oculta:!!ya});
  }
  return R;
}
const MODOS={leveo:"Leveo",mazmorras:"Mazmorras",raid:"Raid",bg:"BG",mundo:"PvP de mundo"};
function ordenDe(cid,id){const T=talentosDe(cid),x=rutasDe(cid).find(r=>r.id===id);return x?(x.L?ordenLeveo(T,x.L):ordenBuild(T,x.B.arbol)):[]}
function miniArbol(cid,id){ // árbol de solo lectura para las páginas de especialización
  if(!state.arboles) return "";
  const T=talentosDe(cid), r=contar(T,ordenDe(cid,id)), P=41, L=32;
  return `<div class="minis">${state.arboles.clases[cid].map((a,k)=>{const n=T.reduce((s,t,i)=>s+(t.a===k?r[i]:0),0); if(!n) return "";
    const filas=Math.max(...T.map((t,i)=>t.a===k&&r[i]?t.f:0))+1;
    return `<div class="mini"><div class="mt">${esc(a.nombre)} <b>${n}</b></div><div class="malla" style="width:${3*P+L}px;height:${(filas-1)*P+L}px">${T.map((t,i)=>t.a!==k||t.f>=filas?"":`<a class="tal ${r[i]>=t.max?"max":r[i]?"con":"no"}" style="left:${t.c*P}px;top:${t.f*P}px" href="https://www.wowhead.com/forever/es/spell=${t.id}" target="_blank" rel="noopener" ${tactil?"":`data-wowhead="spell=${t.id}&domain=es.forever&dataEnv=16"`} aria-label="${esc(t.n)}, ${r[i]} de ${t.max}"><i>${esc(t.n[0])}</i>${t.ico?`<img loading="lazy" src="https://wow.zamimg.com/images/wow/icons/medium/${esc(t.ico)}.jpg" alt="" onerror="this.remove()">`:""}${r[i]?`<span class="rg">${r[i]}</span>`:""}</a>`).join("")}</div></div>`}).join("")}</div>`;
}
// ---------- páginas de especialización ----------
function leerEspec(m,n){
  const es=state.clases[state.clase].especs||[], e=es.find(x=>x.id===m)||es.find(x=>x.id===state.espec)||es[0];
  state.espec=e?.id; state.emodo=MODOS[n]?n:(state.emodo||"leveo");
}
function irEspec(e,m){state.espec=e||state.espec;state.emodo=m||state.emodo;history.replaceState(null,"",`#${state.clase}/especs/${state.espec}/${state.emodo}`);pintar()}
function pintarEspec(c){
  leerEspec(state.espec,state.emodo);
  const e=c.especs.find(x=>x.id===state.espec), li=(t,l,o)=>l?.length?`<div class="eb"><h4>${t}</h4><${o?"ol":"ul"}>${l.map(x=>`<li>${tx(x)}</li>`).join("")}</${o?"ol":"ul"}></div>`:"";
  const tarj=t=>{const [s,...q]=t.split(":"),n=q.join(":"),l=s==="pve60"?c.pve60:c[s].builds,b=l.find(x=>(x.spec||x.nombre)===n);return b?tarjeta(b):""};
  return `<div class="toggle" role="group" aria-label="Especialización">${c.especs.map(x=>`<button aria-pressed="${x.id===e.id}" onclick="irEspec('${x.id}')">${esc(x.nombre)}</button>`).join("")}</div>
  <p class="intro">${tx(e.resumen)}</p>
  <div class="modos" role="group" aria-label="Modo de juego">${Object.keys(MODOS).filter(m=>e.modos[m]).map(m=>`<button class="stab" aria-pressed="${m===state.emodo}" aria-selected="${m===state.emodo}" onclick="irEspec(null,'${m}')">${MODOS[m]}</button>`).join("")}</div>
  ${(e.modos[state.emodo]||[]).map(b=>{const id=b.ruta||((b.arbol||b.tramos)&&b.id), L=b.ruta&&c.leveo[b.ruta], pts=b.puntos||L?.puntos_final;
    return `<section class="espec"><h3>${esc(b.titulo)}${pts?` <span class="pill">${esc(pts)}</span>`:""}</h3>
    ${b.hueco?`<div class="box">${esc(b.hueco)}</div>`:""}${b.aviso?`<div class="note2">${esc(b.aviso)}</div>`:""}
    ${id?miniArbol(state.clase,id)+`<button class="verarbol" onclick="verEnArbol('${id}')">${b.arbol?"Abrir en la calculadora":"Ver nivel a nivel"}</button>`:""}
    ${b.clave?`<p class="small"><b>Talentos clave:</b> ${tx(b.clave)}</p>`:""}
    <div class="ebs">${li("Apertura",b.apertura)}${li("Prioridad",b.prioridad,true)}${li("Contra varios",b.area)}</div>
    ${b.nota?`<p class="small">${tx(b.nota)}</p>`:""}${b.tarjetas?`<div class="grid">${b.tarjetas.map(tarj).join("")}</div>`:""}
    ${b.fuente?`<p class="small">Fuente: ${esc(b.fuente)}</p>`:""}</section>`}).join("")}
  <section class="espec"><h3>Stats y errores típicos</h3><div class="box"><b>Stats:</b> ${tx(e.stats)}</div><ul class="tips">${e.errores.map(x=>`<li>${tx(x)}</li>`).join("")}</ul></section>`;
}
function cargarRuta(id){
  const T=talentosDe(calc.clase), R=rutasDe(calc.clase);
  calc.msg="";calc.sel=null;
  if(id?.startsWith("x-")){
    const o=[...id.slice(2)].map(ch=>ABC.indexOf(ch));
    if(legal(T,o)){calc.ruta="x";calc.orden=o;return}
    calc.msg="Ese enlace no vale con los talentos actuales; te dejo la ruta de leveo.";
  }
  const x=R.find(r=>r.id===id)||R[0];
  calc.ruta=x.id;calc.orden=x.L?ordenLeveo(T,x.L):ordenBuild(T,x.B.arbol);
}
function abrirCalc(id,nivel){ // entra desde la URL o desde un botón de la guía
  parar();calc.clase=state.clase;cargarRuta(id);
  const n=parseInt(nivel||guardado("codex-nivel-"+calc.clase)||60,10);
  calc.nivel=Math.min(60,Math.max(1,n||60));
}
const idRuta=()=>calc.ruta==="x"?"x-"+calc.orden.map(i=>ABC[i]).join(""):calc.ruta;
const hashCalc=()=>`#${calc.clase}/calc/${idRuta()}/${calc.nivel}`;
const visibles=()=>calc.orden.slice(0,Math.max(0,calc.nivel-9));
function verEnArbol(id){state.sec="calc";abrirCalc(id);history.replaceState(null,"",hashCalc());pintarTabs();pintar();$("#subtabs").scrollIntoView({block:"start"})}

function ponNivel(n){calc.nivel=Math.min(60,Math.max(1,n));calc.msg="";guardado("codex-nivel-"+calc.clase,calc.nivel);refrescar()}
function parar(){clearInterval(calc.timer);calc.timer=null}
function animar(){
  if(calc.timer){parar();refrescar();return}
  if(calc.nivel>=60) calc.nivel=9;
  calc.timer=setInterval(()=>{if(state.sec!=="calc"){parar();return} if(calc.nivel>=59) parar(); ponNivel(calc.nivel+1)},180);
}
function elegirRuta(id){parar();cargarRuta(id);refrescar()}
function tocar(i,quitar){
  parar();
  const T=talentosDe(calc.clase), o=visibles(); calc.sel=i; calc.msg="";
  if(quitar||calc.quitar){
    const k=o.lastIndexOf(i);
    if(k<0){refrescar();return}
    const s=o.filter((_,j)=>j!==k);
    if(!legal(T,s)){ // quizá solo falla el orden: se prueba a recolocar los mismos puntos
      const r=contar(T,s), s2=ordenBuild(T,Object.fromEntries(T.map((t,j)=>[t.n,r[j]])));
      if(s2.length!==s.length){calc.msg=`No puedes quitar ${nom(T[i].n)}: otros talentos dependen de ese punto.`;refrescar();return}
      calc.orden=s2;
    } else calc.orden=s;
    calc.ruta="x";
  }else{
    const p=pega(T,contar(T,o),i);
    if(p){calc.msg=p;refrescar();return}
    if(o.length>=51){calc.msg="Ya has gastado los 51 puntos. Quita alguno primero.";refrescar();return}
    o.push(i);calc.orden=o;calc.ruta="x";
    if(o.length>calc.nivel-9) calc.nivel=o.length+9;
  }
  refrescar();
}
function vaciar(){parar();calc.orden=[];calc.ruta="x";calc.nivel=10;calc.msg="Árbol vacío. Toca un talento para poner el primer punto.";calc.sel=null;refrescar()}
async function copiarEnlace(){
  history.replaceState(null,"",hashCalc());
  try{await navigator.clipboard.writeText(location.href);calc.msg="Enlace copiado."}catch(e){calc.msg="Copia el enlace de la barra del navegador: ya lleva tu build."}
  refrescar();
}

const PASO=62, LADO=46, ANCHO=4*PASO-(PASO-LADO), ALTO=7*PASO-(PASO-LADO);
function flechas(T,r,a){
  return T.map((t,i)=>{ if(t.a!==a||!t.pre) return "";
    const j=T.findIndex(q=>q.a===a&&q.f===t.pre[0]&&q.c===t.pre[1]), on=r[j]>=T[j].max, m=LADO/2;
    const [x1,y1,x2,y2]=t.pre[0]===t.f
      ?(t.c>t.pre[1]?[t.pre[1]*PASO+LADO,t.f*PASO+m,t.c*PASO-3,t.f*PASO+m]:[t.pre[1]*PASO,t.f*PASO+m,t.c*PASO+LADO+3,t.f*PASO+m])
      :[t.pre[1]*PASO+m,t.pre[0]*PASO+LADO,t.c*PASO+m,t.f*PASO-3];
    return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="${on?"on":""}" marker-end="url(#fl${on?1:0})"/>`}).join("");
}
const nombreEs=n=>{const g=glosMap[n];return g&&g.es!==n?g.es:""};
const nom=n=>state.idioma==="en"?n:nombreEs(n)||n;
function pintarCalc(){
  if(!state.arboles) return `<p>No se han podido cargar los árboles de talentos. Recarga la página.</p>`;
  if(calc.clase!==state.clase) abrirCalc();
  return `<h3>Calculadora de talentos</h3>
  <div class="cbar">
    <div class="rutas" id="crutas"></div>
    <div class="nivel"><button class="cb" onclick="ponNivel(calc.nivel-1)" aria-label="Bajar un nivel">−</button>
      <div class="num"><small>Nivel</small><b id="cnum"></b></div>
      <button class="cb" onclick="ponNivel(calc.nivel+1)" aria-label="Subir un nivel">+</button>
      <div class="desl"><input type="range" id="cniv" min="1" max="60" step="1" aria-label="Nivel del personaje" oninput="parar();ponNivel(+this.value)">
        <div class="marcas" aria-hidden="true">${[1,10,20,30,40,50,60].map(n=>`<span style="left:${(n-1)/59*100}%">${n}</span>`).join("")}</div></div>
      <button class="cb play" id="cplay" onclick="animar()"></button></div>
    <div class="sig" id="csig" aria-live="polite"></div>
  </div>
  <div class="cacc"><button class="stab" id="cquitar" onclick="calc.quitar=!calc.quitar;refrescar()">Quitar puntos</button>
    <button class="stab" onclick="vaciar()">Empezar de cero</button><button class="stab" onclick="copiarEnlace()">Copiar enlace</button>
    <span class="small">${tactil?"Toca un talento para poner un punto.":"Clic pone un punto, clic derecho lo quita. Pasa el ratón para ver qué hace (rango 1)."} Si tocas una ruta, sigues tú desde el nivel que estés viendo.</span></div>
  <svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>${[0,1].map(k=>`<marker id="fl${k}" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L6 3L0 6z" fill="${k?"#f0d48c":"#5b5145"}"/></marker>`).join("")}</defs></svg>
  <div class="arboles" id="carb">${esqueleto()}</div>
  <h3>Orden punto a punto</h3><div id="clista"></div>
  <p class="small">Árboles: <a href="${esc(state.arboles.fuente)}" target="_blank" rel="noopener">wowsims</a> (${fmtFecha(state.arboles.fecha)}). Iconos y descripciones: <a href="https://www.wowhead.com/forever/es" target="_blank" rel="noopener">Wowhead</a>.</p>`;
}
function esqueleto(){ // se crea una vez; refrescar() solo cambia clases y números
  const T=talentosDe(calc.clase);
  return state.arboles.clases[calc.clase].map((a,k)=>`<section class="arbol"><header><b>${esc(a.nombre)}</b><span id="cpt${k}"></span></header>
    <div class="malla" style="width:${ANCHO}px;height:${ALTO}px"><svg id="cfl${k}" width="${ANCHO}" height="${ALTO}" aria-hidden="true"></svg>
    ${T.map((t,i)=>t.a!==k?"":`<a class="tal" role="button" id="tal${i}" href="https://www.wowhead.com/forever/es/spell=${t.id}" draggable="false" style="left:${t.c*PASO}px;top:${t.f*PASO}px" onclick="tocar(${i});return false" oncontextmenu="tocar(${i},true);return false"
      ${tactil?"":`data-wowhead="spell=${t.id}&domain=es.forever&dataEnv=16"`}><i>${esc(t.n.split(/[ -]/).filter(w=>/^[A-Z]/.test(w)).map(w=>w[0]).join("").slice(0,3))}</i>${t.ico?`<img src="https://wow.zamimg.com/images/wow/icons/large/${esc(t.ico)}.jpg" alt="" draggable="false" onerror="this.remove()">`:""}<span class="rg"></span></a>`).join("")}
    </div></section>`).join("");
}
function refrescar(){
  if(state.sec!=="calc"||!$("#carb")) return;
  const T=talentosDe(calc.clase), v=visibles(), r=contar(T,v), disp=Math.max(0,calc.nivel-9), R=rutasDe(calc.clase);
  const sig=calc.orden[v.length], ult=v.length===disp?v[v.length-1]:undefined, ruta=R.find(x=>x.id===calc.ruta);
  const ops=l=>l.map(x=>`<option value="${x.id}"${x.id===calc.ruta?" selected":""}>${esc(x.n)}</option>`).join("");
  $("#crutas").innerHTML=`<label>Build <select onchange="elegirRuta(this.value)">${calc.ruta==="x"?`<option value="x" selected>Tu build</option>`:""}${ops(R.filter(x=>!x.g))}${[...new Set(R.map(x=>x.g).filter(Boolean))].sort((p,q)=>(p==="Otras builds")-(q==="Otras builds")).map(g=>`<optgroup label="${esc(g)}">${ops(R.filter(x=>x.g===g&&(!x.oculta||x.id===calc.ruta)))}</optgroup>`).join("")}</select></label>`;
  $("#cnum").textContent=calc.nivel; $("#cniv").value=calc.nivel; $("#cniv").setAttribute("aria-valuetext",`Nivel ${calc.nivel}`);
  const pl=$("#cplay"); pl.textContent=calc.timer?"❚❚":"▶"; pl.setAttribute("aria-label",calc.timer?"Parar":"Ver cómo se llena del 10 al 60");
  $("#cquitar").setAttribute("aria-selected",calc.quitar); $("#cquitar").setAttribute("aria-pressed",calc.quitar);
  const rep=[0,0,0]; T.forEach((t,i)=>rep[t.a]+=r[i]);
  let s=`<b class="rep">${rep.join(" / ")}</b> `;
  if(calc.nivel<10) s+=`Los talentos empiezan a nivel 10. ${sig!==undefined?`El primero será <b>${esc(nom(T[sig].n))}</b>.`:""}`;
  else if(v.length<disp) s+=`Te ${disp-v.length===1?"queda 1 punto":`quedan ${disp-v.length} puntos`} por poner.`;
  else s+=(ult!==undefined?`Ahora: <b>${esc(nom(T[ult].n))} ${r[ult]}/${T[ult].max}</b>. `:"")+(sig!==undefined?`A nivel ${calc.nivel+1}: <b>${esc(nom(T[sig].n))} ${r[sig]+1}/${T[sig].max}</b>.`:calc.nivel===60?"Build completa.":"");
  if(calc.msg) s+=`<div class="cmsg">${esc(calc.msg)}</div>`;
  else if(tactil&&calc.sel!==null){const t=T[calc.sel];s+=`<div class="cinfo">${esc(t.n)}${nombreEs(t.n)?` (${esc(nombreEs(t.n))})`:""} · <a href="https://www.wowhead.com/forever/es/spell=${t.id}" target="_blank" rel="noopener">qué hace</a></div>`}
  $("#csig").innerHTML=s;
  [0,1,2].forEach(k=>{$("#cpt"+k).textContent=rep[k];$("#cfl"+k).innerHTML=flechas(T,r,k)});
  T.forEach((t,i)=>{const b=$("#tal"+i), ok=!pega(T,r,i);
    b.className="tal "+(r[i]>=t.max?"max":r[i]?"con":ok?"libre":"no")+(i===ult?" ult":"")+(i===sig?" sig":"");
    b.querySelector(".rg").textContent=`${r[i]}/${t.max}`;
    b.setAttribute("aria-label",`${t.n}${nombreEs(t.n)?` (${nombreEs(t.n)})`:""}, ${r[i]} de ${t.max}`);});
  // lista: agrupa puntos seguidos del mismo talento
  const g=[],ac=T.map(()=>0); calc.orden.forEach((i,k)=>{ac[i]++;const u=g[g.length-1]; if(u&&u.i===i){u.b=k+10;u.r2=ac[i]}else g.push({i,a:k+10,b:k+10,r1:ac[i],r2:ac[i]})});
  $("#clista").innerHTML=(ruta?.B?`<p class="small">Es una build de nivel 60: el reparto es el de la fuente, pero el orden lo calcula la web.</p>`:"")+
    `<ol class="clis">${g.map(x=>`<li class="${calc.nivel>x.b?"ya":calc.nivel>=x.a?"aqui":""}"><button onclick="parar();ponNivel(${x.b})"><span class="dl">${x.a===x.b?x.a:x.a+"-"+x.b}</span><span>${tx(T[x.i].n)}</span><span class="dr">${x.r1===x.r2?x.r2:x.r1+"→"+x.r2}/${T[x.i].max}</span></button></li>`).join("")}</ol>`;
  clearTimeout(calc.h);calc.h=setTimeout(()=>{if(state.sec==="calc") history.replaceState(null,"",hashCalc())},250);
}
