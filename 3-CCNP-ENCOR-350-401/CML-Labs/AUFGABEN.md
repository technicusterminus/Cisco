# ENCOR – Aufgaben ohne Befehlsliste

Für Ziel 5.2.a gibt es die [ACL-Werkstatt mit Dienstmatrix und Transferauftrag](10-ACL-CoPP/ACL-Werkstatt/README.md).

Die [Zusatzaufgaben zur Routing Assurance](Routing-Assurance/README.md) verbinden OSPF-Pfadwechsel, eBGP und aktives Dienstmonitoring in drei CML-Startständen.

Wähle die Bau- oder Reparaturvariante nach Lernstufe. Die Angaben sind Trainingszeiten ab betriebsbereiter Topologie. Prüfkriterien gelten unabhängig vom Lösungsweg. Hinweise, konkrete Nachweise und Lösungspfade stehen in [NACHWEISE.md](NACHWEISE.md).

## Lab 01 — OSPFv2 über einen ABR

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `ping 10.0.12.2` den direkt angeschlossenen R2 prüfen. Erst wenn Antworten eintreffen, mit OSPF beginnen.

**Stufe:** Geführt · **Zeitbox:** 50 Minuten

**Blueprint:** 3.2.b; Vergleich für 3.2.a.

**Voraussetzung:** IPv4-Subnetze, OSPF-Nachbarzustände

**Start:** IPv4-Adressen, Loopbacks und die externen Testnetze sind vorgegeben.

**Auftrag:** Verbinde die Backbone-Seite R1/R2 mit dem LAN auf der anderen Seite von R2. Fasse die dafür vorgesehenen Netze zusammen und begründe, welche Interfaces passiv sein dürfen.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** R2 verbindet beide Areas. Auf dem Broadcast-LAN erklärst du eine FULL- und gegebenenfalls eine 2-WAY-Beziehung. Auf der Backbone-Seite ist das aggregierte statt jedes Detailpräfix sichtbar.

**Gegenprobe:** Kontrolliere, dass die vom Aggregat nicht erfassten Netze nicht versehentlich verschwinden.

**Wiederholung oder Transfer:** 28 und 34, anschließend 23

## Lab 02 — EIGRP und OSPFv3 getrennt nachweisen

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `ping ipv6 2001:db8:12::2` den direkten Nachbarn R2 prüfen. Für den ersten IPv6-Durchgang zu Teil A, Schritt 7 gehen. Der separate ABR-Versuch folgt danach.

**Stufe:** Geführt · **Zeitbox:** 65 Minuten

**Blueprint:** 3.2.a, 3.2.b.

**Voraussetzung:** 01, IPv6-Link-Local und Loopbacks

**Start:** IPv4 und IPv6 sind auf den Transitinterfaces und Loopbacks adressiert.

**Auftrag:** Richte in Teil A, Schritt 7 OSPFv3 für die IPv6-Erreichbarkeit der Loopbacks in Area 0 ein. Prüfe in den Schritten 7 und 8 die drei Nachbarschaftspaare und einen IPv6-Ping von Loopback zu Loopback. Importiere dann ospfv3-abr.yaml als eigenes Lab. Dort sind beide Areas bereits vorbereitet. Vergleiche die Pfade von EIGRP und OSPFv3 erst im optionalen IPv4-Durchgang nach Teil A, Schritten 1–6.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Im separaten ABR-Startstand belegen LSDB, RIB und Pings auf R1 zunächst drei Einzelpräfixe, dann Aggregat plus Kontrollziel und schließlich nur das Kontrollziel. EIGRP und OSPFv3 sind getrennt zu beobachten.

**Gegenprobe:** Kontrolliere, dass ein IPv4-Routingproblem keinen OSPFv3-Ausfall vortäuscht.

**Wiederholung oder Transfer:** 34 für Filterprinzipien, 30 zum Routingvergleich

[OSPFv3-ABR: Startdatei und Ablauf](02-EIGRP-OSPFv3/OSPFv3-ABR.md) · [Musterabnahme](02-EIGRP-OSPFv3/solutions/OSPFv3-ABR.md)

## Lab 03 — Direktes eBGP und Pfadwahl

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Prüfe vor dem BGP-Peering die vier Direktverbindungen: auf R1 mit `ping 10.12.0.2` und `ping 10.13.0.2`, auf R4 mit `ping 10.24.0.1` und `ping 10.34.0.1`. Wiederhole den Ping nach der ersten ARP-Auflösung. Bleibt ein Nachbar unerreichbar, vergleiche auf beiden Enden `show ip interface brief`, `show ip arp` und die CML-Verkabelung mit der Linktabelle. Für den Best-Path-Vergleich müssen beide Providerpfade funktionieren.

**Stufe:** Selbstständig · **Zeitbox:** 55 Minuten

**Blueprint:** 3.2.c.

**Voraussetzung:** IPv4-Next-Hop, /30-Links, BGP-Attribute

**Start:** Vier Router mit direkten Transportlinks und vorgegebenen AS-Rollen. Auf dem geprüften Controller funktionierten alle vier Direktlinks mit der IOL-XE-Variante. Im Ordner 03 liegen dafür `topology-iol.yaml` zum Aufbau und `topology-repair-iol.yaml` für die Tickets.

**Auftrag:** Stelle die direkten Nachbarschaften her und erreiche die Zielnetze über beide Anbieter. Setze eine nachvollziehbare Primärpräferenz und belege den Wechsel beim Ausfall.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Alle vorgesehenen Sessions sind Established, das Zielpräfix ist über zwei BGP-Pfade sichtbar und der Best Path entspricht der Präferenz.

**Gegenprobe:** Halte beide Peerings aktiv. Kehre die Präferenz vorübergehend um. Vergleiche für dasselbe Präfix beide Kandidaten, Best-Markierung und installierten Next Hop. Stelle die Präferenz wieder her und prüfe danach den Ausfall des Primärpfades. Kontrolliere separat die angekündigten Präfixe.

**Wiederholung oder Transfer:** 24 und 30

## Lab 04 — PBR mit aktivem Erreichbarkeitsnachweis

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Von H1 mit `ping 192.168.1.1` das Gateway prüfen. Halte Quellhost und Ziel fest, bevor du verschiedene Pfade vergleichst.

**Stufe:** Selbstständig · **Zeitbox:** 45 Minuten

**Blueprint:** 3.2.d, 4.4.

**Voraussetzung:** 29, statische Routen, ACL-Matches

**Start:** Das Unicast-Netz nutzt einen Standardpfad. Für die Messung stehen Testziele im Providernetz zur Verfügung.

