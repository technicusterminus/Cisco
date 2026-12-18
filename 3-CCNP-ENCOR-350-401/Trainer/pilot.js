// Structural and editorial screening. Review flags never certify correctness.
function editorChecks(pool){
 const ids=new Set(),seen=new Map()
 return pool.map(x=>{
  const notes=[],fatal=[]
  const clean=t=>String(t||'').toLowerCase().trim().replace(/\s+/g,' ')
  const stem=clean([x.exhibit,x.prompt].join(' '))
  if(!stem||!x.id||ids.has(x.id)||!materials[x.code]?.length)fatal.push('Kennung, Text oder Quelle fehlt')
  ids.add(x.id)
  if(seen.has(stem))notes.push('Gleicher Wortlaut wie '+seen.get(stem))
  seen.set(stem,x.id)
  const opts=x.opts||[]
  if(opts.length){
   if(opts.some(v=>!clean(v))||new Set(opts.map(clean)).size!==opts.length)fatal.push('Antworten nicht eindeutig')
   const keys=x.targets?[0,1,2]:x.multi||[x.answer]
   if(new Set(keys).size!==keys.length||keys.some(i=>!opts[i])||keys.length>=opts.length)fatal.push('Ungültiger Schlüssel')
   if(x.targets&&new Set(x.targets.map(clean)).size!==3)fatal.push('Ziele prüfen')
   if(!x.targets){
    const feedback=x.rationale||x.reasons||(x.id.match(/^[A-F]-/)?guidance(x):null)
    if(feedback&&(feedback.length!==opts.length||feedback.some(s=>!clean(s))))fatal.push('Begründung fehlt')
    if(!feedback&&!x.why)fatal.push('Erklärung fehlt')
    if(!x.multi&&opts[x.answer]?.length>2.2*Math.max(...opts.filter((_,i)=>i!==x.answer).map(s=>s.length)))notes.push('Lösung auffällig lang')
    if(opts.some(s=>/\b(always|never|only possible|all of the above)\b/i.test(s)))notes.push('Absolute Formulierung')
   }
  }else if(!(x.key||x.steps?.length===4))fatal.push('Lösungsweg fehlt')
  if((x.steps||x.key||x.targets)&&!clean(x.why))fatal.push('Erklärung fehlt')
  return {id:x.id,code:x.code,fatal,notes:[...fatal,...notes]}
 })
}
function pilotPanel(){
 return '<section><details><summary>Externe Pilotstudie · Reserve G und H</summary><p>Jede Person nutzt ein eigenes Profil und bearbeitet zuerst genau eine zufällig zugeteilte Reserve ohne Hilfen. Wenn beide Formen vorliegen, zählt hier nur die erste. Die Auswertung ist freiwillig. Bei der späteren Nachbefragung dieselbe Profilkennung verwenden.</p><label>Späteres Prüfungsergebnis <select id="outcome"><option value="">Keine Angabe</option><option value="pass">Bestanden</option><option value="fail">Nicht bestanden</option></select></label> <button onclick="exportCohort()">Erstversuch exportieren</button><p>Die Datei enthält eine zufällige Profilkennung, Antwortindizes, Zeiten, Punkte je Aufgabe und das optionale Ergebnis. Keine Namen oder Freitexte. Nur bewusst weitergeben. Die Auswertung läuft lokal.</p><input type="file" multiple accept=".json" onchange="readCohort(this.files)"><div id="cohort"></div></details></section>'
}
function exportCohort(){
 const e=archive.find(x=>[7,9].includes(x.q[0].version))
 if(!e)return alert('Zuerst eine Reserveprüfung abschließen.')
 const id=localStorage.getItem('encor.participant')||crypto.randomUUID()
 localStorage.setItem('encor.participant',id)
 const version=e.q[0].version
 downloadJSON('encor-pilot-v'+version+'-'+id+'.json',{version,id,attempts:[e.q.map(observation)],outcome:$('outcome').value})
}
function cohortStats(rows){
 if(!rows.length)throw Error('Dateien fehlen')
 const persons=new Map()
 for(const r of rows){
  if(![7,9].includes(r.version)||r.version!==rows[0].version||r.attempts?.length!==1||!['','pass','fail'].includes(r.outcome))throw Error('Nur Erstexporte einer gemeinsamen Reservefassung mit Ergebnisfeld verwenden.')
  const old=persons.get(r.id)
  if(old&&(JSON.stringify(old.attempts)!==JSON.stringify(r.attempts)||old.outcome&&r.outcome&&old.outcome!==r.outcome))throw Error('Widersprüchliche Daten für dasselbe Profil')
  if(!old||r.outcome)persons.set(r.id,r)
 }
 const unique=[...persons.values()]
 const result=summarize(unique)
 const scored=unique.map(r=>({form:r.attempts[0][0][0][0],score:r.attempts[0].reduce((s,a)=>s+a[1],0),outcome:r.outcome}))
 result.forms=['G','H'].map(form=>{
  const group=scored.filter(x=>x.form===form)
  const items=result.items.filter(t=>t.id.startsWith(form))
  const n=group.length,mean=n?group.reduce((s,x)=>s+x.score,0)/n:null
  const variance=n?group.reduce((s,x)=>s+(x.score-mean)**2,0)/n:0
  const alpha=n>=30&&variance>0?60/59*(1-items.reduce((s,x)=>s+x.p*(1-x.p),0)/variance):null
  const bands=[[0,41],[42,50],[51,60]].map(([lo,hi])=>{
   const sample=group.filter(x=>x.score>=lo&&x.score<=hi&&x.outcome)
   const passed=sample.filter(x=>x.outcome==='pass').length
   return {lo,hi,n:sample.length,passed,ci:sample.length?interval(passed,sample.length):null}
  })
  const responses=bands.reduce((s,b)=>s+b.n,0)
  const cli=items.filter(x=>x.id in reserveIncidents)
  const practical=result.version===9&&cli.length===5?cli.reduce((s,t)=>s+t.p,0)/5:null
  return {form,n,mean,alpha,bands,responses,practical,flags:items.filter(x=>x.n>=30&&x.flag!=='Mittel').map(x=>x.id+' · '+x.flag)}
 })
 return result
}
async function readCohort(files){
 const out=$('cohort')
 try{
  const result=cohortStats(await Promise.all([...files].map(async f=>JSON.parse(await f.text()))))
  out.innerHTML='<p>Ausgabe '+result.version+' · '+result.profiles+' unterschiedliche Profile. Ergebnisse sind Selbstauskünfte. Unter 30 Fällen je Gruppe nur explorativ. Die Intervalle zeigen Unsicherheit, keine Bestehensgarantie.</p>'+result.forms.map(g=>'<h3>Form '+g.form+' · n = '+g.n+'</h3><p>Rückmeldungen '+g.responses+'/'+g.n+' · CLI-Treffer '+(g.practical===null?'—':Math.round(100*g.practical)+' %')+'</p><p>Mittelwert '+(g.mean?.toFixed(1)??'—')+'/60 · KR-20 '+(g.alpha?.toFixed(2)??'—')+'</p>'+g.bands.map(b=>'<p>'+b.lo+'–'+b.hi+' Punkte · '+b.passed+'/'+b.n+' bestanden '+(b.ci?'(95 % Wilson '+b.ci.map(v=>Math.round(100*v)).join('–')+' %)':'')+'</p>').join('')+'<p>'+g.flags.join(', ')+'</p>').join('')+'<button id="stats7">Kennzahlen speichern</button>'
  $('stats7').onclick=()=>downloadJSON('encor-reserve-statistik.json',result)
 }catch(e){out.textContent='Import fehlgeschlagen. '+e.message}
}

