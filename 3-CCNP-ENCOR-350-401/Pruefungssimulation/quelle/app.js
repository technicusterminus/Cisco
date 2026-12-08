const KEY='encor_sim';
let POOL=BUILTIN,Q,DOM,WEIGHT;
const app=document.getElementById('app');
let S=null,timer=null;
const shuffle=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const rich=s=>esc(s).replace(/&lt;(\/?)(code|b)&gt;/g,'<$1$2>').replace(/`([^`]+)`/g,'<code>$1</code>');
function lsGet(k){try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}}
function lsSet(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}
const typ=q=>q.t||'choice';
const qid=q=>{let h=5381;const s=(q.q||'')+'|'+(q.x||'');for(let i=0;i<s.length;i++)h=((h<<5)+h+s.charCodeAt(i))|0;return (h>>>0).toString(36)};
const poolKey=()=>KEY+(POOL===BUILTIN?'':'_custom');
const objOf=q=>q.z||null;
const objName=z=>(OBJ[z]&&OBJ[z].n)||'';
function usePool(p){POOL=p;Q=p.questions;DOM=p.domains||{1:'Alle Fragen'};WEIGHT=p.weights||null;}
usePool(BUILTIN);

// ---------- Lernstand: Leitner-Kästen je Frage ----------
// b = Kasten 0–5, due = fällig ab (ms), n = Versuche, r = davon richtig, l = letztes Ergebnis (0–1)
const BOX_DAYS=[0,1,3,7,16,35];
const stats=()=>lsGet(poolKey()+'_stat')||{};
function record(q,score){const st=stats(),id=qid(q),s=st[id]||{b:0,due:0,n:0,r:0,l:0};
  s.n++;s.r+=score;s.l=score;
  if(score>=1){s.b=Math.min(5,s.b+1);s.due=Date.now()+BOX_DAYS[s.b]*864e5}else{s.b=0;s.due=Date.now()}
  st[id]=s;lsSet(poolKey()+'_stat',st);
  let w=lsGet(poolKey()+'_wrong')||[];if(score>=1)w=w.filter(x=>x!==id);else if(!w.includes(id))w.push(id);lsSet(poolKey()+'_wrong',w);}
function objStats(){const st=stats(),o={};
  for(const q of Q){const z=objOf(q);if(!z)continue;o[z]=o[z]||{n:0,seen:0,acc:0};o[z].n++;
    const s=st[qid(q)];if(s){o[z].seen++;o[z].acc+=s.l}}
  for(const z in o)o[z].p=o[z].seen?o[z].acc/o[z].seen:null;
  return o;}
function readiness(){const o=objStats();let w=0,sum=0,seen=0,all=0;
  for(const z in o){all+=o[z].n;seen+=o[z].seen;if(o[z].p===null)continue;const d=z[0],g=(WEIGHT&&WEIGHT[d]||1)/Object.keys(o).filter(x=>x[0]===d).length;w+=g;sum+=g*o[z].p}
  return{p:w?sum/w:null,seen,all};}
function weakest(k){const o=objStats();return Object.keys(o).filter(z=>o[z].seen>=2).sort((a,b)=>o[a].p-o[b].p).slice(0,k);}

// ---------- Startseite ----------
function home(){clearInterval(timer);S=null;
  const wrong=(lsGet(poolKey()+'_wrong')||[]).filter(id=>Q.some(q=>qid(q)===id));
  const st=stats(),now=Date.now(),due=Q.filter(q=>{const s=st[qid(q)];return s&&s.due<=now&&s.n>0}).length;
  const custom=POOL!==BUILTIN,examN=Math.min(POOL.examN||60,Q.length),examSec=custom?Math.round(examN*(BUILTIN.examSec/BUILTIN.examN)):POOL.examSec;
  const nDD=Q.filter(q=>['order','match'].includes(typ(q))).length,nX=Q.filter(q=>q.x).length,nSim=Q.filter(q=>typ(q)==='sim').length;
  const hasObj=Q.some(q=>q.z);
  let h=`<h1>${esc(POOL.title)}</h1><p class="sub">${Q.length} Fragen${nX?`, davon ${nX} mit Exhibit`:''}${nDD?`, ${nDD} zum Ordnen oder Zuordnen`:''}${nSim?` und ${nSim} Simlets mit Konsole`:''}. Läuft offline im Browser.</p>`;
  if(custom)h+=`<div class="card"><b>Eigener Fragenpool geladen.</b> <span class="sub">Ergebnisse und Lernstand werden getrennt vom eingebauten Pool gespeichert.</span><div class="nav"><button class="sec" onclick="usePool(BUILTIN);home()">Zurück zum eingebauten Pool</button></div></div>`;
  const rd=readiness();
  if(hasObj&&rd.seen){const wk=weakest(5),o=objStats();
    h+=`<div class="card"><h2>Dein Stand</h2><div class="stand"><div><div class="big ${rd.p>=.8?'pass':'fail'}">${Math.round(100*rd.p)} %</div><div class="sub">gewichtete Trefferquote nach Prüfungsgewicht</div></div>
    <div><div class="big">${rd.seen}<span class="sub"> / ${rd.all}</span></div><div class="sub">Fragen schon bearbeitet</div></div></div>
    <p class="sub">${rd.seen<rd.all*0.6?'Die Schätzung wird belastbar, wenn du mindestens 60 % des Pools bearbeitet hast.':rd.p>=.85?'Stabil über 85 % bei großer Abdeckung: Das spricht für Prüfungsreife.':'Arbeite zuerst die schwächsten Lernziele ab, dann eine neue Prüfung.'}</p>`;
    if(wk.length){h+=`<div class="hint">Schwächste Lernziele</div><table>`+wk.map(z=>`<tr><td><b>${z}</b> ${esc(objName(z))}</td><td style="width:90px">${Math.round(100*o[z].p)} %</td><td style="width:90px"><button class="sec small" onclick="start('obj','${z}')">Üben</button></td></tr>`).join('')+`</table>`}
    h+=`</div>`;}
  h+=`<div class="card modes"><h2>Prüfung</h2>
  <button onclick="start('exam')">Prüfung (${examN} Fragen, ${Math.round(examSec/60)} Minuten)<small>${WEIGHT?'Auswahl nach Domänengewicht':'Zufallsauswahl'}, mit Simlets, Auswertung je Lernziel am Ende</small></button>
  <label class="tog"><input type="checkbox" id="strict" ${lsGet(KEY+'_strict')?'checked':''} onchange="lsSet(KEY+'_strict',this.checked)"> Wie bei Pearson VUE: kein Zurückblättern, keine Markierungen</label>
  <button class="sec" onclick="start('all')">Alle Fragen (${Q.length})<small>Komplettdurchlauf unter Zeitdruck</small></button>
  <h2 style="margin-top:18px">Lernen mit sofortigem Feedback</h2>`;
  if(due)h+=`<button onclick="start('due')">Fällige Wiederholungen (${due})<small>Lernkarten-Prinzip: richtig beantwortete Fragen kommen nach 1, 3, 7, 16 und 35 Tagen wieder, falsche sofort</small></button>`;
  if(hasObj&&weakest(5).length)h+=`<button onclick="start('weak')">Schwächste Lernziele (20 Fragen)<small>Mischung aus deinen fünf schwächsten Lernzielen: ${weakest(5).join(', ')}</small></button>`;
  if(wrong.length)h+=`<button class="sec" onclick="start('wrong')">Falsch beantwortete wiederholen (${wrong.length})<small>Jede Frage verschwindet von der Liste, sobald du sie richtig beantwortest</small></button>`;
  h+=`<button class="sec" onclick="start('new')">Noch nie bearbeitete Fragen (${Q.filter(q=>!st[qid(q)]).length})<small>Für die erste Runde durch den Pool</small></button>`;
  if(nSim)h+=`<button class="sec" onclick="start('sim')">Simlets (${nSim})<small>Konsole mit echten show-Ausgaben, mehrere Fragen zu einer Topologie</small></button>`;
  if(nDD)h+=`<button class="sec" onclick="start('dd')">Ordnen und Zuordnen (${nDD})<small>Nur die Drag-and-drop-Fragen</small></button>`;
  if(nX)h+=`<button class="sec" onclick="start('ex')">Exhibits (${nX})<small>Nur Fragen mit Ausgaben, Konfigurationen oder Code</small></button>`;
  for(const d of Object.keys(DOM)){const n=Q.filter(q=>String(q.d||1)===d).length;if(n)h+=`<button class="sec" onclick="start('practice','${d}')">${Object.keys(DOM).length>1?`Domäne ${d}: `:''}${esc(DOM[d])}<small>${n} Fragen${WEIGHT&&WEIGHT[d]?` · Gewicht ${WEIGHT[d]} %`:''}</small></button>`}
  if(hasObj){const o=objStats();h+=`<details class="objs"><summary>Nach Lernziel üben (${Object.keys(o).length} Lernziele)</summary><table>`+
    Object.keys(o).sort((a,b)=>a.localeCompare(b,'de',{numeric:true})).map(z=>`<tr><td><b>${z}</b> ${esc(objName(z))}</td><td style="width:70px">${o[z].n} Fr.</td><td style="width:80px">${o[z].p===null?'–':Math.round(100*o[z].p)+' %'}</td><td style="width:80px"><button class="sec small" onclick="start('obj','${z}')">Üben</button></td></tr>`).join('')+`</table></details>`}
  h+=`</div>`;
  const hist=lsGet(poolKey()+'_hist')||[];
  if(hist.length){h+=`<div class="card"><h2>Letzte Ergebnisse</h2><table><tr><th>Datum</th><th>Modus</th><th>Ergebnis</th></tr>`+hist.slice(-6).reverse().map(x=>`<tr><td>${esc(x.t)}</td><td>${esc(x.m)}</td><td>${x.r} von ${x.n} (${x.p} %)</td></tr>`).join('')+`</table></div>`}
  h+=`<div class="card"><h2>Eigene Fragen und Lernstand</h2><p class="sub" style="margin:0">Der Player lädt jeden Fragenpool im JSON-Format dieser Simulation. Das Format steht in der README. Den Lernstand kannst du sichern und auf einem anderen Gerät wieder einlesen.</p>
  <div class="nav"><button class="sec" onclick="document.getElementById('file').click()">Fragenpool laden (JSON)</button><button class="sec" onclick="exportPool()">Pool als JSON speichern</button><button class="sec" onclick="exportStand()">Lernstand sichern</button><button class="sec" onclick="document.getElementById('stand').click()">Lernstand einlesen</button></div><div id="msg" class="sub" style="margin-top:8px"></div></div>`;
  h+=`<p class="sub">Eigene Übungsfragen im Stil der Prüfung, keine Original-Prüfungsfragen. Die Bestehensgrenze der echten Prüfung veröffentlicht Cisco nicht (Richtwert etwa 82 %); hier gilt 80 % als Orientierung.</p>`;
  app.innerHTML=h;}

// ---------- Eigene Pools und Lernstand ----------
function validate(p){const qs=Array.isArray(p)?p:p&&p.questions;if(!Array.isArray(qs)||!qs.length)throw new Error('Keine Fragen gefunden. Erwartet wird ein Array oder ein Objekt mit "questions".');
  const ch=(q,n)=>{if(!Array.isArray(q.o)||q.o.length<2)throw new Error(`${n}: "o" braucht mindestens zwei Antworten.`);if(!Array.isArray(q.c)||!q.c.length||q.c.some(c=>!(c>=0&&c<q.o.length)))throw new Error(`${n}: "c" muss gültige Indizes der richtigen Antworten enthalten.`)};
  qs.forEach((q,i)=>{const n=`Frage ${i+1}`;if(!q.q)throw new Error(`${n}: Feld "q" fehlt.`);const t=typ(q);
    if(t==='choice')ch(q,n);
    else if(t==='order'){if(!Array.isArray(q.o)||q.o.length<2)throw new Error(`${n}: "o" braucht mindestens zwei Elemente in richtiger Reihenfolge.`)}
    else if(t==='match'){if(!Array.isArray(q.l)||!Array.isArray(q.o)||!Array.isArray(q.c)||q.c.length!==q.l.length||q.c.some(c=>!(c>=0&&c<q.o.length)))throw new Error(`${n}: Zuordnung braucht "l", "o" und für jedes Element in "l" einen Index in "c".`)}
    else if(t==='sim'){if(!q.dev||!Object.keys(q.dev).length)throw new Error(`${n}: Simlet braucht "dev" mit mindestens einem Gerät.`);if(!Array.isArray(q.s)||!q.s.length)throw new Error(`${n}: Simlet braucht Teilfragen in "s".`);q.s.forEach((s,k)=>ch(s,`${n}, Teilfrage ${k+1}`))}
    else throw new Error(`${n}: unbekannter Typ "${t}".`);});
  if(Array.isArray(p))p={questions:p};
  return{title:p.title||'Eigener Fragenpool',domains:p.domains||null,weights:p.weights||null,examN:p.examN||60,questions:qs};}
document.getElementById('file').addEventListener('change',e=>{const f=e.target.files[0];if(!f)return;const r=new FileReader();
  r.onload=()=>{try{const p=validate(JSON.parse(r.result));if(!p.domains){const ds=[...new Set(p.questions.map(q=>String(q.d||1)))];p.domains=Object.fromEntries(ds.map(d=>[d,ds.length>1?'Domäne '+d:'Alle Fragen']))}usePool(p);home();}
    catch(err){home();document.getElementById('msg').textContent='Konnte die Datei nicht laden: '+err.message}};
  r.readAsText(f,'utf-8');e.target.value='';});
document.getElementById('stand').addEventListener('change',e=>{const f=e.target.files[0];if(!f)return;const r=new FileReader();
  r.onload=()=>{try{const d=JSON.parse(r.result);if(!d||!d.stat)throw new Error('keine Lernstand-Datei');lsSet(poolKey()+'_stat',d.stat);lsSet(poolKey()+'_wrong',d.wrong||[]);lsSet(poolKey()+'_hist',d.hist||[]);home();document.getElementById('msg').textContent='Lernstand eingelesen.'}
    catch(err){home();document.getElementById('msg').textContent='Konnte den Lernstand nicht lesen: '+err.message}};
  r.readAsText(f,'utf-8');e.target.value='';});
function download(name,obj){const b=new Blob([JSON.stringify(obj,null,1)],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(b);
  a.download=name;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500);}
function exportPool(){download((POOL===BUILTIN?'encor':'fragenpool')+'-fragen.json',{title:POOL.title,domains:POOL.domains,weights:POOL.weights,examN:POOL.examN,questions:Q});}
function exportStand(){download('encor-lernstand.json',{stat:stats(),wrong:lsGet(poolKey()+'_wrong')||[],hist:lsGet(poolKey()+'_hist')||[]});}

// ---------- Ablauf ----------
function pickExam(n){if(!WEIGHT)return shuffle(Q).slice(0,n);
  // Simlets zählen wie in der Prüfung mit, aber höchstens drei pro Lauf
  const sims=shuffle(Q.filter(q=>typ(q)==='sim')).slice(0,3),rest=Q.filter(q=>typ(q)!=='sim');let qs=[...sims];
  for(const d in WEIGHT){const want=Math.round(n*WEIGHT[d]/100)-sims.filter(q=>String(q.d)===d).length;qs.push(...shuffle(rest.filter(q=>String(q.d)===d)).slice(0,Math.max(0,want)))}
  return shuffle(qs);}
function start(mode,arg){
  let qs;const custom=POOL!==BUILTIN,examN=Math.min(POOL.examN||60,Q.length),st=stats();
  if(mode==='exam')qs=pickExam(examN);
  else if(mode==='all')qs=shuffle(Q);
  else if(mode==='wrong'){const w=lsGet(poolKey()+'_wrong')||[];qs=shuffle(Q.filter(q=>w.includes(qid(q))))}
  else if(mode==='due'){const now=Date.now();qs=shuffle(Q.filter(q=>{const s=st[qid(q)];return s&&s.n>0&&s.due<=now}))}
  else if(mode==='new')qs=shuffle(Q.filter(q=>!st[qid(q)])).slice(0,30);
  else if(mode==='weak'){const wk=weakest(5);qs=shuffle(Q.filter(q=>wk.includes(q.z))).slice(0,20)}
  else if(mode==='obj')qs=shuffle(Q.filter(q=>q.z===arg));
  else if(mode==='sim')qs=shuffle(Q.filter(q=>typ(q)==='sim'));
  else if(mode==='dd')qs=shuffle(Q.filter(q=>['order','match'].includes(typ(q))));
  else if(mode==='ex')qs=shuffle(Q.filter(q=>q.x));
  else qs=shuffle(Q.filter(q=>String(q.d||1)===String(arg)));
  if(!qs.length){home();return}
  qs=qs.map(q=>{const t=typ(q);
    if(t==='choice')return{...q,order:shuffle(q.o.map((_,i)=>i))};
    if(t==='order')return{...q};
    if(t==='sim')return{...q,sorder:q.s.map(s=>shuffle(s.o.map((_,i)=>i)))};
    return{...q,lorder:shuffle(q.l.map((_,i)=>i)),porder:shuffle(q.o.map((_,i)=>i))}});
  const ans=qs.map(q=>{const t=typ(q);if(t==='choice')return[];
    if(t==='sim')return q.s.map(()=>[]);
    if(t==='order'){let a;do{a=shuffle(q.o.map((_,i)=>i))}while(q.o.length>1&&a.every((v,i)=>v===i));return a}
    return q.l.map(()=>null)});
  const per=BUILTIN.examSec/BUILTIN.examN;
  const left=mode==='exam'?(custom?Math.round(qs.length*per):POOL.examSec):mode==='all'?Math.round(qs.length*per):0;
  const practice=!['exam','all'].includes(mode);
  const strict=!practice&&!!lsGet(KEY+'_strict');
  S={mode,arg,practice,strict,qs,i:0,ans,touched:qs.map(()=>false),done:qs.map(()=>false),flag:qs.map(()=>false),con:qs.map(()=>null),left,sel:null,review:false};
  clearInterval(timer);
  if(S.left)timer=setInterval(()=>{S.left--;const e=document.getElementById('clock');if(e)e.textContent=fmt(S.left);if(S.left<=0){clearInterval(timer);finish()}},1000);
  render();}
const fmt=s=>`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;
function answered(i){const q=S.qs[i],t=typ(q);if(t==='choice')return S.ans[i].length>0;if(t==='order')return S.touched[i];
  if(t==='sim')return S.ans[i].every(a=>a.length>0);return S.ans[i].every(x=>x!==null);}