**Auftrag:** Leite nur den vorgesehenen Client über den Ersatzanbieter, solange der dortige Pfad erreichbar ist. Binde die Auswahl an einen aktiven Test und reproduziere einen Fehler hinter dem ersten Hop.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Der Kontrollclient behält seinen Pfad. Der Policy-Client wechselt beim simulierten Fehler und kehrt nach Wiederherstellung zurück.

**Gegenprobe:** Die Messung muss dem vorgesehenen Provider zugeordnet bleiben, auch wenn Nutzverkehr schon umgeschaltet hat.

**Wiederholung oder Transfer:** 35 und 24

## Lab 05 — VLAN, Trunk und Bündel am Symptom unterscheiden

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf SW1 mit `show interfaces status` Gi0/0 zum SW2 suchen. Der Port muss nach dem Boot connected melden. Trunk und Bündel richtest du anschließend ein.

**Stufe:** Geführt · **Zeitbox:** 60 Minuten

**Blueprint:** 3.1.a, 3.1.b.

**Voraussetzung:** VLAN-Tags, Access-Port, LACP-Grundlagen

**Start:** Hosts und Links sind vorhanden. VLAN-Zuordnung und Trunk-Pfade sind Arbeitsgegenstand.

**Auftrag:** Baue die logischen Verbindungen und einen funktionierenden VLAN-Pfad zum Gateway. Arbeite anschließend mindestens zwei Tickets mit unterschiedlichen Fehlerschichten ab.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Die erwarteten VLANs werden über den logischen Kanal transportiert, und die Pfade innerhalb und zwischen VLANs sind erklärt.

**Gegenprobe:** Ein fehlender Member darf den intakten logischen Pfad im vorgesehenen Bündel nicht unbemerkt verfälschen.

**Wiederholung oder Transfer:** 06 und 23

## Lab 06 — STP-Entscheidungen und Schutzfunktionen

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte SW1 bis SW4 und die Hosts; SW5 bleibt bis zum Schutztest aus. Prüfe auf SW3 mit `show vlan brief`, dass Gi1/0 in VLAN 10 liegt. Sende dann von H1 einen Ping zu H2 gemäß Adresstabelle.

**Stufe:** Geführt · **Zeitbox:** 60 Minuten

**Blueprint:** 3.1.c.

**Voraussetzung:** 05, Bridge-ID, redundante Layer-2-Pfade

**Start:** VLANs und Trunks zwischen SW1–SW4 sind vorbereitet. SW5 bleibt bis zum Schutztest abgeschaltet.

**Auftrag:** Wähle beabsichtigte Roots für die VLANs, ordne die VLANs anschließend MST-Instanzen zu und prüfe zwei Schutzfunktionen mit getrennten Testfällen.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Für jede Instanz kannst du Root und Weiterleitungspfad begründen. Ein unerwünschter BPDU-Test sperrt nur den vorgesehenen Anschluss.

**Gegenprobe:** Die legitime Weiterleitung der Hosts bleibt beim Schutztest erhalten.

**Wiederholung oder Transfer:** 31 und 23

## Lab 07 — Gateway-Failover beobachten

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `show ip interface brief` die physische Verbindung zum LAN und den Link zu R2 identifizieren. Der Peer 10.0.12.2 soll antworten. Die virtuelle Gateway-Adresse ist Teil der Aufgabe.

**Stufe:** Geführt · **Zeitbox:** 55 Minuten

**Blueprint:** 3.3.c; FHRP-Anteil von 1.1.b.

**Voraussetzung:** 05, IPv4-Default-Gateway, VLANs

**Start:** Redundantes Gateway-Paar und Upstream sind verkabelt. VLANs und Protokollparameter werden nach Aufgabe ergänzt.

**Auftrag:** Stelle für die vorgesehenen VLANs Gateway-Redundanz her. Löse einen Upstream-Ausfall aus und beobachte Übernahme und Rückkehr. HSRP und VRRP sind der Kern, GLBP ist Vertiefung.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Clients behalten dieselbe Gateway-Adresse. Die vorgesehene Instanz übernimmt und der Clientpfad funktioniert nach der Konvergenz.

**Gegenprobe:** Eine intakte Kontrollinstanz darf nicht denselben unnötigen Wechsel durchlaufen.

**Wiederholung oder Transfer:** 23

## Lab 08 — Zeit, Meldungen und Management interpretieren

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `ping 10.0.12.2` die Verbindung zu R2 prüfen. Lies anschließend mit `show clock` die Ausgangszeit ab und notiere sie für den späteren NTP-Vergleich.

**Stufe:** Geführt · **Zeitbox:** 45 Minuten

**Blueprint:** 3.3.a, 4.1.

**Voraussetzung:** IP-Erreichbarkeit, Stratum- und Severity-Grundlagen

**Start:** Statisches Routing und Management-Quelladressen sind dokumentiert.

**Auftrag:** Lies den Zeitpfad und diagnostiziere ein NTP- oder Logging-Symptom. Erkläre an der PTP-Ersatzübung, wann Domain und Profil die Synchronisation verhindern.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Du weist die tatsächlich ausgewählte NTP-Zeitquelle und eine kontrolliert erzeugte Meldung nach. Den PTP-Fall begründest du am Auszug.

**Gegenprobe:** Ein erreichbarer, aber nicht akzeptierter Zeitserver darf nicht als synchronisiert gelten.

**Wiederholung oder Transfer:** 33 und 23

## Lab 09 — NAT/PAT am Datenverkehr verifizieren

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf PC1 mit `ping 192.168.10.1` den Innenpfad bis R1 prüfen. Markiere auf der Skizze, an welchem Router später die Quelladresse wechseln soll.

**Stufe:** Selbstständig · **Zeitbox:** 45 Minuten

**Blueprint:** 3.3.b.

**Voraussetzung:** Private/öffentliche Adressen, ACL-Matches, Routing

**Start:** Innen-LAN, ISP und DMZ sind vorgegeben. Zwei Clients und ein veröffentlichter Dienst liefern getrennte Testfälle.

**Auftrag:** Erzeuge PAT für interne Clients und eine stabile Übersetzung für den vorgegebenen Server. Prüfe einen Fluss in jede zulässige Richtung.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Zwei Innenquellen werden unterscheidbar übersetzt. Der externe Zugriff auf das veröffentlichte Ziel erreicht genau den vorgesehenen Server.

**Gegenprobe:** Verkehr mit einer nicht vorgesehenen Quelle erhält keine Freigabe über die PAT-Regel.

