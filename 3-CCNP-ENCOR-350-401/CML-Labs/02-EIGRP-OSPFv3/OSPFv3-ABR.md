# OSPFv3 am Area Border Router

**Erster Durchgang:** Importiere [ospfv3-abr.yaml](ospfv3-abr.yaml) separat, starte die drei Router und öffne die Konsole von R2. Mit `show ospfv3 neighbor` müssen nach der Konvergenz R1 (1.1.1.1) und R3 (3.3.3.3) FULL sein. Fehlt ein Nachbar, vergleiche zuerst Linkstatus und Area beider Linkenden. Plane nach dem Boot etwa 30 Minuten ein.

**Startkontrolle auf IOSv 15.9(3)M10.** Im Live-Test blieben Transitports trotz der Startkonfiguration administrativ down. Prüfe auf allen drei Routern `show ipv6 interface brief`. Bei `administratively down` setze nach dem Boot unter den betroffenen Interfaces `no shutdown` (R1 Gi0/0, R2 Gi0/0 und Gi0/1, R3 Gi0/0). Warte auf zwei FULL-Nachbarn auf R2 und drei /128-Routen auf R1. Erst dann mit der Zusammenfassung beginnen.

R1 beobachtet Area 0. R2 verbindet als einziger Area Border Router (ABR) Area 0 und Area 1. R3 stellt in Area 1 die Testdienste bereit. Drei Loopbacks ersetzen hier drei einzelne IPv6-Dienstadressen.

| Verbindung | IPv6-Adressen |
|---|---|
| R1 Gi0/0 – R2 Gi0/0, Area 0 | 2001:db8:12::1 und ::2 im /64 |
| R2 Gi0/1 – R3 Gi0/0, Area 1 | 2001:db8:23::1 und ::2 im /64 |
| R3 Lo10, Lo11, Lo12 | 2001:db8:31::10/128, ::11/128 und ::12/128 |

**1. Ausgangszustand sichern.** Lies auf R1 mit `show ipv6 route ospf` die drei exakten Präfixe ab. Prüfe mit `show ospfv3 database inter-area prefix` die von R2 angekündigten Präfixe in der Link-State-Datenbank (LSDB). Pinge alle drei Ziele von R1 mit Quelle 2001:db8:12::1. Für den ersten Test auf R1 im EXEC-Modus: `ping ipv6 2001:db8:31::10 source 2001:db8:12::1`. Wiederhole den Aufruf mit den vollständigen Zieladressen 2001:db8:31::11 und 2001:db8:31::12. In der Datenbank suche die Präfixzeile im LSA von Advertising Router 2.2.2.2. Die Link State ID ist eine eigene Kennung. Fehlt ein Eintrag, kontrolliere auf R2 zuerst die OSPF-Routen aus Area 1. Erst weiterarbeiten, wenn alle drei Ziele erreichbar sind.

**2. Zwei Ziele zusammenfassen.** Leite aus den letzten Bits von ::10 und ::11 das kleinstmögliche gemeinsame Präfix ab. ::12 bleibt außerhalb. Fasse am ABR nur die beiden ersten Adressen aus Area 1 zusammen. Sage voraus, welche exakten Einträge anschließend auf R1 und R2 stehen. Vergleiche LSDB, Routingtabelle und dieselben drei Pings. Ein erfolgreicher Ping allein unterscheidet Einzelrouten und Summary nicht.

**3. Bekanntgabe begrenzen.** Die Backbone-Router sollen nun die Zusammenfassung nicht mehr lernen. ::12 muss als Einzelroute sichtbar bleiben. Verwende am ABR eine IPv6-Prefix-List für Inter-Area-Prefix-LSAs in Richtung Area 0. Halte Quelle, Area und Testziele konstant. Prüfe nach der Konvergenz auch auf R2, ob die ursprünglichen Dienste von dort weiterhin erreichbar sind.

**Gegenprobe bei aktivem Filter.** Wiederhole auf R1 die drei Pings aus Schritt 1. Lies für jedes Dienstpräfix in der LSDB `Prefix Address` und `Prefix Length` gemeinsam. Ein zurückgezogenes LSA kann während der Konvergenz noch mit `Delete flag is set for this LSA` und `LS age: MAXAGE(...)` erscheinen. Zähle nur aktive Ankündigungen und vergleiche sie mit den `OI`-Einträgen (OSPF Inter-Area) in der Routingtabelle. Erfasse das Transitnetz 2001:db8:23::/64 getrennt von den Dienstpräfixen.

Prüfe auf R2 erneut beide FULL-Nachbarn und die drei Dienstpräfixe mit `show ipv6 route ospf`. Pinge von R2 dieselben drei Ziele mit Quelle 2001:db8:23::1. Falls ein Ziel nur von R1 ausfällt, erkläre anhand der beiden Routingtabellen, bis wohin seine Route bekannt ist.

**4. Rücknahme und Transfer.** Löse zuerst die Filterbindung. Belege die Rückkehr des Aggregats auf R1. Entferne dann die Zusammenfassung. Belege die Rückkehr beider Einzelrouten und die durchgehende Erreichbarkeit des Kontrollziels. Erkläre, weshalb ein Paketfilter am Transitinterface die geforderte LSDB-Änderung nicht nachweisen könnte.

<details>
<summary>CLI-Hilfe für den ersten Versuch</summary>

Auf R2 zeigt `show running-config | section router ospfv3`, welchen Prozess und welche Address Family die Startkonfiguration benutzt. Im Konfigurationsmodus dieser Address Family zeigt `area ?` die möglichen Area-Angaben. Gib die gewählte Area ein und ergänze ein weiteres `?`, um die Optionen für Zusammenfassung und Filterbindung zu sehen. Zeichne vor der Wahl von `in` oder `out` den Weg der Ankündigung relativ zur angegebenen Area ein. Mit `show ipv6 prefix-list` kannst du Reihenfolge und Präfixlängen deiner Regeln kontrollieren.

</details>

[Hinweise, Beispielkonfiguration und Abnahmematrix](solutions/OSPFv3-ABR.md)
