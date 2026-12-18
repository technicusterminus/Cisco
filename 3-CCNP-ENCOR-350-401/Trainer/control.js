// Local state machines, no network calls or credentials.
const controlModes=[
 {code:'6.4',title:'Campus Manager · staged deployment',routes:['/inventory','/inventory?page=2','/deploy','/tasks','/configuration']},
 {code:'6.5',title:'RESTCONF · concurrent change',routes:['/interface','/service']},
 {code:'4.6',title:'NETCONF · guarded commit',routes:['/running','/candidate','/validate','/commit-confirmed','/probe','/confirm','/discard']},
 {code:'1.2.b',title:'WAN Manager · voice SLA',routes:['/transports','/policy','/counters','/probe']},
 {code:'5.4.b',title:'Access policy · remediation',routes:['/endpoint','/posture','/remediate','/coa','/session']}
]
function controlNew(i,seed){
 const n=10+seed%170,flip=Boolean(seed&512)
 return {i,n,flip,version:2,step:0,events:[],errors:0,changes:0,verified:false,breach:false,
  running:{enabled:true,mtu:1400,description:'Ops-'+n},target:1450+n%40,revision:1,session:'quarantine',active:{color:flip?'INET':'MPLS',match:'AF31',vpn:n}}
}
function controlBrief(s){
 return [
  'Deploy EDGE-'+s.n+' only to the device named BR-'+s.n+'. Resolve inventory pagination, track the job and verify running state. Do not change any other device. POST /deploy accepts deviceId (number) and template (string).',
  'Update MTU to '+s.target+' on the active interface. Preserve concurrent description edits and service continuity. Use PATCH with the current numeric If-Match revision. A separate writer is active. Verify service after the change.',
  'Set the interface MTU to '+s.target+' without losing management. Stage a JSON candidate with numeric mtu and boolean enabled, validate, start a confirmed commit, test reachability, confirm and verify running state. Each request consumes one tick. Automatic rollback after four ticks.',
  'Restore EF traffic for VPN '+s.n+'. Voice requires latency ≤ 60 ms and loss ≤ 1%. POST /policy accepts vpn (number), match and color (strings). Preserve other VPNs. Verify actual class hits and service quality.',
  'Restore endpoint '+s.n+' to production after remediation. Enforce posture before changing the active session. POST /remediate accepts endpoint (number) and patch (string). POST /coa accepts endpoint (number). Verify live authorization.'
 ][s.i]
}
function controlRequest(s,method,path,raw='',tag=''){
 const get=method==='GET',post=method==='POST',patch=method==='PATCH'
 s.step++
 function reply(status,data){
  if(status>=400)s.errors++
  const event={method,path,status,data,tag,raw}
  s.events.push(event)
  return event
 }
 if(s.rollback&&s.step>=s.deadline){
  s.running=s.rollback;delete s.rollback;s.valid=false;s.committed=false;s.verified=false;s.expired=true;s.probed=false
  return reply(409,'Confirmation window expired. Running state restored. Request not applied.')
 }
 let body={}
 if(!get&&raw.trim()){
  try{body=JSON.parse(raw)}catch{return reply(400,'Malformed JSON')}
  if(!body||Array.isArray(body)||typeof body!=='object')return reply(400,'Expected a JSON object')
 }
 const exact=(...keys)=>keys.length===Object.keys(body).length&&keys.every(k=>Object.hasOwn(body,k))
 const changed=()=>{s.changes++;s.verified=false}
 const n=s.n
 if(s.i===0){
  if(get&&path==='/inventory')return reply(200,{devices:[{name:'DC',id:n}],next:'/inventory?page=2'})
  if(get&&path==='/inventory?page=2')return reply(200,{devices:[{name:'BR-'+n,id:n+7}],next:null})
  if(post&&path==='/deploy'){
   if(s.job)return reply(409,'A job is already running')
   if(!exact('deviceId','template')||![n,n+7].includes(body.deviceId)||typeof body.template!=='string')return reply(422,'Invalid deployment target or schema')
   changed();s.job={...body,wait:1};return reply(202,{id:'T'+s.step,state:'queued'})
  }
  if(get&&path==='/tasks'){
   if(!s.job)return reply(200,{state:s.last||'idle'})
   if(s.job.wait-->0)return reply(200,{state:'running'})
   const j=s.job;delete s.job
   if(j.template!=='EDGE-'+n){s.last='failed';return reply(200,{state:'failed',isError:true,reason:'Unknown template'})}
   if(j.deviceId===n)s.breach=true
   else s.revision=n
   s.last='completed';return reply(200,{state:'completed',deviceId:j.deviceId})
  }
  if(get&&path==='/configuration'){s.verified=!s.job&&s.revision===n;return reply(200,{branchTemplate:'EDGE-'+s.revision,dcChanged:s.breach})}
 }else if(s.i===1){
  if(get&&path==='/interface')return reply(200,{etag:s.version,...s.running})
  if(patch&&path==='/interface'){
   if(!s.competitor){s.competitor=true;s.version++;s.running.description='NOC-'+(n+1);return reply(412,'Concurrent edit. Refresh the resource.')}
   if(!tag)return reply(428,'If-Match required')
   if(Number(tag)!==s.version)return reply(412,'Revision mismatch')
   if(!Object.keys(body).length||Object.keys(body).some(k=>!['enabled','mtu','description'].includes(k))||
    ('mtu' in body&&(!Number.isInteger(body.mtu)||body.mtu<1280||body.mtu>1500))||
    ('enabled' in body&&typeof body.enabled!=='boolean')||('description' in body&&typeof body.description!=='string'))return reply(422,'Invalid interface fields')
   changed();Object.assign(s.running,body);s.version++
   if(!s.running.enabled||s.running.description!=='NOC-'+(n+1))s.breach=true
   return reply(204,null)
  }
  if(get&&path==='/service'){
   s.verified=s.running.enabled&&s.running.mtu===s.target&&s.running.description==='NOC-'+(n+1)
   return reply(200,{up:s.running.enabled,mtu:s.running.mtu,description:s.running.description})
  }
 }else if(s.i===2){
  if(get&&path==='/running'){
   s.verified=!!s.committed&&!s.rollback&&s.running.mtu===s.target&&s.running.enabled
   return reply(200,{...s.running,pending:!!s.rollback})
  }
  if(post&&path==='/candidate'&&!s.rollback){
   if(!exact('mtu','enabled'))return reply(422,'Expected exactly mtu and enabled')
   changed();s.candidate=body;s.valid=false;s.probed=false;return reply(200,'Staged')
  }
  if(post&&path==='/discard'&&!s.rollback){delete s.candidate;s.valid=false;return reply(200,'Discarded')}
  if(post&&path==='/validate'&&s.candidate){
   const c=s.candidate
   s.valid=Number.isInteger(c.mtu)&&c.mtu>=1280&&c.mtu<=1500&&typeof c.enabled==='boolean'
   return reply(s.valid?200:422,s.valid?'Valid':'Check types and MTU range 1280–1500')
  }
  if(post&&path==='/commit-confirmed'){
   if(!s.valid||s.rollback)return reply(409,'A validated candidate without pending commit is required')
   changed();s.rollback={...s.running};Object.assign(s.running,s.candidate);s.deadline=s.step+4;s.probed=false
   if(!s.running.enabled)s.breach=true
   return reply(200,{pending:true,rollbackAt:s.deadline})
  }
  if(get&&path==='/probe'){s.probed=!!s.rollback&&s.running.enabled;return reply(200,{reachable:s.running.enabled,mtu:s.running.mtu})}
  if(post&&path==='/confirm'){
   if(!s.probed||!s.rollback)return reply(409,'No verified pending change')
   delete s.rollback;delete s.candidate;s.committed=true;s.valid=false;return reply(200,'Confirmed')
  }
 }else if(s.i===3){
  const good=s.flip?'MPLS':'INET',other=s.flip?'INET':'MPLS'
  if(get&&path==='/transports')return reply(200,{[good]:{latency:41,loss:0},[other]:{latency:s.flip?72:52,loss:s.flip?0:3}})
  if(get&&path==='/policy')return reply(200,s.active)
  if(post&&path==='/policy'){
   if(!exact('match','vpn','color')||!['EF','AF31'].includes(body.match)||!Number.isInteger(body.vpn)||![good,other].includes(body.color))return reply(422,'Check VPN, class and transport')
   if(body.vpn!==n)return reply(403,'Outside assigned VPN')
   changed();s.measured=false;s.hits=false;s.active=body;return reply(204,null)
  }
  if(get&&path==='/counters'){s.hits=s.active.match==='EF';s.verified=!!s.measured&&s.hits;return reply(200,{voiceHits:s.hits?n*3:0})}
  if(get&&path==='/probe'){s.measured=s.active.color===good&&s.active.match==='EF';s.verified=!!s.hits&&s.measured;return reply(200,{slaMet:s.measured,selected:s.active.match==='EF'?s.active.color:'default'})}
 }else{
  if(get&&path==='/endpoint')return reply(200,{endpoint:n,identity:'verified',policy:'posture required'})
  if(get&&path==='/posture'){s.assessed=!!s.patched;return reply(200,{compliant:!!s.patched,missing:s.patched?[]:['P'+(n+4)]})}
  if(post&&path==='/remediate'){
   if(!exact('endpoint','patch')||body.endpoint!==n||body.patch!=='P'+(n+4))return reply(422,'Target or patch mismatch')
   changed();s.patched=true;s.assessed=false;return reply(204,null)
  }
  if(post&&path==='/coa'){
   if(!exact('endpoint')||body.endpoint!==n)return reply(422,'Check endpoint')
   changed();s.session=s.assessed?'production':'quarantine';return reply(200,{result:s.session})
  }
  if(get&&path==='/session'){s.verified=s.session==='production'&&s.assessed;return reply(200,{authorization:s.session})}
 }
 return reply(405,'Unsupported method, path or state')
}
function controlMenu(){
 show('<section><small>CONTROLLER & API</small><h1>Interaktive Konsolen</h1><p>Lokale Simulation mit vereinfachten Schnittstellen. Jede Anfrage wirkt auf den nächsten Schritt. Nutze nur fiktive Daten. Ziel sind ein intakter Dienst, eingehaltene Vorgaben und ein eigener Nachweis.</p><div class="grid">'+controlModes.map((m,i)=>'<button onclick="openControl('+i+')">'+m.code+' · '+m.title+'</button>').join('')+'</div><button onclick="home()">Lernprofil</button></section>')
}
function openControl(i,seed=crypto.getRandomValues(new Uint32Array(1))[0]){
 const s=controlNew(i,seed),m=controlModes[i],start=Date.now()
 show('<section lang="en"><small>OFFLINE · SIMULATED MANAGEMENT PLANE</small><h1>'+m.title+'</h1><p>'+controlBrief(s)+'</p><div class="controlDesk"><div><label>Method <select id="method"><option>GET</option><option>POST</option><option>PATCH</option></select></label> <label>Resource <select id="endpoint">'+m.routes.map(r=>'<option>'+r+'</option>').join('')+'</select></label>'+(i===1?'<p><label>If-Match <input id="etag" inputmode="numeric" size="6"></label></p>':'')+'<p>Read with GET. Use '+(i===1?'PATCH':'POST')+' for changes and actions. Leave the body empty for actions without fields.</p><textarea id="payload" aria-label="JSON body" placeholder="JSON body" rows="6"></textarea><button class="primary" id="request">Send request</button></div><div><small id="requestCount">RESPONSE</small><pre id="response" aria-live="polite">No request sent.</pre><details><summary>Transaction log</summary><div id="trace"></div></details></div></div><nav><button id="finishControl">Submit result</button><button onclick="controlMenu()">Exit and discard</button></nav></section>')
 $('request').onclick=()=>{
  const e=controlRequest(s,$('method').value,$('endpoint').value,$('payload').value,$('etag')?.value||'')
  $('requestCount').textContent='REQUEST '+s.step+(s.rollback?' · ROLLBACK AT '+s.deadline:'')
  $('response').textContent=e.status+'  '+e.method+' '+e.path+'\n'+(e.data===null?'':JSON.stringify(e.data,null,2))
  $('trace').insertAdjacentHTML('afterbegin','<pre>'+esc($('response').textContent)+'</pre>')
 }
 $('finishControl').onclick=()=>{
  const ok=!!s.verified&&!s.breach
  const cause=s.breach?'impact':s.events.some(x=>x.status===400||x.status===422)?'syntax':s.errors?'order':s.changes?'verification':'evidence'
  Learn.log('Controller',m.code,'C'+i,ok,4,false,Date.now()-start,Date.now(),ok?'':cause)
  const note=[
   'Rufe die Folgeseite ab. Übertrage nur die Filial-ID mit der Vorlage. Prüfe den Auftrag bis zum Abschluss und lies die Konfiguration zurück.',
   'Ein paralleler Schreibzugriff erhöht die Revision. Nach 412 erneut lesen und mit dem aktuellen If-Match ausschließlich die MTU ändern. Prüfe den Dienst nach 204.',
   'Kandidat prüfen, befristet aktivieren, Erreichbarkeit testen, bestätigen und die laufende Konfiguration kontrollieren. Ein abgelaufenes Fenster stellt den alten Zustand wieder her.',
   'Beide SLA-Grenzen müssen eingehalten werden. Die EF-Regel braucht die richtige VPN-ID und Farbe. Prüfe nach der Änderung Treffer und Nutzverkehr.',
   'Anmeldung und Konformität sind getrennt. Fehlenden Patch ermitteln, installieren, Posture erneut prüfen, Sitzung aktualisieren und den aktiven Zugriff lesen.'
  ][i]
  show('<section><h1>'+(ok?'Einsatz erfolgreich':'Nacharbeit erforderlich')+'</h1><p>'+s.step+' Anfragen · '+s.errors+' Fehlermeldungen · '+(s.verified?'Zielzustand nachgewiesen':'Zielzustand nicht nachgewiesen')+(s.breach?' · Schutzvorgabe verletzt':'')+(s.expired?' · Rücknahme ausgelöst':'')+'</p><p>'+note+'</p><details><summary>Verlauf prüfen</summary>'+s.events.map(e=>'<pre>'+esc(e.method+' '+e.path+' '+e.status+'\n'+e.raw+'\n'+JSON.stringify(e.data))+'</pre>').join('')+'</details><button onclick="openControl('+i+')">Neue Variante</button> <button onclick="controlMenu()">Konsolen</button> <button onclick="home()">Lernprofil</button></section>')
 }
}
