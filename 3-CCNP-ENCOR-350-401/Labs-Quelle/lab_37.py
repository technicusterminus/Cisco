def lo(n, addr, mask="255.255.255.0"):
    return f"interface Loopback{n}\n ip address {addr} {mask}"


def gi(n, addr):
    return f"interface GigabitEthernet0/{n}\n ip address {addr} 255.255.255.252\n no shutdown"


def ospf(rid, nets):
    return "\n".join(["router ospf 1", f" router-id {rid}"] + [f" network {n} area 0" for n in nets])


LAB = dict(
    cml_title="Route-Maps · Match-Logik, Redistribution",
    slug="37-RouteMap-Logik-Redistribution", num="37",
    title="Route-Maps: Match-Logik, Sequenzen und Prefix-Listen bei der Redistribution", minutes=100, level="mittel",
    summary=("Route-Maps kommen in den Labs 03, 26, 27, 29 und 34 vor, dort aber immer als Mittel zum Zweck. Hier ist "
             "die Route-Map selbst das Thema: wie IOS die Sequenzen abarbeitet, wann zwei `match`-Bedingungen UND und "
             "wann ODER bedeuten, was das stille `deny` am Ende bewirkt und wie `ge`/`le` in einer Prefix-Liste zählen. "
             "Als Spielfeld dient die Redistribution von Connected- und statischen Routen nach OSPF, weil man jedes "
             "Ergebnis direkt in der Routing-Tabelle des Nachbarn ablesen kann."),
    goals=["Die Abarbeitung einer Route-Map vorhersagen: Sequenzen in Reihenfolge, erster Treffer gewinnt, am Ende stilles `deny`.",
           "UND (mehrere `match`-Zeilen) und ODER (mehrere Werte in einer `match`-Zeile) gezielt einsetzen.",
           "Prefix-Listen mit `ge` und `le` so schreiben, dass genau die gewünschten Präfixlängen passen.",
           "Mit `set metric`, `set metric-type` und `set tag` die Eigenschaften externer OSPF-Routen steuern.",
           "Einen Route-Tag weiter hinten im Netz mit `distribute-list route-map … in` auswerten und die Wirkung auf RIB und LSDB unterscheiden."],
    tags=[("3.2.b", "OSPFv2 und OSPFv3", 86), ("3.2.a", "EIGRP und OSPF vergleichen", 45)],
    diagram="""
  R1 (ASBR) ──────────────── R2 ──────────────── R3
       Gi0/0          Gi0/0     Gi0/1      Gi0/0
  Lo1–Lo3 172.16.1–3.0/24                    Beobachter
  statisch auf Null0: 10.50.0.0/16, 10.50.1.0/24 (Tag 7),
  10.50.2.0/25, 10.50.3.0/26, 192.168.100.0/24 (Tag 7)
""",
    nets=[("R1 Gi0/0 – R2 Gi0/0", "10.0.12.0/30 (.1/.2), OSPF Area 0"),
          ("R2 Gi0/1 – R3 Gi0/0", "10.0.23.0/30 (.1/.2), OSPF Area 0"),
          ("R1 Loopback1 bis 3", "172.16.1.1/24 bis 172.16.3.1/24, nicht im OSPF"),
          ("R1 statisch auf Null0", "10.50.0.0/16, 10.50.1.0/24 Tag 7, 10.50.2.0/25, 10.50.3.0/26, 192.168.100.0/24 Tag 7")],
    topo_text=("Loopback0: R1 10.255.0.1 bis R3 10.255.0.3 (/32), alle in Area 0. Adressen, OSPF und die statischen "
               "Routen sind vorhanden. Du baust nur die Prefix-Liste und die Route-Maps.\n\n"
               "**Vorgaben, die am Ende gelten sollen:**\n\n"
               "1. Von den Loopbacks auf R1 gelangen nur Loopback1 und Loopback2 ins OSPF, als `O E2` mit Metrik 50 und Tag 100.\n"
               "2. Aus dem Block 10.50.0.0/16 gelangen nur Präfixe mit der Länge /24 oder /25 ins OSPF, alle als `O E1` mit Tag 200.\n"
               "3. Trägt eine solche statische Route den Tag 7, bekommt sie die Startmetrik 10, sonst 30.\n"
               "4. 192.168.100.0/24 verlässt R1 nicht, obwohl die Route ebenfalls Tag 7 trägt.\n"
               "5. R3 trägt keine Route mit Tag 100 in seine Routing-Tabelle ein. R2 behält sie."),
    steps=[
        dict(t="Ausgangslage erfassen.", body="Prüfe auf R1 `show ip route static` und `show ip route connected`, auf R2 und R3 `show ip route ospf`.",
             check="R2 und R3 kennen nur die Transitnetze und Loopback0-Adressen. Auf R1 tragen 10.50.1.0/24 und 192.168.100.0/24 in `show ip route 10.50.1.0` den Tag 7.",
             think="Woran siehst du in der Routing-Tabelle, dass eine Route einen Tag hat?"),
        dict(t="Redistribution ohne Route-Map.", body="Setze auf R1 unter `router ospf 1` testweise `redistribute connected subnets`.",
             predict="Welche Netze erscheinen auf R3 als `O E2`? Nur die drei Loopbacks oder mehr?",
             check="R3 sieht 172.16.1.0/24 bis 172.16.3.0/24 als `O E2` mit Metrik 20. Das Transitnetz 10.0.12.0/30 erscheint nicht als E2, weil es bereits intern bekannt ist. Entferne die Zeile wieder.",
             think="Warum ist eine Redistribution ohne Route-Map im Betrieb fast immer ein Fehler?"),
        dict(t="ODER in einer Zeile.", body="Vorgabe 1. Lege die Route-Map `CONN-TO-OSPF` an: Sequenz 10 `permit` mit `match interface Loopback1 Loopback2`, `set metric 50` und `set tag 100`. Verteile mit `redistribute connected subnets route-map CONN-TO-OSPF`.",
             predict="Was passiert mit Loopback3, für die es keine Sequenz gibt?",
             check="R3 zeigt 172.16.1.0/24 und 172.16.2.0/24 als `O E2` mit `[110/50]`. `show ip route 172.16.1.0` nennt `Tag 100`. 172.16.3.0/24 fehlt.",
             think="Zwei Werte in *einer* `match`-Zeile: Muss die Route beide erfüllen oder einen davon?"),
        dict(t="Prefix-Liste mit Längenbereich.", body="Vorgabe 2. Lege `ip prefix-list P50 seq 5 permit 10.50.0.0/16 ge 24 le 25` an. Prüfe mit `show ip prefix-list P50`.",
             predict="Welche der vier statischen Routen aus 10.50.0.0/16 passen: /16, /24, /25, /26?",
             think="Was würde `permit 10.50.0.0/16 le 25` (ohne `ge`) zusätzlich erlauben, und was `permit 10.50.0.0/16` ganz ohne `ge`/`le`?"),
        dict(t="UND über zwei Zeilen.", body="Vorgabe 3 und 4. Lege die Route-Map `STATIC-TO-OSPF` an. Sequenz 10 `permit`: `match ip address prefix-list P50` und in einer **zweiten Zeile** `match tag 7`, dazu `set metric 10`, `set metric-type type-1` und `set tag 200`. Verteile mit `redistribute static subnets route-map STATIC-TO-OSPF`.",
             predict="Welche statischen Routen erscheinen jetzt auf R3? Denk an 192.168.100.0/24 mit Tag 7 und an 10.50.2.0/25 ohne Tag.",
             check="R3 zeigt nur `O E1 10.50.1.0/24 [110/12]` mit Tag 200. 192.168.100.0/24 und 10.50.2.0/25 fehlen.",
             think="Warum ist die Metrik auf R3 12 und nicht 10?"),
        dict(t="Zweite Sequenz.", body="Ergänze Sequenz 20 `permit` mit `match ip address prefix-list P50`, `set metric 30`, `set metric-type type-1` und `set tag 200`.",
             predict="Bekommt 10.50.1.0/24 jetzt Metrik 10 oder 30? Es passt ja auf beide Sequenzen.",
             check="R3: `O E1 10.50.1.0/24 [110/12]` und `O E1 10.50.2.0/25 [110/32]`, beide mit Tag 200. 10.50.0.0/16, 10.50.3.0/26 und 192.168.100.0/24 fehlen.",
             think="Was würde passieren, wenn du die beiden Sequenzen vertauschst (Nummern 10 und 20 tauschen)?"),
        dict(t="Das stille `deny` sichtbar machen.", body="Lies `show route-map STATIC-TO-OSPF` und `show ip ospf database external` auf R1.",
             check="Es gibt genau vier Type-5-LSAs von R1: zwei 172.16-Netze und zwei 10.50-Netze. 192.168.100.0/24 hat kein LSA, obwohl keine Zeile es ausdrücklich verbietet. `show route-map` zeigt dir die Sequenzen, zählt bei der Redistribution aber keine Treffer. Den Beweis liefert die LSDB.",
             think="Wie würdest du eine Route-Map schreiben, die *nur* 192.168.100.0/24 verbietet und alles andere unverändert durchlässt?"),
        dict(t="Tag weiter hinten auswerten.", body="Vorgabe 5. Lege auf R3 die Route-Map `R3-IN` an: Sequenz 10 `deny` mit `match tag 100`, Sequenz 20 `permit` ohne `match`. Setze unter `router ospf 1` den Befehl `distribute-list route-map R3-IN in`.",
             predict="Verschwinden die Netze 172.16.1.0/24 und 172.16.2.0/24 nur auf R3 oder auch auf R2? Und aus der LSDB von R3?",
             check="R3: keine 172.16-Routen mehr in `show ip route`, die Type-5-LSAs stehen weiter in `show ip ospf database external`. R2: beide Routen vorhanden. Die 10.50-Netze sind auf R3 weiter da.",
             think="Was wäre ohne Sequenz 20 passiert?"),
        dict(t="Zuordnen.", body="Schreibe aus dem Gedächtnis für jede Zeile auf, ob sie UND, ODER oder keines von beiden bedeutet: zwei `match`-Zeilen in einer Sequenz, zwei Werte in einer `match`-Zeile, zwei Sequenzen mit je einer `match`-Zeile, eine Sequenz ohne `match`.")],
    answers=[
        ("1", "`show ip route 10.50.1.0` nennt unter `Known via \"static\"` die Zeile `Tag 7`. In der Kurzansicht von `show ip route` stehen Tags nicht."),
        ("2", "Alle drei Loopbacks erscheinen als E2 mit Metrik 20, und jedes weitere Interface, das man später anlegt, ebenfalls, ohne dass es jemand merkt. Die Transitnetze sind schon intern in OSPF, deshalb bevorzugt OSPF die interne Route. Ohne Route-Map gibt es keine Auswahl, keine Metrik und keinen Tag."),
        ("3", "**Einen davon (ODER).** Loopback3 passt auf keine Sequenz und fällt durch das stille `deny` am Ende. Eine Route-Map, die nur `permit`-Sequenzen hat, ist deshalb immer zugleich ein Filter."),
        ("4", "Passen: **/24 und /25**, also 10.50.1.0/24 und 10.50.2.0/25. Nicht passen: /16 (kürzer als `ge 24`) und /26 (länger als `le 25`). `le 25` ohne `ge` erlaubt alle Längen von 16 bis 25, also auch das /16. Ganz ohne `ge`/`le` passt nur exakt 10.50.0.0/16."),
        ("5", "Nur **10.50.1.0/24**. Zwei `match`-Zeilen in einer Sequenz sind UND: 192.168.100.0/24 hat Tag 7, liegt aber nicht in P50. 10.50.2.0/25 liegt in P50, hat aber keinen Tag. Metrik 12: Bei E1 addiert OSPF die internen Kosten bis zum ASBR, hier zwei Gigabit-Links mit je Kosten 1."),
        ("6", "**Metrik 10.** IOS prüft die Sequenzen in aufsteigender Reihenfolge und hört beim ersten Treffer auf. Vertauscht man die Nummern, trifft die allgemeine Sequenz zuerst: Beide Netze bekämen Metrik 30, die speziellere Sequenz würde nie erreicht. Spezielles gehört nach vorn."),
        ("7", "Vier Type-5-LSAs: 172.16.1.0, 172.16.2.0, 10.50.1.0, 10.50.2.0. Jede Route-Map endet mit einem stillen `deny`. Um *nur* ein Netz zu verbieten: Sequenz 10 `deny` mit `match ip address prefix-list` für dieses Netz, Sequenz 20 `permit` ohne `match` (passt auf alles)."),
        ("8", "Nur auf **R3**, und nur in der Routing-Tabelle. `distribute-list … in` filtert in OSPF nach der SPF-Berechnung, die LSDB bleibt auf allen Routern der Area gleich. Ohne Sequenz 20 hätte das stille `deny` alle OSPF-Routen aus der Routing-Tabelle von R3 entfernt, auch die internen."),
        ("9", "**UND:** zwei `match`-Zeilen in einer Sequenz. **ODER:** zwei Werte in einer `match`-Zeile, ebenso zwei Sequenzen (die erste passende gewinnt). **Keines:** eine Sequenz ohne `match` passt auf alles. Bei `permit` ist sie ein „Rest erlauben“, bei `deny` ein „Rest verbieten“.")],
    nodes=[
        dict(name="R1", type="router", x=0, y=200,
             base="\n".join([lo(0, "10.255.0.1", "255.255.255.255"), gi(0, "10.0.12.1")]
                            + [lo(k, f"172.16.{k}.1") for k in (1, 2, 3)]
                            + ["ip route 10.50.0.0 255.255.0.0 Null0",
                               "ip route 10.50.1.0 255.255.255.0 Null0 tag 7",
                               "ip route 10.50.2.0 255.255.255.128 Null0",
                               "ip route 10.50.3.0 255.255.255.192 Null0",
                               "ip route 192.168.100.0 255.255.255.0 Null0 tag 7",
                               ospf("10.255.0.1", ["10.0.12.0 0.0.0.3", "10.255.0.1 0.0.0.0"])]),
             sol="\n".join(["ip prefix-list P50 seq 5 permit 10.50.0.0/16 ge 24 le 25",
                            "route-map CONN-TO-OSPF permit 10", " match interface Loopback1 Loopback2",
                            " set metric 50", " set tag 100",
                            "route-map STATIC-TO-OSPF permit 10", " match ip address prefix-list P50", " match tag 7",
                            " set metric 10", " set metric-type type-1", " set tag 200",
                            "route-map STATIC-TO-OSPF permit 20", " match ip address prefix-list P50",
                            " set metric 30", " set metric-type type-1", " set tag 200",
                            "router ospf 1", " redistribute connected subnets route-map CONN-TO-OSPF",
                            " redistribute static subnets route-map STATIC-TO-OSPF"])),
        dict(name="R2", type="router", x=200, y=200,
             base="\n".join([lo(0, "10.255.0.2", "255.255.255.255"), gi(0, "10.0.12.2"), gi(1, "10.0.23.1"),
                             ospf("10.255.0.2", ["10.0.12.0 0.0.0.3", "10.0.23.0 0.0.0.3", "10.255.0.2 0.0.0.0"])]),
             sol=""),
        dict(name="R3", type="router", x=400, y=200,
             base="\n".join([lo(0, "10.255.0.3", "255.255.255.255"), gi(0, "10.0.23.2"),
                             ospf("10.255.0.3", ["10.0.23.0 0.0.0.3", "10.255.0.3 0.0.0.0"])]),
             sol="\n".join(["route-map R3-IN deny 10", " match tag 100", "route-map R3-IN permit 20",
                            "router ospf 1", " distribute-list route-map R3-IN in"]))],
    links=[("R1", "Gi0/0", "R2", "Gi0/0"), ("R2", "Gi0/1", "R3", "Gi0/0")],
    staggered=True,
    tickets=["R2 kennt 10.50.0.0/16 als externe OSPF-Route. Laut Vorgabe 2 dürfen aus diesem Block nur /24 und /25 ins OSPF.",
             "R2 kennt 192.168.100.0/24 als `O E1` mit Metrik 11. Das Netz soll R1 nicht verlassen.",
             "Weder R2 noch R3 kennen 172.16.1.0/24 und 172.16.2.0/24. Auf R1 sind Loopback1 und Loopback2 `up/up`.\n\n"
             "Prüfe auf R1, welche Route-Maps es gibt und welche an der Redistribution hängt. Belege die Reparatur mit "
             "`show ip ospf database external 172.16.1.0` auf R2.",
             "Auf R2 erscheint 10.50.2.0/25 als `O E2` mit Metrik 30, 10.50.1.0/24 dagegen als `O E1`. Beide sollen E1 sein.",
             "R3 hat keine 10.50-Netze in der Routing-Tabelle, dafür 172.16.1.0/24 und 172.16.2.0/24. Auf R2 ist alles wie vorgesehen."],
    faults=[
        dict(node="R1", old="ip prefix-list P50 seq 5 permit 10.50.0.0/16 ge 24 le 25",
             new="ip prefix-list P50 seq 5 permit 10.50.0.0/16 le 25",
             find="`show ip ospf database external 10.50.0.0` auf R2 nennt R1 als Absender. `show ip prefix-list P50` auf R1 nennt nur `le 25`, kein `ge`.",
             cause="Ohne `ge` beginnt der Längenbereich bei der Länge des Präfixes selbst, hier /16. Damit passt auch 10.50.0.0/16.",
             fix="`ip prefix-list P50 seq 5 permit 10.50.0.0/16 ge 24 le 25` auf R1."),
        dict(node="R1", ctx="route-map STATIC-TO-OSPF permit 10", old=" match ip address prefix-list P50", new=None,
             find="`show route-map STATIC-TO-OSPF` auf R1: Sequenz 10 enthält nur noch `match tag 7`. `show ip route 192.168.100.0` auf R1 nennt Tag 7.",
             cause="Aus der UND-Bedingung (Prefix-Liste und Tag) ist eine reine Tag-Bedingung geworden. Jede statische Route mit Tag 7 passt, auch 192.168.100.0/24.",
             fix="In Sequenz 10 wieder `match ip address prefix-list P50` ergänzen."),
        dict(node="R1", old=" redistribute connected subnets route-map CONN-TO-OSPF",
             new=" redistribute connected subnets route-map CONN-TO-OPSF",
             find="`show running-config | section router ospf` auf R1 nennt `CONN-TO-OPSF`. `show route-map` kennt nur `CONN-TO-OSPF` und `STATIC-TO-OSPF`, eine Route-Map `CONN-TO-OPSF` gibt es nicht.",
             cause="Die Redistribution verweist auf eine Route-Map, die es nicht gibt (Tippfehler). IOS meldet das nicht, sondern verteilt dann gar nichts.",
             fix="Unter `router ospf 1`: `no redistribute connected subnets route-map CONN-TO-OPSF`, dann `redistribute connected subnets route-map CONN-TO-OSPF`."),
        dict(node="R1", ctx="route-map STATIC-TO-OSPF permit 20", old=" set metric-type type-1", new=None,
             find="`show route-map STATIC-TO-OSPF` auf R1: Sequenz 20 setzt keinen Metriktyp. `show ip ospf database external 10.50.2.0` auf R2 nennt `Metric Type: 2`.",
             cause="`set`-Befehle gelten nur für die Sequenz, in der sie stehen. Sequenz 20 übernimmt nichts aus Sequenz 10, ohne eigenen Metriktyp gilt der Standard E2.",
             fix="In Sequenz 20 `set metric-type type-1` ergänzen."),
        dict(node="R3", old=" match tag 100", new=" match tag 200",
             find="`show route-map R3-IN` auf R3 nennt `match tag 200`. `show ip ospf database external` auf R3 enthält alle vier LSAs, die Routing-Tabelle aber nur die 172.16-Netze.",
             cause="Der lokale Filter prüft den falschen Tag und entfernt die statischen Netze (Tag 200) statt der Loopbacks (Tag 100).",
             fix="In `R3-IN` Sequenz 10: `no match tag 200`, `match tag 100`, danach `clear ip route *`.")],
    verify=["show ip prefix-list P50", "show route-map                 ! Sequenzen, match und set",
            "show ip route ospf", "show ip route 10.50.1.0         ! Tag, Metrik, Typ",
            "show ip ospf database external", "show ip ospf database external 10.50.2.0   ! Metric Type"],
    verify_table=[("`show ip route ospf` auf R2", "`O E2` 172.16.1.0/24 und 172.16.2.0/24 `[110/50]`, `O E1` 10.50.1.0/24 `[110/11]` und 10.50.2.0/25 `[110/31]`"),
                  ("`show ip route ospf` auf R3", "`O E1` 10.50.1.0/24 `[110/12]` und 10.50.2.0/25 `[110/32]`, keine 172.16-Netze"),
                  ("`show ip route 10.50.1.0` auf R3", "`Tag 200`, `type extern 1`"),
                  ("`show ip ospf database external` auf R1", "vier Type-5-LSAs, keines für 10.50.0.0/16, 10.50.3.0/26, 172.16.3.0/24 oder 192.168.100.0/24"),
                  ("`show ip ospf database external` auf R3", "dieselben vier LSAs wie auf R1")],
    checks=[("R3", "show ip route ospf", r"10\.50\.1\.0/24 \[110/12\]"), ("R3", "show ip route ospf", r"10\.50\.2\.0/25 \[110/32\]"),
            ("R2", "show ip route ospf", r"172\.16\.1\.0/24 \[110/50\]"),
            ("R3", "show ip route ospf", r"172\.16\.1\.0", False),
            ("R2", "show ip route 192.168.100.0", r"not in table")],
    teilc=[("Eine Sequenz lautet `route-map X deny 10` mit `match ip address 10`. Die ACL 10 enthält `deny 10.1.1.0 0.0.0.255`. Was passiert mit 10.1.1.0/24?",
            "**Die Sequenz passt nicht, die Route geht zur nächsten Sequenz.** Das `deny` in der ACL heißt nur „kein Treffer“. Ob die Route verworfen oder übernommen wird, entscheidet allein `permit` oder `deny` der Route-Map-Sequenz. Eine doppelte Verneinung lässt die Route also nicht durch, sondern einfach weiterlaufen. Folgt keine passende Sequenz mehr, greift das stille `deny`."),
           ("Unter `router ospf 1` steht `redistribute static subnets route-map RM`, aber `RM` existiert nicht. Was wird verteilt?",
            "**Nichts.** Bei der Redistribution gilt eine nicht vorhandene Route-Map wie eine, die alles verbietet. Bei einem BGP-Nachbarn mit nicht vorhandener Route-Map ist es genauso. Bei PBR ist es anders: Fehlt die Route-Map, wird normal geroutet. Deshalb nach jeder Änderung `show route-map` lesen."),
           ("Kann man in einer Route-Map für die Redistribution `continue` verwenden, um nach einem Treffer eine weitere Sequenz auszuwerten?",
            "**Nein, `continue` gibt es nur in BGP-Route-Maps.** Bei der Redistribution endet die Auswertung immer beim ersten Treffer. Wer zwei Eigenschaften kombinieren will, schreibt alle `set`-Befehle in jede passende Sequenz (siehe Ticket 4). Lab 38 zeigt `continue` bei BGP."),
           ("Was ist der Unterschied zwischen `match ip address prefix-list P` und `match ip address P`?",
            "**Ohne `prefix-list` erwartet IOS eine ACL mit diesem Namen oder dieser Nummer.** Mit einer Standard-ACL prüft man nur die Netzadresse, nicht die Präfixlänge: `permit 10.50.0.0 0.0.255.255` trifft das /16, das /24 und das /26 gleichermaßen. Für Routenfilter ist die Prefix-Liste das genauere Werkzeug.")],
    exam=["Route-Map: Sequenzen aufsteigend, erster Treffer gewinnt, am Ende stilles `deny`.",
          "Mehrere `match`-Zeilen in einer Sequenz = UND. Mehrere Werte in einer `match`-Zeile = ODER.",
          "Sequenz ohne `match` passt auf alles. `permit` ohne `match` am Ende = Rest erlauben.",
          "`deny` in der ACL oder Prefix-Liste bedeutet „kein Treffer“, nicht „verwerfen“.",
          "Prefix-Liste: ohne `ge`/`le` exakte Länge. `ge` setzt die Untergrenze, `le` die Obergrenze, beide nur für Präfixe innerhalb des Netzes.",
          "`set`-Befehle wirken nur in ihrer Sequenz. Bei OSPF-Redistribution: `set metric`, `set metric-type type-1|type-2`, `set tag`.",
          "Nicht vorhandene Route-Map: Redistribution und BGP verteilen nichts, PBR routet normal."],
)

