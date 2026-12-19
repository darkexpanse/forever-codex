// Guía: especialización → qué vas a hacer → build → nivel, con talentos, cómo se juega y equipo.
// Datos: data/arboles.json y data/<clase>.json. El equipo está en equipo.js. Usa $, esc, tx, state e ir() de index.html.
const ABC="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_";
const calc={clase:null,espec:null,modo:null,ruta:null,vista:"talentos",orden:[],nivel:60,msg:"",sel:null,quitar:false,timer:null};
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
function ordenBuild(T,arbol){ // reparto final -> orden con regla fija: talentos de 1 punto en cuanto se abren, acabar lo empezado y fila a fila
  const falta=T.map(t=>arbol[t.n]||0), peso=[0,0,0], r=T.map(()=>0), o=[]; let ult;
  T.forEach((t,i)=>peso[t.a]+=falta[i]);
  const prio=T.map((_,i)=>i).sort((x,y)=>peso[T[y].a]-peso[T[x].a]||T[x].a-T[y].a||x-y), unos=prio.filter(i=>T[i].max===1);
  for(;;){const i=[...unos,...(ult===undefined?[]:[ult]),...prio].find(i=>falta[i]&&!pega(T,r,i)); if(i===undefined) return o; o.push(i);r[i]++;falta[i]--;ult=i}
}
const MODOS={leveo:"Leveo PvE",leveo_pvp:"Leveo PvP",mazmorras:"Mazmorras",raid:"Raid",bg:"Campos de batalla",mundo:"PvP de mundo",otras:"Otras builds"};
function alSesenta(c,x){ // qué cambia al terminar una ruta de leveo y pasar a la build recomendada de 60 (raid o, para el leveo PvP, BG)
  if(!x.L||!x.m.startsWith("leveo")) return "";
  const dest=x.m==="leveo"?"raid":"bg", e=c.especs.find(y=>y.id===x.e), L=e?.modos?.[dest]||[], r=recDe(c.id,x.e,dest);
  const b=L.find(y=>y.id===r?.id)||L[0]; if(!b?.arbol) return "";
  const T=talentosDe(c.id), de=contar(T,ordenLeveo(T,x.L)), a=contar(T,ordenBuild(T,b.arbol));
  const quita=[],pone=[]; T.forEach((t,i)=>{if(de[i]>a[i])quita.push(`${t.n} ${de[i]-a[i]}`);if(a[i]>de[i])pone.push(`${t.n} ${a[i]-de[i]}`)});
  const mov=quita.reduce((s,q)=>s+ +q.split(" ").pop(),0), cab=`<h4>Al llegar al 60</h4><p class="small">Build recomendada de ${MODOS[dest]}: «${esc(b.titulo)}».</p>`;
  if(!quita.length&&!pone.length) return `<div class="eb">${cab}<p>Es la misma build: no tienes que cambiar nada.</p></div>`;
  return `<div class="eb">${cab}<p>Mueves ${mov} de 51 puntos.</p><ul><li><b>Quitas:</b> ${tx(quita.join(", "))}</li><li><b>Pones:</b> ${tx(pone.join(", "))}</li></ul></div>`;
}
function rutasDe(cid){ // todas las builds de la clase, cada una en su especialización (e) y su modo (m)
  const c=state.clases[cid]; if(c.rutas) return c.rutas;
  const R=[], T=talentosDe(cid), tramosDe=id=>c.leveo[id]||c.especs.flatMap(e=>Object.values(e.modos).flat()).find(b=>b.id===id);
  for(const e of c.especs) for(const [m,l] of Object.entries(e.modos)) for(const b of l){
    const L=b.ruta?tramosDe(b.ruta):b.tramos?b:null;
    R.push({id:b.id,e:e.id,m,n:b.titulo,p:b.puntos||L?.puntos_final||L?.puntos,L,B:L?null:b,b});
  }
  const arbolDe=x=>contar(T,x.L?ordenLeveo(T,x.L):ordenBuild(T,x.B.arbol)).join("");
  const vistos=R.map(x=>x.e+arbolDe(x));
  [["r",c.pve60],["b",c.pvp_bg.builds],["m",c.pvp_mundo.builds]].forEach(([p,bs],k)=>bs.forEach((b,i)=>{
    const g=[0,0,0]; if(b.arbol) T.forEach(t=>g[t.a]+=b.arbol[t.n]||0);
    const e=b.equivale?R.find(x=>x.id===b.equivale).e:c.especs.find(x=>x.nombre===state.arboles.clases[cid][g.indexOf(Math.max(...g))].nombre).id;
    const x={id:p+i,e,m:"otras",n:b.spec||b.nombre,p:b.puntos,de:["PvE a 60","Campos de batalla","PvP de mundo"][k],L:null,B:b.arbol?b:null,b};
    if(x.B) x.igual=vistos.includes(e+arbolDe(x));
    R.push(x)}));
  return c.rutas=R;
}
const buscarRuta=(cid,id)=>{const R=rutasDe(cid);return R.find(x=>x.id===id)||R.find(x=>x.b.ruta===id)}; // «pve» y «pvp» son enlaces antiguos
function ordenDe(cid,id){const T=talentosDe(cid),x=buscarRuta(cid,id);return x?.L?ordenLeveo(T,x.L):x?.B?ordenBuild(T,x.B.arbol):[]}
// ---------- elegir ----------
const ETQ={ok:["Comprobado","Dato del juego verificado por programa, no por una persona"],calc:["Calculado","Sale de una fórmula fija: con los mismos datos, siempre el mismo resultado"],fuente:["Fuente","Lo publica la fuente que se cita"],op:["Opinión","Criterio de Codex, sin probar en el juego"]};
const etq=(k,t)=>`<span class="etq ${k}" title="${ETQ[k][1]}"><b>${ETQ[k][0]}</b>${t?" "+esc(t):""}</span>`;
function recordar(){guardado("codex-guia-"+calc.clase,JSON.stringify([calc.espec,calc.modo,calc.ruta==="x"?null:calc.ruta]))}
function elegirEspec(e){parar();calc.espec=e;calc.modo=null;soltar();recordar();pintar()}
function elegirModo(m){parar();calc.modo=m;soltar();
  const l=rutasDe(calc.clase).filter(x=>x.e===calc.espec&&x.m===m);
  if(m==="mia"){calc.ruta="x";calc.nivel=Math.max(10,calc.nivel)} else if(m!=="otras"&&l.length===1) cargarRuta(l[0].id); // si solo hay una, no hay nada que elegir
  recordar();pintar()}
