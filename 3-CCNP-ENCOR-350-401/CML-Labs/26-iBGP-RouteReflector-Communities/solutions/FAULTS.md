# Fehlerliste – Lab 26 – iBGP mit Route Reflector, Local Preference und Communities

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1, R3)

- **Symptom:** Die iBGP-Sitzung R1–R3 kommt nicht hoch, R1–R2 läuft. **Soll:** Beide Sitzungen zeigen eine Präfixzahl.
- **So findest du es:** Vergleiche die Neighbor-Konfiguration für R2 und R3 auf R1 (`show run | section bgp`): Bei R3 fehlt `update-source`. Auf R3 fehlt es ebenso. `debug ip bgp` zeigt Verbindungsversuche von 10.0.13.1 und 10.0.13.2, erwartet werden 10.255.0.1 und 10.255.0.3.
- **Ursache:** Auf beiden Seiten fehlt `update-source Loopback0`. Jede Seite baut die TCP-Verbindung von ihrer Link-Adresse auf, die Gegenseite kennt aber nur die Loopback als Nachbarn und verwirft den Versuch. Fehlt es nur auf einer Seite, kommt die Sitzung meist trotzdem hoch, weil die andere Seite von ihrer Loopback aus verbindet.
- **Fix:** Auf R1 `neighbor 10.255.0.3 update-source Loopback0`, auf R3 `neighbor 10.255.0.1 update-source Loopback0`.
- **Eingebaut:**

```diff
  ! R1
-  neighbor 10.255.0.3 update-source Loopback0
  ! R3
-  neighbor 10.255.0.1 update-source Loopback0
```

## Ticket 2 (R2)

- **Symptom:** R1 bekommt 198.51.100.0/24 von R2, kann die Route aber nicht nutzen, und auf R3 fehlt sie. **Soll:** R1 und R3 haben das Netz in der Routingtabelle.
- **So findest du es:** Vergleiche `show ip bgp 198.51.100.0` auf R1 und R3. Auf R1 ist 192.0.2.2 unerreichbar; R1 kann diesen ungültigen Pfad nicht als Best Path reflektieren. Nach der Korrektur ist das Präfix auf beiden sichtbar.
- **Ursache:** Der Next-Hop der eBGP-Routen (192.0.2.2) liegt nicht im IGP; ohne `next-hop-self` kann der RR/R3 ihn nicht auflösen.
- **Fix:** `next-hop-self` auf R2 Richtung R1.
- **Eingebaut:**

```diff
-  neighbor 10.255.0.1 next-hop-self
```

## Ticket 3 (R2)

- **Symptom:** Der Verkehr zu 203.0.113.0/24 verlässt das AS über ISP2. **Soll:** Alle Router bevorzugen ISP1.
- **So findest du es:** `show ip bgp 203.0.113.0` auf R2 zeigt beim direkt gelernten ISP1-Pfad Local Preference 50, beim ISP2-Pfad 100.
- **Ursache:** Local-Pref 50 auf den ISP1-Routen: Die ISP2-Route (Standard 100) gewinnt.
- **Fix:** `set local-preference 200` in `ISP1-IN` setzen. Auf R2 im EXEC-Modus `clear ip bgp 192.0.2.2 soft in` ausführen. Nach Konvergenz auf R1 den von R2 erhaltenen Best Path und auf R3 die Auswahl über den RR prüfen.
- **Eingebaut:**

```diff
-  set local-preference 200
+  set local-preference 50
```

## Ticket 4 (R1)

- **Symptom:** R2 setzt die Community 65001:100, auf R3 kommt sie nicht an. **Soll:** `show ip bgp community 65001:100` zeigt sie auch auf R3.
- **So findest du es:** `show ip bgp community 65001:100` auf R3 ist leer, auf R1 nicht. `show ip bgp neighbors 10.255.0.3 | include Community` auf R1 zeigt, dass keine Communities gesendet werden.
- **Ursache:** R1 sendet Communities nicht an R3 (`send-community` fehlt).
- **Fix:** `neighbor 10.255.0.3 send-community` auf R1.
- **Eingebaut:**

```diff
-  neighbor 10.255.0.3 send-community
```

## Ticket 5 (R3)

- **Symptom:** Die eBGP-Sitzung R3–ISP2 kommt nicht dauerhaft hoch. **Soll:** Sie bleibt stehen.
- **So findest du es:** Das Log auf R3 meldet „peer in wrong AS“. `show ip bgp summary` nennt bei ISP2 eine falsche AS.
- **Ursache:** Falsche AS-Nummer des Nachbarn auf R3.
- **Fix:** `remote-as 65200`.
- **Eingebaut:**

```diff
-  neighbor 192.0.2.6 remote-as 65200
+  neighbor 192.0.2.6 remote-as 65201
```

## Ticket 6 (R2)

- **Symptom:** R1 und R3 erreichen die Loopback 10.255.0.2 von R2 nicht, obwohl die Links stehen. **Soll:** 10.255.0.2 antwortet.
- **So findest du es:** `show ip route 10.255.0.2` auf R1 findet nichts. `show ip ospf interface brief` auf R2 listet die Loopback nicht.
- **Ursache:** Die OSPF-Wildcard 0.0.255.255 erfasst nur 10.0.x.x: Die Loopback 10.255.0.2 liegt nicht im Prozess.
- **Fix:** Wildcard 0.255.255.255 oder eigenes `network` für die Loopback.
- **Eingebaut:**

```diff
-  network 10.0.0.0 0.255.255.255 area 0
+  network 10.0.0.0 0.0.255.255 area 0
```

