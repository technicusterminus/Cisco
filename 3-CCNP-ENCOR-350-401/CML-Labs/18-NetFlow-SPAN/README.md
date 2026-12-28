# Lab 18 – Flexible NetFlow, SPAN und RSPAN

**Direkt RSPAN üben** · Importiere [18B](Spiegelung/topology.yaml) und folge der [praktischen Abnahme](Spiegelung/README.md). Einzelprüfung mit `python Labs-Quelle/abnahme.py 18 --rspan`.

**Direkt ERSPAN üben** · Importiere [18C](ERSPAN/topology.yaml) und folge der [praktischen Abnahme](ERSPAN/README.md). Einzelprüfung mit `python Labs-Quelle/abnahme.py 18 --erspan`.

**Gesamtes Lab** · Sichere zuerst die NetFlow-Ausgaben im Grundlab (bei Reparatur `topology-repair.yaml`). Wechsle danach zu 18B und 18C. Die 19 Punkte umfassen drei NetFlow-Punkte, zwei Verständnisfragen und je sieben Punkte für RSPAN und ERSPAN. Für den [Ticket-Grader](README-grader.md) gibt es weiterhin die separate [Grader-Topologie](topology-repair-grader.yaml).

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 18` starten.

### So sammelst du die 19 Punkte

| Teil | Eingabe in der Reihenfolge des Prüfers | Punkte |
|---|---|---:|
| NetFlow | R1 mit `terminal length 0` vorbereiten. `show running-config` bis `end` und separat `show flow monitor MON cache` sichern. | 3 |
| Verständnis | Zwei Antworten zum Grundlab auswählen. Beachte die in der Frage genannten Ports und VLANs. | 2 |
| [RSPAN](Spiegelung/README.md) | SW1, SW2, TX, ANA2 | 7 |
| [ERSPAN](ERSPAN/README.md) | CSR, TX, CAP | 7 |

Schließe jeden Ausgabeblock mit `DONE` auf eigener Zeile ab. Die beiden Fragen beantwortest du direkt mit der jeweiligen Nummer. Halte die beiden TX-Konsolen auseinander. Bei RSPAN pingst du 192.0.2.12, bei ERSPAN 192.0.2.1.

**Vor der NetFlow-Abgabe** sende auf H1 `ping 10.20.20.10`. Rufe den Cache auf R1 sofort danach ab. Suche in derselben Ausgabe je einen Eintrag für 10.10.10.11 → 10.20.20.10 und die Gegenrichtung. Beide brauchen IP-Protokoll 1 und einen positiven Paketzähler. Bei einem leeren Cache prüfe zuerst mit `show flow interface` die Bindungen an Gi0/0. Wiederhole den Ping, falls die Einträge bereits abgelaufen sind.

**Gegenprobe** · Warte, bis die H1-Einträge aus dem Cache verschwunden sind. Sende denselben Ping nur auf H2. Vergleiche die Quelladressen. Auch bei zwei Einträgen fehlt jetzt der Nachweis für H1. Erzeuge vor der endgültigen Abgabe wieder Verkehr von H1.

**Praktische Fortsetzung** · [18B SPAN und RSPAN auf IOL-L2](Spiegelung/README.md) und [18C ERSPAN auf CSR1000v](ERSPAN/README.md). Die folgenden Papierübungen gehören zur älteren IOSvL2-Topologie.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf H1 mit `ping 10.20.20.10` den Server erreichen. Finde R1–SRV im Canvas; dort beobachtest du später den Export.

**Dauer:** 75 min · **Niveau:** mittel · **Nodes:** 2× iosvl2, 4× iosv

Im Grundaufbau konfigurierst und verifizierst du Flexible NetFlow. Die Konfigurationsauszüge für SPAN, RSPAN und ERSPAN setzt du in den Zusatzaufbauten 18B und 18C mit deren Portnummern und Adressen um. IOSvL2 übernimmt hier reguläres Switching, da Cisco [Port-Mirroring auf IOSvL2](https://developer.cisco.com/docs/modeling-labs/2-10/iosvl2/) als nicht unterstützt aufführt.

**Lernziele:** Nach diesem Lab kannst du …

- Flexible NetFlow mit Record, Exporter und Monitor einrichten.
- SPAN, RSPAN und ERSPAN anhand von konkreten Vorgaben konfigurieren und die Prüfausgaben einordnen.
- Erklären, was NetFlow und SPAN zeigen und wo ihre Grenzen liegen.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::4.2` | Flexible NetFlow | 24 |
| `Ziel::4.3` | SPAN, RSPAN und ERSPAN | 22 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist NetFlow aufgebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
 H1 ─┐
     SW1 ─── R1 ─── SRV
 H2 ─┘└───── SW2
