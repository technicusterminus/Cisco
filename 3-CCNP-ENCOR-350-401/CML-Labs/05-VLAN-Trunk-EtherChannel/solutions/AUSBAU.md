# Lab 05 · Lösung zu Teil D

## Stufe 1

```
! SW1
lacp system-priority 4096
interface GigabitEthernet1/1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20
 channel-group 1 mode active
 no shutdown
interface GigabitEthernet0/1
 lacp port-priority 40000
interface Port-channel1
 lacp max-bundle 2
! SW2
interface GigabitEthernet0/2
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 99
 switchport trunk allowed vlan 10,20
 channel-group 1 mode passive
 no shutdown
interface Port-channel1
 lacp max-bundle 2
```

- **Ohne Vorgabe** haben alle Ports die Priorität 32768. Dann entscheidet die kleinere Portnummer, und Gi1/1 wartet.
- **Nur auf SW2 gesetzt** ändert sich nichts. Es zählen die Portprioritäten des Switches mit der **niedrigeren System-ID**, und das ist durch `lacp system-priority 4096` SW1.
- **Kabel 1 fällt aus:** Gi0/1 rückt nach. Kommt Kabel 1 zurück, hat es wieder die bessere Priorität. Beobachte, ob und wie schnell dein Image zurückwechselt.
- `lacp max-bundle` gehört auf beide Seiten, damit beide mit derselben Zahl von Plätzen rechnen.

## Stufe 2

```
! SW1 und SW2
interface Port-channel1
 port-channel min-links 2
```

| Zustand | Arbeitende Ports | Po1 | H1 erreicht H3 |
|---|---|---|---|
| alle Kabel in Ordnung | Gi0/0, Gi1/1 | up | ja |
| Kabel 1 aus | Gi0/1, Gi1/1 | up | ja |
| Kabel 1 und 2 aus | nur noch Kabel 3 | **down** | **nein** |

SW2 hängt hier nur an Po1. Mit `min-links 2` verlierst du die Verbindung ganz, statt mit halber Bandbreite weiterzuarbeiten. Sinnvoll ist die Einstellung, wenn ein **zweiter Weg** bereitsteht, den Spanning Tree oder das Routing nach dem Abschalten benutzt.

`max-bundle` begrenzt nach oben, `min-links` nach unten.

## Stufe 3

```
! SW1 (SW2 spiegelbildlich mit Gi0/3, Gi1/1, 10.0.0.2 und mode passive)
interface range GigabitEthernet1/2 - 3
 no switchport
 channel-group 3 mode active
 no shutdown
interface Port-channel3
 no switchport
 ip address 10.0.0.1 255.255.255.252
```

- Die Adresse steht am **Port-Channel**. Bündelst du zuerst, legt IOS Po3 als Layer-2-Interface an. Danach passen Port-Channel und umgestellte Mitglieder nicht zusammen, und die Ports werden nicht aufgenommen. Abhilfe: `channel-group` entfernen, `no interface Port-channel3`, richtige Reihenfolge.
- H1 und H3 liegen im selben VLAN. Ihr Verkehr bleibt auf Layer 2 über Po1. Po3 kennt keine VLANs.
- Der Ping nutzt **ein** Kabel. Gleiche Adressen ergeben denselben Hash.
- `RU` heißt geroutet und in Benutzung, `SU` geswitcht und in Benutzung.

## Diagnose

1. **Lokaler Unterschied auf SW1.** Gi0/1 erlaubt andere VLANs als Gi0/0. Änderung auf SW1, am besten am Port-Channel. Widerlegt wäre die Annahme, wenn `show interfaces trunk` für beide Ports dieselbe Liste zeigte.
2. **`on` gegen LACP.** SW1 bündelt ohne Aushandlung (Protokollspalte `-`), SW2 wartet auf LACP. SW1 auf `active` stellen. Der Zustand ist gefährlich: SW1 sieht ein Bündel, SW2 zwei einzelne Links. Widerlegt wäre die Annahme, wenn SW2 mit `show lacp neighbor` einen Partner sähe.
3. **Beide passive.** Niemand beginnt. Eine Seite auf `active` stellen. Widerlegt wäre die Annahme, wenn ein Switch das Flag `A` zeigte.
