// node test_simulator.cjs – keine externen Abhängigkeiten
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const assert = require('node:assert/strict');
const source = fs.readFileSync(path.join(__dirname,'encor-pruefungssimulation.html'),'utf8')
  .split('<script>')[1].split('</script>')[0];
let now = 1700000000000;
const data = new Map();
function load(){
  const app = {innerHTML:'',querySelectorAll(){return []}};
  const element = {addEventListener(){},querySelectorAll(){return []}};
  const context = vm.createContext({
    window:{scrollTo(){},addEventListener(){}},
    document:{addEventListener(){},getElementById(id){
      return id==='app'?app:id==='file'?element:null;
    },querySelectorAll(){return []}},
    localStorage:{getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,v),removeItem:k=>data.delete(k)},
    Date:class extends Date{static now(){return now}},
    setInterval(){},clearInterval(){},confirm(){return true}
  });
  vm.runInContext(source,context);
  return expr=>vm.runInContext(expr,context);
}
let run=load();
assert.equal(run('topics.size'),303);
assert.equal(run('validate(BUILTIN).questions.length'),267);
assert.equal(run('validate(cases).questions.length'),36);
assert.ok(run('allItems().every(q=>topics.has(qid(q)) && paths[diagnosis(q)[1]])'));
for(const file of run('Object.values(paths)'))
  assert.ok(fs.existsSync(path.join(__dirname,'..','CML-Labs',file)),file);
assert.equal(run('courses.flatMap(r=>r[2].split(" ")).reduce((n,x)=>{const [a,b=a]=x.split("-").map(Number);return n+b-a+1},0)'),267);
for(const [index,lab] of [[19,'07'],[40,'15'],[83,'03'],[203,'10'],[227,'06'],[277,'14'],[278,'16'],[283,'05'],[290,'10']])
  assert.equal(run('diagnosis(allItems()['+index+'])[1]'),lab);

// Der zufällige Einstieg kann auch eine Zuordnungsaufgabe sein.
run("start('all');jump(S.qs.findIndex(q=>typ(q)==='match'));home()");
const seen=new Set();
for(let n=0;n<3;n++){
  run("start('exam')");
  assert.equal(run('S.left'),7200);
  assert.equal(run('S.qs.filter(q=>q.topic).length'),12);
  assert.equal(run('Object.keys(WEIGHT).map(d=>S.qs.filter(q=>q.d==d).length).join()'),'9,6,18,6,12,9');
  for(const id of run('S.qs.map(qid)')){
    assert.ok(!seen.has(id),id);
    seen.add(id);
  }
  run('jump(S.qs.findIndex(q=>q.topic));pick(S.qs[S.i].c[0]);stopRun()');
  const snapshot=data.get('encor_sim_running');
  now+=61000;
  run=load();
  run('resume()');
  assert.equal(run('S.left'),7139);
  assert.equal(run('JSON.stringify(S.ans)'),JSON.stringify(JSON.parse(snapshot).ans));
  assert.ok(run('ok(S.i)'));
  if(n===0){
    now+=7140000;
    run('tick();tick()');
    assert.equal(run("lsGet(KEY+'_hist').length"),1);
    assert.equal(run("lsGet(KEY+'_hist')[0].r"),1);
    assert.equal(run('weaknesses().reduce((n,b)=>n+b.open,0)'),59);
    run("home();start('wrong')");
    assert.equal(run("S.qs.length"),59);
    assert.equal(run("S.qs.filter(q=>q.topic).length"),11);
    run('home()');
  }else{
    run('S.qs.forEach((q,i)=>{S.touched[i]=true;S.ans[i]=q.c||q.o.map((_,j)=>j)});finish()');
    assert.equal(run("lsGet(KEY+'_hist').at(-1).r"),60);
  }
}
run("home();start('all');S.qs.slice(0,213).forEach((q,i)=>{S.touched[i]=true;S.ans[i]=q.c||q.o.map((_,j)=>j)});finish()");
assert.ok(run("app.innerHTML.includes('Unter der Orientierungsmarke')"));
run("home();start('exam');stopRun()");
now+=7200000;
run=load();
run('resume()');
assert.equal(run("lsGet(KEY+'_hist').at(-1).r"),0);
assert.equal(run('lsGet(runKey)'),null);
console.log('OK · 303 Aufgaben, 3 × 60 ohne Überschneidung, Timer, Wiederaufnahme, Bewertung, Themen und Lab-Pfade');