const subOk=(s,a)=>a.length===s.c.length&&s.c.every(x=>a.includes(x));
function score(i){const q=S.qs[i],a=S.ans[i],t=typ(q);
  if(t==='choice')return subOk(q,a)?1:0;
  if(t==='order')return S.touched[i]&&a.every((v,k)=>v===k)?1:0;
  if(t==='sim')return q.s.filter((s,k)=>subOk(s,a[k])).length/q.s.length;
  return a.every((v,k)=>v===q.c[k])?1:0;}
const ok=i=>score(i)>=1;

function objLine(q){const z=objOf(q);if(!z||!OBJ[z])return'';
  const labs=OBJ[z].labs.map(([n,p])=>`<a href="${esc(p)}" target="_blank" rel="noopener">${n}</a>`).join(', ');
  return `<div class="obj">Lernziel <b>${z}</b> ${esc(objName(z))}${labs?` · Lab ${labs}`:''} · Anki <code>tag:Ziel::${z}</code></div>`;}

function render(){
  if(S.review)return renderReview();
  const q=S.qs[S.i],t=typ(q),locked=S.practice&&S.done[S.i];
  let h=`<div class="card"><div class="top"><span>Frage ${S.i+1} von ${S.qs.length}${q.z&&S.practice?` · ${q.z}`:Object.keys(DOM).length>1?` · Domäne ${q.d}`:''}${t==='sim'?' · Simlet':''}</span><span>${S.left?'⏱ <span id="clock">'+fmt(S.left)+'</span>':''}</span></div>
  <div class="q">${rich(q.q)}</div>${q.x?`<pre>${esc(q.x)}</pre>`:''}`;
  if(t==='choice')h+=renderChoice(q,locked);else if(t==='order')h+=renderOrder(q,locked);else if(t==='sim')h+=renderSim(q,locked);else h+=renderMatch(q,locked);
  if(locked){const sc=score(S.i);h+=`<div class="expl"><strong>${sc>=1?'Richtig.':t==='sim'?`${Math.round(sc*q.s.length)} von ${q.s.length} Teilfragen richtig.`:'Nicht ganz.'}</strong> ${rich(q.e||'')}${objLine(q)}</div>`}
  h+=`<div class="nav">`;
  if(!S.practice&&!S.strict)h+=`<button class="sec" ${S.i==0?'disabled':''} onclick="go(-1)">Zurück</button>`;
  if(S.practice&&!locked)h+=`<button onclick="check()" ${answered(S.i)?'':'disabled'}>Prüfen</button>`;
  if(S.i<S.qs.length-1&&(!S.practice||locked))h+=`<button onclick="go(1)">Weiter</button>`;
  if(!S.practice&&!S.strict)h+=`<button class="sec${S.flag[S.i]?' flagged':''}" onclick="toggleFlag()">${S.flag[S.i]?'⚑ Markiert':'⚐ Markieren'}</button>`;
  if(!S.practice&&S.i==S.qs.length-1)h+=`<button onclick="${S.strict?'confirmFinish()':'openReview()'}">${S.strict?'Abgeben':'Zur Übersicht'}</button>`;
  if(S.practice&&S.done.some(x=>x)&&(S.i<S.qs.length-1||locked))h+=`<button class="${S.i==S.qs.length-1?'':'sec'}" onclick="finish()">${S.i==S.qs.length-1?'Auswertung':'Beenden und auswerten'}</button>`;
  h+=`<button class="sec" onclick="if(confirm('Abbrechen? Der Lauf wird nicht gewertet.'))home()">Abbrechen</button></div></div>`;
  if(!S.practice&&!S.strict)h+=overview();
  app.innerHTML=h;
  if(!locked){if(t==='order')wireOrder();if(t==='match')wireMatch();}
  if(t==='sim')wireSim(locked);}
