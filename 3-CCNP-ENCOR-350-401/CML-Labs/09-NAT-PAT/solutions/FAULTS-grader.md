# Fehlerliste – Lab 09 – NAT und PAT

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** PC1 und PC2 erreichen 8.8.8.8 nicht, auf R1 entstehen für sie keine Übersetzungen. Dahinter stecken zwei Fehler, Ticket 1 und Ticket 2. **Soll:** `show ip nat statistics` passt zum Netzplan.
- **So findest du es:** `show ip nat translations` ist leer. `show ip nat statistics` listet bei „Inside interfaces“ nichts oder nicht Gi0/0.
- **Ursache:** Am LAN-Interface fehlt `ip nat inside`: Pakete werden nicht übersetzt.
- **Fix:** `ip nat inside` auf Gi0/0 setzen.
- **Eingebaut:**

```diff
- interface GigabitEthernet0/0
-  ip nat inside
+ interface GigabitEthernet0/0
```

## Ticket 2 (R1)

- **Symptom:** Der erste Fehler ist behoben, für die PCs entstehen weiterhin keine Übersetzungen. **Soll:** PC1 erreicht 8.8.8.8 und steht in `show ip nat translations`.
- **So findest du es:** `show ip nat statistics` zeigt die Interfaces richtig. `show access-lists` zeigt bei der NAT-ACL keine Treffer, weil das Netz nicht zum LAN passt.
- **Ursache:** Die ACL für PAT beschreibt 192.168.1.0/24, das LAN ist aber 192.168.10.0/24.
- **Fix:** ACL auf das richtige Subnetz korrigieren.
- **Eingebaut:**

```diff
- access-list 1 permit 192.168.10.0 0.0.0.255
+ access-list 1 permit 192.168.1.0 0.0.0.255
```

## Ticket 3 (R1)

- **Symptom:** PC1 kommt raus, PC2 danach nicht mehr; `show ip nat statistics` zeigt Misses.
- **So findest du es:** `show ip nat statistics` zeigt steigende Misses. `show running-config | include ip nat inside source` endet ohne `overload`.
- **Ursache:** Ohne `overload` kann die einzige Adresse des Pools SINGLE nur einem Host zugeordnet werden (1:1).
- **Fix:** Die Bindung mit `no ip nat inside source list 1 pool SINGLE` lösen, `no ip nat pool SINGLE` ausführen und `ip nat inside source list 1 interface GigabitEthernet0/1 overload` setzen.
- **Eingebaut:**

```diff
- ip nat inside source list 1 interface GigabitEthernet0/1 overload
+ ip nat pool SINGLE 203.0.113.17 203.0.113.17 netmask 255.255.255.0
+ ip nat inside source list 1 pool SINGLE
```

## Ticket 4 (R1)

- **Symptom:** Der ISP erreicht den Server unter 203.0.113.10 nicht. **Soll:** Der Ping geht, die separate TCP-Weiterleitung funktioniert weiter.
- **So findest du es:** `show ip nat translations` zeigt die statische Zuordnung auf .11. Ein Ping von R1 auf 172.16.0.11 bleibt ohne Antwort.
- **Ursache:** Das statische NAT zeigt auf eine nicht vorhandene innere Adresse (172.16.0.11).
- **Fix:** Innere Adresse auf 172.16.0.10 korrigieren.
- **Eingebaut:**

```diff
- ip nat inside source static 172.16.0.10 203.0.113.10
+ ip nat inside source static 172.16.0.11 203.0.113.10
```
