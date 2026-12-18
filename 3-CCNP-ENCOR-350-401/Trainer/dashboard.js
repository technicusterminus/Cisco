// Each case requires two independent findings and an end-to-end check.
const combined=[
 ['3.1.b','Campus uplink','Po1 LACP • all ports up, equal speed\nGi1 active/passive bundled | Gi2 passive/passive individual\nPo1 allowed 10,20 on both ends | VLAN 30 active on both\nRequired: two bundled links and VLAN 30 service.',
 ['Neither Gi2 partner initiates LACP','VLAN 30 excluded from Po1','Duplex mismatch on Gi1','VLAN 30 missing locally'],
 ['Passive Partner warten beide. Mindestens einer muss aktiv verhandeln.','Die Freigabeliste endet bei VLAN 20 ohne VLAN 30.','Gi1 ist bereits im Bündel. Es gibt keinen Duplexbefund.','Die Datenbank enthält VLAN 30 an beiden Enden.'],
 ['Both members bundled and VLAN 30 traffic crosses Po1','Po1 up and VLAN 10 reachable','Both ports physically up'],
 ['Beide Mitglieder und der Nutzdatenpfad sind belegt.','Ein Mitglied reicht für Po1. VLAN 10 war erlaubt.','Der Trägerzustand bestätigt weder LACP noch den VLAN-Pfad.']],
 ['3.2.b','Branch adjacency','OSPFv2 point-to-point • same subnet, MTU 1500 both ends\nR1 PID 1 RID 1.1.1.1 area 0 hello/dead 10/40\nR2 PID 2 RID 2.2.2.2 area 2 hello/dead 5/20\nRequired: FULL and remote LAN reachable via OSPF.',
 ['Different areas','Incompatible hello/dead values','Different local process IDs','Duplicate router ID'],
 ['Die Area muss auf diesem Link übereinstimmen.','Hello und Dead müssen auf beiden Seiten zusammenpassen.','Die Prozessnummer hat lokale Bedeutung.','Die Router-IDs sind verschieden.'],
 ['FULL, OSPF LAN route and successful LAN probe','Matching area and ping to peer link IP','Both processes running'],
 ['Nachbarschaft, gelernte Route und Nutzdaten sind belegt.','Direkte Erreichbarkeit funktioniert auch ohne OSPF.','Lokale Prozesse belegen keinen Routenaustausch.']],
 ['2.3.b','Overlay migration','Unicast L2 extension, no translation. VTEPs reachable.\nA VLAN 10 → VNI 5010 | B VLAN 10 → VNI 5020\nInner IP 1500 + total extra 50, outer DF set. Path IP MTU 1500.\nRequired: retain the full inner MTU.',
 ['VNI mismatch','Underlay MTU insufficient','VLAN IDs must differ','Missing locator route'],
 ['Ohne Übersetzung trennen verschiedene VNIs die Segmente.','Die Außenpakete benötigen 1550 Byte. DF verhindert Fragmentierung.','Lokale VLANs dürfen identisch sein.','Beide Tunnelendpunkte sind erreichbar.'],
 ['Common VNI and successful 1500-byte inner IP probes between hosts with outer DF','Small pings between VTEPs','Matching local VLAN numbers'],
 ['Die große Probe prüft den Overlay-Pfad samt Kapselung.','Kleine Underlay-Pakete testen das Budget und die VNI nicht.','Gleiche VLANs gab es bereits vorher.']],
 ['4.4','Failover drill','Policy: withdraw primary default on probe failure and use standby.\nPinned SLA 7 timeout | track 7 down | track 8 up (loopback)\nPrimary default AD 1 track 8 | backup default AD 250 via 192.0.2.9\nIndependent next-hop lookup: no route to 192.0.2.9 even with primary removed.',
 ['Primary tracks the wrong object','Backup next hop cannot resolve','AD 250 can never be installed','SLA 7 reports success'],
 ['Track 8 hängt am Loopback und reagiert nicht auf den Ausfall.','Auch nach dem Rückzug braucht das Ersatzziel einen auflösbaren Next Hop.','250 ist als schwebende Distanz verwendbar.','Timeout und Track 7 down bestätigen den Ausfall.'],
 ['During failure observe standby forwarding, then restore the probe and confirm primary forwarding','Check track 7 down only','Read the static configuration only'],
 ['Ausfall und Rückkehr prüfen beide Datenpfade.','Das Objekt war schon vorher down.','Konfiguration belegt keine Auflösung im Betrieb.']],
 ['5.2.a','Policy migration','Goal: only 10.4.0.0/26 may reach HTTPS on 192.0.2.8.\nInbound extended ACL on client LAN\n10 deny ip any any (hits increasing)\n20 permit tcp 10.4.0.0 0.0.0.127 host 192.0.2.8 eq 443\nImplicit deny follows.',
 ['Line 10 shadows the permit','Line 20 includes extra clients','TCP port must be 80','Destination should use any'],
 ['Die erste passende Zeile beendet die Suche.','Die Wildcard .127 umfasst 128 Adressen. Gefordert sind 64 mit .63.','HTTPS nutzt hier TCP 443.','Das Ziel ist auf einen einzelnen Server beschränkt.'],
 ['Confirm .62 succeeds, .65 fails and other destinations stay blocked','Confirm .62 succeeds only','Confirm .65 fails only'],
 ['Positivtest, Grenzfall und Zielbindung prüfen die gesamte Vorgabe.','Eine zu breite Freigabe lässt .62 ebenfalls durch.','Eine Totalsperre erfüllt den Negativtest allein.']],
 ['6.5','API rollout','Two independent requests to the same RESTCONF endpoint. TLS verified.\nJob A: GET → 401, token expired\nJob B: authenticated PUT → 415, Content-Type text/plain\nServer accepts application/yang-data+json. Body validates against YANG.',
 ['Expired credentials in job A','Unsupported media type in job B','Untrusted certificate','Malformed payload structure'],
 ['401 und das Ablaufdatum sprechen für eine neue Anmeldung.','415 weist auf den Medientyp. Der Server erwartet YANG-JSON.','Die TLS-Prüfung war erfolgreich.','Die Struktur wurde bereits gegen das Modell geprüft.'],
 ['GET succeeds with fresh token, PUT succeeds and read-back matches desired state','TLS handshake succeeds','Retry both original requests unchanged'],
 ['Status und Rücklesen bestätigen Zugriff und Änderung.','TLS war bereits intakt.','Die Ursachen bleiben bei einer bloßen Wiederholung bestehen.']]
]
function pairItems(i){
 const [code,title,exhibit,a,b,c,d]=combined[i]
 return [[a,b],[c,d]].map(([opts,reasons],j)=>({
  ...choices(title,j?'Which verification best demonstrates recovery?':'Which two configuration or operational faults are present?',opts,reasons),
  code,exhibit,id:'Z'+(i+1)+'-'+(j+1),text:j?'Choose one.':'Choose two.',...(!j?{multi:[0,1],selected:[]}:{})
 }))
}
function pairMenu(){
 const history=Learn.read().filter(e=>e.src==='Kombifall')
 show('<section><small>DIAGNOSE · ZWEI FEHLER</small><h1>Kombifälle</h1><div class="grid">'+combined.map(([code,title],i)=>{
 const e=history.filter(e=>e.id==='Z'+(i+1)).at(-1)
 return '<button onclick="openPair('+i+')">'+code+' · '+title+'<br>'+(e?e.ok?'✓ Gelöst':'Wiederholen':'Offen')+'</button>'
 }).join('')+'</div><button onclick="home()">Lernprofil</button></section>')
}
function openPair(i){
 const items=pairItems(i),start=Date.now(),x=items[0]
 function draw(){
  show('<section><small>'+x.code+' · INCIDENT</small><h1>'+x.title+'</h1><pre>'+esc(x.exhibit)+'</pre>'+items.map((q,j)=>'<fieldset><legend>'+q.prompt+'</legend>'+q.order.map(k=>'<label style="display:block;padding:6px"><input type="'+(j?'radio':'checkbox')+'" name="part'+j+'" value="'+k+'"> '+esc(q.opts[k])+'</label>').join('')+'</fieldset>').join('')+'<button id="gradePair" disabled>Abgeben</button> <button onclick="pairMenu()">Übersicht</button></section>')
  view.querySelectorAll('input').forEach(el=>el.onchange=()=>{
   const chosen=[...view.querySelectorAll('input[name=part0]:checked')].map(n=>+n.value)
   x.selected=chosen
   if(el.name==='part1')items[1].pick=+el.value
   view.querySelectorAll('input[name=part0]:not(:checked)').forEach(n=>n.disabled=chosen.length===2)
   $('gradePair').disabled=!items.every(placed)
  })
  $('gradePair').onclick=()=>{
   const ok=items.every(solved)
   Learn.log('Kombifall',x.code,'Z'+(i+1),ok,3,false,Date.now()-start)
   show('<section><h1>'+(ok?'Vollständig gelöst':'Noch offen')+'</h1><pre>'+esc(x.exhibit)+'</pre>'+items.map(q=>'<h2>'+q.prompt+'</h2>'+reasonList(q,q.reasons)).join('')+studyLinks(x.code)+'<button onclick="pairMenu()">Kombifälle</button> <button onclick="home()">Lernprofil</button></section>')
  }
 }
 draw()
}

