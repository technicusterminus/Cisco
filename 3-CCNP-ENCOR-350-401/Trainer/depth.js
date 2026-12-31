// Independent cases complement the least represented objectives of forms A–F.
// Each case uses a separate decision or observation, including a physical match task.
const depthSets={
 '2.1.a':['Hypervisor',
  ['A branch appliance boots a virtualization layer directly from flash. A small management VM starts next. If the management VM stops, the packet processing guests continue forwarding. How should the platform be classified?','Type 1, the virtualization layer controls the hardware','Type 2, a management VM exists','A container host sharing one guest kernel','Entscheidend ist die direkt auf der Hardware laufende Virtualisierungsschicht. Eine separate Verwaltungs-VM macht sie nicht zu einer Anwendung im Hostbetriebssystem.'],
  ['A developer starts a router simulator as an application on a laptop. The host OS installs a kernel update and reboots. All simulated routers stop. Which dependency explains the common outage?','The hosted hypervisor depends on the host OS','A separate management guest became unavailable','The physical uplink lost its native segment','Ein gehosteter Hypervisor hängt vom laufenden Hostbetriebssystem ab. Ein verlorener Uplink würde die Erreichbarkeit beeinträchtigen, ohne alle Gäste zu beenden.'],
  ['Two virtual firewalls run on different clusters but both boot from one storage array. What remains a common failure domain even if both hypervisors run directly on hardware?','The shared boot storage','The local recovery console attached to a single host','The management VM of the first cluster alone','Beide Instanzen beziehen ihr Startabbild vom selben Speicher. Unterschiedliche Hosts beseitigen diese Abhängigkeit beim Neustart nicht.'],
  ['Match each deployment observation to its implication.',['Boots directly on server hardware','Runs inside a desktop operating system','Two guests use one server'],['Type 1 hypervisor','Type 2 hypervisor','Shared host failure domain','Guaranteed site resilience'],'Die Startreihenfolge bestimmt den Typ. Gäste auf demselben physischen Server teilen sich dessen Ausfallrisiko.']],
 '2.1.b':['Virtual machines',
  ['During maintenance a virtual router is moved to a new host. Its virtual NIC retains its MAC address. Why can the upstream switch still send unicast frames toward the old host?','The forwarding entry has not moved to the new port','The virtual router needs a new IP subnet','The virtual NIC must obtain a physical serial number','Die Weiterleitung folgt der Zuordnung von MAC-Adresse und Port. Ein vom neuen Standort gesendeter Frame ermöglicht das Umlernen.'],
  ['A virtual firewall shows low guest CPU use but high CPU ready time during peak hours. Which condition best explains the delay?','The VM is runnable but waits for host CPU scheduling','The guest has an idle vCPU while the host is idle','The guest is waiting for an external DNS reply','Hohe Wartezeit auf einen CPU-Zeitschlitz zeigt Ressourcenkonkurrenz auf dem Host. Die Auslastung im Gast allein erfasst diesen Engpass nicht.'],
  ['A lab VM was cloned while powered off. Both copies now announce the same static IPv4 address from different MAC addresses. What must change before connecting the clone to the same segment?','Assign the clone a unique IPv4 address','Increase the virtual disk size','Keep the IP address and change only the NIC vendor','Zwei Teilnehmer beanspruchen dieselbe Adresse. Unterschiede bei der Hardwarekennung lösen den Adresskonflikt nicht.'],
  ['Match the measurement to the first resource to investigate.',['CPU ready time rises','Guest swaps during peak load','Virtual disk latency spikes'],['Host processor scheduling','Available guest memory','Storage path','DNS search suffix'],'CPU-Wartezeit, Auslagerung und Plattenlatenz weisen auf unterschiedliche Ressourcen hin. Prüfe die betroffene Ebene zuerst.']],
 '2.1.c':['Virtual switching',
  ['Two VMs communicate on one host and one virtual switch without an uplink. Which location can observe their unicast traffic?','A mirror on the virtual switch','A passive tap on the unused uplink','The physical default gateway','Lokaler Verkehr im gleichen Segment kann vollständig im virtuellen Switch verbleiben. Eine Messung am physischen Uplink verpasst ihn.'],
  ['A port group sends tagged traffic for segment 80. The physical uplink allows 10 and 20 only. Local VMs communicate but remote peers fail. Which change preserves segmentation?','Add 80 to the permitted segments on the uplink path','Replace the uplink list with 80 only','Move all guests to the untagged management segment','Die Freigabe muss durchgehend sein. Das Ergänzen von 80 erhält den bisherigen Verkehr in 10 und 20.'],
  ['A single guest works through uplink A but fails after failover to uplink B. Other port groups work on both. What should be compared first?','The permitted tags on each uplink for this port group','The default gateway on the affected virtual machine','The guest route metric for an unchanged default gateway','Die Abhängigkeit vom Uplink und einer einzelnen Portgruppe spricht für eine unterschiedliche Tag-Freigabe.'],
  ['Match each connection point to its role.',['Guest attachment','Shared forwarding policy for guest ports','Physical network exit'],['Virtual NIC','Port group','Host uplink','Snapshot chain'],'Die virtuelle Netzwerkkarte verbindet den Gast. Die Portgruppe bündelt Regeln und der Uplink verbindet den Host mit dem physischen Netz.']],
 '2.3.b':['VXLAN',
  ['Two leaves can reach their tunnel endpoints. Segment 30 maps to VNI 50030 on leaf A and VNI 50031 on leaf B. No translation is configured. Why do the hosts remain isolated?','They belong to different overlay broadcast domains','They must have identical tunnel endpoint addresses','The underlay needs to learn every tenant MAC address','Die VNI trennt die virtuellen Segmente. Erreichbare Tunnelendpunkte belegen nur den Transport.'],
  ['An inner Ethernet frame is 1514 bytes without FCS. The outer IPv4, UDP and VXLAN headers total 36 bytes. No fragmentation is permitted. What minimum underlay IP MTU carries the packet?','1550 bytes','1564 bytes','1536 bytes','1514 plus 36 ergeben 1550 Byte für das äußere IP-Paket. Der äußere Ethernet-Header zählt nicht zur IP-MTU.'],
  ['Known unicast works between two leaves. Broadcast discovery from leaf A never reaches leaf B. The deployment uses static ingress replication. Which evidence is most relevant?','The VNI replication peer list on leaf A','The entropy value used to hash a known unicast flow','The source MAC address of a known unicast flow','Bei Ingress Replication erzeugt der sendende Tunnelendpunkt Kopien für die eingetragenen Partner. Ein fehlender Partner kann Broadcasts verlieren.'],
  ['Match each packet field to its function.',['Outer destination IP','24-bit identifier','Inner destination MAC'],['Remote VTEP','Overlay segment','Tenant destination','Routing process number'],'Im Transportnetz wird zur äußeren Zieladresse geroutet. Die VNI identifiziert das Segment und die innere MAC-Adresse das Ziel darin.']],
 '4.4':['IP SLA',
  ['The probe is defined. The status reports no start time and no return code. The destination responds to manual probes. What is missing?','A schedule for the operation','A longer recovery delay on the track object','An additional static return route','Die Definition legt die Messung an. Ohne Zeitplan entstehen keine Messwerte, selbst wenn das manuelle Ziel erreichbar ist.'],
  ['A primary route is removed when a probe fails. The probe then succeeds over the backup, restoring the failed primary repeatedly. How can this feedback loop be prevented?','Keep the probe destination reachable exclusively through the primary path','Lower the administrative distance of the backup below the primary','Remove the return path for both circuits','Die Messung muss eindeutig den überwachten Pfad testen. Eine feste Zielroute mit geeigneter Absicherung verhindert, dass die Ersatzleitung einen falschen Erfolg liefert.'],
  ['An echo operation uses a threshold of 50 ms and a timeout of 500 ms. The last reply took 86 ms. How should a reachability track interpret this valid late response?','Reachable, with the threshold exceeded','Unreachable because the threshold expired','No sample because the timeout is longer than the reply','86 ms liegen über dem Schwellwert und unter dem Timeout. Ein Reachability-Track wertet auch eine Antwort oberhalb des Schwellwerts als erreichbar.'],
  ['Match each measurement to the required component.',['Start a recurring operation','Expose a Boolean state to routing','Delay restoration after recovery'],['Operation schedule','Tracking object','Up delay','Higher probe payload size'],'Zeitplan, Objektstatus und Verzögerung erfüllen getrennte Aufgaben. Eine Verzögerung beim Wiederanlauf vermindert instabiles Umschalten.']],
 '4.5':['Catalyst Center',
  ['A site shows unusual application latency only on weekdays at noon. Operations needs deviations relative to normal behavior for that site. Which approach best supports this request?','Compare telemetry against a learned time-dependent baseline','Apply the same static delay limit to every site','Push a new template before collecting measurements','Eine zeitbezogene Basislinie berücksichtigt typische Lastmuster. Für die Ursache einer Abweichung werden anschließend weitere Befunde benötigt.'],
  ['A configuration rollout completed successfully but clients still report slow service. What should an operator compare to determine whether service improved?','Client experience and application health before and after deployment','The deployment job status and the controller inventory refresh time','The number of devices reporting the template as installed','Der Abschluss der Verteilung bestätigt den Auftrag. Erst der Vorher-Nachher-Vergleich der Dienstqualität bewertet die Wirkung.'],
  ['An anomaly alert correlates client failures with an uplink event. The proposed change affects 40 sites. What is the most defensible next action?','Validate the affected path and test the change on a limited scope','Roll out globally after verifying that the template compiles','Adjust alert thresholds across sites to match the affected uplink','Eine Korrelation liefert eine Hypothese. Topologie, Zeitpunkt und eine begrenzte Erprobung senken das Risiko einer wirkungslosen Änderung.'],
  ['Match each operational need to a workflow.',['Discover managed devices','Apply an approved configuration','Identify an unusual health trend'],['Inventory discovery','Template deployment','Anomaly analysis','Local console authentication'],'Erfassung, Verteilung und Zustandsanalyse wirken in verschiedenen Phasen des Betriebs.']],
 '6.4':['Controller APIs',
  ['A controller accepts a deployment and returns a task identifier. The client times out before the next request. What should the client do first to avoid duplicate work?','Query the existing task and inspect its result','Submit the same change under a new task immediately','Delete the device inventory entry','Ein angenommener Auftrag kann im Hintergrund weiterlaufen. Die Aufgabenkennung erlaubt die Statusprüfung vor einem erneuten Schreibzugriff.'],
  ['An inventory endpoint returns 100 devices and a continuation link. The dashboard shows 260 devices. What should the script do before reporting missing devices?','Follow the continuation links until exhausted and deduplicate device IDs','Assume the first page represents the complete inventory','Start a configuration job for the absent devices','Die Antwort enthält nur eine Seite. Die weiteren Verweise und eine eindeutige Gerätekennung ermöglichen einen vollständigen Abgleich.'],
  ['An automation job must find branches whose current transport loss exceeds the SLA. Device templates show identical settings. Which data should the job query?','Operational tunnel statistics for the relevant measurement interval','The intended loss limits configured on each transport and policy class','The provisioning status and the last successful configuration timestamp','Vorlagen beschreiben die Sollkonfiguration. Aktuelle Verlustwerte stammen aus zeitbezogenen Betriebsdaten der betroffenen Tunnel.'],
  ['Match the response data to its purpose.',['Persistent device identifier','Deployment task identifier','Transport loss time series'],['Join inventory records','Track asynchronous progress','Evaluate observed service quality','Select a local privilege level'],'Gerätekennung, Auftragskennung und Messreihe beantworten jeweils eine andere Betriebsfrage.']]
}


