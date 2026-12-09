# Lab 17 – QoS mit MQC: Markieren, Policing, Shaping, LLQ

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf H1 mit `ping 10.0.20.10` SRV erreichen. Verfolge den Echo Request über R1 vom LAN- zum WAN-Port. Diese beiden Links brauchst du für den Markierungsvergleich.

**Dauer:** 90 min · **Niveau:** mittel bis schwer · **Nodes:** 1× unmanaged_switch, 6× iosv

Branch-Router mit schmaler WAN-Strecke (2 Mbit/s): Klassifizieren und Markieren am Rand, Hierarchical Shaping mit Child-Queueing (LLQ/CBWFQ) am WAN-Ausgang, Policing auf dem Gast-Netz und WRED. Verkehr erzeugst du mit Pings und DSCP-Werten (`tos`).

**Lernziele:** Nach diesem Lab kannst du …

- Verkehr mit MQC klassifizieren und markieren.
- LLQ, Policing und Shaping konfigurieren und ihre Wirkung an den Zählern ablesen.
- Die Trust Boundary begründen und Fehler in Klassen und Bindungen finden.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::1.4` | QoS-Konfigurationen | 48 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
 H1 (Voice) ─┐
 H2 (Video) ─┼─ SW ── R1 ═══ WAN (shaped 2 Mbit/s) ═══ R2 ── SRV
 H3 (Gast)  ─┘      Gi0/0    Gi0/1                       Gi0/0
```

| Link | Netz |
|---|---|
| LAN | 192.168.10.0/24 (R1 .1, H1 .11, H2 .12, H3 .13) |
| R1 Gi0/1 – R2 Gi0/0 | 10.0.12.0/30 (R1 .1, R2 .2) |
| R2 Gi0/1 – SRV | 10.0.20.0/24 (R2 .1, SRV .10) |

Statische Routen sind vorhanden. Ping-Quellen: H1 Ping mit `tos 184` (EF, DSCP 46), H2 mit `tos 136` (AF41), H3 zunächst ohne Markierung, für die Gegenprobe mit ToS 184.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

1. **Trust Boundary festlegen.** H1 und H2 sind vertrauenswürdig, ihre Markierung bleibt. H3 (Gast) wird auf DSCP 0 zurückgesetzt. Baue dafür eine ACL für H3, eine `class-map` darauf und eine `policy-map MARK` mit `set dscp default`. Binde sie mit `service-policy input MARK` an Gi0/0.
   - **Prüfen:** `show policy-map interface Gi0/0 input` zählt Pakete in der Gast-Klasse, sobald H3 sendet. Die Klassen von H1 und H2 bleiben unberührt.
   - **Gegenprobe:** Starte Captures auf SW–R1 und R1–R2. Sende auf H1 und H3 nacheinander wenige Echo Requests an 10.0.20.10 mit ToS 184. Auf H1 und H3 eignet sich derselbe Befehl: `ping 10.0.20.10 repeat 5 timeout 1 tos 184`. Filtere in Wireshark mit `icmp.type == 8 && (ip.src == 192.168.10.11 || ip.src == 192.168.10.13)`. Vergleiche für jede Quelle dieselbe ICMP-Sequenznummer auf beiden Links und lies im IPv4-Header DSCP ab. Am Eingang müssen beide EF (46) tragen, am Ausgang H1 EF und H3 Default (0). Notiere je ein Paket pro Quelle und Link. Ein Gast-Klassentreffer allein belegt die Änderung am Paket nicht.
   - **Denkfrage:** Warum darf man nicht jedem Endgerät seine Markierung glauben?
2. **Klassen anlegen.** Lege an: `class-map match-any VOICE` mit `match dscp ef`, `VIDEO` mit `match dscp af41` und `CRIT` mit `match dscp af31`.
   - **Prüfen:** `show class-map` listet VOICE, VIDEO und CRIT jeweils als `match-any` mit ihrem DSCP-Wert.
   - **Denkfrage:** Wann ist `match-any` nötig, und was passiert bei `match-all` mit zwei verschiedenen DSCP-Werten?
3. **Warteschlangen (Child-Policy).** Baue `policy-map QUEUE`: VOICE mit `priority percent 20`, VIDEO mit `bandwidth percent 30`, CRIT mit `bandwidth percent 25`, `class class-default` mit `fair-queue` und `random-detect dscp-based`.
   - **Prüfen:** `show policy-map QUEUE` zeigt für VOICE eine Priority-Zeile mit 20 % und für VIDEO und CRIT Bandwidth-Zeilen mit 30 % und 25 %.
   - **Denkfrage:** Was unterscheidet die Priority-Queue (LLQ) von `bandwidth` (CBWFQ)?
