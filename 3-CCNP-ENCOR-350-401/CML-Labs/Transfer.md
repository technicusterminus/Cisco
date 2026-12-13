# ENCOR · Vom Befund zur Entscheidung

Arbeite zunächst ohne Auflösung. Schreibe je Fall vier Zeilen auf. Was funktioniert nachweislich? Wo geht die erwartete Wirkung zuerst verloren? Welche Messung könnte deine Vermutung widerlegen? Was muss nach dem Eingriff unverändert bleiben?

A bis F enthalten konstruierte, gekürzte Betriebsdaten. Du brauchst dafür keinen Controller. G und H nutzt du auf eigenen CML-Kopien. Für I brauchst du Python 3. Pro Fall gibt es je einen Punkt für Befund, begründete Ursache, Gegenprobe und Abnahme. Wiederhole Fälle mit weniger als drei Punkten am Folgetag.

## A · SD-WAN – neue Filiale ohne Lagerzugriff

**Einstieg** · Zeichne zwei parallele Wege. Auf dem ersten wandert die Routeninformation vom Lager über den Controller zur Filiale. Auf dem zweiten reist ein Datenpaket zwischen den WAN-Edges. OMP verteilt die Routen. Ein TLOC beschreibt einen Transportanschluss.

| Messpunkt | Lager 10.23.8.0/24 in VPN 30 | Personal 10.23.9.0/24 in VPN 30 |
|---|---|---|
| Lager-Edge exportiert | ja | ja |
| Controller empfängt | ja | ja |
| Controller sendet an Filiale 41 | ja | ja |
| Edge 41 empfängt | ja | ja |
| TLOC am Edge 41 auflösbar | nein, nur private1 angeboten | ja, biz-internet |
| Lokale Routingtabelle | fehlt | vorhanden |

1. Markiere den letzten gemeinsamen Erfolg. Entscheide, ob eine reine Prüfung der zentralen Präfixfreigabe reicht.
2. Edge 41 hat nur Internet. Die Architektur erlaubt das Lager zusätzlich auf dem bestehenden Internet-Overlay. Entwirf die kleinste Änderung und benenne ein Risiko einer globalen Freigabe.
3. Nach dem Eingriff erscheint die Route. Der Tunnel hat 0,4 % Verlust und 115 ms Latenz. Die Sprachklasse erlaubt 1 % und 90 ms. Beurteile getrennt die Lagererreichbarkeit und die Eignung für Sprache.
4. Welche zwei Messungen klären, ob die Anwendung selbst wieder funktioniert und das Personalnetz weiterhin seinen vorgesehenen Weg nimmt?

## B · SD-Access – zwei Clients nach einem Umzug

**Einstieg** · EID ist die Adresse des Endgeräts, RLOC die des erreichbaren Fabric Edge. LISP ordnet beide einander zu. VXLAN transportiert die Frames. Beide Clients sind von FE1 nach FE2 gewechselt. Ein dritter Edge FE3 sendet an sie.

| Client | FE2 lokal | Control Plane | Cache FE3 | VXLAN-Ziel ab FE3 |
|---|---|---|---|---|
| A | gelernt | FE2 | FE1 | FE1 |
| B | gelernt | FE1 | FE1 | FE1 |

Beide RLOCs sind über das Underlay erreichbar. Der direkte Verkehr zwischen lokalen Hosts auf FE2 funktioniert.

1. Schreibe getrennt für A und B auf, wo die erste unplausible Zuordnung steht. Welcher Fall könnte nach einer erneuten Map-Anfrage unverändert bleiben?
2. Beschreibe den Weg eines Pakets von FE3 zu A nach der Reparatur. Benenne inneres Ziel, äußeres Ziel und die Rolle der VNI.
3. A erreicht jetzt interne Ziele, aber kein externes Partnernetz. Welcher Knoten verbindet die Fabric mit dem externen Routing? Prüfe dort Hin- und Rückweg im richtigen virtuellen Netz.

## C · Catalyst Center – Empfehlung unter Zeitdruck

**Einstieg** · Sortiere die Daten nach Ereigniszeit. Prüfe vor einer Freigabe auch die Aktualität jeder Quelle. Das Zeitfenster beginnt um 08:00 Uhr.

