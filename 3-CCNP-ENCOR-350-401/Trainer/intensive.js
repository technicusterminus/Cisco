// Small, deterministic IOS models for independent, timed change windows.
const Intensive=(()=>{
 const lifetime=900000,key='encor.window.v1'
 const address=n=>n.split('.').reduce((a,b)=>a*256+Number(b),0)>>>0
 const ipv4=x=>x.split('.').length===4&&x.split('.').every(n=>/^\d{1,3}$/.test(n)&&+n<256)
 const inRange=(ip,net,wc)=>((address(ip)^address(net))&~address(wc))===0
 const check=(code,ok,label,why,cause='evidence')=>({code,ok:!!ok,label,why,cause})
 const port=i=>'GigabitEthernet0/'+i
 const mask='255.255.255.0'
 const run='show running-config'
 const bad='% Command unavailable in this lab or invalid in this mode.'
 const success=ok=>ok?'!!!!!\nSuccess rate is 100 percent (5/5)':'.....\nSuccess rate is 0 percent (0/5)'
 function pat(seed){
  const prefix='10.'+(10+seed%180)+'.'+(seed%89+4)+'.'
  const first=seed%2?128:0, second=128-first,staff=prefix+first,guest=prefix+second
  const host=prefix+(first+17),visitor=prefix+(second+28),number=10+seed%49
  const target='198.51.100.40',outside='203.0.113.2'
  const inside=seed%3===0, seq=seed%5+10
  const shadow=seed%4===1, partial=seed%4===2, ready=!inside&&seed%4===3
  const rows={[seq]:`deny ${prefix}0 0.0.0.255`}
  if(shadow)rows[seq+10]=`permit ${staff} 0.0.0.127`
  if(partial||ready)rows[seq-1]=`permit ${staff} 0.0.0.${ready?127:63}`
  const state={inside,rows,hits:{}}
  const entries=s=>Object.entries(s.rows)
  function match(s,ip){
   return entries(s).find(([,line])=>{
    const [,net,wc]=line.split(' ')
    return net==='any'||inRange(ip,net,wc)
   })
  }
  const eligible=(s,ip)=>match(s,ip)?.[1].startsWith('permit')||false
  const all=(s,offset,wanted)=>Array.from({length:128},(_,i)=>prefix+(offset+i)).every(ip=>eligible(s,ip)===wanted)
  const acl=s=>entries(s).map(([k,line])=>' '+k+' '+line).join('\n')
  const cmd=`ip access-list standard ${number}`
  return {state,hosts:['EDGE','STAFF','GUEST'],
   interfaces:[['Gi0/0',prefix+(first+1)],['Gi0/1',prefix+(second+1)],['Gi0/2',outside]],
   title:'West office · Change window',
   task:`Staff at the west office cannot reach ${target}. Restore interface overload for the entire STAFF subnet. Only STAFF may match the existing translation list among the two inside subnets. No GUEST translation may occur, even temporarily. Keep both gateways and the WAN unchanged. Demonstrate both client outcomes and inspect a live mapping after the final change. The provider discards private source addresses.`,
   map:`STAFF  ${host}/25 ── Gi0/0 ┐\n                           EDGE ── Gi0/2 ${outside}/30 ── ISP ── ${target}\nGUEST  ${visitor}/25 ── Gi0/1 ┘`,
   config:s=>`interface ${port(0)}\n ip address ${prefix}${first+1} 255.255.255.128${s.inside?'\n ip nat inside':''}
interface ${port(1)}
 ip address ${prefix}${second+1} 255.255.255.128
 ip nat inside
interface ${port(2)}
 ip address ${outside} 255.255.255.252
 ip nat outside
ip nat inside source list ${number} interface ${port(2)} overload
ip route 0.0.0.0 0.0.0.0 203.0.113.1
${cmd}
${acl(s)}`,
   read(s,c,user,proof){
    if(user!=='EDGE'){
     const ip=user==='STAFF'?host:visitor,gw=prefix+((user==='STAFF'?first:second)+1)
     if(c==='show ip interface brief')return 'Gi0/0   '+ip+'   up   up'
     if(c==='ping '+gw)return success(true)
     if(c!=='ping '+target)return bad
     const ok=(user==='GUEST'||s.inside)&&eligible(s,ip)
     if(ok)s.hits[ip]=true
     proof[user]=ok===(user==='STAFF')
     return success(ok)
    }
    if(['show access-lists','show ip access-lists'].some(x=>c===x||c===x+' '+number))return 'Standard IP access list '+number+'\n'+acl(s)
    if(c==='show ip nat translations'){
     proof.mapping=!!s.hits[host]
     return 'Pro   Inside global     Inside local       Outside local     Outside global\n'+Object.keys(s.hits).map(ip=>`icmp  ${outside}:1   ${ip}:1  ${target}:1   ${target}:1`).join('\n')
    }
    if(c==='show ip nat statistics')return `Inside interfaces: ${s.inside?'Gi0/0, ':''}Gi0/1\nOutside interfaces: Gi0/2\nTotal active translations: ${Object.keys(s.hits).length}`
   },
   change(s,c,ctx){
    if(c===cmd){ctx.mode='acl';return ''}
    if(ctx.mode==='if0'&&/^(no )?ip nat inside$/.test(c)){s.inside=!c.startsWith('no ');return true}
    let line=c
    if(c.startsWith('access-list '+number+' '))line=c.slice(('access-list '+number+' ').length)
    else if(ctx.mode!=='acl')return
    const del=line.match(/^no (\d+)$/)
    if(del){delete s.rows[del[1]];return true}
    const m=line.match(/^(?:(\d+) )?(permit|deny) (?:(any)|(?:host )?([\d.]+)(?: ([\d.]+))?)$/)
    if(!m||(/\bhost /.test(line)&&m[5])||(!m[3]&&!ipv4(m[4]))||(m[5]&&!ipv4(m[5])))return
    const k=m[1]?+m[1]:Math.max(0,...Object.keys(s.rows).map(Number))+10
    if(k<1||k>2147483647||s.rows[k])return '% Invalid or occupied sequence number'
    s.rows[k]=m[2]+' '+(m[3]||m[4]+' '+(m[5]||'0.0.0.0'))
    return true
   },
   incident:s=>!all(s,second,false)?'Eine Regel erlaubte zeitweise die Übersetzung von Gästen.':null,
   grade:(s,p)=>[
    check('5.2.a',all(s,first,true)&&all(s,second,false),'Beide Netze vollständig getrennt',`Die erste passende Regel entscheidet. Der Eintrag ${seq} erfasst beide Hälften. ${shadow?'Die vorhandene Freigabe steht dahinter und bleibt wirkungslos.':partial?'Die frühere Freigabe deckt nur 64 Adressen ab. Auch wenn der Testrechner bereits erreichbar ist, bleibt der Rest ausgesperrt.':ready?'Die Freigabe ist bereits korrekt. Entscheidend ist hier die Rolle der Schnittstelle.':'Eine frühere Freigabe mit Wildcard 0.0.0.127 trennt die beiden /25-Netze.'}`,'constraint'),
    check('3.3.b',s.inside&&eligible(s,host),'PAT für den Mitarbeiteranschluss',`Der Verkehr muss auf Gi0/0 als inside eintreten. Die Liste wählt den Verkehr zur Übersetzung aus. Den Rückweg für private Adressen verhindert hier der Provider.`),
    check('3.3.b',p.STAFF&&p.GUEST&&p.mapping,'Positiver und negativer Test mit Übersetzung',`Prüfe beide Endgeräte nach der letzten Änderung und dann die aktuelle ICMP-Zuordnung auf EDGE. Ein Ping vom Router würde den Eingangspfad überspringen.`,'verification')],
   answer:`configure terminal\n${ready?'':cmd+'\n '+(shadow?'no '+seq:'5 permit '+staff+' 0.0.0.127')+'\n exit\n'}${inside?'':'interface Gi0/0\n ip nat inside\n'}end`,
   verify:[['STAFF','ping '+target],['GUEST','ping '+target],['EDGE','show ip nat translations']]
  }
 }
 function ospf(seed){
  const pid=10+seed%80, area=1+seed%49, main=seed%2, alt=1-main,goal=80+seed%31
  const net='10.'+(30+seed%160)+'.',remote=net+'90.1',lan=net+'20.0/24'
  const cost=i=>i===main?20+seed%15:35+seed%20
  const peer=i=>net+(i+1)+'.2'
  const initial=i=>({area:i===main&&seed%4<=1?area:0,passive:i===main&&[1,2].includes(seed%4),
   cost:i===main?(seed%4===3?95+cost(alt)-cost(main):120):95})
  const state={links:[initial(0),initial(1),{area,passive:true,cost:10}]}
  const up=(s,i)=>s.links[i].area===0&&!s.links[i].passive
  const total=(s,i)=>s.links[i].cost+cost(i)
  const best=s=>[0,1].filter(i=>up(s,i)&&(!up(s,1-i)||total(s,i)<=total(s,1-i)))
  const adj=s=>[0,1].filter(i=>up(s,i)).map(i=>`${peer(i)}   1   FULL/ -   00:00:34   ${peer(i)}    Gi0/${i}`).join('\n')
  const router='router ospf '+pid
  const cfg=(s,i)=>`interface ${port(i)}
 ip address ${net}${i===2?'20':i+1}.1 ${i===2?mask:'255.255.255.252'}
 ip ospf ${pid} area ${s.links[i].area}${i===2?'':'\n ip ospf network point-to-point'}
 ip ospf cost ${s.links[i].cost}`
  return {state,hosts:['EDGE'],interfaces:[['Gi0/0',net+'1.1'],['Gi0/1',net+'2.1'],['Gi0/2',net+'20.1']],
   title:'Research park · Change window',
   task:`Restore both point-to-point adjacencies to the backbone. Traffic to ${remote}/32 must use Gi0/${main} alone with a total metric of exactly ${goal}. Preserve the working backup throughout. Keep ${lan} advertised in area ${area} without ever sending Hellos onto it. Use interface-level costs. Verify neighbors, the selected route and reachability after the change.`,
   map:`                          ┌─ Gi0/0 ── ${peer(0)}   area 0   remaining cost ${cost(0)}
${lan} ─ Gi0/2 ─ EDGE ┤                                              ─ ${remote}/32
                          └─ Gi0/1 ── ${peer(1)}   area 0   remaining cost ${cost(1)}`,
   config:s=>[0,1,2].map(i=>cfg(s,i)).join('\n')+'\n'+router+'\n'+s.links.map((v,i)=>v.passive?' passive-interface '+port(i):'').filter(Boolean).join('\n'),
   read(s,c,user,p){
    if(c==='show ip ospf neighbor'){p.neighbor=up(s,0)&&up(s,1);return 'Neighbor ID   Pri   State   Dead Time   Address   Interface\n'+adj(s)}
    if(c==='show ip ospf interface brief')return 'Interface   PID   Area   Cost   State   Nbrs\n'+s.links.map((l,i)=>`Gi0/${i}   ${pid}   ${l.area}   ${l.cost}   ${i===2?'DR':'P2P'}   ${+up(s,i)}${l.passive?'   Passive':''}`).join('\n')
    if(['show ip route','show ip route ospf','show ip route '+remote,'show ip route '+remote+' 255.255.255.255'].includes(c)){
     p.route=best(s).length===1&&best(s)[0]===main&&total(s,main)===goal
     return best(s).map(i=>`O    ${remote}/32 [110/${total(s,i)}] via ${peer(i)}, GigabitEthernet0/${i}`).join('\n')||'% Network not in table'
    }
    if(c==='ping '+remote){p.ping=!!best(s).length;return success(p.ping)}
   },
   change(s,c,ctx){
    if(c===router){ctx.mode='ospf';return ''}
    let m=c.match(/^(no )?passive-interface (gi0\/([012])|default)$/)
    if(ctx.mode==='ospf'&&m){
     if(m[2]==='default')s.links.forEach(x=>x.passive=!m[1])
     else s.links[+m[3]].passive=!m[1]
     return true
    }
    const l=s.links[+ctx.mode.slice(2)]
    if(!ctx.mode.startsWith('if')||!l)return
    m=c.match(/^ip ospf cost (\d+)$/)
    if(m&&+m[1]>0&&+m[1]<65536){l.cost=+m[1];return true}
    m=c.match(/^ip ospf (\d+) area (\d+|0\.0\.0\.0)$/)
    if(m&&+m[1]===pid&&(+m[2]<=4294967295||m[2]==='0.0.0.0')){l.area=+m[2]||0;return true}
   },
   incident:s=>!up(s,alt)?'Die bereits aktive Reserveverbindung fiel aus.':
     !s.links[2].passive||s.links[2].area!==area?'Auf dem LAN wurde die passive Ankündigung in der vorgesehenen Area unterbrochen.':null,
   grade:(s,p)=>[
    check('3.2.b',up(s,main)&&up(s,alt),'Zwei vollständige Nachbarschaften',`Gi0/${main} benötigt Area 0 und aktive Hellos. Die Prozessnummer ist lokal. Passiv bleibt nur der LAN-Anschluss.`),
    check('3.2.b',best(s).length===1&&best(s)[0]===main&&total(s,main)===goal,'Exakte Metrik und eindeutiger Pfad',`Ziehe die Restkosten ${cost(main)} vom Ziel ${goal} ab. Es bleiben ${goal-cost(main)}. Bei Kostengleichheit würde auch der Ersatzpfad Verkehr führen.`,'constraint'),
    check('3.2.b',p.neighbor&&p.route&&p.ping,'Nachbarn, Routenwahl und Erreichbarkeit belegt','Auch über die Reserve kann der Ping gelingen. Erst beide FULL-Zustände und der richtige Next Hop mit der geforderten Metrik belegen die Reparatur.','verification')],
   answer:`configure terminal\ninterface Gi0/${main}\n${initial(main).area?' ip ospf '+pid+' area 0\n':''} ip ospf cost ${goal-cost(main)}\n${initial(main).passive?' exit\n'+router+'\n no passive-interface Gi0/'+main+'\n':''}end`,
   verify:[['EDGE','show ip ospf neighbor'],['EDGE','show ip route '+remote],['EDGE','ping '+remote]]
  }
 }
 function bgp(seed){
  const asn=64530+seed%300, peer='192.0.2.2', net='10.'+(5+seed%205)+'.', prod=net+'4.0', privateNet=net+'5.0',old=net+'6.0'
  const network=ip=>'network '+ip+' mask '+mask
  const filter='ip prefix-list export', router='router bgp '+asn
  const seq=10+seed%9,wrong=seed%2===0
  const state={rows:{[seq]:'permit '+old+'/24',[seq+10]:'deny 0.0.0.0/0 le 32'},nets:[old,privateNet],asn:wrong?65201:65200}
  if(seed%4===3)state.nets.push(prod)
  if(seed%4===2)state.rows[6]='permit '+prod+'/24'
  const up=s=>s.asn===65200
  function accepted(s,ip){
   for(const rule of Object.values(s.rows)){
    const [action,entry,...limits]=rule.split(' '),[block,len]=entry.split('/')
    const min=limits.includes('ge')?+limits[limits.indexOf('ge')+1]:+len
    const max=limits.includes('le')?+limits[limits.indexOf('le')+1]:limits.length?32:+len
    if(min<=24&&max>=24&&inRange(ip,block,wild(len)))return action==='permit'
   }
   return false
  }
  function wild(len){
   const w=2**(32-len)-1
   return [24,16,8,0].map(n=>(w>>>n)&255).join('.')
  }
  const exportList=s=>up(s)?s.nets.filter(ip=>accepted(s,ip)):[]
  const prefix=s=>Object.entries(s.rows).map(([k,v])=>filter+' seq '+k+' '+v).join('\n')
  const good=s=>exportList(s).includes(prod)&&exportList(s).includes(old)&&!accepted(s,privateNet)
  const neighbor='neighbor '+peer+' remote-as '
  return {state,hosts:['EDGE'],interfaces:[['Gi0/0','192.0.2.1'],['Vlan4',net+'4.1'],['Vlan5',net+'5.1'],['Vlan6',net+'6.1']],
   title:'Partner handoff · Change window',
   task:`The partner needs the new production prefix ${prod}/24 and the existing ${old}/24. Establish IPv4 unicast service and originate production from the connected route. Keep ${privateNet}/24 in local BGP for other sites. Never advertise it to this peer. Preserve the existing export list and its final deny. Verify session state, local BGP and what the peer is actually being sent.`,
   map:`Production ${prod}/24 ─┐\nExisting   ${old}/24 ─┼─ EDGE AS ${asn} ── 192.0.2.1/30 ── ${peer} AS 65200\nManagement ${privateNet}/24 ─┘`,
   config:s=>router+'\n '+s.nets.map(network).join('\n ')+'\n '+neighbor+s.asn+'\n neighbor '+peer+' prefix-list export out\n'+prefix(s),
   read(s,c,user,p){
    const outbound=exportList(s)
    if(c==='show ip bgp summary'){
     p.session=up(s)
     return `Neighbor          V    AS       State/PfxRcd\n${peer}         4    ${s.asn}    ${up(s)?'0':'Active'}`
    }
    if(c==='show ip route'||c==='show ip route connected'||[prod,privateNet,old].some(ip=>c==='show ip route '+ip))
     return [prod,privateNet,old].filter(ip=>!/\d$/.test(c)||c.endsWith(' '+ip)).map((ip,i)=>'C    '+ip+'/24 is directly connected, Vlan'+(4+[prod,privateNet,old].indexOf(ip))).join('\n')
    if(c==='show ip prefix-list'||c==='show ip prefix-list export')return prefix(s)
    if(c==='show ip bgp'){
     p.local=s.nets.includes(prod)&&s.nets.includes(privateNet)
     return '    Network          Next Hop     Weight Path\n'+s.nets.map(ip=>'*>  '+ip+'/24      0.0.0.0      32768 i').join('\n')
    }
    if(['neighbors','neighbor'].some(x=>c==='show ip bgp '+x+' '+peer+' advertised-routes')){
     p.sent=good(s)
     return !up(s)?'% Neighbor is not established':outbound.map(ip=>'*> '+ip+'/24    0.0.0.0    32768 i').join('\n')+'\nTotal number of prefixes '+outbound.length
    }
   },
   change(s,c,ctx){
    if(c===router){ctx.mode='bgp';return ''}
    if(ctx.mode==='bgp'){
     if(c.startsWith(neighbor)&&/^\d+$/.test(c.slice(neighbor.length))&&+c.slice(neighbor.length)>0&&+c.slice(neighbor.length)<4294967295){s.asn=+c.slice(neighbor.length);return true}
     for(const ip of [prod,privateNet,old]){
      if(c===network(ip)){if(!s.nets.includes(ip))s.nets.push(ip);return true}
      if(c==='no '+network(ip)){s.nets=s.nets.filter(n=>n!==ip);return true}
     }
    }
    const del=c.match(/^no ip prefix-list export seq (\d+)$/)
    if(del){delete s.rows[del[1]];return true}
    const m=c.match(/^ip prefix-list export (?:seq (\d+) )?((?:permit|deny) ([\d.]+)\/(\d+)(?: ge (\d+))?(?: le (\d+))?)$/)
    if(!m||!ipv4(m[3])||+m[4]>32||(address(m[3])&address(wild(m[4])))!==0)return
    if([m[5],m[6]].some(x=>x!==undefined&&(+x<=+m[4]||+x>32))||+m[5]>+m[6])return
    const k=m[1]?+m[1]:Math.max(0,...Object.keys(s.rows).map(Number))+5
    if(k<1||k>4294967294||s.rows[k])return '% Invalid or occupied sequence number'
    s.rows[k]=m[2];return true
   },
   incident:s=>exportList(s).includes(privateNet)?'Das Managementnetz wurde zwischenzeitlich exportiert.':
     !s.nets.includes(privateNet)||!s.nets.includes(old)||!accepted(s,old)?'Ein bestehender Standort verlor seine Route.':null,
   grade:(s,p)=>[
    check('3.2.c',up(s)&&s.nets.includes(prod)&&s.nets.includes(privateNet),'Sitzung und lokale Präfixe',`Die Gegenstelle verwendet AS 65200. Auch bei einer aktiven Sitzung gelangt der neue Eintrag nur mit passender Netzmaske und exakter Route aus der Routingtabelle in BGP.`),
    check('3.2.c',good(s)&&s.rows[seq+10]==='deny 0.0.0.0/0 le 32'&&+Object.keys(s.rows).at(-1)===seq+10,'Export ohne Managementnetz',`Nutze einen freien Platz vor Sequenz ${seq+10}. Eine pauschale Freigabe mit le 32 kann das Managementnetz exportieren. Die bestehende Sperre muss am Ende stehen.`,'constraint'),
    check('3.2.c',p.local&&p.sent&&p.session,'Lokalen Bestand und Export belegt','Eine Zahl in der letzten Spalte der Zusammenfassung bedeutet Established, selbst bei null empfangenen Präfixen. Die lokale Tabelle allein belegt den ausgehenden Filter nicht.','verification')],
   answer:`configure terminal\n${state.rows[6]?'':filter+' seq 5 permit '+prod+'/24\n'}${router}\n${wrong?' '+neighbor+'65200\n':''}${state.nets.includes(prod)?'':' '+network(prod)+'\n'}end`,
   verify:[['EDGE','show ip bgp summary'],['EDGE','show ip bgp'],['EDGE','show ip bgp neighbors '+peer+' advertised-routes']]
  }
 }
 const build=[pat,ospf,bgp]
 function start(id,seed,now=Date.now()){
  const {state}=build[id](seed)
  return {id,seed,state,mode:'exec',host:'EDGE',proof:{},history:[],start:now,changes:0,errors:0,incident:null}
 }
 function prompt(t){
  if(t.host!=='EDGE')return t.host+'#'
  const mode=t.mode.startsWith('if')?'if':({acl:'std-nacl',bgp:'router',ospf:'router'})[t.mode]
  return 'EDGE'+(t.mode==='exec'?'':'(config'+(mode?'-'+mode:'')+')')+'#'
 }
 function parse(t,c,model){
  const s=t.state
  if(t.host==='EDGE'){
   if(t.mode==='exec'&&/^(conf|configure) (t|term|terminal)$/.test(c)){t.mode='config';return ''}
   if(t.mode!=='exec'){
    if(c==='end'||c==='exit'){t.mode=c==='end'||t.mode==='config'?'exec':'config';return ''}
    const iface=c.match(/^interface gi0\/([012])$/)
    if(iface&&t.id!==2){t.mode='if'+iface[1];return ''}
    if(!c.startsWith('do ')){
     const result=model.change(s,c,t)
     if(result===true){
      t.proof={}
      if(s.hits)s.hits={}
      t.changes++
      t.incident=t.incident||model.incident(s)
      return ''
     }
     return result??bad
    }
    c=c.slice(3)
   }
   if(c===run)return model.config(s)
   if(c==='show ip interface brief'&&model.interfaces)return 'Interface   IP-Address   Status   Protocol\n'+model.interfaces.map(([name,ip])=>name+'   '+ip+'   up   up').join('\n')
  }
  return model.read(s,c,t.host,t.proof)??bad
 }
 function execute(t,input,now=Date.now()){
  if(now>=t.start+lifetime||t.done)return
  const model=build[t.id](t.seed)
  for(const raw of input.split(/\r?\n/)){
   let c=raw.toLowerCase().trim().replace(/\s+/g,' ')
   if(!c||c.startsWith('!'))continue
   c=c.replace(/^(do )?sh /,'$1show ').replace(/\bshow (run|running)\b(?!-)/,run)
    .replace(/^int /,'interface ').replace(/\b(?:gigabitethernet|gig|gi|g)\s*0\//g,'gi0/')
    .replace(/\bshow bgp ipv4 unicast\b/,'show ip bgp').replace(/\bshow ip ospf nei(ghbors)?$/,'show ip ospf neighbor')
   const line=prompt(t)+' '+raw.trim()
   const out=parse(t,c,model)
   if(out.startsWith('% ' )&&out!== '% Network not in table'&&out!=='% Neighbor is not established')t.errors++
   t.history.push(line+(out?'\n'+out:''))
   t.history=t.history.slice(-100)
  }
 }
 function grade(t,now=Date.now()){
  const model=build[t.id](t.seed), rows=model.grade(t.state,t.proof)
  const elapsed=Math.max(0,now-t.start)
  rows.push(check(rows[0].code,!t.incident,'Bestehende Dienste geschützt',t.incident||'Keine der überwachten Bedingungen wurde während der Änderung verletzt.','impact'))
  rows.push(check(rows[0].code,elapsed<lifetime,'Zeitfenster eingehalten',`${Math.floor(elapsed/60000)} min ${Math.floor(elapsed/1000)%60} s von 15 Minuten. Plane die letzten zwei Minuten für die Kontrolle ein.`,'time'))
  const topics=[...new Set(rows.map(r=>r.code))].map(code=>{
   const failed=rows.filter(r=>!r.ok&&r.code===code).at(-1)
   return {code,ok:!failed,cause:failed?.cause||''}
  })
  return {rows,topics,elapsed,ok:rows.every(r=>r.ok),cause:rows.filter(r=>!r.ok).at(-1)?.cause||''}
 }
 let timer
 const get=()=>JSON.parse(localStorage.getItem(key)||'null')
 const save=t=>localStorage.setItem(key,JSON.stringify(t))
 function menu(){
  clearInterval(timer)
  const pending=get(), events=Learn.read().filter(e=>e.src==='Intensivlab')
  const seen=new Set(events.map(e=>Number(e.id)))
  const todo=build.map((_,i)=>i).filter(i=>!seen.has(i))
  const ids=todo.length?todo:[0,1,2].filter(i=>i!==Number(events.at(-1)?.id))
  const entry=pending?'Fortsetzen':'Unbekannten Fall starten'
  show(`<section class="coachHero"><small>INTENSIVLABS · LOKALE SIMULATION</small><h1>15 Minuten für die Störung</h1>
   <p>Du arbeitest an der CLI. Die Uhr läuft auch bei einem Seitenwechsel weiter. Das Lernprofil zählt nur den ersten Versuch je Fall als neue Erfahrung.</p>
   <nav><button id="windowStart" class="primary">${pending?entry:todo.length?entry:'Neue Variante starten'}</button><button onclick="home()">Zum Lernprofil</button></nav></section>
   <section><h2>${seen.size} von 3 Fällen bearbeitet</h2><div class="grid">${build.map((f,i)=>{
    const attempts=events.filter(e=>+e.id===i)
    return `<article class="metric"><strong>${f(0).title.split(' ·')[0]}</strong><p>${attempts.length?(attempts.at(-1).ok?'Bestanden':'Wiederholen'):'Unbekannt'}</p><button data-window="${i}" ${pending?'disabled':''}>${attempts.length?'Variante üben':'Starten'}</button></article>`
   }).join('')}</div>
   <p>Das lokale Modell unterstützt die Befehle für den jeweiligen Auftrag. Moduswechsel, Filterreihenfolge und Zwischenschritte zählen. Für eine vollständige Geräteumgebung starte ENCOR-Intensiv.cmd.</p></section>`)
  const begin=i=>{
   const t=get()||start(i,Math.floor(Math.random()*1000000))
   save(t);open(t)
  }
  $('windowStart').onclick=()=>begin(ids[Math.floor(Math.random()*ids.length)])
  view.querySelectorAll('[data-window]').forEach(b=>b.onclick=()=>begin(Number(b.dataset.window)))
 }
 function open(t){
  const model=build[t.id](t.seed)
  show(`<section><nav><small>INCIDENT · ${model.title.toUpperCase()}</small><b id="windowTime"></b></nav>
   <h2 lang="en">${model.title}</h2><p lang="en">${model.task}</p>
   <pre style="overflow:auto;white-space:pre">${model.map}</pre></section>
   <section><nav id="windowHosts">${model.hosts.map(h=>`<button data-host="${h}">${h}</button>`).join('')}</nav>
   <pre aria-label="Console transcript" role="log" id="windowOutput" style="height:16em;overflow:auto;white-space:pre"></pre>
   <label id="windowPrompt" for="windowCommand"></label>
   <textarea rows="3" spellcheck="false" autocapitalize="off" autocomplete="off" id="windowCommand" style="display:block;width:100%;font:16px/1.5 monospace;padding:10px;margin:6px 0;border-radius:8px;resize:vertical"></textarea>
   <nav><button class="primary" id="windowRun">Ausführen ↵</button><small>Umschalt + Enter für mehrere Zeilen</small><button id="windowFinish">Abgeben</button></nav>
   <p>Lokale CLI mit begrenztem Befehlssatz. Prüfe den Zustand nach deiner letzten Änderung erneut. Protokoll und Zeit bleiben beim Neuladen erhalten.</p></section>`)
  const input=$('windowCommand'),out=$('windowOutput')
  function refresh(){
   out.textContent=t.history.join('\n')+'\n'+prompt(t)
   out.scrollTop=out.scrollHeight
   $('windowPrompt').textContent=prompt(t)
   view.querySelectorAll('[data-host]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.host===t.host)))
   input.focus({preventScroll:true})
  }
  function same(){
   const current=get()
   if(current?.start===t.start&&current.seed===t.seed)return true
   clearInterval(timer);menu();return false
  }
  function finish(){
   if(t.done||!same())return
   clearInterval(timer)
   t.done=true
   const {ok,topics,rows,cause,elapsed}=grade(t)
   Learn.log('Intensivlab',topics[0].code,t.id,ok,5,false,elapsed,Date.now(),cause,topics)
   localStorage.removeItem(key)
   const result=rows.map(r=>`<article class="metric"><strong class="${r.ok?'':'bad'}">${r.ok?'✓':'×'} ${r.label}</strong><p>${esc(r.why)}</p></article>`).join('')
   const verify=model.verify.map(([h,c])=>h+'# '+c).join('\n')
   show(`<section class="coachHero"><small>INTENSIVLAB · ${t.changes} ÄNDERUNGEN · ${t.errors} EINGABEFEHLER</small>
    <h1 id="windowVerdict">${ok?'Bestanden':'Offen'} · ${rows.filter(r=>r.ok).length}/${rows.length}</h1>
    <p>${ok?'Alle Bedingungen wurden erfüllt.':esc(causeBook[cause][1])}</p>
    <nav><button onclick="Intensive.menu()">Weitere Fälle</button><button onclick="home()">Lernprofil</button></nav></section>
    <section><h2>Deine Auswertung</h2><div class="grid">${result}</div><details><summary>Ein möglicher Lösungsweg ab dem Ausgangszustand</summary>
    <pre>${esc(model.answer)}</pre><pre>${esc(verify)}</pre></details><details><summary>Konsolenverlauf</summary><pre>${esc(t.history.join('\n'))}</pre></details></section>`)
  }
  function tick(){
   if(!$('windowTime')){clearInterval(timer);return false}
   const sec=Math.ceil((lifetime+t.start-Date.now())/1000)
   if(sec<=0){finish();return false}
   $('windowTime').textContent=Math.floor(sec/60)+':'+String(sec%60).padStart(2,'0')
   $('windowTime').className=sec<=120?'bad':''
   return true
  }
  function send(){
   if(!same()||!tick())return
   execute(t,input.value);input.value='';save(t);refresh()
  }
  $('windowRun').onclick=send
  input.onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send()}}
  view.querySelectorAll('[data-host]').forEach(b=>b.onclick=()=>{
   if(!same()||!tick())return
   t.host=b.dataset.host;save(t);refresh()
  })
  $('windowFinish').onclick=()=>{if(confirm('Fall jetzt verbindlich abgeben?'))finish()}
  refresh();clearInterval(timer);if(tick())timer=setInterval(tick,500)
 }
 return {menu,start,execute,grade,build}
})()