4. **Shaper als Parent.** Baue `policy-map WAN` mit `class class-default`, darin `shape average 2000000` und `service-policy QUEUE`. Binde sie mit `service-policy output WAN` an Gi0/1.
   - **Erst vorhersagen:** Welche Rate zeigt der Shaper, und wie viele Klassen stehen darunter?
   - **Prüfen:** `show policy-map interface Gi0/1` zeigt den Shaper mit 2 Mbit/s und darunter die vier Klassen.
   - **Denkfrage:** Warum braucht man den Shaper, obwohl Gi0/1 viel schneller ist?
5. **Gast begrenzen.** Ergänze in der Gast-Klasse von `MARK` einen Policer: `police rate 256000 bps conform-action transmit exceed-action drop`.
   - **Erst vorhersagen:** Welcher Zähler des Policers steigt bei schnellen großen Pings von H3?
   - **Prüfen:** `show policy-map interface Gi0/0 input` zeigt in der Gast-Klasse die Zähler `conformed` und `exceeded`. Bei schnellen großen Pings von H3 steigt `exceeded`.
   - **Denkfrage:** Was ist der Unterschied zwischen Policing und Shaping?
6. **Unter Last testen.** Pinge gleichzeitig von H1 (`tos 184`), H2 (`tos 136`) und H3 mit `repeat 1000 size 1200` zu SRV.
   - **Prüfen:** Erfasse vor und nach dem Versuch auf Gi0/0 die conform/exceed-Zähler des Policers und auf Gi0/1 angebotene Rate, Shaper und Drops je Child-Klasse. Halte Messintervall und Differenzen fest. Erst bei belegter Überlast lässt sich das Queueing bewerten. Null Egress-Drops sind ein zulässiges Ergebnis.
   - **Denkfrage:** An welcher Stelle könnte der Gaststrom bereits vor dem Shaper Pakete verlieren? Welche Beobachtung würde diese Erklärung stützen?
7. **Begriffe ordnen.**
   - **Prüfen:** Du kannst für EF, AF41 und AF31 den DSCP-Dezimalwert nennen und Tail Drop gegen WRED in einem Satz abgrenzen.
   - **Denkfrage:** Was bedeuten EF, AF, CS und BE? Was ist der Unterschied zwischen Tail Drop und WRED und zwischen Congestion Management und Congestion Avoidance?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 1:** Jedes Endgerät kann seine Pakete selbst als EF markieren. Ein Gast würde damit der echten Sprache die Priority-Queue wegnehmen. Deshalb vertraut man Markierungen nur ab einer festgelegten Grenze, meist am Access-Port, und nur bei bekannten Geräten wie IP-Telefonen.
- **Zu 2:** `match-any` trifft, sobald eine der Bedingungen passt. Bei nur einer Bedingung ist es gleich, ob any oder all. `match-all` mit zwei verschiedenen DSCP-Werten trifft nie, weil ein Paket nur einen DSCP-Wert hat.
- **Zu 3:** Die Priority-Queue wird immer zuerst bedient, das hält Verzögerung und Jitter klein. Damit sie die anderen nicht aushungert, begrenzt ein eingebauter Policer sie bei Stau auf die konfigurierte Rate. `bandwidth` garantiert nur einen Mindestanteil, ohne Vorrang.
- **Zu 4:** Warteschlangen greifen nur, wenn das Interface selbst überlastet ist. Gi0/1 schafft weit mehr als 2 Mbit/s, also staut sich beim Router nichts. Der Provider würde stattdessen wahllos verwerfen. Der Shaper erzeugt den Engpass von 2 Mbit/s im Router selbst, und erst damit wirken die Warteschlangen.
- **Zu 5:** Policing verwirft oder markiert um, was über der Rate liegt, sofort und ohne Puffer. Es geht in beide Richtungen. Shaping puffert den Überschuss und sendet ihn später. Das glättet den Verkehr, kostet aber Verzögerung, und geht nur ausgehend.
- **Zu 6:** Steigt der exceed/drop-Zähler der Gastklasse, verwirft der Eingangs-Policer. Drops in einer Ausgangsklasse haben einen eigenen Zähler. Anzahl und Größe der Pings bestimmen die angebotene Rate erst zusammen mit der gemessenen Sendedauer.
- **Zu 7:** EF (Expedited Forwarding) für Sprache, AF (Assured Forwarding) in vier Klassen mit je drei Drop-Stufen, CS (Class Selector) kompatibel zu IP Precedence, BE (Best Effort) = DSCP 0. Tail Drop verwirft erst, wenn die Warteschlange voll ist, und trifft dann alle Verbindungen gleichzeitig. WRED verwirft vorher zufällig und nach Markierung gewichtet. Congestion Management heißt einreihen und bedienen (CBWFQ, LLQ). Congestion Avoidance heißt Stau vermeiden, bevor er entsteht (WRED).

</details>

## Teil B – Reparieren

