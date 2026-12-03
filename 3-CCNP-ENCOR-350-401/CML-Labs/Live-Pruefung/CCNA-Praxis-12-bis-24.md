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
