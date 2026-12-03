# OSPFv3 am ABR – unabhängiger Durchlauf vom 3. Dezember 2026

Separate CML-Instanz mit IOSv 15.9(3)M10. Nach dem Boot waren alle vier Transitports administrativ abgeschaltet. R3s drei Loopbacks waren up/up. Nach Aktivierung der Transitports standen die beiden Nachbarn auf R2 zunächst in 2WAY/DROTHER. Die Messreihe begann, als beide FULL waren.

Jede Spalte mit Ping-Ergebnissen zeigt die Anzahl der Antworten auf je zwei Echo Requests, in der Reihenfolge ::10, ::11, ::12. R1 nutzte die Quelle 2001:db8:12::1, R2 die Quelle 2001:db8:23::1. Alle Dienstadressen liegen unter 2001:db8:31::. Die Diensteinträge auf R1 waren OI (Inter-Area).

| Zustand | Dienstpräfixe auf R1 | Antworten von R1 | Dienstpräfixe auf R2 | Antworten von R2 |
|---|---|---|---|---|
| Ausgangszustand | ::10/128, ::11/128, ::12/128 | 2, 2, 2 | drei /128 | 2, 2, 2 |
| Zusammenfassung | ::10/127, ::12/128 | 2, 2, 2 | drei /128 und ::10/127 via Null0 | 2, 2, 2 |
| Filter aktiv | ::12/128 | 0, 0, 2 | drei /128 und ::10/127 via Null0 | 2, 2, 2 |
| Filterbindung entfernt | ::10/127, ::12/128 | 2, 2, 2 | drei /128 und ::10/127 via Null0 | 2, 2, 2 |
| Zusammenfassung entfernt | ::10/128, ::11/128, ::12/128 | 2, 2, 2 | drei /128 | 2, 2, 2 |

Während der Filtermessung meldete R1 für das zurückgezogene /127 noch `Delete flag is set for this LSA` und `LS age: MAXAGE(3605)`. Die aktiven Ankündigungen enthielten den Kontrolldienst ::12/128 und das Transitnetz 2001:db8:23::/64. R2 meldete in allen fünf Messungen beide Nachbarn FULL. Seine drei /128 waren als Intra-Area-Routen mit Metrik 1 installiert. Durch die spezifischeren Routen erreichte R2 auch mit der Null0-Zusammenfassung alle drei Dienste.
