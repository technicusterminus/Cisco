BFD = " bfd interval 300 min_rx 300 multiplier 3"

LAB = dict(
    cml_version="0.3.0", slug="E3-BFD-OSPF", num="E3", title="BFD für schnelle Fehlererkennung mit OSPF", minutes=75, level="mittel",
    summary=("Vergleiche denselben stillen Paketverlust mit und ohne BFD. Drei CSR1000v mit IOS XE bilden ein "
             "OSPF-Dreieck. R1 und R2 bleiben über R3 erreichbar, wenn der direkte Pfad ausfällt."),
    goals=["Den Ausfall hinter einem Switch ohne BFD messen und die Dead-Timer-Verzögerung erklären.",
           "BFD auf Interface-Ebene und als OSPF-Client konfigurieren.",
           "Mit `show bfd neighbors` und `show bfd neighbors details` Sitzungen, Timer und Clients prüfen.",
           "Erklären, wie sich die Erkennungszeit aus den Timern beider Seiten ergibt."],
    tags=[("1.8", "Bidirectional Forwarding Detection", 7), ("1.10.b", "OSPF: Nachbarschaft und Authentisierung", 10)],
    diagram="""
   R1 Lo1 10.1.1.1/24              R2 Lo1 10.2.2.2/24
   R1 ──Gi1── SW ──Gi1── R2
    │ Gi2                  Gi2 │
    └──── Gi1  R3  Gi2 ────────┘
""",
    nets=[("R1 Gi1 – SW – R2 Gi1", "10.0.12.0/24 (R1 .1, R2 .2)"),
          ("R1 Gi2 – R3 Gi1", "10.0.13.0/30 (.1/.2)"),
          ("R2 Gi2 – R3 Gi2", "10.0.23.0/30 (R2 .1, R3 .2)"),
          ("LANs (Loopback1)", "R1 10.1.1.0/24, R2 10.2.2.0/24")],
    topo_text=("Der direkte Weg R1–SW–R2 ist der kürzeste (Kosten 1 je Link), der Umweg über R3 kostet einen Link mehr. Für beide Messläufe unterbrichst du nur den Port zwischen SW und R2. "
               "In CML wählst du diesen Link in der Workbench, setzt unter **Link Conditioning → Loss** 100 % und aktivierst die Einstellung. Zur Wiederherstellung deaktivierst du Link Conditioning. R1 bleibt am Switch angeschlossen. "
               "Miss auf R1 den Verlust der direkten Nachbarschaft; Routenwechsel und Ping-Lücken sind separate Beobachtungen."),
    steps=[
        dict(t="OSPF aufbauen.", body="Auf R1, R2 und R3: `router ospf 1` mit eigener `router-id` und `network`-Anweisungen für alle Links und LANs in Area 0.",
             check="`show ip ospf neighbor` auf R1 zeigt R2 und R3 in FULL. `show ip route 10.2.2.2` führt über 10.0.12.2 (direkter Weg).",
             think="Welche Kosten hat der Weg über R3, und warum wird er jetzt nicht benutzt?"),
        dict(t="Ausfall ohne BFD messen.", body="Öffne die R1-Konsole. Notiere aus `show ip ospf neighbor` die restliche Dead Time für R2. Prüfe mit `show clock` die Startzeit und unterbrich den Link SW–R2.",
             check="Auf R1 bleibt Gi1 up/up. Notiere Uhrzeit und Grund der OSPF-Meldung sowie den Next-Hop zu 10.2.2.2. Stelle den Link wieder her. Wiederhole erst, wenn beide Nachbarn FULL sind und der direkte Weg aktiv ist.",
             think="Warum erkennt R1 den Ausfall nicht sofort am Interface?"),
        dict(t="BFD-Timer am Interface setzen.", body="Auf R1, R2 und R3 an jedem Interface mit OSPF-Nachbarn: zuerst `bfd interval 300 min_rx 300 multiplier 3`, danach `no bfd echo`.",
             check="`show bfd neighbors` ist noch leer, weil noch kein Client (OSPF) die Sitzung anfordert.",
             think="Was legt `interval` fest, was `min_rx`, was `multiplier`?"),
        dict(t="OSPF als BFD-Client anmelden.", body="Unter `router ospf 1` auf allen Routern `bfd all-interfaces`.",
             check="`show bfd neighbors` listet pro Link eine Sitzung im Zustand Up. Die Detailansicht nennt OSPF als registrierten Client. `show ip ospf interface Gi1` nennt BFD.",
             think="Was ist der Unterschied zwischen `bfd all-interfaces` im Prozess und `ip ospf bfd` am Interface?"),
        dict(t="Ausfall mit BFD wiederholen.", body="Notiere die ausgehandelten Timer und die R1-Uhrzeit. Unterbrich denselben Link SW–R2 und lies auf R1 `show logging`, `show interfaces Gi1` und `show ip route 10.2.2.2`.",
             check="Gi1 bleibt auf R1 up/up. Ordne BFD-Down und OSPF-Nachbarverlust anhand der Meldungen ein. Vergleiche mit der Dead Time aus Lauf 1. Die BFD-Sitzung zu R3 bleibt Up. Prüfe den Ersatzweg über 10.0.13.2 und einen Ping von Loopback1. Stelle den Link wieder her und belege beide Up-Sitzungen und den direkten Next-Hop.",
             think="Wie lang ist die Erkennungszeit bei 300 ms und Multiplier 3, und wovon hängt sie ab?"),
        dict(t="Gegenprobe ohne BFD am Direktlink.", body="Setze auf R1 und R2 unter Gi1 jeweils `ip ospf bfd disable`. Warte auf zwei FULL-Nachbarn und den direkten Next-Hop auf R1. Prüfe, dass nur die Sitzung zu R3 Up bleibt. Wiederhole den Verlusttest aus Schritt 2 und protokolliere die Restlaufzeit und den Grund des Nachbarverlusts auf R1.", check="Stelle den Link wieder her. Entferne auf beiden Gi1 den Override mit `no ip ospf bfd disable`. Belege auf R1 beide FULL-Nachbarn, beide BFD-Sitzungen Up und den direkten Next-Hop."),
        dict(t="Weitere Clients einordnen.", body="Dieses Lab nutzt nur OSPF.",
             think="Wie bindest du BFD an BGP (`neighbor … fall-over bfd`) und an eine statische Route (`ip route static bfd …`)?")],
    answers=[
        ("1", "Die Kosten sind 1 (R1→R3) + 1 (R3→R2) + 1 (Loopback) = 3 gegen 1 + 1 = 2 über den Switch. Der Weg über R3 hat die höheren Kosten und wird nur als Backup bereitgehalten."),
        ("2", "Der Link zum Switch bleibt aktiv, nur die Gegenseite ist weg. R1 sieht Carrier und erkennt den Fehler erst am **Dead-Timer** (Standard bei Broadcast: 40 s, vier Hello-Intervalle à 10 s)."),
        ("3", "`interval` ist das Sendeintervall der eigenen Pakete, `min_rx` das kürzeste Empfangsintervall, das du akzeptierst, `multiplier` die Zahl verlorener Pakete, bis die Sitzung als down gilt."),
        ("4", "`bfd all-interfaces` meldet alle OSPF-Interfaces des Prozesses an, `ip ospf bfd` wirkt nur am Interface. Am Interface lässt sich BFD mit `ip ospf bfd disable` auch gezielt abschalten, selbst wenn der Prozess `all-interfaces` hat. Das ist eine klassische Fehlerquelle."),
        ("5", "Die Erkennungszeit ist **Multiplier der Gegenseite × größeres von (eigenes min_rx, Tx-Intervall der Gegenseite)**. Hier 3 × 300 ms = 900 ms. Die Gegenrichtung wird separat berechnet."),
        ("7", "BGP: `neighbor <IP> fall-over bfd` (bei Single-Hop-eBGP). Statische Route: `ip route static bfd <Interface> <Next-Hop>` plus die statische Route, die dann nur bei lebender BFD-Sitzung installiert bleibt.")],
    nodes=[
        dict(name="R1", type="csr", x=200, y=100,
             base="""
interface GigabitEthernet1
 ip address 10.0.12.1 255.255.255.0
 no shutdown
interface GigabitEthernet2
 ip address 10.0.13.1 255.255.255.252
 no shutdown
interface Loopback1
 ip ospf network point-to-point
 ip address 10.1.1.1 255.255.255.0""",
             sol="""
router ospf 1
 router-id 1.1.1.1
 network 10.0.12.0 0.0.0.255 area 0
 network 10.0.13.0 0.0.0.3 area 0
 network 10.1.1.0 0.0.0.255 area 0
 bfd all-interfaces
interface GigabitEthernet1
 bfd interval 300 min_rx 300 multiplier 3
 no bfd echo
interface GigabitEthernet2
 bfd interval 300 min_rx 300 multiplier 3
 no bfd echo"""),
        dict(name="R2", type="csr", x=500, y=100,
             base="""
interface GigabitEthernet1
 ip address 10.0.12.2 255.255.255.0
 no shutdown
interface GigabitEthernet2
 ip address 10.0.23.1 255.255.255.252
 no shutdown
interface Loopback1
 ip ospf network point-to-point
 ip address 10.2.2.2 255.255.255.0""",
             sol="""
router ospf 1
 router-id 2.2.2.2
 network 10.0.12.0 0.0.0.255 area 0
 network 10.0.23.0 0.0.0.3 area 0
 network 10.2.2.0 0.0.0.255 area 0
 bfd all-interfaces
interface GigabitEthernet1
 bfd interval 300 min_rx 300 multiplier 3
 no bfd echo
interface GigabitEthernet2
 bfd interval 300 min_rx 300 multiplier 3
 no bfd echo"""),
        dict(name="R3", type="csr", x=350, y=300,
             base="""
interface GigabitEthernet1
 ip address 10.0.13.2 255.255.255.252
 no shutdown
interface GigabitEthernet2
 ip address 10.0.23.2 255.255.255.252
 no shutdown""",
             sol="""
router ospf 1
 router-id 3.3.3.3
 network 10.0.13.0 0.0.0.3 area 0
 network 10.0.23.0 0.0.0.3 area 0
 bfd all-interfaces
interface GigabitEthernet1
 bfd interval 300 min_rx 300 multiplier 3
 no bfd echo
interface GigabitEthernet2
 bfd interval 300 min_rx 300 multiplier 3
 no bfd echo"""),
        dict(name="SW", type="switch", x=350, y=100)],
    links=[("R1", "Gi1", "SW", "port0"), ("R2", "Gi1", "SW", "port1"),
           ("R1", "Gi2", "R3", "Gi1"), ("R2", "Gi2", "R3", "Gi2")],
    staggered=True,
    tickets=["Beim Verlusttest auf SW–R2 verliert R1 den OSPF-Nachbarn R2 erst nach Ablauf der verbleibenden Dead Time. `show bfd neighbors` auf R1 zeigt keine Sitzung zu R2 im Zustand Up.",
             "Die BFD-Sitzung zwischen R1 und R3 fehlt; auf R1 steht für Gi2 keine Sitzung in `show bfd neighbors`.",
             "Nach Reparatur von Ticket 1 ist die Sitzung Up. Beim erneuten Verlusttest hat R1 für den BFD-Nachbarn R2 eine nominelle Erkennungszeit von 9 Sekunden. Prüfe den empfangenen Multiplier vor dem Test.",
             "Trotz funktionierendem Direktweg läuft der Verkehr von R1 zu 10.2.2.2 über R3.",
             "Zwischen R3 und R2 gibt es keine BFD-Sitzung, auch nachdem R2 BFD im OSPF angemeldet hat."],
    faults=[
        dict(node="R2", old=" bfd all-interfaces", new=None,
             find="`show ip ospf interface Gi1` auf R2 nennt kein BFD. `show running-config | section router ospf` auf R2 enthält kein `bfd all-interfaces`. Auf R1 bleibt die Sitzung zu R2 Down.",
             cause="R2 hat OSPF nicht als BFD-Client angemeldet. R1 sendet BFD-Pakete, R2 hat dafür keine Sitzung und antwortet nicht. Der OSPF-Dead-Timer bleibt die einzige Erkennung.",
             fix="`bfd all-interfaces` unter `router ospf 1` auf R2."),
        dict(node="R1", old=BFD, new=None, nth=1,
             find="`show running-config interface Gi2` auf R1 enthält keine `bfd interval`-Zeile; Gi1 hat sie. `show bfd neighbors` zeigt keine Sitzung zu 10.0.13.2.",
             cause="Ohne `bfd interval …` am Interface gibt es keine Timer für die Sitzung. OSPF meldet den Nachbarn zwar an, BFD startet aber nicht.",
             fix="`bfd interval 300 min_rx 300 multiplier 3` unter Gi2 auf R1."),
        dict(node="R2", old=BFD, new=" bfd interval 300 min_rx 300 multiplier 30", nth=0,
             find="`show bfd neighbors details` auf R1 zeigt beim Nachbarn 10.0.12.2 den Received Multiplier 30. Die Erkennung dauert 30 × 300 ms = 9 s.",
             cause="R2 sendet Multiplier 30. R1 darf den Nachbarn erst nach 30 ausgebliebenen Paketen für tot erklären. Maßgeblich ist hier der von R2 angekündigte Multiplier.",
             fix="`bfd interval 300 min_rx 300 multiplier 3` unter Gi1 auf R2."),
        dict(node="R1", old=None, new=" ip ospf cost 10", ctx="interface GigabitEthernet1", nth=1,
             find="`show ip ospf interface brief` auf R1 zeigt Kosten 10 für Gi1. `show ip route 10.2.2.2` zeigt den Next-Hop 10.0.13.2 (R3), nicht 10.0.12.2.",
             cause="Der manuell gesetzte OSPF-Cost 10 macht den Direktweg teurer (11) als den Umweg über R3 (3). Der Backup-Pfad ist der aktive Pfad.",
             fix="`ip ospf cost 10` unter Gi1 auf R1 entfernen."),
        dict(node="R3", old=None, new=" ip ospf bfd disable", ctx="interface GigabitEthernet2", nth=1,
             find="`show running-config interface Gi2` auf R3 enthält `ip ospf bfd disable`. Das überschreibt `bfd all-interfaces` des Prozesses.",
             cause="Die Interface-Einstellung gewinnt gegen die Prozess-Einstellung: OSPF meldet den Nachbarn an Gi2 nicht bei BFD an.",
             fix="`ip ospf bfd disable` unter Gi2 auf R3 entfernen.")],
    verify=["show ip ospf neighbor", "show ip ospf interface brief", "show bfd neighbors", "show bfd neighbors details",
            "show ip route 10.2.2.2", "ping 10.2.2.2 source Loopback1 repeat 5"],
    verify_table=[("`show bfd neighbors` auf R1", "zwei Sitzungen (10.0.12.2 und 10.0.13.2) im Zustand Up"),
                  ("`show bfd neighbors details` auf R1", "OSPF registriert, eigener und empfangener Multiplier 3, Intervall 300 ms"),
                  ("`show ip route 10.2.2.2` auf R1", "Next-Hop 10.0.12.2; nach dem Ausfall 10.0.13.2")],
    caveat=("CML benötigt die Node-Definition csr1000v mit installiertem CSR1000v-Referenzimage. "
            "Prüfe vor der Messung in `show bfd neighbors details` den Zustand Up, OSPF als Client und die ausgehandelten Timer. "
            "Prüfe nach der Clientanmeldung in den Sitzungsdetails, ob Echo tatsächlich aus ist. Bei `using echo function` setze `no bfd echo` erneut auf den beteiligten Interfaces. Der [Live-Vergleich auf CSR1000v](Messprotokoll.md) zeigt die R1-Meldungen für beide Betriebsarten. 900 ms sind bei 300 ms × 3 ein nomineller Detektionswert. Hostlast, SPF und FIB beeinflussen die beobachtete Unterbrechung."),
    teilc=[("`bfd all-interfaces` steht im OSPF, trotzdem gibt es keine BFD-Sitzung. Was prüfst du?",
            "**Interface-Timer, Gegenseite und Interface-Override.** 1) Hat das Interface `bfd interval …`? 2) Meldet auch die Gegenseite BFD an (`show ip ospf interface`)? 3) Steht am Interface `ip ospf bfd disable`? 4) Ist der OSPF-Nachbar überhaupt FULL? BFD wird erst nach einer aufgebauten Nachbarschaft angefordert."),
           ("Was ist der Unterschied zwischen BFD im Asynchronous Mode und im Echo Mode?",
            "**Asynchron schicken sich beide Seiten periodisch Control-Pakete, im Echo-Modus schickt eine Seite Pakete, die der Nachbar nur zurückspiegelt.** Der Echo-Weg prüft den Forwarding-Pfad des Nachbarn, ohne dessen Control Plane zu belasten. Die Control-Pakete laufen dann mit niedrigerer Rate weiter."),
           ("Warum ist ein sehr aggressives BFD-Intervall (50 ms) nicht immer eine gute Idee?",
            "**Kurze Timer erhöhen die CPU-Last und machen das Netz anfällig für Flapping.** Ein kurzer Aussetzer oder Last-Spitze lässt die Sitzung fallen, der Routing-Prozess berechnet neu, und das erzeugt oft mehr Instabilität, als es schützt. Auf Hardware mit BFD im Line-Card-Offload geht das, in virtuellen Umgebungen nicht.")],
    exam=["BFD erkennt Ausfälle unabhängig vom Routing-Protokoll in Millisekunden; die Routing-Protokolle melden sich als Clients an.",
          "Konfiguration: Timer am Interface (`bfd interval … min_rx … multiplier …`), Client im Protokoll (`bfd all-interfaces`, `neighbor … fall-over bfd`).",
          "Erkennungszeit = Multiplier der Gegenseite × max(eigenes min_rx, Tx der Gegenseite).",
          "`ip ospf bfd disable` am Interface schlägt `bfd all-interfaces` im Prozess.",
          "Fehlersuche: `show bfd neighbors [details]`, `show ip ospf interface`, `debug bfd packet` (kurz)."],
)
