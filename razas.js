// Razas por clase (data/razas.json): orden por puntos de tres listas publicadas; ★ la mejor.
const ACT_R=[["pve","PvE: banda y mazmorras"],["pvp","PvP: BG y mundo"],["leveo","Leveo"]];
function ordenRazas(cid,b,act){
  const Z=state.razas, C=Z.clases[cid], disp=C[b];
  if(act==="leveo"){const t={S:3,A:2,B:1};return disp.map(r=>({r,p:t[Z.leveo[r]],tier:Z.leveo[r],n:0,pri:0})).sort((x,y)=>y.p-x.p||disp.indexOf(x.r)-disp.indexOf(y.r));}
  const P=Object.fromEntries(disp.map(r=>[r,{r,p:0,n:0,pri:0}])), L=C[act]||{}, gen=Z.general[act], t={S:3,A:2,B:1};
  for(const [s,F] of Object.entries(L)) (F[b]||[]).forEach((g,i)=>g.forEach(r=>{P[r].p+=i===0?3:i===1?2:1;P[r].n++;if(!i)P[r].pri++;}));
  return Object.values(P).sort((x,y)=>y.p-x.p||t[gen[y.r]]-t[gen[x.r]]);
}
function pintarRazas(cid){
  const Z=state.razas, C=Z.clases[cid], nf=act=>Object.values(C[act]||{}).length;
  const lista=(b,act)=>{const O=ordenRazas(cid,b,act), top=O[0].p;
    return `<ol class="rz">${O.map(o=>{const z=Z.razas[o.r], best=o.p>0&&o.p===top;
      const det=act==="leveo"?`Nivel ${o.tier} para subir de nivel`:o.pri?`1.ª en ${o.pri} de ${nf(act)} listas`:o.p?`Aparece en ${o.n} de ${nf(act)} listas, sin ir 1.ª`:"Ninguna lista la propone";
      return `<li class="${best?"best":o.p||act==="leveo"?"":"nadie"}"><div><b>${esc(z.n)}</b>${best?` <span class="pn ok">★ Mejor</span>`:""}</div>${act!=="leveo"?`<div class="small">${tx(z[act])}</div>`:""}<div class="small rzd">${det}</div></li>`}).join("")}</ol>`};
  const bando=(b,n)=>`<h3>${n}</h3><div class="rzg">${ACT_R.map(([a,t])=>`<div class="card"><h4>${t}</h4>${lista(b,a)}</div>`).join("")}</div>`;
  return `<p>${esc(Z.intro)}</p>${bando("A","Alianza")}${bando("H","Horda")}
    <div class="box"><b>${esc(state.clases[cid].nombre)}:</b> ${tx(C.nota)}</div>
    ${Z.notas.map(x=>`<p class="small">${tx(x)}</p>`).join("")}
    <h3>Cómo está hecho</h3><p class="small">${esc(Z.metodo)}</p>
    <ul class="tips">${Z.fuentes.map(f=>`<li><a href="${esc(f.url)}" target="_blank" rel="noopener">${esc(f.autor)}: ${esc(f.titulo)}</a> · ${fmtFecha(f.fecha)}</li>`).join("")}</ul>`;
}
