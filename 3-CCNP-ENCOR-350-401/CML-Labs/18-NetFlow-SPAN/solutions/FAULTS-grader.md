# Fehlerliste – Lab 18 – Flexible NetFlow, SPAN und RSPAN

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** Der Cache `show flow monitor MON cache` bleibt leer, obwohl Verkehr läuft. **Soll:** Eine Pingprobe steht sofort im Cache und wird später exportiert.
- **So findest du es:** `show flow monitor MON cache` ist leer. `show flow interface` zeigt den Monitor an keinem Interface.
- **Ursache:** Der Flow-Monitor ist auf keinem Interface aktiviert.
- **Fix:** `ip flow monitor MON input|output` am Interface Gi0/0 setzen.
- **Eingebaut:**

```diff
-  ip flow monitor MON input
-  ip flow monitor MON output
```

## Ticket 2 (R1)

- **Symptom:** Zwei TCP-Dienste desselben Servers erscheinen im Cache als ein einziger Flow. **Soll:** Verbindungen zu Port 80 und Port 443 ergeben zwei Einträge.
- **So findest du es:** `show flow record` zeigt keine `match transport`-Felder. Im Cache gibt es pro Host-Paar und Protokoll nur eine Zeile.
- **Ursache:** Der Record enthält keine Transport-Port-Key-Felder, daher werden alle Flows zwischen zwei Hosts zusammengefasst.
- **Fix:** `match transport source-port/destination-port` im Record ergänzen (Monitor-Zuordnung beachten: Record ändern geht nur ohne aktive Anwendung).
- **Eingebaut:**

```diff
-  match transport source-port
-  match transport destination-port
```

## Ticket 3 (R1)

- **Symptom:** Der Flow-Cache füllt sich, aber SRV bekommt keine NetFlow-Daten. Im Capture auf dem Link R1–SRV fehlt UDP 2055 an 10.20.20.10.
- **So findest du es:** `show flow exporter EXP` nennt als Destination 10.20.20.11, der Collector SRV hat aber 10.20.20.10. `show flow monitor MON cache` ist dagegen gefüllt.
- **Ursache:** Die Destination des Exporters zeigt auf 10.20.20.11 statt auf den Collector. Der Cache arbeitet, die Datensätze gehen an eine Adresse, die nicht antwortet.
- **Fix:** Destination auf 10.20.20.10 setzen. Ein Exporter, den ein aktiver Monitor nutzt, lässt sich oft nicht ändern: Monitor vom Interface lösen oder den Monitor neu aufbauen, dann wieder binden.
- **Eingebaut:**

```diff
-  destination 10.20.20.10
+  destination 10.20.20.11
```

## Ticket 4 (SW2, Papier)

- **Symptom:** ANA2 sieht nichts vom RSPAN-Verkehr von H2, lokales SPAN auf SW1 funktioniert.
- **So findest du es:** `show interfaces trunk` auf SW2 zeigt VLAN 999 nicht bei den erlaubten VLANs.
- **Ursache:** Das Remote-VLAN 999 ist am SW2-Trunk nicht erlaubt: Die gespiegelten Frames kommen nicht an.
- **Fix:** VLAN 999 in der Allowed-Liste ergänzen.
- **Eingebaut:**

```diff
- interface GigabitEthernet0/0
-  switchport trunk encapsulation dot1q
-  switchport mode trunk
-  switchport nonegotiate
-  switchport trunk allowed vlan 10,999
+ interface GigabitEthernet0/0
+  switchport trunk encapsulation dot1q
+  switchport mode trunk
+  switchport nonegotiate
+  switchport trunk allowed vlan 10
```

## Ticket 5 (SW1, Papier)

- **Symptom:** ANA1 sieht H1-Verkehr nicht, `show monitor session 1` zeigt ein anderes Ziel.
- **So findest du es:** `show monitor session 1` auf SW1 zeigt einen anderen Zielport als den, an dem ANA1 hängt.
- **Ursache:** Das SPAN-Ziel zeigt auf Gi1/3, ANA1 hängt aber an Gi1/2.
- **Fix:** Ziel-Port auf Gi1/2 setzen.
- **Eingebaut:**

```diff
- monitor session 1 destination interface GigabitEthernet1/2
+ monitor session 1 destination interface GigabitEthernet1/3
```
