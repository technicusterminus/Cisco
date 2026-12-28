# Fehlerliste – Lab 10 – ACLs und Control-Plane Policing

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** Seit der ACL am Edge erreicht das LAN 8.8.8.8 nicht mehr. **Soll:** Antworten auf eigene Pings kommen durch, Echo Requests vom ISP bleiben gesperrt, und die abschließende Sperre protokolliert.
- **So findest du es:** `show access-lists` zeigt steigende Treffer auf der ersten Zeile `deny ip any any`, alle anderen Zeilen bleiben bei 0.
- **Ursache:** Ein `deny ip any any` steht vor allen Permit-Zeilen und verwirft alles (Shadowing).
- **Fix:** IOSv kann die beiden gleichartigen Sperrregeln zusammenfassen. In der ACL nach `no 5` die abschließende Regel `50 deny ip any any log` sicherstellen. Mit `show ip access-lists OUTSIDE-IN` die Reihenfolge prüfen.
- **Eingebaut:**

```diff
-  10 permit icmp any any echo-reply
+  5 deny ip any any
+  10 permit icmp any any echo-reply
```

## Ticket 2 (R1)

- **Symptom:** SRV kann trotz `deny` ins LAN pingen. **Soll:** Der Ping von SRV ins LAN scheitert.
- **So findest du es:** `show ip interface` am DMZ-Interface zeigt die ACL als „Outgoing access list“. Gedacht ist sie für Verkehr, der aus der DMZ kommt.
- **Ursache:** Die ACL steht auf `out` statt `in`: Sie prüft nur Verkehr zur DMZ, nicht den, der aus ihr kommt.
- **Fix:** Richtung auf `in` stellen.
- **Eingebaut:**

```diff
- interface GigabitEthernet0/2
-  ip access-group DMZ-IN in
+ interface GigabitEthernet0/2
+  ip access-group DMZ-IN out
```

## Ticket 3 (R1)

- **Symptom:** R1 beantwortet Pings, die CoPP-Klasse `CM-ICMP` zählt aber nichts. **Soll:** Pings an R1 erhöhen den Zähler, eine Ping-Flut wird begrenzt.
- **So findest du es:** `show policy-map control-plane` zeigt bei CM-ICMP 0 Pakete. `show access-lists` zeigt in der zugehörigen ACL `permit udp`.
- **Ursache:** Die ACL für die CoPP-Klasse matcht UDP statt ICMP.
- **Fix:** Auf `permit icmp any any` korrigieren.
- **Eingebaut:**

```diff
- ip access-list extended ICMP-ACL
-  permit icmp any any
+ ip access-list extended ICMP-ACL
+  permit udp any any
```

## Ticket 4 (R1)

- **Symptom:** Telnet von PC1 auf R1 wird sofort getrennt, obwohl PC1 im Management-Netz liegt. **Soll:** PC1 sieht die Anmeldung.
- **So findest du es:** `show access-lists MGMT` zeigt bei jedem Telnet-Versuch Treffer auf dem impliziten Deny. Das erlaubte Netz in der ACL passt nicht zu PC1.
- **Ursache:** Die Standard-ACL MGMT erlaubt 192.168.1.0/24 statt 192.168.10.0/24; die vty-`access-class` verwirft PC1.
- **Fix:** ACL auf 192.168.10.0 0.0.0.255 korrigieren.
- **Eingebaut:**

```diff
-  permit 192.168.10.0 0.0.0.255
+  permit 192.168.1.0 0.0.0.255
```

## Ticket 5 (R1)

- **Symptom:** Ein Ping-Flut-Test gegen R1 wird nicht begrenzt. `show policy-map control-plane` meldet keine angewendete Policy, obwohl die Policy-Map COPP vollständig definiert ist.
- **So findest du es:** `show running-config | section control-plane` zeigt keine `service-policy`-Zeile. `show policy-map COPP` zeigt die Klassen ohne Zähler, `show policy-map control-plane` ist leer.
- **Ursache:** Die Policy-Map ist definiert, aber nie an die Control-Plane gebunden. Eine Policy-Map wirkt erst, wenn sie an einem Interface oder an `control-plane` hängt.
- **Fix:** `service-policy input COPP` im Konfigurationsmodus `control-plane` setzen.
- **Eingebaut:**

```diff
-  service-policy input COPP
```
