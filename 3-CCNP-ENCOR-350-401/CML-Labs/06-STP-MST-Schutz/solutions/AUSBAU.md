# Lab 06 · Lösung zu Teil D

## Stufe 1

```
! SW3
interface GigabitEthernet0/0
 spanning-tree mst 1 cost 50000
```

| Weg von SW3 zu SW1 (Instanz 1) | Vorher | Nachher |
|---|---|---|
| direkt, Gi0/0 | 20 000 | 50 000 |
| über SW2, Gi0/1 | 20 000 + 20 000 = 40 000 | 40 000 |
| über SW4, Gi0/2 | 20 000 + 20 000 = 40 000 | 40 000 |

- Der kleinste wirksame Wert ist **40 001**. Bei 40 000 sind alle drei Wege gleich teuer. Dann zählt die Bridge-ID des Senders, und SW1 hat mit Priorität 4096 die niedrigste. SW3 bliebe beim direkten Link.
- Zwischen SW2 und SW4 entscheidet dasselbe Kriterium: SW2 hat 8192, SW4 32768.
- Root Guard löst nicht aus. SW3 sendet keine bessere BPDU, er wählt nur einen anderen Weg zur selben Root. Gi0/0 wird Alternate.
- Instanz 2 rechnet mit eigenen Kosten und bleibt unverändert. `spanning-tree cost` ohne Instanz ist hier das falsche Werkzeug.

## Stufe 2

Zu Beginn gewinnt SW1 Gi0/2. Kosten und Sender-Bridge sind gleich, also entscheidet die **Port-ID des Senders**. Beide Ports haben Priorität 128, Gi0/2 hat die kleinere Nummer.

```
! SW1
interface GigabitEthernet0/3
 spanning-tree mst 1 port-priority 64
```

Auf SW4 bleibt derselbe Befehl wirkungslos: SW4 vergleicht die Port-ID, die **SW1 sendet**. Instanz 2 bleibt unberührt, weil die Priorität nur für Instanz 1 gilt.

Ein EtherChannel nutzt beide Kabel gleichzeitig und ist für zwei parallele Links meist die bessere Lösung. Die Portpriorität hilft, wenn Bündeln nicht möglich ist oder die Instanzen bewusst auf verschiedene Kabel sollen.

## Stufe 3

```
! b, am Port
interface GigabitEthernet1/1
 spanning-tree bpdufilter enable
! c und d, global (je nach Image mit dem Zusatz edge)
spanning-tree portfast bpdufilter default
```

| Versuch | Portzustand | Root (Instanz 0) | Grund |
|---|---|---|---|
| a | err-disabled | SW1 | Guard sieht die BPDU |
| b | **forwarding** | SW1 | Der Filter verwirft BPDUs, der Guard sieht nie eine |
| c | err-disabled | SW1 | Der globale Filter gibt beim Empfang einer BPDU auf, der Guard greift |
| d | normaler STP-Port | auf SW3 und SW4 **SW5**, auf SW1 und SW2 weiter **SW1** | Der Filter gibt auf, PortFast endet, SW5 nimmt mit Priorität 0 an der Wahl teil |

- **Zeile b** ist die gefährliche. Es sieht ruhig aus, weil Spanning Tree an diesem Port praktisch ausgeschaltet ist. Eine Schleife hinter dem Port bliebe unerkannt.
- **Zeile d** zeigt Root Guard bei der Arbeit. SW3 und SW4 melden die bessere BPDU nach oben, SW1 und SW2 sperren daraufhin ihre Ports Richtung Access (`show spanning-tree inconsistentports`). Die Distribution behält ihre Root, aber der Access-Bereich ist von ihr getrennt. H1 erreicht H2 noch über SW3–SW4. Instanz 1 und 2 haben in der Region weiterhin SW1 und SW2 als Root, denn SW5 gehört nicht zur Region.
- Für Büroanschlüsse: PortFast mit BPDU Guard, wie in Teil A. BPDU Filter am Port gehört nur an Übergänge, an denen du Spanning Tree bewusst trennst und eine Schleife baulich ausgeschlossen ist.

Zurückbauen: `no spanning-tree bpdufilter enable`, `no spanning-tree portfast bpdufilter default`, BPDU Guard prüfen, einen err-disabled Port mit `shutdown` und `no shutdown` zurückholen.