function overview(){return `<div class="card"><div class="hint">Übersicht: beantwortet ${S.qs.filter((_,i)=>answered(i)).length} von ${S.qs.length}${S.flag.some(x=>x)?`, markiert ${S.flag.filter(x=>x).length}`:''}</div><div class="grid">`+
    S.qs.map((_,i)=>`<button class="${answered(i)?'':'sec'}${S.flag[i]?' flagged':''}" style="${i==S.i&&!S.review?'outline:2px solid var(--acc)':''}" onclick="jump(${i})">${S.flag[i]?'⚑':''}${i+1}</button>`).join('')+`</div></div>`;}
function toggleFlag(){S.flag[S.i]=!S.flag[S.i];render();}
function openReview(){S.review=true;render();}
function renderReview(){const un=S.qs.map((_,i)=>i).filter(i=>!answered(i)),fl=S.qs.map((_,i)=>i).filter(i=>S.flag[i]);
  const list=(ix,label)=>ix.length?`<p><b>${label}:</b> ${ix.map(i=>`<button class="sec small" onclick="jump(${i})">${i+1}</button>`).join(' ')}</p>`:'';
  app.innerHTML=`<div class="card"><h2>Vor dem Abgeben</h2><div class="top"><span>${S.qs.length} Fragen</span><span>${S.left?'⏱ <span id="clock">'+fmt(S.left)+'</span>':''}</span></div>
  ${un.length||fl.length?list(un,'Unbeantwortet')+list(fl,'Markiert'):'<p>Alle Fragen sind beantwortet, keine ist markiert.</p>'}
  <div class="nav"><button class="sec" onclick="S.review=false;S.i=0;render()">Von vorn durchgehen</button><button onclick="confirmFinish()">Prüfung abgeben</button></div></div>`+overview();}

