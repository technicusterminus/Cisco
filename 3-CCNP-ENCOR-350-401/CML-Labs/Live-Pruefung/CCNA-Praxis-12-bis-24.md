# CCNA-Perspektive auf die CML-Reparaturübungen

## 12 · Multicast mit PIM

**Frischer Lauf am 3. Dezember 2026, Ticket 4.** R2 zeigte drei FULL-Nachbarn in OSPF und zwei PIM-Nachbarn auf Gi0/0 und Gi0/2. Bei ausgeschaltetem globalem Multicast-Routing meldete `show ip mroute 239.1.1.1` „Group 239.1.1.1 not found“. Dieselbe Meldung blieb nach dem Einschalten zunächst bestehen. Die offenen Tickets am Empfängerpfad verhindern, dass ein entfernter Join die lokale Reparatur zuverlässig bestätigt.

Ein vorübergehender lokaler Beitritt auf R2 Loopback0 lieferte den unabhängigen Kontrollreiz. IGMP zeigte Gruppe 239.1.1.1 auf Loopback0 mit Reporter 10.255.0.2. Die Multicast-Tabelle enthielt jetzt `(*, 239.1.1.1), RP 10.255.0.2, flags: SJCL` und `Loopback0, Forward/Sparse`. Der Testbeitritt wurde entfernt. Tickets 1–3 sowie die Ende-zu-Ende-Zustellung an REC1 und REC2 bleiben in diesem Durchgang offen.

## 13 · VRF-Lite

**Frischer Lauf am 3. Dezember 2026, Ticket 1.** R1 erreichte 10.1.1.2 in RED mit 5/5 Antworten. Für dieselbe Zieladresse meldete BLUE „VRF BLUE does not have a usable source address“. Gi0/1 war RED zugeordnet. Die Aufgabenformulierung verlangte zuvor eine bestimmte Overlap-Logmeldung; der Zustand war direkt anhand der beiden VRF-Pings sichtbar.

Beim Wechsel von Gi0/1 zu BLUE meldete IOS, dass es die IPv4-Adresse entfernt hatte. Nach dem erneuten Setzen der dokumentierten Adresse antworteten sowohl BLUE als auch die unabhängige RED-Kontrolle mit 5/5. Die Probe belegt die getrennten Zugänge zur ersten Kundenseite. Tickets 2–4 und die Ende-zu-Ende-Erreichbarkeit der zweiten Kundenseite bleiben offen.

## 14 · GRE und IPsec

**Frischer Lauf am 3. Dezember 2026, Ticket 3.** Auf beiden CEs zeigte Tunnel0 up/up. CE1 führte als Ziel 203.0.113.11. CE2 nannte als eigene physische Tunnelquelle 203.0.113.1 und als Ziel 198.51.100.1. Die gegenseitigen Pings auf die tatsächlichen physischen Adressen gelangen jeweils 5/5. Auf CE1 gab es weder einen OSPF-Nachbarn noch einen IPv4-ISAKMP-Eintrag.

Nach Korrektur des Tunnelziels auf CE1 zeigte die Schnittstelle 203.0.113.1. Drei von drei Pings auf die innere Tunneladresse 172.16.0.2 kamen zurück. Unmittelbar darauf blieb die IPv4-ISAKMP-Tabelle leer. Für den Verschlüsselungsnachweis fehlen hier die ESP-/IPsec-Zähler bzw. eine Paketprobe. Tickets 1, 2, 4 und 5 wurden nicht vollständig repariert oder verifiziert.

## 15 · LISP

**Frischer Lauf am 3. Dezember 2026, Eingrenzung zu Tickets 2 und 4.** H1 erreichte sein Gateway 192.168.1.1 mit 3/3 Antworten. Von xTR1 erreichte dagegen keiner von fünf Pings mit Quelle 10.0.1.1 den MSMR 10.0.99.1. Die direkte Abfrage der Zielroute meldete „Subnet not in table“. Der MSMR zeigte SITE1 und SITE2 mit „never/no“. Auf xTR1 war der ITR aktiviert, der ETR deaktiviert. Die operative Resolver-Adresse war bereits 10.0.99.1.

Vor dem standortübergreifenden Ping enthielt der Map-Cache den statischen Eintrag 0.0.0.0/0. Nach explizitem Setzen derselben Resolver-Adresse und fünf unbeantworteten Pings von H1 zu H2 erschien zusätzlich 192.168.2.10/32 mit „incomplete“. Das ist weder eine erfolgreiche SITE2-Auflösung noch eine negative Map-Reply. Die korrigierte Ticketfrage verlangt deshalb zuerst den Transporttest und unterscheidet die Cache-Zustände. Ticket 4 ist damit eingegrenzt. Ein fehlender Standorteintrag im Cache allein belegt keine fehlende Resolver-Konfiguration.

