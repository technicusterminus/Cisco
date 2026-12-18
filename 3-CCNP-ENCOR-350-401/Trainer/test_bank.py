"""Second calculation path. Parse plain data, never execute embedded questions."""
import ipaddress
import json
from pathlib import Path
from urllib.parse import urlparse
import unittest

BASE = Path(__file__).parent


def read_bank(file, name):
    text = (BASE / file).read_text(encoding="utf-8-sig")
    return json.JSONDecoder().raw_decode(text.split("const " + name + "=", 1)[1].lstrip())[0]


mc = read_bank("exam-bank.js", "examBank")
exhibits = read_bank("exhibits.js", "dossiers")
charts = read_bank("practicals.js", "visuals")
chains = read_bank("practicals.js", "chains")
written = read_bank("practicals.js", "written")
sources = read_bank("review.js", "materials")


class BankAudit(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual([len(x) for x in mc], [45]*6)
        self.assertEqual((len(charts),len(chains),len(written)),(36,30,24))
        self.assertEqual(len(exhibits),30)
        codes, prompts = set(), set()
        def record(code, prompt):
            codes.add(code)
            self.assertNotIn(prompt, prompts)
            prompts.add(prompt)
            links = [urlparse(link) for link in sources[code]]
            self.assertTrue(any(link.hostname.endswith(".cisco.com") for link in links))
            self.assertTrue(all(link.scheme=="https" for link in links))
        for form in mc:
            self.assertEqual(sum(len(row)>8 for row in form),4)
            for row in form:
                record(row[0].split()[0],row[1])
                self.assertIn(len(row),[8,10,12])
                self.assertTrue(all(row))
                self.assertNotEqual(row[6],row[7])
        for code,_,prompt,*_ in charts+written:
            record(code,prompt)
        for code,prompt,*_ in chains:
            record(code,prompt)
        for code,title,evidence,items in exhibits:
            self.assertIn("\n",evidence)
            self.assertEqual(len(items),3)
            for item in items:
                self.assertEqual(len(item),7)
                self.assertEqual(len(set(item[1:4])),3)
                record(code,evidence+"\n"+item[0])
        self.assertEqual((len(prompts),len(codes)),(450,47))

    def test_python_results(self):
        answers=[json.loads(row[3]) for row in written if row[1]=="Python"]
        expected=[1400+1500, sorted([7,5]), (3+7)*2, list(range(9,0,-4)), 2**4, 3+1+7]
        self.assertEqual(answers,expected)
        self.assertEqual(int(mc[0][41][2]),sum([2,5,8,11][1:3]))
        self.assertEqual(int(mc[2][41][2]),dict(status=0).get("status",7))
        self.assertEqual(json.loads(mc[4][41][2]),["Gi1","Gi2","Gi3"][-2:])
        self.assertEqual(json.loads(mc[5][41][2]),[2*x for x in range(1,4,2)])

    def test_json(self):
        actual=[json.loads(row[3]) for row in written if row[1]=="JSON"]
        expected=[dict(hostname="R1",vlan=30,enabled=True),
                  dict(sites=[dict(id=7,tags=["edge"])]),
                  dict(name="Loopback0",addresses=[],description=None),
                  dict(policy=dict(permit=False,ports=[22,443])),
                  [{"vrf":v} for v in ("RED","BLUE")],
                  dict(interfaces=[dict(name="Gi1",speed=1000)])]
        # Distinguish true from 1 in addition to comparing structure.
        self.assertEqual(json.dumps(actual,sort_keys=True),json.dumps(expected,sort_keys=True))

    def test_network_math(self):
        self.assertEqual(mc[1][33][2], str(ipaddress.ip_network("10.0.8.64/28").hostmask))
        net=ipaddress.ip_network("10.2.4.0/23")
        self.assertEqual([ipaddress.ip_address(v) in net for v in mc[4][33][2:5]],[True,False,False])
        self.assertEqual(int(mc[2][23][2]),int("377",8).bit_count())
        self.assertEqual(mc[5][1][2],format(.01**2,'.2%'))
        self.assertEqual(mc[5][11][2],f"{1500-24} bytes")
        self.assertEqual(mc[5][31][2],"exec-timeout %d %d"%divmod(150,60))
        self.assertEqual(int(mc[0][22][2]),3+1)
        for j,expected in [(8,[3,3+8,3+8+4]),(12,[60*p//100 for p in (15,25,35)]),
                           (20,[125,110,125-25]),(32,[2,3,4]),(34,[max(v-96,0) for v in (64,128,256)])]:
            self.assertEqual([int(t.split("=")[1]) for t in charts[j][3:6]],expected)
        subnet=[ipaddress.ip_network(f"2001:db8:5:{i:x}::/64") for i in range(16,20)]
        self.assertEqual([str(n) for n in ipaddress.collapse_addresses(subnet)],[exhibits[16][3][0][1]])
        size=sum((20,8,8,14))
        self.assertEqual([int(r[1].split()[0]) for r in exhibits[11][3]],[1500-size,1500+size,1492-size])
        self.assertEqual([int(r[1].split()[0]) for r in exhibits[5][3][:2]],[80//5,23-80//5])


if __name__ == "__main__":
    unittest.main()