Arbeitsfolge für den gemeinsamen Startstand: 2 → 3 → 1 → 4. Behalte jede Korrektur für die nächste Etappe bei. Nimm nur vorübergehende Testeingriffe zurück. Die Symptomangaben gelten jeweils nach den vorangehenden Reparaturen.

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **5 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** Lies den VOICE-Paketzähler auf R1 Gi0/1, sende von H1 fünf EF-Echo-Requests und lies erneut ab. Am WAN-Ausgang ist EF sichtbar, aber der VOICE-Zähler wächst nicht wie erwartet. Belege nach der Reparatur die Zunahme mit derselben Probe.

**Ticket 2:** Prüfe mit `show policy-map interface Gi0/1`, ob R1 ausgehende Pakete der WAN-Policy übergibt. Vergleiche die Richtung mit dem Weg eines Echo Requests von H1 zu SRV. Belege nach der Korrektur die aktive Bindung und die sichtbare Child-Policy.

**Ticket 3:** Vergleiche am WAN-Ausgang `target shape rate` in Bit/s mit der vereinbarten WAN-Rate von 2 Mbit/s. Notiere Istwert, Sollwert und den nach der Korrektur angezeigten Wert. Eine einzelne Ping-Laufzeit reicht zur Ratenmessung nicht aus.

**Ticket 4:** Sende nacheinander von H3 und H1 fünf EF-Echo-Requests. Prüfe einzeln, welcher Strom den VOICE-Zähler erhöht. Weise anschließend mit der Paketgegenprobe aus Teil A nach, dass nur der vertrauenswürdige Strom am WAN-Ausgang EF behält.

**Ticket 5:** Unter Last schwankt die Verzögerung der Sprache, obwohl VOICE klassifiziert wird und Pakete zählt. Prüfe in `show policy-map interface Gi0/1`, wie die Klasse VOICE bedient wird.

## Verifikation
```
show policy-map interface GigabitEthernet0/1
show policy-map interface GigabitEthernet0/0
show class-map
show policy-map WAN
```

| Befehl | Das solltest du sehen |
|---|---|
| `show policy-map interface Gi0/1` | VOICE zählt die EF-Probe von H1. Lies für die LLQ zusätzlich `b/w exceed drops` ab. |
| | Policer- und Queue-Drops getrennt als Vorher/Nachher-Differenzen erfassen |
| `show policy-map interface Gi0/0` | Teil A nach Schritt 5: Die H3-Probe erhöht die Summe aus conform und exceed. Im Reparaturstand ohne Policer lies stattdessen die Gast-Klassentreffer und „Packets marked“ ab. Ein Anstieg von exceed belegt eine Überschreitung, null zusätzliche exceed-Pakete sind bei kleiner Last plausibel. |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Warum sind EF-Pakete in der LLQ trotzdem nicht unbegrenzt?
<details><summary>Antwort</summary>

**Weil ein eingebauter Policer die Priority-Queue begrenzt.** Sie darf nur die konfigurierte Rate nutzen, wenn es eng wird. Sonst könnte Sprache alle anderen Klassen aushungern.

</details>

2. `show policy-map interface` zeigt in der Klasse VIDEO null Pakete, obwohl Video läuft. Was prüfst du?
<details><summary>Antwort</summary>

**Die Match-Bedingung, die Bindung und ob vorher umgeschrieben wird.** Passt der DSCP-Wert? Steht da `match-all` mit mehreren Werten? Wird DSCP auf dem Weg überschrieben? Hängt die Policy am richtigen Interface in der richtigen Richtung?

</details>

3. Wann `police` statt `shape` für das Gästenetz?
<details><summary>Antwort</summary>

**Wenn Überschuss sofort verworfen werden soll.** Policing setzt eine harte Obergrenze ohne Puffer. Shaping würde Gast-Pakete zwischenspeichern und dadurch Verzögerung erzeugen.

</details>

4. Wo setzt man Klassifizierung und Markierung, und wo die Warteschlangen?
<details><summary>Antwort</summary>

**Markieren nah an der Quelle, Warteschlangen am Engpass.** Markiert wird eingehend an der Trust Boundary, damit alle folgenden Geräte nur noch den DSCP-Wert lesen müssen. Warteschlangen wirken nur ausgehend und nur, wenn sich dort Pakete stauen, also am langsameren WAN-Ausgang.

</details>

## Prüfungsbezug
- DSCP: EF = 46, AF41 = 34, AF31 = 26, CS3 = 24, BE = 0.
- Policing wirkt ein- und ausgehend, Shaping nur ausgehend.
- Bei Überlast begrenzt `priority percent 20` in diesem Lab den bevorzugten Voice-Verkehr. Lies Überschreitungen bei `b/w exceed drops` ab.
- Rechne für diese Hierarchie mit der Parent-Rate von 2 Mbit/s: Für VOICE, VIDEO und CRIT ergeben sich 400, 600 und 500 kbit/s. Vergleiche mit den Angaben der Child-Policy.
- Warteschlangen greifen nur bei Überlast. Auf schnellen Ethernet-Interfaces braucht es dafür oft einen Shaper als Parent.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
