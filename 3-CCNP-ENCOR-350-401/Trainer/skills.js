// Evidence is tied to an item and a source, never just a domain score.
function evaluateSkill(events,now=Date.now(),goal=''){
 const list=[...events].sort((a,b)=>a.t-b.t)
 const evidence=list.filter(e=>!['Anki','Selbstauskunft'].includes(e.src))
 const unique=new Map(evidence.map(e=>[e.src+'|'+e.id,e]))
 const tested=[...unique.values()]
 const ratio=tested.filter(e=>e.ok).length/(tested.length||1)
 const first=evidence.find(e=>e.ok)
 const retained=!!first&&evidence.some(e=>e.ok&&e.t-first.t>=7*86400000&&e.t<=now)
 const code=list[0]?.code||goal
 const applied=/^(2\.2|3\.1|3\.2\.[bc]|3\.3\.[bc]|4\.[2346]|5\.[12]|6\.[26])/.test(code)
 const practice=tested.some(e=>e.ok&&e.level>=4)
 const transfer=tested.some(e=>e.ok&&(e.level===5||e.src.startsWith('Exam ')||e.src==='Transfer'||e.src==='Adaptive'||e.src==='Diagramm'))
 const timed=tested.some(e=>e.ok&&e.ms>0&&e.ms<=(e.level===5?240000:120000))
 const gates=[[tested.length>=10,'10 verschiedene Aufgaben'],[ratio>=.85,'85 % richtig'],[retained,'Wiederholung nach 7 Tagen'],[!applied||practice,'Praxisnachweis'],[transfer,'Transfer'],[timed,'Zeitvorgabe']]
 const open=gates.filter(g=>!g[0]).map(g=>g[1])
 return {ratio,open,ready:!open.length,n:tested.length}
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
function exportResults(){
 const first=new Map()
 for(const e of archive)if(e.q[0]?.version===2&&!first.has(e.form))first.set(e.form,e)
 if(!first.size)return alert('Noch kein Erstversuch mit der neuen Prüfungsbank.')
 const id=localStorage.getItem('encor.participant')||crypto.randomUUID()
 localStorage.setItem('encor.participant',id)
 const data={version:2,id,attempts:[...first.values()].map(e=>e.q.map(x=>[x.id,solved(x)?1:0,placed(x)?Math.round(x.ms/1000):null]))}
 downloadJSON('encor-pilot-'+id+'.json',data)
}
function exportAnki(){
 const ids={}
 for(const e of Learn.read())if(e.src==='Anki'){
  if(!ids[e.code])ids[e.code]={}
  ids[e.code][e.id]=!e.ok
 }
 downloadJSON('encor-anki.json',{version:1,ids})
}
function importPilot(files){
 return Promise.all([...files].map(async file=>JSON.parse(await file.text()))).then(rows=>{
  const ids=new Set(),stats=new Map()
  for(const row of rows){
   if(row.version!==2||typeof row.id!=='string'||!row.id||!Array.isArray(row.attempts))throw Error('Ungültiges Format')
   if(ids.has(row.id))continue
   ids.add(row.id)
   const items=new Set()
   for(const form of row.attempts){
    if(form.length!==60)throw Error('Unvollständige Prüfung')
    for(const [id,ok,seconds] of form){
     if(!/^[A-F]-([1-9]|[1-5][0-9]|60)$/.test(id)||items.has(id)||![0,1].includes(ok)||!(seconds===null||Number.isFinite(seconds)&&seconds>=0))throw Error('Fehlerhafte Aufgabe')
     items.add(id)
     const t=stats.get(id)||{n:0,hits:0,seconds:[],omitted:0}
     t.n++;t.hits+=ok
     if(seconds!==null)t.seconds.push(seconds);else t.omitted++
     stats.set(id,t)
    }
   }
  }
  $('pilot').innerHTML='<p>'+ids.size+' verschiedene Profile · Erstversuche. Kleine Stichproben sind unsicher. Intervalle nach Wilson, 95 %.</p><table><tr><th>ID</th><th>n</th><th>Offen</th><th>Treffer</th><th>Intervall</th><th>Ø s</th></tr>'+[...stats].sort((a,b)=>a[1].hits/a[1].n-b[1].hits/b[1].n).map(([id,t])=>{
   const p=t.hits/t.n,z=1.96,d=1+z*z/t.n,c=(p+z*z/(2*t.n))/d,h=z*Math.sqrt((p*(1-p)+z*z/(4*t.n))/t.n)/d
   return '<tr><td>'+esc(id)+'</td><td>'+t.n+'</td><td>'+t.omitted+'</td><td>'+Math.round(p*100)+'%</td><td>'+Math.round((c-h)*100)+'–'+Math.round((c+h)*100)+'%</td><td>'+(t.seconds.length?Math.round(t.seconds.reduce((a,b)=>a+b,0)/t.seconds.length):'—')+'</td></tr>'
  }).join('')+'</table>'
 }).catch(e=>{$('pilot').textContent='Import nicht möglich. '+e.message})
}
function extras(){
 const passed=profile.filter(p=>cards[p.code]&&evaluateSkill(p.list).ready).length
 return '<section><h2>Nachweise · '+passed+' / 47 Lernziele</h2><p>Nur direkt zugeordnete Antworten zählen. Selbsteinschätzungen sind keine Praxisnachweise. Öffne die Themen im Lernstand für fehlende Kriterien. Die Quote ist keine Bestehensprognose.</p><details><summary>Alle Lernziele und offene Kriterien</summary>'+Object.keys(cards).sort().map(c=>{
  const evidence=evaluateSkill(profile.find(p=>p.code===c)?.list||[],Date.now(),c)
  return '<p><b>'+c+'</b> · '+evidence.n+' Aufgaben · '+(evidence.open.join(', ')||'Kriterien erfüllt')+' · <a href="/CML-Labs/'+labfiles[destinations[c]]+'">Lab '+destinations[c]+'</a> <button onclick="recall(\''+c+'\')">Lückentext</button></p>'
 }).join('')+'</details><details><summary>CML · Live-Prüfung starten</summary><p>Im ENCOR-Verzeichnis den Befehl mit deiner CML-Adresse ausführen. Die Sitzung erstellt eine eigene Kopie, setzt zwei kompatible Fehler und prüft nach deiner Abgabe alle Tickets. Nach 20 Minuten zählt die Abgabe als verspätet. Das Terminal bleibt bis zur Abgabe geöffnet. Die Kopie wird anschließend entfernt.</p><pre>python Labs-Quelle/cml_exam.py 05 https://CML-HOST --user USER</pre><p>Danach diese Seite neu laden. Details und Voraussetzungen stehen in der Anleitung.</p></details><details><summary>Anki-Abgleich</summary><p>Fällige Karten aus dem letzten lokalen Abgleich werden bevorzugt. Die Exportdatei enthält nur Kartenpositionen und den letzten Wiederholungsbedarf. Die optionale Übertragung aktualisiert die Markierung für Nacharbeit in Anki.</p><button onclick="exportAnki()">Kartenstatus exportieren</button></details><details><summary>Gemeinsame Auswertung</summary><p>Freiwilliger Export von Erstversuchen mit zufälliger Profil-ID, Aufgabenkennung, Treffer und Sekunden. Keine Antworten, Namen oder Geräteadressen. Zum Vergleich mehrere Dateien auswählen. Die Auswertung bleibt im Browser.</p><button onclick="exportResults()">Erstversuche exportieren</button><input type="file" multiple accept=".json" onchange="importPilot(this.files)"><div id="pilot" style="overflow:auto"></div></details></section>'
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
