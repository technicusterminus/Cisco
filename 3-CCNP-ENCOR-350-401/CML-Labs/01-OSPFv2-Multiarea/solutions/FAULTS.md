# Fehlerliste – Lab 01 – OSPFv2 Multi-Area

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** R1 und R2 werden keine OSPF-Nachbarn, Area 0 ist getrennt. **Soll:** Die Nachbarschaft steht auf `FULL`.
- **So findest du es:** `show ip ospf interface Gi0/0` zeigt auf beiden Seiten Authentisierung mit Key-Chain. `debug ip ospf adj` meldet dann „Mismatched Authentication Key“.
- **Ursache:** Die SHA-256-Schlüssel der Key-Chain unterscheiden sich (Authentifizierungsfehler, Hello wird verworfen).
- **Fix:** Key-String auf R1 an R2 angleichen, Nachbarschaft prüfen.
- **Eingebaut:**

```diff
- key-string LabKey123
+ key-string LabKey999
```

## Ticket 2 (R3)

- **Symptom:** Auf dem gemeinsamen LAN fehlt R3 als Nachbar. **Soll:** R2 und R3 sind Nachbarn. R4 hat einen eigenen Fehler.
- **So findest du es:** Prüfe mit `show ip ospf interface Gi0/0`, ob Hellos gesendet werden. Ein passives Interface kann in der Kurzansicht weiterhin erscheinen.
- **Ursache:** `passive-interface default` ohne Ausnahme: R3 sendet auf Gi0/0 keine Hellos.
- **Fix:** `no passive-interface GigabitEthernet0/0` unter `router ospf 1`.
- **Eingebaut:**

```diff
- no passive-interface GigabitEthernet0/0
```

## Ticket 3 (R2)

- **Symptom:** R1 sieht vier einzelne /24 von 10.1.16.0 bis 10.1.19.0. **Soll:** R1 sieht dafür nur 10.1.16.0/22.
- **So findest du es:** `show ip ospf database summary` auf R1 zeigt die vier /24 einzeln. Vergleiche die `area range` auf R2 mit den tatsächlichen Netzen: 10.1.16.0/22 umfasst 16 bis 19.
- **Ursache:** Die `area range` beschreibt ein falsches Netz (10.1.20.0/22) und greift nicht.
- **Fix:** Range auf 10.1.16.0 255.255.252.0 korrigieren.
- **Eingebaut:**

```diff
- area 1 range 10.1.16.0 255.255.252.0
+ area 1 range 10.1.20.0 255.255.252.0
```

## Ticket 4 (R4)

- **Symptom:** R2 und R3 sehen sich, R4 fehlt auf dem gemeinsamen LAN. **Soll:** R4 ist mit DR und BDR `FULL`.
- **So findest du es:** `show ip ospf interface Gi0/0` auf R4 und auf dem Nachbarn vergleichen: Die Zeile „Timer intervals configured, Hello …, Dead …“ unterscheidet sich.
- **Ursache:** Hello-Intervall 5 s auf R4 passt nicht zu den anderen (10 s): Hello-Parameter-Mismatch.
- **Fix:** Zuerst R3 als DR bestätigen. Dann auf R4 Gi0/0 kurz mit `shutdown` deaktivieren, `no ip ospf hello-interval` setzen und mit `no shutdown` aktivieren. Eine höhere OSPF-Priorität verdrängt keinen bereits gewählten DR.
- **Eingebaut:**

```diff
- ip ospf 1 area 1
-  ip ospf priority 100
+ ip ospf 1 area 1
+  ip ospf priority 100
+  ip ospf hello-interval 5
```

