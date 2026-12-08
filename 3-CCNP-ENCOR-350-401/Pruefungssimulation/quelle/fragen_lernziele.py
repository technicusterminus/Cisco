"""Neue Fragen für Lernziele mit wenig Abdeckung und für die Labs 37/38.

F(z, frage, antworten, richtige_indizes, erklärung, x=exhibit). Die Domäne folgt aus dem Lernziel.
M(z, frage, links, karten, zuordnung, erklärung) für Zuordnungen, O(z, frage, reihenfolge, erklärung) zum Ordnen.
"""

FRAGEN = []


def F(z, q, o, c, e, x=None):
    d = {"d": int(z[0]), "z": z, "q": q, "o": o, "c": c, "e": e}
    if x:
        d["x"] = x.strip("\n")
    FRAGEN.append(d)


def M(z, q, l, o, c, e):
    FRAGEN.append({"t": "match", "d": int(z[0]), "z": z, "q": q, "l": l, "o": o, "c": c, "e": e})


def O(z, q, o, e):
    FRAGEN.append({"t": "order", "d": int(z[0]), "z": z, "q": q, "o": o, "e": e})


# ============================================================ 1.1.a Campus-, Fabric- und Cloud-Design
F("1.1.a", "Ein Team will eigene Anwendungen betreiben, ohne sich um Betriebssystem, Laufzeitumgebung und Patches zu kümmern. Welches Cloud-Modell passt?",
  ["PaaS", "IaaS", "SaaS", "On-Premises"], [0],
  "Bei PaaS stellt der Anbieter Betriebssystem und Laufzeit, der Kunde bringt Anwendung und Daten. IaaS liefert nur virtuelle Hardware, SaaS die fertige Anwendung.")

# ============================================================ 1.1.b Redundanz, FHRP, SSO
F("1.1.b", "Ein Switch mit zwei Supervisors wechselt per SSO auf den Standby-Supervisor. Was sorgt dafür, dass OSPF-Nachbarn die Routen in dieser Zeit nicht verwerfen?",
  ["NSF (Graceful Restart), das die Nachbarn als NSF-aware unterstützen", "HSRP mit Preemption", "BFD mit kurzen Timern", "Ein höherer OSPF-Dead-Timer allein"], [0],
  "SSO synchronisiert den Zustand zwischen den Supervisors, die Hardware leitet weiter. NSF beziehungsweise Graceful Restart sorgt dafür, dass die Nachbarn die Adjacency nicht abbauen, während die Control Plane neu lernt. BFD würde den Ausfall im Gegenteil schneller melden.")
F("1.1.b", "Zwei Catalyst 9500 laufen als StackWise Virtual. Wozu dient Dual-Active Detection?",
  ["Fällt der StackWise-Virtual-Link aus, wird verhindert, dass beide Switches aktiv werden und mit derselben Konfiguration arbeiten",
   "Sie verteilt die Last zwischen beiden Switches", "Sie erkennt doppelte IP-Adressen im Access", "Sie wählt den Root-Switch für Spanning Tree"], [0],
  "Ohne SVL sähe jeder Switch den anderen als ausgefallen an. Beide wären aktiv, mit denselben IP- und MAC-Adressen. Dual-Active Detection (etwa über einen eigenen Fast-Hello-Link) versetzt den bisherigen Standby in den Recovery-Modus und schaltet dessen Ports ab.")

# ============================================================ 1.2.a SD-WAN Komponenten
F("1.2.a", "Woraus besteht ein TLOC in Cisco Catalyst SD-WAN?",
  ["System-IP, Color und Encapsulation", "Site-ID und VPN-ID", "Public IP und Seriennummer", "OMP-Route und Next Hop"], [0],
  "Der Transport Locator beschreibt einen WAN-Anschluss eines Edge: System-IP des Geräts, Color des Transports (etwa mpls, biz-internet) und Kapselung (IPsec oder GRE). OMP-Routen zeigen auf TLOCs.")

# ============================================================ 1.2.b SD-WAN Nutzen und Grenzen
F("1.2.b", "Welche zwei Vorteile bringt SD-WAN gegenüber einem reinen MPLS-WAN? (Wähle zwei)",
  ["Günstige Internet- und LTE-Anschlüsse lassen sich als gleichwertige Transporte nutzen",
   "Zentrale Policy, die Anwendungen nach gemessener Leitungsqualität auf Pfade verteilt",
   "Garantierte Latenz über das öffentliche Internet", "Keine Verschlüsselung mehr nötig", "Kein Routing in den Filialen mehr"], [0, 1],
  "SD-WAN macht den Transport austauschbar und wählt per Application-Aware Routing den Pfad, der die SLA gerade erfüllt. Über das Internet garantiert es aber keine Latenz, es kann nur zwischen vorhandenen Pfaden wählen. Die Tunnel sind IPsec-verschlüsselt.")
F("1.2.b", "Eine Filiale hat nur eine einzige Internetleitung. Welcher SD-WAN-Vorteil entfällt dort weitgehend?",
  ["Die Pfadwahl nach SLA zwischen mehreren Transporten", "Die zentrale Verwaltung", "Die Verschlüsselung der Tunnel", "Zero-Touch-Provisioning"], [0],
  "Application-Aware Routing braucht Alternativen. Mit nur einem Transport kann SD-WAN schlechte Qualität messen und melden, aber nicht ausweichen. Zentrale Verwaltung, IPsec und ZTP bleiben.")
F("1.2.b", "Was passiert in Cisco Catalyst SD-WAN, wenn alle SD-WAN Controller ausfallen?",
  ["Die Edges leiten mit dem zuletzt gelernten Zustand weiter, standardmäßig bis zu 12 Stunden (OMP Graceful Restart)",
   "Alle Tunnel brechen sofort ab", "Die Edges fallen auf statisches Routing zurück und löschen alle OMP-Routen",
   "Der SD-WAN Manager übernimmt die Rolle der Controller"], [0],
  "Die Datenebene läuft auf den Edges. OMP Graceful Restart hält gelernte Routen und Schlüssel, standardmäßig 43 200 Sekunden. Neue Routen, Policies und Schlüsselwechsel gibt es aber erst, wenn ein Controller wieder erreichbar ist. Das ist die Grenze des zentralen Steuerungsmodells.")
F("1.2.b", "Welchen Betriebsvorteil bringt Zero-Touch-Provisioning (PnP) bei neuen Filialen?",
  ["Das Gerät wird vor Ort nur verkabelt und holt sich Identität, Controller-Adressen und Konfiguration selbst",
   "Die Filiale braucht keinen Internetanschluss mehr", "Das Gerät braucht keine Lizenz", "Es ersetzt die Zertifikate durch Passwörter"], [0],
  "Das Edge meldet sich beim PnP-Dienst beziehungsweise beim SD-WAN Validator, wird über seine Seriennummer und sein Zertifikat erkannt und bekommt die Konfiguration aus dem SD-WAN Manager. Vor Ort braucht es kein CLI-Wissen.")
F("1.2.b", "Welche Aussage beschreibt eine Grenze von SD-WAN richtig?",
  ["Die IPsec-Kapselung kostet Bytes pro Paket, die effektive MTU im Tunnel sinkt",
   "SD-WAN kann nur zwei Transporte gleichzeitig nutzen", "SD-WAN funktioniert nicht hinter NAT", "SD-WAN unterstützt keine Sprache"], [0],
  "IPsec und die Tunnelheader verkleinern die nutzbare MTU, deshalb sind TCP-MSS-Anpassung und passende Tunnel-MTU wichtig. SD-WAN arbeitet mit NAT-Traversal und mehr als zwei Transporten, und Sprache ist ein typischer Fall für Application-Aware Routing.")