| Zeit | Befund |
|---|---|
| 08:01 | Geplante Änderung am DHCP-Relay von VLAN 40. Auftrag angenommen. |
| 08:03 | Task beendet, Status fehlgeschlagen. Effektive Konfiguration unbekannt. |
| 08:08 | Modell meldet auffällige Onboarding-Dauer und empfiehlt RF-Prüfung. |
| 08:09 | WLAN VLAN 40 und Kabel VLAN 40 brauchen je 9 s für DHCP. WLAN VLAN 41 braucht 0,3 s. Assoziation und AAA in beiden WLANs normal. |
| 08:10 | Historische RF-Karte grün, letzter Messwert 07:40. |

1. Formuliere zwei konkurrierende Hypothesen. Wähle den stärksten Vergleich zwischen den drei Clientgruppen und begründe ihn.
2. Du darfst genau zwei Datenquellen nachfordern. Welche trennen eine fehlerhafte Relay-Zuordnung von langsamer Antwort des Servers?
3. Entscheide, ob du die Empfehlung automatisch anwenden würdest. Gib eine begrenzte Testgruppe, zwei Abnahmekriterien und einen Rücknahmeauslöser an.
4. Zusatzbefund aus synchronisierten Mitschnitten. Anfrage am Relay bei 0 ms, Weiterleitung bei 4 ms, erste Antwort des Servers am Relay bei 8900 ms, Zustellung bei 8910 ms. Welche Strecke bleibt für die weitere Untersuchung übrig?

## D · TrustSec und MACsec – falsche Freigabe

**Einstieg** · Verfolge die Rolle von der Anmeldung bis zur Regel am Ziel. Ein SGT bezeichnet eine Sicherheitsgruppe. Die SGACL am Durchsetzungspunkt entscheidet anhand der Quell- und Zielgruppe über den Zugriff.

```text
Soll             Labor 17 → Archiv 33  TCP/443 erlauben
                 Gast  12 → Archiv 33  IP sperren
ISE              Testclient = Gast 12
Access           Testclient = 12
Archiv-Edge      Testclient = 17 (statische IP-Zuordnung)
Matrix           17 → 33 permit tcp/443 +3, 12 → 33 deny +0
Trunk            MACsec secured, Verschlüsselung aktiv
```

1. Drei neue HTTPS-Verbindungen des Gasts gelingen. An welchem Messpunkt widerspricht die wirksame Identität erstmals der Anmeldung?
2. Formuliere eine gezielte Korrektur. Begründe, weshalb eine globale Sperre für Gruppe 17 einen Folgefehler hätte.
3. Erstelle eine Abnahme mit je drei neuen Verbindungen für Gast und Labor. Nenne die erwarteten Zählerdifferenzen bei genau einem klassifizierten Testpaket pro Versuch.
4. Zeichne Client – Access – Archiv-Edge – Server. Markiere genau den nachgewiesenen verschlüsselten Abschnitt, wenn der Trunk Access und Archiv-Edge verbindet. Welche Messung belegt den Schutz der Anwendung über die übrigen Abschnitte?

## E · AAA – lokale Reserve ohne Überraschung

**Einstieg** · Trenne Anmeldung, Start der EXEC-Sitzung und Erlaubnis für einen einzelnen Befehl. Die VTY nutzt für Login die Methodenliste `group tacacs+ local`. Das lokale Testkonto existiert.

| Lauf | Antwort des Servers | Beobachtung |
|---|---|---|
| 1 | Login FAIL | Anmeldung abgewiesen |
| 2 | Alle Server ohne Antwort | Lokale Anmeldung gelingt |
| 3 | Login PASS, EXEC PASS, Befehl DENY | Prompt erscheint, Konfiguration verweigert |

Ordne jedem Lauf die zuerst entscheidende Stufe zu. Erkläre, warum Lauf 1 und 2 trotz gleicher lokaler Daten auseinandergehen. Entwirf für [Lab 11](11-Zugriff-AAA/README.md) einen Abnahmetest mit offener Konsole und zweiter Sitzung. Erfasse zusätzlich `show privilege`. Welche Aussage über einen echten TACACS-Server lässt sich aus einer rein lokalen Anmeldung nicht ableiten?

## F · Sicherheitsarchitektur – erlaubter Dienst, falscher Client

**Einstieg** · Verfolge drei voneinander unabhängige Entscheidungen. Ein verwalteter Rechner ist in der richtigen Gruppe, der HTTPS-Dienst darf durch die NGFW und der API-Server protokolliert eine erfolgreiche Anmeldung. Die Endpunkterkennung meldet trotzdem verdächtige Prozesse. Der Client erhält bei einem Schreibversuch HTTP 403. Im Audit steht „read-only role“.

