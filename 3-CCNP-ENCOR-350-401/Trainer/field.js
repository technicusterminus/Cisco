// Offline campus model. Grade service and design invariants, not a command transcript.
const fieldKey='encor.field.1'
let fieldSession=null
function fieldNew(seed,start=Date.now()){
 const vlan=20+seed%60,local='10.'+vlan+'.0.',ticket=['trunk','access','member','ospf','port','route']
 let state=seed>>>0
 const roll=n=>{state=(Math.imul(1664525,state)+1013904223)>>>0;return Math.floor(state*n/4294967296)}
 const s={vlan,local,device:'SW1',mode:'exec',start,log:[],verified:[],impacts:[],faults:[],edits:0,
  sw:{},area:0,passive:false,routerUp:true,clientPort:'Gi0/'+(3+roll(3)),branch:1+roll(2)}
 for(const name of ['SW1','SW2'])s.sw[name]={up:true,allowed:[vlan,99],modes:['active','active'],links:[true,true],access:vlan}
 const count=1+roll(3)
 for(let i=0;i<count;i++){
  const fault=ticket.splice(roll(ticket.length),1)[0]
  s.faults.push(fault)
  const dev=s.sw[roll(2)?'SW1':'SW2']
  if(fault==='trunk')dev.allowed=[99]
  if(fault==='access')s.sw.SW1.access=88
  if(fault==='member'){for(const sw of Object.values(s.sw))sw.modes[s.branch-1]='passive'}
  if(fault==='ospf')s.area=1
  if(fault==='port')s.routerUp=false
  if(fault==='route')s.passive=true
 }
 return s
}
function fieldState(s){
 const a=s.sw.SW1,b=s.sw.SW2
 const links=[0,1].map(i=>a.links[i]&&b.links[i]&&[a.modes[i],b.modes[i]].includes('active'))
 const live=a.up&&b.up&&links.some(Boolean)
 const mgmt=live&&a.allowed.includes(99)&&b.allowed.includes(99)
 const lan=live&&a.access===s.vlan&&a.allowed.includes(s.vlan)&&b.allowed.includes(s.vlan)
 const ospf=s.routerUp&&!s.passive&&s.area===0
 return {links,lan,mgmt,ospf,app:lan&&ospf,capacity:live&&links.every(Boolean)}
}
// Score the incident once, but identify all the skills still needing work.
function fieldTopics(s,result){
 if(s.kind==='wan')return [{code:'3.2.b',ok:result.ok,cause:result.ok?'':result.cause}]
 const f=fieldState(s),switches=Object.values(s.sw)
 const specs=[
  ['3.1.a',['access','trunk'],s.sw.SW1.access===s.vlan&&switches.every(d=>d.allowed.length===2&&d.allowed.includes(s.vlan)&&d.allowed.includes(99))],
  ['3.1.b',['member'],f.capacity],
  ['3.2.b',['port','route','ospf'],f.ospf]
 ]
 const rows=[]
 for(const [code,keys,restored] of specs){
  const initial=keys.some(k=>s.faults.includes(k))
  const risk=s.damage?.includes(code),blind=s.unseen?.includes(code)
  if(!initial&&restored&&!risk&&!blind)continue
  const ok=restored&&!risk&&!blind
  let cause=ok?'':'evidence'
  if(risk)cause='impact'
  else if(code==='3.1.a'&&!restored&&f.lan&&f.mgmt)cause='constraint'
  else if(!initial&&!restored)cause='impact'
  rows.push({code,ok,cause})
 }
 if(!result.ok&&(result.cause==='time'||!rows.some(r=>!r.ok)))rows.push({code:'4.1',ok:false,cause:result.cause})
 return rows
}
function fieldGrade(s,now=Date.now()){
 if(s.kind==='wan')return wanGrade(s,now)
 const f=fieldState(s),checks=[
  [f.app,'Anwendung vom Client erreichbar'],
  [f.lan&&f.ospf,'Zugangsnetz und Routing intakt'],
  [f.mgmt&&f.capacity&&Object.values(s.sw).every(d=>d.allowed.length===2),'Management, VLAN-Grenzen und beide Bündelmitglieder intakt'],
  [!s.impacts.length,'Keine neu verursachte Unterbrechung eines funktionierenden Dienstes'],
  [['app','mgmt','capacity'].every(t=>s.verified.includes(t)),'Anwendung, Management und Bündel nach letzter Änderung verifiziert'],
  [now-s.start<1200000,'Innerhalb von 20 Minuten abgegeben'],
  [!s.blind,'Betroffene Konfiguration vor der Änderung untersucht']]
 return {checks,ok:checks.every(([pass])=>pass),cause:!checks[5][0]?'time':s.impacts.length?'impact':s.blind||!f.app||!f.capacity||!f.mgmt?'evidence':'verification'}
}
function fieldRun(s,input){
 const cmd=input.toLowerCase().trim().replace(/\s+/g,' ').replace(/^sh /,'show ').replace(/^show run(?= |$)/,'show running-config').replace(/^int /,'interface ').replace(/gigabitethernet\s*/g,'gi').replace(/port-channel\s*/g,'po')
 if(s.kind==='wan')return wanRun(s,cmd)
 const config=()=>JSON.stringify([s.sw,s.area,s.passive,s.routerUp])
 const before=config(),count=s.edits,proof=s.verified,damage=s.impacts.length
 const code=s.device==='R1'?'3.2.b':s.mode==='po1'&&!cmd.includes('vlan')||['gi0/1','gi0/2'].includes(s.mode)?'3.1.b':'3.1.a'
 const key=s.device+'/'+s.mode,seen=s.seen??=[]
 const result=campusCommand(s,cmd)
 if(s.impacts.length>damage)(s.damage??=[]).push(code)
 if(result.startsWith('%'))return result
 const test=cmd.replace(/^do /,'')
 const observe=mode=>seen.push(s.device+'/'+mode)
 if(test==='show running-config')observe('*')
 if(test.startsWith('show running-config interface '))observe(test.split(' ').at(-1))
 if(/^show (interfaces?|int) trunk$/.test(test))observe('po1')
 if(test==='show vlan brief'||/^show (interfaces?|int) status$/.test(test))observe(s.clientPort.toLowerCase())
 if(/^show ip (interface|int) (brief|br)$/.test(test))observe('status')
 if(test==='show ip ospf interface gi0/0'){observe('gi0/0');observe('ospf')}
 s.seen=[...new Set(seen)]
 if(count!==s.edits){
  if(before===config()){s.edits=count;s.verified=proof}
  else if(!seen.includes(key)&&!seen.includes(s.device+'/*')&&
   !(s.device==='R1'&&seen.includes('R1/status')&&/^(no )?shut(down)?$/.test(cmd))){s.blind=true;(s.unseen??=[]).push(code)}
 }
 return result
}
function campusCommand(s,cmd){
 const f=fieldState(s),d=s.sw[s.device],idx=['gi0/1','gi0/2'].indexOf(s.mode)
 const m=cmd.match(/^device (sw1|sw2|r1|pc|wan)$/)
 if(m){s.device=m[1].toUpperCase();s.mode='exec';return 'Session selected.'}
 const test=cmd.replace(/^do /,'')
 if(s.device==='WAN'){
  if(/^show (running-config( interface gi0\/0)?|ip ospf interface( gi0\/0)?)$/.test(test))return 'interface Gi0/0\n ip address 172.18.0.2 255.255.255.252\n ip ospf 42 area 0'
  if(/^show ip ospf nei(ghbor)?$/.test(test))return f.ospf?'1.1.1.1 FULL/- 172.18.0.1 Gi0/0':'No neighbors'
  return '% Read-only carrier endpoint'
 }
 function verify(k,ok){if(ok&&!s.verified.includes(k))s.verified.push(k);return ok?'Success rate is 100 percent':'Success rate is 0 percent'}
 if(test==='?'||test==='help')return 'Local simulation. Select a device and enter a command. No guided help in assessment mode.'
 if(test.startsWith('ping ')){
  const dst=test.slice(5)
  if(dst==='192.0.2.80'&&s.device==='PC')return verify('app',f.app)
  if(dst===s.local+'1'&&s.device==='PC')return verify('lan',f.lan)
  if(dst==='10.99.0.2'&&s.device==='SW1')return verify('mgmt',f.mgmt)
  if(dst==='192.0.2.80'&&s.device==='R1')return verify('ospf',f.ospf)
  return '% Destination outside this simulated endpoint'
 }
 if(s.device==='PC')return test==='ipconfig'?'Address '+s.local+'10/24  Gateway '+s.local+'1':'% Unsupported endpoint command'
 if(test.startsWith('show ')){
  if(d){
   const cfg=[0,1].map(i=>'interface Gi0/'+(i+1)+'\n channel-group 1 mode '+d.modes[i]+'\n '+(d.links[i]?'no shutdown':'shutdown'))
   cfg.push('interface Port-channel1\n switchport mode trunk\n switchport trunk allowed vlan '+d.allowed.join(',')+'\n '+(d.up?'no shutdown':'shutdown'))
   if(s.device==='SW1')cfg.push('interface '+s.clientPort+'\n switchport mode access\n switchport access vlan '+d.access)
   if(test==='show running-config')return cfg.join('\n')
   if(test.startsWith('show running-config interface '))return cfg.find(l=>l.toLowerCase().replace('port-channel','po').split('\n')[0]===test.slice(20))||'% Unknown interface'
   if(/^show (etherchannel summary|etherchannel 1 summary)$/.test(test)){
    verify('capacity',f.capacity)
    return 'Group  Port-channel  Protocol  Ports\n1      Po1('+(f.links.some(Boolean)&&d.up?'SU':'SD')+') LACP      '+f.links.map((on,i)=>'Gi0/'+(i+1)+(on?'(P)':d.links[i]?'(I)':'(D)')).join(' ')
   }
   if(/^show (interfaces?|int) trunk$/.test(test))return 'Port   State   Allowed VLANs\nPo1    '+(d.up&&f.links.some(Boolean)?'trunking':'down')+'    '+d.allowed.join(',')
   if(test==='show vlan brief')return [s.vlan,88,99].map(v=>v+' active '+(s.device==='SW1'&&d.access===v?s.clientPort:'')).join('\n')
   if(/^show (interfaces?|int) status$/.test(test))return d.links.map((on,i)=>'Gi0/'+(i+1)+(on?' connected':' disabled')).join('\n')+(s.device==='SW1'?'\n'+s.clientPort+' connected '+d.access:'')
  }else{
   if(test==='show running-config'||test==='show running-config interface gi0/0')return 'interface Gi0/0\n ip address 172.18.0.1 255.255.255.252\n ip ospf 10 area '+s.area+'\n '+(s.routerUp?'no shutdown':'shutdown')+(test==='show running-config'?'\nrouter ospf 10\n '+(s.passive?'passive-interface Gi0/0':''):'')
   if(/^show ip (interface|int) (brief|br)$/.test(test))return 'Gi0/0 172.18.0.1 '+(s.routerUp?'up up':'administratively down down')+'\nGi0/1.'+s.vlan+' '+s.local+'1 up up'
   if(test==='show ip ospf interface gi0/0')return 'Area '+s.area+' process 10 '+(s.passive?'Passive interface':'Hello 10 Dead 40')
   if(/^show ip ospf nei(ghbor)?$/.test(test))return f.ospf?'2.2.2.2 FULL/- 172.18.0.2 Gi0/0':'No neighbors'
   if(test==='show ip route')return 'C '+s.local+'0/24'+(s.routerUp?'\nC 172.18.0.0/30':'')+(f.ospf?'\nO 192.0.2.0/24 via 172.18.0.2':'')
  }
  return '% Unsupported show command.'
 }
 if(cmd==='end'){s.mode='exec';return ''}
 if(cmd==='exit'){s.mode=['config','exec'].includes(s.mode)?'exec':'config';return ''}
 if(/^(conf t|configure terminal)$/.test(cmd)){s.mode='config';return ''}
 if(s.mode==='exec')return '% Enter configuration mode first'
 if(cmd==='router ospf 10'&&!d){s.mode='ospf';return ''}
 if(cmd.startsWith('interface ')){
  const name=cmd.slice(10)
  if(d?['gi0/1','gi0/2','po1',...(s.device==='SW1'?[s.clientPort.toLowerCase()]:[])].includes(name):name==='gi0/0'){s.mode=name;return ''}
  return '% Unknown interface'
 }
 const group=cmd.match(/^channel-group 1 mode (active|passive)$/),vlans=cmd.match(/^switchport trunk allowed vlan (?:(add|remove) )?([0-9,]+)$/),area=cmd.match(/^ip ospf 10 area (\d+)$/)
 const help='% Unsupported command or context.'
 if(d&&idx>=0&&group)d.modes[idx]=group[1]
 else if(d&&s.mode==='po1'&&vlans){
  const list=vlans[2].split(',').map(Number)
  if(list.some(v=>v<1||v>4094))return '% Invalid VLAN'
  d.allowed=[...new Set(vlans[1]==='add'?d.allowed.concat(list):vlans[1]==='remove'?d.allowed.filter(x=>!list.includes(x)):list)].sort((a,b)=>a-b)
 }else if(d&&s.mode===s.clientPort.toLowerCase()&&/^switchport access vlan \d+$/.test(cmd)&&[88,99,s.vlan].includes(+cmd.split(' ').at(-1)))d.access=+cmd.split(' ').at(-1)
 else if(!d&&s.mode==='gi0/0'&&area)s.area=Number(area[1])
 else if(!d&&s.mode==='ospf'&&/^(no )?passive-interface gi0\/0$/.test(cmd))s.passive=!cmd.startsWith('no ')
 else if(/^(no )?(shut|shutdown)$/.test(cmd)){
  const up=cmd.startsWith('no ')
  if(d&&idx>=0)d.links[idx]=up
  else if(d&&s.mode==='po1')d.up=up
  else if(!d&&s.mode==='gi0/0')s.routerUp=up
  else return help
 }else return help
 s.edits++;s.verified=[]
 const after=fieldState(s)
 for(const key of ['mgmt','app','capacity'])if(f[key]&&!after[key]&&!s.impacts.includes(key))s.impacts.push(key)
 return ''
}
// Two point-to-point paths. Evaluate converged forwarding after each action.
function wanNew(seed,start=Date.now()){
 const primary=seed%2,base=4*(1+((seed>>>1)%60)),faults=[]
 const paths=[0,1].map(i=>({peer:'172.20.0.'+(base+i*4+2),up:true,passive:false,cost:i===primary?10:80}))
 const mask=1+((seed>>>8)%7)
 if(mask&1){paths[primary].cost=120;faults.push('metric')}
 if(mask&2){paths[1-primary].passive=true;faults.push('silent')}
 if(mask&4){paths[primary].up=false;faults.push('offline')}
 return {kind:'wan',device:'EDGE',mode:'exec',start,log:[],verified:[],impacts:[],faults,edits:0,primary,paths,cut:false}
}
function wanState(s){
 const live=s.paths.map((p,i)=>p.up&&!p.passive&&!(s.cut&&i===s.primary))
 const best=Math.min(...s.paths.map((p,i)=>live[i]?p.cost:Infinity))
 const routes=live.map((up,i)=>up&&s.paths[i].cost===best)
 return {live,routes,app:live.some(Boolean),preferred:routes[s.primary]&&!routes[1-s.primary]}
}
function wanGrade(s,now){
 const f=wanState(s)
 const checks=[
  [!s.cut&&f.live.every(Boolean),'Beide Nachbarn im Normalbetrieb erreichbar'],
  [f.preferred,'Nur der bestellte Pfad ist im Normalbetrieb aktiv'],
  [!s.blind,'Betroffene Konfiguration vor der Korrektur untersucht'],
  [!s.impacts.length,'Kein zusätzlicher Ausfall der Anwendung'],
  [['normal','backup','recovery'].every(k=>s.verified.includes(k)),'Erreichbarkeit im Normalbetrieb, beim Ausfall und nach Rückkehr belegt'],
  [now-s.start<1200000,'Innerhalb von 20 Minuten abgegeben']]
 return {checks,ok:checks.every(([v])=>v),cause:!checks[5][0]?'time':s.impacts.length?'impact':checks.slice(0,3).some(([v])=>!v)?'evidence':'verification'}
}
function wanRun(s,cmd){
 const f=wanState(s),test=cmd.replace(/^do /,''),mode=/^gi0\/([01])$/.exec(s.mode)
 const path=mode&&s.paths[+mode[1]]
 const help='% Unsupported command or context.'
 const device=cmd.match(/^device (edge|pc)$/)
 if(device){s.device=device[1].toUpperCase();s.mode='exec';return 'Session selected.'}
 if(test==='?'||test==='help')return 'Local simulation. Select a device and enter a command. No guided help in assessment mode.'
 function update(){
  if(f.app&&!wanState(s).app&&!s.impacts.includes('app'))s.impacts.push('app')
  return ''
 }
 if(/^provider (up|down)$/.test(cmd)){
  const cut=cmd.endsWith('down')
  if(s.cut!==cut){
   if(cut)s.verified=s.verified.filter(k=>k==='normal')
   s.cut=cut;update()
  }
  return 'Primary carrier '+(cut?'down':'up')
 }
 if(test==='ping 192.0.2.80'){
  if(s.device==='PC'&&f.app){
   const k=s.cut?'backup':s.verified.includes('backup')?'recovery':'normal'
   if((s.cut?s.verified.includes('normal'):f.preferred&&f.live.every(Boolean))&&!s.verified.includes(k))s.verified.push(k)
  }
  return 'Success rate is '+(f.app?'100':'0')+' percent'
 }
 if(s.device==='PC')return help
 if(test.startsWith('show ')){
  const cfg=test.match(/^show (running-config|ip ospf interface)(?: (?:interface )?gi0\/([01]))?$/)
  if(cfg){
   const rows=[]
   s.paths.forEach((p,i)=>{
    if(cfg[2]!=null&&+cfg[2]!==i)return
    p.seen=true
    if(cfg[1]==='running-config'){
     rows.push('interface Gi0/'+i+'\n ip ospf 10 area 0\n ip ospf cost '+p.cost+'\n '+(p.up?'no shutdown':'shutdown'))
    }else rows.push('Gi0/'+i+' Area 0 Cost '+p.cost+' '+(p.passive?'Passive interface':'Hello 10 Dead 40')+' '+(p.up?'enabled':'administratively down'))
    if(cfg[2]==null||cfg[1]!=='running-config')p.policySeen=true
   })
   if(test==='show running-config')rows.push('router ospf 10',...s.paths.flatMap((p,i)=>p.passive?[' passive-interface Gi0/'+i]:[]))
   return rows.join('\n')
  }
  if(/^show ip (interface|int) (brief|br)$/.test(test))return s.paths.map((p,i)=>{p.statusSeen=true;return 'Gi0/'+i+' '+(!p.up?'administratively down down':s.cut&&s.primary===i?'down down':'up up')}).join('\n')
  if(/^show ip ospf nei(ghbor)?$/.test(test))return s.paths.flatMap((p,i)=>f.live[i]?[p.peer+' FULL/- Gi0/'+i]:[]).join('\n')||'No neighbors'
  if(/^show ip route( ospf| 192\.0\.2\.(80|0))?$/.test(test))return s.paths.flatMap((p,i)=>f.routes[i]?['O 192.0.2.0/24 [110/'+(p.cost+1)+'] via '+p.peer+', Gi0/'+i]:[]).join('\n')||'No route to application'
  return help
 }
 if(cmd==='end'){s.mode='exec';return ''}
 if(cmd==='exit'){s.mode=['config','exec'].includes(s.mode)?'exec':'config';return ''}
 if(/^(conf t|configure terminal)$/.test(cmd)){s.mode='config';return ''}
 if(s.mode==='exec')return '% Enter configuration mode first'
 if(cmd==='router ospf 10'){s.mode='ospf';return ''}
 if(/^interface gi0\/[01]$/.test(cmd)){s.mode=cmd.slice(10);return ''}
 const cost=cmd.match(/^ip ospf cost (\d+)$/),passive=cmd.match(/^(no )?passive-interface gi0\/([01])$/)
 function set(p,key,value,seen){
  if(p[key]===value)return ''
  if(!seen)s.blind=true
  p[key]=value;s.verified=[];s.edits++
  return update()
 }
 // Both simulated gigabit links use the default reference bandwidth.
 if(path&&cmd==='no ip ospf cost')return set(path,'cost',1,path.seen)
 if(path&&cost&&+cost[1]>=1&&+cost[1]<=65535)return set(path,'cost',+cost[1],path.seen)
 if(path&&/^(no )?shut(down)?$/.test(cmd))return set(path,'up',cmd.startsWith('no '),path.seen||path.statusSeen)
 if(s.mode==='ospf'&&passive){
  const p=s.paths[+passive[2]]
  return set(p,'passive',!passive[1],p.policySeen)
 }
 return help
}
function fieldStart(kind='campus'){
 const wan=kind==='wan',storage=fieldKey+(wan?'.wan':'')
 const saved=localStorage.getItem(storage)
 const s=fieldSession=saved?JSON.parse(saved):(wan?wanNew:fieldNew)(crypto.getRandomValues(new Uint32Array(1))[0])
 localStorage.setItem(storage,JSON.stringify(s))
 const known=Learn.read().some(e=>e.src==='Blindlab'&&String(e.id).startsWith('wan:')===wan)
 const brief=wan?'<h2>Branch 2</h2><p>Following a maintenance window, users report intermittent access to external services. Restore normal service and redundancy. Only the preferred circuit should carry traffic under normal conditions. Demonstrate application access from PC before, during and after a primary circuit failure without disrupting users.</p><pre>PC ─ EDGE ══ WAN ══ App 192.0.2.80\nPreferred Gi0/'+s.primary+' · Standby Gi0/'+(1-s.primary)+'</pre>':
 '<h2>Branch 1</h2><p>Following maintenance, users report degraded access or reduced resilience. Restore service while preserving segmentation and healthy paths. Demonstrate application access from PC, management access from SW1 and full capacity across both inter-switch links after the final change.</p><pre>PC ─ '+s.clientPort+' SW1 ══ SW2 ─ R1 ─ WAN ─ App\nClient segment '+s.vlan+' · '+s.local+'10/24 · Gateway '+s.local+'1\nSW1 ↔ SW2 · Gi0/1 + Gi0/2 · Segments '+s.vlan+',99 only\nSW2 management 10.99.0.2 · App 192.0.2.80\nR1 Gi0/0 ─ WAN 172.18.0.2</pre>'
 show('<section lang="en"><small>BLIND INCIDENT · 20 MIN · '+(known?'PRACTICE':'FIRST ATTEMPT')+'</small>'+brief+'<nav>'+(wan?['PC','EDGE']:['PC','SW1','SW2','R1','WAN']).map(n=>'<button data-node="'+n+'">'+n+'</button>').join('')+(wan?'<button data-carrier="down">Disconnect primary</button><button data-carrier="up">Restore primary</button>':'')+'<b id="fieldTime"></b></nav><pre id="terminal" role="log" style="height:235px;overflow:auto"></pre><form id="shell"><label id="prompt" for="command"></label> <input id="command" style="width:min(100%,540px);padding:10px;font:16px monospace" autocomplete="off" spellcheck="false" placeholder="Command"><button>Run</button></form><p>20 min · Local simulation · Inspect before changing · Avoid new outages</p><button class="primary" id="fieldSubmit">Submit incident</button> <button onclick="home()">Leave · timer continues</button></section>')
 function render(){
  $('terminal').textContent=s.log.join('\n')
  $('terminal').scrollTop=$('terminal').scrollHeight
  $('prompt').textContent=s.device+(s.mode==='exec'?'':'('+s.mode+')')+'#'
  $('command').focus()
 }
 function execute(line){
  if(Date.now()-s.start>=1200000)return finish()
  const prompt=$('prompt').textContent
  s.log.push(prompt+' '+line,fieldRun(s,line))
  s.log=s.log.slice(-160)
  localStorage.setItem(storage,JSON.stringify(s))
  $('command').value='';render()
 }
 $('shell').onsubmit=e=>{e.preventDefault();execute($('command').value.trim())}
 view.querySelectorAll('[data-carrier]').forEach(b=>b.onclick=()=>execute('provider '+b.dataset.carrier))
 view.querySelectorAll('[data-node]').forEach(b=>b.onclick=()=>execute('device '+b.dataset.node))
 function finish(){
  if(fieldSession!==s||!localStorage.getItem(storage))return
  clearInterval(timer);fieldSession=null;localStorage.removeItem(storage)
  const result=fieldGrade(s),id=(wan?'wan:':'')+s.faults.slice().sort().join('+')
  const labels={metric:'Die Kosten am bevorzugten Port waren zu hoch. Senke sie oder erhöhe die Kosten des Ersatzpfads. Gleichstand erzeugt Lastverteilung',silent:'Der Ersatzpfad sendete keine Hellos. Hebe den Passivmodus am Ersatzport im OSPF-Prozess auf',offline:'Der primäre Port war administrativ abgeschaltet. Aktiviere ihn und prüfe den Nachbarstatus',trunk:'VLAN im Trunk ergänzen',member:'Mindestens einen Partner des passiven LACP-Paars aktivieren',access:'Clientport dem vorgesehenen VLAN zuordnen',ospf:'WAN-Interface dem Backbone-Gebiet zuordnen',port:'WAN-Port aktivieren',route:'Passivmodus am WAN-Uplink aufheben'}
  const topics=fieldTopics(s,result)
  Learn.log('Blindlab',topics[0].code,id,result.ok,5,false,Date.now()-s.start,Date.now(),result.ok?'':result.cause,topics)
  const feedback=topics.map(r=>'<p>'+r.code+' · '+(r.ok?'Ziel erreicht':causeBook[r.cause][0]+' '+coachAction(r.code,r.cause))+'</p>').join('')
  show('<section><h1>'+(result.ok?'Abgenommen':'Nacharbeit erforderlich')+'</h1>'+result.checks.map(([v,t])=>'<p>'+(v?'✓ ':'✗ ')+t+'</p>').join('')+'<h3>Auswertung nach Lernziel</h3>'+feedback+'<h3>Ausgangslage und Korrektur</h3>'+s.faults.map(k=>'<p>'+labels[k]+'.</p>').join('')+(s.blind?'<p>Mindestens eine Änderung erfolgte ohne passenden Befund. Untersuche vor dem Eingriff die betroffene Konfiguration oder den jeweiligen Betriebszustand.</p>':'')+(wan?'<p>Kontrolliere den nächsten Hop mit show ip route. Teste vom PC mit ping 192.0.2.80, simuliere den Ausfall mit provider down und prüfe erneut. Stelle mit provider up den Normalbetrieb her und wiederhole die Messung.</p>':'<p>Prüfe nach der letzten Änderung vom PC aus 192.0.2.80, von SW1 aus 10.99.0.2 mit ping und das Bündel mit show etherchannel summary.</p>')+'<details><summary>Verlauf</summary><pre>'+esc(s.log.join('\n'))+'</pre></details><button onclick="fieldStart(\''+kind+'\')">Neuer Fall</button> <button onclick="home()">Lernprofil</button></section>')
 }
 $('fieldSubmit').onclick=finish
 function tick(){
  if(!$('fieldTime')||s!==fieldSession)return clearInterval(timer)
  const seconds=Math.ceil((s.start+1200000-Date.now())/1000)
  if(seconds<=0)return finish()
  $('fieldTime').textContent=Math.floor(seconds/60)+':'+String(seconds%60).padStart(2,'0')
 }
 const timer=setInterval(tick,500)
 render();tick()
}
