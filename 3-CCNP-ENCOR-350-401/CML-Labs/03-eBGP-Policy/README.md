# Lab 03 – eBGP Dual-Homing und Policy

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 03` starten.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Prüfe vor dem BGP-Peering die vier Direktverbindungen: auf R1 mit `ping 10.12.0.2` und `ping 10.13.0.2`, auf R4 mit `ping 10.24.0.1` und `ping 10.34.0.1`. Wiederhole den Ping nach der ersten ARP-Auflösung. Bleibt ein Nachbar unerreichbar, vergleiche auf beiden Enden `show ip interface brief`, `show ip arp` und die CML-Verkabelung mit der Linktabelle. Für den Best-Path-Vergleich müssen beide Providerpfade funktionieren.

**Dauer:** 90 min · **Niveau:** mittel bis schwer · **Nodes:** 4× iosv

**Image auswählen.** Auf dem getesteten CML-Controller waren in zwei IOSv-Importen unterschiedliche Direktverbindungen trotz `up/up` unerreichbar. Für diesen Controller empfehlen wir IOL XE: [Aufbau](topology-iol.yaml) und [Reparatur](topology-repair-iol.yaml). Adressierung, AS-Nummern und Aufgaben sind gleich. Auf IOL heißen die Ports `Ethernet0/0` und `Ethernet0/1`; auf IOSv `GigabitEthernet0/0` und `GigabitEthernet0/1`.

Kunde mit zwei Providern: eBGP-Sessions, Best-Path-Auswahl, Local-Preference, AS-Path-Prepending, MED, No-Transit-Filter und Soft-Reset. Private AS-Nummern dienen nur der Übung.

**Lernziele:** Nach diesem Lab kannst du …

- Eine eBGP-Anbindung an zwei Provider aufbauen und Präfixe gezielt ankündigen.
- Mit Route-Maps und Local Preference den Ausgang steuern.
- Verhindern, dass das eigene AS zum Transit zwischen den Providern wird.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.2.c` | Direktes eBGP | 61 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
          AS 65010                 AS 65100
        ┌── R2 ──────────┐
 AS 65001│  Gi0/0   Gi0/1│
   R1 ───┤               ├── R4  (Internet, 198.51.100.0/24)
        │  Gi0/0   Gi0/1│
        └── R3 ──────────┘
          AS 65020
