"""Teil D: Startdateien aktuell, Verkabelung und Adressen stimmig, Rechenwerte der Lösungen nachgerechnet."""
import heapq, ipaddress, os, re
import pytest, yaml
import build_ausbau as b

DATEIEN = list(b.alle())


@pytest.mark.parametrize("ziel,inhalt", DATEIEN, ids=[os.path.relpath(z, b.CML) for z, _ in DATEIEN])
def test_startdatei(ziel, inhalt):
    assert b.lies(ziel) == inhalt
    doc = yaml.safe_load(inhalt)
    knoten = {n["id"]: n for n in doc["nodes"]}
    enden = [(l[f"n{k}"], l[f"i{k}"]) for l in doc["links"] for k in (1, 2)]
    assert len(enden) == len(set(enden))
    adressen = {}
    for n in doc["nodes"]:
        namen = {i["label"]: i["id"] for i in n["interfaces"]}
        iface = None
        for zeile in (n.get("configuration") or "").splitlines():
            if not zeile.startswith(" "):
                iface = zeile[10:] if zeile.startswith("interface ") else None
            m = re.match(r" ip address (\S+) (\S+)$", zeile)
            if m and iface in namen:
                adressen[n["id"], namen[iface]] = ipaddress.ip_interface("/".join(m.groups()))
    for l in doc["links"]:
        assert l["i1"] in {i["id"] for i in knoten[l["n1"]]["interfaces"]}
        paar = [adressen.get((l[f"n{k}"], l[f"i{k}"])) for k in (1, 2)]
        if all(paar):
            assert paar[0].network == paar[1].network and paar[0] != paar[1], l["label"]
    assert "<details>" not in doc["lab"]["notes"]


def test_grundlagen():
    for quelle, port in (("topology.yaml", "GigabitEthernet"), ("topology-iol.yaml", "Ethernet")):
        doc = yaml.safe_load(b.baue_grundlagen(quelle)[1])
        assert [n["label"] for n in doc["nodes"]] == ["R1", "R2", "R3"] and len(doc["links"]) == 2
        cfg = {n["label"]: n["configuration"] for n in doc["nodes"]}
        assert not any("router bgp" in c or "10.24." in c or "10.34." in c or "203.0.113" in c for c in cfg.values())
        for name, p, ip in (("R1", "0/0", "10.12.0.1"), ("R1", "0/1", "10.13.0.1"), ("R2", "0/0", "10.12.0.2"), ("R3", "0/0", "10.13.0.2")):
            assert f"interface {port}{p}\n ip address {ip} 255.255.255.252\n no shutdown" in cfg[name]
    pfad = b.ordner("03")
    for datei in ("GRUNDLAGEN.md", "solutions/GRUNDLAGEN.md"):
        voll = os.path.join(pfad, datei)
        for ziel in re.findall(r"\]\(([^)#]+)\)", b.lies(voll)):
            assert os.path.exists(os.path.join(os.path.dirname(voll), ziel)), (datei, ziel)


def dijkstra(kanten, start):
    dist, heap = {start: 0}, [(0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        for x, y, c in kanten:
            if x == u and d + c < dist.get(y, 10**9):
                dist[y] = d + c
                heapq.heappush(heap, (d + c, y))
    return dist


@pytest.mark.parametrize("l1,l2,lan,metrik", [(1, 1, 1, 2), (100, 100, 1, 101), (100, 100, 100, 200),
                                              (100, 200, 100, 200), (None, 200, 100, 300), (1000, 200, 100, 300)])
def test_ospf_metrik(l1, l2, lan, metrik):
    kanten = [("R1", "R2", c) for c in (l1, l2) if c] + [("R2", "LAN", lan)]
    assert dijkstra(kanten, "R1")["LAN"] == metrik


@pytest.mark.parametrize("direkt,gewinner", [(20000, "SW1"), (40000, "SW1"), (40001, "SW2"), (50000, "SW2")])
def test_mst_pfad(direkt, gewinner):
    wege = [(direkt, 4096, "SW1"), (40000, 8192, "SW2"), (40000, 32768, "SW4")]  # Kosten, Priorität des Senders
    assert min(wege)[2] == gewinner


def test_links():
    for num in b.AUSBAU:
        pfad = b.ordner(num)
        for datei in ("AUSBAU.md", "solutions/AUSBAU.md", "README.md"):
            text = b.lies(os.path.join(pfad, datei))
            for ziel in re.findall(r"\]\(([^)#]+)[^)]*\)", text):
                if not ziel.startswith("http"):
                    assert os.path.exists(os.path.join(os.path.dirname(os.path.join(pfad, datei)), ziel)), (datei, ziel)
        assert "AUSBAU.md" in b.lies(os.path.join(pfad, "README.md"))