function renderChoice(q,locked){const multi=q.c.length>1;
  let h=`<div class="hint">${multi?`Wähle ${q.c.length} Antworten.`:'Wähle eine Antwort.'}</div>`;
  q.order.forEach(oi=>{const sel=S.ans[S.i].includes(oi);let cls='opt'+(sel?' sel':'');
    if(locked){if(q.c.includes(oi))cls='opt ok';else if(sel)cls='opt bad'}
    h+=`<label class="${cls}"><input type="${multi?'checkbox':'radio'}" name="a" ${sel?'checked':''} ${locked?'disabled':''} onchange="pick(${oi})"><span>${rich(q.o[oi])}</span></label>`});
  return h;}
function pick(oi){const q=S.qs[S.i],a=S.ans[S.i];if(q.c.length>1){const k=a.indexOf(oi);if(k>=0)a.splice(k,1);else a.push(oi)}else S.ans[S.i]=[oi];render();}

// Reihenfolge: Ziehen oder Pfeile
function renderOrder(q,locked){const a=S.ans[S.i];
  let h=`<div class="hint">Bring die Elemente in die richtige Reihenfolge: ziehen oder mit den Pfeilen verschieben.</div><ol class="ord" id="ord">`;
  a.forEach((v,k)=>{const cls=locked?(v===k?'ok':'bad'):'';
    h+=`<li draggable="${!locked}" data-k="${k}" class="${cls}"><span class="n">${k+1}.</span><span class="t">${rich(q.o[v])}</span>${locked?(v!==k?`<span class="right">gehört auf Platz ${v+1}</span>`:''):`<button class="sec" ${k==0?'disabled':''} onclick="mv(${k},-1)" aria-label="nach oben">↑</button><button class="sec" ${k==a.length-1?'disabled':''} onclick="mv(${k},1)" aria-label="nach unten">↓</button>`}</li>`});
  h+=`</ol>`;
  if(locked&&!ok(S.i))h+=`<div class="hint">Richtige Reihenfolge:</div><ol>${q.o.map(x=>`<li>${rich(x)}</li>`).join('')}</ol>`;
  return h;}