```

| Link | Netz | Seiten |
|---|---|---|
| R1–R2 | 10.12.0.0/30 | R1 .1 / R2 .2 |
| R1–R3 | 10.13.0.0/30 | R1 .1 / R3 .2 |
| R2–R4 | 10.24.0.0/30 | R2 .1 / R4 .2 |
| R3–R4 | 10.34.0.0/30 | R3 .1 / R4 .2 |

R1 = Kunde (AS 65001) mit **203.0.113.0/24** (statisch Null0, darin Lo10 203.0.113.10/32 als Testendpunkt). R2 = ISP-A (AS 65010), R3 = ISP-B (AS 65020), R4 = Internet (AS 65100) mit **198.51.100.0/24** (Lo1). Router-IDs: R1 1.1.1.1, R2 **20.20.20.20**, R3 3.3.3.3, R4 4.4.4.4. Die Absicht: Ohne Policy herrscht Gleichstand bis zu den letzten Tie-Breakern (ältester eBGP-Pfad, dann niedrigere Router-ID). Dabei gewinnt leicht ISP-B, also das Gegenteil des Ziels. Notiere den tatsächlichen Gewinner vor jeder Policy-Änderung.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

1. **eBGP-Sessions aufbauen.** Verbinde R1–R2, R1–R3, R2–R4 und R3–R4 über die direkten Interface-Adressen. Setze die Router-IDs wie oben mit `bgp router-id`.
   - **Beispiel für die erste Verbindung:** Auf R1 unter `router bgp 65001` den Peer `neighbor 10.12.0.2 remote-as 65010` anlegen. Auf R2 unter `router bgp 65010` die Gegenrichtung mit `neighbor 10.12.0.1 remote-as 65001` konfigurieren. Übertrage das Muster anhand der Linktabelle auf die restlichen Verbindungen.
   - **Prüfen:** `show ip bgp summary` zeigt bei jedem Nachbarn eine Zahl in der letzten Spalte, also Established. Eine 0 ist vor der ersten Präfixankündigung normal. Idle oder Active sind Sitzungszustände.
2. **Präfixe ankündigen.** R1 kündigt 203.0.113.0/24 an, R4 kündigt 198.51.100.0/24 an. Beide Präfixe brauchen eine passende Route in der Routing-Tabelle.
   - **Prüfen:** Warte auf R1, bis `show ip bgp 198.51.100.0` zwei gültige Pfade für das /24 zeigt. Notiere für beide Next Hop, Local Preference und AS-Pfad. Welcher trägt die Markierung `best`? Vergleiche den Next Hop mit `show ip route 198.51.100.1`. Die Route muss über denselben Nachbarn führen.
   - **Denkfrage:** Welcher Pfad gewinnt auf R1, und an welcher Stelle der Best-Path-Auswahl fällt die Entscheidung?
3. **Ausgehenden Verkehr steuern.** R1 soll über ISP-A (R2) senden. Setze dazu per Route-Map eingehend auf die Routen von R2 `local-preference 200`.
   - **Prüfen:** Wende die geänderte Import-Policy auf R1 mit `clear ip bgp 10.12.0.2 soft in` auf die bereits empfangenen Routen an. Warte nach dem Befehl auf den aktualisierten Pfad: `show ip bgp` zeigt bei 10.12.0.2 LocPrf 200 und das Zeichen `>`. Der CLI-Prompt kann bereits zurückkehren, während die Tabelle noch den alten Wert zeigt.
   - **Gegenprobe:** Setze den Wert für R2 vorübergehend auf 50 und wiederhole den Soft-In. Prüfe mit `show ip bgp 198.51.100.0` und `show ip route 198.51.100.1`, ob BGP und Routing-Tabelle jetzt R3 wählen. Stelle 200 wieder her, wiederhole den Soft-In und kontrolliere den Rückwechsel auf R2. So kannst du die Wirkung auch belegen, wenn R2 schon vor Schritt 3 gewonnen hat.
   - **Datenpfad:** Nutze auf R1 `ping 198.51.100.1 source 203.0.113.10`. Vergleiche den Hinweg mit `traceroute 198.51.100.1 source 203.0.113.10`. Für die Antwort muss R4 das Kunden-/24 gelernt haben.
   - **Ausfallprobe:** Schalte auf R1 nur das Interface zum bevorzugten Provider ab. Warte, bis die Route über R3 installiert ist. Wiederhole den Ping mit derselben Quelle. Aktiviere das Interface wieder und warte auf beide BGP-Pfade. Prüfe, ob die Präferenz 200 den Hinweg erneut über R2 führt.
   - **Denkfrage:** Warum wirkt Local Preference nur im eigenen AS, und wie erfahren andere Router im AS davon?
4. **Eingehenden Verkehr steuern.** R1 hängt bei der Ankündigung an R3 die eigene AS einmal zusätzlich vorne an (AS-Path-Prepending).
   - **Erst vorhersagen:** Welchen Pfad wählt R4 danach für 203.0.113.0/24, und wie lautet der AS-Pfad über R3?
   - **Prüfen:** Sende die Ankündigung von R1 mit `clear ip bgp 10.13.0.2 soft out` erneut. `show ip bgp 203.0.113.0` auf R4 zeigt den Pfad über R3 mit `65020 65001 65001` und wählt den kürzeren über R2.
   - **Denkfrage:** Warum steuert Prepending nur den Verkehr, der zu dir hereinkommt?
5. **MED am direkten Nachbarn beobachten.** Entferne das zusätzliche Prepending. Setze am R1 in den ausgehenden Route-Maps für das Kundenpräfix 203.0.113.0/24 Richtung R2 die Metrik 50 und Richtung R3 die Metrik 100. Sende die Ankündigungen mit einem nachbarbezogenen Soft-Out erneut.
   - **Prüfen:** Vergleiche für 203.0.113.0/24 auf R2 und R3 jeweils den direkt von R1 gelernten Pfad. Seine Metrik ist 50 bzw. 100. Auf R4 lassen sich diese beiden ursprünglichen Werte nicht als Auswahlkriterium nachweisen.
   - **Denkfrage:** Warum reichen R2 und R3 den empfangenen MED nicht an R4 weiter?
   - **Rücknahme:** Entferne nach der Messung in den beiden ausgehenden Route-Maps die Aktion `set metric` mit `no set metric`. Stelle Richtung R3 den einen zusätzlichen Prepend aus Schritt 4 wieder her. Sende beide Updates per Soft-Out neu. Diesen Policy-Stand verwenden Schritt 6 und die Musterlösung.
6. **Kein Transit.** R1 darf keine Routen von einem Provider an den anderen weitergeben. Erlaube ausgehend nur lokal erzeugte Routen: `ip as-path access-list 1 permit ^$` in einer Route-Map Richtung R2 und R3.
   - **Prüfen:** Kontrolliere auf R1 die advertised-routes zu 10.12.0.2 **und** 10.13.0.2. Beide Nachbarn sollen nur 203.0.113.0/24 erhalten. Behalte beim Anpassen je Nachbar die vorhandene Export-Policy im Blick: Eine neue ausgehende Route-Map ersetzt die bisherige Bindung.
7. **Ohne Abbruch neu anwenden.** Ändere eine Route-Map und wende sie mit `clear ip bgp * soft in` bzw. `soft out` an.
   - **Erst vorhersagen:** Bricht die Session bei `soft in` ab, oder läuft ihre Up-Zeit weiter?
   - **Prüfen:** In `show ip bgp summary` läuft die Up-Zeit der Sessions weiter.
   - **Denkfrage:** Warum ist ein hartes `clear ip bgp *` im Betrieb ein Fehler?
8. **Optional: Schutzfilter.** Begrenze mit `neighbor … maximum-prefix 100 80` die Anzahl der Präfixe und baue eine Prefix-List gegen private und reservierte Netze (Bogons).
   - **Prüfen:** `show ip bgp neighbors <Peer> | include prefixes` meldet `Maximum prefixes allowed 100` und `Threshold for warning message 80%`. `show ip prefix-list` zählt nach `clear ip bgp * soft in` Treffer auf der Bogon-Liste.

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 2:** Bis einschließlich AS-Pfad-Länge herrscht Gleichstand: beide Pfade mit Weight 0, Local Preference 100, AS-Pfad aus zwei AS. Origin und MED sind gleich, beide Pfade kommen per eBGP. Dann wählt IOS den älteren eBGP-Pfad und erst danach die niedrigere Router-ID. Welcher Provider gewinnt, hängt also davon ab, welche Session zuerst stand. Genau deshalb setzt man eine Policy.
- **Zu 3:** Local Preference wird nur per iBGP weitergegeben, nie an eBGP-Nachbarn. Sie gilt also für alle Router im eigenen AS, und alle wählen damit denselben Ausgang.
- **Zu 4:** Prepending verändert, was die anderen über dich sehen. Ihr Weg zu dir wird länger, also wählen sie einen anderen. Deinen eigenen Ausgang beeinflusst das nicht.
- **Zu 5:** MED ist optional und nicht transitiv. Ein über eBGP empfangener MED wird nicht an ein weiteres Nachbar-AS weitergegeben. Auch `always-compare-med` kann fehlende Attribute nicht wiederherstellen. [RFC 4271, Abschnitt 5.1.4](https://www.rfc-editor.org/rfc/rfc4271#section-5.1.4)
- **Zu 7:** Ein hartes Clear baut alle Sessions ab. Alle Routen verschwinden und müssen neu gelernt werden, das bedeutet einen Ausfall. Soft Reset (Route Refresh) verschickt nur die Updates neu.

</details>

## Teil B – Reparieren

Arbeitsfolge für den gemeinsamen Startstand: 4 → 1 → 5 → 3 → 2. Behalte Reparaturen bei. Warte nach Ticket 4 auf 198.51.100.0/24 über ISP-B. Für Ticket 3 schalte vorübergehend R2 Gi0/1 (IOL Et0/1) Richtung R4 ab, während die Sitzung R1–R2 bestehen bleibt. Nach dem Exporttest den Link wieder einschalten und beide Providerpfade abwarten.

Importiere für IOL `topology-repair-iol.yaml`, für IOSv `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **5 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** Die BGP-Sitzung R1–R2 kommt nicht hoch. **Soll:** `show ip bgp summary` zeigt eine Präfixzahl statt eines Zustands.

