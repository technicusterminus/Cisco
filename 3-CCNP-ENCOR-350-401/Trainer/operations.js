// Two independent operations for each practical objective. Variations of the
// same command count once for the practical requirement.
const operations={
'2.2.a':[
['On routed Gi@ already assigned to BLUE, set address 10.@.0.1/24. Start in global configuration mode.','interface Gi@;ip address 10.@.0.1 255.255.255.0','Nach dem VRF-Wechsel braucht die Schnittstelle ihre Adresse im neuen Kontext.'],
['Install the static IPv4 route 10.@.0.0/16 in BLUE via directly reachable 192.0.2.@. Use a dotted mask.','ip route vrf BLUE 10.@.0.0 255.255.0.0 192.0.2.@','Die VRF gehört vor das Zielpräfix. Der nächste Hop muss in dieser Tabelle auflösbar sein.']],
'2.2.b':[
['Create Tunnel@ using the default IPv4 GRE mode. Select Loopback0 as source and 192.0.2.@ as destination, in that order.','interface Tunnel@;tunnel source Loopback0;tunnel destination 192.0.2.@','Die Tunnelenden müssen über das Underlay erreichbar bleiben. Eine Route durch den eigenen Tunnel würde Rekursion verursachen.'],
['Attach the existing IPsec profile SECURE to Tunnel@. Start in global configuration mode.','interface Tunnel@;tunnel protection ipsec profile SECURE','Das Profil liefert den kryptografischen Schutz für den GRE-Tunnel. Eine Tunnelkennung allein verschlüsselt nichts.']],
'3.1.a':[
['Gi1 already carries VLAN 2. Add VLAN @ without replacing the allowed list.','interface Gi1;switchport trunk allowed vlan add @','add erhält bestehende VLANs. Prüfe danach die aktiven VLANs am Trunk.'],
['Gi2 is already a trunk. Assign untagged ingress frames to VLAN @ with native tagging disabled.','interface Gi2;switchport trunk native vlan @','Die native Zuordnung muss zur Gegenseite passen. Die Access-Einstellung wäre am Trunk wirkungslos.']],
'3.1.b':[
['Place compatible unused Gi1 into group @. Initiate LACP toward a passive peer.','interface Gi1;channel-group @ mode active','Bei passiver Gegenstelle muss hier die aktive Seite die Aushandlung beginnen.'],
['Port-channel@ is an existing four-member LACP bundle. Require three active links using port-channel min-links.','interface Port-channel@;port-channel min-links 3','Unterhalb der Mindestzahl darf das Bündel trotz einzelner aktiver Ports nicht weiterleiten.']],
'3.1.c':[
['Configure an explicit STP bridge priority of 8192 for VLAN @.','spanning-tree vlan @ priority 8192','Die Prioritätsstufe ist ein Vielfaches von 4096. Eine kleinere Bridge-ID gewinnt.'],
['Protect downstream interface Gi@ against superior BPDUs without shutting it on inferior BPDUs.','interface Gi@;spanning-tree guard root','Root Guard schützt die Root-Position und unterscheidet damit zwischen normalen und überlegenen BPDUs.']],
'3.2.b':[
['Enable IPv4 OSPF process @ in area 0 directly on Gi1.','interface Gi1;ip ospf @ area 0','Die Angabe der Area erfolgt am Interface. Die lokale Prozessnummer darf beim Nachbarn anders sein.'],
['Keep advertising the existing OSPFv2 user network on Gi2 in process @ but suppress neighbor discovery there.','router ospf @;passive-interface Gi2','Die passive Schnittstelle bleibt Teil des Prozesses und sendet keine Hellos mehr.']],
'3.2.c':[
['In BGP 65000 define the directly connected peer 192.0.2.@ in AS 65100. Default IPv4 activation applies.','router bgp 65000;neighbor 192.0.2.@ remote-as 65100','remote-as bezeichnet die Gegenstelle. Unterschiedliche AS-Nummern legen eine externe Sitzung fest.'],
['In classic BGP 65000 originate the installed 10.@.0.0/16 using network and an explicit mask.','router bgp 65000;network 10.@.0.0 mask 255.255.0.0','Das Präfix einschließlich Maske muss exakt in der lokalen Routingtabelle vorhanden sein.']],
'3.3.b':[
['Create a permanent one-to-one translation for inside host 10.0.0.@ using public address 192.0.2.@. Roles exist.','ip nat inside source static 10.0.0.@ 192.0.2.@','Die interne Adresse steht vor ihrer außen sichtbaren Repräsentation.'],
['Use the address on Gi2 for many inside clients selected by existing standard ACL @. Configure overload only.','ip nat inside source list @ interface Gi2 overload','Die Portübersetzung unterscheidet mehrere Sitzungen trotz gemeinsamer Außenadresse.']],
'3.3.c':[
['On Gi1 set HSRP group @ priority to 120, then allow it to reclaim the active role immediately.','interface Gi1;standby @ priority 120;standby @ preempt','Die Priorität legt die Bevorzugung fest. Preemption erlaubt die Übernahme bei noch aktivem Partner.'],
['On Gi2 configure HSRP group @ to decrement priority by 35 when existing object 8 goes down.','interface Gi2;standby @ track 8 decrement 35','Die Objekt-ID ist von der Gruppennummer unabhängig. Prüfe die resultierende Priorität gegen die des Partners.']],
'4.2':[
['Apply existing IPv4 Flexible NetFlow monitor FLOW@ to incoming traffic on Gi1.','interface Gi1;ip flow monitor FLOW@ input','Der Monitor erfasst am Eingang die Pakete vor der Weiterleitung.'],
['Set the destination of existing flow exporter OUT to 192.0.2.@ and transport to UDP 2055.','flow exporter OUT;destination 192.0.2.@;transport udp 2055','Exporter und Collector benötigen denselben Zielport. Die Cache-Erfassung bestätigt noch keinen Export.']],
'4.3':[
['On a switch supporting session 1, mirror only received traffic on Gi1 to unused Gi@. Configure source first.','monitor session 1 source interface Gi1 rx;monitor session 1 destination interface Gi@','rx bezieht sich auf die Sicht des Switches und umfasst die vom Endgerät empfangenen Frames.'],
['Prepare existing VLAN @ to transport remote SPAN copies across switches.','vlan @;remote-span','Das Spiegel-VLAN wird auf dem durchgehenden Layer-2-Pfad benötigt.']],
'4.4':[
['Build new IP SLA @ as ICMP echo to 192.0.2.@ sourced from Gi2. Do not schedule it yet.','ip sla @;icmp-echo 192.0.2.@ source-interface Gi2','Die Quellwahl prüft auch die Rückroute zum gewünschten Anschluss.'],
['Schedule existing IP SLA @ to start immediately and run forever. Specify life first.','ip sla schedule @ life forever start-time now','Die Definition der Operation legt keinen aktiven Messzeitraum fest.']],
'4.6':[
['Router R@ already has AAA and SSH. Enable the IOS XE model-driven NETCONF service with one global command.','netconf-yang','Eine vorhandene SSH-Sitzung allein stellt keinen NETCONF-Dienst bereit. Prüfe danach das hello.'],
['Router R@ already has AAA. Enable the secure HTTP server and then the RESTCONF service on IOS XE.','ip http secure-server;restconf','HTTPS sichert die Verbindung. Der Dienst benötigt zusätzlich seine eigene Aktivierung.']],
'5.1.a':[
['On R@ without AAA, restrict VTY 0–4 to incoming SSH and then use local accounts. Existing keys and users are valid.','line vty 0 4;transport input ssh;login local','Die Transportrichtung und die Benutzerprüfung erfüllen getrennte Aufgaben.'],
['On R@ disconnect idle VTY 0–4 sessions after four minutes and 30 seconds.','line vty 0 4;exec-timeout 4 30','Die erste Zahl zählt Minuten, die zweite Sekunden. Zwei Nullen würden das Zeitlimit ausschalten.']],
'5.1.b':[
['AAA is enabled. Define login method list OPS@ using named group HQ with local fallback only on method error.','aaa authentication login OPS@ group HQ local','Bei Ablehnung endet die Prüfung. Ein lokaler Versuch ist beim Ausfall der Gruppe vorgesehen.'],
['Apply the existing named EXEC authorization list OPS@ to VTY 0–4.','line vty 0 4;authorization exec OPS@','Eine erfolgreiche Anmeldung reicht nicht aus, wenn der Shellstart zusätzlich autorisiert werden muss.']],
'5.2.a':[
['In extended ACL WEB add sequence 10 permitting TCP from host 10.0.0.@ to host 192.0.2.5 destination 443.','ip access-list extended WEB;10 permit tcp host 10.0.0.@ host 192.0.2.5 eq 443','Die Ausnahme muss vor der breiteren Sperre liegen. Die Portprüfung gehört zum Ziel.'],
['Attach existing IPv4 ACL WEB inbound to routed interface Gi@.','interface Gi@;ip access-group WEB in','Die Richtung gilt aus Sicht des Routers. Ein Ausgangsfilter träfe die Gegenrichtung.']],
'5.2.b':[
['Attach the existing CoPP service policy CPU@ to the control-plane input.','control-plane;service-policy input CPU@','Die Bindung schützt den CPU-Eingang statt des weitergeleiteten Nutzverkehrs.'],
['In policy CPU@, class MGMT, set a single-rate policer of 128000 bps. Explicitly transmit conforming traffic and drop excess.','policy-map CPU@;class MGMT;police 128000 conform-action transmit exceed-action drop','Der Wert ist in Bit pro Sekunde angegeben. Ein Policer verwirft gemäß Aktion und puffert nicht.']],
'6.2':[
['Return only a JSON object with key ports containing one array entry with numeric id @ and Boolean up set to false.','{"ports":[{"id":@,"up":false}]}','Das Array bleibt auch bei einem Port notwendig. false als Zeichenkette wäre ein anderer Typ.','JSON'],
['Return a JSON array with exactly two items, first the string R@, then an object whose only property error is null.','["R@",{"error":null}]','Das Wurzelelement ist eine geordnete Liste. null ist ein eigener Wert.','JSON']],
'6.6':[
['Create IOS EEM applet CHECK@ with event none. Action 1.0 runs enable and action 2.0 runs show clock.','event manager applet CHECK@;event none;action 1.0 cli command "enable";action 2.0 cli command "show clock"','Der manuelle Start verwendet event none. Die CLI-Aktionen folgen ihren Kennungen.','EEM'],
['Create IOS EEM applet PULSE with a periodic watchdog every @ seconds. Action 1.0 logs the literal ALIVE.','event manager applet PULSE;event timer watchdog time @;action 1.0 syslog msg "ALIVE"','Ein Watchdog läuft wiederholt. Ein Countdown würde nur einmal auslösen.','EEM']]
}
// Supplemental, non-reserved incident exercises. Responses stay in the browser.
const incidents=[
['6.4','Catalyst Center rollout','POST /dna/intent/api/v1/... → 202\n{"response":{"taskId":"tx-81","url":"/dna/intent/api/v1/task/tx-81"}}\nGET /dna/intent/api/v1/task/tx-81 → 200\n{"response":{"isError":true,"failureReason":"Device unreachable"}}\nChange window ends in five minutes.','Which step avoids a duplicate write and identifies what changed?',[
 ['Check management reachability and read the actual device configuration before retrying.','Die Abfrage des Auftrags war erfolgreich, der Auftrag selbst ist gescheitert. Ein Teil der Änderung kann bereits wirksam sein.'],
 ['Record success because the latest response is 200.','Der Status bezieht sich auf die Leseanfrage. Das Ergebnis der Bereitstellung steht im Antwortobjekt.'],
 ['Repeat the POST immediately using the same payload.','Ein erneutes Schreiben ohne Abgleich kann bereits übernommene Teile doppelt ausführen.']]],
['6.4','SD-WAN Manager session','Authenticated API client\nGET /dataservice/device → 200\nCookie: JSESSIONID=…\nState-changing request → 403\nTrace: XSRF token missing\nRole permits this operation. This deployment requires a request token.','Which fix addresses the trace without increasing privileges?',[
 ['Obtain the request token for this session and submit it with the matching session cookie.','Bei diesem API-Verfahren gehören Sitzung und XSRF-Token zusammen. Vermeide die Ausgabe beider Werte im Log.'],
 ['Create a second session and reuse the old cookie with its token.','Ein Token einer anderen Sitzung erfüllt die Bindung nicht.'],
 ['Grant full administrator access to the integration account.','Die Operation ist bereits erlaubt. Mehr Rechte beheben die fehlende Sitzungsprüfung nicht.']]],
['4.6','NETCONF candidate','<rpc-error>\n  <error-tag>lock-denied</error-tag>\n  <error-info><session-id>204</session-id></error-info>\n</rpc-error>\nClient session 208. A maintenance team is editing candidate.','How should session 208 safely proceed?',[
 ['Coordinate with session 204, then obtain the lock and read candidate before editing.','Die Sperre schützt fremde Änderungen. Nach der Freigabe muss der Client den aktuellen Stand erneut lesen.'],
 ['Commit first to clear the foreign lock.','Ein Commit ist keine Entsperrung und könnte fremde, noch ungeprüfte Änderungen betreffen.'],
 ['Send unlock for candidate from session 208.','Die Sperre ist an Sitzung 204 gebunden. Eine andere Sitzung darf sie nicht regulär aufheben.']]],
['6.5','RESTCONF validation','PATCH /restconf/data/ietf-interfaces:interfaces/interface=Loopback5\nContent-Type: application/yang-data+json\n{"ietf-interfaces:interface":[{"name":"Loopback5","enabled":"false"}]}\nHTTP 400\nerror-tag: invalid-value\nerror-path: .../enabled\nSchema: leaf enabled { type boolean; }','Which minimal correction follows the reported error path?',[
 ['Send false without quotation marks.','Das Modell verlangt den booleschen Wert false. Die aktuelle Zeichenkette hat einen anderen Datentyp.'],
 ['Change Accept to application/yang-data+xml while keeping the body.','Accept steuert das Antwortformat. Der übermittelte Wert bleibt fehlerhaft.'],
 ['Send the integer 0 in the same leaf.','Eine Zahl ist kein boolescher JSON-Wert, auch wenn eine Programmiersprache sie als falsch auswertet.']]],
['5.3','Automation identity','Service job uses a bearer credential.\nGET /inventory → 200\nPOST /policy → 403 insufficient_scope\nCurrent grant: inventory.read\nPolicy edits are outside the approved job scope.','Which response preserves the intended authorization boundary?',[
 ['Stop the write and route the change through the approved policy workflow.','Die Rolle entspricht dem Auftrag. Ein anderer genehmigter Prozess muss über die Änderung entscheiden.'],
 ['Refresh the same grant until the server accepts the POST.','Ein neues Token mit denselben Rechten ändert den erlaubten Umfang nicht.'],
 ['Reuse the operator session that submitted the ticket.','Eine fremde Sitzung überträgt zusätzliche Rechte und zerstört die Zuordnung zum Dienstkonto.']]],
['5.1.b','Fallback audit','aaa authentication login FIELD group HQ local\naaa authorization exec FIELD group HQ local\nline vty 5 15\n login authentication FIELD\n authorization exec FIELD\nTrace: HQ authentication ERROR, local PASS, HQ EXEC FAIL','Why did an authenticated user receive no shell?',[
 ['The second group lookup explicitly denied EXEC and terminated that list.','Authentifizierung und Autorisierung sind getrennte Listen. Nur beim ersten Aufruf lag ein Methodenfehler vor.'],
 ['The HQ authentication error terminated login processing.','Ein technischer Fehler erlaubt hier den Wechsel zu local. Der erfolgreiche lokale Schritt steht im Trace.'],
 ['The local database cannot authenticate on VTY lines.','Die VTY verwendet die zugewiesene Liste und erreicht den bestätigten lokalen Treffer.']]],
['5.4.b','Endpoint reassessment','09:00 EAP-TLS success\n09:01 posture denied, remediation VLAN assigned\n09:07 patch agent reports compliant\n09:10 access session still shows old authorization profile','Which action tests whether stale authorization is responsible?',[
 ['Trigger a supported reassessment and check the resulting authorization profile on the switch.','Die erfolgreiche Reparatur ändert die laufende Sitzung nicht zwingend. Prüfe Endpunktstatus und tatsächlich angewandte Autorisierung.'],
 ['Renew only the IP lease in the restricted VLAN.','Eine neue Adresse erzwingt keine Neubewertung der Zugriffsrechte.'],
 ['Bypass posture for the entire device class.','Der Bypass beseitigt die Kontrolle und liefert keinen Nachweis für die Ursache.']]],
['5.4.c','Policy ordering','Stateful firewall, first matching rule wins\n10 Staff → Internet, application Web, allow\n20 Staff → Internet, application Web, category Malware, deny\nLog: category Malware, rule 10, forwarded','Which minimal action tests and preserves the intended policy?',[
 ['Move rule 20 above 10 and retest a malicious-category fixture and an allowed site with new sessions.','Die enge Ausnahme muss zuerst geprüft werden. Neue Sitzungen vermeiden alte Zustandsentscheidungen. Beide Tests sichern die erlaubte Nutzung ab.'],
 ['Enable logging on rule 20 and repeat both requests without changing rule order.','Die erste passende Regel beendet die Auswertung, daher erhält Regel 20 keine Treffer.'],
 ['Move rule 20 below the default rule and retest with new sessions.','Eine spätere Position kann die frühere Freigabe nicht überstimmen.']]],
['5.4.d','Secured trunk','Both peers require MACsec. Port unauthorized.\nLink up. Cipher suites overlap. MKA logs indicate no matching CAK name.\nPolicy matrix already permits the source group.','What should be verified before changing access policy?',[
 ['Compare the configured CKN and associated key provisioning securely at both peers.','Ohne passende Zuordnung kommt keine MKA-Beziehung zustande. Vergleiche die Bereitstellung ohne geheime Werte zu protokollieren.'],
 ['Reverse the source and destination SGT entries.','Eine Gruppenfreigabe kann die fehlende Absicherung des Links nicht herstellen.'],
 ['Permit cleartext fallback as a permanent fix.','Das würde die ausdrücklich geforderte Verschlüsselung bei einem Fehler umgehen.']]],
['5.4.a','Sensor placement','IPS reports zero prevented events. Sensor receives a SPAN copy.\nA controlled test flow reaches the application while the sensor alerts.\nRequirement: enforce a block before delivery.','Which change supplies an actual enforcement point?',[
 ['Use an authorized inline prevention path with a drop rule and test both blocked and allowed traffic.','Nur eine Kontrolle im tatsächlichen Pfad kann die Zustellung vor dem Ziel verhindern. Prüfe dabei auch die erlaubten Verbindungen.'],
 ['Mirror both directions and retain the same passive placement.','Vollständigere Kopien verbessern die Beobachtung, ändern aber nicht die Weiterleitung des Originals.'],
 ['Increase alert retention and lower the severity threshold.','Ein früherer oder länger gespeicherter Alarm ist keine erzwungene Sperre.']]],
['6.7','Drift correction','Site firewall permits only outbound sessions. A management controller can be offline for two hours.\nEach branch has an approved cached desired state and must correct local drift every five minutes.','Which architecture directly satisfies both limits?',[
 ['Local agent periodically reconciles cached state and pulls signed updates when available.','Der Agent kann den zwischengespeicherten Zustand selbständig prüfen. Der Abruf erfolgt in zulässiger Richtung.'],
 ['Central SSH push scheduled every five minutes.','Die eingehende Sitzung ist gesperrt und der zentrale Dienst kann ausfallen.'],
 ['Central nightly inventory collection with no local execution.','Die Bestandsaufnahme verändert keine Abweichung und verfehlt das Zeitfenster.']]],
['4.5','Model drift','Assurance alert: onboarding anomaly, confidence 96%.\nCarrier changed yesterday. Client count fell from 1200 to 15 during maintenance.\nAuthentication and DHCP times unchanged. Measured DNS delay tripled at the affected site.','Which verification best distinguishes a service regression from a shifted baseline?',[
 ['Compare DNS transaction traces and matched client cohorts before and after the change.','Die Kundengruppe hat sich verändert. Vergleichbare Stichproben und unabhängige DNS-Messungen prüfen die Hypothese.'],
 ['Treat confidence as proof of a carrier fault and roll back immediately.','Ein hoher Wert ist kein Nachweis einer Ursache. Der geänderte Stichprobenumfang kann den Vergleich verzerren.'],
 ['Suppress future alerts for the site without measuring DNS.','Die Unterdrückung verdeckt auch echte Verschlechterungen. Die längere DNS-Zeit bleibt ungeklärt.']]]
]
function incidentItem(i){
 const [code,title,exhibit,prompt,pairs]=incidents[i]
 return {...choices(title,prompt,pairs.map(p=>p[0]),pairs.map(p=>p[1])),id:'I'+(i+1),code,exhibit,text:'Choose the best answer.'}
}
function incidentMenu(){
 const seen=Learn.read().filter(e=>e.src==='Incident')
 show('<section><h1>Security, Automation &amp; Netzwerkdiagnose</h1><p>Untersuche die Befunde und wähle die beste Maßnahme.</p><div class="grid">'+incidents.map(([code,title],i)=>{
 const last=seen.filter(e=>e.id==='I'+(i+1)).at(-1)
 return '<button onclick="incident('+i+')">'+code+' · '+esc(title)+(last?(last.ok?' ✓':' ↻'):'')+'</button>'
 }).join('')+'</div><button onclick="home()">Lernprofil</button></section>')
}
function incident(i){
 const x=incidentItem(i),start=Date.now()
 show('<section><small>'+x.code+'</small><h2>'+esc(x.title)+'</h2><pre>'+esc(x.exhibit)+'</pre><p>'+esc(x.prompt)+'</p><div id="actions">'+x.order.map(k=>'<p><button data-index="'+k+'">'+esc(x.opts[k])+'</button></p>').join('')+'</div></section>')
 $('actions').onclick=e=>{
  const b=e.target.closest('button[data-index]')
  if(!b||x.pick!=null)return
  x.pick=Number(b.dataset.index)
  Learn.log('Incident',x.code,x.id,solved(x),3,false,Date.now()-start)
  $('actions').innerHTML=reasonList(x,x.reasons)+studyLinks(x.code)+'<button onclick="incidentMenu()">Alle Fälle</button>'
 }
}