function dashboard(next,due){
 const goals=Object.keys(cards).sort().map(c=>({c,...evaluateSkill(all.filter(e=>e.code===c),Date.now(),c)}))
 const count=k=>goals.filter(x=>x[k]).length
 const weak=goals.filter(x=>!x.ready).sort((a,b)=>Number(!!b.n)-Number(!!a.n)||a.ratio-b.ratio)
 const focus=goal(next?.code||'')[0]||weak[0]?.c||goals[0].c
 const track=archive.slice(-8).map((e,i)=>'<button onclick="report('+(Math.max(0,archive.length-8)+i)+')">'+letter(e.form)+' · '+new Date(e.date).toLocaleDateString('de-DE')+'<br><progress max="60" value="'+points(e)+'"></progress> '+points(e)+'/60</button>').join('')
 const pilot=JSON.parse(localStorage.getItem('pilot5')||'null'),peer=JSON.parse(localStorage.getItem('peer5')||'null')
 const line=x=>'<div class="goalRow" data-domain="'+x.c[0]+'" data-state="'+[!x.ready?'open':'ready',x.live?'live':'missing',x.theory?'known':'learn'].join(' ')+'"><strong>'+x.c+' · '+names[x.c[0]-1]+'</strong><span>Wissen '+(x.theory?'✓':x.knowledge+' bearbeitet')+' · Prüfung '+(x.ready?'✓':'offen')+' · CML '+(x.device?(x.live?'✓':'erneut prüfen')+' (Lab '+esc(String(x.device.id))+', '+new Date(x.device.t).toLocaleDateString('de-DE')+')':'—')+(x.grader?' · Geräte-Grader '+(x.grader.ok?'✓':'offen')+' (Lab '+esc(String(x.grader.id))+')':'')+'</span><small>'+esc(x.open.join(' · ')||'Prüfkriterien erfüllt')+'</small><div><button onclick="recall(\''+x.c+'\')">Üben</button> <a href="/CML-Labs/'+labfiles[destinations[x.c]]+'">Lab '+destinations[x.c]+'</a></div></div>'
 return '<section class="plan"><small>ENCOR / 350-401 &nbsp; · &nbsp; '+due+' THEMEN FÄLLIG</small><h1>'+names[focus[0]-1]+' · '+focus+'</h1><p>Nächster Lernschritt · '+(goals.find(x=>x.c===focus).open[0]||'Wissen festigen')+'</p><nav><button onclick="recall(\''+focus+'\')">Jetzt üben</button><button onclick="pairMenu()">6 Kombifälle</button><a href="#goals" onclick="document.getElementById(\'goals\').open=true">Lernziele</a><a href="#finals">Prüfungen ↓</a></nav></section>'+
 '<section><div class="grid">'+[['theory','Wissen'],['ready','Prüfungskriterien'],['live','CML-Prüfungen bestanden']].map(([k,title])=>'<div class="metric">'+title+'<strong class="big">'+count(k)+(k==='live'?' Ziele':' / '+goals.length)+'</strong>'+(k==='live'?'Nur CML Exam':'<progress max="'+goals.length+'" value="'+count(k)+'"></progress>')+'</div>').join('')+'</div><p>Wissen ab acht verschiedenen Aufgaben der Stufen 1–3 und 85 % richtigen letzten Antworten. Die separate Prüfungswertung berücksichtigt Transfer, Zeit und Wiederholungen. CML zählt das letzte Ergebnis einer Live-Prüfung pro Lernziel. Nur ein Teil der Ziele besitzt ein Reparaturlab. Ein Strich bedeutet fehlenden Nachweis.</p>'+
 '<h2>Schwerpunkte</h2><div class="grid">'+(weak.filter(x=>x.n).slice(0,3).map(x=>'<button onclick="recall(\''+x.c+'\')">'+x.c+' · '+Math.round(100*x.ratio)+' % richtig<br>'+esc(x.open[0])+'</button>').join('')||'Noch keine offenen Themen mit bewerteten Versuchen.')+'</div><h2>Prüfungsverlauf</h2><div class="grid">'+(track||'Hier erscheinen die letzten acht Ergebnisse.')+'</div>'+
 '<details id="goals"><summary>Alle Lernziele · Nachweise und Übungen</summary><select aria-label="Domäne" id="domainFilter" onchange="filterGoals()"><option value="">Alle Domänen</option>'+names.map((n,i)=>'<option value="'+(i+1)+'">'+n+'</option>').join('')+'</select> <select aria-label="Status" id="stateFilter" onchange="filterGoals()"><option value="">Alle Nachweise</option><option value="learn">Wissen offen</option><option value="open">Prüfung offen</option><option value="ready">Prüfkriterien erfüllt</option><option value="missing">CML-Erfolg offen</option><option value="live">CML-Erfolg vorhanden</option></select><p id="hits"></p>'+goals.map(line).join('')+'</details>'+
 '<details><summary>Qualitätssicherung · Ausgabe 5</summary><p>Letzter lokaler Import. '+(peer?peer.confirmed+' von '+peer.total+' zweifach bestätigt, '+peer.issues+' mit Einwänden.':'Keine Fachprotokolle verglichen.')+' '+(pilot?pilot.profiles+' Pilotprofile, '+pilot.covered+'/360 Positionen mit mindestens 30 Beobachtungen, '+pilot.flags+' zur Sichtung.':'Keine Pilotgruppe importiert.')+' Identität, Unabhängigkeit und Repräsentativität sind ungeprüft.</p></details></section>'
}
function filterGoals(){
 let n=0
 for(const row of view.querySelectorAll('.goalRow')){
  row.hidden=!!(($('domainFilter').value&&row.dataset.domain!==$('domainFilter').value)||!row.dataset.state.includes($('stateFilter').value))
  if(!row.hidden)n++
 }
 $('hits').textContent=n+' Lernziele'
}
