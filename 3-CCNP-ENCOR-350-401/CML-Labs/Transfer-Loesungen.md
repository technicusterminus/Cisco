# Abnahme der Transferfälle

[Zur Aufgabenstellung](Transfer.md). Vergleiche zuerst die Begründung, dann die Maßnahme. Ein anderer Diagnoseweg zählt, wenn er die konkurrierenden Ursachen trennt.

## A · SD-WAN

Der Filial-Edge empfängt beide OMP-Präfixe. Erst die Auflösung des Transportziels scheitert für das Lager. Prüfe den TLOC und die erreichbaren Transportpfade aus Sicht der Filiale. Gib gezielt den geeigneten Internet-TLOC für das Lagerpräfix und die vorgesehene Standortgruppe frei, sofern der Lager-Edge ihn besitzt. Vermeide eine unbeabsichtigte Freigabe für weitere Standorte. Prüfe die installierte VPN-Route, teste eine echte Lagertransaktion und vergleiche den Personalpfad mit dem vorherigen Next Hop. 115 ms überschreiten das Sprachlimit um 25 ms. Eine erfolgreiche Lagertransaktion genügt für die Sprachklasse nicht.

## B · SD-Access

Bei A ist der zentrale Eintrag aktuell, der Cache am Ingress veraltet. Prüfe eine gezielte erneute Auflösung und das äußere Ziel des nächsten Pakets. Bei B ist bereits die Registrierung unplausibel. Prüfe die Registrierung durch FE2, das zugehörige virtuelle Netz und die Antwort der Control Plane vor der nächsten Cache-Prüfung. Ein erneuter Abruf allein könnte wieder FE1 liefern.

FE3 kapselt zum RLOC von FE2, die innere Zieladresse bleibt die von A. Die VNI identifiziert den Overlay-Kontext. FE2 entkapselt und stellt lokal zu. Für externe Ziele am Border die externe Route und auf der Gegenseite die Rückroute zur Fabric prüfen.

## C · Catalyst Center

Der gemeinsame Nenner ist VLAN 40 über zwei Zugangsarten. WLAN in VLAN 41 ist die Kontrolle. Eine reine Funkursache erklärt die kabelgebundene Verzögerung schlecht. Die historische Karte ist zu alt. Vergleiche den wirksamen Relay-Zustand mit dem Soll und die korrelierten DHCP-Pakete am Relay. Im Zusatzbefund vergehen 8896 ms zwischen Weiterleitung und Antwort. Für die Trennung zwischen Transport und Server ist ein weiterer Zeitstempel am DHCP-Server erforderlich.

Eine RF-Änderung hat damit keine belastbare Grundlage. Prüfe eine begründete Korrektur zuerst in einer isolierten Testgruppe. Beispiel für eine lokale Abnahme: zehn erfolgreiche Leases, jeweils unter einer Sekunde, Kontrollgruppe unverändert. Bei neuen Fehlern oder Verschlechterung der Kontrollgruppe zurückrollen. Task-ID, tatsächlichen Gerätestand und Wirkung auf Clients getrennt dokumentieren.

## D · TrustSec und MACsec

Am Archiv-Edge überschreibt oder ersetzt die wirksame Zuordnung 17 den erwarteten Gastwert 12. Prüfe die Herkunft der statischen Bindung, korrigiere sie gezielt und bestätige am Durchsetzungspunkt 12. Eine Sperre von 17 würde legitime Laborzugriffe blockieren. Bei je drei einzelnen Testpaketen ergeben sich für Gast drei zusätzliche Deny-Treffer und für Labor drei Permit-Treffer. Reale TCP-Sitzungen können mehr Pakete erzeugen. Nur der Trunk ist als verschlüsselt belegt. Prüfe für Anwendungsschutz die TLS-Sitzung mit validierter Gegenstelle und deren tatsächlichen Terminierungspunkt.

## E · AAA

1. Login wurde ausdrücklich abgelehnt. Die lokale Methode wird nicht versucht.
2. Die Gruppe ist nicht verfügbar. Die nächste Login-Methode kann das lokale Konto prüfen.
3. Login und EXEC waren erfolgreich. Die Befehlsautorisierung verweigert den einzelnen Befehl.

Halte die funktionierende Konsole offen. Prüfe in der zweiten Sitzung Identität, Privilegstufe und einen erlaubten sowie einen eingeschränkten Testbefehl. Beende die Kontrollsitzung erst nach erfolgreichem Wiederanmelden. Ein lokaler Erfolg testet weder die Serverantwort bei Ablehnung noch die entfernte Befehlsautorisierung.

## F · Sicherheitsarchitektur

Der Audit-Eintrag ordnet 403 der Rolle zu. Weder Gruppenzugehörigkeit noch erlaubtes HTTPS schließen einen kompromittierten Client aus. Sichere Identitäts-, Endpunkt- und API-Ereignisse mit Zeit und Gerätebezug. Grenze den betroffenen Client über die vorgesehene Quarantäne-Rolle ein. Prüfe die Erreichbarkeit der vorgesehenen Sanierungsdienste und den unveränderten Dienstzugriff des gesunden Clients.

Das Lesekonto darf lesen und muss beim Schreiben scheitern. Das Schreibkonto ändert nur die Testressource. Bei 202 den Task bis zum Endstatus verfolgen, das Feld erneut lesen und den Ausgangswert wiederherstellen.

## G · QoS

| Quelle | DSCP am Eingang | DSCP am Ausgang bei korrekter Policy |
|---|---|---|
| H1 ToS 184 | 46 | 46 |
| H3 ToS 184 | 46 | 0 |
| H1 ToS 0 | 0 | 0 |

Die oberen sechs Bits tragen DSCP. 184 geteilt durch vier ergibt 46. H1 mit ToS 0 kontrolliert, ob R1 unabhängig vom Eingangswert pauschal EF setzt. Mitschnitte zeigen den Wert auf dem Link. Sie belegen keine garantierte Queue-Bedienung. Kontrolliere die Richtung und prüfe mögliche andere Markierungen, wenn die Zähler und der Mitschnitt auseinanderlaufen.

Die Differenz von 1 Mbit/s über zehn Sekunden ergibt 10 Mbit oder 1,25 MB zusätzlich benötigten Speicher im vereinfachten Modell. Der separate Policer verwirft 60 Pakete. Aus diesen Zählern folgt ohne Paketgrößen keine Bitrate.

## H · CoPP

Transit verändert die lokale Klasse nicht. Beim lokalen Test sind acht konforme und zwei verworfene Pakete zusammen zehn Anfragen. Zwei fehlende Antworten passen zu den zwei Drops. Steigt stattdessen nur der Ingress-Deny um zehn, wurden die Pakete bereits vor der Control-Plane-Policy abgefangen. Prüfe die zutreffende ACL-Zeile und die Richtung. Eine leere CoPP-Klasse allein belegt keine fehlerhafte Policy.
