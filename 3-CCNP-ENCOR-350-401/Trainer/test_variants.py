"""Recompute the graded results from the English exhibits, independently of the JS keys."""
from pathlib import Path
import ipaddress
import json
import re
import subprocess
import unittest


def number(pattern, text):
    return int(re.search(pattern, text)[1])


def expected(code, s):
    lines=s.splitlines()
    if code == "1.4":
        budget=number(r"shaper (\d+)",s)*number(r"percent (\d+)",s)//100
        return f"{number(r'offered EF ([0-9]+)',s)-budget} Mbps"
    if code == "2.2.a":
        vrf,host=re.search(r"enters (\w+) for ([0-9.]+)\. Which",s).groups()
        routes=[]
        for line in lines[:4]:
            table,net,_,port=line.split()
            network=ipaddress.ip_network(net)
            if table==vrf and ipaddress.ip_address(host) in network:
                routes.append((network.prefixlen,port))
        return max(routes)[1]
    if code == "3.1.c":
        candidates=[]
        for line in lines[2:5]:
            port,advertised,local,sender=line.split()
            candidates.append((int(advertised)+int(local),sender,port))
        return min(candidates)[2]
    if code == "3.2.c":
        candidates=[]
        for line in lines[2:5]:
            path,up,w,lp,ases,origin,med=map(str.strip,line.split("|"))
            if up=="yes":
                candidates.append((int(w),int(lp),-len(ases.split()),-"ie?".index(origin),-int(med),path))
        return max(candidates)[-1]
    if code == "3.3.b":
        target=re.search(r"targets ([0-9.:]+)\. Which",s)[1]
        return next(line.split()[2] for line in lines[1:4] if line.split()[1]==target)
    if code == "3.3.c":
        a,b=map(int,re.findall(r"priority (\d+)",s))
        a-=number(r"decrement (\d+)",s)
        return f"D2 at {b}" if b>a and "preempt enabled" in s else f"D1 at {a}"
    if code == "4.5":
        values=[line.split() for line in lines[2:5]]
        return max(values,key=lambda row:int(row[2])-int(row[1]))[0]
    if code == "4.6":
        if "read only" in s:
            return "Obtain authorized write access before editing"
        if ":candidate" in s:
            return "<edit-config> to candidate, then <commit>"
        return "<edit-config> to running"
    if code == "5.1.b":
        for i,outcome in enumerate(re.findall(r"response(?: if reached)?: (\w+)",s)):
            if outcome=="FAIL" or (outcome=="ERROR" and "no account" in s):
                return ["Rejected during authentication","Authenticated but EXEC denied"][i]
        return "EXEC shell granted"
    if code == "5.2.b":
        bits=number(r"matching MGMT: (\d+)",s)*1000-number(r"police (\d+)",s)
        return f"{bits*10//8000} kB"
    if code == "5.4.d":
        if "unauthorized" in s:
            return "Frame blocked on the link"
        src=re.search(r"if delivered: (\w+)",s)[1]
        dst=re.search(r"Destination SGT: (\d+)",s)[1]
        if f"{src} → {dst} permit TCP 443" in s:
            return "Connection request permitted"
        return "Frame reaches enforcement and is denied"
    if code == "6.1":
        ports=json.loads(lines[1].split("'")[1])["ports"]
        limit=number(r"if loss >=? (\d+)",s)
        if "loss > " in s:
            limit+=1
        base=number(r"get\('loss', (\d+)",s)
        extra=number(r"append\(loss \+ (\d+)",s)
        values=[port["stats"].get("loss",base) for port in ports if port["up"]]
        return str(sum(v+extra for v in values if v>=limit))
    if code == "6.3":
        field=re.search(r"field (\w+) within",s)[1]
        if f'key "{field}"' in s:
            return "Identity of the list entry"
        decl=next(line for line in lines if f"leaf {field} " in line)
        return "Operational state only" if "config false" in decl else "Writable non-key configuration"
    if code == "6.5":
        return {"202":"Poll the supplied task resource until terminal state",
                "200":"Investigate device reachability before resubmitting the failed operation",
                "412":"Read the current resource and reconcile the change before a conditional retry"}[lines[1].split()[1]]
    raise AssertionError(code)



