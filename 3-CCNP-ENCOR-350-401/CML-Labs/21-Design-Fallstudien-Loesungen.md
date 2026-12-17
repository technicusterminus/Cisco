# Lösungen – Lab 21 – Design-Fallstudien

**Spoiler.** Öffne diese Datei erst, wenn du den Fall schriftlich bearbeitet hast. Die Aufgaben stehen in [`21-Design-Fallstudien.md`](21-Design-Fallstudien.md).

## Fall 1: Campus mit sechs Gebäuden: 2-Tier oder 3-Tier?

1. **2,4 : 1, also sehr komfortabel.** 48 × 1 Gbit/s ergeben 48 Gbit/s Nutzerbandbreite, die Uplinks liefern 2 × 10 = 20 Gbit/s. Üblich sind am Access bis etwa 20 : 1, weil nie alle Nutzer gleichzeitig Volllast senden.
2. **160 Gbit/s zur Distribution, für 4 : 1 reichen 40 Gbit/s zum Core.** 8 Switches × 20 Gbit/s = 160 Gbit/s, geteilt durch 4 ergibt 40 Gbit/s. Praktisch nimmst du zwei 40-Gbit/s-Uplinks, damit ein Ausfall nicht sofort überlastet. Das ergibt 80 Gbit/s und damit 2 : 1.
3. **3-Tier.** Sechs Gebäude brauchen je ein Distribution-Paar, und ein eigener Core verbindet sie, ohne dass jede Distribution mit jeder verkabelt werden muss. Fehler bleiben im Gebäude, und ein siebtes Gebäude hängst du einfach an den Core. Collapsed Core lohnt sich bei wenigen Gebäuden auf engem Raum.
4. **Kleine Layer-2-Domänen, Redundanz auf Gerät und Pfad, modulare Bausteine.** Routed Access oder Layer 2 höchstens pro Gebäude begrenzt die Failure Domain. Doppelte Geräte und Links verhindern Single Points of Failure. Klare Schnittstellen zwischen Access, Distribution und Core machen Erweiterungen planbar.

## Fall 2: Verfügbarkeit rechnen und Ausfalldomänen erkennen

1. **99,80 %, also rund 17,5 Stunden Ausfall im Jahr.** In Reihe multiplizierst du: 0,999 × 0,999 = 0,998001. Die Ausfallzeit ist 0,1999 % von 525 600 Minuten, das sind etwa 1050 Minuten.
2. **Rund 99,9998 %, etwa eine Minute Ausfall im Jahr.** Je Stufe parallel: 1 − 0,001² = 0,999999. Beide Stufen in Reihe: 0,999999² ≈ 0,999998. Gefordert waren 99,99 % (52,6 min/Jahr), das ist deutlich übertroffen.
3. **Gerät: FHRP, StackWise/VSS, SSO/NSF. Link: EtherChannel, ECMP. Standort: zweiter Standort, getrennte Provider.** Jede Technik deckt nur ihre Fehlerart ab, deshalb brauchst du alle drei Ebenen.
4. **Überall, wo sich die doppelten Geräte etwas teilen.** Typisch sind dieselbe Stromversorgung, derselbe Kabelkanal oder dieselbe Glasfaserstrecke, ein Software-Fehler, der beide identischen Geräte trifft, und ein gemeinsamer Controller.

## Fall 3: Branch mit zwei Internetleitungen: DMVPN oder SD-WAN?