F("1.2.b", "Ein Unternehmen will, dass Office-365-Verkehr der Filialen direkt ins Internet geht statt über das Rechenzentrum. Wie heißt das in SD-WAN?",
  ["Direct Internet Access (DIA) beziehungsweise Cloud OnRamp for SaaS", "Hub-and-Spoke-Topologie", "TLOC Extension", "Service Chaining über das Rechenzentrum"], [0],
  "DIA bricht Verkehr lokal aus. Cloud OnRamp for SaaS misst zusätzlich die Qualität zu den SaaS-Anbietern und wählt den besten Ausgang. Backhaul über das Rechenzentrum kostet Latenz.")

# ============================================================ 1.3.b Fabric und klassischer Campus
F("1.3.b", "Über welchen Knoten tauscht eine SD-Access-Fabric Verkehr mit dem klassischen Campus und dem WAN aus?",
  ["Border Node", "Edge Node", "Control Plane Node", "Intermediate Node"], [0],
  "Der Border Node verbindet die Fabric mit Netzen außerhalb, meist per VRF-Lite und BGP je Virtual Network. Edge Nodes binden Endgeräte an, der Control Plane Node ist der LISP-Map-Server, Intermediate Nodes routen nur im Underlay.")
F("1.3.b", "Bei einer Migration sollen Hosts im alten Campus-VLAN und Hosts in der Fabric vorübergehend im selben Subnetz liegen. Welche Funktion macht das möglich?",
  ["Layer-2-Border-Handoff", "Anycast-Gateway auf dem Border", "VRF-Leaking am Fusion-Router", "Eine SGACL zwischen den Netzen"], [0],
  "Der Layer-2-Border-Handoff verlängert ein Fabric-Subnetz in ein klassisches VLAN. So lassen sich Hosts schrittweise umziehen, ohne neue IP-Adressen.")
M("1.3.b", "Ordne jedem klassischen Campus-Baustein seine Entsprechung in SD-Access zu.",
  ["VLAN-Trunks und Spanning Tree im Access", "HSRP-Paar an der Distribution", "VRF-Lite pro Mandant", "IP-basierte ACLs"],
  ["Geroutetes Underlay mit VXLAN-Overlay", "Anycast-Gateway auf jedem Edge Node", "Virtual Network (VN)", "SGACL mit Scalable Group Tags"], [0, 1, 2, 3],
  "SD-Access ersetzt Layer-2-Ausdehnung durch ein geroutetes Underlay. Jeder Edge Node ist Gateway mit derselben IP und MAC. VNs trennen grob (Makrosegmentierung), SGTs fein und adressunabhängig.")
F("1.3.b", "Welches Routingprotokoll richtet Catalyst Center bei LAN Automation im SD-Access-Underlay ein?",
  ["IS-IS", "OSPF", "EIGRP", "BGP"], [0],
  "LAN Automation baut ein Underlay mit IS-IS. Ein manuell gebautes Underlay darf auch OSPF nutzen, Cisco empfiehlt IS-IS.")
F("1.3.b", "Welche Aussage über Spanning Tree in einer SD-Access-Fabric stimmt?",
  ["Zwischen den Fabric-Knoten gibt es keine Layer-2-Schleifen, also wird STP dort nicht gebraucht",
   "Jeder Edge Node muss Root Bridge für alle VLANs sein", "Die Fabric nutzt MST mit einer Region pro VN", "STP läuft im VXLAN-Overlay"], [0],
  "Die Links zwischen den Knoten sind geroutete Punkt-zu-Punkt-Links. STP bleibt nur lokal an Access-Ports oder an angehängten Layer-2-Switches (Extended Nodes) wichtig.")

# ============================================================ 1.4 QoS ist ausreichend abgedeckt

# ============================================================ 2.1.a Hypervisor-Typen
F("2.1.a", "Welche Aussage über einen Typ-2-Hypervisor stimmt?",
  ["Er läuft als Anwendung auf einem Host-Betriebssystem und eignet sich vor allem für Labore und Arbeitsplätze",
   "Er läuft direkt auf der Hardware und hat die geringste Latenz", "Er braucht keine CPU-Virtualisierungsunterstützung", "Er kann nur Linux-Gäste ausführen"], [0],
  "VMware Workstation, VirtualBox oder Parallels laufen auf Windows, macOS oder Linux. Das Host-Betriebssystem kostet Leistung und vergrößert die Angriffsfläche.")
F("2.1.a", "Warum setzen Rechenzentren fast immer Typ-1-Hypervisoren ein? (Wähle zwei)",
  ["Bessere Leistung, weil kein Host-Betriebssystem dazwischen liegt", "Kleinere Angriffsfläche",
   "Sie brauchen keine Lizenz", "Sie erlauben mehr vCPUs pro VM als physische Kerne vorhanden sind", "Sie laufen in jedem Browser"], [0, 1],
  "ESXi, Hyper-V oder KVM-basierte Systeme sitzen direkt auf der Hardware. Überbuchung von vCPUs ist bei beiden Typen möglich und kein Unterscheidungsmerkmal.")
F("2.1.a", "Welche CPU-Funktion brauchen moderne Hypervisoren für effiziente Virtualisierung?",
  ["Intel VT-x beziehungsweise AMD-V", "Hyper-Threading", "AES-NI", "Turbo Boost"], [0],
  "Die Hardware-Virtualisierungserweiterungen lassen Gastsysteme privilegierte Befehle direkt ausführen, ohne aufwendige Übersetzung. AES-NI beschleunigt Verschlüsselung, Hyper-Threading verdoppelt logische Kerne.")
F("2.1.a", "Einem Host mit 16 physischen Kernen sind VMs mit zusammen 48 vCPUs zugewiesen. Was gilt?",
  ["Das ist Überbuchung; es geht gut, solange nicht alle VMs gleichzeitig Rechenzeit brauchen, sonst steigt die Wartezeit (CPU Ready)",
   "Der Hypervisor startet nur VMs bis 16 vCPUs", "Jede vCPU bekommt fest ein Drittel eines Kerns", "Das ist nur mit Typ-2-Hypervisoren möglich"], [0],
  "Hypervisoren teilen physische Kerne zeitlich auf. Überbuchung ist normal, kritisch wird sie, wenn viele VMs gleichzeitig rechnen wollen.")

# ============================================================ 2.1.b Virtuelle Maschinen
F("2.1.b", "Eine VM soll per Live-Migration (vMotion) auf einen anderen Host wandern. Was muss im Netz gegeben sein?",
  ["Das VLAN beziehungsweise Subnetz der VM muss auch am Zielhost verfügbar sein", "Die VM braucht eine neue IP-Adresse",
   "Beide Hosts brauchen dieselbe Management-IP", "Die VM muss vorher heruntergefahren werden"], [0],
  "Die VM behält IP- und MAC-Adresse. Deshalb muss ihr Netz am Ziel anliegen. Der Hypervisor schickt nach dem Umzug ein RARP- beziehungsweise GARP-Paket, damit die Switches die MAC neu lernen.")
F("2.1.b", "Welche Aussage über einen VM-Snapshot stimmt?",
  ["Er ist kein Backup: Er hängt an der Basisdisk und geht mit ihr verloren", "Er ist eine vollständige Kopie der VM",
   "Er beschleunigt die VM", "Er sichert nur die Netzwerkkonfiguration"], [0],
  "Ein Snapshot friert die Basisdisk ein und schreibt Änderungen in eine Delta-Datei. Er eignet sich für Rücksprünge vor Updates. Lange Snapshot-Ketten kosten Leistung.")
F("2.1.b", "Auf welcher Cisco-Plattform laufen in der Filiale virtuelle Netzfunktionen wie Catalyst 8000V und eine virtuelle Firewall nebeneinander?",
  ["ENCS mit NFVIS", "Catalyst 9300 mit StackWise", "Nexus 9000 im NX-OS-Modus", "Meraki MX"], [0],
  "NFVIS ist ein KVM-basierter Hypervisor von Cisco für die Filiale, ENCS die passende Hardware. So laufen Router, Firewall und WAN-Optimierung als VMs auf einer Box.")