**Wiederholung oder Transfer:** 23

## Lab 10 — Transit-ACL und CoPP getrennt belegen

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf PC1 mit `ping 172.16.0.10` den freien Pfad zum DMZ-Server prüfen. Nach der Antwort mit Teil A, Schritt 2 zum Managementzugang fortfahren.

**Stufe:** Selbstständig · **Zeitbox:** 55 Minuten

**Blueprint:** 5.2.a, 5.2.b.

**Voraussetzung:** IPv4-ACLs, Routerzugriff, Kontroll- und Datenebene

**Start:** Clients, R1 und ein Server liefern erlaubte und abzulehnende Ströme. Das Routing ist vorgegeben.

**Auftrag:** Setze die Verkehrsregeln an der vorgesehenen Schnittstelle um und schütze den gerätebezogenen Verkehr separat. Nutze normale Lab-Tests mit niedriger Last.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Erlaubter Transit erreicht den Dienst. Abgelehnter Verkehr trifft die erwartete Regel. Verkehr an den Router lässt sich der vorgesehenen CoPP-Klasse zuordnen.

**Gegenprobe:** Der Kontrolltest muss belegen, dass legitimer Transit von CoPP unbeeinflusst bleibt.

**Wiederholung oder Transfer:** 23 für ACLs

## Lab 11 — Zugriff und AAA-Fallback

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne die Konsole von R1 und pinge 10.0.12.2. Halte diese Konsole während der späteren Anmeldung von R2 aus offen.

**Stufe:** Selbstständig · **Zeitbox:** 45 Minuten

**Blueprint:** 5.1.a, 5.1.b (lokal und Fallback).

**Voraussetzung:** Console, VTY und SSH-Grundlagen

**Start:** Zwei Router, lokaler Testbenutzer und ein bewusst nicht erreichbarer AAA-Endpunkt als Szenario.

**Auftrag:** Stelle lokalen und abgesicherten Fernzugriff her. Belege mit zwei Benutzern unterschiedliche Berechtigungen und dokumentiere, wie der Gerätezugriff bei einem nicht erreichbaren AAA-Server reagiert.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Du belegst Zugangserfolg und effektive Autorisierung in getrennten Sitzungen. Die Konsole bleibt als Rückweg verfügbar.

**Gegenprobe:** Telnet soll nach Abschluss abgelehnt werden. Ein wirklicher Server-REJECT ist in diesem Lab nicht prüfbar.

**Wiederholung oder Transfer:** 23 für Zugang, Server-AAA bleibt Ausbau

## Lab 12 — Multicast vom Empfänger bis zur Quelle

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R2 mit `show ip ospf neighbor` drei FULL-Nachbarn suchen. Prüfe dann von SRC per Unicast die beiden Empfänger. Erst anschließend Gruppenbeitritte untersuchen.

**Stufe:** Geführt · **Zeitbox:** 55 Minuten

**Blueprint:** 3.3.d.

**Voraussetzung:** 01, Unicast-Erreichbarkeit und Routingtabelle

**Start:** Die OSPF-Unterlage und zwei Empfänger-LANs stehen bereit. Pinge zuerst die Empfänger per Unicast.

**Auftrag:** Führe einen Empfängerbeitritt und eine Quelle im PIM-SM-Netz zusammen. Stelle den Weg über den RP dar und erkläre, wo ein RPF-Fehler die Zustellung unterbricht.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Die beiden Empfänger liefern Multicast-Antworten. IGMP, PIM-Nachbarn, Gruppen- und Quellzustand passen zum vorgesehenen Baum.

**Gegenprobe:** Ohne Beitritt eines Empfängers darf dieser Zweig keinen Zustellnachweis liefern. Unicast bleibt als Kontrolltest verfügbar. Vergleiche RPF und Unicast-Rückweg getrennt. Prüfe Requests am REC1-Link und den unveränderten Empfang auf REC2.

**Wiederholung oder Transfer:** 32

## Lab 13 — VRF-Trennung mit überlappenden Netzen

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne CR1 und CB1 und vergleiche `show ip interface brief`. Beide Kunden verwenden 10.1.1.2. Ordne die getrennten Kabel am Providerrouter zu, bevor du Routingtabellen anlegst.

**Stufe:** Selbstständig · **Zeitbox:** 55 Minuten

**Blueprint:** 2.2.a.

**Voraussetzung:** IPv4-Routing und separate Routingtabellen

**Start:** Zwei Kunden haben dieselben Adressen. Die Zuordnung der Ports zu beiden Kunden steht in der Topologie.

**Auftrag:** Verbinde die Sites je Kunde über eine eigene VRF. Zeige anhand des gleichen Zielpräfixes, warum die Standorte trotzdem getrennt sind.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Beide Zielpfade sind in ihrer jeweiligen VRF erreichbar. Jeder Pfad nutzt die vorgesehene Kundenschnittstelle.

**Gegenprobe:** Eine globale Abfrage oder ein Test aus der falschen VRF darf die Trennung nicht als Erfolg melden.

**Wiederholung oder Transfer:** 24

## Lab 14 — GRE/IPsec vom Underlay bis zur SA

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf CE1 mit `ping 198.51.100.2` den ISP auf dem Transportweg erreichen. Zeichne diesen physischen Weg ein, bevor du den Tunnel ergänzt.

**Stufe:** Selbstständig · **Zeitbox:** 60 Minuten

**Blueprint:** 2.2.b.

**Voraussetzung:** IPv4-Next-Hop und Tunnelendpunkte

**Start:** Transport-Routing und Site-Loopbacks sind gesetzt. Die Overlay-Verbindung ist Arbeitsgegenstand.

**Auftrag:** Baue zwischen den Sites den vorgesehenen GRE/IPsec-Pfad und weise Routing über den Tunnel sowie verschlüsselten Verkehr nach. Vergleiche mit dem VTI-Ansatz als Vertiefung.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Das Zielnetz wird über den Tunnel geroutet. Beim kontrollierten Datenfluss steigen passende IPsec-Zähler an beiden Enden.

**Gegenprobe:** Ein erreichbarer öffentlicher Peer oder ein Tunnel mit Status up/up reicht nicht als Verschlüsselungsnachweis.

**Wiederholung oder Transfer:** 24

## Lab 15 — LISP-Mapping aus Verkehr erklären

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf xTR1 mit `ping 10.0.1.2` CORE im Transportnetz prüfen. Ordne anschließend im Plan Endgeräteadresse und Transportadresse verschiedenen Interfaces zu.

**Stufe:** Selbstständig · **Zeitbox:** 45 Minuten

