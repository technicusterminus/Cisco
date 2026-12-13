# Fehlerliste – Lab 37 – Route-Maps: Match-Logik, Sequenzen und Prefix-Listen bei der Redistribution

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** R2 kennt 10.50.0.0/16 als externe OSPF-Route. Laut Vorgabe 2 dürfen aus diesem Block nur /24 und /25 ins OSPF.
- **So findest du es:** `show ip ospf database external 10.50.0.0` auf R2 nennt R1 als Absender. `show ip prefix-list P50` auf R1 nennt nur `le 25`, kein `ge`.
- **Ursache:** Ohne `ge` beginnt der Längenbereich bei der Länge des Präfixes selbst, hier /16. Damit passt auch 10.50.0.0/16.
- **Fix:** `ip prefix-list P50 seq 5 permit 10.50.0.0/16 ge 24 le 25` auf R1.
- **Eingebaut:**

```diff
-ip prefix-list P50 seq 5 permit 10.50.0.0/16 ge 24 le 25
+ip prefix-list P50 seq 5 permit 10.50.0.0/16 le 25
```

## Ticket 2 (R1)

- **Symptom:** R2 kennt 192.168.100.0/24 als `O E1` mit Metrik 11. Das Netz soll R1 nicht verlassen.
- **So findest du es:** `show route-map STATIC-TO-OSPF` auf R1: Sequenz 10 enthält nur noch `match tag 7`. `show ip route 192.168.100.0` auf R1 nennt Tag 7.
- **Ursache:** Aus der UND-Bedingung (Prefix-Liste und Tag) ist eine reine Tag-Bedingung geworden. Jede statische Route mit Tag 7 passt, auch 192.168.100.0/24.
- **Fix:** In Sequenz 10 wieder `match ip address prefix-list P50` ergänzen.
- **Eingebaut:**

```diff
- match ip address prefix-list P50
```

## Ticket 3 (R1)

- **Symptom:** Weder R2 noch R3 kennen 172.16.1.0/24 und 172.16.2.0/24. Auf R1 sind Loopback1 und Loopback2 `up/up`.

Prüfe auf R1, welche Route-Maps es gibt und welche an der Redistribution hängt. Belege die Reparatur mit `show ip ospf database external 172.16.1.0` auf R2.
- **So findest du es:** `show running-config | section router ospf` auf R1 nennt `CONN-TO-OPSF`. `show route-map` kennt nur `CONN-TO-OSPF` und `STATIC-TO-OSPF`, eine Route-Map `CONN-TO-OPSF` gibt es nicht.
- **Ursache:** Die Redistribution verweist auf eine Route-Map, die es nicht gibt (Tippfehler). IOS meldet das nicht, sondern verteilt dann gar nichts.
- **Fix:** Unter `router ospf 1`: `no redistribute connected subnets route-map CONN-TO-OPSF`, dann `redistribute connected subnets route-map CONN-TO-OSPF`.
- **Eingebaut:**

```diff
- redistribute connected subnets route-map CONN-TO-OSPF
+ redistribute connected subnets route-map CONN-TO-OPSF
```

## Ticket 4 (R1)

- **Symptom:** Auf R2 erscheint 10.50.2.0/25 als `O E2` mit Metrik 30, 10.50.1.0/24 dagegen als `O E1`. Beide sollen E1 sein.
- **So findest du es:** `show route-map STATIC-TO-OSPF` auf R1: Sequenz 20 setzt keinen Metriktyp. `show ip ospf database external 10.50.2.0` auf R2 nennt `Metric Type: 2`.
- **Ursache:** `set`-Befehle gelten nur für die Sequenz, in der sie stehen. Sequenz 20 übernimmt nichts aus Sequenz 10, ohne eigenen Metriktyp gilt der Standard E2.
- **Fix:** In Sequenz 20 `set metric-type type-1` ergänzen.
- **Eingebaut:**

```diff
- set metric-type type-1
```

## Ticket 5 (R3)

- **Symptom:** R3 hat keine 10.50-Netze in der Routing-Tabelle, dafür 172.16.1.0/24 und 172.16.2.0/24. Auf R2 ist alles wie vorgesehen.
- **So findest du es:** `show route-map R3-IN` auf R3 nennt `match tag 200`. `show ip ospf database external` auf R3 enthält alle vier LSAs, die Routing-Tabelle aber nur die 172.16-Netze.
- **Ursache:** Der lokale Filter prüft den falschen Tag und entfernt die statischen Netze (Tag 200) statt der Loopbacks (Tag 100).
- **Fix:** In `R3-IN` Sequenz 10: `no match tag 200`, `match tag 100`, danach `clear ip route *`.
- **Eingebaut:**

```diff
- match tag 100
+ match tag 200
```
