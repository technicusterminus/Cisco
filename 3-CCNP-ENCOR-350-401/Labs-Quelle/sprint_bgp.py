"""Independent, single-prefix IOS BGP decision exercises for the timed sprint."""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class _Path:
    path: str = "65110 65200"
    kind: str = "external"
    weight: int = 0
    lp: int = 100
    origin: str = "IGP"
    med: int | None = 0
    cost: int | None = 0  # None means the next hop cannot be resolved.
    age: int | None = None  # Continuous path age in minutes, for external ties.
    rid: int | None = None
    community: str = ""
    originator: int | None = None
    clusters: tuple[int, ...] = ()


def _i(path="65110 65200", *, cost=10, **attrs):
    return _Path(path, kind="internal", cost=cost, **attrs)


def _local(**attrs):
    return _Path("", kind="local", weight=32768, **attrs)


@dataclass(frozen=True)
class _Case:
    question: str
    winner: str
    reason: str
    check: str
    paths: tuple[_Path, ...]
    # Changes after the snapshot. None removes a path. Used for independent
    # offline verification only, never included in the learner's exhibit.
    changes: dict = field(default_factory=dict)
    mode: str = ""


_P = _Path
_CASES = (
    _Case("A core failure has just converged. Which path is now best?", "C",
          "A hat das größte Weight, sein Next Hop ist aber unerreichbar. Unter den gültigen Pfaden führt C mit Weight 150.",
          "Prüfe die Route zum Next Hop von A. Mit wiederhergestellter Auflösung würde A gewinnen.",
          (_i(weight=500, cost=None), _P(lp=220), _i(weight=150, cost=55), _P(weight=100))),
    _Case("Two routers in AS 65000 disagree about the exit. Which path wins on R1 itself?", "B",
          "Das lokale Weight 900 auf B schlägt selbst die Local Preference 500 auf D. Weight verlässt R1 nicht.",
          "Vergleiche einen zweiten Router ohne Weight-Regel. Bei denselben vier Pfaden gewinnt dort D.",
          (_P("65200", lp=170), _P("65120 65121 65200", weight=900, lp=60),
           _i(weight=850, lp=400), _i(lp=500))),
    _Case("R1 removes its inbound weight overrides. After a route refresh, every learned path has weight zero. Which path wins?", "D",
          "Nach dem Zurücksetzen zählt die höchste Local Preference. D hat 240, obwohl sein AS-Pfad länger ist.",
          "Vor dem Refresh gewinnt A mit Weight 400. Prüfe nach dem Refresh das auf R1 lokal gesetzte Weight und die Local Preference.",
          (_P("65200", weight=400), _i(lp=170), _P(weight=100, lp=200), _i("65120 65121 65200", lp=240)),
          {key: {"weight": 0} for key in "ABCD"}),
    _Case("R1 originates the prefix and also receives it from upstreams. Which BGP path wins?", "A",
          "A und C erreichen Weight 32768 und Local Preference 100. Die lokale Erzeugung von A entscheidet vor dem Origin-Code.",
          "Erhöhe nur das Weight des empfangenen C auf 32769. C muss dann trotz lokaler Erzeugung von A gewinnen.",
          (_local(origin="incomplete"), _P(lp=300), _P("65200", weight=32768), _i(weight=200))),
    _Case("A second site announces the same service prefix. Which path wins on this originating router?", "C",
          "C übertrifft mit Weight 40000 den lokalen Pfad D mit 32768. Lokale Erzeugung hat keinen absoluten Vorrang.",
          "Setze das Weight von C auf 32768 zurück. Mit gleicher Local Preference gewinnt D.",
          (_P("65200", lp=350), _i(lp=800), _P(weight=40000), _local())),
    _Case("The operations team set the same weight on selected received and local routes. Which path is best?", "D",
          "A, B und D haben gleiches Weight. Die Local Preference 180 auf D entscheidet vor lokaler Erzeugung und AS-Pfadlänge.",
          "Senke D auf Local Preference 100. A bleibt mit B gleichauf und gewinnt als lokaler Pfad.",
          (_local(), _P("65200", weight=32768), _i(lp=600), _i(weight=32768, lp=180))),
    _Case("A remote AS has prepended its own number. Which path does R1 prefer?", "B",
          "B hat zwei AS-Einträge. Jede Wiederholung auf A zählt, und der direkte Pfad D fällt schon bei der Local Preference zurück.",
          "Entferne beide zusätzlichen Einträge auf A. Bei dann gleicher Länge gewinnt A über den niedrigeren MED aus demselben Nachbar-AS.",
          (_P("65110 65110 65110 65200", med=5), _P(med=40), _i("65120 65121 65200"), _P("65200", lp=90))),
    _Case("R1 runs 'bgp bestpath as-path ignore'. Which route wins under this policy?", "A",
          "Die AS-Pfadlänge entfällt als Vergleich. Der IGP-Origin von A schlägt EGP und incomplete bei gleichem Weight und gleicher Local Preference.",
          "Vergleiche die Auswahl ohne die Option. Der direkte externe Pfad C wäre dann am kürzesten.",
          (_i("65110 65111 65112 65200", med=200), _P(origin="EGP"), _P("65200", origin="incomplete"),
           _P("65120 65121 65200", origin="incomplete")), mode="ignore_as"),
    _Case("An upstream redistributes part of its routing table. Which path is best for this prefix?", "C",
          "C ist der einzige IGP-Origin unter den Pfaden der Länge zwei. Der kleinere MED auf B wird erst nach dem Origin-Code relevant.",
          "Ändere auf B nur den Origin auf IGP. Mit gleichem Nachbar-AS gewinnt dann B über MED.",
          (_P("65112 65113 65200"), _P(origin="incomplete", med=5), _i(med=180), _P(origin="EGP", med=40))),
    _Case("A migration retains two legacy origin codes. Which path is preferred?", "D",
          "D trägt Origin EGP. Das ist bei gleicher Länge günstiger als incomplete auf A und B. C trägt zwar IGP, ist aber länger.",
          "Verkürze C um ein AS. Bei gleicher Länge gewinnt C mit IGP-Origin.",
          (_P(origin="incomplete", med=1), _i(origin="incomplete"), _P("65140 65141 65200"), _i(origin="EGP", med=90))),
    _Case("Several exits enter the same transit AS. Which path wins on R1?", "A",
          "A und B führen über AS 65110. MED 15 auf A schlägt MED 70 auf B, bevor die Art des Peers oder der IGP-Weg zählt.",
          "Setze beide MEDs auf 70. B gewinnt dann als externer Pfad gegen das intern gelernte A.",
          (_i(med=15, cost=80), _P(med=70), _P(lp=90, med=1), _i(origin="incomplete", med=2))),
    _Case("One provider announcement carries no MED. With default IOS handling, which path wins?", "B",
          "Für den fehlenden MED auf B setzt IOS standardmäßig null an. Alle vier Pfade haben dasselbe erste AS.",
          "Prüfe die Auswahl mit missing-as-worst. Dann gewinnt C mit dem kleinsten ausdrücklich gesetzten MED.",
          (_P(med=50), _i(med=None), _P(med=5), _i(med=30))),
    _Case("R1 has 'bgp bestpath med missing-as-worst'. Which route wins?", "D",
          "Der fehlende MED von C ist hier der schlechteste. D meldet mit 20 den kleinsten vorhandenen Wert unter den gleich langen Pfaden.",
          "Ohne missing-as-worst würde C als MED null behandelt und vor D gewählt.",
          (_i(med=25), _P(med=100), _P(med=None), _i(med=20)), mode="missing_worst"),
    _Case("Each route enters a different neighboring AS. Which path is best using IOS defaults?", "C",
          "Die MEDs der verschiedenen Nachbar-AS sind standardmäßig nicht vergleichbar. Unter den gleich langen Pfaden ist nur C extern gelernt.",
          "Aktiviere für einen Vergleich always-compare-med. Der Wert 1 von A würde dann vor der Peer-Art entscheiden.",
          (_i("65120 65200", med=1), _i("65130 65200", med=8), _P(med=300), _P("65140 65141 65200", med=0))),
    _Case("Operations enables 'bgp always-compare-med' on R1. Which route wins after recalculation?", "B",
          "R1 vergleicht den MED jetzt auch über AS-Grenzen. B hat mit 12 den kleinsten Wert unter den gleich langen Pfaden.",
          "Ohne die Option wäre A als einziger gleichwertiger eBGP-Pfad vorn. D scheitert bereits an der Local Preference.",
          (_P(med=40), _i("65120 65200", med=12), _i("65130 65200", med=35), _P("65200", lp=70, med=1)),
          mode="always_med"),
    _Case("Only 'bgp deterministic-med' is enabled. Which path survives both neighbor-AS groups?", "A",
          "AS 65110 liefert A vor D, AS 65120 liefert C vor B. Zwischen A und C entscheidet eBGP vor iBGP, da MED nicht AS-übergreifend verglichen wird.",
          "Vergleiche mit always-compare-med. Dann hätte C mit MED 5 global Vorrang.",
          (_P(med=40), _P("65120 65200", med=10), _i("65120 65200", med=5), _i(med=50)),
          mode="deterministic"),
    _Case("R1 applies 'bgp deterministic-med'. All four paths came from internal peers. Which path wins?", "D",
          "Die Gruppierung richtet sich nach dem ersten externen AS im AS_PATH. A und D gewinnen ihre Gruppen. D erreicht seinen Next Hop mit Kosten 8 statt 40.",
          "Vergleiche das erste AS mit der iBGP-Nachbaradresse. Bei globalem MED-Vergleich gewänne A mit MED 2.",
          (_i(med=2, cost=40), _i("65120 65200", med=100, cost=1), _i(med=6, cost=2),
           _i("65120 65200", med=90, cost=8)), mode="deterministic"),
    _Case("The external sessions use multihop eBGP across the core. Which path wins on R1?", "B",
          "B ist nach dem MED-Vergleich der einzige verbleibende eBGP-Pfad. Der kürzere Weg zum Next Hop von C zählt erst später.",
          "Vergleiche A und B zuerst über den MED. Gleiche ihn an, dann hätte A mit den niedrigeren IGP-Kosten Vorrang.",
          (_P(med=60, cost=15), _P(med=10, cost=80), _i(med=10, cost=2), _i(med=10, cost=5))),
    _Case("The backbone uses nearest-exit routing. Which path wins with these next-hop costs?", "C",
          "Alle bisherigen Attribute stimmen überein. C hat mit 7 die kleinsten IGP-Kosten zum BGP-Next-Hop.",
          "Prüfe die IGP-Routen zu den vier Next Hops. Steigen die Kosten von C auf 25, übernimmt B mit 12.",
          (_i(cost=60), _i(cost=12), _i(cost=7), _i(cost=24))),
    _Case("After an IGP change, the next-hop costs for A, B, C and D become 35, 40, 15 and 21 respectively. Which path wins?", "C",
          "Die neuen Kosten machen C mit 15 zum günstigsten erreichbaren Pfad. Der MED bleibt auf allen vier Pfaden unverändert.",
          "Vergleiche mit der Tabelle vor der Änderung. Dort hat A mit 5 den kürzesten Weg zum Next Hop.",
          (_i(cost=5), _i(cost=9), _i(cost=60), _i(cost=30)),
          {k: {"cost": v} for k, v in zip("ABCD", (35, 40, 15, 21))}),
    _Case("All sessions use multihop eBGP. The Core IGP has converged. Which path is best?", "D",
          "D erreicht den Next Hop mit Kosten 6. Die längere Empfangsdauer auf B und die niedrigere Router-ID auf A kommen erst später zum Zug.",
          "Vergleiche eine zweite Situation mit von Anfang an gleichen Kosten. B wäre dann als ältester unveränderter externer Pfad vorn.",
          (_P(cost=35, age=20), _P(cost=20, age=120), _P(cost=55, age=10), _P(cost=6, age=45))),
    _Case("Each external path has remained unchanged since arrival. No selection policy or IGP cost has changed. Which path is preferred?", "B",
          "B ist seit 225 Minuten unverändert verfügbar. Bei sonst gleichen eBGP-Pfaden bevorzugt IOS den ältesten noch gültigen Pfad.",
          "Vergleiche bei aktiviertem compare-routerid. A hätte dann die kleinste BGP-Router-ID.",
          (_P(age=90), _P(age=225), _P(age=5), _P(age=61))),
    _Case("R1 has 'bgp bestpath compare-routerid'. Which of these external paths wins?", "A",
          "Bei aktivem compare-routerid entfällt die Bevorzugung des ältesten externen Pfads. A trägt die kleinste Router-ID.",
          "Ohne diese Option wäre D wegen seiner Empfangsdauer von 480 Minuten vorn.",
          (_P(rid=4, age=7), _P(rid=25, age=100), _P(rid=9, age=200), _P(rid=12, age=480)),
          mode="compare_id"),
    _Case("These are ordinary iBGP advertisements without reflection. Which path does R1 prefer?", "D",
          "Bei vier gleichwertigen iBGP-Pfaden vergleicht R1 die Router-IDs. D hat die kleinste ID. A hat lediglich die kleinste Nachbaradresse.",
          "Vergleiche in jeder from-Zeile die Klammer mit der TCP-Nachbaradresse. Erst bei gleicher ID könnte die Nachbaradresse entscheiden.",
          (_i(rid=43), _i(rid=60), _i(rid=30), _i(rid=8))),
    _Case("Four route reflectors advertise this prefix. Which path does R1 prefer?", "C",
          "Die Originator-ID ersetzt beim Vergleich die Router-ID des Reflectors. C hat die kleinste Originator-ID, obwohl seine Cluster-Liste länger ist.",
          "Vergleiche die Originator-IDs vor der Cluster-Länge. Bei gleicher ID wäre die kurze Liste von A günstiger als die von C.",
          (_i(originator=40, clusters=(1,)), _i(originator=20, clusters=(2, 6)),
           _i(originator=5, clusters=(3, 7, 8)), _i(originator=16, clusters=(4, 9)))),
    _Case("Four reflectors pass on the same originator's path. Which copy wins?", "A",
          "Die Originator-ID ist überall gleich. A hat nur eine Cluster-ID. Die niedrigere Reflector-ID von B kann diesen Vergleich nicht gewinnen.",
          "Zähle die Einträge jeder Cluster-Liste. Bei gleich kurzen Listen entscheidet zuletzt die niedrigste Peer-Adresse.",
          (_i(originator=21, clusters=(1,), rid=50), _i(originator=21, clusters=(2, 6), rid=2),
           _i(originator=21, clusters=(3, 6)), _i(originator=21, clusters=(4, 7, 6)))),
    _Case("Redundant reflectors send four copies. Which path wins the final tie?", "A",
          "Originator-ID und Länge der Cluster-Liste sind gleich. Die kleinste Peer-Adresse gehört zu A. Der Zahlenwert der Cluster-ID ist kein Auswahlkriterium.",
          "Verlängere gedanklich nur die Liste auf A um einen Eintrag. B gewinnt dann unter den übrigen direkten Kopien.",
          (_i(originator=11, clusters=(9,), rid=75), _i(originator=11, clusters=(2,), rid=47),
           _i(originator=11, clusters=(1,), rid=5), _i(originator=11, clusters=(3,), rid=12))),
    _Case("The IGP restores the unresolved next hop at cost 75. All BGP attributes stay unchanged. Which path wins now?", "D",
          "D ist nun gültig. Seine Local Preference 300 überwiegt den längeren AS-Pfad und die hohen Transportkosten.",
          "Vergleiche mit der Lage vor der IGP-Reparatur. Dann gewinnt A mit Local Preference 180 unter den auflösbaren Pfaden.",
          (_P(lp=180), _i(lp=150), _P("65200"), _i("65120 65121 65200", lp=300, cost=None)),
          {"D": {"cost": 75}}),
    _Case("The static /24 backing the BGP network statement disappears. The only remaining non-BGP routes for this block are two /25s. Which BGP path wins for the original prefix?", "B",
          "Für den network-Befehl fehlt die exakte Route. Die zwei spezifischeren Hälften halten A nicht im BGP. B setzt sich anschließend mit Local Preference 170 durch.",
          "Prüfe die Präfixlänge in der lokalen Routingtabelle. Eine wiederhergestellte exakte Route würde den lokalen Pfad A erneut ermöglichen.",
          (_local(), _i(lp=170), _P("65200", lp=120), _P(lp=150)), {"A": None}),
    _Case("A static route for this exact prefix with administrative distance 1 is active. Which path wins inside BGP?", "C",
          "C gewinnt die BGP-interne Auswahl mit Local Preference 210. Die statische Route kann trotzdem in der globalen Routingtabelle stehen.",
          "Vergleiche die BGP-Tabelle mit der aktiven IP-Route. Eine Entfernung der statischen Route ändert hier nicht die BGP-Reihenfolge.",
          (_P("65200"), _P(lp=160), _i(lp=210), _i(lp=180))),
    _Case("R1 also has a more-specific route through peer A. Which BGP path wins for the displayed prefix itself?", "B",
          "Die spezifischere Route bildet eine eigene Entscheidung. Für das gezeigte Präfix sind B und D bei der Local Preference gleichauf. B ist kürzer.",
          "Vergleiche die Weiterleitung für eine Adresse innerhalb und eine außerhalb des spezifischeren Netzes. Nur die erste kann über A laufen.",
          (_P("65200"), _i(lp=160), _P(lp=140), _P("65120 65121 65200", lp=160))),
    _Case("An inbound policy now sets local preference 220 on every path carrying 65000:70. All other attributes stay unchanged. Which path wins?", "D",
          "A und D erhalten 220. D hat dabei den kürzeren AS-Pfad. B bleibt trotz seiner bisherigen Spitzenposition bei 200.",
          "Kontrolliere auf A und D zuerst die Community und danach die Local Preference. Ohne die neue Regel würde B gewinnen.",
          (_i("65120 65121 65200", community="65000:70"), _P("65200", lp=200),
           _P(lp=170, community="65000:71"), _i(community="65000:70")),
          {k: {"lp": 220} for k in "AD"}),
    _Case("The import policy denies all paths whose first AS is 65110. Which remaining path wins after refresh?", "C",
          "Der Filter entfernt A und D. C enthält 65110 nur im Inneren des AS-Pfads und bleibt gültig. Seine Local Preference von 160 übertrifft B.",
          "Vergleiche einen Treffer am Pfadanfang mit einem Treffer an beliebiger Position. Ein Filter auf jede Position würde auch C entfernen.",
          (_P(lp=230), _P("65130 65200", lp=140), _P("65120 65110 65200", lp=160), _P("65110 65150 65200", lp=220)),
          {"A": None, "D": None}),
    _Case("The direct session to AS 65200 fails. The other three paths stay valid. Which route becomes best?", "A",
          "Mit D verschwindet der direkte Pfad. A und C sind gleich lang und kommen aus demselben Nachbar-AS. MED 10 bringt A vor C.",
          "Prüfe, dass B tatsächlich drei AS-Einträge trägt. Bei Rückkehr des direkten Pfads schlägt D die übrigen über die Pfadlänge.",
          (_i(med=10), _P("65140 65141 65200", med=1), _P(med=20), _P("65200", med=90)),
          {"D": None}),
    _Case("R1 adds 40 to the MED on all paths with community 65000:80. Which route wins after recalculation?", "B",
          "A steigt auf MED 45 und C auf 55. Mit unverändertem MED 35 hat B den niedrigsten Wert im gemeinsamen Nachbar-AS.",
          "Rechne die Änderung auf beiden markierten Pfaden zurück. A wäre mit MED 5 wieder vorn.",
          (_P(med=5, community="65000:80"), _i(med=35), _P(med=15, community="65000:80"), _i(med=60)),
          {"A": {"med": 45}, "C": {"med": 55}}),
    _Case("Inbound policy changes the origin of every route tagged 65000:90 to IGP. Which path wins after refresh?", "D",
          "B und D haben nun wie A den Origin IGP. Alle drei kommen über AS 65110. Der kleinere MED 10 macht D zum Sieger.",
          "Vergleiche C mit D. Der noch kleinere MED von C hilft nicht, weil der Origin incomplete unverändert bleibt.",
          (_P(med=90), _i(origin="incomplete", community="65000:90", med=20),
           _P(origin="incomplete", med=1), _i(origin="incomplete", community="65000:90", med=10)),
          {"B": {"origin": "IGP"}, "D": {"origin": "IGP"}}),
    _Case("R1 displays four-octet AS numbers in asplain notation. Which path is best?", "C",
          "Eine vier Oktett lange AS-Nummer zählt als ein AS-Eintrag. C ist mit zwei Einträgen kürzer als A und B. D scheitert an der Local Preference.",
          "Zähle die getrennten AS-Nummern. Die zwei gleichen Nummern auf B sind zwei Einträge, unabhängig von ihrer Dezimallänge.",
          (_P("65110 65111 65200"), _P("4200000010 4200000010 65200"),
           _i("4200000020 65200"), _P("65200", lp=80))),
    _Case("R1 sets local preference per reflector. The transport to the next hop shared by B and C fails. Which remaining path wins?", "A",
          "B und C verlieren gleichzeitig ihre Next-Hop-Auflösung. A schlägt D über die höhere Local Preference, obwohl D kürzer ist.",
          "Vergleiche die Next Hops statt der beiden Peer-Adressen. Nach Wiederherstellung der gemeinsamen Route hätte C wieder die höchste Local Preference.",
          (_P(lp=180), _i(lp=210, originator=52, clusters=(1,)),
           _i(lp=240, originator=52, clusters=(2,)), _P("65200", lp=130)),
          {"B": {"cost": None}, "C": {"cost": None}}),
    _Case("R1 replaces a weight policy on external sessions only. All external paths now have weight 50. Which path wins?", "D",
          "Die internen Pfade B und D behalten Weight 60. D hat von beiden die höhere Local Preference. A verliert sein bisheriges Weight 200.",
          "Prüfe den Geltungsbereich der Änderung. Würde sie alle Pfade auf 50 setzen, gewänne C mit Local Preference 250.",
          (_P(weight=200), _i(weight=60, lp=130), _P(weight=10, lp=250), _i(weight=60, lp=190)),
          {k: {"weight": 50} for k in "AC"}),
    _Case("R1 loses the path with the highest weight. At the same time, all routes tagged 65000:99 drop to local preference 80. Which path wins?", "B",
          "C fällt aus, während A und D auf Local Preference 80 sinken. B bleibt mit 100 vorn. Die kurze AS-Sequenz von A hilft erst bei Gleichstand.",
          "Simuliere nur den Ausfall von C. Dann würde A mit Local Preference 230 gewinnen. Erst die zweite Änderung erklärt B.",
          (_P("65200", lp=230, community="65000:99"), _i("65120 65121 65200"),
           _P(weight=100), _i(lp=200, community="65000:99")),
          {"C": None, "A": {"lp": 80}, "D": {"lp": 80}}),
)


