window.Learn=(()=>{
 const key='encor.profile.1'
 const codes='3.2.b 3.2.b 3.2.c 3.2.d 3.1.b 3.1.c 3.3.c 3.3.a 3.3.b 5.2.a 5.1.b 3.3.d 2.2.a 2.2.b 2.3.a 2.3.b 1.4 4.3 4.6 6.1 1.1.a 5.4.a 3.1.a 2.2.b 3.2.a 3.2.c 3.2.a 3.2.b 3.2.d 3.2.b 3.1.c 3.3.d 4.1 3.2.b 4.4 6.6 3.1.a 4.1 4.6 1.3.a 1.2.a 6.5 5.4.c 3.3.b 2.2.a 3.3.c 1.3.b 4.1'.split(' ')
 const lab=n=>codes[Number(n)-1]
 // Mark repeats before the dashboard splits events by objective.
 function read(){
  try{
   const events=JSON.parse(localStorage.getItem(key))||[]
   const seen=new Set()
   for(const e of events.filter(e=>['Intensivlab','Blindlab','Lab Grader CML Blind'].includes(e.src)).sort((a,b)=>a.t-b.t)){
    const family=e.src==='Intensivlab'?'window/'+e.id:e.src==='Lab Grader CML Blind'?'cml/'+e.id:String(e.id).startsWith('wan:')?'wan':'campus'
    if(seen.has(family))e.repeat=true
    seen.add(family)
   }
   return events
  }catch{return []}
 }
 function topics(events){
  return events.flatMap(e=>e.topics?.length?e.topics.map(r=>({...e,code:r.code,ok:r.ok,cause:r.cause||'',overall:e.ok,topics:undefined})):e)
 }
 function log(src,code,id,ok,level=2,sure=false,ms=0,t=Date.now(),cause='',topics=[]){
  const data=read()
  if(src.startsWith('Lab Grader')&&Number(id)===37)code='3.2.c'
  const focus=topics.find(r=>!r.ok)||topics[0]
  if(focus)code=focus.code
  data.push({...(topics.length?{topics}:{}),src,code:String(code),id:String(id),ok:!!ok,level,sure:!!sure,ms,t,...(cause?{cause}:{})})
  try{localStorage.setItem(key,JSON.stringify(data.slice(-10000)))}catch{alert('Lernprofil konnte nicht gespeichert werden.')}
 }
 function assess(events,now=Date.now()){
  const groups=new Map()
  for(const e of topics(events)){
   if(!groups.has(e.code))groups.set(e.code,[])
   groups.get(e.code).push(e)
  }
  return [...groups].map(([code,list])=>{
   list.sort((a,b)=>a.t-b.t)
   const last=list.at(-1),recent=list.slice(-10)
   let risk=0,streak=0
   for(const x of recent){
    const age=Math.max(0,now-x.t)/86400000
    const weight=(1+.2*(x.level-1))*Math.pow(.5,age/21)
    const slow=x.ms>(x.src==='Intensivlab'?900000:['Blindlab','Lab Grader CML Blind'].includes(x.src)?1200000:x.level===5?240000:120000)
    risk=risk*.75+weight*(x.ok?(slow ? .5:0):x.sure?4:2)
    streak=x.ok?streak+1:0
   }
   const pace=last.ms>(last.src==='Intensivlab'?900000:['Blindlab','Lab Grader CML Blind'].includes(last.src)?1200000:120000) ? .6 : last.ms>0&&last.ms<30000&&last.ok ? 1.2 : 1
   const due=last.t+86400000*pace*[1,3,7,14,30][Math.min(streak,4)]
   const levels=[1,2,3,4,5].filter(l=>new Set(list.filter(x=>x.ok&&x.level===l).map(x=>typeof evidenceKey==='function'?evidenceKey(x):x.src+x.id)).size>=2)
   return {code,list,risk:risk+(due<=now?2:0),due,levels,streak}
  }).sort((a,b)=>b.risk-a.risk||a.due-b.due)
 }
 if(!location.pathname.endsWith('campus.html')&&location.pathname!='/'){
  window.addEventListener('DOMContentLoaded',()=>{
   const a=document.createElement('a');a.href='/';a.textContent='← Lernprofil';a.style.cssText='display:block;padding:8px;background:#10314a;color:#fff;text-align:center'
   document.body.prepend(a)
  })
 }
 return {read,log,lab,assess,topics}
})()