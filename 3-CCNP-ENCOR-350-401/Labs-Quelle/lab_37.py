def lo(n, addr, mask="255.255.255.0"):
    return f"interface Loopback{n}\n ip address {addr} {mask}"


def gi(n, addr):
    return f"interface GigabitEthernet0/{n}\n ip address {addr} 255.255.255.252\n no shutdown"


R1_SOL = """ip prefix-list BOGON-IN seq 5 deny 10.0.0.0/8 le 32
ip prefix-list BOGON-IN seq 10 deny 192.168.0.0/16 le 32
ip prefix-list BOGON-IN seq 15 permit 0.0.0.0/0 le 24
ip as-path access-list 1 permit ^$
ip as-path access-list 10 permit ^65200$
ip as-path access-list 10 permit ^65200_[0-9]+$
ip as-path access-list 20 permit _65300$
route-map ISPA-IN permit 10
 match as-path 20
 set local-preference 200
route-map ISPA-IN permit 20
route-map ISPB-OUT permit 10
 set as-path prepend 65001 65001
ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0
ip prefix-list NO-MGMT seq 5 deny 10.4.10.0/24
ip prefix-list NO-MGMT seq 10 permit 0.0.0.0/0 le 32
router eigrp 100
 eigrp router-id 10.255.0.1
 network 10.0.14.0 0.0.0.3
 redistribute bgp 65001 metric 10000 100 255 1 1500
 distribute-list prefix DEFAULT-ONLY out GigabitEthernet0/2
 distribute-list prefix NO-MGMT in GigabitEthernet0/2
router bgp 65001
 bgp router-id 10.255.0.1
 bgp log-neighbor-changes
 network 10.4.0.0 mask 255.255.252.0
 neighbor 10.0.12.2 remote-as 65100
 neighbor 10.0.12.2 prefix-list BOGON-IN in
 neighbor 10.0.12.2 route-map ISPA-IN in
 neighbor 10.0.12.2 filter-list 1 out
 neighbor 10.0.13.2 remote-as 65200
 neighbor 10.0.13.2 filter-list 10 in
 neighbor 10.0.13.2 filter-list 1 out
 neighbor 10.0.13.2 route-map ISPB-OUT out"""

R2_BASE = "\n".join([
    lo(0, "10.255.0.2", "255.255.255.255"), gi(0, "10.0.12.2"),
    lo(1, "100.1.0.1"), lo(2, "100.1.1.1"), lo(3, "100.1.2.1"), lo(4, "192.168.50.1"),
    lo(5, "100.1.128.1", "255.255.255.128"),
    "ip prefix-list AS65300 seq 5 permit 100.1.1.0/24",
    "ip prefix-list AS65300 seq 10 permit 100.1.2.0/24",
    "route-map TO-CUST permit 10", " match ip address prefix-list AS65300", " set as-path prepend 65300",
    "route-map TO-CUST permit 20",
    "router bgp 65100", " bgp router-id 10.255.0.2", " bgp log-neighbor-changes",
    " network 100.1.0.0 mask 255.255.255.0", " network 100.1.1.0 mask 255.255.255.0",
    " network 100.1.2.0 mask 255.255.255.0", " network 192.168.50.0", " network 100.1.128.0 mask 255.255.255.128",
    " neighbor 10.0.12.1 remote-as 65001", " neighbor 10.0.12.1 default-originate",
    " neighbor 10.0.12.1 route-map TO-CUST out"])

R3_BASE = "\n".join([
    lo(0, "10.255.0.3", "255.255.255.255"), gi(0, "10.0.13.2"),
    lo(1, "200.2.0.1"), lo(2, "200.2.1.1"), lo(3, "203.0.113.1"),
    "ip prefix-list KUNDE seq 5 permit 200.2.1.0/24", "ip prefix-list WEIT seq 5 permit 203.0.113.0/24",
    "route-map TO-CUST permit 10", " match ip address prefix-list KUNDE", " set as-path prepend 65201",
    "route-map TO-CUST permit 20", " match ip address prefix-list WEIT", " set as-path prepend 65201 65202",
    "route-map TO-CUST permit 30",
    "router bgp 65200", " bgp router-id 10.255.0.3", " bgp log-neighbor-changes",
    " network 200.2.0.0", " network 200.2.1.0", " network 203.0.113.0",
    " neighbor 10.0.13.1 remote-as 65001", " neighbor 10.0.13.1 route-map TO-CUST out"])

