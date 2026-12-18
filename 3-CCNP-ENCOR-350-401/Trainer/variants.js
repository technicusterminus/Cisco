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
// Keep revision 4 reproducible for old attempts and pilot imports.
const currentSlots=exhibitSlots.map((row,i)=>({...row,...[{"1":"1.1.a","5":"1.3.a","13":"2.3.a","14":"3.1.a","15":"3.1.b","18":"3.2.a","20":"3.2.b","22":"3.2.d","26":"3.3.d","28":"4.1","29":"4.2","60":"6.6"},{"5":"1.3.a","11":"2.2.b","12":"2.3.a","13":"2.3.b","14":"3.1.a","16":"3.1.b","19":"3.2.a","21":"3.2.b","23":"3.2.d","27":"3.3.d","28":"4.2","34":"5.2.a"},{"1":"1.1.a","5":"1.3.a","12":"2.2.b","13":"2.3.a","14":"3.1.a","18":"3.2.a","20":"3.2.b","23":"3.2.d","27":"3.3.d","28":"4.1","29":"4.2","34":"5.2.a"},{"4":"1.2.b","12":"2.2.b","13":"2.3.a","14":"3.1.a","15":"3.1.b","18":"3.2.a","19":"3.2.b","23":"3.2.d","27":"3.3.d","29":"4.2","34":"5.2.a","60":"6.6"},{"4":"1.2.b","5":"1.3.a","13":"2.3.a","14":"3.1.a","15":"3.1.b","17":"3.2.a","18":"3.2.b","21":"3.2.d","25":"3.3.d","28":"4.1","29":"4.2","34":"5.2.a"},{"4":"1.2.b","5":"1.3.a","13":"2.3.a","14":"3.1.a","15":"3.1.b","17":"3.2.a","18":"3.2.b","22":"3.2.d","26":"3.3.d","28":"4.1","34":"5.2.a","60":"6.6"}][i]}))
const generatorCodes=[...new Set(currentSlots.flatMap(row=>Object.values(row)))]
function generate(code,seed){
 if(!newCodes.includes(code))return variant(code,seed)
 let state=seed>>>0
 function roll(n){
  state=(Math.imul(1664525,state)+1013904223)>>>0
  return Math.floor(state*n/4294967296)
 }
 const id=10+roll(175)
 const at=a=>a[roll(a.length)]
 function item(title,body,opts,k,why,pattern=k){
  if(new Set(opts).size!==opts.length||!opts[k])throw Error('Non-unique choices '+code)
  const positions=[k,...opts.map((_,i)=>i).filter(i=>i!==k)]
  return {code,seed,title,pattern:String(pattern),prompt:body,ms:0,text:'Analyze the exhibit. Choose the best answer.',
   opts:positions.map(i=>opts[i]),answer:0,order:shuffle(opts.map((_,i)=>i)),why:why[k],rationale:positions.map(i=>why[i])}
 }
 switch(code){

 case '1.1.a':{
  const links=[2+roll(6),2+roll(6),2+roll(6)]
  const capacity=links.reduce((a,b)=>a+b),largest=Math.max(...links),min=Math.min(...links)
  const demand=capacity-largest+roll(3)-1
  const shortfall=demand-(capacity-largest)
  return item('Campus capacity','Building '+id+' has three independent routed paths to the core.\n'+links.map((v,i)=>'Path '+(i+1)+'   '+v+' Gbps').join('\n')+'\nPeak demand '+demand+' Gbps. Assume ideal balancing across surviving paths. After the worst single path failure, what is the capacity margin?',
   ['1 Gbps spare','Exactly at capacity','1 Gbps short'],shortfall+1,[-1,0,1].map(v=>'Beim Verlust von '+largest+' Gbit/s bleiben '+(capacity-largest)+' Gbit/s. '+(v===shortfall?'Die Reserve beträgt '+(-shortfall)+' Gbit/s.':'Vergleiche diese Restsumme mit '+demand+' Gbit/s. Die angegebene Reserve passt nicht.')),shortfall)
 }
 case '1.2.b':{
  const max=70+roll(40),loss=1+roll(3),k=roll(3)
  const paths=['MPLS','Internet','LTE']
  const rows=paths.map((p,i)=>[p,max+(i===(k+1)%3?4:-roll(9)),loss+(i===(k+2)%3?1:0)])
  return item('Application-aware routing','Site '+id+' · BFD up on all transports\nVoice SLA: latency ≤ '+max+' ms AND loss ≤ '+loss+'%\n'+rows.map(([p,d,l])=>p+'  '+d+' ms   '+l+'%').join('\n')+'\nWhich transport alone meets the SLA?',paths,rows.findIndex(([,d,l])=>d<=max&&l<=loss),rows.map(([p,d,l])=>p+(d>max?' überschreitet die Latenzgrenze um '+(d-max)+' ms.':l>loss?' überschreitet das Verlustbudget trotz ausreichender Laufzeit.':' hält beide Grenzen ein. Gleichheit ist zugelassen.')))
 }
 case '1.3.a':{
  const moved=roll(3),edges=['A','B','C'],old=edges[moved],target=edges[(moved+1)%3],k=roll(3)
  return item('Endpoint mobility','Host 10.'+id+'.4.2 moved from '+old+' to '+target+'.\nAuthoritative registration: '+(k===0?old:target)+'\nRemote edge cache: '+(k===2?target:old)+'\nUnderlay route to '+target+': '+(k===2?'missing':'installed')+'\nWhich fault should be addressed first?',
   ['Stale control-plane registration','Stale remote mapping despite correct registration','Missing reachability to the correct locator'],k,[
   k===0?'Schon die Registrierung zeigt den alten Standort. Eine erneute Abfrage würde ihn weiterliefern.':'Die maßgebliche Registrierung zeigt bereits '+target+'.',
   k===1?'Der entfernte Edge arbeitet trotz korrekter Registrierung mit dem alten Locator.':'Der lokale Cache stimmt mit der maßgeblichen Auskunft überein.',
   k===2?'Die Zuordnung stimmt. Der Transportweg zum richtigen Edge fehlt.':'Der Ziel-Locator ist über das Underlay erreichbar.'])
 }
 case '2.2.b':{
  const mtu=1400+roll(11)*10,esp=32+4*roll(6),nat=!!roll(2)
  const overhead=24+esp+(nat?8:0)
  const text='Tunnel '+id+' · IPv4 path MTU '+mtu+' bytes\nGRE with outer IP adds 24 bytes. Measured ESP transport overhead (including padding) '+esp+' bytes. NAT-T '+(nat?'adds another 8 bytes':'disabled')+'. Assume fixed overhead for this packet.\nWhat is the largest inner IP size without fragmentation?'
  return item('Protected GRE',text,[mtu-overhead,mtu-24,mtu-overhead+(nat?8:-8)].map(x=>x+' bytes'),0,[
   'Die Kapselung kostet '+overhead+' Byte. Von '+mtu+' bleiben '+(mtu-overhead)+' Byte übrig.',
   'Diese Rechnung zieht nur GRE und dessen äußeren IP-Header ab. Der ESP-Anteil fehlt.',
   nat?'Hier fehlen acht Byte für den zusätzlichen UDP-Header.':'Hier wurden acht Byte für deaktiviertes NAT-T abgezogen.'],nat+'-'+esp)
 }
 case '2.3.a':{
  const k=roll(3),to=['EID in remote mapping system','Native IPv4 destination','EID behind a LISP site'][k]
  return item('Interworking path','Site '+id+'\nSource network: '+(k===2?'non-LISP':'LISP')+'\nDestination: '+to+'\n'+(k===0?'ITR cache miss. Where is its encapsulated Map-Request sent?':k===1?'Policy requires proxy decapsulation before the native Internet. Which role performs it?':'Which proxy encapsulates the native packet toward the EID?'),
   ['Map Resolver','Proxy ETR','Proxy ITR'],k,[
   'Der Resolver nimmt Auflösungsanfragen entgegen. '+(k?'Hier geht es um Nutzdaten.':'Der lokale Cache besitzt noch keinen Locator.'),
   'Der Proxy ETR entkapselt in Richtung eines klassischen Ziels. '+(k===1?'Der externe Empfänger kann das Nutzpaket direkt verarbeiten.':'Diese Ausgangsrichtung fehlt im Befund.'),
   'Der Proxy ITR kapselt für einen klassischen Absender zum LISP-Standort. '+(k===2?'Er übernimmt die fehlende Ingress-Funktion.':'Der lokale Absender ist bereits im LISP-Netz.')])
 }
 case '2.3.b':{
  const segment=10000+id,remote=200+roll(100),same=!!roll(2)
  const x=item('VTEP trace','VTEP A 192.0.2.1 maps VLAN '+id+' to L2 VNI '+segment+'.\nVTEP B 192.0.2.2 maps its only local VLAN '+remote+' to VNI '+(same?segment:segment+1)+'.\nAn encapsulated copy is sent from A to B. No translation or inter-VNI routing. Select the outer destination and the outcome at B.',
   ['192.0.2.2','192.0.2.1',same?'No mapped VLAN at B':'Deliver on VLAN '+remote,same?'Deliver on VLAN '+remote:'No mapped VLAN at B'],0,[
   'B ist der Ziel-VTEP. Seine Underlay-Adresse steht außen im Ziel.',
   'Die Adresse von A steht bei dieser Richtung außen in der Quelle.',
   same?'Die VLAN-Nummern dürfen abweichen. Entscheidend ist die gemeinsame VNI.':'Eine andere VNI gehört zu einer getrennten Broadcast-Domäne.',
   same?'B ordnet die übereinstimmende VNI seinem lokalen VLAN zu.':'Auf B fehlt eine passende Abbildung für die empfangene VNI.'],same)
  return {...x,multi:[0,3],selected:[],text:'Choose two. Select one address and one forwarding outcome.'}
 }
 case '3.1.a':{
  const k=roll(3)
  return item('Trunk admission','Gi1 operational trunk\nAllowed VLANs: '+(k===0?'1-9':'1-200')+'\nLocal VLAN '+id+': '+(k===1?'absent':'active')+'\nSTP for VLAN '+id+': '+(k===2?'alternate, discarding':'no active tree on this port')+'\nWhich local condition prevents forwarding for VLAN '+id+'?',
   ['Allowed-list exclusion','Missing VLAN database entry','STP alternate role'],k,[
   k===0?'Die Freigabe endet bei VLAN 9. Das gesuchte VLAN ist lokal vorhanden, aber vom Trunk ausgeschlossen.':'Die Liste enthält das betreffende VLAN.',
   k===1?'Das VLAN muss auch in der lokalen VLAN-Datenbank vorhanden sein.':'Das VLAN ist lokal aktiv.',
   k===2?'Der Alternate-Port verwirft Nutzdaten zur Schleifenvermeidung. Prüfe den vorgesehenen Baum vor Änderungen.':'Ein nicht beteiligter Port ist kein nachgewiesener Alternate-Port.'])
 }
 case '3.1.b':{
  const k=roll(3),m=at(['LACP','PAgP']),active=m==='LACP'?'active':'desirable',passive=m==='LACP'?'passive':'auto'
  return item('Member compatibility','Po'+id+' · '+m+' only. Other attributes match.\nLocal Gi1: '+(k===0?passive:active)+' 1000/full trunk\nRemote Gi1: '+passive+' 1000/full trunk\nLocal Gi2: '+active+' '+(k===1?'100/full':'1000/full')+' trunk\nRemote Gi2: '+passive+' '+(k===1?'100/full':'1000/full')+' trunk\nGi1 is admitted first when eligible. Which links can join this single bundle?',
   ['Gi2 only','Gi1 only','Both members'],k,[
   k===0?'Auf Gi1 wartet jede Seite auf den Partner. Nur Gi2 beginnt die Verhandlung.':'Gi1 verhandelt aktiv mit einem kompatiblen Partner.',
   k===1?'Das zweite Paar läuft mit anderer Geschwindigkeit und ist mit dem ersten Mitglied nicht kompatibel.':'Gi2 besitzt die passende Geschwindigkeit und beginnt die Aushandlung.',
   k===2?'Beide Paare verhandeln mit kompatibler Geschwindigkeit und passenden Modi.':'Mindestens ein Paar erfüllt die Voraussetzungen nicht.'],m+k)
 }
 case '3.2.a':{
  const fd=100+roll(900),k=roll(3),r=[0,1,2].map(i=>fd+(i===k?-10:i===(k+1)%3?0:10))
  return item('DUAL feasibility','Successor failed. Historical feasible distance '+fd+'. No other candidates.\n'+r.map((rd,i)=>'R'+(i+1)+'  reported '+rd+'  total '+(rd+40+i*10)).join('\n')+'\nWhich neighbor meets the feasibility condition?',['R1','R2','R3'],r.findIndex(n=>n<fd),
   r.map(n=>'Gemeldet sind '+n+' bei einer Grenze von '+fd+'. '+(n<fd?'Die strikt kleinere Distanz erfüllt die Bedingung.':n===fd?'Gleichheit reicht nicht.':'Die Distanz ist zu groß. Die Gesamtmetrik ersetzt diese Prüfung nicht.')))
 }

 case '3.2.b':{
  const v=at(['OSPFv2','OSPFv3']),k=roll(3)
  return item('Adjacency',v+' point-to-point link, matching authentication and MTU. Distinct router IDs.\nR1 area '+id+' hello 10 dead 40\nR2 area '+(id+(k===0?1:0))+' hello '+(k===1?'5 dead 20':'10 dead 40')+'\nWhich setting shown prevents adjacency?',
   ['Area ID','Hello and dead intervals','Neither setting'],k,[
   k===0?'Auf einem Link müssen die Area-IDs übereinstimmen.':'Beide Interfaces liegen im selben Gebiet.',
   k===1?'Die Intervalle 5/20 passen nicht zu 10/40.':'Die Timer sind identisch.',
   k===2?'Gebiet und Timer passen. Andere Ursachen lassen sich damit nicht ausschließen.':'Mindestens ein Parameter weicht ab.'],v+k)
 }
 case '3.2.d':{
  const h=at([11,101,175]),k=h<64?0:h<128?1:2
  return item('Policy routing','Inbound PBR. Both next hops are directly connected and reachable.\n10 permit src 10.'+id+'.0.0/26 set next-hop 192.0.2.1\n20 permit src 10.'+id+'.0.0/25 set next-hop 192.0.2.2\nRIB default via 192.0.2.3\nTransit source 10.'+id+'.0.'+h+' to an external address. Which next hop wins?',['192.0.2.1','192.0.2.2','192.0.2.3'],k,[
  'Sequenz 10 erfasst .0 bis .63 und hat Vorrang.','Sequenz 20 erfasst bis .127, kommt aber erst nach Sequenz 10 zum Zug.','Nur ohne passenden Eintrag greift hier die Standardroute.'])
 }
 case '3.3.d':{
  const k=roll(3),ports=['Gi1','Gi2','Gi3']
  return item('Multicast RPF','Source tree (10.'+id+'.0.7,232.1.1.1). Unicast RPF only.\n'+ports.map((p,i)=>'10.'+id+'.0.0/'+(i===k?28:i===0?16:24-i)+' via '+p).join('\n')+'\nWhich ingress interface passes RPF?',ports,k,ports.map((p,i)=>i===k?'Die /28 ist die spezifischste Route zur Quelle.':'Ein kürzeres Präfix verliert die Rückwegprüfung gegen die /28.'))
 }
 case '4.1':{
  const k=roll(3)
  return item('Path evidence','ICMP traceroute to 192.0.2.'+id+'. Single stable path.\n1 10.0.0.1\n2 * * *\n3 '+['192.0.2.'+id+' echo reply','10.0.0.3 !A (administratively prohibited)','* * *'][k]+'\nWhat is proven?', ['Destination reached','Explicit administrative rejection','No final response or explicit rejection observed'],k,[
   'Nur die Echoantwort des Ziels bestätigt hier die Ankunft.','!A meldet eine administrative Sperre. Sterne allein belegen keine Filterregel.','Bei ausschließlich Sternen ab Hop 2 bleiben Filterung und ausbleibende Antworten möglich.'])
 }
 case '4.2':{
  const n=5+roll(25),k=roll(3),ports=[443,53,22],counts=ports.map((_,i)=>n+(i===k?20:i))
  return item('Flow analysis','Unsampled records for host 10.0.0.'+id+', same window, equal packet size.\n'+ports.map((p,i)=>'dst port '+p+' packets '+counts[i]).join('\n')+'\nWhich destination port accounts for the most bytes?',ports.map(String),k,counts.map(c=>c+' Pakete bei gleicher Paketgröße. Das Maximum liegt bei '+Math.max(...counts)+'.'))
 }
 case '5.2.a':{
  const v6=roll(2),h=at([33,88,190]),k=h<64?0:h<128?1:2
  const base=v6?'2001:db8:'+id+'::':'10.'+id+'.0.'
  return item('First match','Inbound ACL, source prefixes shown in CIDR notation. Destination any.\n10 deny '+base+(v6?'/122':'0/26')+'\n20 permit '+base+(v6?'/121':'0/25')+'\nSource '+base+h.toString(v6?16:10)+'. Which rule decides this TCP packet?',['10 deny','20 permit','Implicit deny'],k,[
   'Regel 10 erfasst die ersten 64 Adressen.','Regel 20 umfasst die ersten 128 Adressen. Nur die zweite Hälfte erreicht diese Regel.','Ab Offset 128 greift für TCP der implizite Ausschluss.'],v6+'-'+k)
 }
 case '6.6':{
  const sec=at([60,120,300]),tag='CHECK'+id
  return {code,seed,title:'EEM',pattern:String(sec),ms:0,draft:'',text:'Enter the three IOS commands in order.',
   prompt:'From global configuration mode create applet '+tag+'. Use a repeating watchdog every '+sec+' seconds. Action 1.0 must log "'+tag+'" via syslog.',
   key:'event manager applet '+tag+';event timer watchdog time '+sec+';action 1.0 syslog msg "'+tag+'"',
   why:'Der Watchdog löst alle '+sec+' Sekunden erneut aus. Ein Countdown würde nur einmal auslösen. Die nummerierte Aktion schreibt die Meldung ins Syslog.'}
 }
 }
 throw Error('Unknown generator '+code)
}
const newCodes=[...new Set([{"1":"1.1.a","5":"1.3.a","13":"2.3.a","14":"3.1.a","15":"3.1.b","18":"3.2.a","20":"3.2.b","22":"3.2.d","26":"3.3.d","28":"4.1","29":"4.2","60":"6.6"},{"5":"1.3.a","11":"2.2.b","12":"2.3.a","13":"2.3.b","14":"3.1.a","16":"3.1.b","19":"3.2.a","21":"3.2.b","23":"3.2.d","27":"3.3.d","28":"4.2","34":"5.2.a"},{"1":"1.1.a","5":"1.3.a","12":"2.2.b","13":"2.3.a","14":"3.1.a","18":"3.2.a","20":"3.2.b","23":"3.2.d","27":"3.3.d","28":"4.1","29":"4.2","34":"5.2.a"},{"4":"1.2.b","12":"2.2.b","13":"2.3.a","14":"3.1.a","15":"3.1.b","18":"3.2.a","19":"3.2.b","23":"3.2.d","27":"3.3.d","29":"4.2","34":"5.2.a","60":"6.6"},{"4":"1.2.b","5":"1.3.a","13":"2.3.a","14":"3.1.a","15":"3.1.b","17":"3.2.a","18":"3.2.b","21":"3.2.d","25":"3.3.d","28":"4.1","29":"4.2","34":"5.2.a"},{"4":"1.2.b","5":"1.3.a","13":"2.3.a","14":"3.1.a","15":"3.1.b","17":"3.2.a","18":"3.2.b","22":"3.2.d","26":"3.3.d","28":"4.1","34":"5.2.a","60":"6.6"}].flatMap(r=>Object.values(r)))]

