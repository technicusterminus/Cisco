def lo(n, addr, mask="255.255.255.0"):
    return f"interface Loopback{n}\n ip address {addr} {mask}"


def gi(n, addr):
    return f"interface GigabitEthernet0/{n}\n ip address {addr} 255.255.255.252\n no shutdown"


def bgp(asn, rid, peers, nets=(), extra=()):
    out = [f"router bgp {asn}", f" bgp router-id {rid}", " bgp log-neighbor-changes"]
    for ip, ras in peers:
        out += [f" neighbor {ip} remote-as {ras}", f" neighbor {ip} send-community"]
    out += [f" network {n}" for n in nets] + list(extra)
    return "\n".join(out)


COMM = "ip bgp-community new-format"

LAB = dict(
    cml_title="Route-Maps · BGP-Policy mit Communities",
    slug="38-RouteMap-BGP-Policy", num="38",
    title="Route-Maps als BGP-Policy: Communities, continue und Filter in beide Richtungen", minutes=110, level="schwer",
    summary=("Lab 03 zeigt AS-Path-Prepending und Local Preference, Lab 26 reicht Communities über einen Route "
             "Reflector weiter. Hier baust du am Rand eines Dual-Homed-Standorts eine vollständige Policy aus "
             "Route-Maps: Eingehend werten Communities des Ziel-AS die Pfadwahl, zu lange Präfixe werden verworfen und "
             "jede Route bekommt eine Herkunftsmarke. Ausgehend verhindert eine AS-Path-Liste, dass der Standort zum "
             "Transit wird. Dabei lernst du `continue`, `set community … additive` und warum eine halb fertige "
             "Route-Map sofort alles abschneidet."),
    goals=["Eine BGP-Route-Map eingehend und ausgehend an einen Nachbarn binden und mit Soft Reset wirksam machen.",
           "Mit `match community` auf Communities eines fremden AS reagieren und die Local Preference setzen.",
           "Mit `continue` nach einem Treffer eine weitere Sequenz auswerten lassen und `additive` bei `set community` begründen.",
           "Mit `ip as-path access-list … ^$` nur eigene Netze ankündigen und einen Transit-Leck erkennen.",
           "Vorhersagen, was eine Route-Map tut, die nur aus einer `deny`-Sequenz besteht."],
    tags=[("3.2.c", "Direktes eBGP", 61)],
    diagram="""
                      ISP-A  R2 (AS 65100)
                Gi0/0 /                    \\ Gi0/1
         Gi0/0       /                      \\       Gi0/0
  R1 (AS 65001)                               R4 (AS 65300)
  Lo1 192.0.2.0/24                            Lo1 100.64.10.0/24  (65300:10)
  Lo2 198.51.100.0/24                         Lo2 100.64.20.0/24  (65300:20)
         Gi0/1       \\                      /       Gi0/1     Lo3 100.64.30.128/25
                Gi0/0 \\                    / Gi0/1             Lo4 203.0.113.0/24
                      ISP-B  R3 (AS 65200)
""",
    nets=[("R1 Gi0/0 – R2 Gi0/0", "10.0.12.0/30 (.1/.2), eBGP 65001–65100"),
          ("R1 Gi0/1 – R3 Gi0/0", "10.0.13.0/30 (.1/.2), eBGP 65001–65200"),
          ("R2 Gi0/1 – R4 Gi0/0", "10.0.24.0/30 (.1/.2), eBGP 65100–65300"),
          ("R3 Gi0/1 – R4 Gi0/1", "10.0.34.0/30 (.1/.2), eBGP 65200–65300"),
          ("R1 Loopback1, 2", "192.0.2.1/24, 198.51.100.1/24 (eigene Netze)"),
          ("R4 Loopback1 bis 4", "100.64.10.1/24, 100.64.20.1/24, 100.64.30.129/25, 203.0.113.1/24")],
    topo_text=("Loopback0: R1 10.255.0.1 bis R4 10.255.0.4. Alle vier eBGP-Sitzungen laufen bereits, alle Router "
               "senden Communities. R4 markiert 100.64.10.0/24 mit `65300:10` („bitte über AS 65100“) und "
               "100.64.20.0/24 mit `65300:20` („bitte über AS 65200“). Du konfigurierst nur R1.\n\n"
               "**Vorgaben, die am Ende gelten sollen:**\n\n"
               "1. R1 kündigt beiden Providern nur 192.0.2.0/24 und 198.51.100.0/24 an, niemals fremde Netze.\n"
               "2. 198.51.100.0/24 wird bei ISP-B zweimal zusätzlich mit 65001 verlängert und kommt deshalb bevorzugt über ISP-A herein.\n"
               "3. R1 nimmt von beiden Providern keine Präfixe an, die länger als /24 sind.\n"
               "4. Trägt eine Route von ISP-A die Community 65300:10, bekommt sie Local Preference 200. Dasselbe gilt für 65300:20 von ISP-B.\n"
               "5. Jede angenommene Route trägt zusätzlich die Herkunftsmarke `65001:100` (ISP-A) oder `65001:200` (ISP-B). Vorhandene Communities bleiben erhalten."),
    steps=[
        dict(t="Ausgangslage erfassen.", body="Prüfe auf R1 `show ip bgp summary` und `show ip bgp`. Lies `show ip bgp 100.64.10.0`.",
             check="Beide Sitzungen sind `Established`. Jedes Netz von R4 steht zweimal in der Tabelle, auch 100.64.30.128/25. Beim Pfad zu 100.64.10.0/24 steht `Community: 65300:10`, die Local Preference ist 100.",
             think="Woran entscheidet R1 im Moment, welcher der beiden Pfade gleicher Länge der beste ist?"),
        dict(t="Das Transit-Leck finden.", body="Lies auf R2 und auf R3 `show ip bgp regexp ^65001_[0-9]`.",
             predict="Sieht mindestens einer der Provider Netze von R4 mit dem Pfad über R1?",
             check="Ja. Mindestens ein Provider zeigt Netze aus 100.64.0.0/16 oder 203.0.113.0/24 mit einem Pfad wie `65001 65100 65300`. R1 verhält sich wie ein Transit-AS.",
             think="Warum ist das für einen Kundenstandort gefährlich, auch wenn die Provider den längeren Pfad vermutlich nicht nutzen?"),
        dict(t="Nur eigene Netze ankündigen.", body="Vorgabe 1. Lege `ip as-path access-list 1 permit ^$` an. Lege die Route-Map `TO-A` mit Sequenz 10 `permit` und `match as-path 1` an, ebenso `TO-B` mit Sequenz **20** `permit` und `match as-path 1`. Binde sie mit `neighbor 10.0.12.2 route-map TO-A out` und `neighbor 10.0.13.2 route-map TO-B out` an und führe `clear ip bgp * soft out` aus.",
             check="`show ip bgp neighbors 10.0.12.2 advertised-routes` und dasselbe für 10.0.13.2 nennen nur 192.0.2.0/24 und 198.51.100.0/24. Auf R2 und R3 liefert `show ip bgp regexp ^65001_[0-9]` nichts mehr.",
             think="Was bedeutet der reguläre Ausdruck `^$`, und warum passt er genau auf die eigenen Netze?"),
        dict(t="Ausgehend verlängern.", body="Vorgabe 2. Lege `ip prefix-list OWN-198 seq 5 permit 198.51.100.0/24` an und ergänze in `TO-B` die Sequenz 10 `permit` mit `match ip address prefix-list OWN-198` und `set as-path prepend 65001 65001`. Danach `clear ip bgp 10.0.13.2 soft out`.",
             predict="Über welchen Provider erreicht R4 jetzt 198.51.100.0/24, und über welchen 192.0.2.0/24?",
             check="R4: `show ip bgp 198.51.100.0` nennt als besten Pfad `65100 65001`, der zweite Pfad lautet `65200 65001 65001 65001`. Für 192.0.2.0/24 sind beide Pfade zwei AS lang.",
             think="Sequenz 10 prüft nur die Prefix-Liste, nicht die AS-Path-Liste. Wann könnte das zu einem Leck führen?"),
        dict(t="Eine Route-Map, die nur verbietet.", body="Vorgabe 3. Lege `ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 25` an. Lege `FROM-A` **nur** mit Sequenz 5 `deny` und `match ip address prefix-list TOO-LONG` an. Binde sie mit `neighbor 10.0.12.2 route-map FROM-A in` an und führe `clear ip bgp 10.0.12.2 soft in` aus.",
             predict="Wie viele Präfixe nimmt R1 jetzt noch von ISP-A an?",
             check="`show ip bgp neighbors 10.0.12.2 routes` meldet `Total number of prefixes 0`. Die Sitzung bleibt `Established`. Alle Netze von R4 stehen nur noch über ISP-B in der Tabelle.",
             think="In der Route-Map steht nirgends „alles andere verbieten“. Warum verschwindet trotzdem alles?"),
        dict(t="Den Rest erlauben und markieren.", body="Vorgabe 5 für ISP-A. Ergänze `FROM-A` Sequenz 20 `permit` **ohne** `match` mit `set community 65001:100 additive`. Danach `clear ip bgp 10.0.12.2 soft in`.",
             check="Von ISP-A kommen wieder alle Netze außer 100.64.30.128/25. `show ip bgp 100.64.10.0` zeigt beim Pfad über 10.0.12.2 `Community: 65001:100 65300:10`.",
             think="Was stünde ohne `additive` in der Community-Zeile, und welche Information wäre dann verloren?"),
        dict(t="Local Preference ohne `continue`.", body="Vorgabe 4 für ISP-A. Lege `ip community-list standard C10 permit 65300:10` an. Ergänze `FROM-A` Sequenz 10 `permit` mit `match community C10` und `set local-preference 200`. Danach `clear ip bgp 10.0.12.2 soft in`.",
             predict="Welche Communities trägt der Pfad zu 100.64.10.0/24 über ISP-A jetzt?",
             check="Der Pfad über 10.0.12.2 hat `localpref 200` und ist `best`. Die Marke 65001:100 fehlt, es steht nur `Community: 65300:10`. Bei 100.64.20.0/24 und 203.0.113.0/24 ist die Marke vorhanden.",
             think="Warum erreicht 100.64.10.0/24 die Sequenz 20 nicht mehr?"),
        dict(t="`continue` ergänzen.", body="Setze in `FROM-A` Sequenz 10 den Befehl `continue 20`. Danach `clear ip bgp 10.0.12.2 soft in`.",
             check="Der Pfad zu 100.64.10.0/24 über ISP-A trägt `localpref 200` und `Community: 65001:100 65300:10`.",
             think="Warum darf `continue` nur auf eine höhere Sequenznummer zeigen?"),
        dict(t="ISP-B spiegeln.", body="Vorgaben 3 bis 5 für ISP-B: `ip community-list standard C20 permit 65300:20` und die Route-Map `FROM-B` mit Sequenz 5 (`deny`, TOO-LONG), Sequenz 10 (`match community C20`, `set local-preference 200`, `continue 20`) und Sequenz 20 (`set community 65001:200 additive`). Binde sie eingehend an 10.0.13.2 und führe `clear ip bgp 10.0.13.2 soft in` aus.",
             check="100.64.10.0/24: bester Pfad über 10.0.12.2 mit LP 200. 100.64.20.0/24: bester Pfad über 10.0.13.2 mit LP 200 und `Community: 65001:200 65300:20`. 100.64.30.128/25 fehlt ganz. 203.0.113.0/24 hat zwei Pfade mit LP 100."),
        dict(t="Zuordnen.", body="Schreibe aus dem Gedächtnis auf, in welche Richtung jedes Attribut wirkt und wo man es setzt: **Weight**, **Local Preference**, **AS-Path-Prepend**, **MED**, **Community**. Welche zwei beeinflussen eingehenden Verkehr in dein AS, welche zwei ausgehenden?")],
    answers=[
        ("1", "Beide Pfade haben Weight 0, LP 100, gleich lange AS-Pfade, Origin IGP und keinen MED. Bei eBGP entscheidet dann der ältere Pfad (der zuerst gelernte), danach die niedrigere Router-ID des Nachbarn. Das ist Zufall aus Sicht des Betreibers."),
        ("2", "R1 kündigt seinen besten Pfad zu jedem Netz an jeden eBGP-Nachbarn an, auch fremde Netze. Fällt beim Provider der direkte Weg aus oder ist sein Pfad über R1 kürzer, schickt er fremden Verkehr über den Kundenanschluss. Das ist der klassische Route Leak. Die Provider filtern idealerweise selbst, verlassen sollte man sich darauf nicht."),
        ("3", "`^` ist der Anfang, `$` das Ende des AS-Pfads. `^$` passt auf einen leeren AS-Pfad, und den haben nur Netze, die im eigenen AS entstehen (per `network` oder Redistribution). Sobald eine Route von einem eBGP-Nachbarn kommt, steht dessen AS darin."),
        ("4", "Über **ISP-A** (`65100 65001`, zwei AS statt vier). 192.0.2.0/24 ist auf beiden Wegen gleich lang, R4 entscheidet per Tie-Breaker. Leck-Gefahr: Lernt R1 irgendwann 198.51.100.0/24 von ISP-A (etwa durch eine fremde, fehlerhafte Ankündigung), passt Sequenz 10 auch auf diese Route, und R1 reicht sie an ISP-B weiter. Sicherer ist es, in Sequenz 10 zusätzlich `match as-path 1` zu setzen. Zwei `match`-Zeilen sind UND."),
        ("5", "**Null.** Jede Route-Map endet mit einem stillen `deny`. Eine Route-Map, die nur aus einer `deny`-Sequenz besteht, verbietet deshalb alles: die passenden Präfixe ausdrücklich, alle anderen still. Die Sitzung bleibt bestehen, nur die Präfixe fehlen. Darum baut man neue eingehende Route-Maps vollständig, bevor man sie bindet."),
        ("6", "Ohne `additive` ersetzt `set community` alle vorhandenen Communities. Dann stünde nur noch `65001:100` da. Die Absicht von R4 (`65300:10`) wäre für jede weitere Policy und für alle iBGP-Nachbarn im eigenen AS verloren."),
        ("7", "Weil IOS nach dem ersten Treffer aufhört. 100.64.10.0/24 passt auf Sequenz 10, bekommt LP 200, und die Auswertung endet. Sequenz 20 mit der Marke wird nie erreicht."),
        ("8", "Ein Sprung zurück könnte eine Schleife bilden. Deshalb lehnt IOS `continue` auf eine gleiche oder kleinere Sequenznummer ab. `continue` ohne Nummer springt zur nächsten Sequenz. Hat eine Sequenz `match`-Zeilen, wird `continue` nur ausgeführt, wenn sie getroffen hat."),
        ("10", "**Weight:** nur lokal auf dem Router, ausgehender Verkehr. **Local Preference:** im ganzen eigenen AS, ausgehender Verkehr. **AS-Path-Prepend:** wird beim Nachbarn ausgewertet, eingehender Verkehr. **MED:** wird im Nachbar-AS ausgewertet, eingehender Verkehr, nur zwischen Pfaden aus demselben Nachbar-AS verlässlich. **Community:** keine eigene Wirkung, nur eine Markierung, auf die man selbst oder ein anderes AS mit einer Route-Map reagiert, wie hier R1 auf `65300:10`.")],
    nodes=[
        dict(name="R1", type="router", x=0, y=200,
             base="\n".join([COMM, lo(0, "10.255.0.1", "255.255.255.255"), gi(0, "10.0.12.1"), gi(1, "10.0.13.1"),
                             lo(1, "192.0.2.1"), lo(2, "198.51.100.1"),
                             bgp(65001, "10.255.0.1", [("10.0.12.2", 65100), ("10.0.13.2", 65200)],
                                 ["192.0.2.0 mask 255.255.255.0", "198.51.100.0 mask 255.255.255.0"])]),
             sol="\n".join(["ip community-list standard C10 permit 65300:10",
                            "ip community-list standard C20 permit 65300:20",
                            "ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 25",
                            "ip prefix-list OWN-198 seq 5 permit 198.51.100.0/24",
                            "ip as-path access-list 1 permit ^$",
                            "route-map FROM-A deny 5", " match ip address prefix-list TOO-LONG",
                            "route-map FROM-A permit 10", " match community C10", " set local-preference 200", " continue 20",
                            "route-map FROM-A permit 20", " set community 65001:100 additive",
                            "route-map FROM-B deny 5", " match ip address prefix-list TOO-LONG",
                            "route-map FROM-B permit 10", " match community C20", " set local-preference 200", " continue 20",
                            "route-map FROM-B permit 20", " set community 65001:200 additive",
                            "route-map TO-A permit 10", " match as-path 1",
                            "route-map TO-B permit 10", " match ip address prefix-list OWN-198", " set as-path prepend 65001 65001",
                            "route-map TO-B permit 20", " match as-path 1",
                            "router bgp 65001",
                            " neighbor 10.0.12.2 route-map FROM-A in", " neighbor 10.0.12.2 route-map TO-A out",
                            " neighbor 10.0.13.2 route-map FROM-B in", " neighbor 10.0.13.2 route-map TO-B out"])),
        dict(name="R2", type="router", x=250, y=60,
             base="\n".join([COMM, lo(0, "10.255.0.2", "255.255.255.255"), gi(0, "10.0.12.2"), gi(1, "10.0.24.1"),
                             bgp(65100, "10.255.0.2", [("10.0.12.1", 65001), ("10.0.24.2", 65300)])]),
             sol=""),
        dict(name="R3", type="router", x=250, y=340,
             base="\n".join([COMM, lo(0, "10.255.0.3", "255.255.255.255"), gi(0, "10.0.13.2"), gi(1, "10.0.34.1"),
                             bgp(65200, "10.255.0.3", [("10.0.13.1", 65001), ("10.0.34.2", 65300)])]),
             sol=""),
        dict(name="R4", type="router", x=500, y=200,
             base="\n".join([COMM, lo(0, "10.255.0.4", "255.255.255.255"), gi(0, "10.0.24.2"), gi(1, "10.0.34.2"),
                             lo(1, "100.64.10.1"), lo(2, "100.64.20.1"), lo(3, "100.64.30.129", "255.255.255.128"),
                             lo(4, "203.0.113.1"),
                             "ip prefix-list P10 seq 5 permit 100.64.10.0/24", "ip prefix-list P20 seq 5 permit 100.64.20.0/24",
                             "route-map R4-OUT permit 10", " match ip address prefix-list P10", " set community 65300:10",
                             "route-map R4-OUT permit 20", " match ip address prefix-list P20", " set community 65300:20",
                             "route-map R4-OUT permit 30",
                             bgp(65300, "10.255.0.4", [("10.0.24.1", 65100), ("10.0.34.1", 65200)],
                                 ["100.64.10.0 mask 255.255.255.0", "100.64.20.0 mask 255.255.255.0",
                                  "100.64.30.128 mask 255.255.255.128", "203.0.113.0 mask 255.255.255.0"],
                                 [" neighbor 10.0.24.1 route-map R4-OUT out", " neighbor 10.0.34.1 route-map R4-OUT out"])]),
             sol="")],
    links=[("R1", "Gi0/0", "R2", "Gi0/0"), ("R1", "Gi0/1", "R3", "Gi0/0"),
           ("R2", "Gi0/1", "R4", "Gi0/0"), ("R3", "Gi0/1", "R4", "Gi0/1")],
    staggered=True,
    tickets=["R1 bevorzugt 100.64.10.0/24 nicht über ISP-A. In `show ip bgp 100.64.10.0` auf R1 hat der Pfad über 10.0.12.2 Local Preference 100 und keine Community 65300:10. `FROM-A` auf R1 entspricht der Musterlösung.\n\n"
             "Vergleiche die Communities dieses Präfixes auf R2 und auf R1. Belege die Reparatur mit `localpref 200` auf dem Pfad über 10.0.12.2.",
             "100.64.10.0/24 hat auf R1 über ISP-A korrekt Local Preference 200, trägt dort aber nicht die Herkunftsmarke 65001:100. Alle anderen Netze von ISP-A haben die Marke.",
             "R1 hat 100.64.30.128/25 in der BGP-Tabelle, über beide Provider.",
             "ISP-B beschwert sich: R1 kündige fremde Netze an. Auf R3 meldet `show ip bgp neighbors 10.0.13.1 routes` mehr als die zwei Netze des Kunden.",
             "100.64.20.0/24 läuft über ISP-A statt über ISP-B. 100.64.10.0/24 hat auf beiden Pfaden Local Preference 200."],
    faults=[
        dict(node="R2", old=" neighbor 10.0.12.1 send-community", new=None,
             find="`show ip bgp 100.64.10.0` auf R2 zeigt `Community: 65300:10`, auf R1 fehlt sie beim Pfad über 10.0.12.2. `show ip bgp neighbors 10.0.12.1 | include [Cc]ommunity` auf R2 nennt keine `Community attribute sent to this neighbor`.",
             cause="IOS sendet Communities nur an Nachbarn mit `send-community`. Ohne die Zeile auf R2 kommt das Präfix bei R1 ohne `65300:10` an, `match community C10` trifft nicht.",
             fix="Auf R2 unter `router bgp 65100`: `neighbor 10.0.12.1 send-community`, danach `clear ip bgp 10.0.12.1 soft out`."),
        dict(node="R1", ctx="route-map FROM-A permit 10", old=" continue 20", new=None,
             find="`show route-map FROM-A` auf R1: Sequenz 10 hat kein `Continue`. `show ip bgp 100.64.20.0` trägt die Marke, `show ip bgp 100.64.10.0` nicht.",
             cause="Ohne `continue` endet die Auswertung beim ersten Treffer. Nur Routen, die Sequenz 10 *nicht* treffen, erreichen Sequenz 20 und bekommen die Marke.",
             fix="In `FROM-A` Sequenz 10 `continue 20`, danach `clear ip bgp 10.0.12.2 soft in`."),
        dict(node="R1", old="ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 25", new="ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 26",
             find="`show ip prefix-list TOO-LONG` auf R1 nennt `ge 26`. Das Präfix ist genau /25 und fällt nicht darunter.",
             cause="`ge 26` fängt erst ab /26. Die Vorgabe „länger als /24“ verlangt `ge 25`.",
             fix="`ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 25`, danach `clear ip bgp * soft in`."),
        dict(node="R1", old="ip as-path access-list 1 permit ^$", new="ip as-path access-list 1 permit .*",
             find="`show ip bgp neighbors 10.0.13.2 advertised-routes` auf R1 enthält Netze von R4. `show ip as-path-access-list 1` nennt `.*`. `show ip bgp filter-list 1` listet die ganze Tabelle.",
             cause="`.*` passt auf jeden AS-Pfad. Die ausgehenden Route-Maps lassen damit alles durch, R1 wird zum Transit zwischen den Providern.",
             fix="`no ip as-path access-list 1`, dann `ip as-path access-list 1 permit ^$`, danach `clear ip bgp * soft out`."),
        dict(node="R1", old=" match community C20", new=" match community C10",
             find="`show route-map FROM-B` auf R1: Sequenz 10 prüft `C10`. `show ip bgp 100.64.20.0` nennt beim Pfad über 10.0.13.2 die Community 65300:20, aber LP 100.",
             cause="`FROM-B` wertet die falsche Community-Liste aus. Damit bekommt über ISP-B das Netz mit 65300:10 die höhere Präferenz statt das mit 65300:20.",
             fix="In `FROM-B` Sequenz 10: `no match community C10`, `match community C20`, danach `clear ip bgp 10.0.13.2 soft in`.")],
    verify=["show ip bgp summary", "show ip bgp 100.64.10.0             ! localpref, Community, best",
            "show ip bgp neighbors 10.0.12.2 routes", "show ip bgp neighbors 10.0.13.2 advertised-routes",
            "show route-map", "show ip community-list", "show ip as-path-access-list",
            "show ip bgp regexp ^65001_[0-9]       ! auf R2/R3: Transit-Leck?"],
    verify_table=[("`show ip bgp 100.64.10.0` auf R1", "bester Pfad über 10.0.12.2, `localpref 200`, `Community: 65001:100 65300:10`"),
                  ("`show ip bgp 100.64.20.0` auf R1", "bester Pfad über 10.0.13.2, `localpref 200`, `Community: 65001:200 65300:20`"),
                  ("`show ip bgp 100.64.30.128/25` auf R1", "`% Network not in table`"),
                  ("`show ip bgp neighbors 10.0.13.1 routes` auf R3", "nur 192.0.2.0/24 und 198.51.100.0/24, Pfad `65001 65001 65001` bei 198.51.100.0/24"),
                  ("`show ip bgp 198.51.100.0` auf R4", "bester Pfad `65100 65001`, zweiter Pfad `65200 65001 65001 65001`")],
    checks=[("R1", "show ip bgp 100.64.10.0", r"localpref 200"), ("R1", "show ip bgp 100.64.10.0", r"65001:100"),
            ("R1", "show ip bgp 100.64.20.0", r"localpref 200"), ("R1", "show ip bgp 100.64.30.128/25", r"not in table"),
            ("R3", "show ip bgp neighbors 10.0.13.1 routes", r"Total number of prefixes 2\b"),
            ("R4", "show ip bgp 198.51.100.0", r"65200 65001 65001 65001")],
    teilc=[("Du änderst auf R1 eine Zeile in `FROM-A`. In `show ip bgp` ändert sich nichts. Warum, und was tust du?",
            "**Eine geänderte Route-Map wirkt bei BGP erst auf neu empfangene Updates.** Die bereits gelernten Präfixe werden nicht automatisch neu bewertet. `clear ip bgp 10.0.12.2 soft in` fordert per Route Refresh alle Präfixe neu an, ohne die Sitzung abzubauen. Ein hartes `clear ip bgp *` funktioniert auch, unterbricht aber den Verkehr."),
           ("Unter `router bgp 65001` steht `neighbor 10.0.13.2 route-map FROM-b in`, eine Route-Map dieses Namens gibt es nicht. Was nimmt R1 von ISP-B an?",
            "**Nichts.** Bei BGP wirkt eine nicht vorhandene Route-Map wie eine, die alles verbietet. Namen unterscheiden Groß- und Kleinschreibung. `show ip bgp neighbors 10.0.13.2 | include Route map` zeigt den gebundenen Namen, `show route-map` die vorhandenen."),
           ("Warum hat R1 für die Pfadwahl Local Preference gesetzt und nicht Weight?",
            "**Weight gilt nur auf dem Router, der es setzt.** Hätte der Standort einen zweiten Router mit iBGP zu R1, würde er Weight nicht sehen. Local Preference wird an alle iBGP-Nachbarn weitergegeben, die Entscheidung gilt damit für das ganze AS. Bei nur einem Router wäre Weight technisch gleichwertig."),
           ("ISP-B soll 198.51.100.0/24 innerhalb seines eigenen Netzes behalten, aber nicht an seine Peers weitergeben. Welche Route-Map-Zeile auf R1 erreicht das?",
            "**`set community no-export additive` in `TO-B` Sequenz 10.** `no-export` ist eine bekannte Community. Ein Router, der sie empfängt, gibt das Präfix nicht über eBGP weiter, also nicht aus seinem AS hinaus. Voraussetzung: `neighbor 10.0.13.2 send-community`.")],
    exam=["BGP-Route-Map: `neighbor X route-map NAME in|out`. Änderungen wirken nach `clear ip bgp X soft in|out`.",
          "Erster Treffer gewinnt. `continue [seq]` wertet nach einem Treffer eine höhere Sequenz aus, nur bei BGP.",
          "`set community X` ersetzt, `set community X additive` ergänzt. Communities gehen nur mit `send-community` weiter.",
          "`match community LISTE` braucht eine `ip community-list`. Bekannte Communities: `no-export`, `no-advertise`, `internet`, `local-AS`.",
          "AS-Path-Regex: `^$` eigene Netze, `^65100$` direkt vom Nachbarn, `_65300_` irgendwo im Pfad.",
          "Nur `deny`-Sequenzen = alles verboten. Nicht vorhandene Route-Map am Nachbarn = alles verboten.",
          "Ausgehenden Verkehr steuern: Weight (lokal), Local Preference (AS). Eingehenden: AS-Path-Prepend, MED, Communities beim Provider."],
)