def _path_text(n, letter, path):
    key = 11 * ("ABCD".index(letter) + 1)
    peer = f"10.{n}.1.{key}"
    rid = f"10.255.{n}.{path.rid or key}"
    hop = f"10.{n}.2.{path.originator or key}" if path.kind == "internal" else peer
    if path.kind == "local":
        hop = peer = "0.0.0.0"
        rid = "10.255.0.1"
    metric = f"metric {path.cost}" if path.cost is not None else "inaccessible"
    flags = [f"Origin {path.origin}"]
    if path.med is not None:
        flags.append(f"metric {path.med}")
    flags += [f"localpref {path.lp}", f"weight {path.weight}"]
    if path.cost is not None:
        flags.append("valid")
    flags.append(path.kind)
    lines = [f"[{letter}] {path.path or 'Local'}", f"  {hop} ({metric}) from {peer} ({rid})",
             "  " + ", ".join(flags)]
    if path.age is not None:
        lines.append(f"  Path age: {path.age} min")
    if path.community:
        lines.append(f"  Community: {path.community}")
    if path.originator is not None:
        clusters = ", ".join(f"10.254.{n}.{i}" for i in path.clusters)
        lines.append(f"  Originator: 10.253.{n}.{path.originator}, Cluster list: {clusters}")
    return "\n".join(lines), f"Path {letter} " + ("(locally originated)" if path.kind == "local" else f"from {peer}")