R4_BASE = "\n".join([
    lo(0, "10.255.0.4", "255.255.255.255"), gi(0, "10.0.14.2"),
    lo(1, "10.4.0.1"), lo(2, "10.4.1.1"), lo(3, "10.4.2.1"), lo(4, "10.4.3.1"), lo(10, "10.4.10.1"),
    "router eigrp 100", " eigrp router-id 10.255.0.4", " network 10.0.0.0"])

LAB = dict(
    cml_title="Routenfilter mit BGP und EIGRP",
    slug="37-Routenfilter-RouteMap-ASPath", num="37",
    title="Routenfilter: Prefix-Lists, AS-Path-Filter, Route-Maps und Distribute-Lists an einem Standort mit zwei Providern",
    minutes=110, level="schwer",
    summary=("Ein Standort-Router hängt an zwei Providern und an einem internen EIGRP-Router. Jedes Filterwerkzeug sitzt "
             "dort, wo es im Betrieb hingehört: Prefix-Lists gegen Bogons und zu lange Präfixe, AS-Path-Filter mit "
             "regulären Ausdrücken, Route-Maps, die nach AS-Pfad Attribute setzen, ein Filter gegen Transit und "
             "Distribute-Lists, die festlegen, was in EIGRP hinein und hinaus darf. Lab 03, 27 und 34 zeigen einzelne "
             "dieser Werkzeuge, hier arbeiten sie zusammen."),
    goals=["Eingehende BGP-Routen mit einer Prefix-List nach Präfix und Länge filtern (`ge`/`le`).",
           "AS-Pfade mit regulären Ausdrücken (`^`, `$`, `_`, `[0-9]+`) beschreiben und mit `filter-list` filtern.",
           "Mit einer Route-Map nach AS-Pfad auswählen und Local Preference setzen, ohne andere Routen zu verlieren.",
           "Mit `^$` verhindern, dass der eigene Standort zum Transit wird, und Prepending nach außen setzen.",
           "In EIGRP mit `distribute-list` steuern, was ein Nachbar bekommt und was der Router selbst übernimmt."],
    tags=[("3.2.c", "Direktes eBGP", 61), ("3.2.a", "EIGRP und OSPF vergleichen", 45)],
    diagram="""
            ISP-A (R2, AS 65100)                 ISP-B (R3, AS 65200)
   100.1.0.0/24, 100.1.1-2.0/24 (AS 65300)   200.2.0.0/24, 200.2.1.0/24 (AS 65201)
   192.168.50.0/24, 100.1.128.0/25, Default   203.0.113.0/24 (AS 65201 65202)
                    Gi0/0 \\                     / Gi0/0
              10.0.12.0/30 \\                   / 10.0.13.0/30
                      Gi0/0  R1 (AS 65001)  Gi0/1
                               Gi0/2 | 10.0.14.0/30, EIGRP 100
                               Gi0/0 | R4 (intern)
                     10.4.0.0/24 bis 10.4.3.0/24, Management 10.4.10.0/24
""",
    nets=[("R1 Gi0/0 – R2 Gi0/0", "10.0.12.0/30 (.1/.2), eBGP 65001–65100"),
          ("R1 Gi0/1 – R3 Gi0/0", "10.0.13.0/30 (.1/.2), eBGP 65001–65200"),
          ("R1 Gi0/2 – R4 Gi0/0", "10.0.14.0/30 (.1/.2), EIGRP 100"),
          ("R1 eigenes Präfix", "10.4.0.0/22, statisch auf Null0 verankert"),
          ("R4 Loopbacks", "10.4.0.1/24 bis 10.4.3.1/24, Management 10.4.10.1/24"),
          ("Loopback0", "R1 10.255.0.1 bis R4 10.255.0.4 (/32), Router-IDs")],
    topo_text=("R2, R3 und R4 sind fertig konfiguriert. R2 schickt eine Default-Route, eigene Netze, zwei Netze mit "
               "Ursprung AS 65300, ein privates Netz und ein /25. R3 schickt eigene Netze, ein Kundennetz und ein Netz, "
               "das zwei AS weiter entfernt liegt. R1 hat nur Adressen und die statische Route für das eigene Präfix, "
               "die Richtlinien baust du selbst.\n\n"
               "**Vorgaben, die am Ende gelten sollen:**\n\n"
               "1. Von ISP-A kommen keine privaten Netze (10/8, 192.168/16) und nichts Längeres als /24.\n"
               "2. Von ISP-B nimmt R1 nur Netze an, die ISP-B selbst oder ein direkter Kunde von ISP-B erzeugt.\n"
               "3. Netze mit Ursprung AS 65300 bevorzugt R1 über ISP-A (Local Preference 200), alle anderen Netze "
               "von ISP-A bleiben erhalten.\n"
               "4. R1 ist kein Transit: Beide Provider bekommen nur 10.4.0.0/22, ISP-B mit zweifachem Prepending.\n"
               "5. R4 bekommt aus BGP nur die Default-Route.\n"
               "6. Das Management-Netz 10.4.10.0/24 übernimmt R1 nicht in seine Routing-Tabelle."),
    steps=[
        dict(t="Grundlage aufbauen.", body="Konfiguriere auf R1 `router bgp 65001` mit Router-ID 10.255.0.1, den beiden eBGP-Nachbarn 10.0.12.2 (AS 65100) und 10.0.13.2 (AS 65200) und `network 10.4.0.0 mask 255.255.252.0`. Starte `router eigrp 100` mit `network 10.0.14.0 0.0.0.3`.",
             check="`show ip bgp summary` zeigt beide Nachbarn mit einer Präfixzahl. `show ip eigrp neighbors` zeigt R4. `show ip route eigrp` enthält 10.4.0.0/24 bis 10.4.3.0/24 und 10.4.10.0/24."),
        dict(t="Ungefiltert lesen.", body="Sieh dir auf R1 `show ip bgp` an. Lies auf R2 `show ip bgp` und suche nach Netzen von ISP-B.",
             predict="Welche der Netze in R1s Tabelle verstoßen gegen die Vorgaben 1 und 2? Und warum sieht R2 Netze von ISP-B?",
             check="R1 führt 192.168.50.0/24, 100.1.128.0/25 und 203.0.113.0/24 mit dem Pfad `65200 65201 65202`. R2 kennt 200.2.0.0/24 über `65001 65200`: R1 ist Transit.",
             think="Warum ist ein Kundennetz als Transit gefährlich, selbst wenn wenig Verkehr fließt?"),
        dict(t="Prefix-List eingehend.", body="Vorgabe 1. Lege `ip prefix-list BOGON-IN` an: `seq 5 deny 10.0.0.0/8 le 32`, `seq 10 deny 192.168.0.0/16 le 32`, `seq 15 permit 0.0.0.0/0 le 24`. Binde sie mit `neighbor 10.0.12.2 prefix-list BOGON-IN in` und wende sie mit `clear ip bgp 10.0.12.2 soft in` an.",
             predict="Bleibt die Default-Route von ISP-A erhalten? Was geschieht mit 100.1.128.0/25?",
             check="`show ip bgp` enthält weder 192.168.50.0/24 noch 100.1.128.0/25, die Default-Route und 100.1.0.0/24 sind da. `show ip prefix-list detail BOGON-IN` zählt Treffer je Zeile.",
             think="Was bedeutet `0.0.0.0/0 le 24`, und warum passt die Default-Route darauf?"),
        dict(t="AS-Path-Filter eingehend.", body="Vorgabe 2. Lege `ip as-path access-list 10 permit ^65200$` und `ip as-path access-list 10 permit ^65200_[0-9]+$` an. Binde sie mit `neighbor 10.0.13.2 filter-list 10 in` und wende sie an. Teste vorher mit `show ip bgp regexp ^65200_[0-9]+$`.",
             predict="Welche der drei Netze von ISP-B bleiben, und welcher Pfad fällt heraus?",
             check="200.2.0.0/24 (Pfad `65200`) und 200.2.1.0/24 (Pfad `65200 65201`) bleiben, 203.0.113.0/24 fehlt. `show ip bgp filter-list 10` zeigt genau die beiden erlaubten Netze.",
             think="Was bedeuten `^`, `$`, `_` und `[0-9]+`? Warum passt `^65200$` allein nicht auf das Kundennetz?"),
        dict(t="Route-Map nach AS-Pfad.", body="Vorgabe 3. Lege `ip as-path access-list 20 permit _65300$` an. Baue `route-map ISPA-IN permit 10` mit `match as-path 20` und `set local-preference 200`, dazu `route-map ISPA-IN permit 20` ohne Bedingung. Binde sie mit `neighbor 10.0.12.2 route-map ISPA-IN in` und wende sie an.",
             predict="Was würde passieren, wenn die Sequenz 20 fehlte?",
             check="`show ip bgp 100.1.1.0` zeigt `localpref 200`, `show ip bgp 100.1.0.0` die Standardvorgabe 100. `show route-map ISPA-IN` zählt Treffer in beiden Sequenzen.",
             think="Prefix-List und Route-Map hängen jetzt beide am selben Nachbarn. Muss eine Route beide bestehen?"),
        dict(t="Kein Transit, Prepending nach außen.", body="Vorgabe 4. Lege `ip as-path access-list 1 permit ^$` an und binde sie an beide Nachbarn mit `filter-list 1 out`. Baue `route-map ISPB-OUT permit 10` mit `set as-path prepend 65001 65001` und binde sie an ISP-B ausgehend. Wende alles mit `clear ip bgp * soft out` an.",
             predict="Wie lang ist der AS-Pfad zu 10.4.0.0/22, den R3 sieht?",
             check="R2 kennt nur noch 10.4.0.0/22 von R1, `show ip bgp 200.2.0.0 255.255.255.0` meldet dort `Network not in table`. R3 zeigt für 10.4.0.0/22 den Pfad `65001 65001 65001`.",
             think="Warum steht `^$` für „selbst erzeugt“? In welchem Moment fügt R1 seine eigene AS-Nummer ein?"),
        dict(t="Default-Route nach innen.", body="Vorgabe 5. Setze unter `router eigrp 100` `redistribute bgp 65001 metric 10000 100 255 1 1500`. Lege `ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0` an und binde sie mit `distribute-list prefix DEFAULT-ONLY out GigabitEthernet0/2`.",
             predict="Wie viele externe EIGRP-Routen sieht R4 vor und nach der Distribute-List?",
             check="`show ip route eigrp` auf R4 zeigt nur noch `D*EX 0.0.0.0/0`. `show ip route 100.1.0.0` auf R4 meldet `Network not in table`.",
             think="Warum filtert die Distribute-List hier nach der Redistribution, und was wäre der Unterschied zu einer Route-Map an `redistribute`?"),
        dict(t="Ein Netz lokal ausblenden.", body="Vorgabe 6. Lege `ip prefix-list NO-MGMT seq 5 deny 10.4.10.0/24` und `seq 10 permit 0.0.0.0/0 le 32` an. Binde sie mit `distribute-list prefix NO-MGMT in GigabitEthernet0/2`.",
             predict="Kennt R1 danach noch 10.4.10.0/24? Kennt R4 es noch?",
             check="`show ip route 10.4.10.0` auf R1 meldet `Network not in table`, 10.4.1.0/24 ist weiter da. R4 hat 10.4.10.0/24 als `C`.",
             think="EIGRP ist ein Distanzvektor-Protokoll. Warum wirkt `distribute-list in` hier anders als bei OSPF in Lab 34?"),
        dict(t="Werkzeuge zuordnen.", body="Ordne Prefix-List, AS-Path-Access-List mit `filter-list`, Route-Map und Distribute-List jeweils zu: Wonach wählt das Werkzeug aus? Kann es Attribute ändern? Wo hast du es in diesem Lab eingesetzt?",
             check="Für alle vier Werkzeuge stehen Auswahlkriterium, Attributänderung ja oder nein und der Einsatzort aus diesem Lab fest.")],
    answers=[
        ("2", "R1 nimmt ohne Filter alles an, was die Provider schicken, und gibt alles weiter. Wird R1 Transit, kann ein Provider Verkehr anderer Kunden über deine Leitungen schicken. Das kostet Bandbreite, und eine Störung bei dir wird zur Störung im Internet."),
        ("3", "`0.0.0.0/0 le 24` heißt: irgendein Präfix mit einer Länge von 0 bis 24. Die Default-Route hat die Länge 0 und passt deshalb. Ohne `le` würde die Zeile nur die Default-Route selbst treffen."),
        ("4", "`^` ist der Anfang, `$` das Ende des Pfads. `_` steht für einen Trenner: Leerzeichen, Anfang, Ende, Komma oder Klammer. `[0-9]+` ist mindestens eine Ziffer. `^65200$` passt nur auf den Pfad aus genau einer AS. Das Kundennetz hat den Pfad `65200 65201` und braucht deshalb die zweite Zeile."),
        ("5", "Ohne die Sequenz 20 greift am Ende der Route-Map das stille `deny`. Von ISP-A kämen nur noch die Netze aus AS 65300 an, auch die Default-Route fiele weg. Prefix-List und Route-Map wirken nacheinander, eine Route muss beide bestehen."),
        ("6", "Selbst erzeugte Routen haben in der eigenen Tabelle einen leeren AS-Pfad. Die eigene AS-Nummer fügt R1 erst beim Senden an einen eBGP-Nachbarn ein, nach der Prüfung des Filters. Deshalb passt `^$` genau auf die eigenen Netze."),
        ("7", "Die Distribute-List wirkt auf die Updates, die R1 über Gi0/2 schickt, also nach der Redistribution. Eine Route-Map an `redistribute` entscheidet schon beim Übernehmen in EIGRP und könnte dabei auch Metrik oder Tag setzen. Für reines Ausblenden reichen beide, die Route-Map kann mehr."),
        ("8", "EIGRP verschickt Routen, keine LSAs. `distribute-list in` verwirft die Route beim Empfang, R1 gibt sie deshalb auch nicht weiter. Bei OSPF bleibt das LSA in der Datenbank und wird weiter verteilt, nur die eigene Routing-Tabelle bleibt leer."),
        ("9", "**Prefix-List:** Präfix und Länge, ändert nichts, hier BOGON-IN, DEFAULT-ONLY, NO-MGMT. **AS-Path-Access-List mit `filter-list`:** AS-Pfad, ändert nichts, hier Liste 10 und 1. **Route-Map:** beliebige Kriterien, kann Attribute setzen, hier ISPA-IN und ISPB-OUT. **Distribute-List:** bindet eine Prefix-List oder ACL an ein Routing-Protokoll und eine Richtung, hier in EIGRP.")],
    nodes=[
        dict(name="R1", type="router", x=400, y=250,
             base="\n".join([lo(0, "10.255.0.1", "255.255.255.255"), gi(0, "10.0.12.1"), gi(1, "10.0.13.1"),
                             gi(2, "10.0.14.1"), "ip route 10.4.0.0 255.255.252.0 Null0"]),
             sol=R1_SOL),
        dict(name="R2", type="router", x=150, y=80, base=R2_BASE, sol=""),
        dict(name="R3", type="router", x=650, y=80, base=R3_BASE, sol=""),
        dict(name="R4", type="router", x=400, y=450, base=R4_BASE, sol="")],
    links=[("R1", "Gi0/0", "R2", "Gi0/0"), ("R1", "Gi0/1", "R3", "Gi0/0"), ("R1", "Gi0/2", "R4", "Gi0/0")],
    tickets=["Die Session zu ISP-A ist Established, aber R1 lernt von ISP-A kein einziges Präfix, auch keine Default-Route.",
             "Das Kundennetz 200.2.1.0/24 hinter ISP-B fehlt auf R1, 200.2.0.0/24 von ISP-B ist vorhanden.",
             "Nach der Reparatur von Ticket 1 kommen von ISP-A nur zwei Netze an, beide mit Ursprung AS 65300. Die Default-Route fehlt weiter.",
             "ISP-A meldet, dass dein AS ihm Netze von ISP-B anbietet.",
             "R4 kennt neben der Default-Route plötzlich zahlreiche externe Netze aus dem Internet.",
             "Die EIGRP-Nachbarschaft zu R4 steht, trotzdem kennt R1 keine einzige Route mehr zu den Netzen hinter R4."],
    faults=[
        dict(node="R1", old="ip prefix-list BOGON-IN seq 15 permit 0.0.0.0/0 le 24", new=None,
             find="`show ip prefix-list detail BOGON-IN` auf R1 hat nur die beiden `deny`-Zeilen. `show ip bgp neighbors 10.0.12.2 received-routes` ist leer, wenn Soft-Reconfiguration fehlt; `show ip bgp summary` zeigt 0 Präfixe.",
             cause="Jede Prefix-List endet mit einem stillen `deny`. Ohne die abschließende `permit`-Zeile verwirft die Liste alles, was nicht ausdrücklich erlaubt ist.",
             fix="`ip prefix-list BOGON-IN seq 15 permit 0.0.0.0/0 le 24`, danach `clear ip bgp 10.0.12.2 soft in`."),
        dict(node="R1", old="ip as-path access-list 10 permit ^65200_[0-9]+$", new=None,
             find="`show ip as-path-access-list 10` enthält nur `^65200$`. `show ip bgp regexp ^65200_` auf einem ungefilterten Stand zeigt das Kundennetz mit dem Pfad `65200 65201`.",
             cause="`^65200$` passt nur auf einen Pfad, der aus genau einer AS besteht. Das Kundennetz hat zwei AS im Pfad und fällt heraus.",
             fix="`ip as-path access-list 10 permit ^65200_[0-9]+$` ergänzen, danach `clear ip bgp 10.0.13.2 soft in`."),
        dict(node="R1", old="route-map ISPA-IN permit 20", new=None,
             find="`show route-map ISPA-IN` zeigt nur die Sequenz 10. Ihre Treffer entsprechen genau den beiden Netzen aus AS 65300.",
             cause="Eine Route-Map endet mit einem stillen `deny`. Ohne eine Sequenz ohne Bedingung verwirft sie alle Routen, die nicht zur Sequenz 10 passen.",
             fix="`route-map ISPA-IN permit 20` ohne `match`, danach `clear ip bgp 10.0.12.2 soft in`."),
        dict(node="R1", old=" neighbor 10.0.12.2 filter-list 1 out", new=None,
             find="`show ip bgp neighbors 10.0.12.2 advertised-routes` auf R1 enthält Netze mit dem Pfad `65200`. `show running-config | section router bgp` zeigt die Filterliste nur am Nachbarn 10.0.13.2.",
             cause="Der Filter gegen Transit hängt nur an ISP-B. Zu ISP-A gibt R1 alles weiter, was er von ISP-B gelernt hat.",
             fix="`neighbor 10.0.12.2 filter-list 1 out`, danach `clear ip bgp 10.0.12.2 soft out`."),
        dict(node="R1", old="ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0", new="ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0 le 32",
             find="`show ip prefix-list DEFAULT-ONLY` nennt `0.0.0.0/0 le 32`. `show ip route eigrp` auf R4 enthält zahlreiche `D EX`-Routen.",
             cause="`0.0.0.0/0 le 32` passt auf jedes Präfix. Die Distribute-List lässt deshalb alle redistribuierten BGP-Routen zu R4 durch statt nur der Default-Route.",
             fix="`no ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0 le 32` und anschließend `ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0` setzen."),
        dict(node="R1", old="ip prefix-list NO-MGMT seq 10 permit 0.0.0.0/0 le 32", new=None,
             find="`show ip prefix-list NO-MGMT` enthält nur die `deny`-Zeile. `show ip eigrp topology` auf R1 ist bis auf die eigenen Netze leer, obwohl der Nachbar steht.",
             cause="Ohne die `permit`-Zeile verwirft die Prefix-List am Ende alles. `distribute-list in` lässt deshalb keine einzige Route von R4 in die Tabelle.",
             fix="`ip prefix-list NO-MGMT seq 10 permit 0.0.0.0/0 le 32`.")],
    verify=["show ip bgp summary", "show ip bgp", "show ip bgp regexp ^65200_[0-9]+$", "show ip bgp filter-list 10",
            "show ip prefix-list detail", "show route-map", "show ip bgp neighbors 10.0.12.2 advertised-routes",
            "show ip route eigrp                         ! auf R4", "show ip route 10.4.10.0"],
    verify_table=[("`show ip bgp` auf R1", "kein 192.168.50.0/24, kein 100.1.128.0/25, kein 203.0.113.0/24; Default, 100.1.0.0/24, 200.2.0.0/24, 200.2.1.0/24 vorhanden"),
                  ("`show ip bgp 100.1.1.0` auf R1", "`localpref 200`"),
                  ("`show ip bgp` auf R2", "von R1 nur 10.4.0.0/22"),
                  ("`show ip bgp 10.4.0.0` auf R3", "Pfad `65001 65001 65001`"),
                  ("`show ip route eigrp` auf R4", "nur `D*EX 0.0.0.0/0`"),
                  ("`show ip route 10.4.10.0` auf R1", "`Network not in table`, 10.4.1.0/24 vorhanden")],
    checks=[("R1", "show ip bgp 100.1.1.0", r"localpref 200"), ("R1", "show ip bgp 203.0.113.0 255.255.255.0", r"not in table"),
            ("R1", "show ip bgp 192.168.50.0 255.255.255.0", r"not in table"), ("R3", "show ip bgp 10.4.0.0", r"65001 65001 65001")],
    teilc=[("Warum ist `ip as-path access-list 5 permit 65200` ohne `^`, `$` oder `_` gefährlich?",
            "**Weil es auf jede Zeichenfolge passt, die 65200 enthält.** Der Ausdruck trifft auch 165200, 65200x oder einen Pfad, in dem 65200 irgendwo in der Mitte steht. Mit `_65200_` passt er nur auf die ganze AS-Nummer an beliebiger Stelle, mit `^65200` nur auf den direkten Nachbarn."),
           ("Was kann eine Prefix-List, was eine Standard-ACL in einer Distribute-List nicht kann?",
            "**Sie prüft die Präfixlänge.** Mit `ge` und `le` unterscheidet sie 10.0.0.0/8 von 10.0.0.0/24. Eine Standard-ACL vergleicht nur die Netzadresse mit einer Wildcard und sieht die Maske der Route nicht."),
           ("Du änderst eine eingehende Route-Map. Warum ändert sich in `show ip bgp` zunächst nichts?",
            "**Weil BGP die Richtlinie nur auf neue Updates anwendet.** Bereits gelernte Routen bleiben, bis du sie mit `clear ip bgp <Nachbar> soft in` neu bewerten lässt. Ein hartes `clear ip bgp` würde die Session abbauen."),
           ("Wann nimmst du eine Route-Map statt einer `filter-list`?",
            "**Wenn du nicht nur annehmen oder ablehnen, sondern auch Attribute setzen willst.** Eine `filter-list` entscheidet nur nach dem AS-Pfad. Eine Route-Map kann AS-Pfad, Präfix, Community und anderes kombinieren und dabei Local Preference, MED, Community oder Prepending setzen.")],
    exam=["Prefix-List: Präfix und Länge, `ge`/`le`, Reihenfolge nach `seq`, am Ende stilles `deny`.",
          "AS-Path-Regex: `^` Anfang, `$` Ende, `_` Trenner, `.` beliebiges Zeichen, `*`/`+` Wiederholung, `[0-9]` Ziffer. `^$` = selbst erzeugt.",
          "BGP-Filter am Nachbarn: `prefix-list`, `filter-list` (AS-Pfad), `route-map`, `distribute-list`. Eine Route muss alle bestehen.",
          "Route-Map: Sequenzen von oben, erste passende gewinnt, `permit` ohne `match` passt immer, am Ende stilles `deny`.",
          "Änderungen an Richtlinien mit `clear ip bgp … soft in|out` anwenden.",
          "Distribute-List in EIGRP: `in` verhindert Übernahme und Weitergabe, `out` filtert Updates, auch redistribuierte Routen."],
)

