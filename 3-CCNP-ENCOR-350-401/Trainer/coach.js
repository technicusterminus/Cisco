// Competency evidence is counted separately from coaching observations.
const causeBook={
 time:['Zeitdruck','Übe ein kurzes Zeitfenster. Markiere unklare Fragen und kehre mit Zeitreserve zurück.'],
 order:['Befehlsfolge','Bestimme zuerst den Gerätemodus. Trenne Diagnose, Änderung und Kontrolle.'],
 syntax:['Syntax oder Datentyp','Vergleiche Modus, Schreibweise und Datentypen mit dem geforderten Format.'],
 constraint:['Bedingung übersehen','Markiere Anzahl, Richtung und Einschränkungen im Auftrag vor der nächsten Antwort.'],
 evidence:['Befund falsch gelesen','Trenne Beobachtung und Vermutung. Nenne den Messwert, der deine Entscheidung trägt.'],
 mix:['Zuordnung oder Begriff verwechselt','Stelle beide Begriffe mit Funktion und Gegenbeispiel gegenüber.'],
 knowledge:['Wissenslücke','Rufe die Regel ohne Hilfen ab und erkläre, wann sie nicht gilt.'],
 verification:['Dienst nicht nachgewiesen','Teste den eigentlichen Dienst und eine unveränderte Kontrollverbindung nach der letzten Änderung.'],
 impact:['Nebenwirkung','Prüfe vor und nach jedem Eingriff, welche anderen Dienste denselben Pfad verwenden.'],
 confidence:['Selbstüberschätzung','Begründe vor der nächsten Abgabe auch, warum die stärkste Alternative ausscheidet.']
}
function inferCause(x,timeout){
 if(!placed(x)&&timeout||x.ms>(x.steps?240000:120000))return 'time'
 if(x.steps){
  const [j,cmd]=x.errors?.[0]||[0,'']
  return x.steps.some((s,i)=>i!==j&&cliMatch(cmd,s))?'order':j%2?'syntax':'evidence'
 }
 if(x.key){
  if(x.title==='JSON'){try{JSON.parse(x.draft)}catch{return 'syntax'}}
  return x.title==='Python'?'evidence':'syntax'
 }
 if(x.multi&&!placed(x))return 'constraint'
 if(x.targets)return 'mix'
 if(x.sure)return 'confidence'
 return x.generated||x.exhibit?'evidence':'knowledge'
}
function coachReport(index){
 const e=archive[index]
 const missed=e.q.map((x,j)=>({x,j})).filter(({x})=>!solved(x))
 if(!missed.length)return ''
 return '<section><h2>Fehlercoach</h2><p>Vorschläge aus Zeit, Eingabe und Aufgabentyp. Korrigiere die Einordnung, wenn du den Grund besser kennst.</p>'+missed.map(({x,j})=>{
  const k=x.coach||inferCause(x,e.timeout)
  return '<details><summary>Nr. '+(j+1)+' · '+esc(x.code)+' · '+causeBook[k][0]+(x.sure?' · sicher falsch':'')+'</summary><p>'+esc(x.prompt)+'</p><select aria-label="Fehlergrund" onchange="correctCause('+index+','+j+',this.value)">'+Object.entries(causeBook).map(([v,[t]])=>'<option value="'+v+'" '+(v===k?'selected':'')+'>'+t+'</option>').join('')+'</select><p>'+causeBook[k][1]+'</p>'+coachAction(x.code,k)+'</details>'
 }).join('')+'</section>'
}
function correctCause(i,j,k){
 if(!Object.hasOwn(causeBook,k))return
 archive[i].q[j].coach=k
 localStorage.setItem('encor.finals',JSON.stringify(archive))
 report(i)
}
function coachAction(code,k){
 const path=pathways.findIndex(([c])=>c===code)
 const task=controlModes.findIndex(m=>m.code===code)
 const extra=task>=0?' <button onclick="openControl('+task+')">Konsole</button>':path>=0?' <button onclick="openWorkflow('+path+')">Fall bearbeiten</button>':''
 if(!Object.hasOwn(destinations,code))return '<button onclick="study()">Karten</button>'
 const action=k==='knowledge'?'study':k==='mix'?'recall':'coachDrill'
 return '<button onclick="coachOpen(\''+action+'\',\''+code+'\')">'+(action==='study'?'Karten':action==='recall'?'Abruf testen':'Neue Aufgabe')+'</button>'+extra
}
function coachDrill(code){
 const x=generateExam(code,crypto.getRandomValues(new Uint32Array(1))[0]),start=Date.now()
 show('<section lang="en"><small>'+esc(code)+' · Practice</small><h2>'+esc(x.title)+'</h2><p>'+esc(x.text)+'</p><pre>'+esc(x.prompt)+'</pre>'+(x.key?'<textarea id="tryText" aria-label="Answer" rows="5" style="width:100%"></textarea>':x.order.map(j=>'<label style="display:block;padding:9px"><input type="'+(x.multi?'checkbox':'radio')+'" name="drill" value="'+j+'"> '+esc(x.opts[j])+'</label>').join(''))+'<button class="primary" id="trySubmit">Submit</button> <button onclick="home()">Exit</button></section>')
 $('trySubmit').onclick=()=>{
  const selected=[...view.querySelectorAll('input:checked')].map(n=>+n.value)
  if(x.key)x.draft=$('tryText').value
  else if(x.multi)x.selected=selected
  else x.pick=selected[0]
  if(!placed(x))return alert('Complete the requested answer first.')
  x.ms=Date.now()-start
  const ok=solved(x)
  Learn.log('Variante',code,code+'-'+x.pattern,ok,x.key?4:3,false,x.ms,Date.now(),ok?'':inferCause(x,false))
  show('<section><h2>'+(ok?'Richtig':'Noch offen')+'</h2><pre>'+esc(x.prompt)+'</pre>'+(x.key?'<pre>'+esc(x.key)+'</pre>'+esc(x.why):reasonList(x,x.rationale))+studyLinks(code)+'<button onclick="coachDrill(\''+code+'\')">Weitere Variante</button> <button onclick="home()">Lernprofil</button></section>')
 }
}
function coachWeakness(events,exams,now=Date.now()){
 const map=new Map(),day=86400000
 const add=(code,k,t,weight)=>{
  if(!Object.hasOwn(destinations,code)||!Object.hasOwn(causeBook,k))return
  const key=code+'/'+k
  const row=map.get(key)||{code,k,score:0,count:0}
  row.score+=weight*Math.pow(.5,Math.max(0,now-t)/(21*day))
  row.count++
  map.set(key,row)
 }
 for(const e of exams)for(const x of e.q){
  if(solved(x))continue
  add(x.code,x.coach||inferCause(x,e.timeout),e.date,x.sure?2:1)
 }
 const dates=new Set(exams.map(e=>e.date))
 for(const e of events){
  if(e.ok||dates.has(e.t)&&(/^(Exam |Variante)/.test(e.src)))continue
  const k=e.cause||({Workflow:'evidence',Kombifall:'evidence',CLI:'order',Praxis:'syntax',Diagramm:'mix',Exhibit:'evidence',Incident:'evidence','Lückentext':'knowledge'})[e.src]
  if(k)add(e.code,k,e.t,e.sure?2:1)
 }
 for(const row of map.values()){
  const latest=events.filter(e=>e.code===row.code&&!['Anki','Selbstauskunft'].includes(e.src)).slice(-5)
  for(const e of latest.reverse()){if(!e.ok)break;row.score*=.65}
 }
 return [...map.values()].sort((a,b)=>b.score-a.score)
}
function examReadiness(exams,events,now=Date.now()){
 const first=new Map()
 for(const e of exams)if(e.form>=6&&!first.has(e.form))first.set(e.form,e)
 const valid=[...first.values()].filter(e=>e.q[0]?.version===9&&e.q.length===60)
 const group=valid.flatMap(e=>e.q)
 const rate=q=>q.length?Math.round(q.filter(solved).length*100/q.length)+' %':'—'
 const checks=[]
 function gate(title,value,pass){checks.push({title,value,pass:!!pass})}
 gate('G und H · beide ≥ 85 % beim ersten Versuch',valid.map(e=>letter(e.form)+' '+rate(e.q)).join(' · ')||'—',valid.length===2&&valid.every(e=>points(e)>=51))
 const domains=names.map((name,i)=>group.filter(x=>x.code[0]==i+1))
 gate('Jede Domäne ≥ 80 %',group.length?domains.map((q,i)=>names[i]+' '+rate(q)).join(' · '):'—',valid.length===2&&domains.every(q=>q.length&&q.filter(solved).length>=q.length*.8))
 gate('CLI · 4 von 5 je Form',valid.map(e=>letter(e.form)+' '+e.q.filter(x=>x.steps&&solved(x)).length+'/5').join(' · ')||'—',valid.length===2&&valid.every(e=>e.q.filter(x=>x.steps&&solved(x)).length>=4))
 const drag=group.filter(x=>x.targets)
 gate('Zuordnungen ≥ 90 %',rate(drag),drag.length===12&&drag.filter(solved).length>=11)
 gate('Zeit · beide vollständig in 120 min',valid.filter(e=>!e.timeout&&e.q.every(placed)).length+'/2',valid.length===2&&valid.every(e=>!e.timeout&&e.q.every(placed)))
 const ordered=events.filter(e=>e.t<=now).sort((a,b)=>a.t-b.t)
 const seen=new Map()
 for(const e of ordered)if(!e.repeat&&['Blindlab','Kombifall'].includes(e.src)&&!seen.has(evidenceKey(e)))seen.set(evidenceKey(e),e)
 const cases=[...seen.values()].slice(-10),hits=cases.filter(e=>e.ok).length
 gate('Diagnose · ≥ 80 % bei mindestens fünf Erstversuchen',hits+'/'+cases.length,cases.length>=5&&hits>=.8*cases.length)
 const live=events.filter(e=>e.src==='Lab Grader CML Exam').at(-1)
 gate('Letztes CML Exam bestanden',live?'Lab '+live.id+(live.ok?' ✓':' offen'):'—',live?.ok)
 const initial=new Map()
 for(const e of ordered)if(!e.repeat&&e.level>=2&&!['Anki','Selbstauskunft'].includes(e.src)&&!initial.has(evidenceKey(e)))initial.set(evidenceKey(e),e)
 const dated=[...initial.values()].filter(e=>e.t>now-21*86400000)
 const windows=[0,1,2].map(i=>dated.filter(e=>e.t<=now-i*604800000&&e.t>now-(i+1)*604800000))
 const stable=windows.every(w=>w.length>=10&&w.filter(e=>e.ok).length>=.8*w.length)&&dated.length&&Math.max(...dated.map(e=>e.t))-Math.min(...dated.map(e=>e.t))>=14*86400000
 gate('Stabilität · drei Wochenfenster mit je zehn neuen Aufgaben und ≥ 80 %',windows.reverse().map(w=>w.length?w.length+' · '+Math.round(100*w.filter(e=>e.ok).length/w.length)+' %':'—').join(' · '),stable)
 return checks
}
function dayStamp(date=new Date()){
 return [date.getFullYear(),String(date.getMonth()+1).padStart(2,'0'),String(date.getDate()).padStart(2,'0')].join('-')
}
function makePlan(target,mins,agenda,now=new Date()){
 const start=dayStamp(now),days=Math.round((Date.parse(target)-Date.parse(start))/86400000)
 if(!(days>=0)||!agenda.length)return []
 return Array.from({length:Math.min(days+1,366)},(_,i)=>{
  const date=new Date(now);date.setDate(now.getDate()+i)
  const topic=agenda[i%agenda.length],repeat=i>=7?agenda[(i-7)%agenda.length]:i>=2?agenda[(i-2)%agenda.length]:topic
  const minutes=i===days?Math.min(15,mins):mins
  return {date:dayStamp(date),left:days-i,topic,repeat,minutes}
 })
}
function savePlan(){
 if(!$('planDate').reportValidity())return
 localStorage.setItem('encor.plan',JSON.stringify({target:$('planDate').value,mins:Number($('planBudget').value)}))
 home().then(()=>{$('agenda').open=true;$('agenda').scrollIntoView()})
}
function coachPanel(){
 const checks=examReadiness(archive,all),met=checks.filter(x=>x.pass).length
 const weak=coachWeakness(all,archive)
 const settings=JSON.parse(localStorage.getItem('encor.plan')||'{}')
 const priority=[...new Set([...weak.filter(x=>x.score>=.3).map(x=>x.code),...profile.filter(p=>p.risk>0).map(p=>p.code),...Object.keys(cards)])].filter(c=>cards[c]&&destinations[c])
 const plan=makePlan(settings.target,settings.mins||45,priority)
 const area=weak.find(row=>row.score>=.3),focus=area?.code||priority[0]
 const next=checks.find(x=>!x.pass)
 return '<section class="coachHero"><small>ENCOR · PERSÖNLICHE VORBEREITUNG</small><h1>'+(next?'Noch offen · '+met+' von '+checks.length+' Kriterien erfüllt':'Trainingsziele erreicht')+'</h1><progress value="'+met+'" max="'+checks.length+'"></progress><p>'+(area?'Schwerpunkt '+area.code+' · '+causeBook[area.k][0]:'Starte mit einer kurzen Standortbestimmung.')+'</p><nav>'+coachAction(focus,area?.k||'knowledge')+'<button onclick="fieldStart()">'+(localStorage.getItem(fieldKey)?'Blinddiagnose fortsetzen':'Blinddiagnose')+'</button><button id="wanStart" onclick="fieldStart(\'wan\')">'+(localStorage.getItem(fieldKey+'.wan')?'WAN fortsetzen':'WAN-Blinddiagnose')+'</button><button onclick="controlMenu()">Controller & API</button><button onclick="coachDetails()">Fehlercoach</button></nav></section>'+
 '<section><details><summary>Prüfungsreife · Kriterien einzeln prüfen</summary><p>Lokale Trainingsziele. Keine Bestehensprognose. Fehlende Nachweise bleiben offen. Nur der erste Versuch pro Reserve zählt. Frühere Reservefassungen sind als Vorwissen ausgeschlossen.</p>'+checks.map(c=>'<p><b>'+(c.pass?'✓ ':'○ ')+esc(c.title)+'</b><br>'+esc(c.value)+'</p>').join('')+'<p>Wähle für die Generalprobe nur bisher unbekannte Aufgaben. Die Stabilität bezieht sich auf drei aufeinanderfolgende Sieben-Tage-Fenster mit mindestens 14 Tagen Abstand zwischen den äußeren Messungen.</p></details>'+
 '<details id="agenda"><summary>'+(plan.length?'Heute · '+plan[0].minutes+' min für '+plan[0].topic+' · '+plan[0].left+' Tage bis zur Prüfung':'Lernplan bis zum Prüfungstermin')+'</summary><label>Prüfungstag <input required id="planDate" type="date" min="'+dayStamp()+'" value="'+esc(settings.target||'')+'"></label> <label>Minuten täglich <select id="planBudget">'+[15,30,45,60,90,120].map(m=>'<option '+(m===(settings.mins||45)?'selected':'')+'>'+m+'</option>').join('')+'</select></label> <button onclick="savePlan()">Plan aktualisieren</button>'+
 '<p>Die Planung wird nach jeder Sitzung neu gewichtet. Vorschau für höchstens 366 Tage. Für die Generalprobe sind 120 ununterbrochene Minuten nötig.</p>'+plan.map((p,j)=>{
  const review=Math.ceil(p.minutes/3)
  const reserve=p.left===7?6:p.left===3?7:null
  if(reserve!==null&&!archive.some(e=>e.form===reserve))return '<p>'+p.date+' · '+(p.minutes<120?'Zusatztermin einplanen · ':'')+'120 min · <button onclick="launch('+reserve+')">Reserve '+letter(reserve)+'</button></p>'
  return '<p>'+p.date+' · '+(p.left===0?'Prüfungstag · nur Abruf':names[p.topic[0]-1]+' · '+p.topic+' · '+(p.minutes-review)+' min '+coachAction(p.topic,weak.find(r=>r.code===p.topic)?.k))+' <button onclick="study(\''+p.repeat+'\')">'+(p.left===0?p.minutes:review)+' min · Karten '+p.repeat+'</button></p>'
 }).join('')+'</details></section>'
}
function coachDetails(){
 const rows=coachWeakness(Learn.read(),archive)
 show('<section><small>FEHLERCOACH</small><h1>Wiederkehrende Fehler</h1><p>Vermutete Ursachen, gewichtet nach Aktualität, Sicherheit und späteren Erfolgen. In der Prüfungsauswertung kannst du sie korrigieren.</p>'+(rows.length?rows.slice(0,30).map(({code,k,count})=>'<article><h3>'+code+' · '+causeBook[k][0]+' · '+count+'×</h3><p>'+causeBook[k][1]+'</p>'+coachAction(code,k)+'</article>').join(''):'<p>Noch keine klassifizierten Fehler.</p>')+'<button onclick="home()">Lernprofil</button></section>')
}

async function coachOpen(action,code){
 if(!cards)await home()
 const launchers={study,recall,coachDrill}
 launchers[action](code)
}
