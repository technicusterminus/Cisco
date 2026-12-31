"""Offline browser integration checks. No CML, no production profile."""
import sys
import os
import tempfile
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"Labs-Quelle"))
import encor_hub as hub

with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
    hub.JOURNAL=Path(temp)/"test.jsonl"
    os.environ["ENCOR_PROFILE"]="1"
    hub.record(34, False, "Grader")
    hub.Handler.log_message=lambda *args:None
    server=hub.ThreadingHTTPServer(("127.0.0.1",0),hub.Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base="http://127.0.0.1:"+str(server.server_port)
    browser=pw.chromium.launch(channel="msedge",headless=True)
    page=browser.new_page(viewport={"width":390,"height":844})
    page.set_default_timeout(4500)
    errors=[]
    page.on("pageerror", lambda e:(print(e),errors.append(e)))
    page.on("dialog",lambda d:d.accept())
    page.goto(base)
    page.wait_for_function('!!document.querySelector("#lab")')
    print(page.evaluate("[profile.length,Object.keys(cards).length,Object.values(cards).flat().length]"))
    assert page.evaluate("""()=>{
        if(profile[0].code!=='3.2.b'||Object.keys(cards).length!==47)return false
        if(!Object.keys(cards).every(c=>destinations[c]))return false
        if(chains.some(x=>x.length!==9)||visuals.some(x=>x.length!==8)||written.some(x=>x.length!==5))throw Error("invalid data")
        const bank=Array.from({length:6},(_,i)=>build(i)).flat()
        for (const code of Object.keys(cards)){
          const items=recallItems(code)
          const pool=bank.filter(x=>x.code===code)
          if(!hints[code]||!pool.length||pool.length+items.length<10||items.some(x=>x.mask===x.answer))throw Error(code)
          const e=Array.from({length:15},(_,i)=>({id:String(i),code,t:i*86400000,ms:1000,ok:true,level:i<2?5:2,src:i<3?'Incident':'Rechnen'}))
          if(!evaluateSkill(e).ready||evaluateSkill(e.slice(1)).ready||evaluateSkill(e.map(x=>({...x,t:1}))).ready)throw Error('skill '+code)
          if(evaluateSkill(e.map((x,i)=>i===2?{...x,src:'Rechnen'}:x)).ready)throw Error('transfer')
          if(evaluateSkill(e.map((x,i)=>({...x,ms:i%3?400000:200}))).ready)throw Error('slow median')
          if(evaluateSkill(e.map((x,i)=>({...x,t:Math.min(10,i)*86400000}))).ready)throw Error('retention')
          if(operations[code]&&evaluateSkill(e.map(x=>({...x,level:2}))).ready)throw Error('practice')
          if(evaluateSkill(e.map(x=>({...x,src:'Anki'}))).ready)throw Error('self')
        }
        if(dueCard('1.4',['X','Y'],[1]).card!=='Y')throw Error('due')
        if(!cliMatch('int vlan 20','interface Vlan20')||cliMatch('int gi3','interface Gi2'))throw Error('aliases')
        const sample={title:'JSON',key:'{"x":true,"y":1}'}
        if(!accepts({...sample,draft:'{"y":1,"x":true}'})||accepts({...sample,draft:'{"x":true,"y":"1"}'}))throw Error('JSON')
        for(const code in operations){
          for(const j of [0,1]){
           const op=operation(code,j,30)
           if(!operationOK({...op,draft:op.key})||operationOK({...op,draft:'invalid'}))throw Error(op.id)
          }
        }
        let prompts=new Set()
        for(let f=0;f<6;f++){
          const q=build(f)
          if(![9,6,18,6,12,9].every((n,i)=>q.filter(x=>x.code[0]==i+1).length===n))return false
          for(let x of q){
            if(!cards[x.code]||placed(x)||solved(x))throw Error(x.code)
            if(x.steps){
              if(x.inspect.length!==2||x.steps.length!==4||x.steps.some(s=>!s))throw Error('steps')
              if(!solved({...x,attempts:x.steps})||solved({...x,attempts:x.steps,miss:true}))throw Error('cli')
            }else if(x.key){
              if(!solved({...x,draft:x.key})||solved({...x,draft:'wrong'}))throw Error(x.key)
            }else if(new Set(x.opts).size!==(x.targets?4:x.multi?x.multi.length+2:3))throw Error(x.title)
            if(!detail(x,0).includes('localHint')||detail(x,0).includes('undefined'))throw Error('review '+x.id)
            if(x.pick==null&&!x.key&&!x.steps&&!x.targets&&guidance(x).length!==x.opts.length)throw Error('reasons')
            if(x.multi&&solved({...x,selected:[0,1]}))throw Error('partial')
            prompts.add(x.title+x.prompt+x.text)
          }
        }
        console.log(prompts.size)
        return prompts.size===360
    }""")
    print('unique',page.evaluate("new Set(Array.from({length:6},(_,i)=>build(i)).flat().map(x=>x.title+x.text+x.prompt)).size"))
    page.evaluate("study('3.2.b')")
    page.click("#flip")
    page.get_by_text('Gewusst').click()
    assert page.evaluate("Learn.read().length===2")
    for tool,script,src in [
        (0,"start(false);db.exam.q.forEach(x=>{if(bank[x.id].task)x.a=[4]});finish(true)","Adaptive"),
        (1,"start(cases.filter(x=>!x.drag));selected=[0];submit()","Campus"),
        (2,"start(false);choose(0)","Tickets"),
        (3,"begin();document.querySelectorAll('.options').forEach(x=>x.firstChild.click());document.getElementById('check').click()","Transfer"),
        (4,"next();check()","Rechnen"),
        (5,"start('exam');jump(S.qs.findIndex(q=>typ(q)==='choice'));S.ans[S.i]=S.qs[S.i].c;finish()","Simulation")]:
        url=page.evaluate("i=>tools[i]",tool)
        page.goto(base+"/Trainer/"+url)
        page.evaluate(script)
        assert page.evaluate("Learn.read().at(-1).src")==src,src
        page.goto(base)
        page.wait_for_selector("#lab",state="attached")
    assert page.evaluate("profile.length>=4")
    for f in range(6):
        page.evaluate("f=>launch(f)",f)
        assert page.evaluate("exam.q.filter(x=>x.targets).length===6")
        assert page.evaluate("exam.q.filter(x=>x.generated).length===32 && exam.q.every(x=>x.version===8)")
        before=page.evaluate("exam.q.map(x=>x.prompt)")
        page.reload()
        assert page.evaluate("exam.q.map(x=>x.prompt)")==before
        assert page.evaluate("timedForm(exam.form,[exam]).filter(x=>x.generated).every(x=>!exam.q.some(y=>x.prompt===y.prompt))")
        for index in page.evaluate("exam.q.map((x,i)=>x.targets?i:-1).filter(i=>i>=0)"):
            page.evaluate("i=>examScreen(i)",index)
            for j in range(3):
                tile=page.locator('#valuePool').get_by_text(page.evaluate("i=>exam.q[exam.i].opts[i]",j),exact=True)
                dest=page.locator(f'[data-slot="{j}"]')
                tile.click()
                dest.click()
                assert page.locator(".zone .chip").count()==j
                tile.drag_to(dest)
            assert page.evaluate('solved(exam.q[exam.i])')
        for index in page.evaluate("exam.q.map((x,i)=>x.steps||x.key?i:-1).filter(i=>i>=0)"):
            page.evaluate("i=>examScreen(i)",index)
            x=page.evaluate("exam.q[exam.i]")
            if "steps" in x:
                for cmd in x["steps"]:
                    page.fill("textarea",cmd.replace("show ","sh ").replace("interface ","int ").replace(";","\n"))
                    page.click("#execute")
            else:
                page.fill("textarea",x["key"])
            assert page.evaluate("solved(exam.q[exam.i])"),page.evaluate("exam.q[exam.i]")
        multi=page.evaluate("exam.q.map((x,i)=>x.multi?i:-1).filter(i=>i>=0)")
        assert len(multi)==4
        for idx in multi:
            page.evaluate("idx=>examScreen(idx)",idx)
            page.click('button[onclick="pick(1)"]')
            assert not page.evaluate("solved(exam.q[exam.i])")
            page.click('button[onclick="pick(1)"]')
            for k in page.evaluate("exam.q[exam.i].multi"):
                page.click(f'button[onclick="pick({k})"]')
            assert page.evaluate("solved(exam.q[exam.i])")
        page.evaluate("exam.q.forEach(x=>{if(!x.multi&&!x.targets&&!x.key&&!x.steps)x.pick=x.answer});persist()")
        if f==0:
            page.reload()
            assert page.evaluate("points(exam)===60")
        page.evaluate("submitFinal()")
        assert page.locator('h1').inner_text()=='60 / 60'
    page.evaluate("home()")
    page.wait_for_selector('#lab',state='attached')
    page.evaluate("""async()=>{
        let row
        const save=downloadJSON
        downloadJSON=(name,data)=>row=data
        exportResults()
        downloadJSON=save
        if(row.attempts.length!==6)throw Error('export')
        const file=obj=>new File([JSON.stringify(obj)],'data.json')
        await importPilot([file(row),file(row),file({...row,id:'second'})])
        if(document.querySelectorAll('#pilot tr').length!==361||!$('pilot').textContent.includes('2 verschiedene'))throw Error('pilot rows '+document.querySelectorAll('#pilot tr').length)
        const synthetic=Array.from({length:40},(_,j)=>({version:8,id:String(j),attempts:[row.attempts[0].map(([id,ok,ms,opts,...seed])=>j%2?[id,0,null,[],...seed]:[id,ok,ms,opts,...seed])]}))
        const data=summarize(synthetic)
        if(!data.items.every(t=>t.p===0.5&&t.r===1&&t.omitted===20&&t.flag==='Mittel'))throw Error('correlation')
        let rejects=0
        for(const bad of [{...row,version:2},{...row,attempts:[row.attempts[0].slice(1)]},{...row,attempts:[row.attempts[0],row.attempts[0]]}]){
         try{summarize([bad])}catch{rejects++}
        }
        if(rejects!==3)throw Error('pilot validation')
        recall('2.3.b')
    }""")
    page.fill('#term','wrong')
    page.click('#recall button')
    assert page.evaluate("Learn.read().at(-1).src==='Lückentext'&&!Learn.read().at(-1).ok")
    page.evaluate("""()=>{
        if(!cliMatch('restconf;ip http secure-server','ip http secure-server;restconf'))throw Error('order')
        if(cliMatch('int Gi1;ip access-group web in','int Gi1;ip access-group WEB in'))throw Error('name')
        if(!cliMatch('show bgp ipv4 unicast summary','show ip bgp summary'))throw Error('BGP')
        if(dossiers.length!==30)throw Error('count')
        caseLibrary()
        for(let i=0;i<30;i++){
          caseStart(i)
          for(let j=0;j<3;j++){
            const x=activeCase.items[j]
            if(x.reasons.length!==3||new Set(x.opts).size!==3)throw Error(i)
            document.querySelector('button[onclick="caseAnswer(0)"]').click()
          }
          if(!document.querySelector('h1').textContent.includes('3 / 3'))throw Error(i)
        }
        if(Learn.read().filter(e=>e.src==='Exhibit').length!==90)throw Error('log')
    }""")
    page.evaluate("""()=>{
        if(summarize([{version:3,id:'legacy',attempts:[build(0).map(observation)]}]).items.length!==60)throw Error('classic')
        for(const code in operations)for(const j of [0,1]){
          practice(code,j)
          $('solution').value='invalid'
          $('gradeOp').click()
          if(!$('solution').disabled)throw Error(code)
        }
        for(let i=0;i<incidents.length;i++){
          incident(i)
          document.querySelector('button[data-index="0"]').click()
          if(!Learn.read().at(-1).ok)throw Error(i)
        }
    }""")
    page.evaluate("home()")
    page.wait_for_selector('#lab',state='attached')
    page.click('a[href="#goals"]')
    assert page.locator('.goalRow:visible').count()==47
    page.select_option('#domainFilter','1')
    assert page.locator('.goalRow:visible').count()==7
    page.select_option('#stateFilter','live')
    assert not page.locator('.goalRow:visible').count()
    page.evaluate("""()=>{
      const e={code:'3.2.b',level:4,t:1,id:'34',ok:true}
      for(const src of ['Lab Grader a','Lab Grader b','Lab Grader','Selbstauskunft','Abnahme','Fallkonsole']){
        if(evaluateSkill([{...e,src}]).live)throw Error(src)
      }
      const live={...e,src:'Lab Grader CML Exam'}
      if(!evaluateSkill([live]).live||evaluateSkill([live,{...live,ok:false,t:2}]).live)throw Error('CML evidence')
      const k=Array.from({length:8},(_,id)=>({...e,id,level:2,src:'Exam A'}))
      if(!evaluateSkill(k).theory||evaluateSkill(k).ready||evaluateSkill(k.slice(1)).theory)throw Error('knowledge')
      const old=build(0).map(x=>{
        const code=exhibitSlots[0][+x.id.slice(2)]
        return observation(code?{...variant(code,123),id:x.id}:x)
      })
      if(summarize([{version:4,id:'old',attempts:[old]}]).items.length!==60)throw Error('v4')
    }""")
    page.click('button[onclick="pairMenu()"]')
    for i in range(22):
        page.click(f'button[onclick="openPair({i})"]')
        if 6<=i<=9:
            assert page.locator("figure svg rect").count()==10
        page.check('input[name=part0][value="0"]')
        page.check('input[name=part1][value="0"]')
        assert page.is_disabled('#gradePair')
        page.check('input[name=part0][value="1"]')
        assert page.is_disabled('input[name=part0][value="2"]')
        page.click('#gradePair')
        assert page.evaluate("Learn.read().at(-1).ok && Learn.read().at(-1).src==='Kombifall'")
        page.click('button[onclick="pairMenu()"]')
    page.evaluate("openPair(0)")
    for name,k in [('part0',1),('part0',2),('part1',0)]:
        page.check(f'input[name={name}][value="{k}"]')
    page.click('#gradePair')
    assert not page.evaluate("Learn.read().at(-1).ok")
    count=page.evaluate('Learn.read().length')
    page.evaluate('editorial()')
    assert page.locator('#reviewId option').count()==745
    page.select_option('#reviewId','A-51')
    page.click('#inspect')
    page.locator('#valuePool .chip').first.click()
    page.click('#compare')
    assert page.locator('#finding').count()==0
    for j in range(3):
        page.locator('#valuePool .chip').first.drag_to(page.locator(f'[data-slot="{j}"]'))
    page.click('#compare')
    page.fill('#finding','Test')
    page.click('#reviseKey')
    page.select_option('#reviewId','X30-3')
    page.click('#inspect')
    page.fill('#verdict','Test')
    page.click('#compare')
    page.fill('#finding','Test')
    page.click('#acceptKey')
    assert page.evaluate('Learn.read().length')==count
    assert page.evaluate("Object.keys(JSON.parse(localStorage.getItem(reviewKey))).length===2")
    page.evaluate("""()=>{
      const notes=JSON.parse(localStorage.getItem(reviewKey))
      const a={version:8,reviewer:'one',notes},b=structuredClone(a)
      b.reviewer='two'
      b.notes['A-51'].status='accepted'
      const data=reconcileReviews([{id:'A-51'},{id:'X30-3'}],[a,a,b])
      const rel=agreement(data)
      if(rel.n!==2||rel.p!==.5||rel.kappa!==0)throw Error('agreement')
      if(data.profiles!==2||data.rows[0].state!=='Widerspruch'||data.rows[1].state!=='Zweifach bestätigt')throw Error('review')
      for(const code of Object.keys(cards)){
        const fresh=Array.from({length:6},(_,i)=>build(i)).flat().filter(x=>x.code===code).map(x=>({id:x.id,src:'Exam '+x.id[0],level:x.steps?5:x.key?4:2}))
        dossiers.forEach(([c,t,v,rows],i)=>{if(c===code)rows.forEach((_,j)=>fresh.push({id:'X'+i+'-'+j,src:'Exhibit',level:3}))})
        incidents.forEach(([c],i)=>{if(c===code)fresh.push({id:'I'+(i+1),src:'Incident',level:3})})
        if(operations[code])operations[code].forEach((_,j)=>fresh.push({id:String(j),src:'Praxis',level:4}))
        recallItems(code).forEach((_,j)=>fresh.push({id:String(j),src:'Lückentext',level:2}))
        const evidence=fresh.map((e,i)=>({...e,t:i*86400000,ms:10000,code,ok:true}))
        const assessed=evaluateSkill(evidence)
        if(!assessed.ready)throw Error(code+' '+assessed.open)
      }
      launch(1,false)
      if(exam.q.some(x=>x.version!==3))throw Error('classic mode')
      submitFinal()
    }""")
    page.evaluate("launch(0);exam.end=1;clock()")
    assert page.evaluate('archive.at(-1).timeout')
    for i in range(6):
        page.evaluate("i=>diagram(i)",i)
        assert page.evaluate("document.documentElement.scrollWidth<=390")
        for k,name in enumerate(page.evaluate('i=>maps[i].slice(3,6)',i)):
            tile=page.get_by_text(name,exact=True)
            dest=page.locator(".zone").nth(k)
            tile.click()
            dest.click()
            assert page.locator('.zone .chip').count()==k
            tile.drag_to(dest)
        page.click("#grade")
        assert page.evaluate('Learn.read().at(-1).ok')
        page.evaluate("i=>cli(i)",i)
        for cmd in page.evaluate("i=>[4,6,7,9].map(k=>scenarios[i][k])",i):
            page.fill("#cmd",cmd)
            page.click("#run")
        assert page.evaluate('Learn.read().at(-1).ok && Learn.read().at(-1).src==="CLI"')
    for path in page.evaluate("tools"):
        page.goto(base+"/Trainer/"+path)
        assert page.evaluate("typeof Learn")=="object",path
    page.evaluate("start('dd')")
    assert page.evaluate("S.qs.length")==24
    page.set_viewport_size({"width":1280,"height":1350})
    for i in range(24):
        page.evaluate("i=>jump(i)",i)
        if page.evaluate("typ(S.qs[S.i])==='match'"):
            tile=page.locator("#pool .chip").first
            dest=page.locator(".zone").first
            slot=int(dest.get_attribute("data-l"))
            value=int(tile.get_attribute("data-p"))
            tile.click()
            dest.click()
            assert page.evaluate("i=>S.ans[S.i][i]",slot) is None
            tile.drag_to(dest)
            assert page.evaluate("i=>S.ans[S.i][i]",slot)==value
        else:
            assert page.locator("#ord button").count()==0
            page.locator("#ord li").first.drag_to(page.locator("#ord li").nth(1))
            assert page.evaluate("S.touched[S.i]")
    page.goto(base+"/Trainer/encor-rechentrainer.html")
    calc=Path(__file__).with_name("test_rechentrainer.js").read_text(encoding="utf8")
    body=calc.split("const r = await p.evaluate(() => {")[1].split("\n  });")[0]
    result=page.evaluate("()=>{"+body+"}")
    assert result["hexOk"] and not result["nbad"] and min(result["seen"].values())==3000
    print(result["seen"])
    page.goto(base)
    page.wait_for_selector('#lab',state='attached')
    assert page.evaluate("""()=>{
      const pool=reviewPool()
      const issues=editorChecks(pool).filter(r=>r.fatal.length)
      if(issues.length)throw Error(JSON.stringify(issues.slice(0,3)))
      const stems=new Set(pool.map(x=>x.prompt))
      for(const i of [6,7]){
        const bank=reserveForm(i)
        if(editorChecks(bank).some(e=>e.notes.length))throw Error("holdout review")
        if(bank.length!==60||names.map((_,j)=>bank.filter(x=>x.code[0]==j+1).length).join()!=='9,6,18,6,12,9')throw Error('weights')
        if(bank.filter(x=>x.steps).length!==5||bank.filter(x=>x.key).length!==4||bank.filter(x=>x.targets).length!==6||bank.filter(x=>x.multi).length!==4)throw Error('format')
        for(const x of bank){
          if(stems.has(x.prompt)||!x.why||solved(x))throw Error(x.id)
          stems.add(x.prompt)
        }
      }
      if(Object.keys(advanced).length!==14||new Set(examSlots.flatMap(Object.values)).size!==47)throw Error('families')
      const old=build(1).map(x=>{
        const code=currentSlots[1][+x.id.slice(2)]
        return observation(code?{...generate(code,123),id:x.id,generated:true}:x)
      })
      return summarize([{version:5,id:'old',attempts:[old]}]).items.length===60
    }""")
    for form in [6,7]:
        page.evaluate("i=>launch(i)",form)
        page.reload()
        assert page.evaluate("exam.form")==form
        for i in page.evaluate("exam.q.map((x,i)=>x.steps?i:-1).filter(i=>i>=0)"):
            page.evaluate("i=>examScreen(i)",i)
            for cmd in page.evaluate("exam.q[exam.i].steps"):
                page.fill("textarea",cmd.replace(";","\n"))
                page.click("#execute")
            assert page.evaluate("solved(exam.q[exam.i])")
        for i in page.evaluate("exam.q.map((x,i)=>x.targets?i:-1).filter(i=>i>=0)"):
            page.evaluate("i=>examScreen(i)",i)
            for j in range(3):
                tile=page.locator('#valuePool').get_by_text(page.evaluate("j=>exam.q[exam.i].opts[j]",j),exact=True)
                zone=page.locator(f'[data-slot="{j}"]')
                tile.click()
                zone.click()
                assert page.locator(".zone .chip").count()==j
                tile.drag_to(zone)
            assert page.evaluate('solved(exam.q[exam.i])')
        page.evaluate("""()=>{
          for(const x of exam.q){
            if(x.multi)x.selected=x.multi.slice()
            else if(x.key)x.draft=x.key.replaceAll(';','\\n')
            else if(!x.targets)x.pick=0
          }
          if(points(exam)!==60)throw Error('holdout scoring')
          submitFinal()
        }""")
        assert page.locator('h1').inner_text()=='60 / 60'
        page.evaluate("i=>launch(i)",form)
        assert page.evaluate("exam===null")
    page.evaluate("""async()=>{
      await home()
      let row
      const save=downloadJSON
      downloadJSON=(n,r)=>row=r
      exportCohort()
      downloadJSON=save
      if(row.attempts.length!==1||row.attempts[0][0][0][0]!=='G')throw Error('holdout order')
      const rows=Array.from({length:32},(_,i)=>({...row,id:String(i),outcome:i%2?'pass':'fail',attempts:i%2?row.attempts:[row.attempts[0].map(([id])=>[id,0,null,[]])]}))
      const data=cohortStats([...rows,rows[0]])
      if(data.forms[0].practical!==.5||data.forms[0].responses!==32||data.profiles!==32||data.forms[0].mean!==30||Math.abs(data.forms[0].alpha-1)>1e-8||data.forms[0].bands[2].passed!==16)throw Error('calibration')
      let rejected=false
      try{cohortStats([rows[0],{...rows[0],outcome:'pass'}])}catch{rejected=true}
      if(!rejected)throw Error('conflict')
      await readCohort(rows.map(r=>new File([JSON.stringify(r)],'test.json')))
      if(!$('stats7')||!$('cohort').textContent.includes('Keine belastbare'))throw Error('cohort panel')
      const mock=['G','H'].flatMap(form=>Array.from({length:60},(_,i)=>({form,score:i<30?38:55,outcome:(i<30?'fail':'pass')})))
      const v=validateReserves(mock)
      if(v.some(g=>g.used!==60||g.brier!==0||g.baseline!==.25||g.threshold.tn!==30))throw Error('validation')
      if(validateReserves(mock.slice(0,59))[0].brier!==null)throw Error('small sample')
      const reversed=mock.map(r=>r.form==='G'?r:{...r,outcome:r.outcome==='pass'?'fail':'pass'})
      if(validateReserves(reversed).some(g=>g.brier!==1))throw Error('leakage')
    }""")
    page.evaluate("""async()=>{
      await home()
      const v=generateExam('6.2',31)
      if(accepts({...v,draft:v.key.replace('false','"false"')})||!accepts({...v,draft:v.key}))throw Error('json types')
      if(lengthAudit().some(r=>r.flag))throw Error('length bias')
      const legacy=reserveForm(6,7).map(observation)
      if(summarize([{version:7,id:'old',attempts:[legacy]}]).items.length!==60)throw Error('legacy')
      const old=build(0).map(x=>{
        const code=liveSlots[0][+x.id.slice(2)]
        return observation(code?{...generateCurrent(code,92),id:x.id,generated:true}:x)
      })
      if(summarize([{version:6,id:'old',attempts:[old]}]).items.length!==60)throw Error('v6')
      for(let i=0;i<pathways.length;i++)for(let m=0;m<6;m++){
        const seed=193+(m<<8)+((m%3)<<11),w=workflow(i,seed)
        openWorkflow(i,seed)
        if(w.graph&&!view.querySelector('svg'))throw Error('topology')
        for(const q of w.stages){
          if(!$('workNext').disabled)throw Error('empty response')
          if(q.key){
           $('workValue').value=q.key
           $('workValue').dispatchEvent(new Event('input'))
          }else view.querySelector('input[value="0"]').click()
          $('workNext').click()
        }
        const e=Learn.read().at(-1)
        if(!e.ok||e.id!==w.id||e.src!=='Workflow')throw Error(w.title)
      }
      openWorkflow(3,127)
      for(let i=0;i<3;i++){view.querySelector('input[value="1"]').click();$('workNext').click()}
      if(Learn.read().at(-1).ok)throw Error('wrong workflow')
    }""")
    page.evaluate('home()')
    page.wait_for_selector('#planDate',state="attached")
    assert page.evaluate("[...document.querySelectorAll('.coachHero button,.plan button')].every(b=>getComputedStyle(b).color!==getComputedStyle(b).backgroundColor)")
    page.click('#agenda summary')
    page.fill('#planDate',page.evaluate("dayStamp(new Date(Date.now()+12*86400000))"))
    page.select_option('#planBudget','30')
    page.click('button[onclick="savePlan()"]')
    page.wait_for_function("document.querySelector('#agenda')?.open&&document.querySelector('#agenda').textContent.includes('30 min')")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.click('button[onclick="fieldStart()"]')
    assert not any(p in page.locator('section').first.inner_text() for p in ['OSPF','LACP','show ','ping '])
    page.click('[data-node="WAN"]')
    page.fill('#command','show run')
    page.press('#command','Enter')
    assert 'area 0' in page.locator('#terminal').inner_text()
    page.click('[data-node="SW1"]')
    page.fill('#command','show etherchannel summary')
    page.press('#command','Enter')
    assert 'LACP' in page.locator('#terminal').inner_text()
    stamp=page.evaluate('fieldSession.start')
    page.reload()
    page.click('button[onclick="fieldStart()"]')
    assert page.evaluate('fieldSession.start')==stamp
    page.click('#fieldSubmit')
    assert page.evaluate("Learn.read().at(-1).src==='Blindlab'&&!Learn.read().at(-1).ok")
    page.evaluate("home()")
    page.click('#wanStart')
    assert 'FIRST ATTEMPT' in page.locator('body').inner_text()
    assert 'OSPF' not in page.locator('body').inner_text()
    page.fill('#command','show ip route')
    page.press('#command','Enter')
    assert '192.0.2' in page.locator('#terminal').inner_text() or 'No route' in page.locator('#terminal').inner_text()
    primary=page.evaluate('fieldSession.primary')
    for cmd in ['show run','conf t',f'int Gi0/{primary}','no shutdown','no ip ospf cost','router ospf 10',f'no passive-interface Gi0/{1-primary}','end','device PC','ping 192.0.2.80','provider down','ping 192.0.2.80','provider up','ping 192.0.2.80']:
        page.fill('#command',cmd)
        page.press('#command','Enter')
    page.click('#fieldSubmit')
    assert page.evaluate("Learn.read().at(-1).ok")
    page.get_by_text('Neuer Fall',exact=True).click()
    assert 'PRACTICE' in page.locator('body').inner_text()
    page.click('#fieldSubmit')
    page.evaluate("openControl(1,11)")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.select_option('#method','PATCH')
    page.fill('#etag','2')
    page.fill('#payload','{"mtu":1471}')
    page.click('#request')
    assert '412' in page.locator('#response').inner_text()
    page.fill('#etag','3')
    page.click('#request')
    assert '204' in page.locator('#response').inner_text()
    page.select_option('#method','GET')
    page.select_option('#endpoint','/service')
    page.click('#request')
    page.click('#finishControl')
    assert page.evaluate("Learn.read().at(-1).src==='Controller'&&Learn.read().at(-1).ok")
    page.evaluate("""async()=>{
      await home()
      for(const code of Object.keys(cards)){
        coachDrill(code)
        if(!$('trySubmit'))throw Error(code)
      }
      coachDrill('6.2')
      $('tryText').value='wrong'
      $('trySubmit').click()
      if(Learn.read().at(-1).cause!=='syntax')throw Error('cause')
      coachDetails()
      if(!view.textContent.includes('Syntax'))throw Error('coach')
      if(!view.querySelector('.followup'))throw Error('followup')
      coachDrill('6.2','confidence')
      $('certainty').value='high'
      $('tryText').value='wrong'
      $('trySubmit').click()
      if(Learn.read().at(-1).src!=='Coach'||!view.textContent.includes('Sicher falsch'))throw Error('confidence')
      const i=archive.findIndex(e=>e.timeout)
      correctCause(i,0,'constraint')
      if(!view.textContent.includes('Bedingung übersehen'))throw Error('override')
    }""")
    page.evaluate("coachDrill('3.1.a','order')")
    assert page.locator('#sequenceSubmit').is_disabled()
    for j in range(4):
        page.locator('#commands [data-cmd]').first.drag_to(page.locator(f'[data-position="{j}"]'))
    page.click('#sequenceSubmit')
    assert page.evaluate("Learn.read().at(-1).id==='3.1.a/order'")
    hub.record(23,False,"Grader CML Blind","evidence",{"ms":80000,"topics":[
        {"code":"3.1.a","ok":True},{"code":"3.2.b","ok":False,"cause":"evidence"}]})
    page.evaluate("home()")
    assert page.evaluate("incidentPool.length===34")
    page.click('#deskCml')
    assert '1 / 34' in page.locator('h1').inner_text()
    assert '3.1.a · Ziel erreicht' in page.locator('body').inner_text()
    page.click('#syncCml')
    page.wait_for_selector('#syncCml')
    assert page.evaluate("Learn.read().filter(e=>e.src==='Lab Grader CML Blind').length===1")
    assert page.evaluate("Learn.read().find(e=>e.src==='Lab Grader CML Blind').code==='3.2.b'")
    page.evaluate("home()")
    page.click('button[onclick="depthMenu()"]')
    assert page.locator('[data-depth]').count()==7
    page.click('[data-depth="2.3.b"]')
    for _ in range(3):
        page.click('input[name=choice][value="0"]')
        page.click('#depthSubmit')
        page.click('#depthNext')
    page.locator('#valuePool .chip').first.click()
    page.locator('[data-slot="0"]').click()
    assert page.locator('#depthSubmit').is_disabled()
    for j in range(3):
        answer=page.evaluate('i=>depthItems("2.3.b")[3].opts[i]',j)
        page.locator('#valuePool .chip').filter(has_text=answer).drag_to(page.locator(f'[data-slot="{j}"]'))
    page.click('#depthSubmit')
    page.click('#depthNext')
    assert page.locator('h1').inner_text()=='4 / 4 richtig'
    assert page.evaluate("depthProgress().find(t=>t.code==='2.3.b').right===4")
    assert page.evaluate("""()=>{
        const n=Array.from({length:6},(_,i)=>build(i)).flat()
        const thin=Object.keys(cards).filter(c=>n.filter(x=>x.code===c).length<6)
        if(thin.some(c=>!depthSets[c]))throw Error('Coverage gap')
        for(const c of Object.keys(depthSets)){
          const q=depthItems(c)
          if(q.length!==4||!q[3].targets)throw Error(c)
          for(const x of q){
            if(!x.why||!x.prompt||new Set(x.opts).size!==x.opts.length||placed(x))throw Error(c)
            if(x.targets)x.a=[0,1,2]
            else x.pick=0
            if(!solved(x))throw Error('key '+c)
          }
        }
        return true
    }""")
    # Each window is solved through the same terminal the learner uses.
    for i in range(3):
        page.goto(base+"/")
        page.click('#intensiveMenu')
        page.click(f'[data-window="{i}"]')
        page.fill('#windowCommand','show run')
        page.press('#windowCommand','Enter')
        assert "show run" in page.inner_text('#windowOutput')
        if i==0:
            page.reload()
            page.click('#intensiveMenu')
            page.click('#windowStart')
            assert 'show run' in page.inner_text('#windowOutput')
        case=page.evaluate("""()=>{
          const t=JSON.parse(localStorage.getItem('encor.window.v1'))
          const m=Intensive.build[t.id](t.seed)
          return [m.answer,m.verify]
        }""")
        page.fill('#windowCommand',case[0])
        page.click('#windowRun')
        for host,cmd in case[1]:
            page.click(f'[data-host="{host}"]')
            page.fill('#windowCommand',cmd)
            page.press('#windowCommand','Enter')
        page.click('#windowFinish')
        assert 'Bestanden' in page.inner_text('#windowVerdict'),page.inner_text('body')
        assert page.evaluate("Learn.read().at(-1).src==='Intensivlab' && Learn.read().at(-1).ok")
    page.goto(base)
    page.click('#intensiveMenu')
    page.click('[data-window="0"]')
    page.fill('#windowCommand','<b id="markup">show run</b>')
    page.press('#windowCommand','Enter')
    assert not page.locator('#markup').count()
    page.click('#windowFinish')
    assert 'Offen' in page.inner_text('#windowVerdict')
    assert page.evaluate("Learn.read().at(-1).repeat && !Learn.read().at(-1).ok")
    page.goto(base)
    page.click('#intensiveMenu')
    page.click('[data-window="1"]')
    page.evaluate("""()=>{
        const t=JSON.parse(localStorage.getItem('encor.window.v1'))
        t.start-=910000
        localStorage.setItem('encor.window.v1',JSON.stringify(t))
    }""")
    page.reload()
    page.click('#intensiveMenu')
    page.click('#windowStart')
    assert 'Offen' in page.inner_text('#windowVerdict')
    assert page.evaluate("Learn.read().at(-1).cause==='time'")
    print('3 timed CLI labs, client changes, restoration and scoring passed')
    assert not errors
    print('Coach, 28 depth tasks, cross-validation, CML results, schedule, CLI persistence and API browser checks passed')
    print("OK · 192 generated slots, 22 paired incidents, 120 holdouts, 38 practicals, 20 incidents, 360 items + 90 exhibit questions, 24 multi, pilot analytics, 42 diagrams, 36 CLI cases, 24 written tasks, 47 goals, profile, Anki, timer, recovery and tools")
    browser.close()
    server.shutdown()