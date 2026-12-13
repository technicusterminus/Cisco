# Blindtest der Reparaturlabs 01–11

Am 13. Dezember 2026 habe ich in eigenen CML-Importen je einen Diagnoseweg geprüft. Ausgangspunkt waren Aufgabe, README, Diagnosehinweise und die CML-Notizen. Die Befunde stammen von laufenden Geräten. Die Startkonfigurationen und Musterlösungen blieben für die Diagnose geschlossen. Es liefen jeweils nur die für die Messung benötigten Knoten. Die Ergebnisse gelten für die genannten Tickets und Prüfstrecken.

| Lab und Ticket | Erstmessung und Eingrenzung | Eingriff und Gegenprobe |
|---|---|---|
| 01 · 1 | Auf R1 fehlte R2. Der Direktping von R2 gelang 2/2. Gi0/0 auf beiden Seiten in Area 0, Hello/Dead 3/12, Schlüssel-ID 1 und HMAC-SHA-256 gleich. Die Schlüsselwerte unterschieden sich. | Schlüssel auf R2 an R1 angeglichen. R1 sah 2.2.2.2 als FULL/DR und lernte 2.2.2.2/32 über 10.0.12.2 mit OSPF-Metrik 2. |
| 02 · 4 | R2 erreichte 2001:db8:ff::3 mit Quelle Lo0 bereits 5/5 über Gi0/0, Metrik 60. Am Direktlink meldete R2 Area 1, R3 Area 0. | R2 Gi0/1 auf Area 0 gesetzt. R3 wurde dort FULL, die /128 wechselte auf Gi0/1 mit Metrik 10. Ping erneut 5/5. EIGRP blieb auf R2 ohne Nachbarn. |
| 03 · 4 (IOL) | R4 hatte 198.51.100.0/24 direkt an Lo1, aber der BGP-Befehl `network` verwendete /25. Beide Provider waren an R4 verbunden. R1 fehlte das Präfix. | Ankündigung auf /24 berichtigt. R1 zeigte kurz `no best path`, anschließend AS-Pfad 65020 65100 als besten Pfad und die Route zu 198.51.100.1 über 10.13.0.2. Der zweite Kundenpfad blieb gemäß Ticket 1 gestört. |
| 04 · 3 | Nach dem Start von R3 erreichte R1 das SLA-Ziel 10.0.13.2 von Gi0/2 aus 3/3. Track 1 war Down, Rückgabecode Unknown, Startzeit `Pending trigger`. | Zeitplan für SLA 1 gestartet. Sechs Erfolge, null Fehler, Track Up und Next Hop in der Route-Map `[up]`. Die übrigen PBR-Fehler blieben aktiv. |
| 05 · 1 | SW1 zeigte Po1(SD), LACP und zwei suspendierte Ports. SW2 meldete Po1(SU) mit zwei gebündelten Ports im statischen Modus. | Auf SW2 die alte Kanalzuordnung gelöst und LACP passive gesetzt. Beide Seiten meldeten Po1(SU) mit zwei P. Temporäre VLAN-10-SVIs .251 und .252 erreichten sich 3/3, auch bei abgeschaltetem SW1 Gi0/0. Port wieder aktiviert, beide P bestätigt, SVIs entfernt. Kein Hosttest. |
| 06 · 1 und 2 | SW1 führte beide VLANs aktiv auf den Trunks. SW4 meldete `Bound(RSTP)` und Region `Encor`, SW1 `ENCOR`. Nach dem Namensabgleich entfiel die Grenze, beide Instanzen nutzten weiterhin SW1. | Auf SW2 die MST2-Priorität von 32768 auf 4096 gesetzt. SW1 und SW2 bestätigten MST1 bei SW1 (4097) und MST2 bei SW2 (4098). SW4 nutzte Gi0/0 bzw. Gi0/1 als Root-Port. |
| 07 · 1, 2 und 4 | Gi0/0 beidseitig aktiviert. R2 meldete DIFFVIP1 (.10 statt .1). Nach VIP-Abgleich war R1 Active. Bei abgeschaltetem Gi0/2 blieb R1 mit 105 vor R2 mit 100. | Decrement auf 20 gesetzt, R2 wurde Active und R1 Standby mit 90. Nach Rückkehr von Gi0/2 blieb R1 trotz 110 Standby. Mit Preemption übernahm R1 wieder. VLAN 20 blieb unverändert. |
| 08 · 1 | R1 ohne Referenz, Stratum 16. R2 erreichte R1 2/2, hatte aber Reach 0. | R1 als lokale Zeitquelle mit Stratum 3 eingerichtet. Um 20:45:01 CET erschien der Stern an 127.127.1.1. Um 21:00:13 blieb die Uhr noch in FREQ, um 21:00:22 meldete sie synchronized und CTRL. Keine Abnahme der Client-Synchronisation. |
| 09 · 4 | ISP hatte den Weg über 203.0.113.1, Ping zu 203.0.113.10 ergab 0/3. Die statische Zuordnung zeigte auf 172.16.0.11, SRV auf Gi0/0 hatte .10. | Nur das statische Ziel auf 172.16.0.10 berichtigt. Die TCP-Weiterleitung 8080 → 80 blieb erhalten. Der ISP erhielt zunächst 2/3, dann 3/3 Antworten. Die PCs waren nicht Teil dieser Messung. |
| 10 · 1 | OUTSIDE-IN an Gi0/1 eingehend. Vom R1-LAN-Interface zu 8.8.8.8 kamen 0/3 Antworten an, die erste Sperre stieg von 24 auf 27 Treffer. | Sperre an das Ende verschoben. IOSv ignorierte das zuerst versuchte Duplikat, daher abschließende Regel nach Entfernen der alten nochmals gesetzt. Echo Reply 3 Treffer bei 3/3 Antworten. Gegenrichtung von ISP Lo0 zu 192.168.10.1 ergab 0/3 und 3 Treffer auf der Sperre. Kein PC- oder HTTP-Test. |
| 11 · 4 und VTY-Zugang | R1-Konsole nach `enable` auf Level 15. Auf VTY 0 stand Idle EXEC auf `never`. Trotz abweichendem Listennamen kam `admin` von R2 bis `R1>`, dort war `show privilege` gesperrt. | Nach dem Setzen des Zeitlimits zeigte VTY 0 `00:05:00` für Idle EXEC. Nach Korrektur von Login-Liste, Bindung und EXEC-Definition blieb es bei `R1>`. Erst nach Lösen und Neubinden der EXEC-Liste bestätigte eine neue Sitzung Level 15. Kein Abwarten des Leerlaufabbruchs. |