**Blueprint:** 2.3.a.

**Voraussetzung:** IP-Underlay und Routingtabelle, LISP-Grundbegriffe

**Start:** Zwei Sites, ein Transitnetz und ein Mapping-Knoten. LISP-Unterstützung des geladenen IOSv-Images ist Voraussetzung.

**Auftrag:** Verfolge für den vorgesehenen Datenstrom den Übergang von EID zu RLOC. Erkläre Registrierung, Auflösung und was bei einem fehlenden Mapping sichtbar wird.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Dein Nachweis enthält EID, RLOC und den Eintrag auf dem zuständigen Mapping-/Tunnel-Knoten.

**Gegenprobe:** Der Underlay-Ping darf bei einem Mappingfehler weiterhin funktionieren.

**Wiederholung oder Transfer:** 21: SD-Access-Fallstudie

## Lab 16 — VLAN-zu-VNI-Mapping im VXLAN

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne LEAF1, prüfe mit `show ip ospf neighbors` die Nachbarschaft zu LEAF2. Erst bei FULL mit dem virtuellen Netz zwischen den Hosts beginnen.

**Stufe:** Selbstständig · **Zeitbox:** 55 Minuten

**Blueprint:** 2.3.b.

**Voraussetzung:** IPv4-Underlay, VLANs, NX-OS-Grundlagen

**Start:** Die VTEP-Loopbacks und das geroutete Underlay sind vorbereitet. Die Hosts liegen im selben IP-Subnetz an verschiedenen Leafs.

**Auftrag:** Stelle eine Layer-2-Verbindung über das VXLAN-Overlay her. Weise das richtige Mapping, die Peer-Beziehung und den tatsächlichen Datenverkehr nach.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Beide VTEPs erreichen einander, die vereinbarte VNI ist aktiv und der Datenstrom wird am anderen Leaf dem richtigen VLAN zugeordnet.

**Gegenprobe:** Underlay-Erreichbarkeit ohne Overlay darf nicht als Nachweis zählen.

**Wiederholung oder Transfer:** 21: Fabric-Fallstudie, 24: Underlay/Overlay-Diagnose

## Lab 17 — QoS-Konfiguration und Zähler interpretieren

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf H1 mit `ping 10.0.20.10` SRV erreichen. Verfolge den Echo Request über R1 vom LAN- zum WAN-Port. Diese beiden Links brauchst du für den Markierungsvergleich.

**Stufe:** Selbstständig · **Zeitbox:** 50 Minuten

**Blueprint:** 1.4.

**Voraussetzung:** DSCP, Layer-3-Pfade, Ein- und Ausgangssicht

**Start:** Drei Quellen erzeugen unterschiedliche Traffic-Klassen. Das Routing ist bereit. Feature-Umfang des IOSv-Images prüfen.

**Auftrag:** Ordne vorab die drei Testflüsse den Klassen zu. Stelle die vorgesehene Markierungs- und Servicepolitik her und vergleiche Vorhersage und Messung.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Klasse, Richtung, Zähler und DSCP passen je Testfluss zur Aufgabe. Du erklärst Policing, Shaping und Priorität anhand der jeweiligen Konfiguration.

**Gegenprobe:** Erzeuge je einen EF-markierten Testfluss von H1 und H3. Notiere vor und nach jeder einzelnen Paketserie den VOICE-Zähler auf R1. Vergleiche die Echo Requests derselben Quelle am LAN- und WAN-Link. Nur H3 soll auf Default wechseln. Trenne Policer- von Queue-Drops und dokumentiere die tatsächlich angebotene Last.

**Wiederholung oder Transfer:** 18 bei Messnachweisen, alternativ QoS-Exhibit

## Lab 18 — NetFlow messen und Spiegelung planen

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf H1 mit `ping 10.20.20.10` den Server erreichen. Finde R1–SRV im Canvas; dort beobachtest du später den Export.

**Stufe:** Selbstständig · **Zeitbox:** 50 Minuten

**Blueprint:** 4.2; 4.3 als Ersatzübung.

**Voraussetzung:** Transportports, VLAN-Trunks, Beobachtungspunkte

**Start:** H1 und H2 erreichen SRV über R1. Die IOSvL2-Switches übernehmen Switching; die Spiegelungsaufgaben sind eine Ersatzübung.

**Auftrag:** Richte auf R1 einen Flow-Monitor ein, der ICMP und TCP unterscheiden kann. Weise Cache und Export getrennt nach. Entwirf danach je eine lokale, Remote- und ERSPAN-Session für die Vorgaben im README.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Du zeigst getrennte Flow-Datensätze und beobachtest den Export am richtigen Link. Für Spiegelung legst du Quelltyp, Transport und Zieltyp je Verfahren dar.

**Gegenprobe:** Erlaubtes Weiterleiten allein erzeugt ohne Monitorbindung keinen Nachweis im Flow-Cache.

**Wiederholung oder Transfer:** 33 für methodische Diagnose

## Lab 19 — NETCONF und RESTCONF Ende zu Ende

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne die Ubuntu-Konsole API-CLIENT, melde dich mit `cisco/cisco` an und prüfe `ping -c 3 192.0.2.1`. Nach Antworten mit dem dokumentierten SSH-Bootstrap auf CSR1 fortfahren.

**Stufe:** Selbstständig · **Zeitbox:** 65 Minuten

**Blueprint:** 4.6, 6.5; YANG-Anwendung für 6.3.

**Voraussetzung:** SSH, HTTPS, 20 für JSON/YANG

**Start:** API-CLIENT 192.0.2.2 und CSR1 192.0.2.1 teilen ein isoliertes Netz. IPv4, lokaler Benutzer und AAA-Basis stehen bereit.

Warte auf cloud-init. Linux-Konsole: `cisco` / `cisco`. CSR1: `admin` / `Lab#2026!`. Prüfe, ob Gi1 und Gi2 betriebsbereit sind und CSR1 einen lokalen RSA-Schlüssel für SSH hat. Details stehen im Abschnitt Topologie des Lab-README. Der RESTCONF-Client auf API-CLIENT liegt unter `/opt/encor/restconf.py`.

**Auftrag:** Aktiviere beide Schnittstellen auf CSR1. Lies dieselbe Interface-Konfiguration aus beiden Protokollen und ändere anschließend die Beschreibung genau eines Interfaces über RESTCONF. EEM-Konstruktion trainierst du vertieft in Lab 36.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** HTTPS-Abfrage, NETCONF-RPC und die einzige beabsichtigte Description-Änderung sind getrennt belegt. Ordne den API-Fehler eines falschen Pfads ein.

