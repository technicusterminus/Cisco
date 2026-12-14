# Live-Prüfung der Reparaturtickets 13

Der Test in CML verwendete IOL-XE mit Ethernet-Ports. In dieser Variante waren die beiden Trägerinterfaces Ethernet0/2 zunächst administrativ abgeschaltet. Sie wurden vor den Transitprüfungen aktiviert. Die Tabelle enthält Lösungshinweise.

## Lab 13 · IOL-XE

| Ticket | Vor der Korrektur | Eingriff und Ergebnis |
|---|---|---|
| 1 | RED erreichte den Nachbarn 5/5. BLUE hatte zunächst keine Quelladresse und nach Aktivierung des Transits weiterhin 0/2. Beide Kundenports gehörten zu RED. | Ethernet0/1 BLUE zugewiesen und Adresse neu gesetzt. Beide Pings 5/5. Routingtabellen und CDP ordneten Ethernet0/0 CR1 und Ethernet0/1 CB1 zu. |
| 2 | Zum Transit 10.0.12.2 in RED 2/2, in BLUE 0/2. Auf R2 trug das BLUE-Subinterface VLAN 201. | Auf 200 korrigiert. Transit-Ping 3/3 und beide OSPF-Nachbarn über Ethernet0/2.100 und .200 FULL. |
| 3 | CB2 ohne Nachbar. R1 ohne Route zur zweiten BLUE-Site. | Auf R2 im BLUE-Prozess 10.2.2.0/30 ergänzt. CB2 FULL und CB1 zu 192.168.2.1 mit Quelle Loopback100 erfolgreich 3/3. |
| 4 | CR2 hatte die falsche Netzwerkangabe 192.168.22.0. CR1 zur zweiten Site 0/3. | Auf 192.168.2.0 korrigiert. R1 lernte zunächst in beiden VRFs nur 192.168.2.1/32. Nach Umstellen aller vier Lo100 auf OSPF-Punkt-zu-Punkt erschienen zwei getrennte /24-Routen über .100 bzw. .200. Beide Kunden-Pings 3/3. |

Die OSPF-Netztypangabe ist jetzt in beiden CML-Topologien hinterlegt. Die geänderte Reparaturdatei wurde zusätzlich mit sechs IOSv frisch importiert und gestartet.

### Nachtest mit IOSv

1. Die physischen Ports Gi0/2 waren auf beiden Routern administrativ aus. Nach der Aktivierung und der VRF-Korrektur auf R1 erreichten beide lokalen Pings 5/5. CDP zeigte CR1 an Gi0/0 und CB1 an Gi0/1.
2. Vor der Tag-Korrektur lieferte der Transit in RED 2/2 und in BLUE 0/2. Anschließend waren die Nachbarn auf beiden Subinterfaces FULL, BLUE erreichte 3/3.
3. Nach Einbindung des Kundenlinks war CB2 FULL. CB1 erreichte das entfernte LAN 3/3, während CR1 noch 0/3 lieferte.
4. Nach der letzten Reparatur standen beide Routen zu 192.168.2.0/24 direkt mit den importierten Loopback-Netztypen in den Tabellen. RED nutzte Gi0/2.100, BLUE Gi0/2.200. Beide Pings von Loopback100 erreichten 3/3.
