# Lab 10 – ACLs und Control-Plane Policing

Für den [Ticket-Grader](README-grader.md) die separate [Grader-Topologie](topology-repair-grader.yaml) verwenden. Die Hauptprüfung mit `abnahme.py` nutzt weiterhin `topology-repair.yaml`.

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 10` starten.

[Gegenprobe H](../Transfer.md) · Lokalen Routerverkehr und Transit anhand von Zählerdifferenzen trennen.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf PC1 mit `ping 172.16.0.10` den freien Pfad zum DMZ-Server prüfen. Nach der Antwort mit Teil A, Schritt 2 zum Managementzugang fortfahren.

Die [ACL-Werkstatt](ACL-Werkstatt/README.md) bietet zusätzliche Wiederholungen zu Wildcards, Regelreihenfolge und gezielten Änderungen.

**Dauer:** 90 min · **Niveau:** mittel · **Nodes:** 1× unmanaged_switch, 5× iosv

Layer-3/4-Filter mit Standard-, Extended- und benannten ACLs, `established`, Logging und vty-Schutz, dazu CoPP (MQC auf der Control-Plane) zur Begrenzung von ICMP und Management-Verkehr.

**Lernziele:** Nach diesem Lab kannst du …

- Standard- und Extended-ACLs richtig aufbauen und platzieren.
- Die Richtung (in/out) einer ACL am Interface begründen.
- Control-Plane Policing einrichten und an den Zählern prüfen.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::5.2.a` | ACLs | 52 |
| `Ziel::5.2.b` | CoPP | 23 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
 PC1 ─┐
      ├─ SW ── R1 (Gi0/0 inside) ──Gi0/1── ISP (Lo0 8.8.8.8)
 PC2 ─┘        └ Gi0/2 ─ SRV (DMZ)
