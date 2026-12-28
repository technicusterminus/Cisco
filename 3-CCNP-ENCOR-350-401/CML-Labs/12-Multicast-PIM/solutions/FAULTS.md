# Fehlerliste – Lab 12 – Multicast mit IGMP und PIM Sparse Mode

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R3)

- **Symptom:** REC1 bekommt keine Pakete, REC2 schon. **Soll:** Ein Ping von SRC an 239.1.1.1 wird von 192.168.3.10 und 192.168.4.10 beantwortet.
- **So findest du es:** `show ip pim neighbor` auf R3 ist leer. `show ip pim interface` listet den Uplink nicht.
- **Ursache:** `ip pim sparse-mode` fehlt auf dem Uplink von R3.
- **Fix:** PIM auf R3 Gi0/0 aktivieren.
- **Eingebaut:**

```diff
- interface GigabitEthernet0/0
-  ip pim sparse-mode
+ interface GigabitEthernet0/0
```

## Ticket 2 (R4)

- **Symptom:** REC2 ist der Gruppe beigetreten und bekommt trotzdem nichts. **Soll:** REC2 antwortet auf den Ping von SRC an 239.1.1.1.
- **So findest du es:** `show ip pim rp mapping` auf R4 zeigt eine andere RP-Adresse als auf R2 und R3.
- **Ursache:** R4 kennt eine falsche RP-Adresse, sein (*,G)-Join geht ins Leere.
- **Fix:** RP-Adresse auf 10.255.0.2 korrigieren.
- **Eingebaut:**

```diff
- ip pim rp-address 10.255.0.2
+ ip pim rp-address 10.255.0.9
```

## Ticket 3 (R1)

- **Symptom:** SRC sendet, aber kein Router kennt die Quelle. **Soll:** R1 zeigt einen `(S,G)`-Eintrag.
- **So findest du es:** `show ip mroute` auf R1 zeigt keine `(S,G)`-Einträge. `show ip pim interface` listet das Quell-LAN Gi0/1 nicht.
- **Ursache:** Das Quell-LAN-Interface von R1 (Gi0/1) ist nicht PIM-aktiv: Der First-Hop-Router erkennt die Quelle nicht und sendet keine Register-Nachricht.
- **Fix:** PIM Sparse Mode auf R1 Gi0/1.
- **Eingebaut:**

```diff
- interface GigabitEthernet0/1
-  ip pim sparse-mode
+ interface GigabitEthernet0/1
```

## Ticket 4 (R2)

- **Symptom:** R2 leitet kein Multicast weiter, obwohl seine PIM-Nachbarn sichtbar sind. **Soll:** Ein Testbeitritt der Loopback0 von R2 (`ip igmp join-group 239.1.1.1`, danach entfernen) erzeugt einen Eintrag in `show ip mroute`.
- **So findest du es:** `show ip mroute` auf R2 meldet, dass Multicast-Routing nicht aktiv ist. In der Konfiguration fehlt `ip multicast-routing`.
- **Ursache:** `ip multicast-routing` fehlt auf R2: Der Router lässt keinen Multicast-Verkehr zu.
- **Fix:** Befehl global auf R2 setzen.
- **Eingebaut:**

```diff
- ip multicast-routing
```

