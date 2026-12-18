const trap=[
 "Der Fusion-Router kann gemeinsame Dienste außerhalb der Fabric anbinden. Keine der drei Positionen bezeichnet diesen externen Übergang.",
 "200 wäre lediglich eine mögliche lokale VLAN-ID. Das gezeigte Segment verlangt die vollständige VNI 10200.",
 "Der Querlink ist betriebsbereit. Die Alternate-Rolle verhindert die Schleife ohne administratives Abschalten.",
 "Eine ERSPAN-Kennung gehört zum gerouteten Spiegelverfahren. Die Aufgabe verwendet ein durchgehendes VLAN.",
 "Ein VRF-Import ändert Routensichtbarkeit und führt keine Gruppenentscheidung oder Verschlüsselung aus.",
 "PATCH ändert einen Teil einer Ressource. Hier sind Erstellen, Lesen und Löschen gefragt.",
 "Der Manager verwaltet die Konfiguration zentral. Er übernimmt weder den Pakettransport noch die Rolle des Controllers.",
 "Eine vCPU führt Gastcode aus. Der Frame läuft über virtuelle und physische Netzwerkkomponenten.",
 "12 ergibt sich auf keinem Teilpfad. Addiere vom Start aus erst 3, dann 8 und schließlich 4.",
 "Sampling reduziert die beobachtete Datenmenge und definiert weder Schlüssel noch Cache oder Exportziel.",
 "Verschlüsselung schützt die Verbindung. Keiner der drei AAA-Schritte beschreibt Transportschutz.",
 "Eine leaf-list kann mehrere einfache Werte, aber keine Einträge mit einem eigenen Schlüsselfeld enthalten.",
 "30 Mbit/s entsprächen 50 Prozent. Keine der genannten Klassen fordert diesen Anteil.",
 "Map-Notify bestätigt gegebenenfalls eine Registrierung. Hier geht es um Abfrage und anschließende Datenübertragung.",
 "192.0.2.1 ist in keiner der beobachteten Richtungen als Adresse eines Kommunikationspartners angegeben.",
 "Ein ausbleibender Messwert belegt keine gestörte Namensauflösung. Der Vorgang endet nach dem Timeout.",
 "Eine pauschale Sperre widerspricht der Freigabe aller übrigen Ziele oder bleibt dahinter unerreichbar.",
 "21 summiert die Elemente an den Indizes 1 und 2. Der geforderte Summenausschnitt beginnt jedoch bei 0.",
 "Der Provider-Edge liegt außerhalb der drei genannten Campus-Schichten.",
 "AH liefert keine Verschlüsselung. Im beschriebenen Transportmodus übernimmt ESP den Schutz der GRE-Nutzlast.",
 "125 minus 25 ergibt 100. Im Ausfall bleibt damit D2 mit 110 vor D1.",
 "Bei TTL 1 läuft das Paket am ersten Router ab. B sendet eine Fehlermeldung und ist kein Nutzdatenziel.",
 "PAT setzt Transportports um und bewertet keinen Sicherheitszustand des Endgeräts.",
 "Ein frisches Token berechtigt zum Zugriff. Es belegt keine erfolgreiche Veränderung auf dem Gerät.",
 "Ein längerer Timer schafft keine physische Redundanz und verhindert keinen Leitungsschaden.",
 "NIC-Teaming schützt Netzwerkpfade. Es schafft weder Arbeitsspeicher noch Rechenzeit oder Plattenplatz.",
 "MED ist ein späterer Vergleich. Hier wird zunächst die Länge des AS-Pfads betrachtet.",
 "kill-session beendet eine andere Sitzung. Es liest und ändert keine Konfiguration.",
 "Eine QoS-Markierung steuert die Verkehrsklasse und ist kein Identitätsnachweis.",
 "event none verlangt einen manuellen Start. Der vorgesehene Auslöser ist eine Logmeldung.",
 "Bei A passt die Verzögerung, bei B der Verlust. Auf C liegen beide Messwerte im Budget.",
 "Jede der drei Tabellen besitzt eine eigene Standardroute. Der fehlende spezifische Eintrag führt daher nicht zum Verwerfen.",
 "Stratum 1 ist bereits die externe Quelle. Der erste nachgeschaltete Router beginnt bei Stufe 2.",
 "Das Löschen des Verlaufs entfernt die Vergleichsbasis für die spätere Erfolgskontrolle.",
 "96 ist die übertragbare Rate. Der verworfene Anteil ist jeweils die positive Differenz zwischen Angebot und Budget.",
 "Wiederholte Duplikate weisen auf eine fehlende Prüfung des Sollzustands hin und widersprechen der Idempotenz."
]
const verification=[["show interfaces trunk","Prüfe nach dem Moduswechsel die erlaubten und tatsächlich aktiven VLANs auf beiden Seiten."],
["show ip ospf neighbor","Ein gleicher Bereich genügt erst zusammen mit passenden Timern. Prüfe die erwartete Nachbarschaft nach dem Rücksetzen des Hello-Werts."],
["show ip nat translations","Erzeuge Verkehr von innen nach außen. Eine vertauschte Rollenvergabe verhindert die erwartete Übersetzung trotz vorhandener Regel."],
["show track 11","Vergleiche nach dem Start das Ergebnis der Probe mit dem Trackingzustand. Die Nummer der Probe muss im Trackingobjekt wiederkehren."],
["show running-config | section line vty","Teste eine neue SSH-Sitzung mit lokalem Konto und die Ablehnung von Telnet. Halte die bestehende Sitzung dabei offen."],
["show etherchannel summary","Beide Mitglieder sollen P zeigen. Eine passive Gegenstelle braucht einen aktiven LACP-Partner und kompatible Portparameter."],
["show ip bgp neighbors 10.1.1.2 advertised-routes","Eine etablierte Sitzung garantiert keine Ankündigung. Vergleiche die exakte Maske im lokalen Routing mit dem Export."],
["show standby Vlan20","Prüfe Priorität und Übernahmeverzögerung getrennt. Eine höhere Priorität allein erzwingt keine Rückübernahme."],
["show monitor session 1","Prüfe beide Richtungen am Quellport und die Identität des Analyseports. Ein alter Quellport würde die Aufnahme verfälschen."],
["show running-config | section line vty","Teste die Anmeldung und den danach erlaubten Shellstart auf einer betroffenen Leitung. Die Listen werden separat gebunden."],
["show spanning-tree vlan 40","Kontrolliere die Root-ID und die Edge-Konfiguration getrennt. BPDU Guard schützt nur den vorgesehenen Endgeräteport."],
["show ip ospf neighbor","Erst nach Aktivierung der Hellos wird der MTU-Konflikt sichtbar. Auf einem Zweiersegment wird FULL erwartet."],
["show ntp associations","Prüfe die gewählte Gegenstelle und die Rückroute zu Loopback8. Ein konfigurierter Server garantiert noch keine Synchronisation."],
["show flow exporter OUT statistics","Steigende Cachewerte allein reichen nicht. Prüfe nach Testverkehr die versendeten Datagramme und den Empfang am Collector."],
["show ip access-lists WEB","Teste HTTPS und einen unerlaubten Port getrennt. Die Ausnahme muss vor Sequenz 30 treffen."],
["show interfaces Gi5 switchport","Prüfe Voice-VLAN 130 und Daten-VLAN 10 getrennt. Eine Änderung des Access-VLANs würde auch den PC umstellen."],
["show ip local policy","Vergleiche eine lokale Probe mit einem weitergeleiteten Clientpaket. Der Router braucht für die erste Probe die lokale Bindung."],
["show ip nat translations","Prüfe den externen Port 8443 von außen und den internen Zielport 443 im Übersetzungseintrag."],
["show platform software yang-management process","Verifiziere die NETCONF-Fähigkeiten und eine authentifizierte RESTCONF-Leseanfrage. HTTPS allein aktiviert den RESTCONF-Dienst nicht."],
["show policy-map control-plane","Kontrolliere Treffer der SSH-Klasse und die Zähler für konforme und überschreitende Pakete. Eine Definition ohne Bindung bleibt wirkungslos."],
["show spanning-tree mst configuration","Vergleiche Name, Revision und Abbildung mit dem Nachbarn. VLANs ohne explizite Zuordnung bleiben in Instanz 0."],
["show ip protocols","Prüfe die passive Schnittstelle lokal und die Route aus einem anderen Router. Die Route muss sichtbar bleiben, obwohl Hellos ausbleiben."],
["show standby Gi5","Ein kontrollierter Statuswechsel von Objekt 7 muss die Priorität um 35 ändern. Ob das Gateway wechselt, hängt auch vom Partner ab."],
["show monitor session 2","Prüfe die Empfangsrichtung auf Gi6 und das RSPAN-VLAN entlang des gesamten Spiegelpfads."],
["show running-config | section line vty","Teste eine neue Anmeldung mit erreichbarer Gruppe und im geplanten Ausfallszenario. Ein Reject darf nicht zum lokalen Versuch führen."],
["show etherchannel summary","Prüfe im Lab den Übergang von zwei auf ein aktives Mitglied. Erst unterhalb der Mindestzahl soll der logische Link ausfallen."],
["show ip bgp neighbors 10.1.0.2 advertised-routes","Vergleiche das exakte /16 mit einem spezifischeren Testpräfix. Ohne le oder ge bleibt das längere Präfix ausgeschlossen."],
["show ip pim interface","Prüfe zusätzlich die RP-Zuordnung für die konkrete Gruppe und die RPF-Richtung zur Quelle."],
["show ip sla statistics 22","Kontrolliere nach mindestens einem Intervall den Rückgabecode und die Erreichbarkeit der gewählten Quelladresse vom Ziel aus."],
["show ip ssh","Prüfe die Version und die Leerlaufzeit einer neuen VTY-Sitzung. Der zweite Zeitparameter bezeichnet Sekunden."]]
const writtenChecks=[
 "Die beiden aktiven MTUs ergeben 1400 + 1500. Der deaktivierte Jumbo-Port trägt trotz seiner Größe nichts bei.",
 "Die Zeichenkette R1 benötigt Anführungszeichen. true ist ein kleingeschriebenes Literal und 30 bleibt numerisch.",
 "Der Bereich von uint16 reicht von 0 bis 65535. Das Semikolon beendet den Typ innerhalb des Blatts.",
 "Der Watchdog löst regelmäßig aus. Ein Countdown würde nur einmal laufen. Die Meldung gehört als Zeichenkette zur Aktion.",
 "Die Werte 7 und 5 passieren den Filter. Die Sortierung verändert ihre Reihenfolge und liefert eine Liste.",
 "sites und tags sind zwei getrennte Arrays. Das erste enthält ein Objekt, das zweite eine Zeichenkette.",
 "Mehrere Werte ohne eigene Unterfelder sprechen für leaf-list. Ein list-Knoten wäre für strukturierte Einträge gedacht.",
 "Der Detektor muss die eingehende Logzeile abgleichen. Die Aktion schreibt eine andere Meldung, damit sie sich nicht selbst auslöst.",
 "Die geraden Werte überspringt der Filter. Die beiden Summanden sind daher 6 und 14.",
 "Eine leere Liste [] und ein fehlender Wert null sind verschiedene Datentypen. Die Zeichenkette \"null\" wäre ein Text.",
 "Der Container gruppiert die Zustandsdaten. Erst das Blatt im Container bekommt den booleschen Typ.",
 "event none wartet auf einen manuellen Aufruf. Die zweite CLI-Aktion arbeitet nach dem Wechsel in den privilegierten Modus.",
 "Ohne Startindex beginnt der negative Schritt beim letzten Element. Die besuchten Indizes sind 4, 2 und 0.",
 "Die Reihenfolge der Objektschlüssel darf wechseln. Im Array müssen dagegen 22 und 443 in dieser Reihenfolge stehen.",
 "Der Schlüssel muss auf ein tatsächlich deklariertes Blatt desselben Eintrags verweisen. Hier ist das name.",
 "Die zweite Aktion verwendet die Variable des vorigen CLI-Ergebnisses. Ein statischer Text würde die Ausgabe nicht übernehmen.",
 "Der fehlende Schlüssel liefert 2. Die beiden Sterne bedeuten Potenzieren, also 2 hoch 4 und keine Multiplikation.",
 "Die eckigen Klammern umschließen beide Objekte. Ein zusätzliches äußeres Objekt würde den erwarteten Wurzeltyp ändern.",
 "Ein Zähler ist Betriebszustand. config false verhindert Konfigurationsänderungen über diesen Modellknoten.",
 "Der Timer erwartet Sekunden. Nach 120 Sekunden wird zuerst der privilegierte Modus betreten und dann die Tabelle gelesen.",
 "Das leere Wörterbuch trägt den Ersatzwert 1 bei. Die Summe ist damit 3 + 1 + 7.",
 "Die Liste bleibt auch bei einem einzelnen Interface ein Array. Die Geschwindigkeit ist als Zahl zu übertragen.",
 "mandatory true erzwingt die Anwesenheit des Blatts im relevanten Modellkontext. Der Typ string allein reicht dafür nicht.",
 "Ein Event filtert auf LOST. Die anschließende Abfrage liefert Status und Adressen, ohne die Interface-Konfiguration zu ändern."
]