function depthItems(code){
 const [title,...rows]=depthSets[code]
 return rows.map(([prompt,a,b,c,why],index)=>{
  const common={id:'DPT-'+code+'-'+index,title,code,prompt}
  if(Array.isArray(a))return {...common,targets:a,opts:b,why:c,order:shuffle([0,1,2,3]),places:shuffle([0,1,2]),a:[null,null,null]}
  return {...common,opts:[a,b,c],why,answer:0,order:shuffle([0,1,2])}
 })
}
function depthProgress(){
 const last=new Map(Learn.read().filter(e=>e.src==='Vertiefung').map(e=>[e.id,e]))
 return Object.entries(depthSets).map(([code,[title]])=>{
  const items=depthItems(code),right=items.filter(x=>last.get(x.id)?.ok).length
  return {code,title,right,seen:items.filter(x=>last.has(x.id)).length}
 }).sort((a,b)=>a.right-b.right||b.seen-a.seen)
}
function depthMenu(){
 const topics=depthProgress()
 show('<section><small>VERTIEFUNG · 28 AUFGABEN</small><h1>Sieben Themen im Praxistest</h1><p>Jede Runde enthält drei Entscheidungen und eine Zuordnung per Drag and Drop. Offene Aufgaben stehen beim nächsten Einstieg zuerst.</p><div class="grid">'+topics.map(t=>'<div class="metric"><small>'+t.code+'</small><h3>'+t.title+'</h3><p>'+t.right+' / 4 gelöst · '+(4-t.seen)+' neu</p><progress value="'+t.right+'" max="4"></progress><p><button data-depth="'+t.code+'">'+(t.right===4?'Wiederholen':t.seen?'Fortsetzen':'Starten')+'</button></p></div>').join('')+'</div><button onclick="home()">Lernprofil</button></section>')
 view.querySelectorAll('[data-depth]').forEach(el=>el.onclick=()=>depthRound(el.dataset.depth))
}
function depthRound(code){
 const last=new Map(Learn.read().filter(e=>e.src==='Vertiefung').map(e=>[e.id,e]))
 const open=depthItems(code).filter(x=>!last.get(x.id)?.ok)
 const queue=open.length?open:depthItems(code)
 let hits=0
 function ask(i){
  if(i===queue.length){
   show('<section><h1>'+hits+' / '+i+' richtig</h1><p>'+esc(depthSets[code][0])+' · '+code+'</p><nav><button class="primary" onclick="depthMenu()">Vertiefung</button><button onclick="coachDetails()">Fehlercoach</button><button onclick="home()">Lernprofil</button></nav></section>')
   return
  }
  const x=queue[i],start=Date.now()
  show('<section lang="en"><small>'+x.code+' · '+(i+1)+' / '+queue.length+'</small><h2>'+x.title+'</h2><p>'+esc(x.prompt)+'</p>'+
   (x.targets?'<p>Drag one item to each target. One item is unused.</p><div class="tiles"><div id="valuePool"></div><div id="valueZones"></div></div>':
    x.order.map(j=>'<label class="depthOption"><input type="radio" name="choice" value="'+j+'">'+esc(x.opts[j])+'</label>').join(''))+
   '<nav><button id="depthSubmit" class="primary" disabled>Submit</button><button onclick="depthMenu()">Exit</button></nav></section>')
  const ready=()=>{$('depthSubmit').disabled=!placed(x)}
  if(x.targets){
   function draw(){
    $('valuePool').replaceChildren();$('valueZones').replaceChildren()
    placeValues(x,draw);ready()
   }
   draw()
  }else view.querySelectorAll('[name=choice]').forEach(r=>r.onchange=()=>{x.pick=+r.value;ready()})
  $('depthSubmit').onclick=()=>{
   if(!placed(x))return
   const ok=solved(x)
   hits+=Number(ok)
   Learn.log('Vertiefung',code,x.id,ok,3,false,Date.now()-start,Date.now(),ok?'':inferCause(x,false))
   const solution=x.targets?x.targets.map((v,j)=>v+' → '+x.opts[j]).join('\n'):x.opts[x.answer]
   show('<section><small>'+code+' · '+(i+1)+' / '+queue.length+'</small><h2>'+(ok?'Richtig':'Noch offen')+'</h2><p lang="en">'+esc(x.prompt)+'</p><pre lang="en">'+esc(solution)+'</pre><p>'+esc(x.why)+'</p><nav><button id="depthNext" class="primary">Weiter</button><button onclick="depthMenu()">Zur Übersicht</button></nav></section>')
   $('depthNext').onclick=()=>ask(i+1)
  }
 }
 ask(0)
}
// One navigation point shared by practice, exams, the local journal and calibration.
function openDesk(id){
 const el=$(id)
 if(!el)return
 if(el.tagName==='DETAILS')el.open=true
 else if(id==='calibration')el.querySelector('details').open=true
 el.scrollIntoView({block:'start'})
}
function studyDesk(){
 const now=Date.now(),due=coachQueue(all,archive,now).filter(x=>x.due<=now)
 const rows=depthProgress(),next=rows.find(t=>t.right<4)
 const cml=all.filter(e=>e.src==='Lab Grader CML Blind')
 const used=new Set(cml.map(e=>e.id))
 const first=due[0]
 const action=first?'<button class="primary" id="nextReview" onclick="coachDrill(\''+first.code+'\',\''+first.k+'\')">Fällige Übung · '+first.code+'</button>':next?'<button class="primary" onclick="depthRound(\''+next.code+'\')">Weiter mit '+next.title+'</button>':'<button class="primary" onclick="openDesk(\'goals\')">Lernziele ansehen</button>'
 return '<section class="desk"><nav aria-label="Schnellzugriff">'+action+
  '<button id="intensiveMenu" onclick="Intensive.menu()">Intensivlabs · 15 min</button><button onclick="depthMenu()">Vertiefung · '+rows.reduce((s,t)=>s+t.right,0)+'/28</button><button id="deskCml" onclick="cmlDesk()">CML · '+used.size+'/'+incidentPool.length+'</button><button onclick="openDesk(\'goals\')">Lernziele</button><button onclick="openDesk(\'finals\')">Prüfungen</button><button onclick="openDesk(\'calibration\')">Kalibrierung</button></nav></section>'
}
function cmlDesk(){
 const history=Learn.read().filter(e=>e.src==='Lab Grader CML Blind').sort((a,b)=>b.t-a.t)
 const visited=new Set(history.map(e=>e.id.padStart(2,'0')))
 const passed=new Set(history.filter(e=>e.ok).map(e=>e.id))
 const summary=history.slice(0,8).map(e=>'<article class="metric"><strong>Lab '+esc(e.id)+' · '+(e.ok?'Bestanden':'Offen')+'</strong> · '+new Date(e.t).toLocaleDateString('de-DE')+' · '+Math.round(e.ms/1000)+' s'+Learn.topics([e]).map(r=>'<p>'+esc(r.code)+' · '+(r.ok?'Ziel erreicht':(causeBook[r.cause]?.[0]||'Offen')+' '+coachAction(r.code,r.cause))+'</p>').join('')+'</article>').join('')
 show('<section class="coachHero"><small>LIVE · BLINDDIAGNOSE</small><h1>'+visited.size+' / '+incidentPool.length+' Topologien bearbeitet</h1><p>'+passed.size+' bestanden · '+(incidentPool.length-visited.size)+' noch unbekannt</p><nav><button onclick="home()">Lernprofil</button><button id="syncCml">Ergebnisse aktualisieren</button></nav></section>'+
 '<section><h2>Nächster Fall</h2><p>Der Starter wählt zuerst eine unbekannte Topologie. Öffne nur die im Terminal genannte Kopie. Die 20 Minuten beginnen mit der englischen Störungsmeldung. Gib nach der Funktionskontrolle im Terminal ab.</p><p>Für die schwierigere Variante startet <strong>ENCOR-Intensiv.cmd</strong> ein 15-Minuten-Lab mit kombinierten Fehlern. Bei fünf Topologien prüft der Grader zusätzlich frisch erzeugten Verkehr und die Änderung der Zähler.</p><p>Starte für die reguläre Runde <strong>ENCOR-Blind.cmd</strong> im ENCOR-Ordner. Das Kennwort wird verdeckt im Terminal abgefragt. Für den direkten Aufruf aus dem ENCOR-Ordner kannst du auch diesen Befehl verwenden.</p><pre id="deskCommand">.\\ENCOR-Blind.cmd</pre><button id="copyCml">Befehl kopieren</button> <span id="copyNote" role="status"></span></section>'+
 '<section><h2>Letzte Blinddiagnosen</h2>'+(summary||'<p>Noch keine persönliche Abgabe. Selbsttests zählen nicht.</p>')+'</section>')
 $('syncCml').onclick=async()=>{await home();cmlDesk()}
 $('copyCml').onclick=async()=>{
  try{await navigator.clipboard.writeText($('deskCommand').textContent);$('copyNote').textContent='Kopiert'}
  catch{$('copyNote').textContent='Bitte den Befehl im Feld markieren und kopieren.'}
 }
}