**Ticket 2:** Beide Providerpfade sind da, aber ISP-A wird nicht zuverlässig bevorzugt. **Soll:** R1 wählt ISP-A, auch wenn diese Sitzung als letzte hochkommt.

**Ticket 3:** Dein AS dient als Transit: Bei getrenntem R2–R4-Link lernt R2 das Netz 198.51.100.0/24 über R1. **Soll:** R2 lernt es nicht mehr von R1, R1 selbst behält es.

**Ticket 4:** R1 hat keine Route zu 198.51.100.1. **Soll:** R1 hat 198.51.100.0/24 über ISP-B installiert.

**Ticket 5:** Beide Provider kennen dein Netz 203.0.113.0/24 nicht. **Soll:** Beide führen es in `show ip bgp`, und 203.0.113.10 antwortet.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Die Session R1–R2 kommt nicht hoch (Idle/Active), das Log meldet eine falsche Nachbar-AS.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

Nach Wiederherstellung beider Providerpfade fehlt auf dem ISP-A-Pfad die geforderte Local Preference 200. Der aktuelle Gewinner kann von der Lernreihenfolge abhängen.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Bei getrenntem R2–R4-Link lernt R2 das Präfix 198.51.100.0/24 ausschließlich über R1 mit AS-Pfad `65001 65020 65100`. Nach der Filterkorrektur muss es auf R2 verschwinden und auf R1 erhalten bleiben.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

