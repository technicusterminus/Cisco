// Revision 4. Keep the complete generated item with the attempt so that resume
// and review never depend on the current generator or on a second random draw.
const exhibitSlots=[{"7":"1.4","11":"2.2.a","16":"3.1.c","21":"3.2.c","24":"3.3.b","25":"3.3.c","31":"4.6","33":"5.1.b","35":"5.2.b","40":"5.4.d","42":"6.1","44":"6.5"},{"7":"1.4","10":"2.2.a","17":"3.1.c","22":"3.2.c","25":"3.3.b","26":"3.3.c","31":"4.6","33":"5.1.b","35":"5.2.b","40":"5.4.d","42":"6.3","44":"6.5"},{"7":"1.4","11":"2.2.a","16":"3.1.c","21":"3.2.c","25":"3.3.b","26":"3.3.c","31":"4.5","33":"5.1.b","35":"5.2.b","40":"5.4.d","42":"6.1","44":"6.5"},{"7":"1.4","11":"2.2.a","17":"3.1.c","22":"3.2.c","25":"3.3.b","26":"3.3.c","31":"4.6","33":"5.1.b","35":"5.2.b","40":"5.4.d","42":"6.1","44":"6.5"},{"7":"1.4","11":"2.2.a","16":"3.1.c","20":"3.2.c","23":"3.3.b","24":"3.3.c","31":"4.6","33":"5.1.b","35":"5.2.b","40":"5.4.d","42":"6.1","44":"6.5"},{"7":"1.4","11":"2.2.a","16":"3.1.c","21":"3.2.c","24":"3.3.b","25":"3.3.c","31":"4.6","33":"5.1.b","35":"5.2.b","40":"5.4.d","42":"6.1","44":"6.5"}]
function variant(code,seed){
 let state=seed>>>0
 const roll=n=>{
  state=(Math.imul(state,1664525)+1013904223)>>>0
  return Math.floor((state/4294967296)*n)
 }
 const choose=a=>a[roll(a.length)]
 const id=10+roll(180)
 const num=(n,unit)=>n+' '+unit
 function item(title,prompt,opts,index,reasons,pattern){
  if(index<0||!opts[index]||new Set(opts).size!==3)throw Error('Invalid exhibit '+code)
  const order=[index,...[0,1,2].filter(i=>i!==index)]
  return {code,title,seed,pattern:String(pattern),prompt,answer:0,opts:order.map(i=>String(opts[i])),
   rationale:order.map(i=>reasons[i]),why:reasons[index],text:'Study the exhibit. Choose the best answer.',order:shuffle([0,1,2]),ms:0}
 }

 switch(code){
 case '1.4':{
  const rate=20*(3+roll(15)),share=choose([10,15,20,25,30]),budget=rate*share/100,load=budget+1+roll(Math.max(1,budget-2))
  return item('Congestion window',`Edge ${id} · parent shaper ${rate} Mbps\n  class VOICE priority percent ${share}\n  offered EF ${load} Mbps\n  other classes ${rate} Mbps\n\nThe parent is congested. Use the parent rate as reference. Ignore bursts. How much EF traffic exceeds its priority budget?`,
   [load-budget,budget,load].map(v=>num(v,'Mbps')),0,[
   'Das Budget beträgt '+rate+' × '+share+' / 100 = '+budget+' Mbit/s. Vom Angebot bleiben '+(load-budget)+' Mbit/s darüber.',
   'Das ist der garantierte Prioritätsanteil. Gefragt ist die Differenz zum Angebot.',
   'Das ist die gesamte Last vor dem Policer. Der Anteil innerhalb des Budgets bleibt zulässig.'],share)
 }
 case '2.2.a':{
  const base=choose([0,64,128,192]),host=roll(254)+1,inside=host>=base&&host<base+64
  const ingress=choose(['BLUE','RED'])
  const prompt=`Global 10.${id}.8.${host}/32 → Gi9\nRED    10.${id}.8.0/24 → Gi3\nBLUE   10.${id}.8.0/24 → Gi1\nBLUE   10.${id}.8.${base}/26 → Gi2\nNo imports or policy routing.\n\nPacket enters ${ingress} for 10.${id}.8.${host}. Which exit is selected?`
  const i=ingress==='RED'?2:inside?1:0
  const reasons=['Das /24 verliert gegen das passende /26 oder liegt außerhalb der Eingangs-VRF.','Der Bereich des /26 reicht von .'+base+' bis .'+(base+63)+' und steht nur in BLUE.','Gi3 steht nur in RED zur Verfügung. Es gibt keinen automatischen Wechsel zwischen Tabellen.']
  reasons[i]='Die Suche beginnt in '+ingress+'. '+(i===2?'Dort passt das /24.':('Der Host .'+host+' liegt '+(inside?'innerhalb':'außerhalb')+' des Bereichs .'+base+' bis .'+(base+63)+'.'))+' Die globale Hostroute bleibt unsichtbar.'
  return item('Tenant forwarding',prompt,['Gi1','Gi2','Gi3'],i,reasons,i)
 }
 case '3.2.c':{
  const mode=roll(5),names=['A','B','C']
  const attrs=['Weight','Local Preference','AS-Pfadlänge','Origin','MED']
  const origins=['i','e','?']
  const rows=names.map((name,i)=>({name,up:true,values:[100,150,3,0,50]}))
  const bad=roll(3),win=(bad+1+roll(2))%3
  rows.forEach((r,i)=>{
   r.up=i!==bad
   const best=[350,250,2,0,10],other=[200,180,3,2,90]
   for(let j=mode;j<5;j++)r.values[j]=(j===mode?i===win||i===bad:i!==win)?best[j]:other[j]
   if(mode<4)r.values[4]=10+roll(90)
  })
  const valid=rows.filter(r=>r.up)
  const rank=([w,l,a,o,m])=>[-w,-l,a,o,m]
  const diff=rank(valid[0].values).findIndex((v,j)=>v!==rank(valid[1].values)[j])
  const winner=rank(valid[0].values)[diff]<rank(valid[1].values)[diff]?valid[0]:valid[1]
  const lines=rows.map(({name,up,values:[w,l,a,o,m]})=>[name,up?'yes':'no ',w,l,Array(a).fill(65000+id).join(' '),origins[o],m].join('  |  '))
  return item('External path selection','Prefix 198.51.100.0/24 · all paths learned via eBGP from the same AS. IOS defaults, no optional policies.\nPath | NH reachable | Weight | LocalPref | AS_PATH | Origin | MED\n'+lines.join('\n')+'\n\nWhich path enters the routing table?',names,names.indexOf(winner.name),
   rows.map(r=>!r.up?'Der Next Hop ist nicht erreichbar. Dieser Pfad scheidet bereits vor dem Attributvergleich aus.':
   (r===winner?'Entscheidend ist ':'Der Pfad verliert beim ersten Unterschied im Merkmal ')+attrs[diff]+'. '+valid.map(v=>v.name+' = '+(diff===3?origins[v.values[diff]]:v.values[diff])).join(', ')+'. '+(diff<2?'Der größere Wert gewinnt.':diff===3?'IGP wird vor EGP und incomplete bevorzugt.':'Der kleinere Wert gewinnt.')+' Spätere Kriterien ändern die Entscheidung nicht.'),mode)
 }
 case '3.1.c':{
  const ports=['Gi1','Gi2','Gi3'],shift=roll(3),cost=choose([4,19,20])
  const rows=ports.map((p,i)=>({p,adv:[cost,cost*2,cost][(i+shift)%3],link:[cost,cost,cost][i],bid:[3,1,2][i]}))
  if(roll(2))rows[shift].link=cost*3
  const total=r=>r.adv+r.link
  const best=[...rows].sort((a,b)=>total(a)-total(b)||a.bid-b.bid)[0]
  return item('Root port election','SW'+id+' receives the same root ID on three links. All sender priorities match.\nPort   advertised cost   local cost   sender MAC\n'+rows.map(r=>r.p+'          '+r.adv+'             '+r.link+'        0010.0000.000'+r.bid).join('\n')+'\n\nWhich port becomes the root port?',ports,rows.indexOf(best),
   rows.map(r=>'Gesamtkosten '+r.adv+' + '+r.link+' = '+total(r)+'. '+(r===best?'Geringste Kosten und bei Gleichstand kleinste Sender-ID.':total(r)===total(best)?'Die Sender-ID ist höher als bei '+best.p+'.':'Der beste Pfad kostet nur '+total(best)+'.')),shift+'-'+rows.map(r=>r.link/cost).join(''))
 }
 case '3.3.b':{
  const host=20+roll(90),port=30000+roll(9000),pick=roll(3)
  const rows=[0,1,2].map(j=>['10.'+id+'.0.'+(host+j)+':'+(port+5000+j),'192.0.2.'+id+':'+(port+((j+1)%3))])
  return item('PAT return traffic','TCP    inside global             inside local             outside global\n'+rows.map(([l,g])=>'tcp    '+g+'       '+l+'       203.0.113.5:443').join('\n')+'\n\nA reply from the HTTPS server targets '+rows[pick][1]+'. Which socket receives it?',rows.map(r=>r[0]),pick,
   rows.map(([l,g],i)=>'Die Bindung '+g+' → '+l+(i===pick?' passt zur Zieladresse samt Port.':' gehört zu einem anderen öffentlichen Port. Der Server allein unterscheidet diese Sitzungen nicht.')),pick)
 }
 case '3.3.c':{
  const active=125+roll(20),peer=active-10,dec=choose([5,15,25]),pre=!!roll(2)
  const opts=['D1 at '+(active-dec),'D2 at '+peer,'D1 at '+active],i=pre&&active-dec<peer?1:0
  return item('Gateway failover','Group '+id+' · D1 active, priority '+active+'\nD1 tracks WAN, decrement '+dec+'\nD2 standby, priority '+peer+', preempt '+(pre?'enabled':'disabled')+'\nThe WAN fails but Hellos continue. All delays have elapsed.\n\nWho is active now?',opts,i,
   ['Die Priorität sinkt auf '+(active-dec)+'. '+(i?'D2 kann den niedrigeren Wert verdrängen.':'D1 bleibt aktiv, weil '+(!pre?'D2 nicht verdrängen darf.':'D1 weiterhin die höhere Priorität hat.')),
   i?'D2 hat die höhere Priorität und darf nach Ablauf der Verzögerung übernehmen.':pre?'Die Priorität von D2 ist weiterhin zu niedrig.':'D2 darf bei weiterhin empfangenen Hellos nicht präemptiv übernehmen.',
   'Das Tracking reduziert die Priorität auch dann, wenn die aktive Rolle erhalten bleibt.'],dec+'-'+pre)
 }

 case '4.5':{
  const phase=['802.1X','DHCP','DNS'],base=[120,350,50],k=roll(3)
  const current=base.map((n,i)=>n+(i===k?700+id*6:roll(20)))
  return item('Assurance incident','Site '+id+' · single client timeline (ms)\nPhase       baseline    current\n'+phase.map((v,i)=>v.padEnd(12)+String(base[i]).padEnd(12)+current[i]).join('\n')+'\nAI suggestion: investigate the WAN. A neighboring switch is unaffected.\n\nWhich local phase accounts for the greatest increase and deserves investigation first?',phase,k,
   phase.map((p,i)=>p+' liegt '+(current[i]-base[i])+' ms über der Basis. '+(i===k?'Dies ist die größte Abweichung. Prüfe den Abschnitt vor einer Änderung am WAN.':'Die zusätzliche Zeit ist gegenüber '+phase[k]+' gering.')),k)
 }
 case '4.6':{
  const mode=roll(3),store=['running','candidate','running'][mode]
  const ops=['<edit-config> to running','<edit-config> to candidate, then <commit>','Obtain authorized write access before editing']
  return item('NETCONF change window','<hello> summary · session '+id+'\n  :base:1.1\n  '+(mode===1?':candidate':':writable-running')+'\n  :validate:1.1\nAccount permissions: '+(mode===2?'read only':'read and write, commit allowed')+'\nRequired target: '+store+'\n\nWhich workflow can make the intended change active without relying on an unadvertised capability?',ops,mode,
   [mode===1?'Direktes Schreiben in running wurde nicht angekündigt.':mode===2?'Die Fähigkeit des Servers ersetzt keine fehlende Benutzerberechtigung.':'Der Server erlaubt den direkten Schreibzugriff auf running. Eine gesonderte Übernahme ist dafür nicht erforderlich.',
   mode===1?'Die Änderung bleibt bis zum Commit im Kandidatenspeicher.': 'Die Sitzung meldet keine Unterstützung für candidate.',
   mode===2?'Erst mit genehmigten Schreibrechten kann die vorhandene Fähigkeit genutzt werden.':'Die vorhandenen Rechte reichen aus. Entscheidend ist der unterstützte Datenspeicher.'],mode)
 }
 case '5.1.b':{
  const status=['PASS','FAIL','ERROR (all servers timed out)'],auth=roll(3),exec=roll(3),local=!!roll(2)
  const login=auth===0||(auth===2&&local),shell=login&&(exec===0||(exec===2&&local))
  const k=!login?0:shell?2:1
  const label=n=>['explizit genehmigt','explizit verweigert','Servergruppe ohne Antwort, lokaler Ersatz '+(local?'erfolgreich':'ohne passenden Benutzer')][n]
  return item('Device administration','aaa authentication login OPS group tacacs+ local\naaa authorization exec OPS group tacacs+ local\nline vty 0 4\n login authentication OPS\n authorization exec OPS\n\nPolicy trace for user ops'+id+'\nAuthentication response: '+status[auth]+'\nEXEC response if reached: '+status[exec]+'\nLocal credentials and EXEC privilege: '+(local?'valid':'no account')+'\n\nAssume independent method results. What is the outcome?',
   ['Rejected during authentication','Authenticated but EXEC denied','EXEC shell granted'],k,
   ['Anmeldung '+label(auth)+'. '+(login?'Damit wird die zweite Stufe erreicht.':'Damit endet der Vorgang.'),
   !login?'Die Prüfung der Shell wird nicht erreicht.':'EXEC wurde '+label(exec)+'. '+(shell?'Die Sitzung startet.':'Trotz Anmeldung fehlt der Zugang zur Shell.'),
   shell?'Beide Prüfungen sind erfolgreich. Ein lokaler Rückfall erfolgt nur bei Methodenfehler.':!login?'Ohne Anmeldung bleibt der Start der Shell ausgeschlossen.':'Eine gültige Identität allein genügt nicht. Die Autorisierung ist gescheitert.'],auth+'-'+(login?exec:'stop')+'-'+local)
 }
 case '5.2.b':{
  const rate=64*(8+roll(9)),extra=8*(1+roll(7)),offer=rate+extra,transit=rate*5+id
  return item('CoPP accounting','Control-plane input policy · sustained rates\n  class MGMT police '+rate*1000+' bps\n  conform transmit, exceed drop\nPunted traffic matching MGMT: '+offer+' kbps\nHardware-forwarded transit: '+transit+' kbps\n\nAfter burst credits are exhausted, how many decimal kilobytes does this class discard over 10 seconds at constant load?',
   [extra*10/8,rate*10/8,extra*10].map(v=>num(v,'kB')),0,[
   'Nur die '+offer+' kbit/s zur CPU zählen. Nach Abzug von '+rate+' kbit/s bleiben '+extra+' kbit/s. Zehn Sekunden und acht Bit je Byte ergeben '+extra*10/8+' kB.',
   'Das ist das übertragene Volumen innerhalb der zugesicherten Rate.',
   'Die Differenz wurde korrekt über die Zeit summiert, liegt aber noch in Kilobit vor.'],extra)
 }
 case '5.4.d':{
  const mapped=!!roll(2),secure=!!roll(2),reverse=!!roll(2)
  const a=10+id,b=a+1,src=reverse?b:a,dst=reverse?a:b
  const i=!secure?0:(!mapped||reverse)?1:2
  return item('Access path','Uplink MACsec must-secure · controlled port '+(secure?'authorized':'unauthorized')+'\nSource classification at enforcement if delivered: '+(mapped?src:'Unknown')+'\nDestination SGT: '+dst+'\nPolicy matrix (first match, stateless)\n  '+a+' → '+b+' permit TCP 443\n  default deny\n\nA new TCP 443 connection traverses the uplink before policy enforcement. What happens first?',
   ['Frame blocked on the link','Frame reaches enforcement and is denied','Connection request permitted'],i,[
    secure?'Die gesicherte Verbindung ist autorisiert und transportiert den Frame.':'Der obligatorisch gesicherte Port ist nicht autorisiert. Schon die Übertragung scheitert.',
    !secure?'Der Frame erreicht diese Kontrolle gar nicht.':!mapped?'Unknown hat keine passende Freigabe.':reverse?'Die Freigabe gilt nur für die umgekehrte Richtung.':'Das Gruppenpaar trifft die explizite Freigabe vor der Standardsperre.',
    i===2?'Link, Quellgruppe, Zielgruppe und Port erfüllen alle Bedingungen.':'Für die Freigabe müssen der gesicherte Link und die Richtung der bekannten Gruppen gemeinsam passen.'],i+'-'+mapped+'-'+reverse)
 }
 case '6.5':{
  const i=roll(3),body=[
   'HTTP/1.1 202 Accepted\nLocation: /tasks/'+id+'\n{"id":"'+id+'","state":"queued"}',
   'HTTP/1.1 200 OK\nGET /tasks/'+id+'\n{"response":{"isError":true,"failureReason":"Device offline"}}',
   'HTTP/1.1 412 Precondition Failed\nIf-Match: "v'+id+'"\nCurrent ETag: "v'+(id+1)+'"'
  ][i]
  return item('Controller workflow','Training API trace · change '+id+'\n'+body+'\n\nWhich action respects both the HTTP result and the observed state?',
   ['Poll the supplied task resource until terminal state','Investigate device reachability before resubmitting the failed operation','Read the current resource and reconcile the change before a conditional retry'],i,[
   i===0?'Die Warteschlange bestätigt nur die Annahme. Das Ziel der Statusabfrage steht im Location-Header.':'Es gibt keinen neu angenommenen, noch wartenden Auftrag in dieser Antwort.',
   i===1?'HTTP 200 bestätigt die Abfrage. Das Feld isError meldet unabhängig davon einen Fehler des Auftrags.':'Die Antwort belegt keinen Geräteausfall. Eine erneute Übertragung wäre voreilig.',
   i===2?'Der Validator ist veraltet. Ein erneutes Lesen schützt parallele Änderungen vor dem Überschreiben.':'Hier ist keine fehlgeschlagene Versionsbedingung ausgewiesen.'],i)
 }
 case '6.1':{
  const floor=roll(4)+2,a=floor+1+roll(5),b=a+1+roll(6),fallback=1+roll(floor-1),delta=1+roll(5)
  const rows=[{up:true,stats:{loss:a}},{up:false,stats:{loss:b}},{up:true,stats:{}},{up:true,stats:{loss:floor}}]
  const inclusive=!!roll(2),score=a+delta+(inclusive?floor+delta:0)
  const scenario=['import json',"payload = '"+JSON.stringify({ports:rows})+"'","def losses(payload):","    ports = json.loads(payload)['ports']","    selected = []","    for port in ports:","        if not port['up']:","            continue","        stats = port.get('stats', {})","        loss = stats.get('loss', "+fallback+")","        if loss "+(inclusive?'>=':'>')+" "+floor+":","            selected.append(loss + "+delta+")","    return sum(selected)","","print(losses(payload))"].join('\n')
  return item('Telemetry parser',scenario+'\n\nWhat does this Python 3 program print?',[score,score+b+delta,score+(inclusive?-1:1)*(floor+delta)].map(String),0,[
    'Der aktive Wert '+a+' liefert '+(a+delta)+'. Der Ersatzwert '+fallback+' bleibt unter der Schwelle. '+(inclusive?'Der Grenzwert zählt mit und liefert '+(floor+delta)+' zusätzlich.':'Der Grenzwert ist wegen des strikten Vergleichs ausgeschlossen.'),
    'Hier wurde der deaktivierte Port mitgezählt. continue überspringt seine Messwerte.',
    'Dieser Wert entsteht bei vertauschtem Vergleichsoperator. Achte auf die Gleichheit am Grenzwert.'],inclusive+'-'+floor)
 }
 case '6.3':{
  const k=roll(3),field=['mtu','drops','name'][k]
  return item('Model constraints','list port {\n  key "name";\n  leaf name { type string; }\n  leaf mtu { type uint16; }\n  leaf drops { type uint32; config false; }\n}\nExisting entry: Gi'+id+'\n\nWhich statement describes the field '+field+' within this entry?',
   ['Writable non-key configuration','Operational state only','Identity of the list entry'],k,[
    k===0?'Die MTU ist ein konfigurierbares Blatt mit vorzeichenlosem 16-Bit-Typ.':'Nur mtu ist hier ein schreibbares Feld außerhalb des Schlüssels.',
    k===1?'config false macht drops zu einem Zustandswert.':'Nur drops besitzt die Kennzeichnung config false.',
    k===2?'Die key-Anweisung benennt name und identifiziert damit einen Eintrag.':'Nur name ist als Schlüssel der Liste eingetragen.'],k)
 }
 default:throw Error('Unknown variant '+code)
 }
}