F("2.1.b", "Was sieht der Gast in einer VM als Netzwerkkarte?",
  ["Eine virtuelle NIC (etwa vmxnet3 oder virtio), die an einen virtuellen Switch angeschlossen ist", "Die physische NIC des Hosts direkt, immer",
   "Gar keine, VMs kommunizieren nur über Shared Memory", "Einen USB-Netzwerkadapter"], [0],
  "Der Hypervisor emuliert oder paravirtualisiert eine NIC. Direkter Zugriff auf eine physische NIC gibt es nur mit Passthrough oder SR-IOV.")

# ============================================================ 2.1.c Virtuelles Switching
F("2.1.c", "Was unterscheidet einen VMware vSphere Distributed Switch (vDS) vom Standard vSwitch?",
  ["Der vDS wird zentral in vCenter konfiguriert und gilt für viele Hosts gleichzeitig", "Der vDS läuft auf einem physischen Switch",
   "Nur der vDS kann VLANs", "Der vDS braucht keine Uplinks"], [0],
  "Ein Standard vSwitch wird pro Host gepflegt. Der vDS hält eine einheitliche Konfiguration über alle Hosts und bringt Funktionen wie LACP, NetFlow und Port Mirroring mit.")
F("2.1.c", "Warum braucht ein VMware vSwitch kein Spanning Tree?",
  ["Er leitet nie Frames von einem Uplink auf einen anderen Uplink weiter", "Er blockiert alle Uplinks bis auf einen",
   "Er führt intern RSTP aus", "VMs senden keine Broadcasts"], [0],
  "Frames von einem physischen Uplink gehen nur an VMs, nie zurück auf einen anderen Uplink. Damit entsteht keine Schleife über den Host. Die physischen Ports zum Host konfiguriert man als Edge (PortFast).")
F("2.1.c", "Eine Portgruppe auf einem Standard vSwitch hat die VLAN-ID 4095. Was bedeutet das?",
  ["Virtual Guest Tagging: Die VM taggt selbst, der vSwitch reicht die Tags durch", "Die Portgruppe ist abgeschaltet",
   "Die VM ist im Native VLAN", "Der physische Switch taggt (External Switch Tagging)"], [0],
  "VLAN 0 oder keine ID heißt External Switch Tagging, eine ID von 1 bis 4094 Virtual Switch Tagging. 4095 heißt: Der Gast setzt die 802.1Q-Tags selbst, etwa bei einer virtuellen Firewall mit Subinterfaces.")
F("2.1.c", "Eine VM nutzt SR-IOV. Welche Aussage stimmt?",
  ["Die VM greift über eine Virtual Function direkt auf die physische NIC zu und umgeht den vSwitch",
   "Der Verkehr läuft doppelt durch den vSwitch", "SR-IOV ist ein Routingprotokoll für VMs", "Die VM kann danach beliebig per vMotion wandern"], [0],
  "SR-IOV bringt fast Leitungsgeschwindigkeit bei geringer CPU-Last, typisch für virtuelle Router und Firewalls. Dafür fallen vSwitch-Funktionen weg, und die Live-Migration ist eingeschränkt.")

F("2.1.c", "Ein vSwitch hat zwei Uplinks mit der Standard-Lastverteilung »Route based on originating virtual port«. Was muss am physischen Switch konfiguriert sein?",
  ["Zwei normale Trunk-Ports, kein EtherChannel", "Ein statischer EtherChannel (mode on)", "Ein LACP-EtherChannel", "Ein Port im Access-Modus und einer als Trunk"], [0],
  "Bei dieser Methode wird jede VM fest einem Uplink zugeordnet, ihre MAC erscheint also nur an einem Switchport. Ein EtherChannel braucht dagegen »Route based on IP hash« (statisch) oder LACP auf einem Distributed Switch.")

# ============================================================ 2.2.a VRF
F("2.2.a", "Zwei Mandanten nutzen beide 10.0.0.0/24. Was gilt mit VRF-Lite auf demselben Router?",
  ["Beide Netze können nebeneinander existieren, weil jedes VRF eine eigene Routingtabelle hat", "Ein Mandant muss NAT verwenden",
   "VRF-Lite verlangt eindeutige Adressen über alle VRFs", "Nur ein VRF darf das Netz in BGP anbieten"], [0],
  "Überlappende Adressen sind ein Hauptgrund für VRFs. Erst wenn Verkehr zwischen den VRFs fließen soll, braucht es NAT oder getrennte Adressen.")
F("2.2.a", "Auf welche zwei Arten lässt sich eine Route von VRF B nach VRF A übernehmen (Route Leaking), ohne MPLS? (Wähle zwei)",
  ["Statische Route in VRF A mit Ausgangsinterface und Next Hop im VRF B", "Import und Export von Route Targets in BGP auf demselben Router",
   "Ein zweites `ip vrf forwarding` auf demselben Interface", "`redistribute connected` im globalen OSPF", "`ip route 0.0.0.0 0.0.0.0 Null0`"], [0, 1],
  "Ein Interface gehört genau einem VRF. Leaking geht statisch oder über BGP: VRF B exportiert mit einem Route Target, VRF A importiert es. Das funktioniert lokal auch ohne MPLS-Nachbarn.")

# ============================================================ 2.3.a LISP
F("2.3.a", "Was ist in LISP ein RLOC?",
  ["Die Adresse eines xTR im Underlay, unter der eine Site erreichbar ist", "Die Adresse eines Endgeräts", "Die Adresse des Map-Servers", "Ein Präfix, das nur innerhalb der Site gilt"], [0],
  "LISP trennt Identität (EID, das Endgerät) und Ort (RLOC, der Tunnelendpunkt). Der Mapping-Dienst ordnet EIDs ihren RLOCs zu.")
F("2.3.a", "Welche Aufgabe hat ein Proxy-xTR (PxTR)?",
  ["Er verbindet LISP-Sites mit Netzen, die kein LISP sprechen", "Er speichert die Mappings aller Sites", "Er verschlüsselt LISP-Verkehr", "Er ersetzt den Map-Resolver"], [0],
  "Der PITR kündigt EID-Präfixe in die Nicht-LISP-Welt an und kapselt eingehenden Verkehr. Der PETR nimmt Verkehr von LISP-Sites an Nicht-LISP-Ziele an. Zusammen heißen sie PxTR.")

# ============================================================ 2.3.b VXLAN
F("2.3.b", "Wie viele Segmente lassen sich mit dem VXLAN Network Identifier (VNI) unterscheiden?",
  ["Rund 16 Millionen (24 Bit)", "4094 (12 Bit)", "65 535 (16 Bit)", "Rund 4 Milliarden (32 Bit)"], [0],
  "Der VNI ist 24 Bit lang. 802.1Q bietet mit 12 Bit nur 4094 nutzbare VLANs.")
F("2.3.b", "Welche Control Plane nutzen VXLAN-Fabrics im Rechenzentrum (etwa mit Nexus 9000) typischerweise, um MAC- und IP-Adressen zu verteilen?",
  ["MP-BGP EVPN", "OSPF mit Typ-5-LSAs", "Flood-and-Learn über STP", "LISP"], [0],
  "BGP EVPN verteilt MAC- und IP-Bindungen als Routen und spart so Fluten. Flood-and-Learn ohne Control Plane geht auch, skaliert aber schlechter. SD-Access nutzt LISP als Control Plane.")
F("2.3.b", "Welche MTU braucht das Underlay mindestens, damit VXLAN Frames mit 1500 Byte Nutzlast ohne Fragmentierung transportiert?",
  ["1550 Byte", "1500 Byte", "1504 Byte", "9216 Byte"], [0],
  "VXLAN fügt 50 Byte hinzu: äußerer Ethernet-, IP-, UDP- und VXLAN-Header. Viele Fabrics nutzen gleich Jumbo Frames.")