// Keep the classic exams available. Draw an unseen case for each selected
// slot in the timed edition, avoiding previously used decision patterns first.


// Each row couples three candidate actions with diagnostic observations.
// The selected branch changes the required intervention, not only a number.
const extraSlots=[{"2":"1.1.b","3":"1.2.a","23":"3.3.a","36":"5.3","38":"5.4.b","43":"6.4"},{"6":"1.3.b","9":"2.1.c","30":"4.4","32":"5.1.a","37":"5.4.a","45":"6.7"},{"3":"1.2.a","24":"3.3.a","30":"4.3","38":"5.4.b","39":"5.4.c","45":"6.7"},{"6":"1.3.b","10":"2.1.c","30":"4.3","32":"5.1.a","39":"5.4.c","43":"6.4"},{"2":"1.1.b","22":"3.3.a","30":"4.4","37":"5.4.a","41":"5.3","45":"6.7"},{"3":"1.2.a","6":"1.3.b","29":"4.3","37":"5.4.a","39":"5.4.c","43":"6.4"}]
const liveSlots=currentSlots.map((r,i)=>({...r,...extraSlots[i]}))
const advanced={
'1.1.b':[
 'Gateway continuity','VIP active on A (priority @), B priority 100 with preemption. Track decrement #. Which outcome follows after the WAN fails?',
 ['B preempts A after the priority drop','A retains its original priority','A loses priority but B cannot serve the LAN'],
 ['A tracks the WAN. Both LANs up.','Only the healthy LAN is tracked. Both LANs up.','A tracks the WAN. B LAN is down.'],
 ['Der Abzug senkt A unter 100. Der betriebsbereite Partner darf übernehmen.','Ohne passenden Tracking-Ausfall bleibt die Priorität höher als 100.','Eine höhere Priorität ersetzt keine aktive Verbindung zum Client-LAN.']],
'1.2.a':[
 'Branch onboarding','Site @ cannot reach production. Which function should be restored first?',
 ['Validator orchestration','Controller OMP service','Edge data tunnel'],
 ['Bootstrap has no controller list. Validator connection times out.','Bootstrap complete. Control links up but all OMP sessions down.','Expected OMP routes installed. BFD down on the only encrypted path.'],
 ['Ohne initialen Kontakt fehlen die vermittelten Verbindungsdaten.','OMP verteilt Steuerinformationen nach dem Bootstrap.','Installierte Präfixe reichen bei ausgefallenem Transportpfad nicht.']],
'1.3.b':[
 'Campus coexistence','Building @ migrates in stages. What meets the stated legacy requirement?',
 ['Layer 2 border handoff','Routed border handoff without leaking','Filtered route exchange through a fusion device'],
 ['Keep the same subnet and broadcast domain across the migration boundary.','Connect one VN to one external routed domain. No shared services or other VNs.','Share one external DNS subnet across isolated VNs with no general client transit.'],
 ['Der Erhalt der Broadcast-Domäne verlangt eine Layer-2-Kopplung.','Ein einzelner Routingbereich benötigt keinen Austausch zwischen VRFs.','Selektiver Austausch begrenzt die Freigabe zwischen getrennten Routingtabellen.']],
'2.1.c':[
 'Virtual switching','Guest @ needs VLAN #. Which layer requires correction?',
 ['Guest port group','Physical trunk allowed list','Virtual uplink binding'],
 ['Guest assigned to VLAN @. Uplink up and both VLANs allowed.','Guest tagged correctly. Uplink up. Only VLAN @ permitted upstream.','Guest tagged correctly. Both VLANs allowed. No physical NIC attached to the virtual switch.'],
 ['Die Portgruppe legt die lokale VLAN-Zuordnung fest.','Die Freigabeliste muss das zu transportierende VLAN enthalten.','Ohne physische Bindung endet der Pfad am virtuellen Switch.']],
'3.3.a':[
 'Time service','Station @ must meet the stated clock behavior. Which mechanism fits?',
 ['NTP client with authenticated server','PTP boundary clock','PTP transparent clock'],
 ['Use authenticated UDP/123 polling. No precision hardware available.','Synchronize upstream as a PTP receiver and regenerate timing downstream as a source.','Forward PTP packets while accounting for residence time in the correction field.'],
 ['UDP 123 gehört zu NTP. Authentisierung prüft die Quelle.','Die Boundary Clock beendet und erzeugt getrennte Zeitsitzungen.','Die Transparent Clock korrigiert die Verweilzeit ohne neue Zeitquelle.']],
'4.3':[
 'Mirror delivery','Capture full frames from Gi1/0/$. Choose the simplest supported mechanism with no extra transport.',
 ['Local SPAN','RSPAN','ERSPAN'],
 ['Analyzer on a free local port. No remote transport.','Analyzer three switches away on an isolated Layer 2 trunk path. No routed connectivity.','Analyzer across an IP-only backbone. No VLAN continuity.'],
 ['Eine lokale Kopie braucht keinen Transporttunnel.','Das dedizierte Transport-VLAN überbrückt mehrere Switches.','GRE trägt die Kopien über das geroutete Netz.']],
'4.4':[
 'Tracked default','Operation @ probes the primary ISP. Track # controls the primary default. Which action fixes the observed issue?',
 ['Schedule the operation','Bind the track to the correct SLA','Pin the probe to its primary next hop'],
 ['Track references @. Operation pending, no start time configured.','Operation @ running, timeout. Track references unrelated successful operation #.','Track references @. Probe alternates between timeout via primary and success via backup after withdrawal.'],
 ['Ohne Startzeit entstehen keine Messungen.','Die Objektnummern dürfen abweichen, entscheidend ist die Referenz auf die richtige Operation.','Ein stabiler Testpfad verhindert Rückkopplung über die Ersatzroute.']],
'5.1.a':[
 'Management access','User ops@ exists with a local secret. SSH keys are valid. AAA is off. What change enables SSH with local login while excluding Telnet?',
 ['Use login local for VTY authentication','Limit VTY transport to SSH','Permit the management source in the VTY access-class'],
 ['VTY accepts SSH only, uses line password login. No access-class.','VTY uses login local, transport input telnet. No access-class.','VTY uses login local and SSH only. Inbound access-class denies the management subnet.'],
 ['Login local aktiviert die Benutzerdatenbank.','Die Transportliste entscheidet über SSH und Telnet.','Der Quellfilter greift vor einer erfolgreichen Benutzeranmeldung.']],
'5.3':[
 'API trust boundary','Request @ uses HTTPS. Which remediation addresses the earliest confirmed failure?',
 ['Correct the trusted server name','Renew the expired access token','Grant only the required read scope'],
 ['Trusted CA. Hostname does not match SAN. No HTTP exchange.','Certificate valid. HTTP 401 invalid_token, exp was # seconds ago.','Certificate and token valid. HTTP 403 insufficient_scope on inventory GET.'],
 ['Die Serveridentität muss vor dem HTTP-Austausch stimmen.','Ein abgelaufener Nachweis kann nicht mehr authentisieren.','Gültige Identität und fehlende Rechte verlangen eine gezielte Autorisierung.']],
'5.4.a':[
 'Threat response','Incident @ requires the specified enforcement point. Which control is appropriate?',
 ['Protective DNS resolver','Inline IPS','Isolated malware analysis'],
 ['Prevent known malicious domains from resolving before TCP starts.','Drop matching exploit packets on a transit link without installing endpoint agents.','Observe the behavior of an unknown attachment in a disposable environment before delivery.'],
 ['DNS-Filter greifen vor dem Verbindungsaufbau.','Ein Inline-System kann Pakete im Durchgang verwerfen.','Eine isolierte Laufzeitumgebung erlaubt die Beobachtung unbekannter Dateien.']],
'5.4.b':[
 'Admission policy','Endpoint @ reached the access switch. What should resolve the current block?',
 ['Correct device profiling','Remediate endpoint posture','Refresh applied policy through CoA'],
 ['Verified printer classified as a phone. Profiling attributes are stale.','Identity verified. Patch level # days below minimum. Quarantine active.','Remediation complete. Policy now permits access but the old session still carries quarantine.'],
 ['Profiling bestimmt den Gerätetyp und beeinflusst die Regelauswahl.','Der fehlende Patch verhindert die Freigabe trotz gültiger Identität.','CoA aktualisiert die Sitzung nach der Neubewertung.']],
'5.4.c':[
 'Firewall path','Flow @ should pass policy. Which correction addresses the evidence?',
 ['Restore symmetric stateful forwarding','Adjust application policy for the required app','Repair TLS inspection trust'],
 ['SYN crossed firewall A. SYN-ACK reaches independent B with no session.','TLS inspection successful. App correctly identified. Explicit application deny contradicts approved exception.','Application allowed. Managed client rejects the authorized inspection CA before data transfer.'],
 ['Der Rückweg benötigt die vorhandene Sitzung.','Bei korrekter Erkennung entscheidet die Anwendungsregel.','Der verwaltete Client benötigt die geprüfte Vertrauenskette der genehmigten Inspektion.']],
'6.4':[
 'Controller workflow','Job @ targets a managed inventory. Which action is justified now?',
 ['Poll the returned task reference','Follow the continuation link','Inspect the terminal failure detail before retrying'],
 ['POST accepted, taskId @, state RUNNING.','GET successful, page size $, next link present.','Task @ complete, isError true, failureReason supplied.'],
 ['Annahme und Abschluss sind getrennte Schritte.','Eine Folgeseite gehört zum vollständigen Inventar.','Ein fehlgeschlagener Auftrag verlangt zunächst Ursachenanalyse.']],
'6.7':[
 'Orchestration constraints','Fleet @ has # nodes. Which execution model fits?',
 ['Agentless push','Resident agent with cached policy','Agent pull from central policy service'],
 ['No new persistent software allowed. Controller can initiate SSH.','Nodes must enforce last known state during prolonged isolation. Local daemon permitted.','No inbound sessions allowed. Installed clients must periodically retrieve new policy over outbound HTTPS.'],
 ['SSH vom Controller braucht keinen zusätzlichen dauerhaften Dienst.','Bei Trennung muss ein lokaler Prozess die gespeicherte Vorgabe anwenden.','Ein ausgehender Abruf verteilt Änderungen auch ohne eingehenden Verwaltungszugriff.']]
}
function generateCurrent(code,seed){
 if(!advanced[code])return generate(code,seed)
 const [title,question,options,obs,reasons]=advanced[code]
 const n=101+seed%49,k=Math.floor(seed/49)%3
 const fill=s=>s.replaceAll('@',n).replaceAll('#',n-85).replaceAll('$',1+seed%46)
 const idx=[k,(k+1)%3,(k+2)%3]
 return {code,title,seed,pattern:String(k),prompt:fill(question+'\n'+obs[k]),text:'Choose the best answer.',
  answer:0,opts:idx.map(i=>options[i]),order:shuffle([0,1,2]),ms:0,why:reasons[k],
  rationale:idx.map(i=>i===k?reasons[k]:'Diese Option passt zu folgendem anderen Befund. '+reasons[i])}
}


