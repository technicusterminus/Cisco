# Welche falschen Lösungen erkennt die Bewertung?

Live-Prüfung am 18. Dezember 2026 · [Zur Bewertung](../Bewertung.md) · [Separater Test aller 19 Punkte in Lab 18](Bewertung-48.md)

In **33 von 47 Hauptlabs** bekam eine gezielt fehlerhafte Lösung zunächst volle Punkte. Nach der Korrektur fiel jede der unten aufgeführten Gegenproben unter die volle Punktzahl. Die korrekten Kontrollstände erreichten weiterhin das Maximum.

## So liest du die Zahlen

Die erste Wertung zeigt den korrekten Stand. Die nächsten beiden Spalten zeigen dieselbe absichtlich falsche Lösung mit der bisherigen und der überarbeiteten Bewertung. Ein Beispiel aus Lab 03 macht den Unterschied sichtbar. R1 hatte weiterhin zwei BGP-Pfade. Mit Local Preference 50 für ISP-A wählte R1 aber ISP-B. Dafür fehlen jetzt zwei Punkte, einer für die Konfiguration und einer für die tatsächliche Pfadwahl. Nach dem Zurücksetzen auf 200 und einem Soft-In war der alte Pfad nach fünf Sekunden noch sichtbar. Im zweiten Durchgang bestätigte die erneute Messung nach 70 Sekunden wieder 6/6. Entscheidend ist die Anzeige am Router. Die Wartezeit kann variieren.

| Lab | Gezielte Änderung | Korrekt | Fehler vorher | Fehler jetzt |
|---|---|---:|---:|---:|
| 01 | R4 mit Priorität 0 von der BDR-Wahl ausgeschlossen | 10/10 | 10/10 | 9/10 |
| 02 | R1 kündigt seine Loopback 1.1.1.1 nicht mehr per EIGRP an | 6/6 | 6/6 | 5/6 |
| 03 | R1 bevorzugt ISP-B, weil die Local Preference für ISP-A auf 50 sinkt | 6/6 | 6/6 | 4/6 |
| 04 | R1 hat eine PBR-Policy und einen aktiven Track, aber keinen überwachten Next Hop | 6/6 | 6/6 | 5/6 |
| 05 | SW2 nutzt auf Po1 nicht mehr Native VLAN 99 | 7/7 | 7/7 | 6/7 |
| 06 | SW4 nutzt MST-Revision 2 bei unverändertem Regionsnamen | 7/7 | 7/7 | 6/7 |
| 07 | R2 verliert die VRRP-Priorität 110 in VLAN 20 | 5/5 | 5/5 | 4/5 |
| 08 | R2 verliert die feste Syslog-Quelle Loopback0 | 9/9 | 9/9 | 8/9 |
| 09 | R1 behält statisches NAT, PAT entfällt | 3/3 | 3/3 | 2/3 |
| 10 | R1 verliert die Eingangs-Policy auf der Control Plane | 5/5 | 5/5 | 4/5 |
| 11 | R1 verliert die EXEC-Autorisierung auf VTY 0–4 | 3/3 | 3/3 | 2/3 |
| 12 | R3 verliert die statische RP-Zuordnung | 9/9 | 9/9 | 8/9 |
| 13 | R2 bindet das Netz 10.2.2.0/30 in RED nicht mehr an OSPF | 8/8 | 8/8 | 7/8 |
| 14 | CE1 verliert die IP-MTU 1400 am Tunnel | 7/7 | 7/7 | 6/7 |
| 15 | xTR1 verliert die lokale EID-Zuordnung für 192.168.1.0/24 | 5/5 | 4/5 | 3/5 |
| 16 | LEAF1 verliert MTU 9216 auf Ethernet1/1 | 6/6 | 6/6 | 5/6 |
| 17 | R1 verliert MARK am Eingang bei bereits vorhandenen VOICE-Zählern | 4/4 | 4/4 | 3/4 |
| 19 | TRACK-DOWN reagiert auf Up statt Down | 6/6 | 6/6 | 5/6 |
| 20 | Jeweils nur die erste Ausgabevorhersage oder die erste YANG-Antwort falsch | 19/19 | 18/19 | 18/19 |
| 21 | Je eine falsche Architekturentscheidung in zehn separaten Läufen | 10/10 | 9/10 | 9/10 |
| 22 | Je eine falsche Sicherheitsentscheidung in acht separaten Läufen | 8/8 | 7/8 | 7/8 |
| 23 | PAT auf EDGE entfernt, Zeitkette und EtherChannel bleiben intakt | 10/10 | 10/10 | 9/10 |
| 24 | ISP verliert die Freigabe für 203.0.113.0/30 aus Richtung R2 | 8/8 | 8/8 | 7/8 |
| 25 | R1 verliert die EIGRP-Summary auf Gi0/0, Gi0/1 bleibt korrekt | 9/9 | 9/9 | 8/9 |
| 26 | R1 behandelt 10.255.0.3 nicht mehr als Route-Reflector-Client | 7/7 | 7/7 | 6/7 |
| 27 | R2 setzt Tag 2 in E2O nicht mehr | 7/7 | 7/7 | 6/7 |
| 28 | R4 verliert die Null0-Route für 172.31.0.0/24 | 9/9 | 9/9 | 8/9 |
| 29 | Zusätzliches permit ip any any in H2-ONLY | 5/5 | 5/5 | 4/5 |
| 30 | ISP verliert den Rückweg zu 172.20.0.0/16 | 12/12 | 12/12 | 11/12 |
| 31 | AS2 wechselt den MST-Namen bei gleicher Revision | 11/11 | 11/11 | 10/11 |
| 32 | R2 verliert die MSDP-Originator-ID Loopback0 | 7/7 | 7/7 | 6/7 |
| 33 | R3 entfernt TRANSIT am Eingang, der unbesetzte Zielhost bleibt unerreichbar | 8/8 | 8/8 | 7/8 |
| 34 | R1 entfernt die Sperre für 10.1.18.0/24 in A2-IN | 9/9 | 9/9 | 8/9 |
| 35 | R1 verliert die an Track 1 gebundene Default-Route | 7/7 | 7/7 | 6/7 |
| 36 | REPORT bleibt registriert, liest die Uhr statt der OSPF-Nachbarn | 6/6 | 6/6 | 5/6 |
| 37 | SW2 schaltet Po1 ab | 10/10 | 6/10 | 6/10 |
| 38 | GET korrekt, WALK im system-Teilbaum statt ifDescr | PASS | FAIL | FAIL |
| 39 | Richtige Beschreibung für die falsche Loopback eingereicht | PASS | FAIL | FAIL |
| 40 | SDA-Fall mit falscher Gegenprobe | 4/4 | 3/4 | 3/4 |
| 41 | SD-WAN-Fall mit falscher Gegenprobe | 4/4 | 3/4 | 3/4 |
| 42 | REST-Fall mit falscher Gegenprobe | 4/4 | 3/4 | 3/4 |
| 43 | Security-Fall mit falscher Gegenprobe | 4/4 | 3/4 | 3/4 |
| 44 | Zusätzliche statische Null0-Route zu 10.3.3.33 auf R2 | 9/9 | 8/9 | 8/9 |
| 45 | EXPORT erlaubt zusätzlich 192.0.2.0/24, aktuell ohne Ankündigung | 9/9 | 9/9 | 8/9 |
| 46 | R2 erhält ein drittes direkt verbundenes Netz über Loopback99 | 7/7 | 7/7 | 6/7 |
| 47 | R1 erhält eine verbotene statische IPv4-Route zu 10.3.3.3 | 7/7 | 5/7 | 5/7 |
| 48 | R1 verliert die Zeitplanung für SLA 7 | 12/12 | 10/12 | 10/12 |

