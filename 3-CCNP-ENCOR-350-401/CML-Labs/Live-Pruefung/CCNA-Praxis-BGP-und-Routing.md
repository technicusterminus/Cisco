# CCNA-Durchlauf im CML-Labor

## Lab 03 · eBGP-Best-Path

Am 3. Dezember 2026 wurden die vier IOSv-Router aus `topology.yaml` gestartet und die BGP-Sitzungen anhand der Linktabelle eingerichtet. Auf R1 war die statische Route für 203.0.113.0/24 bereits vorhanden, auf R4 die verbundene Route für 198.51.100.0/24.

**Erster Import.** R1 lernte das Internetpräfix von R2. Der Nachbar R3 blieb `Active`. R3 erreichte 10.13.0.1 mit 0/5 Pings. Die ARP-Einträge waren auf beiden Seiten `Incomplete`. Trotz `up/up` hatten R1 Gi0/1 und R3 Gi0/0 jeweils null empfangene Pakete. Die CML-Verkabelung entsprach dem Plan. Beim Neustart dieser Verbindung meldete der Controller `Link data not unique`. Ein zusätzlich angeschlossenes Portpaar blieb im laufenden IOSv `down/down`. Mit nur einem gültigen Pfad war hier kein Vergleich der Local Preference möglich.

**Folgerung für den Einstieg.** Die Aufgabe prüft jetzt alle vier direkten Nachbarn. So lässt sich bereits vor der Policy-Konfiguration unterscheiden, ob der zweite Pfad fehlt oder ob ein vorhandener Pfad die Auswahl verliert.

**Zweiter IOSv-Import.** Diesmal antworteten R3 und beide Providerlinks von R4 jeweils mit 3/3 Paketen. Dafür blieb der R1–R2-Ping bei 0/3. Ein dritter Versuch mit vier getrennten virtuellen Ethernet-Segmenten zeigte erneut einen ausgefallenen Link zu R2. Die Linkstörung wanderte zwischen den Importen. Eine Änderung an der fachlichen BGP-Topologie ließ sich daraus nicht ableiten.

**Vergleich mit vier IOL-XE-Routern 17.16.1a.** Eigene eBGP-Grundkonfiguration anhand der Aufgabenstellung, identische /30-Direktverbindungen und AS-Nummern. Alle vier Direktnachbarn antworteten jeweils mit 3/3. R1 prüfte `show ip bgp 198.51.100.0`, `show ip route 198.51.100.1` und den Ping von 203.0.113.10 zu 198.51.100.1.

| Zustand auf R1 | Gültige Pfade | Best Path und installierter Next Hop | Echo-Antworten |
|---|---:|---|---:|
| Beide Provider mit Local Preference 100 | 2 | R2, 10.12.0.2 | 3/3 |
| R2 mit 50, R3 mit 100 | 2 | R3, 10.13.0.2 | 3/3 |
| R2 mit 200, R3 mit 100 | 2 | R2, 10.12.0.2 | 3/3 |
| R1 schaltet das Interface zu R2 ab | 1 | R3, 10.13.0.2 | 3/3 |
| R1 aktiviert das Interface wieder | 2 | R2, 10.12.0.2 | 3/3 |

Die Ausgangspfade hatten je zwei AS-Hops. Der über R2 war seit 21:11:24 UTC bekannt, der über R3 seit 21:11:27 UTC. R2 gewann hier mit der höheren Router-ID. Nach dem Soft-In lieferte der erste Befehlsaufruf mitunter noch den alten Wert. Für die Tabelle wurde abgewartet, bis BGP-Attribut und installierte Route übereinstimmten. Der Ping belegt die Erreichbarkeit nach der Konvergenz. Ein kontinuierlicher Paketverlust während des Umschaltens wurde nicht gemessen.

**Ausgelieferte IOL-Dateien.** Der separate frische Import von `topology-iol.yaml` meldete auf R1 und R4 `% BGP not active`. Alle vier Direktnachbarn antworteten nach der ARP-Auflösung mit 3/3. Ein weiterer frischer Import von `topology-repair-iol.yaml` lieferte folgende Beobachtungen.

| Ticket | Befund und Gegenprobe im Reparaturimport |
|---|---|
| 1 · Nachbar-AS | R1 erwartete AS 65011, R2 meldete lokal 65010. R1 protokollierte `peer in wrong AS`. Nach Korrektur zeigte R1 für beide Nachbarn je ein empfangenes Präfix. |
| 4 · Internetpräfix | R4 hatte ein verbundenes /24, sein BGP-Netzwerkkommando suchte ein /25. Vor der Korrektur fehlte der BGP-Eintrag. Nach der Korrektur lernte R1 das /24 über beide Provider. |
| 5 · Kundenpräfix | R1 hatte nur das Null0-/25 und den lokalen /32-Endpunkt. Mit dem exakten Null0-/24 kündigte R1 das Kundenpräfix wieder an. R4 sah den Pfad `65010 65001` und erreichte 203.0.113.10 von 198.51.100.1 mit 3/3. |
| 2 · Importpolicy | Am R2-Nachbarn fehlte die eingehende Bindung der vorhandenen Route-Map. Bei 100/100 gewann hier R3. Nach der Bindung zeigte R1 R2 mit Local Preference 200 und installierte 10.12.0.2. |
| 3 · Transit | Bei abgeschaltetem R2–R4-Link lernte R2 das Internetpräfix von R1 mit `65001 65020 65100`. Nach Aktivierung des Exportfilters hatte R2 null verfügbare Pfade und keine Route zum Ziel. R1 behielt den Weg über R3 und kündigte an beide Provider ausschließlich 203.0.113.0/24 an. Anschließend wurde der Testlink aktiviert. |