**Zweiter frischer Import, Ticket 2.** Nach Start der drei Transportgeräte erreichte xTR1 den CORE, den MSMR mit RLOC-Quelle 10.0.1.1 und der MSMR den Rückweg jeweils mit 5/5. Die Default-Routen waren wirksam. Der fehlgeschlagene Ping des ersten Laufs erwies sich damit als ungeeignet, einen dauerhaften Underlay-Fehler abzuleiten. SITE1 und SITE2 standen anfangs weiterhin auf „never/no“. Auf xTR1 zeigte die LISP-Ausgabe ITR enabled, ETR disabled. Nach Aktivieren des ETR erschien für SITE1 das Ergebnis `yes# 10.0.1.1 192.168.1.0/24`; das Zeichen # bezeichnet die Registrierung über zuverlässigen Transport. SITE2 blieb „never/no“. Zwei vorübergehend gesetzte /32-Routen wurden vor der abschließenden Abfrage entfernt. Ticket 2 ist damit belegt, ein vollständiger Reparaturbeleg für Tickets 1, 3 und 4 sowie der Ende-zu-Ende-Ping bleiben offen.

## 16 · VXLAN auf NX-OS

**Aktuelle Ressourcenprüfung vom 3. Dezember 2026.** Der CML-Controller besitzt einen Compute-Host mit 17.955.102.720 Bytes physischem Speicher (16,72 GiB). Das installierte NX-OS 9300v 10.5.3.F hat keine abweichende Image-RAM-Einstellung und verwendet die Gerätevorgabe von 12.288 MiB pro Leaf. Zusammen mit zwei IOSv à 512 MiB verlangt der vollständige Aufbau 25.600 MiB (25 GiB) Gast-RAM. Die End-to-End-Prüfung der beiden Hosts über zwei Leafs ist auf diesem Controller offen. Die Laboranleitung nennt die im Controller hinterlegten RAM-Vorgaben.