function elegirRuta(id){parar();cargarRuta(id);recordar();pintar()}
function soltar(){calc.ruta=null;calc.orden=[];calc.msg="";calc.sel=null}
function pintarPasos(c){
  const R=rutasDe(calc.clase).filter(x=>x.e===calc.espec), l=R.filter(x=>x.m===calc.modo), e=c.especs.find(x=>x.id===calc.espec);
  const bot=(on,f,t,x="")=>`<button class="paso-b" aria-pressed="${on}" onclick="${f}">${esc(t)}${x}</button>`;
  return `${e?"":`<p class="intro">${tx(c.resumen)}</p><br>`}<ol class="pasos"><li><h3>¿Qué especialización?</h3><div class="ops">${c.especs.map(x=>bot(x.id===calc.espec,`elegirEspec('${x.id}')`,x.nombre)).join("")}</div>${e?`<p class="small">${tx(e.resumen)}</p>`:""}</li>
  ${e?`<li><h3>¿Qué vas a hacer?</h3><div class="ops">${Object.entries(MODOS).filter(([m])=>m!=="otras"||R.some(x=>x.m==="otras")).map(([m,n])=>bot(m===calc.modo,`elegirModo('${m}')`,n)).join("")}${bot(calc.modo==="mia","elegirModo('mia')","Crear la mía")}</div></li>`:""}
  ${calc.modo==="otras"?`<li><h3>Otras builds de ${esc(e.nombre)}</h3><div class="grid">${l.map(x=>tarjeta(x.b,x)).join("")}</div></li>`
   :l.length>1?`<li><h3>Elige build</h3><div class="ops">${l.map(x=>bot(x.id===calc.ruta,`elegirRuta('${x.id}')`,x.n,` <small>${esc(x.p)}</small>${insignias(calc.clase,x)}`)).join("")}</div>${motivoRec(calc.clase,calc.espec,calc.modo)}</li>`:""}</ol>`;
}
function pintarGuia(){
  const c=state.clases[state.clase];
  if(!state.arboles) return `<p>No se han podido cargar los árboles de talentos. Recarga la página.</p>`;
  if(calc.clase!==state.clase) abrirCalc();
  const h=pintarPasos(c);
  if(!calc.ruta) return h;
  const x=calc.ruta==="x"?null:buscarRuta(calc.clase,calc.ruta), V=[["talentos","Talentos"],...(x?[["juego","Cómo se juega"]]:[]),["equipo","Equipo"],...(x?[["porque","Por qué"]]:[])];
  if(!V.some(v=>v[0]===calc.vista)) calc.vista="talentos";
  const D=x&&x.m.startsWith("leveo")&&state.clases[calc.clase].leveo_trucos?.decision;
  const hd=!D?"":`<div class="box"><b>¿Armas o Protección?</b><div class="twrap"><table class="simt pvpt"><thead><tr>${D.cab.map(t=>`<th>${esc(t)}</th>`).join("")}</tr></thead><tbody>${D.filas.map(f=>`<tr>${f.map((v,i)=>`<td${i?"":` class="b"`}>${tx(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div><p class="small">${tx(D.nota)}</p></div>`;
  return h+hd+`<h2 class="gt" id="gt">${x?`${esc(x.n)} <span class="pill">${esc(x.p)}</span>${esIA(x.b)?` <span class="rec ia" title="${ETQ.ia[1]}">IA</span>`:""}`:"Tu build"}</h2>
  <div class="cbar"><div class="nivel"><button class="cb" onclick="ponNivel(calc.nivel-1)" aria-label="Bajar un nivel">−</button>
      <div class="num"><small>Nivel</small><b id="cnum"></b></div>
      <button class="cb" onclick="ponNivel(calc.nivel+1)" aria-label="Subir un nivel">+</button>
      <div class="desl"><input type="range" id="cniv" min="1" max="60" step="1" aria-label="Nivel del personaje" oninput="parar();ponNivel(+this.value)">
        <div class="marcas" aria-hidden="true">${[1,10,20,30,40,50,60].map(n=>`<span style="left:${(n-1)/59*100}%">${n}</span>`).join("")}</div></div>
      <button class="cb play" id="cplay" onclick="animar()"></button></div>
    <div class="sig" id="csig" aria-live="polite"></div>
    <div class="vistas" role="tablist">${V.map(([k,n])=>`<button role="tab" aria-selected="${k===calc.vista}" onclick="verVista('${k}')">${n}</button>`).join("")}</div></div>
  <div id="gv">${calc.vista==="equipo"?`<div id="eq"></div>`:calc.vista==="juego"?pintarJuego(c,x):calc.vista==="porque"?pintarPorque(c,x):pintarTalentos(x)}</div>`;
}
function verVista(v){calc.vista=v;pintar();const b=$(".cbar");if(b.getBoundingClientRect().top<=0) $("#gt").scrollIntoView()}
function pintarJuego(c,x){
  const b=x.b, e=c.especs.find(y=>y.id===x.e), li=(t,l,o)=>l?.length?`<div class="eb"><h4>${t}</h4><${o?"ol":"ul"}>${l.map(z=>`<li>${tx(z)}</li>`).join("")}</${o?"ol":"ul"}></div>`:"";
  const otra=x.m==="otras", pvp=["bg","mundo","leveo_pvp"].includes(x.m), P=x.m==="bg"?c.pvp_bg:c.pvp_mundo;
  return `<section class="espec"><p>${esIA(b)?etq("ia"):/Codex/.test(b.fuente||"")?etq("op","en parte"):etq("fuente")} <span class="small">${esc(b.fuente)}</span></p>
    ${b.aviso?`<div class="note2">${esc(b.aviso)}</div>`:""}
    ${otra?`<div class="box"><b>Talentos clave:</b> ${tx(b.clave)}</div><p>${tx(b.por_que)}</p>`:`<div class="ebs">${pvp&&state.pvp?"":li("Apertura",b.apertura)}${li("Prioridad",b.prioridad,true)}${li("Contra varios",b.area)}</div>`}
    ${alSesenta(c,x)}${x.m.startsWith("leveo")&&c.leveo_trucos?`<div class="eb"><h4>Trucos para subir</h4><ul>${c.leveo_trucos.lista.map(z=>`<li>${tx(z)}</li>`).join("")}</ul><p class="small">${esc(c.leveo_trucos.fuente)}</p></div>`:""}${b.juego_auto?`<p class="small">${etq("calc")} ${esc(b.juego_auto)}</p>`:""}${b.nota?`<p class="small">${tx(b.nota)}</p>`:""}</section>${pvp?pintarFicha(c,x):""}${pintarUso(c.id,x)}
  <section class="espec"><h3>Errores típicos</h3><ul class="tips">${e.errores.map(z=>`<li>${tx(z)}</li>`).join("")}</ul></section>
  ${pvp?`<section class="espec"><h3>${x.m==="bg"?"El "+esc(c.nombre.toLowerCase())+" en campos de batalla":"Cómo ganar fuera"}</h3><p>${tx(P.resumen)}</p>${P.consejos?`<ul class="tips">${P.consejos.map(z=>`<li>${tx(z)}</li>`).join("")}</ul>`:`<div class="box"><b>Tier y debilidades:</b> ${tx(P.tiers)}</div>`}
    ${c.guia_pvp?`<p><a href="#${c.id}/guia_pvp" onclick="ir(null,'guia_pvp');return false">${esc(c.guia_pvp.titulo)}</a>: formas, control, curas, errores y campos de batalla.</p>`:""}
    <p class="small">Más: <a href="#${c.id}/enfrentamientos" onclick="ir(null,'enfrentamientos');return false">cómo ganar a cada clase</a>, <a href="#${c.id}/macros" onclick="ir(null,'macros');return false">macros</a> y <a href="#general/consumibles" onclick="ir('general','consumibles');return false">consumibles</a>.</p></section>`:""}`;
}
function cargarRuta(id){
  const T=talentosDe(calc.clase);
  calc.msg="";calc.sel=null;
  if(id?.startsWith("x-")){
    const o=[...id.slice(2)].map(ch=>ABC.indexOf(ch));
    if(o.length&&legal(T,o)){calc.ruta="x";calc.modo="mia";calc.orden=o;return}
    calc.msg="Ese enlace no vale con los talentos actuales; elige una build de la lista.";
  }
  const x=buscarRuta(calc.clase,id);
  if(!x||!x.L&&!x.B){soltar();return}
  calc.espec=x.e;calc.modo=x.m;calc.ruta=x.id;calc.orden=ordenDe(calc.clase,x.id);
}
function abrirCalc(id,nivel,vista){ // desde la URL o un botón; sin nada, lo último que elegiste tú en esa clase (nunca una build puesta por la web)
  parar();calc.clase=state.clase;calc.espec=calc.modo=null;soltar();
  const c=state.clases[calc.clase];
  if(id&&c.especs.some(e=>e.id===id)){calc.espec=id;if(MODOS[nivel]||nivel==="mia") calc.modo=nivel;nivel=null}
  else if(id) cargarRuta(id);
  else try{const [e,m,r]=JSON.parse(guardado("codex-guia-"+calc.clase)||"[]"); if(c.especs.some(x=>x.id===e)){calc.espec=e;if(r) cargarRuta(r); else if(MODOS[m]) calc.modo=m}}catch(e){}
  if(id&&!calc.espec){const g=[0,0,0],T=talentosDe(calc.clase);calc.orden.forEach(i=>g[T[i].a]++);calc.espec=c.especs.find(x=>x.nombre===state.arboles.clases[calc.clase][g.indexOf(Math.max(...g))].nombre)?.id||null;if(!calc.orden.length) calc.espec=null}
  if(calc.espec&&calc.modo&&!calc.ruta&&!["otras","mia"].includes(calc.modo)){const l=rutasDe(calc.clase).filter(x=>x.e===calc.espec&&x.m===calc.modo);if(l.length===1) cargarRuta(l[0].id)}
  if(calc.modo==="mia"&&!calc.ruta) calc.ruta="x";
  if(["talentos","juego","equipo","porque"].includes(vista)) calc.vista=vista;
  const n=parseInt(nivel||guardado("codex-nivel-"+calc.clase)||60,10);
  calc.nivel=Math.min(60,Math.max(1,n||60));
}
const idRuta=()=>calc.ruta==="x"&&calc.orden.length?"x-"+calc.orden.map(i=>ABC[i]).join(""):calc.ruta;
const hashCalc=()=>`#${calc.clase}/guia${calc.ruta&&(calc.ruta!=="x"||calc.orden.length)?`/${idRuta()}/${calc.nivel}/${calc.vista}`:calc.espec?`/${calc.espec}${calc.modo?"/"+calc.modo:""}`:""}`;
const visibles=()=>calc.orden.slice(0,Math.max(0,calc.nivel-9));
function verEnArbol(id){state.sec="guia";calc.vista="talentos";abrirCalc(id);recordar();pintarTabs();pintar();$("#gt")?.scrollIntoView({block:"start"})}

function ponNivel(n){calc.nivel=Math.min(60,Math.max(1,n));calc.msg="";guardado("codex-nivel-"+calc.clase,calc.nivel);refrescar()}
function parar(){clearInterval(calc.timer);calc.timer=null}
function animar(){
  if(calc.timer){parar();refrescar();return}
  if(calc.nivel>=60) calc.nivel=9;
  calc.timer=setInterval(()=>{if(state.sec!=="guia"){parar();return} if(calc.nivel>=59) parar(); ponNivel(calc.nivel+1)},180);
}
function tocar(i,quitar){
  parar();const antes=calc.ruta;tocar2(i,quitar);
  if(antes!==calc.ruta){calc.modo="mia";pintar()} // has cambiado una build de la guía: ahora es la tuya
}
function tocar2(i,quitar){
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
function vaciar(){parar();calc.orden=[];calc.ruta="x";calc.modo="mia";calc.nivel=10;calc.msg="Árbol vacío. Toca un talento para poner el primer punto.";calc.sel=null;pintar()}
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
function pintarTalentos(x){
  const L=x?.L, propio=x&&(x.B||/[Oo]rden[^·]*Codex/.test(x.b.fuente||"")||L?.tramos.some(t=>t.detalle?.some(d=>d.codex)));
  const notas=(L?.tramos||[]).flatMap(t=>[t.por_que,t.nota].filter(Boolean).map(z=>[t.niveles,z]));
  return `<p class="etqs">${etq("ok","se puede poner en el juego")}${x?` ${esIA(x.b)?etq("ia","hecha por la IA de Codex: mira «Por qué»"):etq("fuente",(x.b.arbol_de||L?.fuente||x.b.fuente||"").replace(/^Árbol: |^Ruta: /,"").split(" · ")[0])}${medidaDe(calc.clase,x)?" "+etq("sim","daño medido: mira «Por qué»"):""}${propio?" "+etq("op",x.B?"el orden lo pone una regla de Codex":"parte del orden es de Codex"):""}`:""}</p>
  <div class="cacc"><button class="stab" id="cquitar" onclick="calc.quitar=!calc.quitar;refrescar()">Quitar puntos</button>
    <button class="stab" onclick="vaciar()">Empezar de cero</button><button class="stab" onclick="copiarEnlace()">Copiar enlace</button>
    <span class="small">${tactil?"Toca un talento para poner un punto.":"Clic pone un punto, clic derecho lo quita. Pasa el ratón para ver qué hace (rango 1)."} Si tocas una ruta, sigues tú desde el nivel que estés viendo.</span></div>
  <svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>${[0,1].map(k=>`<marker id="fl${k}" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L6 3L0 6z" fill="${k?"#f0d48c":"#5b5145"}"/></marker>`).join("")}</defs></svg>
  <div class="arboles" id="carb">${esqueleto()}</div>
  <h3>Orden punto a punto</h3><div id="clista"></div>
  ${notas.length?`<details><summary>Por qué este orden</summary>${notas.map(([n,z])=>`<p class="small"><b>${esc(n)}</b> ${tx(z)}</p>`).join("")}</details>`:""}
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
  if(state.sec!=="guia"||!$("#cnum")) return;
  const T=talentosDe(calc.clase), v=visibles(), r=contar(T,v), disp=Math.max(0,calc.nivel-9);
  const sig=calc.orden[v.length], ult=v.length===disp?v[v.length-1]:undefined;
  $("#cnum").textContent=calc.nivel; $("#cniv").value=calc.nivel; $("#cniv").setAttribute("aria-valuetext",`Nivel ${calc.nivel}`);
  const pl=$("#cplay"); pl.textContent=calc.timer?"❚❚":"▶"; pl.setAttribute("aria-label",calc.timer?"Parar":"Ver cómo se llena del 10 al 60");
  const rep=[0,0,0]; T.forEach((t,i)=>rep[t.a]+=r[i]);
  let s=`<b class="rep">${rep.join(" / ")}</b> `;
  if(calc.nivel<10) s+=`Los talentos empiezan a nivel 10. ${sig!==undefined?`El primero será <b>${esc(nom(T[sig].n))}</b>.`:""}`;
  else if(v.length<disp) s+=`Te ${disp-v.length===1?"queda 1 punto":`quedan ${disp-v.length} puntos`} por poner.`;
  else s+=(ult!==undefined?`Ahora: <b>${esc(nom(T[ult].n))} ${r[ult]}/${T[ult].max}</b>. `:"")+(sig!==undefined?`A nivel ${calc.nivel+1}: <b>${esc(nom(T[sig].n))} ${r[sig]+1}/${T[sig].max}</b>.`:calc.nivel===60?"Build completa.":"");
  if(calc.msg) s+=`<div class="cmsg">${esc(calc.msg)}</div>`;
  else if(tactil&&calc.sel!==null){const t=T[calc.sel];s+=`<div class="cinfo">${esc(t.n)}${nombreEs(t.n)?` (${esc(nombreEs(t.n))})`:""} · <a href="https://www.wowhead.com/forever/es/spell=${t.id}" target="_blank" rel="noopener">qué hace</a></div>`}
  $("#csig").innerHTML=s;
  clearTimeout(calc.h);calc.h=setTimeout(()=>{if(state.sec==="guia") history.replaceState(null,"",hashCalc())},250);
  if($("#eq")) pintarEquipo();
  if(!$("#carb")) return;
  $("#cquitar").setAttribute("aria-selected",calc.quitar); $("#cquitar").setAttribute("aria-pressed",calc.quitar);
  [0,1,2].forEach(k=>{$("#cpt"+k).textContent=rep[k];$("#cfl"+k).innerHTML=flechas(T,r,k)});
  T.forEach((t,i)=>{const b=$("#tal"+i), ok=!pega(T,r,i);
    b.className="tal "+(r[i]>=t.max?"max":r[i]?"con":ok?"libre":"no")+(i===ult?" ult":"")+(i===sig?" sig":"");
    b.querySelector(".rg").textContent=`${r[i]}/${t.max}`;
    b.setAttribute("aria-label",`${t.n}${nombreEs(t.n)?` (${nombreEs(t.n)})`:""}, ${r[i]} de ${t.max}`);});
  // lista: agrupa puntos seguidos del mismo talento
  const g=[],ac=T.map(()=>0); calc.orden.forEach((i,k)=>{ac[i]++;const u=g[g.length-1]; if(u&&u.i===i){u.b=k+10;u.r2=ac[i]}else g.push({i,a:k+10,b:k+10,r1:ac[i],r2:ac[i]})});
  $("#clista").innerHTML=`<ol class="clis">${g.map(x=>`<li class="${calc.nivel>x.b?"ya":calc.nivel>=x.a?"aqui":""}"><button onclick="parar();ponNivel(${x.b})"><span class="dl">${x.a===x.b?x.a:x.a+"-"+x.b}</span><span>${tx(T[x.i].n)}</span><span class="dr">${x.r1===x.r2?x.r2:x.r1+"→"+x.r2}/${T[x.i].max}</span></button></li>`).join("")}</ol>`;
}