# Live-Test: je Fehler einspielen (inject), zurücknehmen (revert) und eine Probe, die nur im gesunden Zustand passt.
LIVE = [
    dict(inject=["router bgp 65100", "no neighbor 10.0.12.1 send-community"],
         revert=["router bgp 65100", "neighbor 10.0.12.1 send-community"],
         probe=("R1", "show ip bgp 100.64.10.0", r"localpref 200"), settle=20,
         kick=[("R2", "clear ip bgp 10.0.12.1 soft out")]),
    dict(inject=["route-map FROM-A permit 10", "no continue 20"],
         revert=["route-map FROM-A permit 10", "continue 20"],
         probe=("R1", "show ip bgp 100.64.10.0", r"65001:100"), settle=10,
         kick=[("R1", "clear ip bgp 10.0.12.2 soft in")]),
    dict(inject=["no ip prefix-list TOO-LONG seq 5", "ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 26"],
         revert=["no ip prefix-list TOO-LONG seq 5", "ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 25"],
         probe=("R1", "show ip bgp 100.64.30.128/25", r"not in table"), settle=10,
         kick=[("R1", "clear ip bgp * soft in")]),
    dict(inject=["no ip as-path access-list 1", "ip as-path access-list 1 permit .*"],
         revert=["no ip as-path access-list 1", "ip as-path access-list 1 permit ^$"],
         probe=("R3", "show ip bgp neighbors 10.0.13.1 routes", r"Total number of prefixes 2\b"), settle=10,
         kick=[("R1", "clear ip bgp * soft out")]),
    dict(inject=["route-map FROM-B permit 10", "no match community C20", "match community C10"],
         revert=["route-map FROM-B permit 10", "no match community C10", "match community C20"],
         probe=("R1", "show ip bgp 100.64.20.0", r"localpref 200"), settle=10,
         kick=[("R1", "clear ip bgp 10.0.13.2 soft in")])]
for _f, _l in zip(LAB["faults"], LIVE):
    _f.update(_l)
LAB["settle"] = 90
