// Offline workflows use reduced exhibits. They never issue requests or device commands.
const pathways=[
 ['6.4','Catalyst Center · deployment'],
 ['6.5','RESTCONF · concurrent writers'],
 ['6.4','SD-WAN Manager · policy rollout'],
 ['4.6','NETCONF · rollback'],
 ['4.5','Catalyst Center · assurance'],
 ['3.1.b','Campus · lost capacity'],
 ['1.2.b','WAN · path selection'],
 ['3.2.b','OSPF · alternate path']
]
function workflow(i,seed){
 const [code,title]=pathways[i],n=11+seed%180,flip=(seed>>>8)%2,mode=(seed>>>11)%3
 const site='BR-'+n,peer='R'+(n+1),task='job-'+(n+20),port='Gi0/'+(1+seed%4)
 const stages=[]
 const ask=(output,prompt,right,b,c,why)=>stages.push({output,prompt,opts:[right,b,c],order:shuffle([0,1,2]),answer:0,why})
 const write=(output,prompt,key,why)=>stages.push({output,prompt,key:typeof key==='string'?key:JSON.stringify(key),title:typeof key==='string'?'IOS':'JSON',draft:'',why})
 let graph=null
 if(i===0){
  const failed=mode===1
  ask('GET device inventory · '+site+'\nHTTP 200   total=3   devices=[R1,R2]   next=/inventory?page=2','The target is R3. What should the controller client do next?','Follow the continuation link','Start the template on R1 and R2','Request a new access token','Die erfolgreiche Antwort enthält nur zwei von drei Geräten. Die Folgeseite liefert die fehlende ID.')
  write('page 2 · R3 id='+n+'   next=null\nLab adapter schema: {deviceIds: integer[], template: string, commit: boolean}','Submit only R3 for template EDGE-'+n+' with commit enabled. Enter the exact JSON object.',{deviceIds:[n],template:'EDGE-'+n,commit:true},'Die Geräte-ID steht als Zahl in einem Array. Commit ist ein Wahrheitswert.')
  ask('POST accepted · taskId='+task+'\nGET task → HTTP 200\n'+(failed?'isError=true failureReason=template variable missing':flip?'progress=RUNNING':'progress=COMPLETED isError=false'),'Which action follows from the task result?',failed?'Correct the missing variable before a retry':flip?'Poll this task again after the wait interval':'Read back the intended configuration on R3','Declare the site compliant on HTTP 200','Resubmit the complete inventory immediately',failed?'Die Abfrage gelang, aber die Vorlage scheiterte an der fehlenden Variable.':flip?'Der laufende Auftrag braucht eine weitere Statusabfrage.':'Der abgeschlossene Auftrag erlaubt jetzt den Soll-Ist-Vergleich am Ziel.')
 }else if(i===1){
  const mtu=1450+n%45
  ask('PATCH /restconf/data/ietf-interfaces:interfaces/interface='+site+'\nIf-Match: "v'+n+'"\nHTTP 412 Precondition Failed','A second client edited the same resource. What preserves its changes?','Retrieve the current representation and ETag','Drop If-Match on the same payload','Force a full PUT with the stale ETag','Der Versionskonflikt schützt die fremde Änderung. Erst ein neues Lesen ermöglicht einen sicheren Abgleich.')
  write('GET → ETag "v'+(n+1)+'"\nCurrent enabled=false, description="Keep", mtu='+mtu+'\nAdapter accepts a flat JSON merge patch.','Enable the interface and raise mtu by 10. Include only changed fields.',{enabled:true,mtu:mtu+10},'Ein partielles Objekt erhält die fremde Beschreibung. Die MTU ist eine Zahl.')
  ask('Conditional PATCH with fresh ETag → '+(flip?'204 No Content':'403 Forbidden, scope=read'),'How should the client proceed?',flip?'Read the resource to verify the new state':'Request the specific write permission','Retry with an unconditional replacement','Parse the response as a successful resource body',flip?'204 enthält keinen Antwortkörper. GET bestätigt den Zustand.':'Die Leseberechtigung reicht für diese Änderung nicht aus.')
 }else if(i===2){
  const color=flip?'biz-internet':'mpls',vpn=10+mode
  ask(site+'  VPN '+vpn+'\nOMP prefix installed, TLOC resolved, BFD up on both transports.\nMPLS loss '+(flip?4:0)+'%   Internet loss '+(flip?0:4)+'%\nBoth within latency budget. Voice loss limit 1%.','Which path meets voice policy?',color,flip?'mpls':'biz-internet','Both paths equally','BFD bestätigt Erreichbarkeit. Nur der Pfad ohne Verlust hält die Anwendungsgrenze ein.')
  write('Manager lab adapter · accepted keys: vpn (number), preferred (string), backup (boolean)','Write the JSON policy selecting the compliant color for this VPN. Allow backup.',{vpn,preferred:color,backup:true},'Die VPN-ID bleibt numerisch. Die gewählte Farbe muss dem gemessenen Transport entsprechen.')
  ask('Manager task '+task+' completed. Policy revision '+n+' active.\nVoice class counter = 0. Test stream marked EF. Match rule = AF31.','Which correction and verification are warranted?','Match EF and measure class hits and loss','Prefer the other TLOC and inspect BFD','Clear OMP and check neighbor uptime','Die Regel erfasst den Teststrom nicht. Erst nach der Korrektur zeigen Treffer und Verlust die tatsächliche Wirkung.')
 }else if(i===3){
  ask(peer+' capabilities: :candidate :validate :confirmed-commit\nRemote site has no out-of-band access.','Which workflow offers an automatic rollback window?','Stage, validate and use confirmed commit','Replace startup and close the session','Edit running and wait for a keepalive','Der bestätigungspflichtige Commit nimmt eine unbestätigte Änderung zurück. Ein Keepalive bestätigt keine Konfiguration.')
  ask('Candidate validation OK. Confirmed commit pending. '+(flip?'New management probe timed out. Original session open.':'Management probe passed. Routing check still pending.'),'What is the safest immediate action?',flip?'Withhold confirmation and check rollback':'Verify routing before the deadline','Confirm now based on candidate validation','Copy to startup before checking reachability',flip?'Ein fehlgeschlagener Probelauf spricht gegen eine Bestätigung. Der alte Zugang allein reicht nicht.':'Die syntaktische Validierung ersetzt den Routingtest nicht.')
  ask('After the deadline: '+(flip?'automatic rollback reported':'all checks passed and commit confirmed in time')+' on '+peer,'What completes the verification?',flip?'Check old state and restored management path':'Read running state and repeat service checks','Check only that the XML reply was valid','Check the candidate configuration alone','Die laufende Konfiguration und ein aktiver Test belegen den tatsächlichen Endzustand.')
 }else if(i===4){
  const phase=['DHCP','DNS','802.1X'][mode]
  ask(site+' · client onboarding, baseline → current ms\n'+['DHCP','DNS','802.1X'].map(p=>p+' 100 → '+(p===phase?800+n:110)).join('\n')+'\nAI insight: investigate core congestion. Adjacent sites unchanged.','Which stage accounts for the greatest regression?',phase,['DNS','802.1X','DHCP'][mode],['802.1X','DHCP','DNS'][mode],'Der größte Anstieg grenzt die Untersuchung ein. Eine automatische Empfehlung ist zunächst eine Hypothese.')
  ask('Affected clients share switch '+peer+' and VLAN '+n+'. Other VLANs use the same core with normal timing.','Which evidence best isolates the suspected service?',['Capture DHCP exchange and relay timing','Compare DNS requests and resolver responses','Trace EAP exchanges and AAA latency'][mode],'Replace core links based on the anomaly score','Ignore the local scope and reboot every edge','Die betroffene Phase bestimmt die zu messende Transaktion. Vergleichsgeräte trennen lokale und zentrale Ursachen.')
  ask('A targeted change restored the median to 105 ms. Samples: two clients over one minute.','How should the operator assess recovery?','Compare repeated samples with an unaffected cohort','Close on the first normal median','Use the controller uptime as service proof','Wiederholte Messungen mit einer Vergleichsgruppe schützen vor einer zufälligen Momentaufnahme.')
 }else{
  // The active attachment endpoint, number of transit nodes and failed path vary.
  const left=i===5?'SW1':site,right=i===5?'SW2':peer
  const uplinks=i===5?['Gi0/1','Gi0/2']:i===6?['MPLS','INET']:['Gi0/2','Gi0/3']
  const bad=uplinks[flip],other=uplinks[1-flip],vlan=200+n
  graph={left,right,uplinks,nodes:i===5?[0,0]:[mode===0?0:1,mode===2?0:1]}
  if(i===5){
   const group=mode+3,partner=mode===2?'on':'passive'
   ask('Goal: both members in Po'+group+' using LACP.\n'+bad+' local passive / remote '+partner+' · individual\n'+other+' local active / remote passive · bundled\nEqual speed. VLAN '+vlan+' traffic also fails.','Which link needs negotiation repair first?',bad,other,'Neither link',partner==='on'?'Der statische Partner spricht kein LACP.':'Zwei passive Enden beginnen keine LACP-Verhandlung.')
   write('SW1 '+bad+' was detached for maintenance. SW2 now uses LACP passive.','On SW1 from global configuration, enter the affected interface and rejoin the specified group with an initiating mode. Use two commands.','interface '+bad+';channel-group '+group+' mode active','Active initiiert die Verhandlung mit dem passiven Partner.')
   ask('Both members bundled. VLAN '+vlan+' active on both switches.\nSW1 Po'+group+' allowed 1-4094, SW2 Po'+group+' allowed 1-99.','How should the remaining fault be resolved?','Add VLAN '+vlan+' to the SW2 bundle allowed list','Replace the SW1 allowed list with VLAN '+vlan,'Change the member ports to access mode','Der zweite Fehler liegt auf dem logischen Trunk von SW2. Add bewahrt die übrigen Freigaben.')
  }else if(i===6){
   const budget=60+n%15,delay=budget-5,loss=mode===1
   ask('Site '+site+' · SLA latency ≤ '+budget+' ms and loss ≤ 1%\n'+uplinks.map(c=>c+' '+(c===bad&&!loss?budget+10:delay)+' ms loss '+(c===bad&&loss?3:0)+'%').join('\n')+'\nVoice classifier matches. Eligible colors: '+bad+' only.','Which transport should be added to restore a compliant path?',other,bad,'Neither transport','Die zulässige Liste schließt den einzigen SLA-konformen Transport aus. Beide Grenzwerte müssen stimmen.')
   write('Lab adapter expects exactly site, colors and strict. Use a single permitted color for this controlled test.','Enter a JSON object for '+site+' with colors as an array containing only the compliant label shown above, strict set to true.',{site,colors:[other],strict:true},'Die Liste muss den geeigneten Pfad enthalten. Strict ist ein boolescher Wert.')
   ask('New policy installed. Voice now crosses '+other+'. Small probes pass. Outer DF set.\nProbed path MTU '+(1500-mode*10)+'. Inner packet 1450. Encapsulation adds 80 bytes.','What explains the remaining large-packet loss?','Outer packet exceeds path MTU','Voice classifier excludes the probes','The selected tunnel has no forwarding path','Die Kapselung ergibt 1530 Byte. Das überschreitet die gemessene Pfad-MTU bei gesetztem DF.')
  }else{
   const area=mode+1,proc=10+n%30
   ask(left+' · process '+proc+'\n'+bad+' area 0, adjacent peer area '+area+' · DOWN\n'+other+' area 0, peer area 0 · FULL\nBoth peers use 10/40 timers. Design requires area 0 on both paths.','Which local interface leads to the misconfigured neighbor?',bad,other,'Neither interface','Die Gebietsdifferenz verhindert die Nachbarschaft. Der andere Pfad steht bereits auf FULL.')
   write('Adjacent router on '+bad+' uses process '+proc+' and interface Gi0/0 with interface-level OSPF. Incorrect binding removed.','On that neighbor, enter Gi0/0 and bind it to the designed area. Start in global configuration mode.','interface Gi0/0;ip ospf '+proc+' area 0','Die Area muss auf dem Segment übereinstimmen. Die lokale Prozessnummer stammt vom betroffenen Gerät.')
   ask('Both paths FULL. Costs using '+bad+': '+[10,20,30][mode]+' total. Using '+other+': 40 total. Prefix present in LSDB and RIB.\nClient TCP denied by ingress ACL before forwarding.','Which corrective action addresses the residual outage while keeping the shortest path?','Permit the required client service before the deny','Lower cost on the alternate interface','Change the DR priority on both peers','Die ACL verwirft den Verkehr vor der Weiterleitung. OSPF-Kosten oder DR-Wahl korrigieren diesen Filter nicht.')
  }
 }
 return {title,code,graph,stages,id:'W'+i+'-'+([0,2,4,5,6,7].includes(i)?mode:0)+'-'+([0,1,2,3,5,6,7].includes(i)?flip:0),seed}
}
function pathDiagram(g){
 if(!g)return ''
 const box=(x,y,t)=>'<rect x="'+(x-48)+'" y="'+(y-16)+'" width="96" height="32" rx="7" fill="#d5f2ed"/><text x="'+x+'" y="'+(y+5)+'" style="font:600 14px system-ui;text-anchor:middle;fill:#17384a">'+esc(t)+'</text>'
 return '<svg role="img" aria-label="Parallel paths" viewBox="0 0 500 160" style="width:100%;max-width:650px">'+g.uplinks.map((n,i)=>{
  const y=i?130:30
  return '<path d="M55 80 L150 '+y+' H350 L445 80" stroke="#17736d" stroke-width="3" fill="none"/>'+box(150,y,n)+(g.nodes[i]?box(350,y,'Transit '+(i+1)):'')
 }).join('')+box(55,80,g.left)+box(445,80,g.right)+'</svg>'
}
function transferPanel(){
 return '<section><small>TRANSFER · CONTROLLER & NETZE</small><h2>Durchgängige Diagnose</h2><p>Drei Entscheidungen pro Fall. Die lokalen Simulationen zeigen vereinfachte API-Antworten und Geräteausgaben. Eine neue Runde variiert die Befunde.</p><div class="grid">'+pathways.map(([c,t],i)=>'<button onclick="openWorkflow('+i+')">'+c+' · '+t+'</button>').join('')+'</div></section>'
}
function openWorkflow(i,seed=crypto.getRandomValues(new Uint32Array(1))[0]){
 const w=workflow(i,seed),start=Date.now()
 let step=0
 function draw(){
  const q=w.stages[step]
  const prior=w.stages.slice(0,step).map(x=>'<details><summary>Previous evidence</summary><pre>'+esc(x.output)+'</pre></details>').join('')
  show('<section lang="en"><small>'+w.code+' · STEP '+(step+1)+' / 3</small><h2>'+esc(w.title)+'</h2>'+pathDiagram(w.graph)+prior+'<pre>'+esc(q.output)+'</pre><h3>'+esc(q.prompt)+'</h3>'+(q.key?'<textarea id="workValue" aria-label="Answer" rows="5" style="width:100%"></textarea>':q.order.map(k=>'<label style="display:block;padding:10px"><input type="radio" name="work" value="'+k+'"> '+esc(q.opts[k])+'</label>').join(''))+'<button class="primary" id="workNext" disabled>'+(step===2?'Submit':'Continue')+'</button> <button onclick="home()">Exit</button></section>')
  const btn=$('workNext')
  if(q.key)$('workValue').oninput=e=>{q.draft=e.target.value;btn.disabled=!q.draft.trim()}
  else view.querySelectorAll('[name=work]').forEach(el=>el.onchange=()=>{q.pick=+el.value;btn.disabled=false})
  btn.onclick=()=>{
   q.ok=q.key?operationOK(q):q.pick===0
   if(++step<3)return draw()
   const ok=w.stages.every(x=>x.ok)
   Learn.log('Workflow',w.code,w.id,ok,w.stages.some(x=>x.key)?4:3,false,Date.now()-start)
   show('<section><small>'+w.code+' · '+esc(w.title)+'</small><h1>'+w.stages.filter(x=>x.ok).length+' / 3 Schritte</h1>'+pathDiagram(w.graph)+w.stages.map(x=>'<h3>'+(x.ok?'✓ ':'✗ ')+esc(x.prompt)+'</h3><pre>'+esc(x.output)+'</pre>Deine Antwort<pre>'+esc(x.key?x.draft:x.opts[x.pick])+'</pre>Lösung<pre>'+esc(x.key?x.key.replaceAll(";","\\n"):x.opts[0])+'</pre><p>'+esc(x.why)+'</p>').join('')+studyLinks(w.code)+'<button onclick="openWorkflow('+i+')">Neue Variante</button> <button onclick="home()">Lernprofil</button></section>')
  }
 }
 draw()
}
