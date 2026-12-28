# Fehlerliste – Lab 02 – EIGRP (Named Mode) und OSPFv3

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R2)

- **Symptom:** R2 hat keinen einzigen EIGRP-Nachbarn. **Soll:** Die Nachbarschaft R1–R2 steht.
- **So findest du es:** `show eigrp protocols` oder `show running-config | section router eigrp` auf R2: Die AS-Nummer in der address-family weicht von R1 und R3 ab.
- **Ursache:** AS-Nummer 101 statt 100 auf R2: EIGRP-Pakete mit anderer AS werden ignoriert.
- **Fix:** AS-Nummer auf R2 wieder auf 100 setzen.
- **Eingebaut:**

```diff
- autonomous-system 100
+ autonomous-system 101
```

## Ticket 2 (R1)

- **Symptom:** R1 und R3 sind direkt verbunden, werden aber keine EIGRP-Nachbarn. **Soll:** Die Nachbarschaft R1–R3 steht.
- **So findest du es:** Das Log auf R1 oder R3 meldet die Authentisierung. `show eigrp address-family ipv4 interfaces detail Gi0/1` zeigt den Authentisierungsmodus, die Passwörter vergleichst du in der Konfiguration.
- **Ursache:** Auf R1 Gi0/1 gilt ein anderes HMAC-Passwort als auf R3.
- **Fix:** Passwort auf R1 Gi0/1 an R3 angleichen.
- **Eingebaut:**

```diff
- af-interface GigabitEthernet0/1
-    no passive-interface
-    authentication mode hmac-sha-256 0 LabKey123
+ af-interface GigabitEthernet0/1
+    no passive-interface
+    authentication mode hmac-sha-256 0 FalschesPW
```

## Ticket 3 (R2)

- **Symptom:** R2 erreicht die Netze von R3 nur auf dem Umweg über R1. **Soll:** R2 und R3 sind direkte EIGRP-Nachbarn.
- **So findest du es:** `show eigrp address-family ipv4 interfaces` auf R2 listet Gi0/1 nicht. In der Konfiguration steht `passive-interface` unter `af-interface default`.
- **Ursache:** Interface Gi0/1 ist per `af-interface default` passiv und nicht freigegeben.
- **Fix:** `no passive-interface` unter `af-interface GigabitEthernet0/1` setzen.
- **Eingebaut:**

```diff
-   af-interface GigabitEthernet0/1
-    no passive-interface
+   af-interface GigabitEthernet0/1
```

## Ticket 4 (R2)

- **Symptom:** Im IPv6-Netz fehlt die OSPFv3-Nachbarschaft R2–R3. **Soll:** R2 erreicht 2001:db8:ff::3 auf dem direkten Weg.
- **So findest du es:** `show ospfv3 interface brief` auf R2 und R3: Gi0/1 steht auf beiden Seiten in einer anderen Area.
- **Ursache:** Area-Mismatch: R2 nutzt Area 1, R3 Area 0 auf demselben Link.
- **Fix:** Interface auf `ospfv3 1 ipv6 area 0` zurückstellen.
- **Eingebaut:**

```diff
- interface GigabitEthernet0/1
-  ospfv3 1 ipv6 area 0
+ interface GigabitEthernet0/1
+  ospfv3 1 ipv6 area 1
```

