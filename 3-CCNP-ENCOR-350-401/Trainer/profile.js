window.Learn=(()=>{
 const key='encor.profile.1'
 const codes='3.2.b 3.2.b 3.2.c 3.2.d 3.1.b 3.1.c 3.3.c 3.3.a 3.3.b 5.2.a 5.1.b 3.3.d 2.2.a 2.2.b 2.3.a 2.3.b 1.4 4.3 4.6 6.1 1.1.a 5.4.a 3.1.a 2.2.b 3.2.a 3.2.c 3.2.a 3.2.b 3.2.d 3.2.b 3.1.c 3.3.d 4.1 3.2.b 4.4 6.6 3.1.a 4.1 4.6 1.3.a 1.2.a 6.5 5.4.c 3.3.b 2.2.a 3.3.c 1.3.b 4.1'.split(' ')
 const lab=n=>codes[Number(n)-1]
 function read(){try{return JSON.parse(localStorage.getItem(key))||[]}catch{return []}}
 function log(src,code,id,ok,level=2,sure=false,ms=0,t=Date.now()){
  const data=read()
  if(src.startsWith('Lab Grader')&&Number(id)===37)code='3.2.c'
  data.push({src,code:String(code),id:String(id),ok:!!ok,level,sure:!!sure,ms,t})
  try{localStorage.setItem(key,JSON.stringify(data.slice(-10000)))}catch{alert('Lernprofil konnte nicht gespeichert werden.')}
 }
 function assess(events,now=Date.now()){
  const groups=new Map()
  for(const e of events){
   if(!groups.has(e.code))groups.set(e.code,[])
   groups.get(e.code).push(e)
  }
  return [...groups].map(([code,list])=>{
   list.sort((a,b)=>a.t-b.t)
   const last=list.at(-1),recent=list.slice(-10)
   let risk=0,streak=0
   for(const x of recent){
    risk=risk*.65+(x.ok?0:x.sure?4:2)
    streak=x.ok?streak+1:0
   }
   const due=last.t+86400000*[1,3,7,14,30][Math.min(streak,4)]
   const levels=[1,2,3,4,5].filter(l=>new Set(list.filter(x=>x.ok&&x.level===l).map(x=>x.src+x.id)).size>=2)
   return {code,list,risk:risk+(due<=now?2:0),due,levels,streak}
  }).sort((a,b)=>b.risk-a.risk||a.due-b.due)
 }
 if(!location.pathname.endsWith('campus.html')&&location.pathname!='/'){
  window.addEventListener('DOMContentLoaded',()=>{
   const a=document.createElement('a');a.href='/';a.textContent='← Lernprofil';a.style.cssText='display:block;padding:8px;background:#10314a;color:#fff;text-align:center'
   document.body.prepend(a)
  })
 }
 return {read,log,lab,assess}
})()
