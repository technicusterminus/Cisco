# CCNA-Perspektive auf die CML-Reparaturübungen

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

## 12 · Multicast mit PIM

**Frischer Lauf am 3. Dezember 2026, Ticket 4.** R2 zeigte drei FULL-Nachbarn in OSPF und zwei PIM-Nachbarn auf Gi0/0 und Gi0/2. Bei ausgeschaltetem globalem Multicast-Routing meldete `show ip mroute 239.1.1.1` „Group 239.1.1.1 not found“. Dieselbe Meldung blieb nach dem Einschalten zunächst bestehen. Die offenen Tickets am Empfängerpfad verhindern, dass ein entfernter Join die lokale Reparatur zuverlässig bestätigt.

Ein vorübergehender lokaler Beitritt auf R2 Loopback0 lieferte den unabhängigen Kontrollreiz. IGMP zeigte Gruppe 239.1.1.1 auf Loopback0 mit Reporter 10.255.0.2. Die Multicast-Tabelle enthielt jetzt `(*, 239.1.1.1), RP 10.255.0.2, flags: SJCL` und `Loopback0, Forward/Sparse`. Der Testbeitritt wurde entfernt. Tickets 1–3 sowie die Ende-zu-Ende-Zustellung an REC1 und REC2 bleiben in diesem Durchgang offen.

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

## 13 · VRF-Lite

**Frischer Lauf am 3. Dezember 2026, Ticket 1.** R1 erreichte 10.1.1.2 in RED mit 5/5 Antworten. Für dieselbe Zieladresse meldete BLUE „VRF BLUE does not have a usable source address“. Gi0/1 war RED zugeordnet. Die Aufgabenformulierung verlangte zuvor eine bestimmte Overlap-Logmeldung; der Zustand war direkt anhand der beiden VRF-Pings sichtbar.

Beim Wechsel von Gi0/1 zu BLUE meldete IOS, dass es die IPv4-Adresse entfernt hatte. Nach dem erneuten Setzen der dokumentierten Adresse antworteten sowohl BLUE als auch die unabhängige RED-Kontrolle mit 5/5. Die Probe belegt die getrennten Zugänge zur ersten Kundenseite. Tickets 2–4 und die Ende-zu-Ende-Erreichbarkeit der zweiten Kundenseite bleiben offen.

## 14 · GRE und IPsec

**Frischer Lauf am 3. Dezember 2026, Ticket 3.** Auf beiden CEs zeigte Tunnel0 up/up. CE1 führte als Ziel 203.0.113.11. CE2 nannte als eigene physische Tunnelquelle 203.0.113.1 und als Ziel 198.51.100.1. Die gegenseitigen Pings auf die tatsächlichen physischen Adressen gelangen jeweils 5/5. Auf CE1 gab es weder einen OSPF-Nachbarn noch einen IPv4-ISAKMP-Eintrag.

Nach Korrektur des Tunnelziels auf CE1 zeigte die Schnittstelle 203.0.113.1. Drei von drei Pings auf die innere Tunneladresse 172.16.0.2 kamen zurück. Unmittelbar darauf blieb die IPv4-ISAKMP-Tabelle leer. Für den Verschlüsselungsnachweis fehlen hier die ESP-/IPsec-Zähler bzw. eine Paketprobe. Tickets 1, 2, 4 und 5 wurden nicht vollständig repariert oder verifiziert.

## 15 · LISP

**Frischer Lauf am 3. Dezember 2026, Eingrenzung zu Tickets 2 und 4.** H1 erreichte sein Gateway 192.168.1.1 mit 3/3 Antworten. Von xTR1 erreichte dagegen keiner von fünf Pings mit Quelle 10.0.1.1 den MSMR 10.0.99.1. Die direkte Abfrage der Zielroute meldete „Subnet not in table“. Der MSMR zeigte SITE1 und SITE2 mit „never/no“. Auf xTR1 war der ITR aktiviert, der ETR deaktiviert. Die operative Resolver-Adresse war bereits 10.0.99.1.

Vor dem standortübergreifenden Ping enthielt der Map-Cache den statischen Eintrag 0.0.0.0/0. Nach explizitem Setzen derselben Resolver-Adresse und fünf unbeantworteten Pings von H1 zu H2 erschien zusätzlich 192.168.2.10/32 mit „incomplete“. Das ist weder eine erfolgreiche SITE2-Auflösung noch eine negative Map-Reply. Die korrigierte Ticketfrage verlangt deshalb zuerst den Transporttest und unterscheidet die Cache-Zustände. Für die vier Tickets steht der vollständige Reparaturnachweis noch aus.

## 18 · Flexible NetFlow und SPAN

**Frischer Lauf am 3. Dezember 2026, Ticket 1.** H1 erreichte SRV bereits vor der Reparatur (3/5 beim ersten Ping). R1 zeigte keine Monitorbindung und meldete „Flow Monitor: 'MON' has no cache“. Nach der Bindung am LAN-Eingang zeigte der Cache für H1 10.10.10.11 → SRV 10.20.20.10, Protokoll 1, insgesamt zehn Pakete und 1.000 Bytes. Der Record enthielt Adressen und Protokoll; die Portschlüssel aus Ticket 2 fehlten.

Nach dem Inaktivitätsintervall von 15 s zeigte `show flow monitor MON statistics` einen hinzugefügten, einen abgelaufenen und null aktuelle Einträge. Auf R1–SRV wurde unabhängig ein Paket von 10.20.20.1 an 10.20.20.10 mit UDP-Zielport 2055 und NetFlow-Version 9 erfasst, einschließlich Daten-Template 256 und zugehörigem Datenrecord. IOSv meldete beim zuvor dokumentierten `show flow exporter EXP statistics` „Ambiguous command“. Der Guide nutzt die geprüfte Monitorstatistik zusammen mit dem Linkmitschnitt.

Ticket 2 wurde eingegrenzt, nicht repariert. Tickets 3 und 4 sind ausdrücklich Papieraufgaben und wurden nicht ausgeführt.