function mv(k,d){const a=S.ans[S.i],j=k+d;if(j<0||j>=a.length)return;[a[k],a[j]]=[a[j],a[k]];S.touched[S.i]=true;render();}
function wireOrder(){const ol=document.getElementById('ord');if(!ol)return;let from=null;
  ol.querySelectorAll('li').forEach(li=>{
    li.addEventListener('dragstart',e=>{from=+li.dataset.k;li.classList.add('drag');e.dataTransfer.effectAllowed='move';try{e.dataTransfer.setData('text/plain',String(from))}catch(_){}});
    li.addEventListener('dragend',()=>li.classList.remove('drag'));
    li.addEventListener('dragover',e=>{e.preventDefault();li.classList.add('over')});
    li.addEventListener('dragleave',()=>li.classList.remove('over'));
    li.addEventListener('drop',e=>{e.preventDefault();const to=+li.dataset.k;if(from===null||from===to)return;const a=S.ans[S.i];const [x]=a.splice(from,1);a.splice(to,0,x);S.touched[S.i]=true;render();});});}

// Zuordnung: Karte antippen, dann Feld antippen, oder ziehen
function renderMatch(q,locked){const a=S.ans[S.i];const reuse=q.o.length<q.l.length||q.reuse;
  let h=`<div class="hint">Ordne jedem Begriff links die passende Karte zu: ziehen, oder erst die Karte und dann das Feld antippen.${reuse?' Eine Karte kann mehrfach passen.':''}</div>`;
  if(!locked){const used=new Set(a.filter(x=>x!==null));
    h+=`<div class="pool" id="pool">${q.porder.filter(p=>reuse||!used.has(p)).map(p=>`<span class="chip${S.sel===p?' pick':''}" draggable="true" data-p="${p}">${rich(q.o[p])}</span>`).join('')||'<span class="hint">Alle Karten verteilt.</span>'}</div>`;}
  q.lorder.forEach(li=>{const v=a[li];let cls='zone';if(locked)cls+=v===q.c[li]?' ok':' bad';
    h+=`<div class="mrow"><div>${rich(q.l[li])}</div><div><div class="${cls}" data-l="${li}">${v===null?'<span class="ph">hier ablegen</span>':`<span class="chip" data-p="${v}" data-from="${li}">${rich(q.o[v])}</span>`}</div>${locked&&v!==q.c[li]?`<div class="right">richtig: ${rich(q.o[q.c[li]])}</div>`:''}</div></div>`});
  return h;}