**Gegenprobe:** Mit einer falschen Ressource darf der Client keinen erfolgreichen Write melden. Das Management-Subnetz bleibt isoliert.

**Wiederholung oder Transfer:** 36 für EEM, 20 für API-Interpretation

## Lab 20 — Python, JSON und API-Payloads ohne CML

**Erster Durchgang:** Ohne CML. Öffne ex01_predict/p1.py. Notiere zuerst die erwartete Ausgabe und führe die Datei mit Python 3 aus. Vergleiche den tatsächlichen Wert mit deiner Vorhersage.

**Stufe:** Selbstständig · **Zeitbox:** 55 Minuten

**Blueprint:** 6.1–6.3, 6.5, 6.7; Catalyst-Center-Teil von 6.4.

**Voraussetzung:** Python-Datentypen, JSON, HTTP-Grundlagen

**Start:** Lokaler Mock und Tests aus dem vorhandenen Drill-Paket.

**Auftrag:** Sage zwei Python-Ausgaben voraus, erstelle den JSON-Request und erkläre den Aufbau zweier API-Antworten. Vergleiche bei einem Ausfall Authentisierung, Berechtigung und Dienststatus.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Tests und eigene Erklärung passen für gültige und fehlerhafte Antworten.

**Gegenprobe:** Ein Feed mit fehlendem Attribut darf nicht als erfolgreicher Datenabruf zählen.

**Wiederholung oder Transfer:** 19

## Lab 21 — Designentscheidungen und Betriebsabläufe begründen

**Erster Durchgang:** Ohne CML. Lies Fall 1 zum Campus mit sechs Gebäuden. Skizziere die Standorte und schreibe eine Anforderung auf, die deine Wahl zwischen zwei und drei Ebenen beeinflusst.

**Stufe:** Selbstständig · **Zeitbox:** 55 Minuten

**Blueprint:** 1.1.a–b, 1.2.a–b, 1.3.a–b, 2.1.a–c, 4.5.

**Voraussetzung:** Campus-Layer, Betriebsanforderungen und Cloud-Grundbegriffe

**Start:** Fallstudienpaket ohne CML-Provisionierung.

**Auftrag:** Wähle zwei Fälle aus Architektur und einen aus Assurance. Zeichne je einen Datenpfad und erkläre Rollen, Alternative sowie eine Ausfallgrenze.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Deine Auswahl lässt sich aus Anforderungen herleiten. Bei Catalyst Center unterscheidest du Konfigurationsaufgaben, Monitoring und KI-gestützte Diagnose.

**Gegenprobe:** Nenne je Fall eine Anforderung, bei der dein Entwurf ungeeignet wäre.

**Wiederholung oder Transfer:** 23 und 24, jeweils anschließend den Entwurf erklären

## Lab 22 — Security-Entscheidungen erklären

**Erster Durchgang:** Ohne CML. Lies Fall 1 zum API-Skript. Markiere die schützenswerte Information und beschreibe einen sinnvollen Umgang damit, bevor du den Lösungsschlüssel öffnest.

**Stufe:** Selbstständig · **Zeitbox:** 50 Minuten

**Blueprint:** 5.3, 5.4.a–d.

**Voraussetzung:** ACLs, AAA und TLS-Grundbegriffe

**Start:** Fallstudienpaket mit API, Endpoint, Firewall, TrustSec und MACsec.

**Auftrag:** Bearbeite einen API-Fall sowie zwei Designfälle. Ordne mindestens zwei Kontrollen ihrem Einsatzort zu und erkläre, welches Signal ihre Wirkung belegt.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Du kannst anhand des Falls Authentisierung, Autorisierung und Durchsetzung unterscheiden und das jeweilige Sicherheitsziel erklären.

**Gegenprobe:** Nenne pro Kontrolle eine Bedingung, die sie nicht abdeckt.

**Wiederholung oder Transfer:** 10, 11 und 23 für Geräteebene

## Lab 23 — Abschlusslab Campus und Edge

**Erster Durchgang:** Importiere `topology-repair.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne SW1 und führe `show etherchannel summary` aus. Notiere, welche Ports tatsächlich gebündelt sind. Beginne dann mit der Arbeitsfolge im Reparatur-Guide.

**Stufe:** Transfer · **Zeitbox:** 110 Minuten

**Blueprint:** 3.1.a–c, 3.2.b (IPv4), 3.3.a (NTP), 3.3.b–c, 5.1.a, 5.2.a.

**Voraussetzung:** 05–11, 01, 33 und idealerweise 31

**Start:** Starte die Reparaturvariante. Campus, Gateway-Paar, Edge und ISP sind als Szenario gegeben.

**Auftrag:** Bearbeite die Tickets schichtweise, priorisiere Abhängigkeiten und dokumentiere je Ursache die kleinste wirksame Änderung. Wähle deine Nachweise selbst.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Hosts, Gateway, Routing und Edge-Funktion erreichen den vereinbarten Endzustand. Mindestens ein Befund pro bearbeitetem Ticket zeigt die Ursache vor und die Wirkung nach dem Fix.

**Gegenprobe:** Weise einen funktionsfähigen Kontrollfluss nach und zeige, dass ein unzulässiger Verkehrsfluss weiterhin blockiert ist.

**Wiederholung oder Transfer:** 24 als Gegenprobe mit anderer Architektur

## Lab 24 — WAN- und Overlay-Transfer

**Erster Durchgang:** Importiere `topology-repair.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne R1 und prüfe mit `show ip interface brief` die ISP-seitige Adresse 198.51.100.1. Protokolliere als Ausgangsbefund, ob der direkte Nachbar auf dem Transportlink antwortet.

**Stufe:** Transfer · **Zeitbox:** 100 Minuten

**Blueprint:** 2.2.a–b, 3.2.b (IPv4), 3.2.c.

**Voraussetzung:** 03, 13, 14 und 01

**Start:** Reparaturvariante mit Provider, Transport, Overlay und Kundenendpunkten.

**Auftrag:** Stelle die Startsymptome nach, sortiere Transport und Overlay und stelle die Site-Pfade wieder her. Begründe, warum jede Bedienhandlung den kleinstmöglichen Bereich betrifft.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Belege den vorgesehenen eBGP-Transport, die geschützten Overlay-Pfade und getrennte Kundenerreichbarkeit.

**Gegenprobe:** Ein Underlay-Ping darf keinen IPsec-Erfolg vortäuschen; Nachweis per SA-Zähler.

