# Lab 14 · Vom äußeren Ziel bis zur OSPF-Route

Am 13. Dezember 2026 liefen CE1, ISP und CE2 auf IOSv im frisch importierten Reparaturlab. Dies war ein gezielter Nachtest nach dem [ersten Durchlauf](Blindtest-12-24.md). Im ersten Import gelang ein GRE-Ping ohne messbare Verschlüsselung. Jetzt steht das IPsec-Profil auf beiden Routern in der Startkonfiguration vor dem Tunnel, der es referenziert. Die fünf Aufgabenfehler bleiben enthalten.

| Ticket | Beobachtung | Änderung und Gegenprobe |
|---|---|---|
| 3 | CE1 zeigte Tunnel0 up/down mit Ziel 203.0.113.11. Die Gegenseite hatte 203.0.113.1. | Ziel auf .1 gesetzt. Die äußeren Adressen antworteten in beiden Richtungen 3/3. Beide Tunnelkonfigurationen enthielten `tunnel protection ipsec profile PROF`. |
| 1 | Beide Router zeigten aktive Einträge in `MM_KEY_EXCH`. Dieser Zwischenzustand allein ist mehrdeutig. | Die abweichenden Laborschlüssel abgeglichen und IKE neu aushandeln lassen. CE1 zeigte `QM_IDLE`, Tunnel0 blieb up/down mit 0 encaps und 0 decaps. |
| 2 | Das verwendete Set zeigte auf CE1 `esp-aes`, auf CE2 `esp-256-aes`. | Auf CE1 ein passendes AES-256-Set im Transportmodus gebunden. Bei fünf Pings an 172.16.0.2 antworteten 5/5. Auf CE1 stieg encaps von 3 auf 8, decaps von 0 auf 5. Hintergrundverkehr kann die Differenz bei Wiederholung erhöhen. |
| 4 | CE1 führte Tu0 in OSPF, CE2 nur Lo100, NV0 und Gi0/0. | Auf CE2 das Tunnelnetz in Area 0 aufgenommen. Die erste Nachbarschaft erreichte FULL und brach nach knapp sieben Sekunden ab. |
| 5 | CE1 lernte 203.0.113.0/30 über 172.16.0.2 auf Tunnel0. Damit benötigte der Tunnel sich selbst. | Das Transfernetz auf CE2 aus OSPF genommen. Während der Sperrzeit 0/3. Nach erneutem FULL erreichte CE1 die Loopback 192.168.2.1 als OSPF-Route /32 über Tu0. Von Loopback100 mit 1400 Byte und DF gelangen 3/3, ebenso bei der Wiederholung. |

## Entscheidend war die Reihenfolge im CE1-Log

```text
20:11:56.691  %OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on Tunnel0 from LOADING to FULL, Loading Done
20:12:03.475  %TUN-5-RECURDOWN: Tunnel0 temporarily disabled due to recursive routing
20:12:03.478  %OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on Tunnel0 from FULL to DOWN, Neighbor Down: Interface down or detached
20:13:03.526  %OSPF-5-ADJCHG: Process 1, Nbr 2.2.2.2 on Tunnel0 from LOADING to FULL, Loading Done
```

Die rund 60 Sekunden zwischen Sperre und erneutem FULL sind ein Messwert dieses Laufs. Die Zusatzaufgabe IKEv2 mit VTI aus Teil A war außerhalb dieses Nachtests.
