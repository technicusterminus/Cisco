// Count first-attempt case evidence separately from later corrections.
// These static slots ask for isolated definitions or straightforward recall.
function evidenceKey(e){
 // A single template contributes at most one independent assessment.
 if(e.src==='Blindlab')return 'Blindlab|'+(String(e.id).startsWith('wan:')?'wan':'campus')
 if(e.src==='Workflow')return e.src+'|'+String(e.id).split('-')[0]
 if(e.src==='Variante')return e.src+'|'+e.code
 return e.src+'|'+e.id
}
const recallOnly=new Set('A-23 A-26 A-27 B-1 B-3 B-12 B-26 B-35 B-41 C-24 D-19 D-24 D-32 E-25 E-26 F-7 F-16 F-23 F-41'.split(' '))
function evaluateSkill(events,now=Date.now(),goal=''){
 const list=events.filter(e=>e.t<=now&&!['Anki','Selbstauskunft','Coach'].includes(e.src)).sort((a,b)=>a.t-b.t)
 const code=list[0]?.code||goal
 const key=e=>evidenceKey(e)
 const latest=new Map(),first=new Map()
 for(const e of list){
  if(!first.has(key(e)))first.set(key(e),e)
  latest.set(key(e),e)
 }
 const tested=[...latest.values()]
 const ratio=tested.filter(e=>e.ok).length/(tested.length||1)
 const passes=list.filter(x=>x.ok),day=86400000
 const later=passes.find(e=>e.t>=passes[0].t+7*day)
 const retained=!!later&&passes.some(e=>e.t>=later.t+7*day)
 const applied=Object.hasOwn(operations,code)
 const practical=new Set(tested.filter(e=>e.ok&&!first.get(key(e)).repeat&&e.level>=4).map(e=>e.src.startsWith('Lab ')?'Lab '+e.id:key(e)))
 const cases=new Set(),exhibits=new Map()
 for(const [id,e] of first){
  if(e.src==='Exhibit'){
   const name=e.id.split('-')[0]
   if(!exhibits.has(name))exhibits.set(name,[])
   exhibits.get(name).push(e.ok&&latest.get(id).ok)
  }
  if(e.repeat||!e.ok||!latest.get(id).ok)continue
  if(e.src==='Intensivlab'||e.src==='Blindlab'||e.src==='Lab Grader CML Blind'||e.src==='Controller'||e.src==='Workflow'||e.src==='Kombifall'||e.src==='Incident'||e.src==='Praxis'||e.src==='CLI'||e.src==='Variante'||
    (e.src.startsWith('Exam ')&&!recallOnly.has(e.id)))cases.add(id)
 }
 for(const [name,results] of exhibits)if(results.length===3&&results.every(Boolean))cases.add(name)
 const times=tested.sort((a,b)=>a.t-b.t).filter(x=>x.ms>0&&x.src!=='Lückentext'&&x.level>=2)
   .slice(-9).map(x=>x.ms/(x.src==='Intensivlab'?900000:['Blindlab','Lab Grader CML Blind'].includes(x.src)?1200000:x.src==='Controller'?600000:x.level===5?240000:120000)).sort((a,b)=>a-b)
 const n=times.length,median=n?(times[(n-1)>>1]+times[n>>1])/2:null
 const gates=[[tested.length>=15,tested.length+'/15 Aufgaben'],[ratio>=.85,'mind. 85 % richtig'],
  [retained,later?'zweite Wiederholung nach weiteren 7 Tagen':'Wiederholungen nach je 7 Tagen'],
  [!applied||practical.size>=2,practical.size+'/2 Praxisaufgaben'],
  [cases.size>=3,cases.size+'/3 Transferfälle im Erstversuch'],
  [n>=5&&median<=1,n<5?n+'/5 Zeitmessungen':'Zeitmedian über dem Limit']]
 const open=gates.filter(g=>!g[0]).map(g=>g[1])
 const knowledge=tested.filter(e=>e.level<=3&&!e.src.startsWith('Lab '))
 const theory=knowledge.length>=8&&knowledge.filter(e=>e.ok).length>=knowledge.length*.85
 const device=list.filter(e=>['Lab Grader CML Exam','Lab Grader CML Blind'].includes(e.src)).at(-1)
 const grader=list.filter(e=>['Lab Grader a','Lab Grader b'].includes(e.src)).at(-1)
 return {theory,grader,knowledge:knowledge.length,live:!!device?.ok,device,ratio,open,ready:!open.length,n:tested.length,transfer:cases.size,practical:practical.size,median,retained}
}
function dueCard(code,list,dueIds,now=Date.now()){
 const reviews=new Map()
 for(const e of Learn.read())if(e.src==='Anki'&&e.code===code){
  const prev=reviews.get(e.id)||{span:0}
  const span=e.ok?Math.min(90,prev.span>=1?prev.span*(e.ms>30000?1.4:2.3):1):10/1440
  reviews.set(e.id,{span,due:e.t+span*86400000})
 }
 const scored=list.map((card,i)=>{
  const due=reviews.get(String(i))?.due
  const external=dueIds?.includes(i)
  const score=due&&due>now?due:external?-2:due?-1:0
  return {card,score}
 })
 return shuffle(scored).sort((a,b)=>a.score-b.score)[0]
}
function downloadJSON(name,object){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([JSON.stringify(object)],{type:'application/json'}))
 a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
