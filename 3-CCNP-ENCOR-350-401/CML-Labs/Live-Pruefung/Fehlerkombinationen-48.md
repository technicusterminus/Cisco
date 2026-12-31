# ENCOR · Zwei Fehlerkombinationen pro Hauptlab

CML-Prüfung vom 18. und 19. Dezember 2026 · [Bewertung selbst ausführen](../Bewertung.md) · [Früherer Test mit Einzelfehlern](Gegenproben-47.md)

**48 von 48 Sollzuständen bestanden. Alle 100 gezielt fehlerhaften Abgaben wurden erkannt.** Das sind zwei Kombinationen je Lab und je eine weitere in 40–43. Die vorherige Bewertung hätte bei vier der 78 verglichenen Gerätefälle volle Punkte vergeben. Das betraf 03A (BGP-Transit), 10A (ACL), 17A (QoS) und 29A (PBR).

## Lab 16 · Was ein erfolgreicher Ping über VXLAN aussagt

Die drei CML-Mitschnitte wurden mit der Bewertung aus [5dbb1a5](https://github.com/technicusterminus/Cisco/commit/5dbb1a5477d35cb5851af9d2f4787a2bed934d9a) erneut ausgewertet. Für jedes Leaf gibt es je einen Punkt für die vollständige Erfassung und die Konfiguration. Je ein weiterer Punkt entfällt auf den Peer-Status auf LEAF1 und den Ping von H1 zu H2.

| Lauf | MTU an Ethernet1/1 auf LEAF1 / LEAF2 | nve1 auf LEAF2 | Peer 10.255.0.2 auf LEAF1 | H1 → 10.10.10.12 | Punkte |
|---|---|---|---|---|---:|
| Soll | 9216 / 9216 | aktiviert | Up | 5/5 | **6/6** |
| A | 1500 / 1500 | aktiviert | Up | 5/5 | **4/6** |
| B | 1500 / 9216 | abgeschaltet | Up | 0/5 | **3/6** |

In A fehlte nach dem Setzen von 1500 auf beiden Leafs die Zeile `mtu 9216`. Die fünf ICMP-Pakete waren nur 100 Byte groß. Sie konnten den Pfad weiterhin passieren. Wer die große MTU nachweisen will, muss beide Uplinks prüfen. Wie groß ein Paket tatsächlich durch das Overlay übertragen werden kann, wurde hier nicht gemessen.

In B wurde die MTU auf LEAF2 wiederhergestellt und dort `nve1` abgeschaltet. In der laufenden Konfiguration fehlte danach `no shutdown` unter `interface nve1`. LEAF1 meldete zum Messzeitpunkt weiter `Up`. Der Ping scheiterte. Weil zugleich die MTU auf LEAF1 abwich, lässt sich die Ursache des Paketverlusts aus diesem Lauf allein nicht isolieren. Prüfe bei diesem Befund beide Tunnelendpunkte und den Datenverkehr getrennt.

## Wie du die Ergebnisse liest

Jede Zeile beschreibt zwei **Fehlerkombinationen**, jeweils verglichen mit dem funktionsfähigen Aufbau. Oft bleibt ein Fehler für B bestehen und der zweite wechselt. Die Punkte beziehen sich auf Lernziele. Zwei Fehler am selben Gerät können gemeinsam einen einzigen Punkt kosten. Die Fälle wurden gezielt ausgewählt. Aus dieser Stichprobe lässt sich keine Bestehensquote ableiten.

- **01–19, 23–37 und 44–48** · In eigenen CML-Kopien lief zuerst die Zielkonfiguration. Dann wurden die Störungen auf den Geräten eingespielt. Für jeden Zustand wurden Konfigurationen und die angeforderten Betriebswerte neu erfasst. Die Endwerte stammen aus der lokalen Auswertung dieser CML-Ausgaben. Zum Vergleich liefen die alten Prüfregeln aus `c2c09a8` über dieselben Daten.
- **Zusätzliche lokale Gegenprobe** · Für die 39 Geräteaufgaben wurden die fehlerhaften Konfigurationen nochmals mit den guten Betriebswerten des Sollzustands kombiniert. In keinem der 78 Fälle reichten die alten Messwerte für volle Punkte.
- **20–22** · Die Übungen liefen auf einem Ubuntu-Knoten in CML. Die Tests gaben gezielt richtige und falsche Antworten ein. Die Zahlen wurden aus dem protokollierten Konsolenlauf übernommen. Für diese drei Übungen lagen keine Rohmitschnitte zur Neuauswertung vor. 20 enthält außerdem die sieben Programmierprüfungen. 21 und 22 bewerten Entscheidungen und Kontrollfragen.
- **38 und 39** · OPS fragte einen virtuellen CSR ab. 38 erforderte den wrongDigest-Report und einen erfolgreichen Kontrollabruf. In 39 blockierte der Client beide fehlerhaften Schreibversuche. Nach der korrekten Änderung bestätigte das erneute Lesen den Zielwert und den unveränderten Vergleichseintrag.
- **40–43** · Pro Lab liefen vier Fälle auf der Fallkonsole in CML. Ein dritter Fehlerlauf mit falschem Befund und falschem Nachweis ergab jeweils 2/4. Die Daten simulieren Szenarien. Es waren keine produktiven Controller beteiligt.

## Warum die Tests auch einzelne Fehler prüfen

Ein falscher Next Hop und eine falsche ACL können zusammen Punkte kosten, obwohl nur eine der beiden Kontrollen funktioniert. Für die sechs Netzwerktickets werden deshalb alle 18 verwendeten Änderungen auch einzeln mit den korrekten Betriebswerten getestet. Dieses Verfahren deckte zwei weitere Lücken auf. In 46 konnte die alte Routingtabelle eine neue Loopback-Adresse auf R2 verdecken. In 48 konnte der alte Status „Up“ bei einer fehlenden Track-Konfiguration zählen. Die Bewertung prüft jetzt auch die konfigurierten Adressen beziehungsweise die Zuordnung zu IP SLA 7. Diese beiden Widersprüche wurden lokal erzeugt.

Für jedes der 33 klassischen Gerätelabs prüfen die [automatisierten Tests](../../Labs-Quelle/test_combinations.py) mindestens drei einzelne Auslassungen und alle drei Paare daraus. Weitere Tests decken geänderte Werte, zusätzliche Freigaben, andere Konsolenformate und gültige Alternativen ab.

## Messwerte

Die Spalte „bisher A/B“ zeigt die frühere Punktzahl für dieselben beiden Fehlzustände. Ein Strich markiert Übungen ohne Vergleichslauf mit der alten Version.

| Lab | Soll | Fehler A | A | Fehler B | B | Bisher A/B |
|---|---:|---|---:|---|---:|---|
| 01 OSPFv2 | 10/10 | R3 und R4 mit Priorität 0 | 9/10 | R2 mit 255 und R4 mit 0 | 8/10 | 9/10 · 8/10 |
| 02 EIGRP | 6/6 | R1 ohne Loopback und Netz zu R3 | 5/6 | R1 ohne Loopback und Netz zu R2 | 4/6 | 5/6 · 4/6 |
| 03 eBGP | 6/6 | AS-Pfadfilter lässt Transit zu, Prepending fehlt | 4/6 | Transit erlaubt, Local Preference für A auf 50 | 4/6 | 6/6 · 4/6 |
| 04 PBR und IP SLA | 6/6 | Verfolgter Next Hop und SLA-Zeitplan fehlen | 4/6 | Next Hop und Default-Route fehlen | 5/6 | 4/6 · 5/6 |
| 05 Trunks | 7/7 | SW2 ohne natives VLAN 99 und ohne VLAN 20 | 6/7 | SW2 ohne natives VLAN 99, Port-Channel aus | 6/7 | 6/7 · 6/7 |
| 06 MST | 7/7 | SW4 mit falschem Namen und falscher Revision | 5/7 | Revisionen auf SW4 und SW3 falsch | 5/7 | 5/7 · 5/7 |
| 07 FHRP | 5/5 | VRRP-Priorität auf R2 fehlt, kein HSRP-Preempt auf R1 | 2/5 | VRRP-Priorität fehlt, HSRP-Priorität 90 | 2/5 | 2/5 · 3/5 |
| 08 NTP und Syslog | 9/9 | Syslog-Quelle fehlt auf R1 und R2 | 7/9 | Syslog-Quelle fehlt auf R2 und R3 | 7/9 | 7/9 · 7/9 |
| 09 PAT | 3/3 | Überladung und Outside-Zuordnung fehlen | 2/3 | Überladung und ACL 1 fehlen | 2/3 | 2/3 · 2/3 |
| 10 ACL und CoPP | 5/5 | Telnet und beliebiges UDP zusätzlich erlaubt | 4/5 | Telnet erlaubt, CoPP abgehängt | 4/5 | 5/5 · 4/5 |
| 11 AAA | 3/3 | Keine EXEC-Autorisierung, kein Sitzungszeitlimit | 2/3 | EXEC-Autorisierung und Anmeldesperre fehlen | 2/3 | 2/3 · 2/3 |
| 12 PIM | 9/9 | RP fehlt auf R1 und R3 | 7/9 | RP fehlt auf R3 und R4 | 7/9 | 7/9 · 7/9 |
| 13 VRF | 8/8 | RED ohne Transitnetz auf R1 und Kundennetz auf R2 | 6/8 | BLUE ohne Transitnetz auf R1, RED ohne Kundennetz auf R2 | 6/8 | 7/8 · 7/8 |
| 14 GRE und IPsec | 7/7 | MTU fehlt auf CE1, MSS-Anpassung auf CE2 | 5/7 | MTU fehlt auf beiden CEs | 5/7 | 6/7 · 5/7 |
| 15 LISP | 5/5 | xTR1 ohne EID-Zuordnung, xTR2 ohne Resolver | 2/5 | xTR1 ohne EID-Zuordnung, xTR2 ohne Standardroute | 2/5 | 3/5 · 3/5 |
| 16 VXLAN | 6/6 | MTU 1500 auf beiden Leaves | 4/6 | MTU 1500 auf Leaf 1, NVE auf Leaf 2 aus | 3/6 | 4/6 · 3/6 |
| 17 QoS | 4/4 | Gast-ACL für .12 statt .13, LLQ auf 1 % | 2/4 | Falscher Gast und Eingangs-Policy entfernt | 2/4 | 4/4 · 3/4 |
| 18 NetFlow und SPAN | 19/19 | Export an .99 auf UDP 9999 | 18/19 | Export an .99, Ausgangsmonitor entfernt | 17/19 | 18/19 · 17/19 |
| 19 EEM und RESTCONF | 6/6 | Falsches Track-Ereignis und kein SLA-Zeitplan | 5/6 | Falsches Track-Ereignis und falsche Aktion bei LINKFLAP | 5/6 | 5/6 · 5/6 |
| 20 Python und YANG | 19/19 | Ausgabe p1 und Modellfrage 1 falsch | 17/19 | Ausgabe p2 und Modellfrage 3 falsch | 17/19 | – |
| 21 Architektur | 10/10 | Entscheidungen 1 und 2 falsch | 8/10 | Gegenproben 2 und 10 falsch | 8/10 | – |
| 22 Sicherheit | 8/8 | Entscheidungen 1 und 2 falsch | 6/8 | Entscheidungen 3 und 8 falsch | 6/8 | – |
| 23 Campus | 10/10 | PAT und Inside-Zuordnung fehlen | 9/10 | PAT und Outside-Zuordnung fehlen | 9/10 | 9/10 · 9/10 |
| 24 WAN | 8/8 | FROM-R2 ohne benötigtes Präfix, FROM-R1 zu weit offen | 7/8 | FROM-R2 ohne spezifische Regel und mit pauschaler Freigabe | 7/8 | 7/8 · 7/8 |
| 25 EIGRP-Summe | 9/9 | Beide Summen fehlen | 8/9 | Summe an Gi0/0 und Netzwerk-Anweisung fehlen | 8/9 | 8/9 · 8/9 |
| 26 Route Reflector | 7/7 | Beide Client-Zuordnungen fehlen | 6/7 | Für .3 fehlen Client-Zuordnung und Community-Weitergabe | 6/7 | 6/7 · 6/7 |
| 27 Umverteilung | 7/7 | Tag 2 fehlt, Metrik 100 | 6/7 | Tags 2 und 1 fehlen | 6/7 | 6/7 · 6/7 |
| 28 OSPF-Gebiete | 9/9 | Nullroute und Area-1-Summe fehlen | 7/9 | Nullroute und NSSA fehlen | 6/9 | 7/9 · 7/9 |
| 29 PBR | 5/5 | Sperre vor H2-Freigabe, WEB lässt alles zu | 3/5 | Sperre vor H2-Freigabe, Next Hop fehlt | 3/5 | 5/5 · 4/5 |
| 30 Routing | 12/12 | Rückwege zu 172.20.0.0/16 und 192.168.0.0/16 fehlen | 11/12 | Rückwege zu 172.20.0.0/16 und 10.0.0.0/8 fehlen | 11/12 | 11/12 · 11/12 |
| 31 MST und PVST | 11/11 | AS2 mit falschem Namen und falscher Revision | 9/11 | Falscher Regionsname auf AS2 und AS1 | 9/11 | 9/11 · 9/11 |
| 32 SSM und MSDP | 7/7 | Originator-ID fehlt auf R2 und R3 | 5/7 | R2 ohne Originator-ID und SSM-Standardbereich | 6/7 | 5/7 · 6/7 |
| 33 Fehlersuche | 8/8 | Transit-ACL abgehängt, MTU 1300 | 7/8 | Transit-ACL abgehängt und pauschale Freigabe davor | 7/8 | 7/8 · 7/8 |
| 34 OSPF-Filter | 9/9 | Frühe Freigaben auf R1 und R2 | 6/9 | Frühe Freigaben auf R1 und R3 | 6/9 | 8/9 · 8/9 |
| 35 Tracking | 7/7 | Primäre und sekundäre Standardroute fehlen | 6/7 | Primäre Standardroute und SLA-Zeitplan 3 fehlen | 6/7 | 6/7 · 6/7 |
| 36 EEM | 6/6 | REPORT mit falscher Aktion und ohne Ausgabe | 5/6 | Falsche Aktionen in REPORT und BACKUP | 5/6 | 5/6 · 5/6 |
| 37 EtherChannel | 10/10 | Po1 auf SW2 aus, VLAN 20 fehlt auf SW1 | 5/10 | Po1 auf SW2 aus, Native VLAN 20 auf SW1 | 5/10 | 5/10 · 6/10 |
| 38 SNMPv3 | PASS | Instanz fehlt und falscher Teilbaum | FAIL | Falsche Diagnose und falscher Teilbaum | FAIL | – |
| 39 NETCONF | PASS | Falsches Ziel und falscher Wert | FAIL | Falsche Diagnose und falscher Schlüssel | FAIL | – |
| 40 SD-Access | 4/4 | Befund und Maßnahme falsch | 2/4 | Nachweis und Gegenprobe falsch | 2/4 | – |
| 41 SD-WAN | 4/4 | Befund und Maßnahme falsch | 2/4 | Nachweis und Gegenprobe falsch | 2/4 | – |
| 42 REST | 4/4 | Befund und Maßnahme falsch | 2/4 | Nachweis und Gegenprobe falsch | 2/4 | – |
| 43 Security Design | 4/4 | Befund und Maßnahme falsch | 2/4 | Nachweis und Gegenprobe falsch | 2/4 | – |
| 44 Zweigstelle | 9/9 | Nullroute und ACL 101 abgehängt | 7/9 | Nullroute und OSPF an E0/1 entfernt | 4/9 | 7/9 · 4/9 |
| 45 Partnernetz | 9/9 | Zusätzliche Exportfreigabe und Nullroute | 7/9 | Zusätzliche Exportfreigabe und Filter abgehängt | 7/9 | 7/9 · 8/9 |
| 46 Außenstelle | 7/7 | Loopback99 am Transit, Tunnel aus | 3/7 | Loopback99 am Transit, statische Hostroute | 3/7 | 3/7 · 3/7 |
| 47 Migration | 7/7 | Statische IPv4-Route, OSPFv3 an E0/0 entfernt | 3/7 | Statische IPv4-Route, OSPFv3 an E0/1 entfernt | 3/7 | 3/7 · 3/7 |
| 48 Übergabe | 12/12 | SLA-Zeitplan 7 und ACL-Bindung fehlen | 7/12 | SLA-Zeitplan 7 und Track 7 fehlen | 9/12 | 7/12 · 9/12 |

## Was an den Ausgaben entscheidend war

- **03 und 34** · Bei zu offenem AS-Pfadfilter meldete R1 auch das fremde Netz `198.51.100.0/24` an einen anderen Provider. In Lab 34 erschien das gesperrte Netz `10.1.18.0/24` wieder auf R4. Die fachlich gleichwertige Änderung der Sperrregel von Sequenz 5 auf 4 erreichte dagegen weiterhin 9/9. Die OSPF-Summe `10.1.16.0/23` blieb erreichbar.
- **10 und 29** · In 10 blieben die Ping-Ergebnisse trotz zusätzlicher Telnet- und UDP-Freigaben plausibel. In 29 zeigte die H2-Freigabe weiterhin 45 Treffer. Die fünf neuen Pakete trafen die davor eingefügte Sperre. Prüfe deshalb die erste passende Regel und den Zuwachs am Zähler.
- **17** · Unter VOICE zeigte die falsche Policy `Priority: 1% (20 kbps)`, die richtige `Priority: 20% (400 kbps)`. IOSv rückte die untergeordnete Policy im laufenden Zustand weiter ein. Beide Schreibweisen werden erkannt. Zähler einer Klasse belegen allein weder den DSCP eines einzelnen Pakets noch den garantierten Durchsatz.
- **18** · Die 19 Punkte setzen sich aus 3 Punkten im Grundlab, 2 lokal beantworteten Wissensfragen und je 7 Punkten für RSPAN und ERSPAN zusammen. Die Änderungen A und B betrafen nur das Grundlab. Es erreichte 3/3, 2/3 und 1/3. Die getrennten Spiegelungsmessungen und die Wissensantworten blieben gleich. Bei breiter Konsole zeigte IOSv den Cache als Tabelle. Die frühere Auswertung erkannte nur Einzelblöcke und vergab im korrekten Tabellenfall 18/19. Für die RSPAN-Gegenprobe wurden im Mitschnitt acht Kopien gezählt und während der Unterbrechung keine.
- **Aufbau** · Für Lab 16 wurden je 10 GiB RAM pro NX-OS-Leaf vorgesehen. In Lab 18 blieb H2 im Grundlab aus. In Lab 23 waren H10 und H20 während der PAT-Probe gestoppt. Geprüft wurden dort die Regeln am Edge-Router. In 08 und 23 wurde auf die tatsächliche NTP-Synchronisierung gewartet.

Die Prüfung umfasst die nummerierten Hauptlabs und die beschriebenen Varianten. Sie sagt nichts über jede mögliche Alternativlösung, weitere Ticketkombinationen oder die Prüfungsreife einer Person aus. Vollständige Gerätekonfigurationen und Zugangsdaten gehören nicht ins Prüfprotokoll.
