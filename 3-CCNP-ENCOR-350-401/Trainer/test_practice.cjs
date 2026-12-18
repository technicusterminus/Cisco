const fs=require('node:fs')
const vm=require('node:vm')
const assert=require('node:assert/strict')
const box=vm.createContext({assert,console})
for(const name of ['skills','field','control','coach']){
 vm.runInContext(fs.readFileSync(__dirname+'/'+name+'.js','utf8'),box,{filename:name+'.js'})
}
vm.runInContext('('+testPractice.toString()+')()',box)
function testPractice(){
 const variants=new Set()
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
   run('device '+name,'conf t','int po1',n%2?'switchport trunk allowed vlan add '+s.vlan:'switchport trunk allowed vlan 99,'+s.vlan)
   if(name===(n%2?'SW1':'SW2'))run('int Gi0/'+s.branch,'channel-group 1 mode active')
  }
  run('device R1','configure terminal','interface GigabitEthernet0/0','no shut','ip ospf 10 area 0','router ospf 10','no passive-interface gi0/0','end')
  assert.equal(fieldGrade(s,100).cause,'verification')
  run('device PC','ping 192.0.2.80','device SW1','ping 10.99.0.2','show etherchannel summary')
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
 console.log('OK: 1024 incidents, 41 combinations, 500 controller sessions, evidence and scheduling')
}