function place(li,p){const q=S.qs[S.i],a=S.ans[S.i];const reuse=q.o.length<q.l.length||q.reuse;
  if(!reuse){const k=a.indexOf(p);if(k>=0)a[k]=null;}
  a[li]=p;S.sel=null;render();}
function wireMatch(){let drag=null;
  app.querySelectorAll('.chip').forEach(ch=>{
    ch.addEventListener('dragstart',e=>{drag={p:+ch.dataset.p,from:ch.dataset.from};try{e.dataTransfer.setData('text/plain',ch.dataset.p)}catch(_){}});
    ch.addEventListener('click',e=>{e.stopPropagation();if(ch.dataset.from!==undefined){S.ans[S.i][+ch.dataset.from]=null;S.sel=null;render();return}
      S.sel=S.sel===+ch.dataset.p?null:+ch.dataset.p;render();});});
  app.querySelectorAll('.zone').forEach(z=>{
    z.addEventListener('dragover',e=>{e.preventDefault();z.classList.add('over')});
    z.addEventListener('dragleave',()=>z.classList.remove('over'));
    z.addEventListener('drop',e=>{e.preventDefault();if(!drag)return;if(drag.from!==undefined)S.ans[S.i][+drag.from]=null;place(+z.dataset.l,drag.p);drag=null;});
    z.addEventListener('click',()=>{if(S.sel!==null)place(+z.dataset.l,S.sel);});});
  const pool=document.getElementById('pool');
  if(pool){pool.addEventListener('dragover',e=>e.preventDefault());pool.addEventListener('drop',e=>{e.preventDefault();if(drag&&drag.from!==undefined){S.ans[S.i][+drag.from]=null;drag=null;render()}});}}

// ---------- Simlets: Konsole mit festen Geräteausgaben und Teilfragen ----------
// Befehle dürfen wie in IOS abgekürzt werden: jedes Wort ist ein eindeutiger Anfang des Befehlsworts.
function conState(i){const q=S.qs[i];if(!S.con[i]){const d=Object.keys(q.dev)[0];S.con[i]={dev:d,log:{},hist:[],hp:0};for(const k in q.dev)S.con[i].log[k]=''}return S.con[i];}
// Schnittstellen wie in IOS: gi0/2 passt auf GigabitEthernet0/2, vl10 auf Vlan10
function wordOk(full,inp){if(full.startsWith(inp))return true;const re=/^([a-z-]+)([\d\/.:]+)$/,a=full.match(re),b=inp.match(re);return!!(a&&b&&a[1].startsWith(b[1])&&a[2]===b[2]);}
function resolveCmd(cmds,input){const w=input.trim().toLowerCase().split(/\s+/).filter(Boolean);if(!w.length)return{kind:'empty'};
  const hits=cmds.filter(c=>{const cw=c.toLowerCase().split(/\s+/);return cw.length===w.length&&cw.every((x,k)=>wordOk(x,w[k]))});
  if(hits.length===1)return{kind:'ok',cmd:hits[0]};
  const exact=hits.find(c=>c.toLowerCase().split(/\s+/).every((x,k)=>x===w[k]));if(exact)return{kind:'ok',cmd:exact};
  if(hits.length>1)return{kind:'amb'};
  if(cmds.some(c=>{const cw=c.toLowerCase().split(/\s+/);return cw.length>w.length&&w.every((x,k)=>wordOk(cw[k],x))}))return{kind:'inc'};
  return{kind:'bad'};}
