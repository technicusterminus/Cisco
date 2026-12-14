# Fehlerliste – Lab 27 – Redistribution zwischen OSPF und EIGRP mit Tags und Filtern

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R2)

- **Symptom:** R4 lernt über R2 keine OSPF-Routen; `show ip route` auf R4 zeigt 10.1.0.0/24 nur (falls überhaupt) über R3.
- **So findest du es:** `show ip route` auf R4 zeigt die OSPF-Netze nicht über R2. `show ip eigrp topology` auf R2 meldet sie mit unendlicher Metrik, weil kein `metric` beim `redistribute` steht.
- **Ursache:** Beim Einspeisen in EIGRP fehlt die Seed-Metrik: Die Routen haben eine unendliche Metrik und werden nicht übernommen.
- **Fix:** Metrik angeben (`metric 10000 100 255 1 1500`) oder `default-metric` setzen.
- **Eingebaut:**

```diff
-  redistribute ospf 1 metric 10000 100 255 1 1500 route-map O2E
+  redistribute ospf 1 route-map O2E
```

## Ticket 2 (R3)

- **Symptom:** Nach Ticket 6 wählt R1 für 10.4.0.0/24 den Weg über R3, obwohl R2 bevorzugt sein soll. Vergleiche beide externen LSAs und prüfe die Metriken aus der Vorgabe.
- **So findest du es:** Vergleiche auf R1 in `show ip ospf database external 10.4.0.0` die Metriken der beiden ASBRs.
- **Ursache:** R3 bietet E2-Metrik 10 und unterbietet damit R2 (20).
- **Fix:** Auf R3 in `route-map E2O permit 20` die Metrik auf 100 setzen. Nach Konvergenz muss R1 wieder R2 wählen.
- **Eingebaut:**

```diff
-  set metric 100
+  set metric 10
```

## Ticket 3 (R3)

- **Symptom:** Vor Ticket 6 lernt R3 das OSPF-Netz 10.1.0.0/24 aus EIGRP und erzeugt selbst eine externe OSPF-LSA dafür. Vergleiche die Tags in Routingtabelle und LSDB auf R3. Prüfe, dass 10.4.0.0/24 weiterhin exportiert wird.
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

- **Symptom:** R1 lernt 10.4.1.0/24, obwohl das Netz lokal bleiben sollte.
- **So findest du es:** `show ip route 10.4.1.0` auf R1 zeigt die Route. `show ip prefix-list` auf R2 nennt ein anderes Netz.
- **Ursache:** Die Prefix-Liste enthält das falsche Netz (10.4.2.0/24); 10.4.1.0/24 wird nicht gefiltert.
- **Fix:** Prefix auf 10.4.1.0/24 korrigieren.
- **Eingebaut:**

```diff
- ip prefix-list LOCAL-ONLY seq 5 permit 10.4.1.0/24
+ ip prefix-list LOCAL-ONLY seq 5 permit 10.4.2.0/24
```

## Ticket 5 (R4)

- **Symptom:** R3 und R4 haben keine EIGRP-Nachbarschaft; R4 erreicht OSPF-Netze nur über R2.
- **So findest du es:** `show ip eigrp neighbors` auf R4 listet R3 nicht. `show ip eigrp interfaces` auf R4 zeigt den Link zu R3 nicht.
- **Ursache:** Der Link R3–R4 ist auf R4 nicht im EIGRP-Prozess (`network` fehlt).
- **Fix:** `network 10.0.34.0 0.0.0.3` auf R4.
- **Eingebaut:**

```diff
-  network 10.0.34.0 0.0.0.3
```

## Ticket 6 (R3)

- **Symptom:** R1 und R3 bilden keine OSPF-Nachbarschaft; im Log `Mismatched Area ID`/hängt in `INIT`.
- **So findest du es:** Das Log meldet „Mismatched Area ID“. `show ip ospf interface brief` auf R1 und R3 zeigt für den Link verschiedene Areas.
- **Ursache:** Der Link liegt auf R3 in Area 1, auf R1 in Area 0.
- **Fix:** Area 0 auf R3.
- **Eingebaut:**

```diff
-  network 10.0.13.0 0.0.0.3 area 0
+  network 10.0.13.0 0.0.0.3 area 1
```

