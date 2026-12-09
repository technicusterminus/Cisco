# Lab 18 – Flexible NetFlow, SPAN und RSPAN

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf H1 mit `ping 10.20.20.10` den Server erreichen. Finde R1–SRV im Canvas; dort beobachtest du später den Export.

**Dauer:** 75 min · **Niveau:** mittel · **Nodes:** 2× iosvl2, 4× iosv

In CML konfigurierst und verifizierst du Flexible NetFlow. SPAN, RSPAN und ERSPAN übst du anhand von Konfigurationsauszügen. IOSvL2 übernimmt hier reguläres Switching, da Cisco [Port-Mirroring auf IOSvL2](https://developer.cisco.com/docs/modeling-labs/2-10/iosvl2/) als nicht unterstützt aufführt.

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
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

**Teil 1: Flexible NetFlow auf R1**

1. **Record anlegen.** Lege `flow record REC` an mit den Key-Feldern `match ipv4 source address`, `match ipv4 destination address`, `match ipv4 protocol`, `match transport source-port` und `match transport destination-port`. Dazu die Zähler `collect counter bytes` und `collect counter packets`.
   - **Prüfen:** `show flow record REC` listet fünf `match`-Felder und zwei `collect`-Zähler.
   - **Denkfrage:** Was ist ein Flow, und was bewirken die `match`-Zeilen?
2. **Exporter anlegen.** Lege `flow exporter EXP` an mit `destination 10.20.20.10`, `transport udp 2055`, `source Gi0/1` und `export-protocol netflow-v9`.
   - **Prüfen:** `show running-config | section flow exporter` zeigt `destination 10.20.20.10`, `transport udp 2055` und `export-protocol netflow-v9`.
   - **Denkfrage:** Wozu braucht NetFlow v9 Templates?
3. **Monitor anlegen und binden.** Verbinde Record und Exporter in `flow monitor MON`. Binde ihn an Gi0/0 mit `ip flow monitor MON input` (und `output`). Erzeuge Verkehr: Ping von H1 zu SRV, dazu einen Telnet-Versuch.
   - **Erst vorhersagen:** Für welche Verkehrsarten erwartest du eigene Zeilen im Cache?
   - **Prüfen:** `show flow monitor MON cache` zeigt eigene Zeilen für ICMP und für TCP mit Zielport 23. Starte im CML-Workbench am Link R1–SRV einen Capture mit Filter `udp port 2055`. Erzeuge frische Flows und warte auf ihren Ablauf aus dem Cache. Der Capture belegt den Export, die Cache-Ausgabe belegt die Klassifizierung.
4. **Einordnen.**
   - **Prüfen:** Du kannst für jedes der vier Verfahren sagen, ob es Pakete stichprobenartig erfasst oder Flows vollständig zählt und ob das Exportformat fest oder per Template beschrieben ist.
   - **Denkfrage:** Was unterscheidet klassisches NetFlow, Flexible NetFlow, sFlow und IPFIX?

**Teil 2: Lokales SPAN als Konfigurationsübung**

IOSvL2 kann keine Ports spiegeln. Für den Live-Versuch importierst du deshalb `topology-span.yaml` als eigenes Lab: IOL-L2-Switches für SPAN und RSPAN, ein CSR1000v als ERSPAN-Quelle, Nachweis per Paketmitschnitt in CML. Die Schritte 5–7 hier sind die Kurzfassung für Papier. In der Übung hängt ANA1 an SW1 Gi1/2 und ANA2 an SW2 Gi1/1. Die beiden Analyseknoten gehören zur Papierübung.

5. **Port spiegeln.** Konfiguriere auf SW1 `monitor session 1 source interface Gi1/0 both` und `monitor session 1 destination interface Gi1/2`.
   - **Erst vorhersagen:** Welchen Verkehr sieht ANA1, und welchen nicht?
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

Importiere `topology-repair.yaml`. In CML liegen **drei NetFlow-Fehler** vor. Löse zuerst Ticket 1 und erzeuge danach neuen Verkehr für Ticket 2 und 3. Tickets 4 und 5 bearbeitest du anhand der angegebenen Konfiguration. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** `show flow monitor MON cache` ist leer, obwohl Verkehr läuft; prüfe auf R1 zuerst `show flow interface`. Unterscheide „has no cache“ vor der Bindung von einem vorhandenen Cache mit null aktuellen Einträgen nach dem Ablauf. Wiederhole dieselbe Pingprobe nach der Korrektur, lies den Cache sofort und prüfe später die Statistik sowie den Export auf R1–SRV.

**Ticket 2:** Im Flow-Cache stehen nur noch Einträge je Host-Paar und Protokoll, Anwendungen (Ports) lassen sich nicht unterscheiden.

**Ticket 3:** Der Flow-Cache füllt sich, aber auf SRV kommen keine NetFlow-Daten an. Im Capture auf dem Link R1–SRV mit Filter `udp port 2055` fehlt der Verkehr an 10.20.20.10. Prüfe, wohin der Exporter seine Datensätze schickt.

**Ticket 4 (Papier):** ANA2 empfängt keine RSPAN-Kopien. Die Sessions nutzen VLAN 999. Auf SW1 erlaubt der Trunk VLAN 10 und 999, auf SW2 nur VLAN 10. Welche Änderung und welche Prüfausgabe passen?

**Ticket 5 (Papier):** ANA1 hängt an SW1 Gi1/2. `show monitor session 1` meldet Gi1/0 als Source und Gi1/3 als Destination. Welche Zeile änderst du und was prüfst du danach?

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

4. Wie transportieren SPAN, RSPAN und ERSPAN die gespiegelten Pakete?
<details><summary>Antwort</summary>

**SPAN bleibt auf einem Switch, RSPAN nutzt ein eigenes VLAN, ERSPAN einen GRE-Tunnel.** RSPAN trägt die Kopien per Layer 2 über Trunks zu einem anderen Switch. ERSPAN verpackt sie in GRE und kann sie deshalb auch über ein geroutetes Netz schicken.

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
