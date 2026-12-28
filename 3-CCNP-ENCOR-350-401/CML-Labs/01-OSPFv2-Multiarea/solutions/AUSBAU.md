# Lab 01 · Lösung zu Teil D

## Stufe 1

```
! R1
interface GigabitEthernet0/1
 ip ospf network point-to-point
 ip ospf authentication key-chain OSPFKEY
 ip ospf 1 area 0
! R2
interface GigabitEthernet0/2
 ip ospf network point-to-point
 ip ospf authentication key-chain OSPFKEY
 ip ospf 1 area 0
! R1 bis R4
router ospf 1
 auto-cost reference-bandwidth 100000
```

Damit beide Nachbarschaften `FULL/  -` zeigen, auch an Link 1 auf beiden Seiten `ip ospf network point-to-point` setzen.

| Zustand | Rechnung auf R1 für 10.1.234.0/24 | Metrik |
|---|---|---|
| vorher | 1 + 1 | 2 |
| nur R1 umgestellt | 100 + 1 | 101 |
| alle umgestellt | 100 + 100 | 200 |

Jeder Router trägt **seine eigenen** Kosten in sein Router-LSA ein. Mit gemischter Referenz entstehen Summen, die niemand geplant hat, und Router können Wege wählen, die nur auf dem Papier billiger sind. Die Routing-Tabelle zeigt am Ende zwei Next Hops, 10.0.12.2 und 10.0.12.6. OSPF nutzt gleich teure Wege ohne weitere Konfiguration.

**Typischer Fehler:** `bandwidth` am Interface zu ändern. Das wirkt zwar auf die Kosten, aber auch auf EIGRP und QoS.

## Stufe 2

```
! R1
interface GigabitEthernet0/1
 ip ospf cost 200
! R2
interface GigabitEthernet0/2
 ip ospf cost 200
```

- Nur R1 geändert: R1 sendet über Link 1, R2 verteilt weiter auf **beide** Links. Der Rückweg folgt den Kosten auf R2.
- E1 rechnet die internen Kosten mit: 20 + 200 = **220** im Normalbetrieb, 20 + 300 = **320** beim Ausfall von Link 1.
- E2 zeigt in beiden Fällen **20**. Den Unterschied sieht man dann nur in der `forward metric` von `show ip route 198.51.100.0`.

## Stufe 3

1. An Link 1 auf **beiden** Seiten `ip ospf cost 1000` setzen. Link 2 ist mit 200 jetzt billiger.
2. Auf R1 und R2 prüfen, dass kein Ziel mehr über Link 1 läuft: `show ip route ospf | include 10.0.12.2` auf R1, `… 10.0.12.1` auf R2. Dazu die Paketrate mit `show interfaces Gi0/0 | include rate`.
3. Link 1 abschalten, warten, einschalten.
4. Warten, bis die Nachbarschaft FULL ist. Dann die `cost`-Zeile auf beiden Seiten entfernen.

Beim direkten Abschalten müssen beide Router den Ausfall erst bemerken. Fällt nur eine Seite aus und bleibt der Port gegenüber oben, sendet der andere Router bis zum Ablauf des Dead-Timers ins Leere. Beim Ableiten bleiben während der Umstellung immer beide Wege benutzbar.

`max-metric router-lsa` ist hier zu grob: Es leert den ganzen Router, nicht einen einzelnen Link.