function exportResults(version=8){
 const first=new Map()
 for(const e of archive)if(e.q[0]?.version===version&&!first.has(e.form))first.set(e.form,e)
 if(!first.size)return alert('Noch kein Erstversuch mit der neuen Prüfungsbank.')
 const id=localStorage.getItem('encor.participant')||crypto.randomUUID()
 localStorage.setItem('encor.participant',id)
 const data={version,id,attempts:[...first.values()].map(e=>e.q.map(observation))}
 downloadJSON('encor-pilot-v'+version+'-'+id+'.json',data)
}
function exportAnki(){
 const ids={}
 for(const e of Learn.read())if(e.src==='Anki'){
  if(!ids[e.code])ids[e.code]={}
  ids[e.code][e.id]=!e.ok
 }
 downloadJSON('encor-anki.json',{version:1,ids})
}
// Only completed forms of a common revision may be pooled. No free-text input is exported.
function observation(x){
 const selections=x.steps||x.key?[]:x.targets?x.a.filter(Number.isInteger):x.multi?x.selected:x.pick==null?[]:[x.pick]
 const record=[x.id,Number(solved(x)),placed(x)?Math.round(x.ms/1000):null,selections]
 if(x.rationale||x.generated)record.push(x.seed)
 return record
}
function correlation(t){
 const den=(t.n*t.hits-t.hits*t.hits)*(t.n*t.yy-t.y*t.y)
 return den>0?(t.n*t.xy-t.hits*t.y)/Math.sqrt(den):null
}
function interval(hits,n){
 const p=hits/n,z=1.96,d=1+z*z/n,c=(p+z*z/(2*n))/d,h=z*Math.sqrt((p*(1-p)+z*z/(4*n))/n)/d
 return [Math.max(0,c-h),Math.min(1,c+h)]
}
function summarize(rows){
 const ids=new Set(),stats=new Map(),version=rows[0]?.version
 const lookup=new Map(Array.from({length:6},(_,i)=>build(i)).flat().map(x=>[x.id,x]))
 if([7,9].includes(version)){lookup.clear();for(const i of [6,7])for(const x of reserveForm(i,version))lookup.set(x.id,x)}
 for(const row of rows){
  if(![3,4,5,6,7,8,9].includes(version)||row.version!==version||typeof row.id!=='string'||!row.id||!Array.isArray(row.attempts)||!row.attempts.length||row.attempts.length>6)throw Error('Pro Import nur eine gemeinsame Ausgabe (3 bis 9) verwenden.')
  if(ids.has(row.id))continue
  ids.add(row.id)
  const items=new Set()
  for(const form of row.attempts){
   if(!Array.isArray(form)||form.length!==60)throw Error('Unvollständige Prüfung')
   const total=form.reduce((sum,r)=>sum+r[1],0)
   for(const [id,ok,seconds,picks,seed] of form){
    let x=lookup.get(id)
    const dynamic=x&&[4,5,6,8].includes(version)&&(version===8?examSlots:version===6?liveSlots:version===5?currentSlots:exhibitSlots)['ABCDEF'.indexOf(id[0])]?.[+id.slice(2)]
    if(dynamic){
     if(!Number.isInteger(seed)||seed<0||seed>4294967295)throw Error('Variantenkennung fehlt')
     x=version===8?generateExam(dynamic,seed):version===6?generateCurrent(dynamic,seed):version===5?generate(dynamic,seed):variant(dynamic,seed)
    }else if(seed!==undefined)throw Error('Unerwartete Variantenkennung')
    if(!x||items.has(id)||id[0]!==form[0][0][0]||![0,1].includes(ok)||
     !(seconds===null?ok===0:Number.isInteger(seconds)&&seconds>=0&&seconds<=7200)||
     !Array.isArray(picks)||new Set(picks).size!==picks.length||
     picks.some(i=>!Number.isInteger(i)||i<0||i>=(x.opts?.length||0)))throw Error('Fehlerhafte Aufgabe')
    if(!x.key&&!x.steps){
     const limit=x.targets?3:x.multi?.length||1
     const key=x.targets?[0,1,2]:x.multi||[0]
     if(picks.length>limit||(seconds!==null)!==(picks.length===limit)||
      Number(key.every((v,i)=>x.targets?picks[i]===v:picks.includes(v)))!==ok)throw Error('Auswahl und Wertung widersprechen sich.')
    }
    items.add(id)
    const t=stats.get(id)||{id,dynamic:dynamic||null,patterns:new Set(),n:0,hits:0,y:0,yy:0,xy:0,seconds:[],omitted:0,counts:x.opts?.map(()=>0)||[]}
    // Correlate a binary item with the same form's score excluding that item.
    const rest=total-ok
    if(dynamic)t.patterns.add(x.pattern)
    t.n++;t.hits+=ok;t.y+=rest;t.yy+=rest*rest;t.xy+=rest*ok
    if(seconds!==null)t.seconds.push(seconds);else t.omitted++
    for(const i of picks)t.counts[i]++
    stats.set(id,t)
   }
  }
 }
 return {version,profiles:ids.size,items:[...stats.values()].map(t=>{
  const r=correlation(t),p=t.hits/t.n
  const times=t.seconds.sort((a,b)=>a-b),n=times.length
  const median=n?(times[Math.floor((n-1)/2)]+times[Math.floor(n/2)])/2:null
  const flag=t.n<30?'Pilot':r===null?'Keine Streuung':r<.2?'Trennung prüfen':p<.25?'Schwer':p>.9?'Leicht':'Mittel'
  return {id:t.id,dynamic:t.dynamic,patterns:t.patterns.size,n:t.n,omitted:t.omitted,p,ci:interval(t.hits,t.n),r,median,counts:t.counts,flag}
 }).sort((a,b)=>a.p-b.p||a.id.localeCompare(b.id))}
}
function importPilot(files){
 return Promise.all([...files].map(async file=>JSON.parse(await file.text()))).then(rows=>{
  const {version,profiles,items}=summarize(rows)
  if(version===8)localStorage.setItem('pilot8',JSON.stringify({profiles,covered:items.filter(t=>t.n>=30).length,flags:items.filter(t=>t.n>=30&&t.flag!=='Mittel').length}))
  $('pilot').innerHTML='<p>'+profiles+' verschiedene Profile · Ausgabe '+version+' · Erstversuche. Bei dynamischen Aufgaben beziehen sich die Kennzahlen auf das Aufgabenmuster, nicht auf einen festen Wortlaut. Wilson-Intervall 95 %. Unter 30 Versuchen je Aufgabe nur Pilotdaten. Trennschärfe r mit Restpunktzahl derselben Form. Die Grenzwerte dienen der Sichtung.</p><p>Auswahlzahlen in der Reihenfolge der unten aufklappbaren Optionen. Bei Zuordnungen zählt die Verwendung je Karte, unabhängig von ihrer Position.</p><button id="saveStats">Kennzahlen herunterladen</button><table><tr><th>ID</th><th>n</th><th>Offen</th><th>Richtig</th><th>Intervall</th><th>r</th><th>Median s</th><th>Auswahl</th><th>Hinweis</th></tr>'+items.map(t=>{
   const number=Number(t.id.slice(2)),f='ABCDEF'.indexOf(t.id[0])
   const entry=examBank[f]?.[number-1]
   const labels=[7,9].includes(version)?t.counts.map((_,i)=>'Index '+(i+1)):['6.2','6.6'].includes(t.dynamic)?[]:t.dynamic==='2.3.b'?['Ziel','Alternative 1','Alternative 2','Ergebnis']:t.dynamic?['Lösung','Alternative 1','Alternative 2']:entry?[entry[2],entry[3],entry[4],...entry.slice(8).filter((_,j)=>j%2===0)]:number>=51&&number<=56?visuals[f*6+number-51].slice(3,7).map(x=>x.split('=').at(-1)):[]
   return '<tr><td>'+t.id+(t.dynamic?' · '+t.dynamic+' ('+t.patterns+' Muster)':'')+'</td><td>'+t.n+'</td><td>'+t.omitted+'</td><td>'+Math.round(t.p*100)+'%</td><td>'+t.ci.map(v=>Math.round(v*100)).join('–')+'%</td><td>'+(t.r?.toFixed(2)??'—')+'</td><td>'+(t.median??'—')+'</td><td>'+(labels.length?'<details><summary>'+t.counts.join(' / ')+'</summary>'+labels.map((s,i)=>esc(s)+' · '+t.counts[i]).join('<br>')+'</details>':'—')+'</td><td>'+t.flag+'</td></tr>'
  }).join('')+'</table>'
  $('saveStats').onclick=()=>downloadJSON('encor-statistik-v'+version+'.json',{version,profiles,items})
 }).catch(e=>{$('pilot').textContent='Import nicht möglich. '+e.message})
}
function extras(){
 const passed=profile.filter(p=>cards[p.code]&&evaluateSkill(p.list).ready).length
 return '<section><h2>Nachweise · '+passed+' / 47 Lernziele</h2><p>15 Aufgaben, 85 % richtige letzte Antworten, drei Transferfälle im Erstversuch, zwei Wiederholungen im Abstand von je sieben Tagen und ein Zeitmedian aus mindestens fünf Aufgaben. Bei praktischen Zielen zählen zwei unterschiedliche Praxisaufgaben. Selbsteinschätzungen sind keine Praxisnachweise. Öffne die Themen im Lernstand für fehlende Kriterien. Die Quote ist keine Bestehensprognose.</p><details><summary>Alle Lernziele und offene Kriterien</summary>'+Object.keys(cards).sort().map(c=>{
  const evidence=evaluateSkill(profile.find(p=>p.code===c)?.list||[],Date.now(),c)
  return '<p><b>'+c+'</b> · '+evidence.n+' Aufgaben · '+(evidence.open.join(', ')||'Kriterien erfüllt')+' · <a href="/CML-Labs/'+labfiles[destinations[c]]+'">Lab '+destinations[c]+'</a> <button onclick="recall(\''+c+'\')">Lückentext</button></p>'
 }).join('')+'</details><details><summary>CML · Live-Prüfung starten</summary><p>Im ENCOR-Verzeichnis den Befehl mit deiner CML-Adresse ausführen. Die Sitzung erstellt eine eigene Kopie, wählt im Blindmodus verdeckte Fehler und prüft nach deiner Abgabe alle Tickets. Nach 20 Minuten zählt die Abgabe als verspätet. Das Terminal bleibt bis zur Abgabe geöffnet. Die Kopie wird anschließend entfernt.</p><pre>python Labs-Quelle/cml_exam.py auto https://CML-HOST --user USER --blind</pre><p>Danach diese Seite neu laden. Details und Voraussetzungen stehen in der Anleitung.</p></details><details><summary>Anki-Abgleich</summary><p>Fällige Karten aus dem letzten lokalen Abgleich werden bevorzugt. Die Exportdatei enthält nur Kartenpositionen und den letzten Wiederholungsbedarf. Die optionale Übertragung aktualisiert die Markierung für Nacharbeit in Anki.</p><button onclick="exportAnki()">Kartenstatus exportieren</button></details><details><summary>Fachliche Zweitprüfung</summary><p>Separater Prüfmodus für eine zweite Fachperson. Enthält die Bank, neue Praxisfälle und Stichproben der Generatoren und beeinflusst den Lernstand nicht.</p><button onclick="editorial()">Fachprüfung öffnen</button></details><details><summary>Gemeinsame Auswertung</summary><p>Freiwilliger Export von Erstversuchen mit zufälliger Profil-ID, Aufgabenkennung, Treffer, Auswahlindizes, Variantenkennung und Sekunden. Keine Freitexte, Namen oder Geräteadressen. Die Auswertung kann Antwortoptionen zeigen. Erst nach deinen Prüfungen öffnen. Zum Vergleich mehrere Dateien auswählen. Die Auswertung bleibt im Browser.</p><button onclick="exportResults()">Dynamische Erstversuche</button> <button onclick="exportResults(6)">Archiv v6</button> <button onclick="exportResults(5)">Archiv v5</button> <button onclick="exportResults(4)">Archiv v4</button> <button onclick="exportResults(3)">Klassische Erstversuche</button><input type="file" multiple accept=".json" onchange="importPilot(this.files)"><div id="pilot" style="overflow:auto"></div></details></section>'
}