## Was in CML geprüft wurde

- **01–19 außer 18, 23–37 und 44–48** liefen als eigene CML-Kopien. Ausgangspunkt waren die gelösten Stände. Nach dem ersten vollständigen Durchlauf wurde gezielt eine Einstellung verändert. Die Bewertung lief mit den Konsolenausgaben des jeweiligen Zustands. Für den Vergleich wurden dieselben Ausgaben lokal mit den Bewertungsfunktionen aus `28a9557` und den geänderten Funktionen ausgewertet. Lab 37 und 44–48 verwenden den fehlerfreien Startfall mit einer gezielten Änderung.
- **20–22** liefen auf einer Ubuntu-VM in CML mit automatisierten Eingaben. In Lab 20 liefen auch die sieben Testgruppen. Die Gegenproben betrafen die Vorhersage und YANG. In Lab 21 und 22 wurde jede Antwort einzeln verändert.
- **38–39** liefen auf OPS mit einem virtuellen CSR. In Lab 39 blockierte der Client den falschen Schreibzugriff. Der erlaubte Schreibzugriff wurde zurückgelesen.
- **40–43** liefen als Fallkonsolen in CML. Je Lab wurden vier Fälle durchlaufen, zweimal mit absichtlich falscher Gegenprobe und zweimal korrekt. Das prüft die Auswertung der simulierten Fälle. Diese vier Labs enthalten keine echte Controller-Infrastruktur.

## Beobachtungen für den nächsten Durchgang

- **07 und 37** benötigten den Startcheck aus der Anleitung. In Lab 07 standen beide physischen Trunks zunächst auf administratively down. In Lab 37 mussten die VLAN-Interfaces nach dem Trunk-Aufbau neu aktiviert werden. Das Abschalten von Po1 ergab anschließend 6/10, die Wiederherstellung 10/10.
- **08 und 23** wurden erst bei synchronisierten Uhren gewertet. In Lab 23 waren die zwei Endgeräte während der PAT-Probe gestoppt. Die Probe belegt die fehlende Regel am Edge-Router. Ein externer Datenstrom der Endgeräte wurde dabei nicht gemessen.
- **14** zeigte beim Einspielen der bisherigen Lösungsdateien einen funktionierenden GRE-Tunnel ohne gebundene IPsec-Profile. Erst die erneute Bindung nach der Profilanlage brachte aktive SAs und 7/7. Beide Lösungsdateien legen das Profil jetzt vor der Bindung an.
- **16** verwendete für die beiden virtuellen NX-OS-Leafs je 10 GiB RAM. Mit MTU 1500 auf nur einem Leaf blieben der NVE-Peer und der kleine Ping unauffällig. Die geänderte Bewertung ergab 6/6, 5/6 und nach Wiederherstellung von MTU 9216 wieder 6/6.
- **17** prüfte die Policy-Bindung bei EF-Testverkehr von H1 und H3. Für den Nachweis der einzelnen DSCP-Werte bleibt der Paketvergleich aus dem Lab erforderlich.

Die Ergebnisse gelten für die genannten Gegenproben der nummerierten Hauptlabs. Sie decken weder jede denkbare Fehlkonfiguration noch alle Ticketkombinationen oder alternative Lösungen ab. Für die Auswahl waren mögliche Lücken der bisherigen Prüfung ausschlaggebend. Der Anteil ist daher keine statistische Fehlerquote.
