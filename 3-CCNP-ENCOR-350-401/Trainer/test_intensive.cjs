const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const lab=vm.runInNewContext(fs.readFileSync(__dirname+'/intensive.js','utf8')+'\nIntensive')
const cli=(t,c)=>lab.execute(t,c,2000)
function prove(t,model){
 for(const [h,c] of model.verify){t.host=h;cli(t,c)}
 t.host='EDGE'
}
for(let id=0;id<3;id++){
 for(let seed=0;seed<256;seed++){
  const m=lab.build[id](seed),t=lab.start(id,seed,1000)
  assert.equal(lab.grade(t,2000).ok,false)
  cli(t,'show run')
  assert.match(t.history.at(-1),/interface|router bgp/)
  prove(t,m)
  assert.equal(lab.grade(t,2000).ok,false)
  cli(t,m.answer)
  assert.equal(lab.grade(t,3000).cause,'verification','stale proof '+id+' '+seed)
  prove(t,m)
  assert.equal(t.errors,0,t.history.join('\n'))
  assert.equal(lab.grade(t,3000).ok,true,t.history.join('\n'))
  assert.equal(lab.grade(t,901000).cause,'time')
  const a=lab.start(id,seed,1000)
  const equivalent=m.answer.replace('configure terminal','conf t').replace('interface Gi','int GigabitEthernet')
    .replace(' area 0',' area 0.0.0.0').replace(' 5 permit',' 2 permit').replace('seq 5','seq 2')
  cli(a,equivalent);prove(a,m)
  assert.equal(lab.grade(a,3000).ok,true,a.history.join('\n'))
  const expired=lab.start(id,seed,1000)
  lab.execute(expired,m.answer,901000)
  assert.equal(expired.changes,0)
 }
}
function rejected(id,seed,commands,cause){
 const m=lab.build[id](seed),t=lab.start(id,seed,1000)
 cli(t,commands(m))
 prove(t,m)
 assert.equal(t.errors,0,t.history.join('\n'))
 const report=lab.grade(t,3000)
 assert.equal(report.ok,false,t.history.join('\n'))
 if(cause)assert.equal(report.cause,cause,t.history.join('\n'))
}
rejected(0,0,m=>m.answer.replace('5 permit','2 permit any\n no 2\n 5 permit'),'impact')
rejected(0,0,m=>m.answer.replace('10.10.4.0 0.0.0.127','host 10.10.4.17'),'constraint')
rejected(1,1,m=>m.answer+'\nconf t\nrouter ospf 11\npassive-interface gi0/0\nno passive-interface Gi0/0\nend','impact')
rejected(1,0,m=>m.answer.replace('ip ospf cost 60','ip ospf cost 110'))
rejected(2,1,m=>m.answer.replace('seq 5','seq 3 permit 0.0.0.0/0 le 32\nno ip prefix-list export seq 3\nip prefix-list export seq 5'),'impact')
rejected(2,0,m=>m.answer.replace('seq 5','seq 42'))
// Variation 2 permits the sample host but only half the required subnet.
rejected(0,2,m=>'conf t\ninterface Gi0/0\nip nat inside\nend','constraint')
rejected(1,3,m=>'show ip route ospf')
rejected(2,3,m=>'show ip bgp summary')
console.log('Intensivlabs OK · 768 Varianten, je zwei Eingabevarianten, veraltete Nachweise, Frist und Nebenwirkungen')
