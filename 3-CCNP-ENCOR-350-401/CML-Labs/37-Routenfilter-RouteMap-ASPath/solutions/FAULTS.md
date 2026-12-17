# Fehlerliste – Lab 37 – Routenfilter: Prefix-Lists, AS-Path-Filter, Route-Maps und Distribute-Lists an einem Standort mit zwei Providern

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** Die Session zu ISP-A ist Established, aber R1 lernt von ISP-A kein einziges Präfix, auch keine Default-Route.
- **So findest du es:** `show ip prefix-list detail BOGON-IN` auf R1 hat nur die beiden `deny`-Zeilen. `show ip bgp neighbors 10.0.12.2 received-routes` ist leer, wenn Soft-Reconfiguration fehlt; `show ip bgp summary` zeigt 0 Präfixe.
- **Ursache:** Jede Prefix-List endet mit einem stillen `deny`. Ohne die abschließende `permit`-Zeile verwirft die Liste alles, was nicht ausdrücklich erlaubt ist.
- **Fix:** `ip prefix-list BOGON-IN seq 15 permit 0.0.0.0/0 le 24`, danach `clear ip bgp 10.0.12.2 soft in`.
- **Eingebaut:**

```diff
-ip prefix-list BOGON-IN seq 15 permit 0.0.0.0/0 le 24
```

## Ticket 2 (R1)

- **Symptom:** Das Kundennetz 200.2.1.0/24 hinter ISP-B fehlt auf R1, 200.2.0.0/24 von ISP-B ist vorhanden.
- **So findest du es:** `show ip as-path-access-list 10` enthält nur `^65200$`. `show ip bgp regexp ^65200_` auf einem ungefilterten Stand zeigt das Kundennetz mit dem Pfad `65200 65201`.
- **Ursache:** `^65200$` passt nur auf einen Pfad, der aus genau einer AS besteht. Das Kundennetz hat zwei AS im Pfad und fällt heraus.
- **Fix:** `ip as-path access-list 10 permit ^65200_[0-9]+$` ergänzen, danach `clear ip bgp 10.0.13.2 soft in`.
- **Eingebaut:**

```diff
-ip as-path access-list 10 permit ^65200_[0-9]+$
```

## Ticket 3 (R1)

- **Symptom:** Nach der Reparatur von Ticket 1 kommen von ISP-A nur zwei Netze an, beide mit Ursprung AS 65300. Die Default-Route fehlt weiter.
- **So findest du es:** `show route-map ISPA-IN` zeigt nur die Sequenz 10. Ihre Treffer entsprechen genau den beiden Netzen aus AS 65300.
- **Ursache:** Eine Route-Map endet mit einem stillen `deny`. Ohne eine Sequenz ohne Bedingung verwirft sie alle Routen, die nicht zur Sequenz 10 passen.
- **Fix:** `route-map ISPA-IN permit 20` ohne `match`, danach `clear ip bgp 10.0.12.2 soft in`.
- **Eingebaut:**

```diff
-route-map ISPA-IN permit 20
```

## Ticket 4 (R1)

- **Symptom:** ISP-A meldet, dass dein AS ihm Netze von ISP-B anbietet.
- **So findest du es:** `show ip bgp neighbors 10.0.12.2 advertised-routes` auf R1 enthält Netze mit dem Pfad `65200`. `show running-config | section router bgp` zeigt die Filterliste nur am Nachbarn 10.0.13.2.
- **Ursache:** Der Filter gegen Transit hängt nur an ISP-B. Zu ISP-A gibt R1 alles weiter, was er von ISP-B gelernt hat.
- **Fix:** `neighbor 10.0.12.2 filter-list 1 out`, danach `clear ip bgp 10.0.12.2 soft out`.
- **Eingebaut:**

```diff
- neighbor 10.0.12.2 filter-list 1 out
```

## Ticket 5 (R1)

- **Symptom:** R4 kennt neben der Default-Route plötzlich zahlreiche externe Netze aus dem Internet.
- **So findest du es:** `show ip prefix-list DEFAULT-ONLY` nennt `0.0.0.0/0 le 32`. `show ip route eigrp` auf R4 enthält zahlreiche `D EX`-Routen.
- **Ursache:** `0.0.0.0/0 le 32` passt auf jedes Präfix. Die Distribute-List lässt deshalb alle redistribuierten BGP-Routen zu R4 durch statt nur der Default-Route.
- **Fix:** `no ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0 le 32` und anschließend `ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0` setzen.
- **Eingebaut:**

```diff
-ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0
+ip prefix-list DEFAULT-ONLY seq 5 permit 0.0.0.0/0 le 32
```

## Ticket 6 (R1)

- **Symptom:** Die EIGRP-Nachbarschaft zu R4 steht, trotzdem kennt R1 keine einzige Route mehr zu den Netzen hinter R4.
- **So findest du es:** `show ip prefix-list NO-MGMT` enthält nur die `deny`-Zeile. `show ip eigrp topology` auf R1 ist bis auf die eigenen Netze leer, obwohl der Nachbar steht.
- **Ursache:** Ohne die `permit`-Zeile verwirft die Prefix-List am Ende alles. `distribute-list in` lässt deshalb keine einzige Route von R4 in die Tabelle.
- **Fix:** `ip prefix-list NO-MGMT seq 10 permit 0.0.0.0/0 le 32`.
- **Eingebaut:**

```diff
-ip prefix-list NO-MGMT seq 10 permit 0.0.0.0/0 le 32
```