1. Welche Kontrolle erklärt den 403? Welche zwei Befunde würden nicht ausreichen, um das Gerät als vertrauenswürdig einzustufen?
2. Entwirf eine begrenzte Eindämmung für das betroffene Gerät bei weiterhin erlaubtem Zugriff eines zweiten, gesunden Clients. Halte fest, welche Ereignisse du vor der Änderung sichern würdest.
3. Formuliere eine Gegenprobe für Autorisierung mit einem gesunden Lesekonto und einem freigegebenen Schreibkonto in einer Testumgebung. Welche Antwort allein beweist noch keinen abgeschlossenen asynchronen Auftrag?

## G · QoS – gleiche Markierung, andere Quelle

**Einstieg** · Nutze [Lab 17](17-QoS-MQC/README.md) nach dem Aufbau von MARK und WAN. Auf R1 zuerst `show policy-map interface GigabitEthernet0/0` und `show policy-map interface GigabitEthernet0/1` sichern. Fehlende Richtungen oder Policies vor dem Test klären. Starte CML-Mitschnitte an beiden Links von R1. Erzeuge vorab einen normalen Ping für ARP.

1. Sende nacheinander von H1 und H3 je zehn Echo Requests an 10.0.20.10 mit ToS 184. Nutze bei Bedarf den erweiterten IOS-Ping mit Wiederholungszahl 10 und ToS 184. Halte die Paketgröße konstant.
2. Filtere im Mitschnitt auf `icmp.type == 8 && ip.dst == 10.0.20.10`. Vergleiche pro Quelle `ip.dsfield.dscp` vor und hinter R1 und die **Differenzen** der Klassen vor und nach jeder Serie. Trenne Antwortpakete und Hintergrundlast.
3. Sende H1 erneut mit ToS 0. Erkläre, was dadurch als alternative Ursache ausgeschlossen wird. Falls das Image keine verlässlichen Klassenzähler liefert, dokumentiere, was der Mitschnitt allein belegt.
4. Rechenfall für einen unabhängigen Lasttest über zehn Sekunden. Shaper 2 Mbit/s, konstant 3 Mbit/s angeboten, anfangs leere Queue, kein Burst-Guthaben, dezimale Einheiten. Berechne den theoretischen Pufferbedarf ohne Drops. Ein separater Policer zeigt vorher 180 und nachher 240 Exceed-Pakete mit Aktion drop. Wie viele Pakete verwirft er? Warum beweisen die Pings allein weder Priorisierung unter Last noch die Shaping-Rate?

## H · CoPP – Datenweg und Router selbst

**Einstieg** · Nutze [Lab 10](10-ACL-CoPP/README.md) nach Teil A auf einer isolierten Kopie. Lass die Konsole offen. Öffne PC1. Prüfe als Transitpfad zunächst `ping 172.16.0.10` zum DMZ-Server, danach `ping 192.168.10.1` zur LAN-Adresse von R1. Prüfe zuvor die Interface-ACLs und die Zähler in `show policy-map control-plane`.

Sende pro Ziel zehn kleine Pings. Notiere getrennt Antworten, ACL-Treffer und Differenzen der ICMP-Klasse. Prüfe, ob die Klasse nur bei lokal bestimmtem Verkehr zunimmt. Eine geringe Rate muss keine Drops auslösen. Wenn das Image die Policy nicht abbildet, nutze folgende Ersatzdaten.

| Serie | Antworten | Lokale ICMP-Klasse conform | exceed/drop | Ingress-Deny |
|---|---|---|---|---|
| Transit | 10/10 | 90 → 90 | 7 → 7 | 0 → 0 |
| R1 | 8/10 | 90 → 98 | 7 → 9 | 0 → 0 |

Vergleiche die Summe der Differenzen mit der Zahl der Anfragen. Wie würde sich dein Schluss ändern, wenn die Klasse unverändert bleibt und der Ingress-Deny stattdessen um zehn steigt?

## I · Programmierschnittstellen

Arbeite in [Übung 07](20-Python-REST-Drills/ex07_verifikation/README.md). Schreibe die Auswertung, führe die Tests aus und begründe jede Entscheidung anhand eines Feldes.

[Auflösung und Abnahmekriterien A bis H](Transfer-Loesungen.md) · [Zurück zur Lab-Übersicht](README.md)