function studyLinks(code){
 return hints[code]?'<aside class="localHint"><b>Lernhinweis · '+esc(code)+'</b><p>'+esc(hints[code])+'</p></aside>':''
}
function guidance(x){
 const num=Number(x.id.split('-')[1]),form='ABCDEF'.indexOf(x.id[0])
 const data=examBank[form][num-1]
 if(data)return data.slice(5).filter((_,j)=>j<3||j%2===0)
 return null
}
function answers(x){
 return x.multi?x.multi.map(i=>x.opts[i]).join('\n'):x.opts[x.answer]
}
function marked(x,i){return x.multi?x.selected.includes(i):x.pick===i}
function reasonList(x,reasons){
 return x.order.map(i=>{
  const good=x.multi?x.multi.includes(i):x.answer===i
  return '<p><b>'+(good?'✓ Richtig':'✗ Falsch')+(marked(x,i)?' · gewählt':'')+'</b> · '+esc(x.opts[i])+'<br>'+esc(reasons[i])+'</p>'
 }).join('')
}
function debrief(x){
 if(x.holdout)return esc(x.why)
 if(x.rationale)return reasonList(x,x.rationale)
 if(x.operation||x.generated&&x.key)return esc(x.why)
 const f='ABCDEF'.indexOf(x.id[0]),n=+x.id.slice(2)
 if(x.targets){
  const j=x.a.map((v,i)=>v===i?'':'<li>'+esc(x.targets[i])+' · '+(v==null?'offen':esc(x.opts[v]))+' → '+esc(x.opts[i])+'</li>').join('')
  return (j?'<ul>'+j+'</ul>':'')+'<p>'+esc(x.why)+'</p><p><b>Übrig bleibt '+esc(x.opts[3])+'</b> · '+esc(trap[f*6+n-51])+'</p>'
 }
 if(x.steps){
  const [cmd,note]=verification[f*5+n-46]
  return '<p>'+esc(x.why)+'</p>'+x.outputs.map((o,k)=>k%2?'':'<p>Beobachtung · '+esc(o)+'</p><pre>'+esc(x.steps[k+1].replaceAll(';','\n'))+'</pre>').join('')+
   (x.errors||[]).map(([i,s])=>'<p>Fehlversuch in Schritt '+(i+1)+'</p><pre>'+esc(s)+'</pre>Erwartete Befehlsfolge<pre>'+esc(x.steps[i].replaceAll(';','\n'))+'</pre>').join('')+'<p>Gegenprobe</p><pre>'+esc(cmd)+'</pre>'+esc(note)
 }
 if(x.key)return '<p>'+esc(x.why)+'</p>'+esc(writtenChecks[f*4+n-57])
 return reasonList(x,guidance(x))
}
function choices(label,prompt,opts,reasons){
 const x={title:label,prompt,opts,answer:0,order:shuffle(opts.map((_,i)=>i)),reasons}
 return x
}
function caseLibrary(){
 const seen=Learn.read().filter(e=>e.src==='Exhibit')
 show('<section><h1>Exhibit Workshop</h1><p>30 Fälle mit je drei Entscheidungen. Erst nach Abgabe erscheinen die Lösungen. Die Ergebnisanzeige zeigt den letzten Stand je Aufgabe.</p><label>Domäne <select id="filter"><option value="">Alle</option>'+names.map((n,i)=>'<option value="'+(i+1)+'">'+esc(n)+'</option>').join('')+'</select></label><div id="caseList" class="grid"></div><button onclick="home()">Lernprofil</button></section>')
 const render=()=>{$('caseList').innerHTML=dossiers.map(([code,name],i)=>{
  if(!code.startsWith($('filter').value))return ''
  const last=new Map(seen.filter(e=>e.id.startsWith('X'+i+'-')).map(e=>[e.id,e.ok]))
  return '<button onclick="caseStart('+i+')">'+code+' · '+esc(name)+'<br><small>'+(last.size?[...last.values()].filter(Boolean).length+' / 3':'Offen')+'</small></button>'
 }).join('')}
 $('filter').onchange=render;render()
}
let activeCase
function caseStart(i){
 const [code,title,evidence,rows]=dossiers[i]
 activeCase={i,code,title,evidence,items:rows.map(([p,a,b,c,...why],j)=>choices(j+1,p,[a,b,c],why)),at:0,t:Date.now()}
 casePage()
}
function casePage(){
 const s=activeCase,x=s.items[s.at]
 s.t=Date.now()
 show('<section lang="en"><small>EXHIBIT · '+s.code+' · '+(s.at+1)+' / 3</small><h2>'+esc(s.title)+'</h2><pre>'+esc(s.evidence)+'</pre><h3>'+esc(x.prompt)+'</h3>'+x.order.map(i=>'<p><button style="width:100%" onclick="caseAnswer('+i+')">'+esc(x.opts[i])+'</button></p>').join('')+'<button onclick="caseLibrary()">Leave without scoring</button></section>')
}
function caseAnswer(i){
 const s=activeCase,x=s.items[s.at]
 x.pick=i;x.ms=Math.max(1,Date.now()-s.t)
 if(++s.at<3)return casePage()
 s.items.forEach((a,j)=>Learn.log('Exhibit',s.code,'X'+s.i+'-'+j,solved(a),3,false,a.ms))
 show('<section><h1>'+s.items.filter(solved).length+' / 3 · '+esc(s.title)+'</h1><pre>'+esc(s.evidence)+'</pre>'+s.items.map(a=>'<h3>'+esc(a.prompt)+'</h3>'+reasonList(a,a.reasons)).join('<hr>')+studyLinks(s.code)+'<button onclick="caseLibrary()">Alle Fälle</button> <button onclick="home()">Lernprofil</button></section>')
 activeCase=null
}