**Frischer Einzelstart von LEAF2.** Ohne andere laufende VMs und bei 14,89 GiB gemeldetem freiem RAM blieb der unveränderte Leaf mindestens 201 Sekunden im Zustand QUEUED. CML zählte null Sekunden STARTED und BOOTED. Der Compute-Host meldete READY und die Systemprüfung war erfolgreich. Die eigenen Lab-Ereignisse nannten keinen konkreten Ablehnungsgrund. Die von Cisco dokumentierte RAM-Startgrenze von 80 % ist eine plausible Erklärung: Die gemessenen 1,55 GiB Hostbelegung plus 12 GiB nominale Gastgröße entsprechen rund 81 % des physischen Speichers. Der wartende Start wurde abgebrochen und die eigene Instanz entfernt. Für Tickets 1–4 liegen weder neue NX-OS-Show-Ausgaben noch ein VTEP-Paketbeleg vor. [Cisco CML 2.9 Release Notes](https://developer.cisco.com/docs/modeling-labs/2-9/cml-release-notes/)

## 17 · QoS mit MQC

**Frischer Lauf am 3. Dezember 2026.** Vier Tickets auf demselben importierten Reparaturstand in der Reihenfolge 2 → 3 → 1 → 4, mit IOSv 15.9(3)M10. Messpunkte waren R1, der Link SW–R1 und der Link R1–R2. H1 und H3 sendeten je Probe fünf 100-Byte-Echo-Requests zu 10.0.20.10 mit ToS 184.

| Ticket | Beobachtung vor der Reparatur | Gegenprobe nach der Reparatur |
|---|---|---|
| 2 · WAN-Bindung | Auf Gi0/1 blieb die Ausgabe von `show policy-map interface gi0/1` leer. Auf Gi0/0 war WAN ausgehend gebunden. | Gi0/1 zeigte `Service-policy output: WAN` mit der Child-Policy QUEUE. |
| 3 · Shaping-Rate | Der aktive Parent zeigte `target shape rate 20000` Bit/s. | `target shape rate 2000000` Bit/s. Die Voice-Zuteilung stieg von 4 auf 400 kbit/s. |
| 1 · Klassifizierung | Fünf H1-Requests passierten beide Messpunkte mit DSCP 46. VOICE blieb bei 0 Paketen. | Dieselbe H1-Probe erhöhte VOICE auf 5 Pakete und 570 Bytes. |
| 4 · Gastmarkierung | Fünf H3-Requests erhöhten VOICE von 5 auf 10. | Von zehn Requests am LAN trugen alle DSCP 46. Am WAN trugen alle fünf H1-Requests DSCP 46 und alle fünf H3-Requests DSCP 0. VOICE stieg von 10 auf 15, beide Hosts erhielten fünf Antworten. |

Die abschließende Voice-Probe ergab null LLQ-Überschreitungen. Queueing unter Überlast, WRED und der Gast-Policer aus Teil A wurden in diesem Reparaturlauf nicht gemessen. Auf dem Reparaturstand enthielt die Gast-Klasse eine Markierungsaktion. Die Policer-Verifikation gehört zum Bauauftrag.

**Frühere Aufzeichnung.** [QoS-Paketprobe](QoS-Paketprobe.json) dokumentiert ebenfalls fünf EF-Requests je Quelle und dieselben DSCP-Werte auf beiden Links. Die unabhängige neue Messung steht in der Tabelle oben.

## 18 · Flexible NetFlow und SPAN

**Frischer Lauf am 3. Dezember 2026, Ticket 1.** H1 erreichte SRV bereits vor der Reparatur (3/5 beim ersten Ping). R1 zeigte keine Monitorbindung und meldete „Flow Monitor: 'MON' has no cache“. Nach der Bindung am LAN-Eingang zeigte der Cache für H1 10.10.10.11 → SRV 10.20.20.10, Protokoll 1, insgesamt zehn Pakete und 1.000 Bytes. Der Record enthielt Adressen und Protokoll; die Portschlüssel aus Ticket 2 fehlten.

Nach dem Inaktivitätsintervall von 15 s zeigte `show flow monitor MON statistics` einen hinzugefügten, einen abgelaufenen und null aktuelle Einträge. Auf R1–SRV wurde unabhängig ein Paket von 10.20.20.1 an 10.20.20.10 mit UDP-Zielport 2055 und NetFlow-Version 9 erfasst, einschließlich Daten-Template 256 und zugehörigem Datenrecord. IOSv meldete beim zuvor dokumentierten `show flow exporter EXP statistics` „Ambiguous command“. Der Guide nutzt die geprüfte Monitorstatistik zusammen mit dem Linkmitschnitt.

Ticket 2 wurde eingegrenzt, nicht repariert. Tickets 3 und 4 sind ausdrücklich Papieraufgaben und wurden nicht ausgeführt.

## 19 · Programmierbarkeit und EEM

**Erster frischer Lauf am 3. Dezember 2026, Ticket 5.** CSR1 meldete Track 1 Down, SLA-Rückgabecode Timeout, null Erfolge und sieben Fehler. Fünf ICMP-Echos sowohl an 10.0.12.2 als auch an 2.2.2.2 blieben unbeantwortet. Während dieser Probe war R2 noch im Startvorgang. Später zeigten R2 Gi0/0 und Lo0 jeweils up/up, CSR1 Gi2 ebenfalls up/up. Auf CSR1 war 2.2.2.2/32 statisch über 10.0.12.2 eingetragen. Diese erste Probe isoliert keine Ursache. Im Guide muss R2 deshalb vor der Messung bereits den IOS-Prompt und seine aktiven Interfaces zeigen. Tickets 1–4 sind hier offen.

**Zweiter frischer Import, Ticket 5 nach abgeschlossenem R2-Start.** Beide gewöhnlichen Pings von CSR1 erhielten 5/5 Antworten, Track 1 blieb Down/Timeout. Die SLA-Konfiguration nannte `2.2.2.2/Loopback0` als Ziel/Quelle und zehn Sekunden Intervall. Der Ping von CSR1 mit Quelle 1.1.1.1 erhielt 0/5, der Rücktest von R2 mit Quelle 2.2.2.2 nach 1.1.1.1 ebenfalls 0/5. Auf R2 fehlten sowohl die Route zu 1.1.1.1 als auch eine Default-Route. Gi0/0 hatte keine gebundene IPv4-ACL. Damit ist das fehlende Routing zurück zur SLA-Quelle eingegrenzt. Der folgende Kontrolllauf prüft die Auswirkung der Rückroute.

**Dritter Import, isoliertes Routerpaar.** R2 hatte eine Default-Route mit Next-Hop 10.0.12.11 konfiguriert; sie erschien nicht in der aktiven Routingtabelle. Vor der Reparatur blieb der Ping mit SLA-Quelle bei 0/5, Track 1 meldete Down/Timeout. Nach Ersetzen des Next-Hops durch den direkt angeschlossenen CSR1 (10.0.12.1) erschien die aktive Default-Route. Der Rücktest von 2.2.2.2 nach 1.1.1.1 und der Ping von CSR1 mit SLA-Quelle gelangen jeweils 5/5. Beim nächsten Messintervall meldete der SLA-Rückgabecode OK, 1 ms RTT und Track 1 Up. Ticket 5 ist damit vollständig belegt.

## 23 · Campus-Edge-Capstone

**Erster frischer Lauf am 3. Dezember 2026, Ticket 7.** SW1 zeigte `Po1(SD) LACP Gi0/2(s) Gi0/3(s)`. SW2 zeigte gleichzeitig `Po1(SU)` mit zwei (P)-Ports und ohne Verhandlungsprotokoll. Die Portkonfiguration bestätigte auf SW1 zweimal `mode active` und auf SW2 zweimal `mode on`. Auf SW2 waren VLAN 10 und 20 auf Po1 zugelassen. Das einseitige SU auf SW2 wäre bei einer Prüfung allein auf diesem Gerät ein falscher Erfolgsbefund.

IOSvL2 quittierte `no channel-group 1` im Interfacebereich auf SW2 mit „Incomplete command“. Der anschließende Versuch eines Protokollwechsels wurde abgewiesen. Diese Probe belegt die Ursache und den fortbestehenden Fehler. Die neun übrigen Tickets wurden nicht durchgespielt.

**Zweiter frischer Import mit SW1 und SW2.** Auf SW2 akzeptierte IOSvL2 unter den beiden Mitgliedsports die vollständige Negation `no channel-group 1 mode on` und danach LACP. Auf beiden Switches standen anschließend `Po1(SU) LACP Gi0/2(P) Gi0/3(P)` und beide LACP-Partnerports. Ticket 7 ist für den Link damit belegt.

Eine getrennte VLAN-Gegenprobe zeigte eine zusätzliche Starthürde. Auf SW1 fehlten VLAN 10 und 20 in `show vlan brief`. Po1 erlaubte beide VLANs, führte bei „allowed and active“ jedoch `none`. SW2 führte beide VLANs aktiv. Nach dem Anlegen von VLAN 10 und 20 auf SW1 zeigten dort die lokale VLAN-Tabelle und die aktive Po1-Liste ebenfalls beide VLANs. Eine unabhängige Einzelprüfung nach Anpassung des SW1-Reparaturstarts bestätigte nach frischem Boot VTP Transparent, VLAN 10 (V10) und VLAN 20 (V20) aktiv. Gi0/1 führte beide VLANs als „allowed and active“, Gi0/0 weiterhin nur VLAN 10. Damit bleibt das separate Trunk-Ticket erhalten. Für die übrigen neun Tickets liegt aus diesem Durchgang kein vollständiger Reparaturnachweis vor.

## 24 · WAN-Overlay-Capstone

**Frischer Lauf am 3. Dezember 2026, Ticket 1.** R1 erreichte seinen physischen ISP-Nachbarn 198.51.100.2 mit 5/5 Antworten. Für denselben Nachbarn zeigte R1 remote AS 65010 und Idle. Der ISP führte lokal AS 65000 und erwartete für R1 AS 65001. Auf dem ISP erschien die Notification 2/2 „peer in wrong AS“.

Nach der Korrektur auf R1 änderte sich die erwartete AS auf 65000. Die erste Ausgabe war noch Idle; die spätere Gegenprobe zeigte Established und ein empfangenes Präfix. Das bestätigt die Sitzung. Welches Transportpräfix über die weiteren Filter ankommt, ist Gegenstand der nachfolgenden Tickets. Tickets 2–9 bleiben hier offen.

## Vergleich mit den früheren Bauproben

Die [früheren Funktionsproben](Funktionsproben.json) prüften überwiegend vorbereitete Bauzustände. Die Ergebnisse beantworten jeweils eine engere Frage als eine vollständige Reparatur.

| Lab | Frühere Beobachtung |
|---|---|
| 12 | R2 zeigte einen PIM-Nachbarn. |
| 13 | Die erwartete entfernte RED-Route fehlte im Erstlauf. |
| 14 | CE1 zeigte einen FULL-Nachbarn über Tunnel0. |
| 15 | Der MSMR meldete eine Registrierung. Die Quelldatei stuft das als Teilbefund ein. |
| 16 | Im frühen Funktionslauf blieb die Auswertung offen. |
| 18 | SW1 zeigte die Quelle einer SPAN-Sitzung. |
| 19 | Erst- und Kontrolllauf der automatischen Funktionsprobe blieben offen. |
| 23 | Auf SW1 erschien Po1 im Zustand SU. |
| 24 | Die BGP-Tabelle von R1 enthielt 203.0.113.0/30. |