// Keep the classic exams available. Draw an unseen case for each selected
// slot in the timed edition, avoiding previously used decision patterns first.
function timedForm(form,history=archive){
 const past=history.flatMap(e=>e.q).filter(x=>x.rationale)
 return build(form).map(x=>{
  const code=exhibitSlots[form][Number(x.id.slice(2))]
  if(!code)return {...x,version:4}
  if(x.multi||x.code!==code)throw Error('Invalid exam mapping '+x.id)
  const seen=past.filter(p=>p.code===code)
  const counts=new Map()
  for(const p of seen)counts.set(p.pattern,1+(counts.get(p.pattern)||0))
  let best,low=Infinity
  for(let n=0;n<128;n++){
   const v=variant(code,crypto.getRandomValues(new Uint32Array(1))[0])
   if(seen.some(p=>p.prompt===v.prompt))continue
   const count=counts.get(v.pattern)||0
   if(count<low){best=v;low=count}
   if(!low)break
  }
  if(!best)throw Error('Variant pool exhausted for '+code)
  return {...best,id:x.id,version:4}
 })
}
function operation(code,j,n){
 const [prompt,key,why,title='IOS']=operations[code][j].map(v=>v.replaceAll('@',n))
 return {code,title,prompt,key,why,draft:'',id:'P'+code+'-'+j}
}
function operationOK(x){
 return x.title==='IOS'?cliMatch(x.draft,x.key):accepts(x)
}
function practiceMenu(){
 const events=Learn.read()
 show('<section><small>PRAXIS · 19 LERNZIELE</small><h1>Konfiguration und Eingabe</h1><p>Löse beide Aufgabentypen pro Lernziel. Ein geänderter Zahlenwert erzeugt keinen weiteren Praxisnachweis.</p><div class="grid">'+Object.entries(operations).map(([code,rows])=>rows.map((row,j)=>{
  const e=events.filter(x=>x.src==='Praxis'&&x.code===code&&x.id===String(j)).at(-1)
  return '<button onclick="practice(\''+code+'\','+j+')">'+code+' · '+(j+1)+' '+(e?(e.ok?'✓':'↻'):'')+'<br><small>'+esc(row[0].replaceAll('@','N'))+'</small></button>'
 }).join('')).join('')+'</div><button onclick="home()">Lernprofil</button></section>')
}
function practice(code,j){
 const x=operation(code,j,10+Math.floor(Math.random()*36)),start=Date.now()
 show('<section><small>'+code+' · '+x.title+'</small><h2>'+esc(x.prompt)+'</h2><p>'+(x.title==='JSON'?'Enter JSON only.':'Start in global configuration mode. One command per line. Use the requested order.')+'</p><textarea id="solution" rows="6" spellcheck="false" aria-label="Answer" style="width:100%"></textarea><button id="gradeOp">Check</button><div id="feedback"></div><button onclick="practiceMenu()">Alle Praxisaufgaben</button></section>')
 $('gradeOp').onclick=()=>{
  x.draft=$('solution').value
  if(!x.draft.trim()||$('solution').disabled)return
  const ok=operationOK(x)
  Learn.log('Praxis',code,j,ok,4,false,Date.now()-start)
  $('solution').disabled=$('gradeOp').disabled=true
  $('feedback').innerHTML='<h3>'+(ok?'Richtig':'Prüfe die Abweichung')+'</h3><pre>'+esc(x.key.replaceAll(';','\n'))+'</pre><p>'+esc(x.why)+'</p>'+studyLinks(code)
 }
}