**Wiederholung oder Transfer:** 30 für Routing unter geänderten Randbedingungen

## Lab 25 — EIGRP-Routen und Alternativen einordnen

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `ping 10.0.12.2` den direkten Nachbarn R2 prüfen. Halte den unkonfigurierten EIGRP-Nachbarzustand getrennt vom erfolgreichen Linktest fest.

**Stufe:** Selbstständig · **Zeitbox:** 40 Minuten

**Blueprint:** 3.2.a (EIGRP-Anteil).

**Voraussetzung:** 01, IGP- und Metrikgrundlagen

**Start:** Vier IOSv-Router, vorgegebene Linkadressen und eindeutige Rollen.

**Auftrag:** Ermittle Successor und möglichen Alternativpfad. Verändere eine Eigenschaft im Lab und vergleiche Ergebnis und Vorhersage. Erkläre die Abweichung zu OSPF.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** RD und FD sind am konkreten Präfix nachvollziehbar, und die zusätzliche Route erfüllt die Schleifenbedingung.

**Gegenprobe:** Ein nicht zulässiger Pfad wird durch Variance allein nicht installierbar.

**Wiederholung oder Transfer:** 27 und 30

## Lab 26 — Interne und externe BGP-Lernwege vergleichen

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `show ip route 10.255.0.2` den OSPF-Weg zur R2-Loopback prüfen. Erst wenn der Transport steht, iBGP darüber aufbauen.

**Stufe:** Selbstständig · **Zeitbox:** 50 Minuten

**Blueprint:** Vertiefung zu 3.2.c; direktes eBGP ergänzend, iBGP kein eigenes Blueprint-Ziel.

**Voraussetzung:** 03, OSPF-Routen zu Loopbacks

**Start:** OSPF-Underlay steht, BGP ist Aufgabe. Interne Router und ISP-Rollen sind bekannt.

**Auftrag:** Verteile die beiden extern gelernten Routen intern und steuere genau die beabsichtigte Präferenz. Erkläre den Unterschied zwischen direktem eBGP und der internen Reflektion.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Du zeigst einen Route-Reflector-Client-Pfad und den Best Path für beide Protokollkontexte.

**Gegenprobe:** Vergleiche auf R3 den Local-Pref-Wert und die Community des ISP1-Pfads mit dem direkten ISP2-Pfad. Entferne vorübergehend send-community Richtung R3 auf dem RR und aktualisiere die Ankündigung weich. Die Markierung verschwindet; Local Preference und Best Path bleiben gleich. Stelle die Übertragung wieder her.

**Wiederholung oder Transfer:** 30; iBGP/RR ist Vertiefung

## Lab 27 — Redistribution ohne Rückverteilung

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne R2. Prüfe mit `show ip route 10.1.0.0` den von R1 über OSPF gelernten /24-Eintrag (O) und mit `show ip route 10.4.0.0` den von R4 über EIGRP gelernten /24-Eintrag (D). Beide existieren bereits vor der Redistribution.

**Stufe:** Selbstständig · **Zeitbox:** 55 Minuten

**Blueprint:** Vertiefung zu 3.2.a–b; Redistribution kein eigenes Blueprint-Ziel.

**Voraussetzung:** 01, 25 und Route-Maps

**Start:** Die internen OSPF- und EIGRP-Domänen laufen eigenständig. Die beiden Übergänge sind bekannt.

**Auftrag:** Übernimm die vereinbarten Präfixe zwischen den Domänen, verhindere Rückverteilung und schließe das lokal verbleibende Kundennetz aus.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Du belegst Route, Ursprung und Tags an zwei Beobachtungspunkten und die gewünschte Erreichbarkeit nach Ausfall eines Übergangs.

**Gegenprobe:** Verbotenes Präfix und Rückverteilung bleiben auch beim Ausfall aus.

**Wiederholung oder Transfer:** 30; Redistribution ist Vertiefung

## Lab 28 — OSPF-Area-Verhalten anhand der LSDB

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `ping 10.0.12.2` den benachbarten R2 prüfen. Zeichne die vorgesehenen Area-Grenzen in den Plan ein, bevor du sie konfigurierst.

**Stufe:** Selbstständig · **Zeitbox:** 50 Minuten

**Blueprint:** 3.2.b (IPv4).

**Voraussetzung:** 01, 02 für die Protokollfamilien

**Start:** IPv4-Links und Loopbacks stehen bereit. Die Area-Grenzen werden nach Vorgabe eingerichtet.

**Auftrag:** Vergleiche eine normale Area mit einer eingeschränkten Area. Belege die Auswirkung auf LSAs, Default und erlaubte Übergänge. Stub/NSSA und Authentisierung sind Vertiefung.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Nachbarn erreichen die beabsichtigten Zustände. LSDB und Routentabelle belegen den Wechsel der Area-Policy.

**Gegenprobe:** Ein LSA, der in der eingeschränkten Area fehlen soll, darf dort nicht mehr sichtbar sein.

**Wiederholung oder Transfer:** 34 und 30

## Lab 29 — PBR nach Quelle und Anwendung interpretieren

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne H2 und mache eine Traceroute zum Ziel 192.0.2.44. Halte den Standardweg fest; denselben Fluss verwendest du nach der Policy erneut.

**Stufe:** Selbstständig · **Zeitbox:** 45 Minuten

**Blueprint:** 3.2.d.

**Voraussetzung:** ACLs und statisches IPv4-Routing

**Start:** Der Standardpfad über Provider A und Rückwege sind vorkonfiguriert. H1 und H2 sind Testquellen.

**Auftrag:** Lenke den vorgegebenen Quellverkehr und den vorgesehenen TCP-Verkehr über Provider B. Unterscheide die RIB von der tatsächlich weitergeleiteten Auswahl.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Baseline und Policy-Pfad sind für jeden Testfall dokumentiert. Der Pfadwechsel ist an einem Policy-Zähler oder Capture nachvollziehbar.

**Gegenprobe:** Ein unabhängiger H1-Kontrollfluss bleibt auf Provider A, und lokal erzeugter Verkehr erbt die Interface-Policy nicht automatisch.

**Wiederholung oder Transfer:** 04

## Lab 30 — Abschluss Routing im kombinierten Netz