1. **Validator = Orchestration, Manager = Management, Controller = Control Plane, WAN Edge = Data Plane.** Der Validator (früher vBond) übernimmt Erstkontakt und Authentifizierung. Der Manager (vManage) verwaltet Konfiguration, Monitoring und Policies. Der Controller (vSmart) verteilt per OMP Routen und Policies. Die WAN Edges (cEdge/vEdge) leiten die Daten weiter.
2. **BFD misst jeden Tunnel, Application-Aware Routing wechselt bei verletztem SLA.** Die Edges messen über BFD Verlust, Latenz und Jitter. Eine App-Route-Policy legt SLA-Klassen fest, etwa 1 % Verlust und 150 ms für Sprache. Wird die Grenze überschritten, wählt die Edge den anderen Pfad. OMP transportiert Routen, TLOCs und Policies zwischen Edges und Controller. Ein TLOC ist der Endpunkt eines Tunnels: Adresse, Farbe und Encapsulation.
3. **Transportunabhängig, zentral gesteuert, Zero-Touch.** Du mischst MPLS, Internet und LTE frei, änderst Richtlinien an einer Stelle für alle 120 Filialen und bringst neue Filialen ohne Vor-Ort-Konfiguration ans Netz. Dazu kommen die Pfadwahl nach Anwendung und Segmentierung per VPN.

## Fall 4: Wann passt SD-WAN nicht?

1. **A nein, B nein, C ja.** A hat nur einen Anschluss, es gibt also keinen Pfad zur Auswahl. B hat keinen Transport und muss isoliert bleiben. C profitiert von Skalierung, wechselnden Providern und direktem Cloud-Zugriff.
2. **Kosten, Komplexität und die Abhängigkeit vom Controller.** Lizenzen und Betrieb kosten Geld. Policy-Design und Fehlersuche werden schwieriger, weil Overlay und Underlay zusammenspielen. Fällt der Controller aus, laufen bestehende Tunnel weiter, aber Änderungen sind nicht möglich. Außerdem unterscheidet sich der Funktionsumfang je Plattform.

## Fall 5: SD-Access: Komponenten und Verantwortlichkeiten

1. **Catalyst Center plant und automatisiert, ISE entscheidet über Zugang, die Fabric-Rollen transportieren.** Catalyst Center deckt Design, Policy, Automation und Assurance ab. ISE authentifiziert und vergibt die SGT. Der Control Plane Node ist LISP-Map-Server und -Resolver, also die Datenbank, wo welcher Host steht. Der Border Node verbindet die Fabric mit der Außenwelt. Der Edge Node schließt Endgeräte an, ist Anycast-Gateway und kapselt in VXLAN. Der Intermediate Node routet nur im Underlay.
2. **Control Plane LISP, Data Plane VXLAN, Policy Plane SGT/TrustSec. Das Anycast-Gateway liegt auf jedem Edge.** Der VXLAN-Header trägt neben der VNI auch die SGT. Durchgesetzt wird per SGACL. Weil jedes Edge dieselbe Gateway-IP und -MAC hat, behält ein Endgerät sein Gateway, egal wo es steckt.
3. **Authentifizieren, VN und SGT zuweisen, beim Control Plane registrieren.** Der Edge fragt ISE, bekommt VN/VLAN und SGT und meldet die EID (MAC/IP) des Geräts beim Control Plane Node an. Will ein anderer Edge das Gerät erreichen, fragt er per Map-Request nach dem RLOC und kapselt den Verkehr per VXLAN dorthin.

## Fall 6: Fabric oder klassischer Campus?

1. **Dafür: Policy folgt dem Gerät, Segmentierung per VN, Automatisierung. Dagegen: Voraussetzungen, Migration, Komplexität.** Die SGT wandert mit dem umziehenden Gerät, die Regeln gelten überall gleich, und Catalyst Center entlastet das kleine Team. Dagegen sprechen Lizenz- und Hardwarevoraussetzungen, Migrationsaufwand mit neuen Skills, schwierigere Fehlersuche im Overlay und die Abhängigkeit von Catalyst Center und ISE.
2. **Klassischer Campus mit TrustSec/ISE oder ein EVPN-VXLAN-Campus.** Die erste Variante bringt die SGT-Segmentierung ohne Fabric. Die zweite ist ein offener Fabric-Ansatz ohne Catalyst Center.

## Fall 7: Hypervisor-Typen und Virtual Switching