// Edition 8 adds two slots per form. Previous seed mappings remain immutable.
const examSlots=liveSlots.map((row,i)=>({...row,58:'6.2',...[
 {9:'2.1.a'},{2:'1.1.b'},{9:'2.1.b'},{9:'2.1.a'},{10:'2.1.b'},{10:'2.1.b'}
][i]}))
function generateExam(code,seed){
 if(!['6.2','2.1.a','2.1.b'].includes(code))return generateCurrent(code,seed)
 const n=10+seed%170,k=(seed>>>12)%4,enabled=!!(seed&256)
 const common={code,seed,pattern:String(k),ms:0,generated:true}
 if(code==='6.2'){
  const name='BR'+n,mtu=1400+n%100,vlans=[n,n+10],speed=n*100
  const [prompt,key,why]=[
   ['Create an object with key devices containing a one-element array. Its object has hostname "'+name+'", boolean managed '+enabled+' and numeric id '+n+'.',
    {devices:[{hostname:name,managed:enabled,id:n}]},'devices enthält eine Liste. Die ID ist numerisch und managed ein Wahrheitswert.'],
   ['Return a top-level array of two objects with keys vlan and name. Use numeric VLANs '+vlans.join(' then ')+' and names "voice" then "data" in that order.',
    [{vlan:n,name:'voice'},{vlan:n+10,name:'data'}],'Das Array steht auf oberster Ebene. Die Reihenfolge verbindet VLAN und Namen.'],
   ['Write an object with key interface containing an object with numeric mtu '+mtu+', description null, and allowed set to an array of the integers '+vlans.join(' then ')+'.',
    {interface:{mtu,description:null,allowed:vlans}},'description benötigt den JSON-Wert null. Die erlaubten VLANs bilden ein geordnetes Zahlenarray.'],
   ['Create an object with site "'+name+'" and policy containing an object with numeric rate '+speed+', boolean active '+enabled+' and exceptions set to an empty array.',
    {site:name,policy:{rate:speed,active:enabled,exceptions:[]}},'policy ist ein Objekt. Die Ausnahmen bleiben als leere Liste erhalten.']
  ][k]
  return {...common,title:'JSON',prompt,key:JSON.stringify(key),draft:'',why,text:'Submit valid JSON only. Include exactly the requested keys, preserving types and array order.'}
 }
 const cpu=4+seed%9,ram=4+(seed>>>9)%13,availableCpu=cpu*2+(k===1?0:2),availableRam=ram*2+(k===0?0:3)
 const [title,prompt,opts,answer,rationale]=code==='2.1.a'?
  ['Hypervisor placement','Site '+n+'. '+[
   'A virtualization kernel owns the hardware directly. Management is through a privileged VM. How is this deployed?',
   'The VM application depends on an existing desktop OS and its drivers. Which architecture is in use?',
   'The workload starts as a process in an isolated namespace and shares the host kernel. What runs the workload?',
   'The server boots a standalone hypervisor. All general-purpose operating systems run as guests. Which architecture is in use?'
  ][k],['Type 1 hypervisor','Type 2 hypervisor','OS-level container'],[0,1,2,0][k],
  ['Typ 1 kontrolliert die Hardware direkt. Eine separate Verwaltungs-VM ändert die Einordnung nicht.','Ein gehosteter Hypervisor benötigt ein vorhandenes Betriebssystem als Unterbau.','Container isolieren Prozesse und teilen sich den Kernel ihres Hosts.']]
  :['VM admission','Cluster '+n+'. A host has '+availableCpu+' dedicated cores and '+availableRam+' GiB available. Two identical VMs each reserve '+cpu+' cores and '+ram+' GiB. No overcommit. Which resource is exhausted after admission?',
  ['CPU only','Memory only','Neither resource'],[1,0,2,2][k],
  ['Es bleiben '+(availableCpu-2*cpu)+' Kerne. Nur bei null ist die CPU vollständig reserviert.','Es bleiben '+(availableRam-2*ram)+' GiB. Nur bei null ist der Speicher ausgeschöpft.','Beide Reserven müssen größer als null sein. Prüfe die freien Ressourcen nach Abzug beider VMs.']]
 const idx=[answer,...[0,1,2].filter(i=>i!==answer)]
 return {...common,pattern:String(code==='2.1.b'?answer:k),title,prompt,opts:idx.map(i=>opts[i]),answer:0,order:shuffle([0,1,2]),why:rationale[answer],rationale:idx.map(i=>rationale[i]),text:'Choose the best answer.'}
}

function timedForm(form,history=archive){
 const past=history.flatMap(e=>e.q).filter(x=>x.rationale||x.generated)
 return build(form).map(x=>{
  const code=examSlots[form][Number(x.id.slice(2))]
  if(!code)return {...x,version:8}
  if(x.code!==code)throw Error('Invalid exam mapping '+x.id)
  const seen=past.filter(p=>p.code===code)
  const counts=new Map()
  for(const p of seen)counts.set(p.pattern,1+(counts.get(p.pattern)||0))
  let best,low=Infinity
  for(let n=0;n<128;n++){
   const v=generateExam(code,crypto.getRandomValues(new Uint32Array(1))[0])
   if(seen.some(p=>p.prompt===v.prompt))continue
   const count=counts.get(v.pattern)||0
   if(count<low){best=v;low=count}
   if(!low)break
  }
  if(!best)best=generateExam(code,crypto.getRandomValues(new Uint32Array(1))[0])
  return {...best,generated:true,id:x.id,version:8}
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
