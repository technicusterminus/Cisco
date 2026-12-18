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


if __name__=="__main__":
    unittest.main()