1. **Typ 1: ESXi, Hyper-V, KVM. Typ 2: VirtualBox, VMware Workstation.** Typ 1 läuft direkt auf der Hardware, Typ 2 als Programm auf einem Betriebssystem. KVM ordnet man meist Typ 1 zu, weil es Teil des Linux-Kernels ist.
2. **Ein Layer-2-Switch in Software, ohne STP. Die Uplinks sind Trunks, die physischen Ports Edge-Ports.** Portgruppen tragen die VLAN-IDs. Der Standard-vSwitch nimmt nicht an STP teil und leitet keine BPDUs weiter, er bildet aber auch keine Schleife. Deshalb betreibst du die Switch-Ports als Trunk mit PortFast und BPDU Guard.
3. **Ein statischer EtherChannel (`mode on`) auf dem physischen Switch.** Der Standard-vSwitch spricht kein LACP. Fehlt der Channel, sieht der Switch dieselbe MAC auf mehreren Ports und meldet MAC-Flapping.
4. **Wegen Durchsatz und gleichmäßiger Latenz.** Paravirtualisierte vNICs sparen Hypervisor-CPU und schaffen mehr als emulierte Karten wie E1000. Paketverarbeitung leidet unter Overcommitment, weil die VM auf CPU-Zeit warten muss. Reservierungen verhindern Latenz und Jitter.

## Fall 8: Virtuelle Maschinen: Ressourcen und Netzanbindung

1. **vCPU, RAM, vNIC, virtuelle Disk und Konfigurationsdatei. Ein Snapshot ist kein Backup.** Ein Snapshot hält nur den Zustand zu einem Zeitpunkt fest und hängt an der Basis-Disk. Geht die verloren, ist auch der Snapshot wertlos.
2. **Wenn Durchsatz und Latenz wichtiger sind als Flexibilität.** SR-IOV und Passthrough umgehen den vSwitch. Dafür verlierst du Live-Migration (vMotion) und die vSwitch-Funktionen wie Port Mirroring oder Policies.
3. **VM → vNIC → vSwitch/Portgruppe (VLAN-Tag) → Uplink-pNIC → Trunk zum Access-Switch.** Das VLAN-Tag setzt die Portgruppe, die VM selbst sendet ungetaggt.

## Fall 9: Catalyst Center: Automation und Assurance

1. **Design, Provision, Policy, Assurance und Platform.** Design legt Hierarchie und Einstellungen fest. Provision deckt PnP, Templates und Image-Management (SWIM) ab. Policy steuert Segmentierung, Assurance zeigt den Zustand, Platform öffnet die APIs.
2. **Health Score bewertet, Path Trace verfolgt, Issues melden. Die KI findet Muster und Ursachen.** Der Health Score fasst die Gesundheit je Gerät, Client oder Anwendung zusammen. Path Trace zeigt Hop für Hop den Weg zwischen zwei Endpunkten mit Routing und ACLs. Issues sind erkannte Probleme mit Empfehlung. AI Network Analytics lernt das Normalverhalten und korreliert Abweichungen, die Machine Reasoning Engine leitet logische Ursachenketten ab.
3. **Token holen, dann die Intent API aufrufen, Ereignisse per Webhook empfangen.** Den Token bekommst du per POST auf `/dna/system/api/v1/auth/token`. Jeder weitere Aufruf trägt ihn im Header `X-Auth-Token`. Webhooks melden Ereignisse an externe Systeme. Die Drills in Lab 20 üben das an einer Mock-API.

## Fall 10: Cloud oder On-Premises? Entwurf einer hybriden Anbindung

1. **Latenz, Compliance, Kosten, Skalierung und Betriebsmodell.** Dazu gehören Datenschutz, die Frage Capex oder Opex, Elastizität, vorhandene Skills und Abhängigkeiten zwischen den Anwendungen.
2. **IPsec-VPN über Internet, dedizierte Leitung oder SD-WAN mit Cloud-Onramp.** Das VPN ist günstig, aber in der Qualität schwankend. Die dedizierte Leitung ist planbar und teurer. Cloud-Onramp lässt die Filialen direkt und mit Pfadwahl in die Cloud.
