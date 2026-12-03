# CCNA-Durchlauf im CML-Labor

## Lab 03 · eBGP-Best-Path

Am 3. Dezember 2026 wurden die vier IOSv-Router aus `topology.yaml` gestartet und die BGP-Sitzungen anhand der Linktabelle eingerichtet. Auf R1 war die statische Route für 203.0.113.0/24 bereits vorhanden, auf R4 die verbundene Route für 198.51.100.0/24.

**Erster Import.** R1 lernte das Internetpräfix von R2. Der Nachbar R3 blieb `Active`. R3 erreichte 10.13.0.1 mit 0/5 Pings. Die ARP-Einträge waren auf beiden Seiten `Incomplete`. Trotz `up/up` hatten R1 Gi0/1 und R3 Gi0/0 jeweils null empfangene Pakete. Die CML-Verkabelung entsprach dem Plan. Beim Neustart dieser Verbindung meldete der Controller `Link data not unique`. Ein zusätzlich angeschlossenes Portpaar blieb im laufenden IOSv `down/down`. Mit nur einem gültigen Pfad war hier kein Vergleich der Local Preference möglich.

**Folgerung für den Einstieg.** Die Aufgabe prüft jetzt alle vier direkten Nachbarn. So lässt sich bereits vor der Policy-Konfiguration unterscheiden, ob der zweite Pfad fehlt oder ob ein vorhandener Pfad die Auswahl verliert.