def verify_extension(code, s):
    lines=s.splitlines()
    if code=="1.1.a":
        rates=sorted(map(int,re.findall(r"Path \d   (\d+) Gbps",s)))
        delta=sum(rates[:2])-number(r"demand (\d+)",s)
        return {0:"Exactly at capacity",1:"1 Gbps spare",-1:"1 Gbps short"}[delta]
    if code=="1.2.b":
        latency,loss=map(int,re.findall(r"\d+",lines[1]))
        valid=[p for p,ms,pct in re.findall(r"(\w+)  (\d+) ms   (\d+)%",s)
               if int(ms)<=latency and int(pct)<=loss]
        assert len(valid)==1
        return valid[0]
    if code=="1.3.a":
        if lines[0][-2]!=lines[1][-1]:
            return "Stale control-plane registration"
        return "Stale remote mapping despite correct registration" if lines[1][-1]!=lines[2][-1] else "Missing reachability to the correct locator"
    if code=="2.2.b":
        mtu,gre,esp,*extra=map(int,re.findall(r"(\d+) bytes",s))
        return f"{mtu-gre-esp-sum(extra)} bytes"
    if code=="2.3.a":
        return "Proxy ITR" if "non-LISP" in s else "Map Resolver" if "Map-Request" in s else "Proxy ETR"
    if code=="2.3.b":
        left,right=re.findall(r"VNI (\d+)",s)
        vlan=number(r"local VLAN (\d+)",s)
        return ["192.0.2.2",f"Deliver on VLAN {vlan}" if left==right else "No mapped VLAN at B"]
    if code=="3.1.a":
        return "Missing VLAN database entry" if "absent" in s else "STP alternate role" if "discarding" in s else "Allowed-list exclusion"
    if code=="3.1.b":
        if not re.search(r"active |desirable ",lines[1]+' '+lines[2]):
            return "Gi2 only"
        return "Both members" if lines[1].split()[-2]==lines[3].split()[-2] else "Gi1 only"
    if code=="3.2.a":
        return next(l.split()[0] for l in lines[1:4] if int(l.split()[2])<number(r"distance (\d+)",s))
    if code=="3.2.b":
        a,b=[l.split()[2:] for l in lines[1:3]]
        return "Area ID" if a[0]!=b[0] else "Hello and dead intervals" if a!=b else "Neither setting"
    if code=="3.2.d":
        host=ipaddress.ip_address(lines[-1].split()[2])
        return next((l.split()[-1] for l in lines[1:3] if host in ipaddress.ip_network(l.split()[3])), "192.0.2.3")
    if code=="3.3.d":
        src=ipaddress.ip_address(s.split("(")[1].split(",")[0])
        return max((n.prefixlen,l.split()[-1]) for l in lines[1:4] if src in (n:=ipaddress.ip_network(l.split()[0])))[1]
    if code=="4.1":
        return "Destination reached" if "echo reply" in s else "Explicit administrative rejection" if "!A" in s else "No final response or explicit rejection observed"
    if code=="4.2":
        return max(lines[1:4],key=lambda l:int(l.split()[-1])).split()[2]
    if code=="5.2.a":
        src=ipaddress.ip_address(lines[-1].split()[1].rstrip("."))
        return next((" ".join(l.split()[:2]) for l in lines[1:3] if src in ipaddress.ip_network(l.split()[2])), "Implicit deny")
    if code=="6.6":
        tag=re.search(r'applet (\w+)',s)[1]
        delay=number(r"every (\d+)",s)
        return f'event manager applet {tag};event timer watchdog time {delay};action 1.0 syslog msg "{tag}"'
    raise AssertionError(code)

