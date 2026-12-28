# Fehlerliste – Lab 27 – Redistribution zwischen OSPF und EIGRP mit Tags und Filtern

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R2)

- **Symptom:** R4 lernt über R2 keine OSPF-Netze. **Soll:** 10.1.0.0/24 kommt auch von R2.
- **So findest du es:** `show ip route` auf R4 zeigt die OSPF-Netze nicht über R2. `show ip eigrp topology` auf R2 meldet sie mit unendlicher Metrik, weil kein `metric` beim `redistribute` steht.
- **Ursache:** Beim Einspeisen in EIGRP fehlt die Seed-Metrik: Die Routen haben eine unendliche Metrik und werden nicht übernommen.
- **Fix:** Metrik angeben (`metric 10000 100 255 1 1500`) oder `default-metric` setzen.
- **Eingebaut:**

```diff
-  redistribute ospf 1 metric 10000 100 255 1 1500 route-map O2E
+  redistribute ospf 1 route-map O2E
```

## Ticket 2 (R3)

- **Symptom:** R1 nimmt für 10.4.0.0/24 den Weg über R3. **Soll:** R2 ist der Hauptweg, R3 die Reserve.
- **So findest du es:** Vergleiche auf R1 in `show ip ospf database external 10.4.0.0` die Metriken der beiden ASBRs.
- **Ursache:** R3 bietet E2-Metrik 10 und unterbietet damit R2 (20).
- **Fix:** Auf R3 in `route-map E2O permit 20` die Metrik auf 100 setzen. Nach Konvergenz muss R1 wieder R2 wählen.
- **Eingebaut:**

```diff
-  set metric 100
+  set metric 10
```

## Ticket 3 (R3)

- **Symptom:** R3 gibt 10.1.0.0/24 als externe Route nach OSPF, obwohl das Netz aus OSPF stammt. **Soll:** Diese LSA von R3 verschwindet, 10.4.0.0/24 exportiert R3 weiterhin.
- **So findest du es:** `show ip ospf database external 10.1.0.0` auf R3 zeigt die eigene Typ-5-LSA mit Tag 2. Die Route-Map E2O auf R3 enthält keine Zeile `match tag 1`.
- **Ursache:** Der Filter erkennt den Tag 1 nicht: Aus OSPF stammende, in EIGRP gesehene Routen werden von R3 erneut nach OSPF gegeben.
- **Fix:** Auf R3 in `route-map E2O deny 10` mit `no match tag 9` den alten Wert entfernen und `match tag 1` setzen. Nach Konvergenz darf die eigene externe LSA für 10.1.0.0 nicht mehr erscheinen.
- **Eingebaut:**

```diff
- route-map E2O deny 10
-  match tag 1
+ route-map E2O deny 10
+  match tag 9
```

## Ticket 4 (R2)

- **Symptom:** R1 lernt 10.4.1.0/24, obwohl das Netz lokal bleiben soll. **Soll:** Die Route fehlt auf R1, 10.4.0.0/24 bleibt.
- **So findest du es:** `show ip route 10.4.1.0` auf R1 zeigt die Route. `show ip prefix-list` auf R2 nennt ein anderes Netz.
- **Ursache:** Die Prefix-Liste enthält das falsche Netz (10.4.2.0/24); 10.4.1.0/24 wird nicht gefiltert.
- **Fix:** Prefix auf 10.4.1.0/24 korrigieren.
- **Eingebaut:**

```diff
- ip prefix-list LOCAL-ONLY seq 5 permit 10.4.1.0/24
+ ip prefix-list LOCAL-ONLY seq 5 permit 10.4.2.0/24
```

## Ticket 5 (R4)

- **Symptom:** R3 und R4 werden keine EIGRP-Nachbarn. **Soll:** Die Nachbarschaft steht.
- **So findest du es:** `show ip eigrp neighbors` auf R4 listet R3 nicht. `show ip eigrp interfaces` auf R4 zeigt den Link zu R3 nicht.
- **Ursache:** Der Link R3–R4 ist auf R4 nicht im EIGRP-Prozess (`network` fehlt).
- **Fix:** `network 10.0.34.0 0.0.0.3` auf R4.
- **Eingebaut:**

```diff
-  network 10.0.34.0 0.0.0.3
```

## Ticket 6 (R3)

- **Symptom:** R1 und R3 werden keine OSPF-Nachbarn. **Soll:** Die Nachbarschaft steht, R1 kennt die Loopback von R3, und R1–R2 bleibt unverändert.
- **So findest du es:** Das Log meldet „Mismatched Area ID“. `show ip ospf interface brief` auf R1 und R3 zeigt für den Link verschiedene Areas.
- **Ursache:** Der Link liegt auf R3 in Area 1, auf R1 in Area 0.
- **Fix:** Area 0 auf R3.
- **Eingebaut:**

```diff
-  network 10.0.13.0 0.0.0.3 area 0
+  network 10.0.13.0 0.0.0.3 area 1
```

