# Fehlerliste – Lab 06 – Spanning Tree, MST und Schutzfunktionen

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (SW4)

- **Symptom:** SW4 folgt der Lastverteilung je MST-Instanz nicht. **Soll:** SW4 hat keine Boundary-Ports zu den anderen Switches des Campus.
- **So findest du es:** `show spanning-tree mst configuration` auf SW4 und SW1 vergleichen: Der Name unterscheidet sich (Groß- und Kleinschreibung zählt). `show spanning-tree mst configuration digest` zeigt bei unverändertem Mapping denselben Digest.
- **Ursache:** Der Region-Name auf SW4 weicht ab (case-sensitive), bei gleichem Digest: SW4 bildet eine eigene Region und alle VLANs hängen am IST.
- **Fix:** Name auf `ENCOR` korrigieren, Namen und Revision vergleichen, Mapping mit `show spanning-tree mst configuration digest` vergleichen.
- **Eingebaut:**

```diff
- name ENCOR
+ name Encor
```

## Ticket 2 (SW2)

- **Symptom:** Die Lastverteilung fehlt, Instanz 1 und Instanz 2 nutzen denselben Weg. **Soll:** SW2 ist Root für Instanz 2, SW1 bleibt Root für Instanz 1.
- **So findest du es:** `show spanning-tree mst 2` auf SW1 und SW2: SW1 ist Root für Instanz 2. Die Priorität von SW2 steht dort auf dem Standardwert.
- **Ursache:** Auf SW2 fehlt die Priorität 4096 für Instanz 2; SW1 hat dort 8192 und gewinnt.
- **Fix:** `spanning-tree mst 2 priority 4096` auf SW2 setzen.
- **Eingebaut:**

```diff
- spanning-tree mst 2 priority 4096
```

## Ticket 3 (SW3)

- **Symptom:** Seit der fremde Switch SW5 an SW3 hängt, hat sich die Root verschoben. **Soll:** Die Root entspricht wieder dem Plan, und ein fremder Switch an diesem Port kann sie nicht mehr beeinflussen.
- **So findest du es:** `show spanning-tree root` auf SW3 zeigt eine neue Root mit Priorität 0 über den Edge-Port. `show spanning-tree interface <Port> detail` zeigt, dass BPDU Guard nicht aktiv ist.
- **Ursache:** BPDU Guard fehlt am Edge-Port: SW5 (Priorität 0) darf BPDUs senden und wird Root.
- **Fix:** `spanning-tree bpduguard enable` am Port setzen (Port ggf. mit shut/no shut zurücksetzen).
- **Eingebaut:**

```diff
- interface GigabitEthernet1/1
-  switchport mode access
-  switchport access vlan 10
-  spanning-tree portfast
-  spanning-tree bpduguard enable
+ interface GigabitEthernet1/1
+  switchport mode access
+  switchport access vlan 10
+  spanning-tree portfast
```