## Nachtest 09 · Tickets 1 bis 3

Für diesen gezielten Nachtest liefen SW, PC1, PC2, R1 und ISP in einem frischen Import. Im ersten Lauf hatte IOSv die PAT-Regel schon mit `overload` angezeigt. Der neue Startstand enthält das Schlüsselwort explizit.

Beide PCs erreichten ihr Gateway, bei 8.8.8.8 zunächst jeweils 0/3. Auf R1 waren beide statischen Servereinträge sichtbar. Unter Inside stand nur Gi0/2. Nach Aufnahme von Gi0/0 blieb PC1 bei 0/3. ACL 1 erfasste 192.168.1.0/24. Nach der Korrektur auf 192.168.10.0/24 erreichten beide PCs das Ziel mit je 3/3. Die PAT-Regel blieb während der gesamten Messung unverändert.

```text
Pro   Inside global     Inside local       Outside local  Outside global
icmp  203.0.113.1:3     192.168.10.11:3    8.8.8.8:3      8.8.8.8:3
icmp  203.0.113.1:2     192.168.10.12:2    8.8.8.8:2      8.8.8.8:2
```

Die Identifier können bei einer Wiederholung anders ausfallen. Entscheidend sind zwei gleichzeitig sichtbare Zuordnungen und die erfolgreichen Antworten auf beiden PCs.