# Live-Test: je Fehler einspielen (inject), zurücknehmen (revert) und eine Probe, die nur im gesunden Zustand passt.
LIVE = [
    dict(inject=["no ip prefix-list BOGON-IN seq 15 permit 0.0.0.0/0 le 24", "do clear ip bgp 10.0.12.2 soft in"],
         revert=["ip prefix-list BOGON-IN seq 15 permit 0.0.0.0/0 le 24", "do clear ip bgp 10.0.12.2 soft in"],
         probe=("R1", "show ip bgp 100.1.0.0", r"entry for 100\.1\.0\.0/24"), settle=30),
    dict(inject=["no ip as-path access-list 10", "ip as-path access-list 10 permit ^65200$", "do clear ip bgp 10.0.13.2 soft in"],
         revert=["ip as-path access-list 10 permit ^65200_[0-9]+$", "do clear ip bgp 10.0.13.2 soft in"],
         probe=("R1", "show ip bgp 200.2.1.0", r"entry for 200\.2\.1\.0/24"), settle=30),
    dict(inject=["no route-map ISPA-IN permit 20", "do clear ip bgp 10.0.12.2 soft in"],
         revert=["route-map ISPA-IN permit 20", "exit", "do clear ip bgp 10.0.12.2 soft in"],
         probe=("R1", "show ip bgp 0.0.0.0", r"entry for 0\.0\.0\.0/0"), settle=30),
    dict(inject=["router bgp 65001", "no neighbor 10.0.12.2 filter-list 1 out", "do clear ip bgp 10.0.12.2 soft out"],
         revert=["router bgp 65001", "neighbor 10.0.12.2 filter-list 1 out", "do clear ip bgp 10.0.12.2 soft out"],
         probe=("R2", "show ip bgp 200.2.0.0 255.255.255.0", r"not in table"), settle=30),
    dict(inject=["no ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0", "ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0 le 32",
                 "do clear ip eigrp neighbors soft"],
         revert=["no ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0 le 32", "ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0",
                 "do clear ip eigrp neighbors soft"],
         probe=("R1", "show ip prefix-list DEFAULT-ONLY", r"(?m)seq 5 permit 0\.0\.0\.0/0\s*$"), settle=30),
    dict(inject=["no ip prefix-list NO-MGMT seq 10 permit 0.0.0.0/0 le 32", "do clear ip eigrp neighbors soft"],
         revert=["ip prefix-list NO-MGMT seq 10 permit 0.0.0.0/0 le 32", "do clear ip eigrp neighbors soft"],
         probe=("R1", "show ip route 10.4.1.0", r"entry for 10\.4\.1\.0/24"), settle=30)]
for _f, _l in zip(LAB["faults"], LIVE):
    _f.update(_l)
LAB["settle"] = 60
LAB["checks"] += [("R4", "show ip route eigrp", r"D\*EX\s+0\.0\.0\.0/0\b"),
                  ("R4", "show ip route 100.1.0.0", r"not in table"), ("R1", "show ip route 10.4.10.0", r"not in table"),
                  ("R2", "show ip bgp 200.2.0.0 255.255.255.0", r"not in table")]