R1 hat keine Route zu 198.51.100.1. Prüfe auf R4 mit `show ip bgp summary` die Spalte `State/PfxRcd`. Eine `0` bedeutet, dass die Sitzung steht und dieser Router über sie derzeit null Präfixe annimmt. Sie sagt nichts über den eigenen Export aus. Vergleiche auf R4 die Netzmasken in Routingtabelle und BGP-Ankündigung. Prüfe nach der Korrektur auf R1 zuerst `show ip bgp 198.51.100.0`, dann `show ip route 198.51.100.1`. Bei `no best path` warte die Pfadauswahl ab. Erst wenn 198.51.100.0/24 über ISP-B installiert ist, beginne mit Ticket 1.

</details>

<details><summary>Hinweis zu Ticket 5</summary>

R2 und R3 sehen keine Ankündigung von R1 für 203.0.113.0/24. **Nachweis:** Beide Provider führen das /24 in `show ip bgp`, und 203.0.113.10 auf R1 antwortet.

</details>

## Verifikation
```
show ip bgp summary
show ip bgp
show ip bgp 198.51.100.0/24
show ip bgp neighbors 10.12.0.2 advertised-routes
show route-map
show ip bgp regexp ^65010
```

| Nach Schritt | Das solltest du sehen |
|---|---|
| 3 | R1 wählt zu 198.51.100.0/24 den Next-Hop 10.12.0.2 mit LocPrf 200 |
| 4 | R4 wählt zu 203.0.113.0/24 den Pfad über R2 |
| 6 | R2 und R3 bekommen von R1 nur 203.0.113.0/24 |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Warum bleibt eine eBGP-Session in `Active`?
<details><summary>Antwort</summary>

