const fs=require('node:fs')
const vm=require('node:vm')
const assert=require('node:assert/strict')
const box=vm.createContext({assert,console,window:{},location:{pathname:'/'}})
vm.runInContext(fs.readFileSync(__dirname+'/profile.js','utf8'),box)
for(const name of ['practicals','skills','field','control','coach']){
 vm.runInContext(fs.readFileSync(__dirname+'/'+name+'.js','utf8'),box,{filename:name+'.js'})
}
vm.runInContext('('+testPractice.toString()+')()',box)
function testPractice(){
 globalThis.destinations={'3.2.b':[]}
 const cause=(x,timeout=false)=>inferCause({pick:0,answer:1,...x},timeout)
 assert.equal(cause({opts:['OSPF','EIGRP']}),'mix')
 assert.equal(cause({multi:[1,2],selected:[1]}),'constraint')
 assert.equal(cause({ms:140000}),'time')
 assert.equal(cause({prompt:'show ip route'}),'evidence')
 assert.equal(cause({}),'knowledge')
 assert.equal(cause({steps:['show run','int Gi1'],attempts:[],errors:[[0,'int Gi1']]}),'order')
 const q={code:'3.2.b',opts:['OSPF','EIGRP'],pick:0,answer:1,sure:true}
 const exams=[{date:1,q:[q]}]
 const historyCoach=[]
 const queue=t=>coachQueue(historyCoach,exams,t)
 assert.equal(queue(2).length,2)
 q.coach='order'
 assert.equal(queue(2).length,1)
 const review=(t,ok)=>historyCoach.push({t,ok,src:'Coach',code:q.code,id:q.code+'/order'})
 review(2,false)
 assert.equal(queue(3)[0].due,600002)
 review(3,true)
 assert.equal(queue(4)[0].stage,0)
 let at=600002
 for(const delay of [1,3,7]){
  review(at,true)
  at+=delay*86400000
  assert.equal(queue(at)[0].due,at)
 }
 review(at,true)
 assert.equal(queue(at).length,0)
 globalThis.names=[]
 const variants=new Set()
 Object.assign(destinations,{'3.1.a':[],'3.1.b':[],'4.1':[]})
 const mixed=Array.from({length:1024},(_,i)=>fieldNew(Math.imul(i,2654435761)>>>0,0))
 const pair=mixed.find(s=>s.faults.slice().sort().join()==='access,ospf')
 for(const cmd of ['show vlan brief','conf t','int '+pair.clientPort,'switchport access vlan '+pair.vlan])fieldRun(pair,cmd)
 const topics=fieldTopics(pair,fieldGrade(pair,100))
 assert.deepEqual(topics.map(x=>[x.code,x.ok]),[['3.1.a',true],['3.2.b',false]])
 const event={src:'Blindlab',t:1,ok:false,topics}
 assert.deepEqual(coachQueue([event],[],10).map(r=>r.code),['3.2.b'])
 assert.deepEqual(coachWeakness([event],[],10).map(r=>r.code),['3.2.b'])
 assert.equal(window.Learn.assess([event],10).length,2)
 assert.ok(!examReadiness([],[{...event,ok:true,src:'Lab Grader CML Exam'}],10).at(-2).pass)
 assert.ok(examReadiness([],[{...event,ok:true,src:'Lab Grader CML Blind'}],10).at(-2).pass)
 assert.equal(new Set(mixed.filter(s=>fieldTopics(s,fieldGrade(s,100)).length>1).map(s=>s.faults.slice().sort().join())).size,30)
 const wanted='interface Gi0/2;switchport trunk allowed vlan add 318'
 for(const list of ['318,10,91,20','10,20,91,318'])assert.ok(cliMatch('int gi0/2;switchport trunk allowed vlan '+list,wanted))
 for(const list of ['318','10,20,318','10,20,91,318,319'])assert.ok(!cliMatch('int gi0/2;switchport trunk allowed vlan '+list,wanted))
 for(let mask=1;mask<=7;mask++)for(let primary=0;primary<2;primary++)for(let alt=0;alt<2;alt++){
  const s=wanNew((mask-1)*256+primary,0)
  const run=(...lines)=>lines.forEach(line=>assert.ok(!fieldRun(s,line).startsWith('%'),line))
  const probe='ping 192.0.2.80'
  const main='int gi0/'+primary,other='int gi0/'+(1-primary)
  const clean=JSON.stringify(s)
  run('show ip ospf interface','conf t','router ospf 10','no passive-interface gi0/'+(1-primary),main,'no shutdown')
  run(alt?other:main,alt?'ip ospf cost 180':primary?'no ip ospf cost':'ip ospf cost 5','end')
  assert.ok(wanState(s).preferred)
  assert.ok(!fieldGrade(s,100).ok)
  run('device PC',probe,'provider down')
  assert.ok(wanState(s).routes[1-primary]&&!wanState(s).preferred)
  run(probe,'provider up')
  assert.ok(!fieldGrade(s,100).ok)
  run(probe)
  assert.ok(fieldGrade(s,100).ok,JSON.stringify(s))
  assert.ok(!fieldGrade(s,1200000).ok)
  run('device EDGE','conf t',main,'ip ospf cost '+s.paths[1-primary].cost)
  assert.ok(!wanState(s).preferred&&!s.verified.length)
  run(other,'shutdown','provider down','provider up','no shut')
  assert.equal(fieldGrade(s,100).cause,'impact')
  const blind=JSON.parse(clean)
  for(const line of ['conf t',main,'ip ospf cost 55'])fieldRun(blind,line)
  assert.ok(blind.blind)
 }
 globalThis.operations={}
 globalThis.solved=()=>false
 const day=86400000,now=30*day,history=[]
 const stable=()=>examReadiness([],history,now).at(-1).pass
 for(let w=0;w<3;w++)for(let j=0;j<10;j++){
  const event={t:now-w*7*day-200,src:'Incident',id:w+'-'+j,level:4,ok:j>=3}
  history.push(event,...Array.from({length:6},()=>({...event,ok:true,t:event.t+1})))
 }
 assert.ok(!stable())
 history.forEach(e=>e.ok=true)
 assert.ok(stable())
 history.forEach(e=>e.id=e.id.slice(2))
 assert.ok(!stable())
 const repeated=['port','member','access','trunk','route','ospf'].map((id,t)=>({src:'Blindlab',id,t,level:5,ok:t>0}))
 assert.equal(evaluateSkill(repeated).transfer,0)
 globalThis.localStorage={getItem:()=>JSON.stringify([...repeated,{...repeated[1],id:'wan:metric'}])}
 const marked=window.Learn.read()
 const raw=[{src:'Lab Grader CML Blind',id:'23',t:2},{src:'Lab Grader CML Blind',id:'23',t:1},{src:'Lab Grader CML Blind',id:'24',t:3}]
 globalThis.localStorage={getItem:()=>JSON.stringify(raw)}
 assert.deepEqual(window.Learn.read().map(e=>!!e.repeat),[true,false,false])
 assert.equal(evaluateSkill(marked.slice(1,6)).transfer,0)
 assert.equal(evaluateSkill(marked.slice(6)).transfer,1)
 assert.equal(examReadiness([],repeated,now).find(g=>g.title.startsWith('Diagnose')).value,'0/1')
 for(let n=1;n<=1024;n++){
  const s=fieldNew(Math.imul(n,2654435761)>>>0,0)
  variants.add([...s.faults].sort().join())
  assert.ok(!fieldGrade(s,0).ok)
  assert.ok(!fieldState(s).app||!fieldState(s).capacity)
  function run(...cmds){
   for(const cmd of cmds){
    const res=fieldRun(s,cmd)
    assert.ok(!res.startsWith('%'),cmd+' '+res)
   }
  }
  run('device SW1','sh vlan brief','conf t','int '+s.clientPort,'switchport access vlan '+s.vlan)
  for(const name of ['SW1','SW2']){
   run('device '+name,'show running-config','conf t','int po1',n%2?'switchport trunk allowed vlan add '+s.vlan:'switchport trunk allowed vlan 99,'+s.vlan)
   if(name===(n%2?'SW1':'SW2'))run('int Gi0/'+s.branch,'channel-group 1 mode active')
  }
  run('device R1','show ip ospf interface gi0/0','configure terminal','interface GigabitEthernet0/0','no shut','ip ospf 10 area 0','router ospf 10','no passive-interface gi0/0','end')
  assert.equal(fieldGrade(s,100).cause,'verification')
  assert.deepEqual(fieldTopics(s,fieldGrade(s,100)).filter(x=>!x.ok).map(x=>x.code),['4.1'])
  run('device PC','ping 192.0.2.80','device SW1','ping 10.99.0.2','show etherchannel summary')
  run('conf t','int po1','switchport trunk allowed vlan add 99')
  assert.ok(fieldGrade(s,100).ok,JSON.stringify(s))
  assert.ok(!fieldGrade(s,1200000).ok)
  run('conf t','int po1','switchport trunk allowed vlan remove 99')
  assert.ok(!fieldState(s).mgmt)
  run('switchport trunk allowed vlan add 99','end','ping 10.99.0.2','show etherchannel summary','device PC','ping 192.0.2.80')
  assert.equal(fieldGrade(s,100).cause,'impact')
 }
 assert.equal(variants.size,41)
 for(let i=0;i<5;i++)for(let j=0;j<100;j++){
  const s=controlNew(i,Math.imul(j,2654435761)>>>0)
  const get=p=>controlRequest(s,'GET',p)
  const post=(p,v)=>controlRequest(s,'POST',p,JSON.stringify(v||{}))
  const patch=(v,t)=>controlRequest(s,'PATCH','/interface',JSON.stringify(v),t)
  assert.equal(controlRequest(s,'POST','/x','{').status,400)
  if(i===0){
   const id=get(get('/inventory').data.next).data.devices[0].id
   const payload={deviceId:id,template:'EDGE-'+s.n}
   assert.equal(post('/deploy',payload).status,202)
   assert.equal(post('/deploy',payload).status,409)
   assert.equal(get('/tasks').data.state,'running')
   get('/configuration');assert.ok(!s.verified)
   get('/tasks');get('/configuration')
  }
  if(i===1){
   const old=get('/interface').data.etag,v={mtu:s.target}
   assert.equal(patch(v,old).status,412)
   assert.equal(patch(v,old).status,412)
   assert.equal(patch(v,get('/interface').data.etag).status,204)
   get('/service')
  }
  if(i===2){
   const v={enabled:true,mtu:s.target}
   post('/candidate',v)
   assert.equal(post('/commit-confirmed').status,409)
   post('/validate');post('/commit-confirmed')
   for(let t=0;t<4;t++)get('/running')
   assert.equal(s.running.mtu,1400)
   assert.ok(s.expired&&!s.verified)
   post('/candidate',v);post('/validate');post('/commit-confirmed');get('/probe');post('/confirm');get('/running')
  }
  if(i===3){
   const color=Object.entries(get('/transports').data).find(([,v])=>v.loss<=1&&v.latency<=60)[0]
   post('/policy',{color,match:'EF',vpn:s.n});get('/probe')
   assert.ok(!s.verified);get('/counters')
  }
  if(i===4){
   const endpoint=s.n
   post('/coa',{endpoint});assert.equal(s.session,'quarantine')
   post('/remediate',{endpoint,patch:get('/posture').data.missing[0]})
   post('/coa',{endpoint});assert.equal(s.session,'quarantine')
   get('/posture');post('/coa',{endpoint});get('/session')
  }
  assert.ok(s.verified&&!s.breach,JSON.stringify(s))
 }
 globalThis.operations={'6.4':[]}
 const e=Array.from({length:6},(_,i)=>({src:'Workflow',code:'6.4',id:'W2-'+i,ok:true,level:4,ms:100,t:i}))
 const a=evaluateSkill(e)
 assert.deepEqual([a.n,a.transfer,a.practical],[1,1,1])
 e[0].ok=false
 assert.equal(evaluateSkill(e).transfer,0)
 const plan=makePlan('2028-03-01',45,['1.1.a','3.2.b'],new Date(2028,1,28))
 assert.equal(plan.length,3)
 assert.equal(plan[2].minutes,15)
 assert.equal(makePlan('',30,[]).length,0)
 console.log('OK: 28 WAN repairs, 1024 campus incidents, 41 combinations, 500 controller sessions, evidence and scheduling')
}