// A screening rule for systematic answer-position and wording cues.
function lengthAudit(){
 const rows=[]
 function audit(label,data){
  const items=data.filter(x=>x.opts&&!x.targets&&!x.multi&&x.opts.length===3)
  let longer=0,shorter=0,tied=0
  for(const x of items){
   const n=x.opts[x.answer].trim().length,others=x.opts.filter((_,i)=>i!==x.answer).map(t=>t.trim().length)
   if(n>Math.max(...others))longer++
   else if(n<Math.min(...others))shorter++
   else if(others.includes(n))tied++
  }
  const total=items.length
  rows.push({label,total,longer,shorter,tied,flag:total>=20&&Math.max(longer,shorter)>total*.5})
 }
 audit('A–F',Array.from({length:6},(_,i)=>build(i)).flat())
 for(const i of [6,7])audit(letter(i),reserveForm(i))
 audit('Kombifälle',combined.map((_,j)=>pairItems(j)[1]))
 return rows
}
function screeningPanel(){
 return '<details><summary>Sprachliche Hinweise im Aufgabenbestand</summary><p>Einfachauswahl mit drei Optionen. Gezählt werden eindeutig längste und kürzeste richtige Antworten. Sichtung bei mehr als 50 % in einer Richtung ab 20 Fällen. Gleichstände mit der Lösung zählen separat.</p>'+lengthAudit().map(r=>'<p>'+r.label+' · '+r.total+' Fragen · längste '+r.longer+' · kürzeste '+r.shorter+' · gleich lang '+r.tied+(r.flag?' · prüfen':'')+'</p>').join('')+'</details>'
}