# ============================================================ 3.1.a 802.1Q und Trunks
F("3.1.a", "Warum werden Frames aus VLAN 30 nicht über den Trunk weitergeleitet?",
  ["VLAN 30 existiert nicht in der VLAN-Datenbank des Switches", "VLAN 30 fehlt in der Allowed-Liste", "Das Native VLAN ist falsch", "VTP-Pruning entfernt VLAN 30"], [0],
  "Die Allowed-Liste enthält 30, aber in »allowed and active in management domain« fehlt es. Das heißt: Der Switch kennt das VLAN nicht. Abhilfe: `vlan 30`. Wäre es gepruned, stünde es in der zweiten Zeile, aber nicht in der letzten.",
  x="""
Switch# show interfaces trunk

Port        Mode             Encapsulation  Status        Native vlan
Gi1/0/24    on               802.1q         trunking      1

Port        Vlans allowed on trunk
Gi1/0/24    10,20,30

Port        Vlans allowed and active in management domain
Gi1/0/24    10,20

Port        Vlans in spanning tree forwarding state and not pruned
Gi1/0/24    10,20
""")
F("3.1.a", "Welche DTP-Kombination bildet einen Trunk?",
  ["dynamic desirable auf der einen, dynamic auto auf der anderen Seite", "dynamic auto auf beiden Seiten",
   "access auf der einen, trunk auf der anderen Seite", "trunk mit `switchport nonegotiate` auf der einen, dynamic auto auf der anderen Seite"], [0],
  "auto wartet nur. desirable fragt aktiv an, auto stimmt zu. Mit nonegotiate sendet die Gegenseite keine DTP-Pakete, ein auto-Port bleibt dann Access.")
F("3.1.a", "Wie groß ist das 802.1Q-Tag, und wie viele Bit hat die VLAN-ID?",
  ["4 Byte, 12 Bit", "2 Byte, 10 Bit", "4 Byte, 16 Bit", "8 Byte, 12 Bit"], [0],
  "Das Tag besteht aus TPID 0x8100 (16 Bit), 3 Bit Priorität (PCP), 1 Bit DEI und 12 Bit VLAN-ID. Nutzbar sind VLAN 1 bis 4094.")

# ============================================================ 3.2.a EIGRP/OSPF und Route-Maps (Lab 37)
F("3.2.a", "Welche zwei Aussagen zur Logik einer Route-Map stimmen? (Wähle zwei)",
  ["Mehrere match-Zeilen verschiedener Art in einer Sequenz müssen alle zutreffen (UND)",
   "Mehrere Werte in einer match-Zeile genügen einzeln (ODER)",
   "Eine Sequenz ohne match-Zeile trifft nichts", "Was keine Sequenz trifft, wird unverändert erlaubt", "deny-Sequenzen dürfen keine match-Zeilen haben"], [0, 1],
  "`match ip address prefix-list A` und `match tag 7` in derselben Sequenz: beide müssen passen. `match tag 7 8`: eines genügt. Eine Sequenz ohne match trifft alles. Am Ende steht ein implizites deny.")
F("3.2.a", "R3 hat `distribute-list route-map R3-IN in` unter `router ospf 1`. Was filtert der Befehl?",
  ["Nur, was R3 in seine Routingtabelle übernimmt; die LSAs bleiben in der LSDB und werden weitergeflutet",
   "Die LSAs, die R3 von seinen Nachbarn annimmt", "Die Routen, die R3 an Nachbarn sendet", "Nur externe Routen von ASBRs anderer Areas"], [0],
  "OSPF ist ein Link-State-Protokoll, alle Router einer Area brauchen dieselbe LSDB. Eine eingehende Distribute-List wirkt daher nur zwischen SPF und Routingtabelle. Router hinter R3 sehen die Routen weiterhin.")
F("3.2.a", "R1 und R2 verteilen gegenseitig zwischen EIGRP und OSPF. Wozu dient die gezeigte Route-Map auf beiden Routern?",
  ["Sie verhindert, dass Routen, die aus EIGRP nach OSPF kamen, wieder zurück nach EIGRP verteilt werden",
   "Sie setzt die Metrik für alle OSPF-Routen auf 100", "Sie filtert nur Default-Routen", "Sie verhindert die Redistribution aller OSPF-Routen"], [0],
  "Beim Eintritt nach OSPF bekommt jede EIGRP-Route Tag 90. Beim Rückweg nach EIGRP werden Routen mit Tag 90 verworfen, Sequenz 20 erlaubt den Rest. So entstehen bei zwei Redistributionspunkten keine Schleifen.",
  x="""
route-map EIGRP-TO-OSPF permit 10
 set tag 90
!
route-map OSPF-TO-EIGRP deny 10
 match tag 90
route-map OSPF-TO-EIGRP permit 20
!
router ospf 1
 redistribute eigrp 100 subnets route-map EIGRP-TO-OSPF
router eigrp 100
 redistribute ospf 1 metric 100000 10 255 1 1500 route-map OSPF-TO-EIGRP
""")
F("3.2.a", "Welche administrative Distanz hat eine externe EIGRP-Route, und welche eine OSPF-Route?",
  ["170 und 110", "90 und 110", "170 und 120", "110 und 90"], [0],
  "Intern EIGRP 90, extern EIGRP 170, OSPF 110 (intern wie extern). An einem zweiten Redistributionspunkt zieht der Router deshalb eine OSPF-Route (110) einer externen EIGRP-Route (170) vor, auch wenn das Ziel eigentlich im EIGRP-Teil liegt. Das ist eine typische Ursache für Umwege.")

# ============================================================ 3.2.c eBGP-Policy (Lab 38)
F("3.2.c", "Was bewirkt `continue 20` in Sequenz 10 einer eingehenden BGP-Route-Map?",
  ["Nach einem Treffer in Sequenz 10 wird zusätzlich Sequenz 20 ausgewertet, und deren set-Befehle kommen hinzu",
   "Sequenz 10 wird übersprungen", "Die Route wird abgelehnt, wenn Sequenz 20 nicht trifft", "Die Route-Map wird nach 20 Sekunden erneut ausgewertet"], [0],
  "Normalerweise endet die Auswertung mit dem ersten Treffer. continue wertet nach einem Treffer weitere Sequenzen aus, etwa erst Local Preference, dann eine Community.")
F("3.2.c", "Ein Präfix kommt mit Community 65300:10 an. Die eingehende Route-Map setzt `set community 65001:100`. Was trägt das Präfix danach?",
  ["Nur 65001:100", "65300:10 und 65001:100", "Nur 65300:10", "Gar keine Community"], [0],
  "Ohne additive ersetzt set community alle vorhandenen Communities. Mit `set community 65001:100 additive` blieben beide erhalten.")
F("3.2.c", "Wozu dient eine ausgehende Route-Map mit `match as-path 1` und `ip as-path access-list 1 permit ^$` gegenüber beiden Providern?",
  ["Nur eigene Präfixe werden angekündigt, das Unternehmen wird kein Transit-AS",
   "Nur Präfixe der Provider werden weitergegeben", "Leere Updates werden unterdrückt", "Der AS-Path wird gelöscht"], [0],
  "`^$` trifft einen leeren AS-Path, also lokal erzeugte Präfixe. Ohne diesen Filter könnte ein Unternehmen mit zwei Providern Routen von A an B weitergeben und Transitverkehr anziehen.")
F("3.2.c", "R1 setzt in einer ausgehenden Route-Map Communities, doch der Nachbar sieht sie nicht. Was fehlt?",
  ["`neighbor x.x.x.x send-community`", "`bgp always-compare-med`", "`neighbor x.x.x.x next-hop-self`", "`set community additive` statt `set community`"], [0],
  "IOS sendet Communities standardmäßig nicht. `send-community` (standard, extended oder both) schaltet das pro Nachbar ein.")
F("3.2.c", "Ein Unternehmen will, dass eingehender Verkehr für 198.51.100.0/24 bevorzugt über ISP-A kommt. Was ist der übliche Weg?",
  ["Das Präfix gegenüber ISP-B mit mehrfach vorangestellter eigener AS ankündigen (AS-Path Prepending)",
   "Local Preference 200 für ISP-A setzen", "Weight auf der ISP-A-Session erhöhen", "Den MED gegenüber ISP-A erhöhen"], [0],
  "Local Preference und Weight wirken nur auf den eigenen ausgehenden Verkehr. Für den Rückweg muss man beeinflussen, was andere AS sehen: Ein längerer AS-Path über B macht A attraktiver. Ein niedriger MED wirkt nur gegenüber demselben Nachbar-AS.")