**Weil TCP nicht zustande kommt oder die OPEN-Nachricht abgelehnt wird.** Active heißt: Der Router versucht aktiv, die Sitzung aufzubauen, bekommt aber keine. Typische Ursachen: falsche Nachbar-IP oder AS, keine Route oder eine ACL für TCP 179, fehlendes `ebgp-multihop` beim Peering über Loopbacks, falsches Passwort.

</details>

2. Wann nutzt man `next-hop-self` in iBGP?
<details><summary>Antwort</summary>

**Wenn der eBGP-Next-Hop im IGP nicht bekannt ist.** iBGP gibt den Next-Hop unverändert weiter. Kennt der iBGP-Nachbar ihn nicht, ist die Route für ihn unbrauchbar und wird nicht installiert. Mit `next-hop-self` trägt der Rand-Router sich selbst als Next-Hop ein.

</details>

3. Was passiert mit AS-Pfaden, wenn R1 ISP-B-Routen an ISP-A schickt?
<details><summary>Antwort</summary>

**Ein zusätzlicher Pfad kann sichtbar werden.** Prüfe auf ISP-A die AS-Folge und das Best-Path-Zeichen getrennt. Eine akzeptierte Route belegt noch keinen Datenverkehr über R1. Beschränke die von R1 exportierten Präfixe auf lokal erzeugte Routen.

</details>

4. Welche Kriterien vergleicht BGP vor der Länge des AS-Pfads, und welches davon gilt nur auf einem einzigen Router?
<details><summary>Antwort</summary>

**Weight, Local Preference und lokal erzeugte Routen.** Weight ist Cisco-eigen und gilt nur auf dem Router, auf dem es gesetzt ist. Local Preference gilt im ganzen eigenen AS. Danach bevorzugt BGP selbst erzeugte Routen, erst dann zählt der kürzere AS-Pfad.

</details>

## Grundlagen vorab

[**Sitzung, Passwort, Peer-Group**](GRUNDLAGEN.md) · 30 min · Startdatei [`topology-grundlagen-iol.yaml`](topology-grundlagen-iol.yaml) oder [`topology-grundlagen.yaml`](topology-grundlagen.yaml).

Für den Einstieg vor Teil A: Nachbarn eintragen, `BADAUTH` lesen und Einstellungen in einer Peer-Group bündeln.

## Teil D – Ausbau

[**Aufgaben zu Teil D**](AUSBAU.md) · 80 min · Startdatei [`topology-ausbau-iol.yaml`](topology-ausbau-iol.yaml) oder [`topology-ausbau.yaml`](topology-ausbau.yaml), Teil A ist darin fertig konfiguriert.

Drei Stufen ohne Befehlsliste: Eingang über die Präfixlänge steuern, bedingte Default-Route, TTL-Prüfung und Passwort ohne Sitzungsverlust. Beginne erst, wenn du Teil A und B ohne Lösung schaffst.

## Prüfungsbezug
- Best Path: Weight → Local Preference → lokal erzeugt → AS-Pfad-Länge → Origin → MED → eBGP vor iBGP → IGP-Metrik zum Next-Hop → ältester eBGP-Pfad → niedrigste Router-ID.
- Den eigenen Ausgang steuern Local Preference und Weight, den Eingang Prepending und MED.
- `network` kündigt nur an, was mit genau dieser Maske in der Routing-Tabelle steht.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
- `solutions/AUSBAU.md`: Lösung zu Teil D (Spoiler!)