// Short transfer cases for goals with few reserved scenarios.
const extensions=[
['2.3.b','Overlay headroom','IPv4 path MTU 1520 bytes. Inner Ethernet 14, outer IPv4 20, UDP 8, VXLAN 8. No VLAN tags. An inner IP packet is 1480 bytes. Outer fragmentation is forbidden.','What is the minimum increase in underlay IP MTU that allows this packet?',[
 ['10 bytes','Das Paket benötigt 1480 + 14 + 20 + 8 + 8 = 1530 Byte. Es fehlen 10 Byte.'],
 ['0 bytes','Die 36 Byte aus IP, UDP und VXLAN allein unterschlagen den inneren Ethernet-Header.'],
 ['24 bytes','Der äußere Ethernet-Header liegt außerhalb der IP-MTU und darf hier nicht addiert werden.']]],
['2.3.b','Tenant bridge','VTEP A maps VLAN 20 to L2 VNI 7010. B maps VLAN 20 to 7020 and VLAN 30 to 7010. All VNIs are up. Flood replication between these VTEPs works. No routing or translation.','Where does B deliver a broadcast arriving from VLAN 20 on A?',[
 ['VLAN 30','VNI 7010 verbindet die beiden lokalen VLANs 20 und 30.'],
 ['VLAN 20','Die identische VLAN-ID hat auf B eine andere Segmentzuordnung.'],
 ['Both VLANs','Ohne explizite Kopplung verlässt der Broadcast seine VNI nicht.']]],
['2.3.b','Encapsulation trace','A capture on the routed underlay shows outer destination VTEP-B and an inner unicast frame for a host at B. The first transit router has no VXLAN configuration but has a route to B.','Which field changes at that routed hop before tunnel termination?',[
 ['Outer IPv4 TTL','Der Transitrouter behandelt das äußere Paket wie gewöhnlichen IP-Verkehr.'],
 ['VNI','Die Segmentkennung bleibt bis zur Entkapselung erhalten.'],
 ['Inner destination MAC','Der Transitrouter ersetzt äußere Layer-2-Adressen und lässt den gekapselten Frame intakt.']]],
['2.1.a','Host dependency','A desktop OS loads a hypervisor application. Patching the desktop OS requires a reboot. Two guests form one redundant pair on that computer.','Which event can take down the entire pair?',[
 ['Restart of the host operating system','Beide Gäste hängen von derselben Hostinstanz des Typ-2-Hypervisors ab.'],
 ['Updating only the first guest kernel','Die zweite VM besitzt einen eigenen Kernel.'],
 ['Restarting a guest service in the standby VM','Ein einzelner Dienstneustart beendet nicht den aktiven Partner.']]],
['2.1.a','Maintenance reserve','Three identical bare-metal hosts each provide 24 usable compute units. The workload needs 52 units. All workloads are movable. One host must be evacuated.','Which capacity statement is correct?',[
 ['The remaining pair is short by four units.','Nach der Evakuierung bleiben 48 Einheiten. Für die benötigten 52 fehlen vier.'],
 ['Twenty units remain free.','Das gilt nur für alle drei laufenden Hosts.'],
 ['The remaining pair can absorb the workload without a shortfall.','Verschiebbarkeit ändert die physische Kapazitätsgrenze nicht.']]],
['2.1.b','Unexpected restart','A VM is configured with a nonpersistent data disk. Writes are visible until power-off. Network connectivity and free RAM are normal.','What should be changed to retain application state?',[
 ['Move the state to persistent storage.','Die Lebensdauer des Datenträgers erklärt den Verlust beim Ausschalten.'],
 ['Reserve additional CPU shares.','Prozessoranteile verändern keine Speicherpersistenz.'],
 ['Increase the guest page file.','Auslagerung ersetzt keine dauerhafte Ablage der Anwendungsdaten.']]],
['2.1.c','Uplink asymmetry','Host H uses two active virtual switch uplinks. The virtual port group tags VLAN 80. Uplink A permits VLANs 70 and 80. Uplink B permits 70 only. Local same-host traffic is stable.','Which observation best explains intermittent loss to the gateway?',[
 ['Affected flows leave on uplink B.','Nur der externe Pfad B sperrt die benötigte VLAN-ID. Prüfe den tatsächlich ausgewählten Uplink pro Datenstrom.'],
 ['The virtual switch cannot forward between local guests.','Der stabile lokale Verkehr widerlegt diese Annahme.'],
 ['A single guest must send identical frames over both uplinks.','Die Auswahl eines Uplinks pro Datenstrom erfordert keine Duplikation.']]],
['4.4','IP SLA reaction','Threshold 100 ms, timeout 800 ms. Operation returns OverThreshold in 160 ms. One object tracks reachability. A second tracks state. Assume standard IOS IP SLA tracking and no delays.','Which result should the operator expect?',[
 ['Reachability up, state down','Eine Antwort über der Schwelle belegt Erreichbarkeit, verletzt aber die Vorgabe des Zustandsobjekts.'],
 ['Both objects report down','Die Antwort liegt noch vor dem Timeout. Die Erreichbarkeitsprüfung akzeptiert OverThreshold.'],
 ['Both objects report up','Für die Zustandsprüfung ist der Rückgabecode nicht OK.']]]
]
incidents.push(...extensions)