# ============================================================ 3.2.d Policy-based Routing
F("3.2.d", "Auf welchen Verkehr wirkt `ip policy route-map PBR` auf GigabitEthernet0/0?",
  ["Auf Pakete, die über Gi0/0 empfangen werden", "Auf Pakete, die über Gi0/0 gesendet werden", "Auf alle Pakete des Routers", "Nur auf Pakete, die der Router selbst erzeugt"], [0],
  "PBR wirkt eingehend auf dem Interface. Für Pakete, die der Router selbst erzeugt (etwa Ping oder IP SLA), braucht es `ip local policy route-map`.")
F("3.2.d", "Was passiert mit einem Paket, das keine Sequenz der PBR-Route-Map trifft?",
  ["Es wird normal nach der Routingtabelle weitergeleitet", "Es wird verworfen", "Es wird an Null0 geschickt", "Es wird an den Default-Gateway gesendet, auch wenn es eine spezifischere Route gibt"], [0],
  "Anders als bei Redistribution bedeutet kein Treffer (oder ein Treffer in einer deny-Sequenz) bei PBR nur: keine Policy, normales Routing.")
F("3.2.d", "Worin unterscheidet sich `set ip default next-hop` von `set ip next-hop`?",
  ["default next-hop greift nur, wenn die Routingtabelle keine explizite Route zum Ziel hat (die Default-Route zählt nicht)",
   "default next-hop gilt nur für die Default-Route 0.0.0.0/0", "Es gibt keinen Unterschied", "default next-hop gilt nur für lokal erzeugte Pakete"], [0],
  "`set ip next-hop` überstimmt die Routingtabelle. `set ip default next-hop` ist nur ein Ersatz für Ziele, die der Router sonst bloß über die Default-Route erreichen würde.")
F("3.2.d", "Was bewirkt `set ip next-hop verify-availability 10.1.1.2 1 track 5`?",
  ["10.1.1.2 wird nur genutzt, solange Track 5 Up ist; sonst folgt das Paket der nächsten Angabe oder dem normalen Routing",
   "Der Router pingt 10.1.1.2 jede Sekunde", "Track 5 wird Down, sobald PBR greift", "PBR wird nach fünf Fehlern abgeschaltet"], [0],
  "Ohne Tracking prüft PBR nur, ob der Next Hop direkt angeschlossen ist. Fällt das Gerät dahinter aus oder dessen Uplink, laufen die Pakete ins Leere. Mit verify-availability und einem IP-SLA-Track wird PBR ausfallsicher. Die 1 ist die Reihenfolge bei mehreren Next Hops.")
F("3.2.d", "Wie prüfst du, ob die PBR-Policy überhaupt Pakete trifft?",
  ["`show route-map` und dort »Policy routing matches«", "`show ip route`", "`show ip policy` zeigt die Trefferzahl pro Paket", "`show ip cef`"], [0],
  "`show route-map` zählt PBR-Treffer pro Sequenz. `show ip policy` zeigt nur, welche Route-Map auf welchem Interface hängt. Die Routingtabelle ändert PBR nicht.")

# ============================================================ 3.3.a NTP und PTP
F("3.3.a", "Wann ist PTP (IEEE 1588) statt NTP angebracht?",
  ["Wenn Genauigkeit im Sub-Mikrosekundenbereich nötig ist, etwa in Industrie, Mobilfunk oder Audio/Video", "Für Logfiles auf Routern",
   "Wenn kein Netzwerk verfügbar ist", "PTP ist nur eine ältere Version von NTP"], [0],
  "NTP erreicht im LAN etwa Millisekunden. PTP nutzt Zeitstempel in der Hardware und erreicht weit bessere Werte. Dafür müssen die Switches im Pfad PTP unterstützen.")
F("3.3.a", "Was macht eine PTP Transparent Clock?",
  ["Sie misst, wie lange eine PTP-Nachricht im Switch verweilt, und trägt das in die Nachricht ein", "Sie ist die genaueste Uhr im Netz und wird Grandmaster",
   "Sie synchronisiert sich selbst und gibt die Zeit als Master an andere Ports weiter", "Sie leitet PTP-Nachrichten unverändert weiter, wie jeder Switch"], [0],
  "Die Transparent Clock korrigiert die Verweilzeit (correction field), ohne selbst Master zu sein. Eine Boundary Clock synchronisiert sich auf einem Port und ist auf den anderen Master. Der Grandmaster ist die Referenz.")

# ============================================================ 3.3.b NAT und PAT
M("3.3.b", "Ordne die NAT-Begriffe zu. Ein interner PC 192.168.1.10 ruft über PAT (203.0.113.5) den Server 198.51.100.20 auf.",
  ["Inside local", "Inside global", "Outside global"], ["192.168.1.10", "203.0.113.5", "198.51.100.20"], [0, 1, 2],
  "Inside und outside sagen, wo der Host steht. Local und global sagen, aus welcher Sicht die Adresse gilt. Ohne Outside-NAT sind Outside local und Outside global gleich.")
F("3.3.b", "Was macht `ip nat inside source static tcp 192.168.1.50 443 203.0.113.10 8443`?",
  ["Verbindungen auf 203.0.113.10 Port 8443 gehen an 192.168.1.50 Port 443", "Der Server ist auf allen Ports unter 203.0.113.10 erreichbar",
   "192.168.1.50 nutzt für ausgehende Verbindungen Port 8443", "Der Router lauscht selbst auf Port 8443"], [0],
  "Statisches PAT (Port Forwarding) bildet eine Kombination aus Adresse und Port ab. Andere Ports von 203.0.113.10 bleiben frei für weitere Abbildungen.")

# ============================================================ 3.3.c HSRP und VRRP
F("3.3.c", "Welche zwei Aussagen über VRRP stimmen? (Wähle zwei)",
  ["Preemption ist standardmäßig eingeschaltet", "Die virtuelle IP darf die echte Interface-Adresse eines Routers sein",
   "VRRP nutzt UDP-Port 1985", "Die virtuelle MAC lautet 0000.0c07.acXX", "VRRP ist proprietär von Cisco"], [0, 1],
  "VRRP ist offen (RFC 5798), läuft als IP-Protokoll 112 an 224.0.0.18 und nutzt 0000.5e00.01XX. Besitzt ein Router die virtuelle IP selbst, hat er Priorität 255 und ist immer Master. HSRP nutzt UDP 1985 und hat Preemption standardmäßig aus.")
F("3.3.c", "Welche Priorität hat ein HSRP-Router ohne Konfiguration, und wer gewinnt bei Gleichstand?",
  ["100; die höhere Interface-IP-Adresse", "100; die niedrigere IP-Adresse", "255; der zuerst gestartete Router", "1; die höhere MAC-Adresse"], [0],
  "Standard ist 100 bei HSRP und VRRP. Bei Gleichstand gewinnt die höhere IP-Adresse. Ohne Preemption bleibt aber der Router aktiv, der es zuerst wurde.")
F("3.3.c", "R1 und R2 laufen HSRP Version 1 auf VLAN 10, Gruppe 300 soll konfiguriert werden. Was ist nötig?",
  ["`standby version 2`, weil Version 1 nur Gruppen 0 bis 255 kennt", "Nichts, Version 1 kennt Gruppen bis 4095",
   "Ein Wechsel zu VRRP", "`standby 300 priority 300`"], [0],
  "HSRPv1 kennt Gruppen 0 bis 255, HSRPv2 0 bis 4095 und IPv6. v2 nutzt 224.0.0.102 und die MAC 0000.0c9f.fXXX.")