function runCmd(i,input){const q=S.qs[i],c=conState(i),dev=q.dev[c.dev],cmds=Object.keys(dev),p=c.dev+'#';
  let out;const t=input.trim();
  if(t==='?'||t.endsWith(' ?')){const pre=t.replace(/\s*\?$/,'').toLowerCase().split(/\s+/).filter(Boolean);
    out=cmds.filter(x=>{const cw=x.toLowerCase().split(/\s+/);return pre.every((w,k)=>cw[k]&&wordOk(cw[k],w))}).join('\n')||'% Unrecognized command';}
  else if(/^(terminal|term)\s/.test(t.toLowerCase()))out='';
  else{const r=resolveCmd(cmds,t);
    out=r.kind==='ok'?dev[r.cmd]:r.kind==='amb'?`% Ambiguous command:  "${t}"`:r.kind==='inc'?'% Incomplete command.':r.kind==='empty'?'':`${' '.repeat(p.length)}^\n% Invalid input detected at '^' marker.\n\nIn dieser Übung verfügbar (Abkürzungen erlaubt, ? listet): ${cmds.length} Befehle`;}
  c.log[c.dev]+=`${p}${t}\n${out?out.replace(/\n?$/,'\n'):''}`;
  if(t){c.hist.push(t);c.hp=c.hist.length}}
function renderSim(q,locked){const c=conState(S.i);
  let h=`<div class="sim"><div class="devs">${Object.keys(q.dev).map(d=>`<button class="${d===c.dev?'':'sec'} small" onclick="simDev('${d}')">${esc(d)}</button>`).join('')}<span class="hint" style="margin:0 0 0 auto">Befehle abkürzbar, <code>?</code> listet die verfügbaren</span></div>
  <pre class="con" id="con">${esc(c.log[c.dev])}${esc(c.dev)}#</pre><input class="cli" id="cli" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Befehl, z. B. ${esc(Object.keys(q.dev[c.dev])[0])}" aria-label="Befehl für ${esc(c.dev)}"></div>`;
  q.s.forEach((s,k)=>{const multi=s.c.length>1,a=S.ans[S.i][k];
    h+=`<div class="subq"><div class="q">${k+1}. ${rich(s.q)}</div><div class="hint">${multi?`Wähle ${s.c.length} Antworten.`:'Wähle eine Antwort.'}</div>`;
    q.sorder[k].forEach(oi=>{const sel=a.includes(oi);let cls='opt'+(sel?' sel':'');
      if(locked){if(s.c.includes(oi))cls='opt ok';else if(sel)cls='opt bad'}
      h+=`<label class="${cls}"><input type="${multi?'checkbox':'radio'}" name="s${k}" ${sel?'checked':''} ${locked?'disabled':''} onchange="simPick(${k},${oi})"><span>${rich(s.o[oi])}</span></label>`});
    if(locked)h+=`<div class="expl">${rich(s.e||'')}</div>`;
    h+=`</div>`});
  return h;}
function simPick(k,oi){const s=S.qs[S.i].s[k],a=S.ans[S.i][k];if(s.c.length>1){const j=a.indexOf(oi);if(j>=0)a.splice(j,1);else a.push(oi)}else S.ans[S.i][k]=[oi];
  const y=window.scrollY;render();window.scrollTo(0,y);}
function simDev(d){conState(S.i).dev=d;const y=window.scrollY;render();window.scrollTo(0,y);const el=document.getElementById('cli');if(el)el.focus({preventScroll:true});}
function wireSim(){const con=document.getElementById('con'),cli=document.getElementById('cli');if(!cli)return;con.scrollTop=con.scrollHeight;
  cli.addEventListener('keydown',e=>{const c=conState(S.i);
    if(e.key==='Enter'){e.preventDefault();runCmd(S.i,cli.value);cli.value='';con.textContent=c.log[c.dev]+c.dev+'#';con.scrollTop=con.scrollHeight}
    else if(e.key==='ArrowUp'){e.preventDefault();if(c.hp>0){c.hp--;cli.value=c.hist[c.hp]}}
    else if(e.key==='ArrowDown'){e.preventDefault();if(c.hp<c.hist.length-1){c.hp++;cli.value=c.hist[c.hp]}else{c.hp=c.hist.length;cli.value=''}}});}

function check(){S.done[S.i]=true;record(S.qs[S.i],score(S.i));render();}
function go(d){S.i+=d;S.sel=null;render();window.scrollTo(0,0);}
function jump(i){S.review=false;S.i=i;S.sel=null;render();window.scrollTo(0,0);}
function confirmFinish(){const n=S.qs.filter((_,i)=>!answered(i)).length;if(n&&!confirm(`${n} Frage(n) sind unbeantwortet. Trotzdem abgeben?`))return;finish();}
function ansText(q,i){const a=S.ans[i],t=typ(q);
  if(t==='choice')return a.length?a.map(x=>rich(q.o[x])).join(' · '):'<em>keine</em>';
  if(t==='order')return S.touched[i]?a.map(x=>rich(q.o[x])).join(' → '):'<em>nicht sortiert</em>';
  if(t==='sim')return q.s.map((s,k)=>`${k+1}: ${a[k].length?a[k].map(x=>rich(s.o[x])).join(' · '):'<em>keine</em>'}`).join('<br>');
  return q.l.map((l,k)=>`${rich(l)}: ${a[k]===null?'–':rich(q.o[a[k]])}`).join(' · ');}
