"""Run with Python, Playwright and Edge. Uses a temporary browser profile."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width":390,"height":844})
    page.set_default_timeout(3000)
    page.on("pageerror", lambda e: print("ERR", e))
    page.on("dialog", lambda dialog: dialog.accept())
    page.goto(Path(__file__).with_name("adaptive-exam.html").resolve().as_uri())
    print(page.evaluate("""()=>{
      function check(v){if(!v)throw Error('Invariant failed')}
      for(const b of bank){
        check(b.rows.length===4 && b.rows.every(r=>r.length===(b.task?5:3)))
        check(labs[b.lab])
        for(const f of patterns){
          const q={id:b.id,f,a:b.task?(f.length?f:[4]):[0,1,2,3]}
          check(correct(q))
          if(b.task){
            for(const alt of patterns)check(correct({...q,a:alt.length?alt:[4]})===(alt===f))
          }
        }
      }
      for(let r of [1,2,3]){
        for(let j=0;j<100;j++){
          let qs=make(false,r,[])
          check(qs.length===20*r)
          ;[3,2,6,2,4,3].forEach((n,d)=>check(qs.filter(x=>bank[x.id].d===d).length===n*r))
          for(let b of bank.filter(x=>x.task)){
            let f=qs.filter(x=>x.id===b.id).map(x=>String(x.f))
            check(f.length===new Set(f).size)
          }
        }
      }
      const fake=[{q:bank.filter(x=>x.task).slice(0,7).map(b=>({id:b.id,a:[1,2],f:[0,1],sure:true}))}]
      for(let n=0;n<100;n++){
        let focus=make(true,1,fake)
        check(focus.filter(x=>x.id<7).length>=6)
        check(focus.filter(x=>x.id<7).every(x=>String(x.f)!=='0,1'))
      }
      return bank.length
    }"""))
    page.click("button.main")
    for i in range(20):
        b = page.evaluate("bank[current().id]")
        assert page.evaluate("document.documentElement.scrollWidth<=390")
        if b["task"]:
            for idx in page.evaluate("current().f.length?current().f:[4]"):
                page.locator(".options button").nth(page.evaluate(f"idx=>[...current().order,4].indexOf(idx)",idx)).click()
        else:
            for j,row in enumerate(b["rows"]):
                tile = page.get_by_text(row[0],exact=True)
                tile.click()
                assert page.evaluate("current().a").count(None)==4-j
                tile.drag_to(page.locator(".target").nth(j))
        assert page.evaluate("correct(current())"),b["title"]
        if i==5:
            page.reload()
            assert page.evaluate("db.exam.i===5 && correct(current())")
        if i<19:
            page.get_by_text("Next →").click()
    page.get_by_text("Submit exam").click()
    assert "100%" in page.locator("h1").inner_text()
    page.click("button.main")
    page.get_by_text("Fokus ·").click()
    page.evaluate("db.exam.end=Date.now()-1;save()")
    page.reload()
    page.wait_for_function("db.exam===null")
    assert "ZEIT ABGELAUFEN" in page.locator("body").inner_text()
    assert page.evaluate("db.history.length===2 && db.exam===null")
    page.click("button.main")
    page.click("button.main")
    page.evaluate("go(db.exam.q.findIndex(x=>bank[x.id].task))")
    topic = page.evaluate("current().id")
    page.locator("input").check()
    for idx in page.evaluate("indices.filter(i=>!current().f.includes(i))"):
        page.locator(".options button").nth(page.evaluate(f"current().order.indexOf({idx})")).click()
    page.get_by_text("Submit exam").click()
    assert "Sicher, aber falsch 1" in page.locator("body").inner_text()
    page.click("button.main")
    assert page.locator("details").count()==1
    page.get_by_text("Fokus ·").click()
    assert page.evaluate(f"db.exam.q.filter(x=>x.id==={topic}).length")==3
    print("OK")
    browser.close()