# ============================================================ 4.2 Flexible NetFlow
F("4.2", "Welche Felder in diesem Flow Record legen fest, was ein Flow ist?",
  ["Die match-Felder (Key Fields): Quell- und Zieladresse, Protokoll und Ports", "Die collect-Felder (Non-Key Fields)",
   "Alle Felder gleichermaßen", "Nur der Exporter bestimmt das"], [0],
  "match-Felder sind Key Fields: Pakete mit gleichen Werten gehören zum selben Flow. collect-Felder werden nur gesammelt, etwa Byte- und Paketzähler.",
  x="""
flow record REC-5TUPLE
 match ipv4 source address
 match ipv4 destination address
 match ipv4 protocol
 match transport source-port
 match transport destination-port
 collect counter bytes long
 collect counter packets long
 collect timestamp absolute first
""")
F("4.2", "Mit welchem Befehl aktivierst du den Flow Monitor MON für eingehenden Verkehr auf Gi0/1?",
  ["`ip flow monitor MON input` im Interface", "`flow monitor MON interface Gi0/1`", "`ip flow ingress`", "`service-policy input MON`"], [0],
  "Flexible NetFlow hängt einen Monitor pro Richtung an ein Interface. `ip flow ingress` ist die klassische NetFlow-Syntax ohne Record und Monitor.")
F("4.2", "Mit welchem Befehl siehst du die aktuell erfassten Flows auf dem Router selbst, ohne Collector?",
  ["`show flow monitor MON cache`", "`show flow exporter`", "`show ip cache flow` (bei Flexible NetFlow)", "`show flow record`"], [0],
  "Der Cache zeigt die Flows mit Key- und Non-Key-Feldern. `show flow exporter` zeigt den Export-Status, `show flow record` nur die Definition.")

# ============================================================ 4.3 SPAN, RSPAN, ERSPAN
F("4.3", "Was muss für RSPAN auf allen Switches im Pfad zwischen Quelle und Analyzer konfiguriert sein?",
  ["Ein eigenes VLAN mit `remote-span`, das über die Trunks erlaubt ist", "Eine GRE-Verbindung", "Dieselbe Session-Nummer auf allen Switches", "Ein Layer-3-Interface pro Switch"], [0],
  "RSPAN transportiert den gespiegelten Verkehr in einem Layer-2-VLAN. Auf den Zwischenswitches braucht es nur das RSPAN-VLAN, keine Session. ERSPAN nutzt dagegen GRE über Layer 3.")
F("4.3", "Welcher Parameter muss bei ERSPAN an Quelle und Ziel übereinstimmen?",
  ["Die erspan-id", "Die Session-Nummer", "Die Quell-VLANs", "Das Native VLAN"], [0],
  "Die erspan-id kennzeichnet die Session im GRE-Header. Die Session-Nummer ist nur lokal. Auf der Quelle steht unter `destination` die IP des Ziels, die origin-ip ist die eigene Absenderadresse.")
F("4.3", "Die SPAN-Quelle Gi1/0/1 und Gi1/0/2 (je 1 Gbit/s, beide Richtungen) spiegelt auf Gi1/0/24 (1 Gbit/s). Was passiert bei hoher Last?",
  ["Der Zielport kann nicht alles aufnehmen, gespiegelte Pakete gehen verloren; der Produktivverkehr ist nicht betroffen",
   "Die Quellports werden gedrosselt", "Der Switch fällt in den Software-Pfad", "SPAN schaltet sich ab"], [0],
  "Bis zu 4 Gbit/s Spiegelverkehr treffen auf 1 Gbit/s. SPAN hat niedrige Priorität und verwirft Kopien, nie Originale. Deshalb zeigt ein Analyzer bei Last oft Lücken.")

# ============================================================ 4.5 Catalyst Center und KI
F("4.5", "Über welche Schnittstelle bindet man Catalyst Center an ein ITSM-System wie ServiceNow an?",
  ["Integration API (westbound)", "Intent API (northbound)", "Multivendor SDK (southbound)", "NETCONF zu den Geräten"], [0],
  "Cisco nennt die REST-API für eigene Skripte Intent API (northbound), die Anbindung an ITSM und andere Plattformen Integration API (westbound). Events und Benachrichtigungen gehen eastbound raus, die Geräte werden southbound angesprochen.")
F("4.5", "Was ist der Vorteil KI-gestützter Baselines (AI Network Analytics) gegenüber festen Schwellwerten?",
  ["Die Normalwerte werden je Standort und Tageszeit gelernt, Abweichungen fallen auf, ohne dass ständig Fehlalarme kommen",
   "Sie brauchen keine Telemetriedaten", "Sie konfigurieren die Geräte selbstständig neu", "Sie ersetzen SNMP-Traps vollständig"], [0],
  "Ein fester Schwellwert von etwa 80 % Onboarding-Erfolg passt nicht für jeden Standort. Die KI lernt das typische Verhalten und meldet echte Ausreißer.")
F("4.5", "Was leistet SWIM (Software Image Management) in Catalyst Center?",
  ["Golden Images je Gerätefamilie festlegen, verteilen und mit Prüfungen vor und nach dem Update ausrollen", "Konfigurationen sichern",
   "WLAN-Kanäle automatisch planen", "Switches per IS-IS vernetzen"], [0],
  "SWIM markiert eine empfohlene Version als Golden Image, zeigt abweichende Geräte und aktualisiert sie in Wartungsfenstern mit Pre- und Post-Checks.")

# ============================================================ 5.1.a Lines und lokale Anmeldung
F("5.1.a", "SSH-Anmeldungen am Router schlagen fehl, Telnet ist abgeschaltet. Was fehlt?",
  ["`login local` statt `login`, denn SSH braucht eine Anmeldung mit Benutzername", "`transport input telnet ssh`",
   "`exec-timeout 0 0`", "`service password-encryption`"], [0],
  "`login` prüft nur das Line-Passwort. SSH verlangt eine Benutzeranmeldung über die lokale Datenbank (`username … secret …` und `login local`) oder über AAA.",
  x="""
username admin privilege 15 secret 9 $9$...
ip domain name lab.local
crypto key generate rsa modulus 2048
!
line vty 0 4
 password cisco
 login
 transport input ssh
""")
F("5.1.a", "Was bewirkt `service password-encryption`?",
  ["Klartext-Passwörter in der Konfiguration werden als Typ 7 gespeichert, ein leicht umkehrbares Verfahren", "Alle Passwörter werden mit scrypt gehasht",
   "Die Konfiguration wird beim Speichern verschlüsselt", "SSH wird erzwungen"], [0],
  "Typ 7 schützt nur vor einem Blick über die Schulter. Für echte Sicherheit nutzt man `secret` mit Typ 8 (PBKDF2) oder Typ 9 (scrypt).")
F("5.1.a", "Was macht `login block-for 120 attempts 3 within 60`?",
  ["Nach 3 Fehlversuchen innerhalb von 60 Sekunden sind 120 Sekunden lang keine Anmeldungen möglich", "Jeder Benutzer darf sich nur 3-mal pro Stunde anmelden",
   "Eine Sitzung wird nach 120 Sekunden Inaktivität beendet", "Nach 3 Fehlversuchen wird der Benutzer gelöscht"], [0],
  "Das bremst Brute-Force-Angriffe. Mit `login quiet-mode access-class` lassen sich Management-Hosts von der Sperre ausnehmen.")

# ============================================================ 5.2.a ACLs
F("5.2.a", "Wo platziert man nach der klassischen Regel eine erweiterte ACL und wo eine Standard-ACL?",
  ["Erweiterte nah an der Quelle, Standard nah am Ziel", "Beide nah an der Quelle", "Beide nah am Ziel", "Erweiterte nah am Ziel, Standard nah an der Quelle"], [0],
  "Eine erweiterte ACL kann Ziel und Port prüfen und verwirft unerwünschten Verkehr früh. Eine Standard-ACL kennt nur die Quelle; nah an der Quelle würde sie zu viel blockieren.")