**Erster Durchgang:** Importiere `topology-repair.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne R1 und lies `show ip bgp summary`. Notiere den tatsächlichen Zustand des Provider-Peerings, bevor du eine Fehlerursache vermutest.

**Stufe:** Transfer · **Zeitbox:** 90 Minuten

**Blueprint:** 3.2.a, 3.2.b (IPv4), 3.2.c.

**Voraussetzung:** 01, 03, 25, 27 und 34

**Start:** Reparaturvariante mit Provider und internen Routingdomänen.

**Auftrag:** Rekonstruiere schrittweise die Pfade vom Provider zu den internen Netzen. Bearbeite die Tickets in begründeter Reihenfolge und wähle pro Mechanismus den stärksten Nachweis.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Erreichbarkeit, Präfixursprung und vorgesehene Routingentscheidung sind pro Ticket nachvollziehbar.

**Gegenprobe:** Ein Ersatzpfad darf eine fehlerhafte Nachbarschaft oder unerwünschte Rückverteilung nicht verdecken.

**Wiederholung oder Transfer:** 24 und 23 für andere Architekturgrenzen

## Lab 31 — MST-Regionen und PVST-Grenze

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf DS1 mit `show spanning-tree summary` den aktiven STP-Modus ablesen. Vergleiche ihn mit LEG1 und markiere die spätere Regionsgrenze im Plan.

**Stufe:** Selbstständig · **Zeitbox:** 65 Minuten

**Blueprint:** 3.1.c.

**Voraussetzung:** 06, Bridge-ID und MST-Instanzen

**Start:** Access und Distribution sind verkabelt, VLANs und Ausgangsmodus sind dokumentiert.

**Auftrag:** Baue die vereinbarte MST-Region auf, verteile die Roots je Instanz und diagnostiziere einen Übergang zur PVST-Seite.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Der Digest in der Region, die vorgesehenen Root-Ports und der erwartete Grenzport sind nachvollziehbar.

**Gegenprobe:** Ein abweichender Digest oder ungültiger PVST-Wurzelpfad muss eine erkennbare Abweichung auslösen.

**Wiederholung oder Transfer:** 23

## Lab 32 — SSM, Bidir-PIM und Anycast-RP vergleichen

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R2 mit `show ip ospf neighbor` die Nachbarn R1 und R3 prüfen. Erst wenn beide FULL sind, den ersten Multicast-Beitritt untersuchen.

**Stufe:** Selbstständig · **Zeitbox:** 70 Minuten

**Blueprint:** 3.3.d.

**Voraussetzung:** 12, RPF und OSPF-Underlay

**Start:** Das Unicast-Underlay läuft. Quelle und Empfänger sind vorgegeben, die Verfahren nutzen getrennte Testgruppen.

**Auftrag:** Stelle je Gruppe das vorgesehene Verfahren her und erkläre ihre Unterschiede anhand der Gruppenzustände. Für getrennte RPs prüfe den Austausch von Quelleninformationen.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Du weist (S,G) bei SSM, den Shared Tree bei Bidir sowie die RP-/MSDP-Zustände für die Anycast-Gruppe nach.

**Gegenprobe:** Zwei aufeinanderfolgende Gruppenversuche müssen getrennt bleiben. SSM ohne Quelle darf keinen erfolgreichen Zustelltest liefern. Prüfe nach Abschalten der Anycast-Loopback die neue ASM-Gruppe 239.1.1.77 am verbleibenden RP und am Empfänger. Ein vorhandener Quellbaum kann weiterleiten.

**Wiederholung oder Transfer:** 12 als Vergleich, 33 als Methoden-Transfer

## Lab 33 — Diagnose aus Ausgaben und Gegenproben

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Von H1 mit `ping 192.168.1.1` den ersten Hop prüfen. Notiere die Quelle für den späteren Vergleich mit einem Test bis SRV.

**Stufe:** Geführt · **Zeitbox:** 50 Minuten

**Blueprint:** 4.1.

**Voraussetzung:** IPv4-Weiterleitung, 08 und OSPF-Basics

**Start:** OSPF und Unicast-Pfade stehen für den Referenzversuch bereit. H1 misst gegen SRV.

**Auftrag:** Erfasse einen funktionierenden Kontrollfluss. Grenze einen stillen Paketverlust und einen MTU-Fall ein. Wähle danach einen begrenzten Debug-Test und räume dessen Zustand wieder auf.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Du grenzt die Fehlerdomäne mit zwei unabhängigen Beobachtungen ein und kannst den Befund angeben, der andere Ursachen ausschließt.

**Gegenprobe:** Wiederhole den Test mit kleinem und großem Paket; Debugs werden beendet und Filter entfernt.

**Wiederholung oder Transfer:** 23 und 30

## Lab 34 — OSPF-Filter und Netztyp ohne Ratespiel

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `ping 10.0.12.2` den ersten Transitlink prüfen. Markiere dann in der Präfixtabelle, welche Einträge in der Nachbar-Area sichtbar werden sollen.

**Stufe:** Selbstständig · **Zeitbox:** 65 Minuten

**Blueprint:** 3.2.b (IPv4).

**Voraussetzung:** 01, 28 und LSDB/RIB-Unterschied

**Start:** IPv4-Links und Zielpräfixe sind gesetzt. Der gewünschte Präfixzustand pro Area steht in der Aufgabentabelle des Lab-README.

**Auftrag:** Stelle die beabsichtigte Sicht auf Präfixe pro Area her. Reproduziere danach einen Nachbarschafts- oder Netztypfehler aus der Reparaturvariante und grenze ihn ein.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** Die Abnahme zeigt für jede Vorgabe, an welchem Router das Präfix in LSDB und RIB sichtbar sein soll. Du erklärst die Grenze zwischen lokalem RIB-Filter und LSA-Filter.

**Gegenprobe:** Beweise die Abwesenheit genau der ausgeschlossenen Route, während ein erlaubtes Kontrollpräfix weiter vorhanden ist.

**Wiederholung oder Transfer:** 30

## Lab 35 — IP SLA zur Umschaltung einsetzen

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf H1 mit `ping 192.168.1.1` R1 erreichen. Ordne in der Topologie die beiden Providerpfade zu und notiere vor der ersten Messung deren Ziel.

**Stufe:** Selbstständig · **Zeitbox:** 55 Minuten

**Blueprint:** 4.4.

**Voraussetzung:** 04 oder statische Routen und Tracking

**Start:** Die Provider haben die vorgesehenen Rückwege. R1 erhält erst in der Aufgabe seine Ausfalllogik.

**Auftrag:** Wähle ein Messziel und einen Beobachtungspunkt, der einen entfernten Ausfall erkennt. Bewirke eine vorhersagbare Umschaltung und Rückkehr. Jitter und Responder sind der zweite Testfall.

**Grenzen:** Behalte Adressplan und bereitgestellte Infrastruktur bei. Nimm für Gegenproben vorübergehend erzeugte Fehler zurück.

**Erfolgskriterium:** SLA-Messwert, Tracking-Zustand, installierte Route und Clientpfad ändern sich passend zum simulierten Ausfall und zur Rückkehr.

**Gegenprobe:** Bleibt nur der erste Hop erreichbar, darf er die Störung hinter dem Provider nicht verdecken.

**Wiederholung oder Transfer:** 24, zusätzlich Diagnose in 33

## Lab 36 — Ereignisgesteuerte Diagnose

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `show ip ospf neighbor` zwei FULL-Nachbarschaften zu R2 prüfen. Markiere Gi0/0 als Kontrollpfad und Gi0/1 als Testpfad, bevor du ein Ereignis auslöst.

**Stufe:** Selbstständig · **Zeitbox:** 35 Minuten · **Ziel:** 6.6

**Voraussetzung:** Du kannst eine OSPF-Nachbarschaft im Gerät erkennen und den Zeitpunkt einer Zustandsänderung im Syslog finden.

**Start:** Importiere `topology.yaml`. R1 und R2 haben zwei OSPF-Pfade. Beide Nachbarschaften müssen stabil sein. Gi0/0 ist der Kontrollpfad, Gi0/1 der Testpfad.

**Auftrag:** Erstelle auf R1 ein eigenes EEM-Applet. Beim Verlust der zuvor vollständigen OSPF-Nachbarschaft über Gi0/1 soll R1 automatisch eine Diagnose mit der Nachbartabelle und die Zustandsänderung lokal dokumentieren. Verwende je einen eindeutigen Namen für Applet, Datei und Meldung.

**Grenzen:** Das Applet liest und protokolliert. Es verändert keine Interfaces, kein Routing und keine gespeicherte Konfiguration. Auslöser und Rückkehr in den Normalzustand erzeugst du im isolierten Lab manuell.

**Erfolgskriterien:**

1. Das eigene Applet ist vor dem Test registriert. Die beiden Nachbarschaften sind vollständig.
2. Nach Abschalten des Testpfads siehst du einen neuen Applet-Lauf und einen eindeutig zuordenbaren Logeintrag. Der Kontrollpfad bleibt aktiv.
3. Eine neu erzeugte lokale Datei enthält die tatsächliche Nachbartabelle nach dem Ereignis. Der funktionierende Kontrollpfad ist darin erkennbar.
4. Nach Wiederherstellung von Gi0/1 stehen beide Nachbarschaften wieder. Die Rückkehr in den Zustand FULL erzeugt keinen zweiten Diagnose-Lauf.
5. Erkläre den Unterschied zwischen einer registrierten Policy, einem ausgelösten Lauf und einer erfolgreichen Aktion.

**Transfer:** Öffne anschließend `topology-repair.yaml` als separates Lab. Diagnostiziere zwei Applets mit unterschiedlichen Fehlerbildern und belege jede Reparatur mit einem gezielten Ereignis sowie einem unabhängigen Wirkungsnachweis. Orientiere dich an den Symptomen im Guide.

## Lab 37 — Route-Maps lesen, bevor sie wirken

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Prüfe auf R3 mit `show ip route ospf`, dass nur Transitnetze und Loopback0-Adressen bekannt sind. Notiere dann auf R1 mit `show ip route static`, welche der fünf statischen Routen den Tag 7 tragen.

**Stufe:** Angeleitet bis selbstständig · **Zeitbox:** 60 Minuten

**Blueprint:** 3.2.b (externe OSPF-Routen), Grundlage für 3.2.c und 3.2.d.

**Voraussetzung:** 01 und 27. Du kannst eine Prefix-Liste lesen.

**Start:** OSPF läuft in Area 0. R1 hat drei zusätzliche Loopbacks und fünf statische Routen auf Null0. Die fünf Vorgaben stehen im Topologieabschnitt des Lab-README.

**Auftrag:** Schreibe vor jeder Änderung auf, welche Präfixe die geplante Route-Map durchlässt und mit welcher Metrik, welchem Typ und welchem Tag. Baue dann Prefix-Liste und Route-Maps und vergleiche deine Vorhersage mit der Routing-Tabelle auf R2 und R3.

**Grenzen:** Ändere weder die statischen Routen noch die OSPF-Grundkonfiguration. Filtere nur mit Route-Maps und Prefix-Listen.

**Erfolgskriterium:** Für jedes der acht Ausgangsnetze auf R1 belegst du, ob es auf R2 und R3 erscheint, und begründest das Ergebnis mit der Sequenz, die getroffen hat, oder mit dem stillen `deny`.

**Gegenprobe:** Vertausche die Sequenznummern 10 und 20 in `STATIC-TO-OSPF`. Belege, dass 10.50.1.0/24 dann Metrik 30 bekommt, und stelle den Ausgangszustand wieder her.

**Wiederholung oder Transfer:** 27, 38

## Lab 38 — BGP-Policy aus Route-Maps zusammensetzen

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Prüfe auf R1 mit `show ip bgp summary` zwei Sitzungen im Zustand Established. Lies dann `show ip bgp 100.64.10.0` und notiere die Community und die Local Preference beider Pfade.

**Stufe:** Selbstständig · **Zeitbox:** 75 Minuten

**Blueprint:** 3.2.c (eBGP-Pfadwahl und Policy).

**Voraussetzung:** 03 und 37. Du kennst die Reihenfolge der BGP-Pfadwahl bis zur AS-Path-Länge.

**Start:** Alle vier eBGP-Sitzungen laufen. R4 markiert zwei Netze mit Communities. R1 hat noch keine Policy und verhält sich wie ein Transit-AS.

**Auftrag:** Setze die fünf Vorgaben aus dem Lab-README auf R1 um. Binde keine eingehende Route-Map, bevor sie eine `permit`-Sequenz enthält, und belege jede Änderung mit einem Soft Reset und der BGP-Tabelle.

**Grenzen:** Ändere nur R1. Die Konfiguration der Provider und von R4 bleibt unverändert.

**Erfolgskriterium:** Für 100.64.10.0/24, 100.64.20.0/24 und 203.0.113.0/24 zeigst du auf R1 den besten Pfad, die Local Preference und alle Communities. R2 und R3 sehen von R1 nur zwei Präfixe.

**Gegenprobe:** Entferne in `FROM-A` testweise `continue 20`. Belege, dass nur 100.64.10.0/24 die Herkunftsmarke verliert, und stelle den Zustand wieder her.

**Wiederholung oder Transfer:** 26, 30
