"""Second, open observation for each IOS task. No solution is exported to CML."""
import random
import re
from typing import NamedTuple


def normalize(value):
    return re.sub(r"^(?:gigabitethernet|gig)(?=\d+/)", "gi", value.casefold())


class Proof(NamedTuple):
    prompt: str
    expected: str
    explanation: str

    def grade(self, line):
        values = line.split()
        def matches(value, want):
            if normalize(value) == normalize(want):
                return True
            return bool(re.fullmatch(r"[A-Z]{3}\d{2}-DS[12]", want) and value.upper() == want.split("-")[1])
        return {f"Gegenprobe · Wert {i+1}": len(values) == 2 and matches(values[i], want)
                for i, want in enumerate(self.expected.split())}


def proof(s):
    """Use only the original service contract and the seed, never a learner's input."""
    rng = random.Random(f"proof-{s.id}-{s.seed}")
    n = s.number

    def result(question, answer, why):
        # Prose also rewrites router names. Only use VLAN numbers as literal
        # 10/20/30/40/99 in the three switched labs where VLAN IDs rotate.
        return Proof(*(s.translate(text, s.host, prose=True) for text in (question, answer, why)))

    def pair(stem, first, second, why):
        if rng.randrange(2):
            first, second = second, first
        return result(f"{stem}\n1. {first[0]}\n2. {second[0]}", f"{first[1]} {second[1]}", why)

    if n == 1:
        t = rng.randrange(15, 70)
        return result(f"Last valid Hello at t={t} s. No further packets or link events. Give the next expected "
                      "Hello time and the inactivity expiry time as absolute seconds on that clock.",
                      f"{t+3} {t+12}", "Beide Zeiten zählen ab dem letzten gültigen Hello. Ein verpasstes Hello setzt den Dead-Timer nicht zurück.")
    if n == 2:
        return pair("Only the four specified /24s contribute. Give the number of Type 3 LSAs for this block "
                    "from the ABR in area 0 after convergence.",
                    ("Only the second /24 survives.", 1), ("All four disappear.", 0),
                    "Eine verbleibende Komponente hält die Summe aktiv. Ohne Komponenten zieht der ABR sie zurück.")
    if n == 3:
        return pair("Give the DR router ID on the branch LAN after convergence. All other settings are as intended.",
                    ("All three routers participate before the election.", "3.3.3.3"),
                    ("R4 already holds DR when this router joins.", "4.4.4.4"),
                    "Priorität entscheidet die Neuwahl. Ein späterer Beitritt verdrängt den amtierenden DR nicht.")
    if n == 4:
        fd = rng.randrange(12, 45)*100
        return pair(f"A route has an unchanged feasible distance of {fd}. Each alternate below is evaluated "
                    "alone before failure. Give 1 if it meets the feasibility condition, 0 otherwise.",
                    (f"RD {fd}, total {fd+200}.", 0), (f"RD {fd-100}, total {fd+500}.", 1),
                    "Die gemeldete Distanz muss strikt kleiner als die Feasible Distance sein. Die höhere Gesamtmetrik disqualifiziert den Ersatzpfad nicht.")
    if n == 5:
        return pair("Give the number of direct FULL IPv6 OSPF neighbors on this router after each independent change. "
                    "All links stay up and peers are otherwise healthy.",
                    ("Remove only Loopback0 from OSPFv3.", 2),
                    ("Leave Loopback0 enabled but change the OSPFv3 area only at the local end toward R3.", 1),
                    "Der Verlust der Loopback-Ankündigung kostet keine Transitnachbarschaft. Ein Area-Konflikt betrifft genau einen Link.")
    if n == 6:
        return pair("Remove just the IPv4 EIGRP network for the R1 link. Both links and peers stay healthy. "
                    "Count direct neighbors on the target router after convergence.",
                    ("IPv4 EIGRP peers.", 1), ("IPv6 OSPF FULL peers.", 2),
                    "Ein entfernter IPv4-Netzselektor lässt die OSPFv3-Aktivierung auf beiden Links bestehen.")
    if n == 7:
        return pair("A and B offer the same /24, AS_PATH lengths 3 and 1 respectively. B keeps default preference. "
                    "Both paths are valid. Give the winning external peer IPv4 address on this router.",
                    ("Equal weight.", "10.12.0.2"), ("B has weight 1, A has weight 0.", "10.13.0.2"),
                    "Lokales Weight entscheidet zuerst. Bei Gleichstand zählt die höhere Local Preference vor der Pfadlänge.")
    if n == 8:
        return pair("A downstream router learns our local /24 via each provider over eBGP. The providers add "
                    "only their normal AS on export. Count AS_SEQUENCE entries, including repetitions.",
                    ("Through ISP A.", 2), ("Through ISP B.", 3),
                    "Zum eigenen AS kommt jeweils das Provider-AS. Auf dem Weg über B bleibt eine zusätzliche Kopie des eigenen AS.")
    if n == 9:
        return pair("Both sessions are up. No other routes exist for our block. Count providers receiving our /24 "
                    "from this router after each independent change.",
                    ("Remove only the service /32.", 2), ("Replace the discard /24 by two discard /25s.", 0),
                    "Das network-Statement braucht exakt das /24 in der Routingtabelle. Zwei Hälften genügen ebenso wenig wie die /32.")
    if n == 10:
        return pair("Both providers still offer 198.51.100.0/24 at equal weight and otherwise default settings. "
                    "Remove only our discard route. Count matching paths after convergence.",
                    ("Distinct usable BGP paths here for the provider /24.", 2),
                    ("Peers receiving our own /24 from us.", 0),
                    "Die eigene Ankündigung hängt an der exakten Route. Der Attributwechsel beim Import beseitigt keinen empfangenen Pfad.")
    if n == 11:
        return pair("Track 1 is Up. Give the outbound next-hop IPv4 address selected by R1 for each echo request to 9.9.9.9.",
                    ("From the client 192.168.1.12.", "10.0.12.2"), ("Generated by this router.", "10.0.13.2"),
                    "Ein Paket von .12 trifft die Transitregel nicht. Lokal erzeugtes ICMP zum Testziel unterliegt der lokalen Policy.")
    if n == 12:
        return pair("Both WAN interfaces stay up. Give the selected next-hop IPv4 address for client "
                    "192.168.1.11 sending to an off-net address covered only by the default route.",
                    ("Track 1 Up.", "10.0.13.2"), ("Track 1 Down.", "10.0.12.2"),
                    "Die Verfügbarkeitsprüfung verwirft den ausgefallenen Policy-Next-Hop. Dann greift die normale Route.")
    if n == 13:
        return pair("Po1 is bundled and forwarding. For ordinary data, give 1 if that VLAN is admitted by "
                    "both trunk allow-lists, 0 otherwise.",
                    ("The native VLAN.", 0), ("The SERVERS VLAN.", 1),
                    "Die native VLAN-ID bestimmt die Behandlung ungetaggter Frames. Das native VLAN fehlt hier in der Nutzdatenliste.")
    if n == 14:
        return pair("The two Po2 members have no static fallback. Count bundled links after a fresh negotiation "
                    "with compatible trunk settings and no other faults.",
                    ("Both ends use PAgP auto.", 0), ("One end uses desirable and the other auto.", 2),
                    "PAgP braucht mindestens einen aktiv verhandelnden Partner. Zwei passive Enden bilden kein Bündel.")
    if n == 15:
        return pair("Only SW1 and this bridge compete. Give this bridge's numerical priority field including "
                    "the MST instance as the extended system ID.",
                    ("For USERS.", 8193), ("For SERVERS.", 4098),
                    "Zur konfigurierten Basispriorität kommt die Instanznummer. Die VLAN-ID ist hier nicht die System-ID-Erweiterung.")
    if n == 16:
        return pair("Compare each change independently against SW1. Give 1 for an internal MST link, 0 for a boundary.",
                    ("Only the priority of instance 2 changes.", 1), ("Only VLAN 20 moves into instance 1.", 0),
                    "Prioritäten ändern die Root-Wahl. Eine abweichende VLAN-Zuordnung ändert die Regionskennung.")
    if n == 17:
        return pair("Give the HSRP active router's real interface IPv4 address after each event settles. Both LAN links stay up.",
                    ("Track 1 fails and stays down.", "10.10.10.3"), ("Track 1 recovers after takeover.", "10.10.10.2"),
                    "Bei Ausfall fällt die Priorität von 110 auf 90. Preemption ermöglicht die Übernahme in beiden Richtungen.")
    if n == 18:
        return pair("Only track 1 on R1 is Down. Both LAN links stay up. Give the real interface IPv4 address "
                    "of the current forwarding leader after convergence.",
                    ("VRRP group 20.", "10.10.20.3"), ("HSRP group 10.", "10.10.10.3"),
                    "Das Tracking senkt die HSRP-Priorität auf R1. Die VRRP-Wahl erfolgt separat und bleibt unverändert.")
    if n == 19:
        return pair("Two simultaneous sessions on different LAN PCs use the same TCP source port to the same "
                    "external server and port. Consider their two dynamic translations only. Count distinct values.",
                    ("Inside global IPv4 addresses.", 1), ("Inside global TCP source ports.", 2),
                    "PAT teilt die Adresse. Bei identischem Gegenüber müssen die beiden übersetzten Ports unterscheidbar bleiben.")
    if n == 20:
        return pair("Give the translated destination TCP port on the DMZ host after each independent inbound SYN.",
                    ("WAN interface address, port 8080.", 80), ("Dedicated public host address, port 8080.", 8080),
                    "Die Portweiterleitung greift nur an der Interfaceadresse. Die dedizierte 1:1-Abbildung erhält den Zielport.")
    if n == 21:
        return pair("Give the first matching DMZ-IN sequence for TCP from the DMZ web server, source port 80, "
                    "to a LAN client on port 49152.",
                    ("SYN and ACK set.", 5), ("Only SYN set.", 10),
                    "Established prüft ACK oder RST. Der Quellport allein reicht für die Rückregel nicht aus.")
    if n == 22:
        return pair("Both flows originate on the LAN and exceed their respective CoPP policer rates. Give 1 "
                    "if COPP's exceed action discards the excess, 0 otherwise.",
                    ("ICMP echo to the router.", 1), ("Telnet to the router.", 0),
                    "Die Managementklasse überträgt hier auch Überschreitungen. Die ICMP-Klasse verwirft Überschreitungen.")
    if n == 23:
        return pair("Give the first matching WAN ACL sequence for packets to TCP/23 on the DMZ server.",
                    ("SYN without ACK or RST.", 50), ("ACK without SYN.", 20),
                    "Eine neue Verbindung trifft den protokollierten Deny. Ein gesetztes ACK erfüllt bereits die frühere established-Regel.")
    if n == 24:
        hop = "10.0.12.2" if s.host == "R1" else "10.0.23.1"
        return result("On this router, give the RPF neighbor IPv4 address for a shared-tree Join and the "
                      "destination IPv4 address of PIM Registers sent by the source DR. Assume native ASM and unicast RPF.",
                      f"{hop} 10.255.0.2",
                      "Der Join folgt dem direkten Nachbarn auf dem Weg zum RP. Das Register adressiert die RP-Adresse selbst.")
    if n == 25:
        return pair("SRC sends one ASM group. REC1 and REC2 both join. Give the number of outgoing interfaces "
                    "in R2's active (S,G) native forwarding entry after convergence. No other receivers.",
                    ("Both joins remain.", 2), ("Only REC2 leaves and its branch is pruned.", 1),
                    "Der Eingangslink zur Quelle zählt nicht zur Ausgangsliste. Jede verbleibende Empfängerstrecke benötigt eine Kopie.")
    if n == 26:
        return pair("The RED transit tag is now dropped by the trunk, BLUE stays intact. After convergence, "
                    "count OSPF paths to the remote customer LAN in each table. No route leaking.",
                    ("RED.", 0), ("BLUE.", 1),
                    "Identische Zielpräfixe und Next-Hop-Adressen ändern nichts an der Trennung der beiden Routingtabellen.")
    if n == 27:
        return pair("After repair the trunk drops tagged VLAN 100. Independently R2 removes only its BLUE customer "
                    "LAN from OSPF. Both faults persist, no leaking or defaults. Count on R1 after convergence.",
                    ("FULL neighbors across the trunk, all VRFs combined.", 1),
                    ("VRFs with an OSPF route to R2's customer /30.", 0),
                    "RED verliert die Adjazenz. BLUE behält den Nachbarn, doch R2 kündigt das Kundennetz nicht mehr an.")
    if n == 28:
        return pair("Two new TCP connections cross the repaired tunnel. Both peers support the advertised MSS values "
                    "below. Give the MSS option value in each SYN after the clamp.",
                    ("Client advertises 1460.", 1360), ("Client advertises 1240.", 1240),
                    "Die MSS-Anpassung begrenzt zu große Ankündigungen. Sie hebt eine kleinere angebotene MSS nicht an.")
    if n == 29:
        return pair("A second WAN path reduces the safe inner IPv4 MTU to 1360. Give the largest payload in bytes "
                    "that fits this path with no fragmentation or header options.",
                    ("New TCP data segments.", 1320), ("ICMP echo data after the 8-byte ICMP header.", 1332),
                    "Nach einem Pfadwechsel ist die vorherige MSS zu groß. ICMP nutzt einen kleineren Header und keine MSS.")
    if n == 30:
        return pair("On this router give the destination IPv4 address used on the first outbound packet of an "
                    "ICMP echo to CE2's tunnel interface. Assume no NAT.",
                    ("Outer transport across the provider.", "203.0.113.1"), ("Inner echo request.", "172.16.0.2"),
                    "Das äußere Ziel ist die WAN-Quelladresse des Gegenendes. Im Tunnel bleibt die logische Zieladresse erhalten.")
    if n == 31:
        rate = rng.choice([1250, 1500, 1750, 2250, 2500])
        return pair(f"Only the parent rate changes to {rate} kbit/s. Under congestion, calculate the configured "
                    "child allocations in decimal kbit/s. Ignore overhead and bursts.",
                    ("VOICE priority budget.", rate//5), ("VIDEO bandwidth guarantee.", rate*3//10),
                    "Die Prozentwerte skalieren mit der neuen Elternrate. Die Garantie der Videoklasse ist keine feste Obergrenze.")
    if n == 32:
        count = rng.randint(55, 190)
        dropped = rng.randint(4, 33)
        trusted = rng.randint(34, 54)
        return pair(f"The guest sends {count} EF packets and the trusted host sends {trusted} EF packets. "
                    f"The guest policer drops {dropped}, all other packets reach WAN queuing. No other traffic. "
                    "Give the child offered-packet deltas.",
                    ("VOICE.", trusted), ("class-default.", count-dropped),
                    "Nur die vertrauenswürdige Quelle behält EF. Die verbleibenden Gastpakete sind ummarkiert, verworfene erreichen die Queue nicht.")
    if n == 33:
        rate = rng.choice([1200, 1600, 2400, 3200])
        return pair(f"Only the shaper changes to {rate} kbit/s. Give kbit/s using the same percentages. "
                    "Ignore overhead, borrowing and bursts.",
                    ("Combined VIDEO and CRIT guarantees.", rate*55//100),
                    ("Capacity not explicitly reserved by any of the three named classes.", rate//4),
                    "VIDEO und CRIT binden zusammen 55 Prozent. Einschließlich der Prioritätsklasse sind 75 Prozent verplant.")
    if n == 34:
        return pair("Give the source IPv4 address as seen on the server LAN for each packet, with no NAT.",
                    ("A v9 export datagram.", "10.20.20.1"),
                    ("An ordinary data packet from H1 at 10.10.10.11 to the collector.", "10.10.10.11"),
                    "Der Exporter verwendet die Adresse seines Quellinterfaces. Weitergeleitete Nutzdaten behalten die Clientadresse.")
    if n == 35:
        flows = rng.randint(3, 9)
        return pair(f"H1 opens {flows} TCP sessions to one server port with distinct client source ports. "
                    "All receive replies. Count distinct REC keys at the observation point, with no aging or other traffic.",
                    ("Both directions enabled.", 2*flows), ("Only client-facing input remains.", flows),
                    "Die vertauschten Adressen und Ports erzeugen eigene Schlüssel. Am Client-Eingang sind nur die Anfragen sichtbar.")
    if n == 36:
        return pair("The ISP-facing link stays up but the edge loses its only default. Give 1 if the indicated "
                    "condition still holds after convergence, 0 otherwise.",
                    ("OSPF advertises a default from EDGE.", 0),
                    ("A list 1 client matches PAT when sending to the directly connected ISP peer.", 1),
                    "Die OSPF-Ankündigung ist an eine vorhandene Standardroute gebunden. Zum direkten WAN-Nachbarn reicht die verbundene Route.")
    if n == 37:
        return pair("Only the four specified components exist. After convergence count upstream links on which "
                    "this router advertises the aggregate.",
                    ("One of the four loopbacks is still up.", 2), ("All four loopbacks are down.", 0),
                    "Die lokale EIGRP-Summe braucht eine aktive Komponente und wird pro Ausgang angekündigt.")
    if n == 38:
        return pair("Remove only the passive exception on the transit to R3, leaving all network statements in place. "
                    "After convergence give counts on this router.",
                    ("Direct EIGRP neighbors.", 2),
                    ("Directly connected transit /30s still included in EIGRP.", 3),
                    "Passive verhindert die Nachbarschaft auf dem betroffenen Link. Das passende network-Statement bleibt wirksam.")
    if n == 39:
        return pair("R2's best ISP1-only route reaches the reflector with only community 65001:100. No other iBGP "
                    "paths exist. Give 1 if R3 receives that route, 0 otherwise.",
                    ("Only standard community transmission to R3 is disabled.", 1),
                    ("Both spokes lose client status, leaving ordinary iBGP sessions.", 0),
                    "Das Attribut kann fehlen, obwohl die Route ankommt. Zwei Nicht-Clients tauschen über diesen Reflector keine iBGP-Pfade aus.")
    if n == 40:
        return pair("R1 loses IGP reachability only to R3's loopback. Before BGP timers expire, the next-hop "
                    "scan runs. No alternate resolution exists. Count usable BGP paths at R1.",
                    ("203.0.113.0/24 previously offered by both edges.", 1),
                    ("198.18.0.0/24 offered only by ISP2.", 0),
                    "Ein unerreichbarer Next Hop macht den ISP2-Pfad unbrauchbar. Beim gemeinsamen Netz bleibt der ISP1-Pfad.")
    if n == 41:
        return pair("The backbone now learns one additional inter-area /24 and one external /24. No other changes. "
                    "Count matching LSAs visible on an internal area 1 router after convergence.",
                    ("Type 3 LSAs describing an IPv4 default.", 1), ("Specific LSAs for those two new /24s.", 0),
                    "In der Totally Stubby Area bleibt die vom ABR stammende Typ-3-Standardroute. Beide neuen Einzelnetze fehlen.")
    if n == 42:
        return pair("R4 redistributes a static /24. The P-bit is set, the forwarding address is reachable and "
                    "the sole ABR translates. Give the LSA type number for that prefix.",
                    ("In area 0.", 5), ("In area 2.", 7),
                    "Die lokale NSSA-Ankündigung ist Typ 7. Der übersetzende ABR erzeugt für den normalen Bereich Typ 5.")
    if n == 43:
        return pair("For each client flow give the first matching PBR route-map sequence number. Enter 0 if "
                    "normal routing applies. All next hops are reachable.",
                    ("10.1.0.12 to TCP/80.", 10), rng.choice([("10.1.0.11 to TCP/80.", 20), ("10.1.0.11 to TCP/443.", 0)]),
                    "Die Quellregel entscheidet vor der Anwendungsregel. Für andere Quellen greift nur die HTTP-Ausnahme.")
    if n == 44:
        return pair("Only the ISP default is withdrawn. No other exit exists. Give the LSA type number of the "
                    "remaining IPv4 default in each area, or 0 if absent.",
                    ("Backbone.", 0), ("Stub area 1.", 3),
                    "Der externe Default entfällt. Der Stub-ABR erzeugt weiterhin seine eigene Typ-3-Standardroute, auch ohne nutzbaren Ausgang.")
    if n == 45:
        return pair("Within the region only DS1 and DS2 compete for nonzero MST instances. For each VLAN give "
                    "the winning distribution switch as DS1 or DS2 after convergence. Ignore the external neighbor.",
                    ("VOICE VLAN 30.", "DS1"), ("SERVERS VLAN 20.", "DS2"),
                    "VOICE teilt Instanz 1 mit USERS. Dort hat DS1 die niedrigere Priorität. Für SERVERS entscheidet Instanz 2 zugunsten von DS2.")
    if n == 46:
        return pair("Two independent Type 3 candidates reach this ABR from the backbone. For each, give the first "
                    "A2-IN sequence that matches when generating summaries into area 2.",
                    ("10.1.18.0/24.", 5), ("10.1.18.128/25.", 10),
                    "Die Ausnahme ohne ge oder le erfasst nur das exakte /24. Das spezifischere Netz fällt unter die Folgeregel.")
    if n == 47:
        return pair("No unrelated routes or default exist. Give the longest matching prefix length in the "
                    "backbone, or 0 if there is no covering route.",
                    ("10.1.17.9.", 23), rng.choice([("10.1.19.9.", 0), ("10.1.18.9.", 24)]),
                    "Das /23 endet mit dem zweiten /24. Das dritte bleibt separat und das vierte darf auch nicht über eine zu breite Summe erreichbar sein.")
    if n == 48:
        return pair("Track 1 is Down past all delays. Both immediate WAN peers are reachable. Give the forwarding "
                    "next-hop IPv4 address for each destination.",
                    ("10.255.1.4.", "10.0.12.2"), ("10.255.1.5, covered only by default.", "10.0.13.2"),
                    "Die spezifische Messroute bleibt auf dem Primärweg. Nur der übrige Verkehr folgt nach dem Wechsel der Ersatzroute.")
    if n == 49:
        t = rng.randrange(15, 55)
        return pair(f"Track 1 starts Up. Its operation reports the first failure at t={t} and stays failed until "
                    f"the first success at t={t+20}. It then stays healthy. Give absolute seconds from the same clock, "
                    "ignoring processing time.",
                    ("Backup becomes the selected default.", t+10), ("Primary becomes selected again.", t+50),
                    "Die Verzögerungen zählen ab der Meldung. Down benötigt 10 Sekunden, Up anschließend 30 Sekunden ab Erfolg.")
    if n == 50:
        return pair("Only the interface watched by FLAPGUARD produces OSPF-5-ADJCHG messages. FULL to DOWN "
                    "occurs at seconds 0, 120 and 250. DOWN to FULL occurs at 60 and 200. No other events. "
                    "Count applet triggers by second 251.",
                    ("OSPF-DOWN.", 3), ("FLAPGUARD.", 1),
                    "Nur die drei Verluste erfüllen das Muster. Sie liegen in einem 300-Sekunden-Fenster und lösen den Schwellwert einmal aus.")
    raise ValueError(f"Keine Gegenprobe für {s.id}")