```

| Gerät | Interface | Adresse |
|---|---|---|
| R1 | Gi0/0 / Gi0/1 | 10.10.10.1/24 / 10.20.20.1/24 |
| H1 / H2 | Gi0/0 | 10.10.10.11 / 10.10.10.12 |
| SRV | Gi0/0 | 10.20.20.10 |

SW1 Gi0/0 führt zu R1 (Access VLAN 10), Gi0/1 zu SW2 (Trunk), Gi1/0 zu H1 und Gi1/1 zu H2. SW2 Gi0/0 führt zu SW1. Pinge vor der Übung von H1 und H2 den SRV.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A.

**Teil 1: Flexible NetFlow auf R1**

1. **Record anlegen.** Lege `flow record REC` an mit den Key-Feldern `match ipv4 source address`, `match ipv4 destination address`, `match ipv4 protocol`, `match transport source-port` und `match transport destination-port`. Dazu die Zähler `collect counter bytes` und `collect counter packets`.
   - **Denkfrage:** Was ist ein Flow, und was bewirken die `match`-Zeilen?
2. **Exporter anlegen.** Lege `flow exporter EXP` an mit `destination 10.20.20.10`, `transport udp 2055`, `source Gi0/1` und `export-protocol netflow-v9`.
   - **Denkfrage:** Wozu braucht NetFlow v9 Templates?
3. **Monitor anlegen und binden.** Verbinde Record und Exporter in `flow monitor MON`. Binde ihn an Gi0/0 mit `ip flow monitor MON input` (und `output`). Erzeuge Verkehr: Ping von H1 zu SRV, dazu einen Telnet-Versuch.
   - **Prüfen:** `show flow monitor MON cache` zeigt eigene Zeilen für ICMP und für TCP mit Zielport 23. Starte im CML-Workbench am Link R1–SRV einen Capture mit Filter `udp port 2055`. Erzeuge frische Flows und warte auf ihren Ablauf aus dem Cache. Der Capture belegt den Export, die Cache-Ausgabe belegt die Klassifizierung.
4. **Einordnen.**
   - **Denkfrage:** Was unterscheidet klassisches NetFlow, Flexible NetFlow, sFlow und IPFIX?

**Teil 2: Lokales SPAN als Konfigurationsübung**

Nutze die Schritte 5–7 auf einer Plattform, die die jeweilige Spiegelungsart unterstützt, oder notiere Konfiguration und erwartete Ausgaben auf Papier. In der Übung hängt ANA1 an SW1 Gi1/2 und ANA2 an SW2 Gi1/1. Die beiden Analyseknoten gehören zur Papierübung.

5. **Port spiegeln.** Konfiguriere auf SW1 `monitor session 1 source interface Gi1/0 both` und `monitor session 1 destination interface Gi1/2`.
   - **Prüfen:** `show monitor session 1` zeigt Quelle und Ziel. ANA1 sieht den Verkehr von H1.
   - **Denkfrage:** Was passiert mit dem Zielport?

**Teil 3: RSPAN und ERSPAN**

6. **Über zwei Switches spiegeln.** Lege VLAN 999 auf beiden Switches an und setze darunter `remote-span`. Erlaube es auf dem Trunk. SW1: `monitor session 2 source interface Gi1/1 both` und `monitor session 2 destination remote vlan 999`. SW2: `monitor session 2 source remote vlan 999` und `monitor session 2 destination interface Gi1/1`.
   - **Prüfen:** ANA2 sieht den Verkehr von H2. `show vlan remote-span` listet VLAN 999.
7. **ERSPAN verstehen.** So sähe eine ERSPAN-Quelle auf IOS XE aus:

   ```
   monitor session 3 type erspan-source
    source interface Gi1 both
    no shutdown
    destination
     erspan-id 10
     ip address 10.1.1.1
     origin ip address 10.1.1.2
   ```
   - **Auftrag:** Formuliere die Gegenstelle auf einem unterstützenden IOS-XE-Gerät. Die Ziel-IP ist dort lokal, ein Sniffer hängt am Zielport Gi2 und die Session muss ERSPAN-ID 10 annehmen.
   - **Prüfen:** Die Quell- und Zielsession müssen aktiv sein. Im Transport erwartest du IP mit GRE zwischen 10.1.1.2 und 10.1.1.1, am Zielport die ausgepackten Kopien. [Cisco ERSPAN-Konfiguration](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/lanswitch/configuration/xe-16/lanswitch-xe-16-book/lnsw-conf-erspan.html)
   - **Denkfrage:** Was unterscheidet SPAN, RSPAN und ERSPAN?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 1:** Ein Flow ist eine Folge von Paketen mit gleichen Key-Feldern. Die `match`-Zeilen legen diese Key-Felder fest, hier also Quell- und Ziel-IP, Protokoll und Ports. Die `collect`-Zeilen zählen nur mit und machen keinen neuen Flow auf. Klassisches NetFlow nutzte fest sieben Key-Felder: dazu noch ToS und Eingangs-Interface.
- **Zu 2:** Ein Template beschreibt, welche Felder in welcher Reihenfolge in den Datensätzen stehen. So kann der Collector auch frei definierte Records lesen. v5 hatte ein festes Format.
- **Zu 4:** Klassisches NetFlow hat feste Felder. Flexible NetFlow lässt dich Record, Exporter und Monitor selbst zusammenstellen. sFlow nimmt nur Stichproben aus dem Verkehr. IPFIX ist der IETF-Standard auf Basis von NetFlow v9 und wird auch NetFlow v10 genannt.
- **Zu 5:** Der Zielport gibt nur noch die Kopien aus. Er nimmt keinen normalen Verkehr mehr an und nimmt nicht an STP teil.
- **Zu 7:** SPAN spiegelt lokal auf einem Switch. RSPAN transportiert die Kopien in einem eigenen VLAN über Trunks zu einem anderen Switch, also nur auf Layer 2. ERSPAN verpackt die Kopien in GRE und schickt sie per IP an ein beliebiges Ziel, auch über Router hinweg.

</details>

## Teil B – Reparieren

Importiere `topology-repair.yaml`. In CML liegen **zwei NetFlow-Fehler** vor. Löse zuerst Ticket 1 und erzeuge danach neuen Verkehr für Ticket 2. Tickets 3 und 4 bearbeitest du anhand der angegebenen Konfiguration. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** Der Cache `show flow monitor MON cache` bleibt leer, obwohl Verkehr läuft. **Soll:** Eine Pingprobe steht sofort im Cache und wird später exportiert.

**Ticket 2:** Zwei TCP-Dienste desselben Servers erscheinen im Cache als ein einziger Flow. **Soll:** Verbindungen zu Port 80 und Port 443 ergeben zwei Einträge.

**Ticket 3 (Papier):** ANA2 empfängt keine RSPAN-Kopien. Die Sessions nutzen VLAN 999. Auf SW1 erlaubt der Trunk VLAN 10 und 999, auf SW2 nur VLAN 10. Welche Änderung und welche Prüfausgabe passen?

**Ticket 4 (Papier):** ANA1 hängt an SW1 Gi1/2. `show monitor session 1` meldet Gi1/0 als Source und Gi1/3 als Destination. Welche Zeile änderst du und was prüfst du danach?

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

`show flow monitor MON cache` ist leer, obwohl Verkehr läuft; prüfe auf R1 zuerst `show flow interface`. Unterscheide „has no cache“ vor der Bindung von einem vorhandenen Cache mit null aktuellen Einträgen nach dem Ablauf. Wiederhole dieselbe Pingprobe nach der Korrektur, lies den Cache sofort und prüfe nach dem Inaktivitätszeitraum `show flow monitor MON statistics` und `show flow exporter statistics`. Vergleiche die Zahl der abgelaufenen Flows mit den gesendeten Datensätzen. Ein Exportpaket kann mehrere Datensätze enthalten. Belege die Übertragung zusätzlich auf dem Link R1–SRV.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

Der Cache trennt Hostpaare und Protokolle. Wie trennst du zwei TCP-Dienste desselben Servers? Vergleiche die Schlüsselfelder mit Teil A. Löse bei gesperrtem Record zuerst die Monitorbindungen und die Record-Zuordnung. Stelle anschließend alle Bindungen wieder her. Teste von H1 `telnet 10.20.20.10 80` und `telnet 10.20.20.10 443`. Lies sofort die Zielports im Cache. Auch eine abgelehnte TCP-Verbindung erzeugt Pakete.

</details>

## Verifikation
```
show flow monitor MON cache
show flow monitor MON statistics
```

| Befehl | Das solltest du sehen |
|---|---|
| `show flow monitor MON cache` | Flows von H1 zu SRV, getrennt nach Protokoll und Port |
| `show flow monitor MON statistics` | Differenz von Flows added und Flows aged vor und nach der Pingprobe; den tatsächlichen Export auf dem Link R1–SRV belegen |
| CML-Link-Capture R1–SRV | NetFlow-v9-Verkehr an UDP 2055 nach Ablauf der Flow-Einträge |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Was sind Key-Felder und Non-Key-Felder in einem NetFlow-Record?
<details><summary>Antwort</summary>

**Key-Felder bestimmen, was ein Flow ist, Non-Key-Felder werden nur mitgezählt.** Key (`match`): z. B. Quell- und Ziel-IP, Protokoll, Ports. Pakete mit gleichen Key-Werten gehören zum selben Flow. Non-Key (`collect`): Bytes, Pakete, Zeitstempel, TCP-Flags.

</details>

2. RSPAN-Session steht, aber ANA2 sieht nichts. Typische Ursachen?
<details><summary>Antwort</summary>

**Das Remote-VLAN fehlt, ist nicht erlaubt oder die Sessions sind falsch.** Ist das VLAN als `remote-span` angelegt? Ist es auf allen Trunks dazwischen erlaubt? Hat der Ziel-Switch eine Session mit `source remote vlan`?

</details>

3. Warum kann man das Gerät bei hoher Last im SPAN-Betrieb falsch interpretieren?
<details><summary>Antwort</summary>

**Weil SPAN bei Überlast Pakete verliert und NetFlow nur Statistik liefert.** SPAN-Kopien haben niedrige Priorität. Wird es eng, verwirft der Switch sie. NetFlow zählt Flows, zeigt aber keine Paketinhalte. Merke: Fehlt etwas im Mitschnitt, fehlt es nicht unbedingt im echten Verkehr.

</details>

## Prüfungsbezug
- Ein Flow ist eine Paketfolge mit gleichen Key-Feldern.
- Flexible NetFlow besteht aus Record, Exporter und Monitor.
- NetFlow v9 und IPFIX arbeiten mit Templates.
- SPAN spiegelt lokal, RSPAN über ein Remote-VLAN, ERSPAN per GRE zu einer IP-Adresse.
- Ein SPAN-Zielport nimmt keinen normalen Verkehr an.

## Lösungen

<details><summary>ERSPAN-Gegenstelle (IOS XE, plattformabhängig)</summary>

```text
monitor session 4 type erspan-destination
 destination interface Gi2
 no shutdown
 source
  erspan-id 10
  ip address 10.1.1.1
```

</details>


- `solutions/R1.cfg`: Flexible NetFlow für die CML-Topologie
- `solutions/SW1.cfg` und `solutions/SW2.cfg`: Lösungen der SPAN- und RSPAN-Konfigurationsübung für unterstützende Plattformen
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