# ============================================================ 5.2.b CoPP
F("5.2.b", "Mit welchen Befehlen wird eine CoPP-Policy aktiv?",
  ["`control-plane` und darin `service-policy input COPP`", "`interface Gi0/0` und `service-policy input COPP`",
   "`ip access-group COPP in` global", "`policy-map control-plane COPP`"], [0],
  "CoPP ist eine normale MQC-Policy, die am virtuellen Interface control-plane hängt. Sie wirkt nur auf Pakete, die an die CPU gehen.")
F("5.2.b", "Die ACL einer CoPP-Klasse enthält `deny icmp any any`. Was passiert mit ICMP-Paketen an den Router?",
  ["Sie treffen diese Klasse nicht und werden von der nächsten Klasse oder class-default behandelt", "Sie werden verworfen",
   "Sie werden doppelt gezählt", "Sie werden ohne Begrenzung durchgelassen, an allen Klassen vorbei"], [0],
  "In einer class-map bedeutet deny nur »gehört nicht zu dieser Klasse«. Verworfen wird erst durch eine Aktion wie `drop` oder `police … exceed-action drop`.")
F("5.2.b", "Auf welchen Verkehr wirkt CoPP nicht?",
  ["Auf Transitverkehr, der in Hardware durch den Router geleitet wird", "Auf SSH zum Router", "Auf OSPF-Hellos", "Auf ICMP an die Router-Adresse"], [0],
  "CoPP schützt die CPU. Weitergeleiteter Verkehr berührt die Control Plane nicht und wird mit Interface-ACLs oder QoS behandelt.")
F("5.2.b", "Woran erkennst du, ob eine CoPP-Klasse Pakete verwirft?",
  ["`show policy-map control-plane` zeigt je Klasse conformed und exceeded", "`show ip interface`", "`show processes cpu`", "`show access-lists` zeigt die Drops"], [0],
  "Die exceeded-Zähler zeigen, wie viel die Policer verworfen haben. Die ACL-Zähler zeigen nur Treffer, keine Drops.")

# ============================================================ 5.3 REST-API-Sicherheit
F("5.3", "Wie authentisiert sich ein Skript an der Catalyst Center Intent API?",
  ["POST mit Basic Auth an /dna/system/api/v1/auth/token, danach das Token im Header X-Auth-Token", "Benutzer und Passwort als Query-Parameter in jeder Anfrage",
   "Über SSH-Schlüssel", "Gar nicht, die API ist im Management-Netz offen"], [0],
  "Die Zugangsdaten gehen einmal über HTTPS, danach nur noch das zeitlich begrenzte Token. Zugangsdaten in URLs landen in Logs und im Browser-Verlauf.")
F("5.3", "Warum muss HTTP Basic Authentication immer über HTTPS laufen?",
  ["Basic Auth kodiert Benutzer und Passwort nur mit Base64, das ist keine Verschlüsselung", "Basic Auth funktioniert technisch nur mit TLS",
   "HTTPS ersetzt die Anmeldung", "Base64 ist zu langsam für HTTP"], [0],
  "Base64 lässt sich von jedem sofort dekodieren. Erst TLS schützt den Authorization-Header auf dem Weg.")
F("5.3", "Was ist der Sicherheitsvorteil von OAuth 2.0 gegenüber der Weitergabe von Benutzername und Passwort an eine Anwendung?",
  ["Die Anwendung sieht das Passwort nie und bekommt nur ein begrenztes, widerrufbares Token mit festgelegten Rechten (Scopes)",
   "OAuth verschlüsselt die Daten zusätzlich zu TLS", "OAuth braucht keinen Autorisierungsserver", "Tokens laufen nie ab"], [0],
  "Der Benutzer meldet sich beim Autorisierungsserver an. Die Anwendung erhält ein Access Token mit begrenzter Laufzeit und begrenzten Rechten, oft dazu ein Refresh Token.")
F("5.3", "Wo gehört ein API-Schlüssel für ein Automatisierungsskript hin?",
  ["In eine Umgebungsvariable oder einen Secret-Speicher (Vault), nicht in den Quellcode", "In den Quellcode, damit das Skript ohne Vorbereitung läuft",
   "In die README im Git-Repository", "In einen Kommentar im Skript"], [0],
  "Was einmal in Git steht, bleibt in der Historie. Schlüssel gehören in Umgebungsvariablen, Vaults oder CI-Secrets und sollten regelmäßig erneuert werden.")
F("5.3", "Eine API antwortet mit 401, eine andere mit 403. Was bedeuten die Codes?",
  ["401: nicht oder falsch authentisiert; 403: authentisiert, aber nicht berechtigt", "401: nicht berechtigt; 403: Token abgelaufen",
   "Beide bedeuten: Ressource nicht gefunden", "401: Serverfehler; 403: zu viele Anfragen"], [0],
  "Bei 401 hilft eine (neue) Anmeldung, bei 403 nur mehr Rechte. 404 heißt nicht gefunden, 429 zu viele Anfragen.")

# ============================================================ 5.4.a Threat Defense
F("5.4.a", "Wie erkennt Cisco Secure Network Analytics (früher Stealthwatch) Angriffe im internen Netz?",
  ["Es wertet NetFlow-Daten aus und meldet Abweichungen vom normalen Verhalten", "Es entschlüsselt jeden TLS-Verkehr",
   "Es scannt Dateien auf den Endgeräten", "Es filtert DNS-Anfragen"], [0],
  "Die Flow-Telemetrie der Switches und Router zeigt, wer mit wem wie viel spricht. Ungewöhnliche Muster wie Datenabfluss oder Scans fallen so auf, auch ohne Inhalte zu sehen.")
F("5.4.a", "Was leistet Encrypted Traffic Analytics (ETA)?",
  ["Es erkennt Schadsoftware in verschlüsseltem Verkehr anhand von Metadaten wie Paketlängen und -abständen, ohne zu entschlüsseln",
   "Es entschlüsselt TLS mit einem Zertifikat auf dem Switch", "Es verschlüsselt unverschlüsselten Verkehr", "Es blockiert jeden TLS-Verkehr ohne gültiges Zertifikat"], [0],
  "ETA wertet das erste Datenpaket (Initial Data Packet) sowie die Folge von Paketlängen und -abständen (SPLT) aus und exportiert sie per NetFlow an Secure Network Analytics.")
F("5.4.a", "Welche Rolle hat Cisco Talos?",
  ["Es ist Ciscos Bedrohungsforschung und liefert Signaturen und Reputationsdaten an die Sicherheitsprodukte", "Es ist eine Firewall-Hardware",
   "Es ist ein NAC-Server", "Es ist ein VPN-Client"], [0],
  "Talos sammelt weltweit Bedrohungsdaten. IPS-Signaturen, URL- und Datei-Reputation in Firewalls, Umbrella und E-Mail-Security stammen von dort.")

# ============================================================ 5.4.c Next-Generation Firewall
F("5.4.c", "Eine Zone-Based Firewall hat Gi0/0 in Zone INSIDE, Gi0/2 in keiner Zone. Was passiert mit Verkehr von Gi0/2 nach Gi0/0?",
  ["Er wird verworfen", "Er wird erlaubt", "Er wird inspiziert", "Er wird nur in eine Richtung erlaubt"], [0],
  "Sobald ein Interface Mitglied einer Zone ist, darf es nicht mehr mit zonenlosen Interfaces sprechen. Innerhalb derselben Zone ist Verkehr standardmäßig erlaubt, zwischen Zonen nur mit Zone-Pair und Policy.")
F("5.4.c", "Womit verwaltet man mehrere Cisco Secure Firewall Threat Defense (FTD) zentral?",
  ["Secure Firewall Management Center (FMC)", "Catalyst Center", "SD-WAN Manager", "ISE"], [0],
  "FMC verwaltet Policies, IPS-Regeln und Ereignisse vieler FTDs. Für einzelne Geräte gibt es den lokalen Device Manager (FDM) oder die Cloud-Variante (CDO).")