# Two successive decisions for the five finals. T1 includes the refresh
# requested in case.changes. The second state retains all prior changes.
_RECHECK = {
    1: ("Use the displayed state.", "IGP restores A's next hop at cost 120.",
        ("CA", "CC", "BA", "BC"),
        "Auch bei Kosten 120 ist A wieder gültig. Weight entscheidet vor IGP-Kosten."),
    3: ("After a refresh every path has weight 0.", "Only D loses next-hop resolution.",
        ("DC", "DB", "AC", "AB"),
        "D fällt jetzt aus. C bleibt mit Local Preference 200 vor B mit 170. "
        "Das frühere Weight auf A ist nach dem Refresh wirkungslos."),
    7: ("Use the displayed state.", "A now advertises just 65110 65200, retaining its MED.",
        ("BA", "BB", "DA", "DB"),
        "A und B sind jetzt gleich lang und kommen aus demselben Nachbar-AS. MED 5 schlägt 40."),
    14: ("Use IOS defaults.", "Enable bgp always-compare-med and recalculate.",
         ("CA", "CD", "AA", "AD"),
         "Der längere Pfad D scheidet vor dem Vergleich der MEDs aus. Unter den übrigen Pfaden gewinnt A mit MED 1."),
    15: ("Enable bgp always-compare-med and recalculate.",
         "Raise D's local preference to 100. Keep the MED policy.",
         ("BD", "BB", "AD", "AB"),
         "D erreicht im zweiten Schritt Gleichstand bei Local Preference und gewinnt über die kürzere AS-Sequenz. "
         "Ein anderer MED auf D würde diesen Vergleich nicht verändern."),
}


def questions():
    rows = []
    for n, case in enumerate(_CASES, 1):
        output = [_path_text(n, k, p) for k, p in zip("ABCD", case.paths)]
        lines, choices = zip(*output)
        options = list(choices)
        options.insert(0, options.pop("ABCD".index(case.winner)))
        prompt = (
            "R1 is in AS 65000. Assume Cisco IOS defaults unless stated, one best path, no AS sets.\n"
            "Exhibit (abridged, selection markers removed)\n"
            f"R1#show bgp ipv4 unicast 172.20.{n}.0/24\n" + "\n".join(lines)
            + "\n\n")
        if n in _RECHECK:
            first, second, pairs, effect = _RECHECK[n]
            prompt += (f"T1  {first}\nT2  {second}\n"
                       "All other attributes stay unchanged. Which paths win at T1 and then at T2?")
            options = [f"Path {a} at T1, path {b} at T2." for a, b in pairs]
            explanation = f"T1 · {case.reason} T2 · {effect}"
        else:
            prompt += case.question
            explanation = case.reason + " " + case.check
        rows.append({"id": f"B{n:02}", "topic": "BGP Best Path", "prompt": prompt,
                     "options": options, "explanation": explanation})
    return rows