function rightText(q){const t=typ(q);
  if(t==='choice')return q.c.map(x=>rich(q.o[x])).join(' · ');
  if(t==='order')return q.o.map(rich).join(' → ');
  if(t==='sim')return q.s.map((s,k)=>`${k+1}: ${s.c.map(x=>rich(s.o[x])).join(' · ')}`).join('<br>');
  return q.l.map((l,k)=>`${rich(l)}: ${rich(q.o[q.c[k]])}`).join(' · ');}
const num=x=>String(Math.round(x*100)/100).replace('.',',');
function finish(){clearInterval(timer);
  // Beim Üben zählen nur die geprüften Fragen; wer früher aufhört, bekommt trotzdem eine ehrliche Auswertung
  if(S.practice){const keep=S.qs.map((_,i)=>i).filter(i=>S.done[i]);if(!keep.length){home();return}
    for(const k of ['qs','ans','touched','done','flag','con'])S[k]=keep.map(i=>S[k][i]);}
  const sc=S.qs.map((_,i)=>score(i)),per={},perZ={};
  S.qs.forEach((q,i)=>{const d=q.d||1;per[d]=per[d]||{r:0,n:0};per[d].n++;per[d].r+=sc[i];
    const z=q.z;if(z){perZ[z]=perZ[z]||{r:0,n:0};perZ[z].n++;perZ[z].r+=sc[i]}});
  const r=sc.reduce((a,b)=>a+b,0),n=S.qs.length,p=n?Math.round(100*r/n):0;
  const name={exam:'Prüfung',all:'Alle Fragen',wrong:'Wiederholung',due:'Fällige',weak:'Schwächste Lernziele',new:'Neue Fragen',obj:'Lernziel '+S.arg,sim:'Simlets',dd:'Ordnen/Zuordnen',ex:'Exhibits',practice:'Üben D'+S.arg}[S.mode];
  const hist=lsGet(poolKey()+'_hist')||[];hist.push({t:new Date().toLocaleString('de-DE'),m:name,r:num(r),n,p});lsSet(poolKey()+'_hist',hist.slice(-30));
  if(!S.practice)S.qs.forEach((q,i)=>{if(answered(i))record(q,sc[i]);else record(q,0)});
  let h=`<div class="card"><h1>Ergebnis</h1><div class="big ${p>=80?'pass':'fail'}">${num(r)} von ${n} · ${p} %</div>
  <p class="sub">${p>=80?'Über der Orientierungsmarke von 80 %.':'Unter der Orientierungsmarke von 80 %. Die Auswertung je Lernziel zeigt, wo es hakt.'} Simlets zählen anteilig nach richtigen Teilfragen.</p>
  <table><tr><th>Domäne</th><th>Richtig</th><th></th></tr>`+Object.keys(per).sort().map(d=>`<tr><td>${Object.keys(DOM).length>1?d+' ':''}${esc(DOM[d]||'')}</td><td>${num(per[d].r)} / ${per[d].n}</td><td><div class="bar"><i style="width:${100*per[d].r/per[d].n}%"></i></div></td></tr>`).join('')+`</table>
  <div class="nav"><button onclick="home()">Zum Start</button></div></div>`;
  const zs=Object.keys(perZ);
  if(zs.length){zs.sort((a,b)=>perZ[a].r/perZ[a].n-perZ[b].r/perZ[b].n);
    h+=`<div class="card"><h2>Nach Lernziel</h2><p class="sub">Schwächste zuerst. Die Links führen zu den Labs, in denen du das Lernziel praktisch übst. Mit dem Anki-Suchbegriff findest du die passenden Karten.</p><table><tr><th>Lernziel</th><th>Richtig</th><th>Üben</th></tr>`+
      zs.map(z=>{const o=OBJ[z]||{labs:[]},pc=perZ[z].r/perZ[z].n;return `<tr><td><b>${z}</b> ${esc(objName(z))}<div class="bar" style="margin-top:4px"><i style="width:${100*pc}%;background:${pc>=.8?'var(--ok)':'var(--bad)'}"></i></div></td><td>${num(perZ[z].r)} / ${perZ[z].n}</td><td>${o.labs.map(([n,pth])=>`<a href="${esc(pth)}" target="_blank" rel="noopener">Lab ${n}</a>`).join(' ')} <code>tag:Ziel::${z}</code></td></tr>`}).join('')+`</table></div>`}
  const wrong=S.qs.map((q,i)=>({q,i})).filter(x=>!ok(x.i));
  if(wrong.length){h+=`<div class="card"><h2>Falsch oder offen (${wrong.length})</h2>`+wrong.map(({q,i})=>`<div class="rev"><div class="q">${rich(q.q)}</div>${q.x?`<pre>${esc(q.x)}</pre>`:''}${typ(q)==='sim'?q.s.map((s,k)=>`<div class="hint">${k+1}. ${rich(s.q)}</div>`).join(''):''}
    <div>Deine Antwort: ${ansText(q,i)}</div><div style="color:var(--ok)">Richtig: ${rightText(q)}</div><div class="expl">${rich(q.e||'')}${typ(q)==='sim'?q.s.map((s,k)=>`<div>${k+1}. ${rich(s.e||'')}</div>`).join(''):''}${objLine(q)}</div></div>`).join('')+`</div>`}
  app.innerHTML=h;window.scrollTo(0,0);}
home();