F("5.4.c", "Was kennzeichnet eine Firewall im Transparent Mode?",
  ["Sie arbeitet als Layer-2-Bridge zwischen zwei Segmenten desselben Subnetzes und routet nicht", "Sie hat keine Regeln",
   "Sie ist nur von außen sichtbar", "Sie leitet nur IPv6 weiter"], [0],
  "Eine transparente Firewall lässt sich in ein bestehendes Netz einfügen, ohne die Adressierung zu ändern. Sie prüft trotzdem Verbindungen und Policies.")

# ============================================================ 5.4.d TrustSec und MACsec
F("5.4.d", "Ein älterer Access-Switch kann SGTs nicht in Hardware in die Frames schreiben. Wie gelangen die Zuordnungen von IP zu SGT trotzdem zum Durchsetzungspunkt?",
  ["Per SXP (SGT Exchange Protocol) über eine TCP-Verbindung", "Per CDP", "Gar nicht, TrustSec braucht Inline-Tagging überall", "Per DHCP-Option"], [0],
  "Inline-Tagging trägt das SGT im Cisco Meta Data Header. Wo das nicht geht, meldet SXP die Bindungen IP→SGT an ein Gerät, das sie durchsetzen kann.")
F("5.4.d", "Welches Protokoll handelt bei MACsec die Schlüssel aus?",
  ["MKA (MACsec Key Agreement, IEEE 802.1X-2010)", "IKEv2", "TLS", "RADIUS-Accounting"], [0],
  "MACsec ist IEEE 802.1AE für die Verschlüsselung, MKA verteilt die Schlüssel. IKEv2 gehört zu IPsec.")
F("5.4.d", "Zwei Switches sollen ihren Uplink ohne ISE mit MACsec verschlüsseln. Woher kommt der Schlüssel?",
  ["Aus einer Keychain mit statischem CAK (pre-shared key) für MKA", "Aus dem DHCP-Server", "Aus dem SSH-Schlüssel der Switches", "MACsec braucht immer ISE"], [0],
  "Switch-zu-Switch-MACsec läuft oft mit PSK: Auf beiden Seiten steht dieselbe Keychain mit Connectivity Association Key. Zum Endgerät (Downlink) kommen die Schlüssel meist aus der 802.1X-Anmeldung.")

# ============================================================ 6.2 JSON
F("6.2", "Welche JSON-Darstellung entspricht dem Python-Dictionary {'enabled': True, 'mtu': None}?",
  ['{"enabled": true, "mtu": null}', "{'enabled': True, 'mtu': None}", '{"enabled": "true", "mtu": ""}', '{enabled: true, mtu: null}'], [0],
  "JSON schreibt Schlüssel in doppelten Anführungszeichen, Wahrheitswerte klein (true, false) und None als null. Einfache Anführungszeichen und Schlüssel ohne Anführungszeichen sind ungültig.")
F("6.2", "Was liefert json.dumps() in Python?",
  ["Einen String mit JSON-Text", "Ein Dictionary", "Eine Datei", "Ein Bytes-Objekt, das erst dekodiert werden muss"], [0],
  "dumps (dump string) macht aus Python-Objekten einen JSON-String, loads (load string) liest einen String zurück. dump und load arbeiten mit Dateien.")
F("6.2", "Welcher JSON-Text beschreibt korrekt eine Liste mit zwei VLANs?",
  ['{"vlans": [{"id": 10, "name": "DATA"}, {"id": 20, "name": "VOICE"}]}',
   '{"vlans": [{"id": 10, "name": "DATA"}, {"id": 20, "name": "VOICE"},]}',
   '{"vlans": {"id": 10, "name": "DATA"}, {"id": 20, "name": "VOICE"}}',
   '["vlans": {"id": 10}, {"id": 20}]'], [0],
  "Eine Liste steht in eckigen Klammern, ihre Elemente sind hier Objekte. JSON erlaubt kein Komma nach dem letzten Element, und ein Objekt kann keine Werte ohne Schlüssel enthalten.")

# ============================================================ 6.3 YANG
F("6.3", "Welche Art von YANG-Modell wird von Netzbetreibern herstellerübergreifend entwickelt?",
  ["OpenConfig", "Cisco Native (Cisco-IOS-XE-native)", "IETF-RFC-Modelle allein", "SNMP-MIBs"], [0],
  "OpenConfig ist eine Initiative großer Betreiber für einheitliche Modelle. IETF-Modelle sind ebenfalls offen, aber eher Grundgerüste. Native Modelle bilden die volle Funktionalität eines Herstellers ab.")
F("6.3", "Welches Element legt im gezeigten Modell fest, wie ein Listeneintrag eindeutig identifiziert wird?",
  ["`key \"name\"`", "`container interfaces`", "`leaf enabled`", "`default true`"], [0],
  "Eine YANG-list braucht für Konfigurationsdaten einen key. In RESTCONF taucht er in der URL auf, etwa …/interface=GigabitEthernet1.",
  x="""
container interfaces {
  list interface {
    key "name";
    leaf name    { type string; }
    leaf enabled { type boolean; default true; }
    leaf mtu     { type uint16; }
  }
}
""")
F("6.3", "Was bedeuten rw und ro in der Baumansicht von pyang (`pyang -f tree`)?",
  ["rw: Konfigurationsdaten; ro: Zustands- oder Betriebsdaten, nur lesbar", "rw: nur root darf schreiben; ro: jeder darf lesen",
   "rw: Pflichtfeld; ro: optional", "rw: Liste; ro: Container"], [0],
  "Knoten mit config true erscheinen als rw, mit config false (etwa Zähler oder Status) als ro. Pflichtfelder markiert der Baum anders, optionale Knoten mit einem Fragezeichen.")
F("6.3", "Wie lautet die RESTCONF-URL für das Interface GigabitEthernet1 im Modell ietf-interfaces?",
  ["/restconf/data/ietf-interfaces:interfaces/interface=GigabitEthernet1", "/restconf/ietf-interfaces/GigabitEthernet1",
   "/api/v1/interfaces?name=GigabitEthernet1", "/restconf/data/interfaces:ietf-interfaces/GigabitEthernet1"], [0],
  "Der Pfad beginnt mit /restconf/data, dann Modul:Top-Knoten, dann die Liste mit =Key. Slashes im Schlüssel (etwa 0/1) werden URL-kodiert (%2F).")

# ============================================================ 6.4 Controller-APIs
F("6.4", "Welche Anfrage liefert in Catalyst Center die Liste der verwalteten Geräte?",
  ["GET /dna/intent/api/v1/network-device", "POST /dna/intent/api/v1/network-device", "GET /restconf/data/devices", "GET /api/v1/devices?all"], [0],
  "Die Intent API ist REST: GET liest. POST auf diesen Pfad würde ein Gerät hinzufügen. Jede Anfrage braucht das Token im Header X-Auth-Token.")
F("6.4", "Ein POST an Catalyst Center liefert nur eine taskId zurück. Was bedeutet das?",
  ["Der Vorgang läuft asynchron; den Status fragt man unter /dna/intent/api/v1/task/{taskId} ab", "Der Vorgang ist fehlgeschlagen",
   "Die taskId ist das neue Token", "Der Vorgang muss mit PUT bestätigt werden"], [0],
  "Langlaufende Aufgaben wie Gerätesync oder Konfiguration geben sofort eine Task zurück. Das Skript fragt den Task ab, bis isError oder ein Ergebnis gesetzt ist.")
F("6.4", "Wie authentisiert sich ein Skript an der Cisco Catalyst SD-WAN Manager API (vManage)?",
  ["POST an j_security_check liefert ein Session-Cookie (JSESSIONID); für ändernde Anfragen kommt ein X-XSRF-TOKEN hinzu",
   "Mit einem API-Schlüssel im Pfad", "Mit SNMP-Community", "Gar nicht, sie ist nur lesbar"], [0],
  "Die Session läuft über das Cookie. Das XSRF-Token holt man unter /dataservice/client/token und sendet es bei POST, PUT und DELETE mit.")

# ============================================================ 6.6 / 6.7 ausreichend abgedeckt