# Live-Test: je Fehler einspielen (inject), zurücknehmen (revert) und eine Probe, die nur im gesunden Zustand passt.
_KICK_R1 = [("R1", "clear ip ospf redistribution")]
LIVE = [
    dict(inject=["no ip prefix-list P50 seq 5", "ip prefix-list P50 seq 5 permit 10.50.0.0/16 le 25"],
         revert=["no ip prefix-list P50 seq 5", "ip prefix-list P50 seq 5 permit 10.50.0.0/16 ge 24 le 25"],
         probe=("R2", "show ip route 10.50.0.0 255.255.0.0", r"not in table"), settle=40, kick=_KICK_R1),
    dict(inject=["route-map STATIC-TO-OSPF permit 10", "no match ip address prefix-list P50"],
         revert=["route-map STATIC-TO-OSPF permit 10", "match ip address prefix-list P50"],
         probe=("R2", "show ip route 192.168.100.0", r"not in table"), settle=40, kick=_KICK_R1),
    dict(inject=["router ospf 1", "no redistribute connected subnets route-map CONN-TO-OSPF",
                 "redistribute connected subnets route-map CONN-TO-OPSF"],
         revert=["router ospf 1", "no redistribute connected subnets route-map CONN-TO-OPSF",
                 "redistribute connected subnets route-map CONN-TO-OSPF"],
         probe=("R2", "show ip route ospf", r"172\.16\.1\.0/24"), settle=40, kick=_KICK_R1),
    dict(inject=["route-map STATIC-TO-OSPF permit 20", "no set metric-type type-1"],
         revert=["route-map STATIC-TO-OSPF permit 20", "set metric-type type-1"],
         probe=("R2", "show ip route ospf", r"O E1\s+10\.50\.2\.0/25"), settle=40, kick=_KICK_R1),
    dict(inject=["route-map R3-IN deny 10", "no match tag 100", "match tag 200"],
         revert=["route-map R3-IN deny 10", "no match tag 200", "match tag 100"],
         probe=("R3", "show ip route ospf", r"10\.50\.1\.0/24"), settle=20, kick=[("R3", "clear ip route *")])]
for _f, _l in zip(LAB["faults"], LIVE):
    _f.update(_l)
LAB["settle"] = 60