// Separate review workspace. Never writes personal learning events or attempts.
const reviewKey='encor.editor.v8'
function editorial(){
 if(!confirm('Nur zur fachlichen Prüfung. Hier werden reservierte Prüfungsaufgaben sichtbar. In einem separaten Browserprofil fortfahren?'))return
 const pool=reviewPool()
 const issues=editorChecks(pool)
 const findings=issues.filter(e=>e.notes.length)
 return reviewMenu(pool,findings)
}
function reviewPool(){
 const pool=Array.from({length:6},(_,i)=>build(i)).flat()
 dossiers.forEach(([code,title,exhibit,rows],i)=>rows.forEach(([prompt,a,b,c,...reasons],j)=>{
  pool.push({...choices(title,prompt,[a,b,c],reasons),id:'X'+(i+1)+'-'+(j+1),code,exhibit,text:'Choose the best answer.'})
 }))
 incidents.forEach((_,i)=>pool.push(incidentItem(i)))
 Object.keys(operations).forEach(code=>operations[code].forEach((_,j)=>pool.push({...operation(code,j,24),operation:true,text:'Write the requested input. Start IOS in global configuration mode.'})))
 // Reproducible blind samples for each decision path, with no learner data.
 const codes=[...new Set(examSlots.flatMap(slots=>Object.values(slots)))]
 for(const code of codes){
  const used=new Set()
  for(let i=1;i<=256;i++){
   const v=generateExam(code,Math.imul(i,2654435761)>>>0)
   if(!used.has(v.pattern)){
    used.add(v.pattern)
    pool.push({...v,generated:true,id:'V'+code+'-'+v.seed})
   }
  }
 }
 combined.forEach((_,i)=>pool.push(...pairItems(i)))
 pool.sort((a,b)=>a.id.localeCompare(b.id,'en',{numeric:true}))
 return pool
}
function reviewMenu(pool,findings){
 const reviewer=localStorage.getItem(reviewKey+'.id')||crypto.randomUUID()
 localStorage.setItem(reviewKey+'.id',reviewer)
 const notes=JSON.parse(localStorage.getItem(reviewKey)||'{}')
 function menu(){
  const done=Object.keys(notes).filter(id=>notes[id].status)
  show('<section><h2>Fachprüfung · Ausgabe 8</h2><p>'+done.length+' / '+pool.length+' gesichtet · '+done.filter(id=>notes[id].status==='revise').length+' mit Korrekturbedarf. Die Bearbeitung wird separat in diesem Browser gespeichert.</p><p>Prüfe die Aufgabe zunächst ohne Lösungshilfe. Vergleiche danach deine Antwort mit dem Schlüssel. Bewerte Eindeutigkeit, fachliche Richtigkeit und Beleg. Die Notizen enthalten deine Eingaben.</p>'+screeningPanel()+'<details><summary>Redaktionskontrolle · '+findings.length+' Hinweise</summary><p>Automatische Prüfung auf gleiche Optionen, fehlende Angaben, auffällige Längen und Wortwahl. Jeder Hinweis erfordert eine fachliche Entscheidung.</p>'+findings.map(e=>'<button data-review="'+esc(e.id)+'">'+esc(e.id+' · '+e.notes.join(', '))+'</button>').join('')+'</details><button id="pending">Nächste offene Aufgabe</button> <button id="saveNotes">Prüfprotokoll exportieren</button><details><summary>Protokolle vergleichen</summary><p>Nur pro Prüfprofil den letzten Export wählen. Bei Wiederholung zählt die erste Datei. Erst nach Abschluss der eigenen Prüfung öffnen.</p><input id="compareReports" type="file" multiple accept=".json"><div id="comparison"></div></details><p><select aria-label="Aufgabe" id="reviewId">'+pool.map(x=>'<option value="'+x.id+'">'+x.id+' · '+x.code+' · '+esc(x.title)+' · '+(notes[x.id]?.status||'offen')+'</option>').join('')+'</select> <button id="inspect">Öffnen</button></p><button onclick="home()">Lernprofil</button></section>')
  view.querySelectorAll('[data-review]').forEach(b=>b.onclick=()=>inspect(pool.find(x=>x.id===b.dataset.review)))
  $('compareReports').onchange=e=>readReviews(pool,e.target.files)
  $('pending').disabled=done.length===pool.length
  $('pending').onclick=()=>inspect(pool.find(x=>!notes[x.id]?.status))
  $('inspect').onclick=()=>inspect(pool.find(x=>x.id===$('reviewId').value))
  $('saveNotes').onclick=()=>downloadJSON('encor-fachpruefung-v8.json',{version:8,reviewer,notes})
 }
 function inspect(x){
  const existing=notes[x.id]
  if(existing)return compare(x)
  const options=x.steps?x.inspect.map((v,i)=>'<p>'+esc(v)+'</p><pre>'+esc(x.outputs[i*2])+'</pre>').join(''):x.exhibit?'<pre>'+esc(x.exhibit)+'</pre>':''
  show('<section><small>'+x.id+' · '+x.code+'</small><h2>'+esc(x.title)+'</h2><p>'+esc(x.text)+'</p><pre>'+esc(x.prompt)+'</pre>'+options+
   (x.targets?inputPart(x):(x.order||[]).map((i,k)=>'<p>'+String.fromCharCode(k+65)+' · '+esc(x.opts[i])+'</p>').join('')+'<textarea id="verdict" rows="6" style="width:100%" aria-label="Independent answer" placeholder="Enter your answer and reasoning"></textarea>')+
   '<button id="compare">Antwort festhalten und vergleichen</button> <button id="cancelReview">Zurück</button></section>')
  if(x.targets)placeValues(x,()=>inspect(x))
  $('cancelReview').onclick=menu
  $('compare').onclick=()=>{
   if(x.targets&&!placed(x))return alert('Ziehe jede Zuordnung ins passende Feld.')
   const response=x.targets?x.a.map((v,i)=>x.targets[i]+' → '+x.opts[v]).join('\n'):$('verdict').value.trim()
   if(!response)return alert('Bitte zuerst eine unabhängige Antwort eintragen.')
   notes[x.id]={response,order:x.order||[],status:null}
   localStorage.setItem(reviewKey,JSON.stringify(notes));compare(x)
  }
 }
 function compare(x){
  const record=notes[x.id]
  const key=x.steps?x.steps.join('\n').replaceAll(';','\n'):x.key|| (x.targets?x.targets.map((t,i)=>t+' → '+x.opts[i]).join('\n'):answers(x))
  const labels=x.targets?'':record.order.map((i,k)=>String.fromCharCode(k+65)+' · '+x.opts[i]).join('\n')
  show('<section><h2>'+x.id+' · '+esc(x.title)+'</h2><pre>'+esc([x.exhibit,x.prompt,labels].filter(Boolean).join('\n'))+'</pre>Erste Einschätzung<pre>'+esc(record.response)+'</pre>Lösungsschlüssel<pre>'+esc(key)+'</pre>'+
  (x.exhibit?reasonList(x,x.reasons):debrief(x))+studyLinks(x.code)+
  '<label>Beleg und fachlicher Befund<textarea id="finding" rows="4" style="width:100%">'+esc(record.note||'')+'</textarea></label><button id="acceptKey">Bestätigen</button> <button id="reviseKey">Korrektur nötig</button> <button id="later">Zurück</button></section>')
  $('later').onclick=menu
  for(const [button,status] of [['acceptKey','accepted'],['reviseKey','revise']])$(button).onclick=()=>{
   const note=$('finding').value.trim()
   if(!note)return alert('Bitte Befund und Beleg eintragen.')
   Object.assign(record,{status,note,date:new Date().toISOString()})
   localStorage.setItem(reviewKey,JSON.stringify(notes));menu()
  }
 }
 menu()
}

