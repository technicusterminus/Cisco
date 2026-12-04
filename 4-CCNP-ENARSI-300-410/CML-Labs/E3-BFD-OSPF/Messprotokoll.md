# E3 · BFD und OSPF am 2. Dezember 2026

CML 2.9.1+build.7, CSR1000v 17.03.08a. Separate Testinstanz aus E3 auf Stand 034b683. Der Controller erwartete die Startkonfiguration unter `iosxe_config.txt`. Die OSPF-Baseline wurde aus den mitgelieferten Lösungen übernommen.

## Messmethode

In jedem Lauf erhielt nur der CML-Link SW–R2 100 % Paketverlust. Ausgangspunkt der Zeitangabe ist die Mitte zwischen Versand und Bestätigung des CML-API-Aufrufs. Das Ende ist der IOS-Zeitstempel der OSPF-Down-Meldung für R2 auf R1. Vor jedem Eingriff wurde die R1-Uhr mit dem lokalen monotonen Zeitgeber abgeglichen. Die angegebene zeitliche Auflösung berücksichtigt die halben Laufzeiten von Uhrabfrage und API-Aufruf. Den exakten Zeitpunkt des ersten verworfenen Pakets erfasst diese Methode nicht.

| Lauf | BFD auf Gi1 | OSPF-Restzeit vor Eingriff | Zeit bis zur Meldung | Zeitliche Auflösung |
|---|---|---|---:|---:|
| 1 | aus | 00:00:39 | 39,459 s | ca, ±0,140 s |
| 2 | ein, Echo aktiv | 00:00:35 | 0,922 s | ca, ±0,125 s |
| 3 | nur auf dem Direktlink deaktiviert | 00:00:38 | 40,038 s | ca, ±0,110 s |
| 4 | ein, Echo explizit deaktiviert | 00:00:31 | 0,709 s | ca, ±0,110 s |

## Originalmeldungen auf R1

### Lauf 1

```text
*Dec  2 19:57:25.312: %OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on GigabitEthernet1 from FULL to DOWN, Neighbor Down: Dead timer expired
```

### Lauf 2

```text
*Dec  2 19:57:44.118: %BFDFSM-6-BFD_SESS_DOWN: BFD-SYSLOG: BFD session ld:4098 handle:2,is going Down Reason: ECHO FAILURE
*Dec  2 19:57:44.119: %OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on GigabitEthernet1 from FULL to DOWN, Neighbor Down: BFD node down
```

### Lauf 3

```text
*Dec  2 19:58:35.005: %OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on GigabitEthernet1 from FULL to DOWN, Neighbor Down: Dead timer expired
*Dec  2 19:58:35.005: %OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on GigabitEthernet1 from FULL to DOWN, Neighbor Down: Dead timer expired
```

### Zusatzlauf ohne Echo

```text
*Dec  2 19:59:30.860: %BFDFSM-6-BFD_SESS_DOWN: BFD-SYSLOG: BFD session ld:4100 handle:2,is going Down Reason: DETECT TIMER EXPIRED
*Dec  2 19:59:30.861: %OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on GigabitEthernet1 from FULL to DOWN, Neighbor Down: BFD node down
```

Gi1 auf R1 blieb up/up. R3 blieb auf Gi2 FULL. Nach jedem Ausfall zeigte die Route zu 10.2.2.2 auf den Ersatz-Next-Hop 10.0.13.2. Nach jeder Wiederherstellung wurde der direkte Next-Hop geprüft. Zum Schluss blieben die BFD-Sitzungen aktiviert, Echo war auf beiden Transitinterfaces aller Router ausgeschaltet, die Konfiguration wurde auf allen drei Routern gespeichert und das Testlab gestoppt.

[Rohdaten der drei Läufe](Messungen.json) · [Zusatzlauf ohne Echo](Messung-ohne-Echo.json)