```

| Gerät | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 / Gi0/1 / Gi0/2 | 192.168.10.1/24 / 203.0.113.1/30 / 172.16.0.1/24 |
| ISP | Gi0/0 / Lo0 | 203.0.113.2/30 / 8.8.8.8/32 |
| PC1/PC2 | – | 192.168.10.11/.12 |
| SRV | – | 172.16.0.10 (HTTP an) |

Alle Netze sind ohne NAT erreichbar (der ISP routet das Kundennetz statisch zurück). Die vty-Lines von R1 erlauben Telnet nur für dieses Lab, in Produktion immer SSH.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A.

1. **Ausgangslage prüfen.** Teste ohne ACLs: PC1 öffnet die Webseite von SRV, PC1 pingt 8.8.8.8, der ISP pingt PC1.
   - **Prüfen:** Alles funktioniert. Das ist dein Vergleichspunkt.
2. **Zugang zum Router beschränken.** Lege `ip access-list standard MGMT` an, die nur 192.168.10.0/24 erlaubt. Binde sie mit `access-class MGMT in` unter `line vty 0 4`.
   - **Prüfen:** Telnet von PC1 auf R1 klappt, vom ISP nicht. `show access-lists MGMT` zählt die Treffer.
   - **Denkfrage:** Warum gehört die ACL an die Line und nicht an ein Interface?
3. **Eingangs-ACL am Internet-Übergang.** Erlaube eingehend an Gi0/1 nur: ICMP echo-reply, TCP-Antworten (`established`), TCP 80 zu SRV und DNS-Antworten (UDP mit Quellport 53). Schließe mit `deny ip any any log` ab.
   - **Prüfen:** PC1 erreicht weiter 8.8.8.8 und Webseiten. Der ISP kann PC1 nicht mehr anpingen, die letzte Zeile zählt mit und schreibt ins Log.
   - **Denkfrage:** Am Ende jeder ACL steht ohnehin ein unsichtbares `deny any`. Wozu dann eine eigene Deny-Zeile?
4. **Richtung und Ort.** Überlege, bevor du es ausprobierst:
   - **Denkfrage:** Was würde dieselbe ACL bewirken, wenn sie `out` an Gi0/1 hinge? Und wohin setzt man Standard- bzw. Extended-ACLs?
5. **DMZ-Regeln.** SRV darf keine Verbindungen ins LAN aufbauen, aber auf Anfragen aus dem LAN antworten. ACL `DMZ-IN` eingehend an Gi0/2:
   - `5 permit tcp 172.16.0.0 0.0.0.255 eq www 192.168.10.0 0.0.0.255 established` (Antworten des Webservers)
   - `6 permit icmp 172.16.0.0 0.0.0.255 192.168.10.0 0.0.0.255 echo-reply` (Antworten auf Pings)
   - `10 deny ip 172.16.0.0 0.0.0.255 192.168.10.0 0.0.0.255`, dann `20 permit ip any any`

   Aus dem LAN in die DMZ sind nur TCP 80 und ICMP erlaubt. ACL `LAN-IN` eingehend an Gi0/0: diese beiden erlauben, den Rest Richtung DMZ verbieten, alles andere erlauben, damit das Internet erreichbar bleibt.
   - **Prüfen:** Ein Ping von SRV ins LAN scheitert. PC1 erreicht die Webseite auf SRV und kann SRV anpingen.
   - **Denkfrage:** Was würde passieren, wenn in `DMZ-IN` nur die Deny-Zeile stünde?
6. **Reihenfolge und Zähler.** Füge in eine benannte ACL mit einer Sequenznummer eine Zeile zwischen zwei bestehende ein (`15 permit …`).
   - **Prüfen:** `show access-lists` zeigt die neue Zeile an Position 15 und die Treffer pro Zeile.
   - **Denkfrage:** Wie erkennst du an den Zählern eine Zeile, die nie greifen kann?
7. **Control-Plane Policing.** Lege Class-Maps an für ICMP, für Management (Telnet und SSH aus dem LAN) und für Routing-Protokolle. Begrenze in `policy-map COPP` ICMP mit `police rate 64000 bps conform-action transmit exceed-action drop`. Binde die Policy mit `control-plane` und `service-policy input COPP`.
   - **Prüfen:** Lies auf R1 zuerst `show policy-map control-plane`. Pinge dann von PC1 die R1-LAN-Adresse 192.168.10.1 und vergleiche die ICMP-Klasse erneut. Die WAN-ACL aus Schritt 3 verwirft eingehende Echo Requests vom ISP bereits am Interface. Eine kleine Pingserie belegt die Klassifizierung durch steigende Treffer. Der Zähler `exceeded` steigt erst, wenn die am Policer ankommende Last seine Rate und Burst-Toleranz überschreitet.
8. **Grenzen von CoPP.**
   - **Denkfrage:** Warum schützt CoPP nicht vor Verkehr, der nur durch den Router hindurchgeht? Was ist Control Plane Protection (CPPr)?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 2:** `access-class` prüft nur Verbindungen auf die Lines, also zum Router selbst, egal über welches Interface sie kommen. Eine Interface-ACL müsste auf jedem Interface stehen und würde auch Durchgangsverkehr prüfen.
- **Zu 3:** Das unsichtbare Deny zählt nicht mit und loggt nichts. Eine eigene Zeile mit `log` zeigt dir, was verworfen wird und wie oft. Das hilft bei der Fehlersuche und bei Angriffen.
- **Zu 4:** `out` an Gi0/1 würde den Verkehr ins Internet prüfen. Dort sind aber nur Antworten erlaubt, also käme aus dem LAN nichts mehr hinaus. Faustregel: Standard-ACLs nah ans Ziel, weil sie nur die Quelle kennen. Extended-ACLs nah an die Quelle, damit unerwünschter Verkehr gar nicht erst durchs Netz läuft.
- **Zu 5:** Dann würden auch die Antworten von SRV an das LAN verworfen. PC1 könnte die Webseite nicht mehr laden, obwohl die Anfrage erlaubt ist. Eine ACL ohne Zustand muss den Rückweg ausdrücklich erlauben.
- **Zu 6:** Eine Zeile bleibt bei 0, obwohl passender Verkehr läuft. Dann fängt eine weiter oben stehende, breitere Zeile denselben Verkehr vorher ab.
- **Zu 8:** CoPP sitzt vor der CPU und sieht nur Pakete an den Router selbst. Durchgangsverkehr wird in der Data Plane weitergeleitet und erreicht die CPU nie. CPPr teilt die Control Plane feiner auf (Host, Transit, CEF-Exception) und kann zum Beispiel Pakete an geschlossene Ports früh verwerfen.

</details>

## Teil B – Reparieren

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **4 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** Seit der ACL am Edge erreicht das LAN 8.8.8.8 nicht mehr. **Soll:** Antworten auf eigene Pings kommen durch, Echo Requests vom ISP bleiben gesperrt, und die abschließende Sperre protokolliert.

**Ticket 2:** SRV kann trotz `deny` ins LAN pingen. **Soll:** Der Ping von SRV ins LAN scheitert.

**Ticket 3:** R1 beantwortet Pings, die CoPP-Klasse `CM-ICMP` zählt aber nichts. **Soll:** Pings an R1 erhöhen den Zähler, eine Ping-Flut wird begrenzt.

**Ticket 4:** Telnet von PC1 auf R1 wird sofort getrennt, obwohl PC1 im Management-Netz liegt. **Soll:** PC1 sieht die Anmeldung.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Seit der ACL am Edge scheitert der Ping zu 8.8.8.8. Prüfe die Reihenfolge der Regeln und die Zähler vor und nach dem Ping. Kontrolliere nach jeder Änderung die tatsächlich vorhandenen Zeilen. IOSv kann eine identische Regel mit anderer Sequenznummer ignorieren. Belege nach der Reparatur die erlaubten Echo Replies und die weiterhin blockierten Echo Requests vom ISP mit getrennten Zählern. Die abschließende Sperre muss protokollieren.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

SRV kann trotz `deny` ins LAN pingen.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Lies auf R1 die Zähler für CM-ICMP mit `show policy-map control-plane`. Sende von SRV fünf Pings an 172.16.0.1 und vergleiche die Differenz. Warum fehlt der Treffer trotz Antwort? Prüfe nach der Korrektur mit `ping 172.16.0.1 repeat 15 size 500` erneut. Unterscheide Klassifizierung, conform und exceed. Die genaue Zahl der Drops hängt vom Timing ab. Prüfe separat, dass Transitverkehr die lokale Klasse nicht erhöht.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

Telnet von PC1 auf R1 wird sofort getrennt, obwohl PC1 im Management-Netz liegen soll.

</details>

## Verifikation
```
show access-lists
show ip interface Gi0/1 | include access list
show policy-map control-plane
show class-map
telnet 192.168.10.1                 ! von PC1 und vom ISP
```

| Test | Das solltest du sehen |
|---|---|
| Telnet von PC1 / vom ISP auf R1 | PC1 kommt durch, der ISP nicht |
| `show access-lists` | steigende Zähler bei den Zeilen, die du getestet hast |
| `show policy-map control-plane` | Treffer der ICMP-Klasse nach Pings an R1, bei Überschreitung der Policerrate zusätzlich Pakete unter exceeded |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Eine ACL hat als letzte Zeile `permit ip any any`, ganz oben aber `deny ip any any`. Was passiert?
<details><summary>Antwort</summary>

**Alles wird verworfen.** Eine ACL hört beim ersten Treffer auf. `deny ip any any` passt auf jedes Paket, die Zeilen darunter werden nie erreicht.

</details>

2. Wie unterscheidet sich `established` von einer zustandsbehafteten Firewall?
<details><summary>Antwort</summary>

**`established` prüft nur Flags im Paket, eine Firewall kennt die Verbindung.** Die ACL lässt jedes TCP-Paket mit gesetztem ACK oder RST durch, auch ein gefälschtes. Eine zustandsbehaftete Firewall merkt sich jede Verbindung und lässt nur echte Antworten zurück.

</details>

3. Warum verwirft CoPP den Transit-Ping nicht?
<details><summary>Antwort</summary>

**Weil CoPP nur Verkehr an den Router selbst prüft.** Ein Transit-Ping geht durch die Data Plane und erreicht die Control Plane nie.

</details>

## Teil D – Ausbau

[**Aufgaben zu Teil D**](AUSBAU.md) · 80 min · Startdatei [`topology-ausbau.yaml`](topology-ausbau.yaml), Teil A ist darin fertig konfiguriert.

Drei Stufen ohne Befehlsliste: IPv6-ACL mit Nachbarerkennung, zeitgesteuerte Regel samt Rückweg, Ausnahmen in CoPP-Klassen. Beginne erst, wenn du Teil A und B ohne Lösung schaffst.

## Prüfungsbezug
- ACLs werden von oben nach unten geprüft, der erste Treffer gilt, am Ende steht ein unsichtbares `deny any`.
- Standard-ACLs prüfen nur die Quelle, Extended-ACLs auch Ziel, Protokoll und Ports.
- `established` prüft nur die Flags ACK und RST, ohne Verbindungstabelle.
- `access-class` an Lines, `ip access-group` an Interfaces.
- CoPP schützt nur die Control Plane, nicht den Durchgangsverkehr.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
- `solutions/AUSBAU.md`: Lösung zu Teil D (Spoiler!)
