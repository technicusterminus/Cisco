# Fehlerliste – Lab 09 – NAT und PAT

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** Weder PC1 noch PC2 erreichen den ISP, es fehlen die ICMP-Übersetzungen für beide PCs.
- **So findest du es:** Die statische Serverzuordnung kann schon vor dem Test sichtbar sein. `show ip nat statistics` listet bei „Inside interfaces“ nichts oder nicht Gi0/0.
- **Ursache:** Am LAN-Interface fehlt `ip nat inside`: Pakete werden nicht übersetzt.
- **Fix:** `ip nat inside` auf Gi0/0 setzen.
- **Eingebaut:**

```diff
- interface GigabitEthernet0/0
-  ip nat inside
+ interface GigabitEthernet0/0
```

## Ticket 2 (R1)

- **Symptom:** Dasselbe Bild trotz korrektem Interface-Setup: keine dynamische Übersetzung für die PCs. Beim ISP kann ein Echo mit privater Quelladresse ankommen, für die ihm der Rückweg fehlt.
- **So findest du es:** `show ip nat statistics` zeigt die Interfaces richtig. `show access-lists` zeigt bei der NAT-ACL keine Treffer, weil das Netz nicht zum LAN passt.
- **Ursache:** Die ACL für PAT beschreibt 192.168.1.0/24, das LAN ist aber 192.168.10.0/24.
- **Fix:** ACL auf das richtige Subnetz korrigieren.
- **Eingebaut:**

```diff
- access-list 1 permit 192.168.10.0 0.0.0.255
+ access-list 1 permit 192.168.1.0 0.0.0.255
```

## Ticket 3 (R1) – Gegenprobe

- **Erwartung:** Nach Ticket 1 und 2 erreichen beide PCs 8.8.8.8. Die vorhandene PAT-Regel enthält bereits `overload`.
- **Beleg:** Pinge kurz nacheinander von beiden PCs. Suche sofort in `show ip nat translations` nach ICMP-Einträgen für 192.168.10.11 und .12. Beide verwenden außen 203.0.113.1. Die übersetzten ICMP-Identifier trennen die Antworten bei gleichem Ziel.
- **Entscheidung:** Sind beide Zuordnungen und Antworten vorhanden, bleibt die Regel unverändert. Ein Miss beim Anlegen einer Übersetzung allein beweist keinen Ausfall.

## Ticket 4 (R1)

- **Symptom:** Der ISP erreicht 203.0.113.10 (Server) nicht, `show ip nat translations` zeigt die Zuordnung zu .11.
- **So findest du es:** `show ip nat translations` zeigt die statische Zuordnung auf .11. Ein Ping von R1 auf 172.16.0.11 bleibt ohne Antwort.
- **Ursache:** Das statische NAT zeigt auf eine nicht vorhandene innere Adresse (172.16.0.11).
- **Fix:** Innere Adresse auf 172.16.0.10 korrigieren.
- **Eingebaut:**

```diff
- ip nat inside source static 172.16.0.10 203.0.113.10
+ ip nat inside source static 172.16.0.11 203.0.113.10
```