class Verify(unittest.TestCase):
    def test_exhibits(self):
        script="""const shuffle=a=>a
        """+Path(__file__).with_name("variants.js").read_text(encoding="utf-8-sig")+"""
        for(const code of new Set(exhibitSlots.flatMap(v=>Object.values(v)))){
          for(let n=1;n<=512;n++){
            const x=variant(code,Math.imul(n,2654435761)>>>0)
            console.log(JSON.stringify([code,x.prompt,x.opts,x.rationale,x.pattern]))
          }
        }"""
        output=subprocess.check_output(["node","-"],input=script,encoding="utf8")
        patterns=set()
        for line in output.splitlines():
            code,prompt,answers,feedback,pattern=json.loads(line)
            self.assertEqual(expected(code,prompt),answers[0],prompt)
            self.assertEqual(len(set(answers)),3)
            self.assertEqual(len(set(feedback)),3)
            patterns.add((code,pattern))
        self.assertEqual(len(output.splitlines()),7168)
        self.assertEqual(len(patterns),75)



    def test_extension(self):
        script="""const shuffle=a=>a
        """+Path(__file__).with_name("variants.js").read_text(encoding="utf-8-sig")+"""
        for(const code of newCodes){
          for(let i=1;i<=512;i++){
            const x=generate(code,Math.imul(i,2654435761)>>>0)
            console.log(JSON.stringify(x))
          }
        }"""
        output=subprocess.check_output(["node","-"],input=script,encoding="utf8")
        patterns=set()
        for line in output.splitlines():
            x=json.loads(line)
            patterns.add((x["code"],x["pattern"]))
            result=x.get("key")
            if "opts" in x:
                self.assertEqual(len(x["opts"]),len(set(x["opts"])))
                self.assertEqual(len(x["opts"]),len(x["rationale"]))
                result=[x["opts"][i] for i in x["multi"]] if "multi" in x else x["opts"][x["answer"]]
            self.assertEqual(verify_extension(x["code"],x["prompt"]),result,x["prompt"])
        self.assertEqual(len(output.splitlines()),8192)
        self.assertEqual(len(patterns),65)


    def test_decisions(self):
        # Reconstruct the expected intervention from evidence, without pattern numbers.
        keys = {
            '1.1.b': [('B LAN is down','A loses priority'),('healthy LAN','A retains'),('WAN. Both LANs up','B preempts')],
            '1.2.a': [('Bootstrap has no','Validator'),('OMP sessions down','Controller'),('BFD down','Edge')],
            '1.3.b': [('same subnet','Layer 2'),('one external routed domain','Routed'),('DNS subnet','Filtered')],
            '2.1.c': [('Guest assigned','Guest port'),('Only VLAN','Physical'),('No physical NIC','Virtual uplink')],
            '3.3.a': [('UDP/123','NTP'),('regenerate','PTP boundary'),('residence time','PTP transparent')],
            '4.3': [('free local port','Local'),('Layer 2 trunk','RSPAN'),('IP-only','ERSPAN')],
            '4.4': [('no start','Schedule'),('unrelated','Bind'),('alternates','Pin')],
            '5.1.a': [('line password','Use login'),('input telnet','Limit VTY'),('denies','Permit the management')],
            '5.3': [('SAN','Correct'),('401','Renew'),('403','Grant')],
            '5.4.a': [('domains','Protective'),('exploit packets','Inline'),('unknown attachment','Isolated')],
            '5.4.b': [('printer','Correct'),('Patch level','Remediate'),('old session','Refresh')],
            '5.4.c': [('SYN-ACK','Restore'),('Explicit application deny','Adjust'),('rejects','Repair')],
            '6.4': [('RUNNING','Poll'),('next link','Follow'),('isError true','Inspect')],
            '6.7': [('No new','Agentless'),('isolation','Resident'),('outbound HTTPS','Agent pull')]
        }
        script="const shuffle=a=>a\n"+Path(__file__).with_name("variants.js").read_text(encoding="utf-8-sig")+"""
        for(const c of Object.keys(advanced)){
          for(let i=0;i<512;i++)console.log(JSON.stringify(generateCurrent(c,Math.imul(i,2654435761)>>>0)))
        }"""
        output=subprocess.check_output(["node","-"],input=script,encoding="utf8")
        seen=set()
        for line in output.splitlines():
            x=json.loads(line)
            question,obs=x["prompt"].splitlines()
            code=x["code"]
            if code=='1.1.b':
                p,d=(number(r'priority (\d+)',question),number(r'decrement (\d+)',question))
                self.assertTrue(p>100 and p-d<100)
            chosen=[prefix for part,prefix in keys[code] if part in obs]
            self.assertEqual(len(chosen),1,obs)
            self.assertTrue(x["opts"][x["answer"]].startswith(chosen[0]),x)
            self.assertEqual(len(set(x["rationale"])),3)
            self.assertEqual(len(set(x["opts"])),3)
            seen.add((code,chosen[0]))
        self.assertEqual(len(output.splitlines()),7168)
        self.assertEqual(len(seen),42)


    def test_virtualization_and_json(self):
        script="const shuffle=a=>a\n"+Path(__file__).with_name("variants.js").read_text(encoding="utf-8-sig")+"""
        for(const code of ['2.1.a','2.1.b','6.2']){
          for(let j=0;j<512;j++)console.log(JSON.stringify(generateExam(code,Math.imul(j,2654435761)>>>0)))
        }"""
        output=subprocess.check_output(["node","-"],input=script,encoding="utf8")
        seen=set()
        for line in output.splitlines():
            x=json.loads(line)
            seen.add((x["code"],x["pattern"]))
            p=x["prompt"]
            if x["code"]=="2.1.a":
                result="Type 2 hypervisor" if "desktop OS" in p else "OS-level container" if "namespace" in p else "Type 1 hypervisor"
                self.assertEqual(result,x["opts"][x["answer"]])
            elif x["code"]=="2.1.b":
                _,cores,mem,c,r=map(int,re.findall(r"\d+",p))
                self.assertTrue(cores>=2*c and mem>=2*r)
                result="CPU only" if cores==2*c else "Memory only" if mem==2*r else "Neither resource"
                self.assertEqual(result,x["opts"][x["answer"]])
            else:
                nums=list(map(int,re.findall(r"\d+",p)))
                if "devices" in p:
                    obj={"devices":[{"hostname":"BR"+str(nums[0]),"managed":"managed true" in p,"id":nums[1]}]}
                elif "top-level array" in p:
                    obj=[{"name":a,"vlan":n} for a,n in zip(["voice","data"],nums)]
                elif "mtu" in p:
                    obj={"interface":{"mtu":nums[0],"description":None,"allowed":nums[1:]}}
                else:
                    obj={"site":"BR"+str(nums[0]),"policy":{"rate":nums[1],"active":"active true" in p,"exceptions":[]}}
                self.assertEqual(json.dumps(obj,sort_keys=True),json.dumps(json.loads(x["key"]),sort_keys=True))
        self.assertEqual(len(output.splitlines()),1536)
        self.assertEqual(len(seen),11)

if __name__=="__main__":
    unittest.main()