// Keep reviewers separate from participants. A profile ID deduplicates files,
// not people. A disagreement is a request for review, never an automatic re-key.
function reconcileReviews(pool,reports){
 const reviewers=new Set(),cases=new Map(pool.map(x=>[x.id,[]]))
 for(const r of reports){
  if(r.version!==8||typeof r.reviewer!=='string'||!r.reviewer||!r.notes||typeof r.notes!=='object'||Array.isArray(r.notes))throw Error('Erwartet werden Fachprotokolle der Ausgabe 8.')
  if(reviewers.has(r.reviewer))continue
  reviewers.add(r.reviewer)
  for(const [id,entry] of Object.entries(r.notes)){
   if(!cases.has(id))throw Error('Unbekannte Aufgabe')
   if(entry.status===null)continue
   if(!['accepted','revise'].includes(entry.status)||!entry.note?.trim()||!entry.response?.trim())throw Error('Unvollständiger Befund')
   cases.get(id).push(entry)
  }
 }
 return {profiles:reviewers.size,rows:[...cases].map(([id,entries])=>{
  const positives=entries.filter(e=>e.status==='accepted').length
  return {id,count:entries.length,state:positives<entries.length?(positives?'Widerspruch':'Überarbeiten'):positives>=2?'Zweifach bestätigt':positives?'Einzelbefund':'Offen',entries}
 })}
}
// Compare only co-rated items for two distinct reviewer profiles.
function agreement(data){
 if(data.profiles!==2)return null
 const pairs=data.rows.filter(r=>r.entries.length===2).map(r=>r.entries.map(e=>Number(e.status==='accepted')))
 const n=pairs.length
 if(!n)return null
 const p=pairs.filter(([a,b])=>a===b).length/n
 const share=i=>pairs.reduce((s,a)=>s+a[i],0)/n
 const a=share(0),b=share(1),expected=a*b+(1-a)*(1-b)
 return {n,p,kappa:expected===1?null:(p-expected)/(1-expected)}
}
async function readReviews(pool,files){
 const out=$('comparison')
 try{
  const data=reconcileReviews(pool,await Promise.all([...files].map(async f=>JSON.parse(await f.text()))))
  const reliability=agreement(data)
  const conflicts=data.rows.filter(r=>['Überarbeiten','Widerspruch'].includes(r.state))
  localStorage.setItem('peer8',JSON.stringify({confirmed:data.rows.filter(r=>r.state==='Zweifach bestätigt').length,total:data.rows.length,issues:conflicts.length}))
  out.innerHTML=(reliability?'<p>Gemeinsam bewertet '+reliability.n+' von '+data.rows.length+' · Übereinstimmung '+Math.round(100*reliability.p)+' % · Cohen-Kappa '+(reliability.kappa?.toFixed(2)??'nicht bestimmbar')+'</p>':'<p>Für die Übereinstimmung genau zwei Profile mit gemeinsam bewerteten Einträgen wählen.</p>')+'<p>'+data.profiles+' Prüfprofile · '+data.rows.filter(r=>r.state==='Zweifach bestätigt').length+' zweifach bestätigt · '+conflicts.length+' mit Einwänden. Die Profilkennung prüft keine persönliche Unabhängigkeit.</p>'+conflicts.map(r=>'<details><summary>'+esc(r.id)+' · '+r.state+'</summary>'+r.entries.map(e=>'<p>'+esc(e.status)+' · '+esc(e.note)+'</p>').join('')+'</details>').join('')
 }catch(e){out.textContent='Import fehlgeschlagen. '+e.message}
}