// Cued retrieval from the English deck. No answer key from a final exam.
const hints={
'1.1.a':'Ordne die Funktion der passenden Netzebene zu. Hosts hängen am Access, die Aggregation liegt in der Distribution.',
'1.1.b':'Trenne Geräteausfall, Ausfall eines Pfads und Verlust des Gateways. Jede Schutzmaßnahme deckt eine bestimmte Fehlerdomäne ab.',
'1.2.a':'Der Manager verwaltet die Geräte. Der Controller verteilt Routen und Richtlinien. Der Validator unterstützt den Verbindungsaufbau.',
'1.2.b':'Ein Tunnel kann erreichbar sein und trotzdem das SLA verfehlen. Prüfe Verlust, Verzögerung und Jitter getrennt.',
'1.3.a':'LISP liefert die Zuordnung, VXLAN transportiert die Daten und TrustSec unterstützt die Gruppenrichtlinie.',
'1.3.b':'Prüfe am Fabric-Rand sowohl die Routingtabelle des VN als auch die Übergabe der Gruppeninformation.',
'1.4':'Klassifizieren erkennt den Verkehr, Markieren kennzeichnet ihn. Shaping puffert, Policing kann Überschüsse verwerfen.',
'2.1.a':'Entscheidend ist, ob der Hypervisor direkt auf der Hardware oder auf einem Hostbetriebssystem läuft.',
'2.1.b':'Bei virtuellen Maschinen hat jeder Gast einen eigenen Kernel. Container teilen typischerweise den Kernel des Hosts.',
'2.1.c':'Verfolge die Frames von der virtuellen Netzkarte über den virtuellen Switch bis zum physischen Port.',
'2.2.a':'Für überlappende Adressen ist die Wahl der Routingtabelle vor der Präfixsuche entscheidend.',
'2.2.b':'GRE kapselt weitere Protokolle. Vertraulichkeit entsteht durch Verschlüsselung, etwa mit IPsec.',
'2.3.a':'Die EID bezeichnet den Endpunkt. Der RLOC beschreibt seine Erreichbarkeit im Transportnetz.',
'2.3.b':'Am VTEP endet die äußere Kapselung. Die VNI identifiziert das logische Segment.',
'3.1.a':'Ein Trunk muss das VLAN beidseitig zulassen. Prüfe zusätzlich die Behandlung unmarkierter Frames.',
'3.1.b':'Vergleiche VLAN- und Trunkparameter beider Ports. Bei LACP muss mindestens ein Partner aktiv verhandeln.',
'3.1.c':'Bestimme zuerst die Root Bridge. Vergleiche dann Pfadkosten und bei Gleichstand die Senderkennungen.',
'3.2.a':'EIGRP nutzt DUAL und OSPF berechnet mit SPF kürzeste Wege. Vergleiche Metriken nur im selben Protokoll.',
'3.2.b':'Trenne Nachbarschaft, Datenbankabgleich und Routeninstallation. Der Nachbarzustand grenzt die Ursache ein.',
'3.2.c':'Prüfe vor der Pfadauswahl, ob der Next Hop erreichbar und das Präfix zulässig ist.',
'3.2.d':'Prüfe die eingehende Schnittstelle und die erste passende Route-Map-Sequenz. Ein nicht passendes Paket folgt der Routingtabelle.',
'3.3.a':'Die Stratumzahl steigt mit der Entfernung von der Zeitquelle. Erreichbarkeit allein belegt keine Synchronisation.',
'3.3.b':'Inside und Outside beschreiben die Seite. Local und Global beschreiben die Sicht auf die Adresse.',
'3.3.c':'Der Host nutzt die virtuelle Adresse. Priorität, Tracking und Preemption bestimmen, wer sie bedient.',
'3.3.d':'Prüfe die Richtung zur Quelle für RPF und die Empfängerinformation auf der Ausgangsseite.',
'4.1':'Vergleiche immer Quelladresse, VRF und Rückweg. Ein erfolgreicher lokaler Ping prüft nur diesen Pfad.',
'4.2':'Der Record definiert die Felder, der Monitor hält die Flows und der Exporter sendet sie an den Collector.',
'4.3':'Prüfe Quelle, Richtung und Ziel der Spiegelung. RSPAN nutzt ein VLAN, ERSPAN einen gerouteten Tunnel.',
'4.4':'Eine definierte Messung braucht einen Zeitplan. Tracking wertet ihren Zustand für weitere Entscheidungen aus.',
'4.5':'Trenne gewünschte Konfiguration und beobachtete Telemetrie. Prüfe nach der Änderung die tatsächliche Wirkung.',
'4.6':'NETCONF verwendet XML mit RPCs. RESTCONF bildet modellierte Daten auf HTTP-Ressourcen ab.',
'5.1.a':'Ein verschlüsselter Transport und die Prüfung des Benutzers erfüllen unterschiedliche Aufgaben.',
'5.1.b':'Authentifizierung prüft die Identität, Autorisierung die Rechte und Accounting protokolliert die Nutzung.',
'5.2.a':'Gehe die ACL von oben nach unten durch. Der erste Treffer entscheidet, am Ende steht eine implizite Ablehnung.',
'5.2.b':'CoPP schützt die Verarbeitung durch die Steuerungsebene. Prüfe, ob das Paket überhaupt die CPU erreicht.',
'5.3':'TLS schützt die Übertragung. Prüfe zusätzlich Identität, Rechte und Gültigkeitsdauer des Tokens.',
'5.4.a':'Ordne den Schutzmechanismus seinem Einsatzort und den Folgen eines Ausfalls zu.',
'5.4.b':'Unterscheide die Prävention am Endgerät von Erkennung, Untersuchung und Reaktion.',
'5.4.c':'Prüfe, ob die Entscheidung auf Adressen, Sitzungszustand oder Anwendungserkennung beruht.',
'5.4.d':'Ein SGT kennzeichnet die Gruppe. Erst die Richtlinie zwischen den Gruppen entscheidet über den Zugriff.',
'6.1':'Verfolge pro Zeile Wert und Datentyp. Bei Slices gehört die obere Grenze nicht zum Ergebnis.',
'6.2':'Objekte enthalten Schlüssel und Werte, Arrays geordnete Elemente. Anführungszeichen verändern den Typ einer Zahl.',
'6.3':'Ein leaf enthält einen einzelnen Wert. Eine list modelliert wiederholbare Einträge mit eigenen Feldern.',
'6.4':'Trenne die Annahme eines API-Auftrags vom Abschluss. Bei asynchronen Änderungen muss der Status erneut abgefragt werden.',
'6.5':'Prüfe gemeinsam Methode, Statuscode und Antwortinhalt. Eine erfolgreiche Antwort muss keinen Inhalt enthalten.',
'6.6':'Das Ereignis löst das Applet aus. Die Aktionskennungen legen die Ausführungsreihenfolge fest.',
'6.7':'Vergleiche Steuerungsrichtung und Agentenbedarf. Idempotenz zeigt sich bei wiederholter Anwendung desselben Sollzustands.'
}
function recallItems(code){
 const plain=s=>new DOMParser().parseFromString(s.replace(/<br\s*\/?>/gi,' '),'text/html').body.textContent.trim()
 return cards[code].map(([front,back],i)=>{
  const answer=plain(back.split('<small>')[0])
  const tokens=answer.match(/[A-Za-z0-9]+(?:[./:-][A-Za-z0-9]+)*/g)||[]
  const best=tokens.filter(t=>!(/^(and|the|that|for|with|when|which|from|this|not|into|then|are|can|must|will|between|through|because|without|configured|configuration|instead|should|more|only|than|other|traffic|network|interface|default|used|uses|each|has|using|both|does|also|over|where|while|after|before|first|same|different|usually|example|otherwise|router|switch)$/i.test(t)))
   .sort((a,b)=>rank(b)-rank(a))[0]
  function rank(s){return (/[A-Z].*[A-Z]|\d/.test(s)?30:0)+s.length}
  return best?{i,front:plain(front),answer,word:best,mask:answer.replace(new RegExp('(?<![A-Za-z0-9])'+best.replaceAll('.','\\.')+'(?![A-Za-z0-9])','g'),'______')}:null
 }).filter(Boolean)
}
function recall(code){
 const prior=new Map(Learn.read().filter(x=>x.src==='Lückentext'&&x.code===code).map(x=>[x.id,x]))
 const next=shuffle(recallItems(code)).sort((a,b)=>(prior.get(String(a.i))?.t||0)-(prior.get(String(b.i))?.t||0))[0]
 const begin=Date.now()
 show('<section><small>'+code+' · '+prior.size+' bearbeitet</small><h2>Complete the answer</h2><p>'+esc(next.front)+'</p><pre>'+esc(next.mask)+'</pre><form id="recall"><label>Missing term ('+next.word.length+' characters) <input required autocomplete="off" id="term"></label> <button>Check</button></form><div id="result"></div><button onclick="home()">Lernprofil</button></section>')
 $('recall').onsubmit=e=>{
  e.preventDefault()
  if($('term').disabled)return
  const ok=$('term').value.trim().toLowerCase()===next.word.toLowerCase()
  Learn.log('Lückentext',code,next.i,ok,2,false,Date.now()-begin)
  $('term').disabled=true
  $('result').innerHTML='<h3>'+(ok?'Richtig':'Gesucht war '+esc(next.word))+'</h3><pre>'+esc(next.answer)+'</pre><p>Lernhinweis zum Thema · '+esc(hints[code])+'</p><button id="another">Next</button>'
  $('another').onclick=()=>recall(code)
 }
 $('term').focus()
}