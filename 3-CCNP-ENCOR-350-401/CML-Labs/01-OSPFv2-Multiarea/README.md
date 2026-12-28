# Lab 01 – OSPFv2 Multi-Area

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 01` starten.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `ping 10.0.12.2` den direkt angeschlossenen R2 prüfen. Erst wenn Antworten eintreffen, mit OSPF beginnen.

**Dauer:** 90 min · **Niveau:** mittel · **Nodes:** 1× unmanaged_switch, 4× iosv

OSPF-Areas, ABR/ASBR, DR/BDR, Summarization, Stub/NSSA, Authentifizierung und typische OSPF-Fehler.

**Lernziele:** Nach diesem Lab kannst du …

- OSPFv2 über mehrere Areas aufbauen und die Rolle von ABR und Backbone erklären.
- Nachbarschaftsprobleme an ihrem Zustand erkennen (INIT, 2WAY, EXSTART) und gezielt beheben.
- Routen am ABR mit `area range` zusammenfassen und das Ergebnis in der LSDB nachweisen.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.2.a` | EIGRP und OSPF vergleichen | 45 |
| `Ziel::3.2.b` | OSPFv2 und OSPFv3 | 86 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
 Area 0              Area 1 (10.1.234.0/24)
 R1 ---- R2 (ABR) ---- SW ---- R3 (Lo10-13 = 10.1.16-19.0/24)
 10.0.12.0/30                \--- R4 (extern 198.51.100.0/24 via Null0)
```

| Gerät | Interface | Adresse |
|---|---|---|
| R1 | Lo0 / Gi0/0 | 1.1.1.1/32 / 10.0.12.1/30 |
| R2 | Lo0 / Gi0/0 / Gi0/1 | 2.2.2.2/32 / 10.0.12.2/30 / 10.1.234.2/24 |
| R3 | Lo0 / Gi0/0 / Lo10–13 | 3.3.3.3/32 / 10.1.234.3/24 / 10.1.16–19.1/24 |
| R4 | Lo0 / Gi0/0 | 4.4.4.4/32 / 10.1.234.4/24, statisch 198.51.100.0/24 → Null0 |

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

1. **OSPF aufbauen.** Starte auf allen Routern `router ospf 1` mit der Loopback0 als Router-ID. Aktiviere OSPF direkt am Interface mit `ip ospf 1 area X`, nicht per `network`. Area 0: Link R1–R2 und die Loopbacks von R1 und R2. Area 1: das LAN 10.1.234.0/24, die Loopback0 von R3 und R4 sowie Lo10 bis Lo13 auf R3.
   - **Präfixlänge prüfen:** IOS kündigt die vier Loopbacks zunächst als /32 an. Damit Schritt 4 vier /24 zusammenfasst, setze auf R3 an Lo10 bis Lo13 jeweils `ip ospf network point-to-point`. Prüfe auf R2 nach der Konvergenz, ob die Netze 10.1.16.0/24 bis 10.1.19.0/24 einzeln erscheinen.
   - **Prüfen:** `show ip ospf neighbor` zeigt auf R2 drei Nachbarn. `show ip route ospf` auf R1 enthält die Netze aus Area 1 als `O IA`.
2. **DR und BDR festlegen.** Im LAN soll R3 DR werden, R4 BDR, R2 nie. Ändere dafür nur die Priorität am LAN-Interface, nicht die Router-IDs: R3 z. B. 100, R4 50, R2 0.
   - **Wahl wiederholen:** Eine höhere Priorität verdrängt den bereits gewählten DR nicht. Stimmen die Rollen nach der Änderung noch nicht, schalte im Übungslab die drei Interfaces zum LAN 10.1.234.0/24 ab. Aktiviere zuerst R3 und warte, bis `show ip ospf interface Gi0/0` dort den Zustand DR zeigt. Aktiviere dann R4 und zuletzt das LAN-Interface auf R2. Lasse den separaten Link R1–R2 dabei aktiv.
   - **Prüfen:** `show ip ospf neighbor` auf R2 zeigt R3 als DR und R4 als BDR.
   - **Denkfrage:** Warum ändert sich nach dem Setzen der Priorität zunächst nichts, und was musst du tun?
3. **Passive Interfaces.** Setze auf R3 `passive-interface default` und nimm nur Gi0/0 mit `no passive-interface` wieder heraus.
   - **Prüfen:** Die Loopback-Netze von R3 stehen weiter in der Routing-Tabelle von R1. Passiv heißt: keine Hellos, aber das Netz wird angekündigt.
4. **Zusammenfassen am ABR.** R2 soll 10.1.16.0/24 bis 10.1.19.0/24 als eine einzige Route nach Area 0 schicken (`area 1 range`).
   - **Erst vorhersagen:** Wie viele Routen aus Area 1 sieht R1 danach noch, und mit welcher Maske?
   - **Prüfen:** `show ip route ospf` auf R1 zeigt eine einzige Route `O IA 10.1.16.0/22`, die vier /24 aus Area 1 fehlen dort.
   - **Denkfrage:** Welche Maske brauchst du, und was zeigt R1 danach?
5. **Externe Route einspeisen.** R4 verteilt seine statische Route 198.51.100.0/24 mit `redistribute static subnets metric-type 1` in OSPF.
   - **Prüfen:** R1 zeigt `O E1 198.51.100.0/24`. In `show ip ospf database` auf R1 taucht ein Typ-4-LSA für R4 auf.
   - **Denkfrage:** Wer ist hier ABR, wer ASBR, und wozu braucht R1 das Typ-4-LSA? Worin unterscheidet sich E1 von E2?
6. **Stub-Varianten.** Mache Area 1 zur Totally Stubby Area (`area 1 stub no-summary` auf R2, `area 1 stub` auf R3 und R4). R4 muss dafür seine Redistribution entfernen. Schalte danach auf NSSA um (`area 1 nssa`), damit R4 wieder einspeisen darf.
   - **Prüfen:** In der Totally Stubby Area sieht R3 nur noch eine Default-Route `O*IA`. Als NSSA sieht R3 die externe Route als `O N1`, R1 als `O E1`.
   - **Denkfrage:** Warum darf R4 in einer Stub-Area nicht einspeisen, in einer NSSA aber schon? Wer wandelt das Typ-7-LSA um?
7. **Authentisierung.** Schütze den Link R1–R2 mit SHA-256 über eine Key-Chain. Setze danach auf R1 testweise einen falschen Schlüssel.
   - **Prüfen:** Nach spätestens 40 s verschwindet R2 aus `show ip ospf neighbor` auf R1. `debug ip ospf adj` meldet „Mismatched Authentication“. Korrigiere den Schlüssel und schalte das Debugging mit `undebug all` aus.
8. **Timer.** Setze nur auf R1 am Link zu R2 Hello 3 s und Dead 12 s.
   - **Erst vorhersagen:** Bleibt die Nachbarschaft bestehen, wenn nur eine Seite andere Timer hat?
   - **Prüfen:** Die Nachbarschaft fällt weg. `debug ip ospf hello` meldet „Mismatched hello parameters“. Setze die Timer danach zurück.
   - **Denkfrage:** Warum genügt es nicht, dass nur der Hello-Wert passt?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 2:** Die DR-Wahl ist nicht präemptiv. Ein gewählter DR bleibt, bis er ausfällt oder OSPF neu startet. Nach der Änderung startest du OSPF auf den LAN-Routern neu (`clear ip ospf process`) oder schaltest die LAN-Interfaces kurz aus und an. Priorität 0 heißt: Der Router nimmt an der Wahl nicht teil.
- **Zu 4:** 10.1.16.0 mit Maske 255.255.252.0 (/22). Vier Netze brauchen zwei Bit, also /24 − 2 = /22. R1 sieht danach nur noch `O IA 10.1.16.0/22` statt der vier /24.
- **Zu 5:** R2 ist ABR, weil er in Area 0 und Area 1 hängt. R4 ist ASBR, weil er fremde Routen einspeist. Das Router-LSA von R4 bleibt in Area 1. Damit R1 trotzdem weiß, wie er R4 erreicht, kündigt R2 den ASBR mit einem Typ-4-LSA in Area 0 an. E1 addiert zu den externen Kosten die internen Kosten bis zum ASBR, E2 (Standard) zählt nur die externen Kosten.
- **Zu 6:** Eine Stub-Area verbietet Typ-5-LSAs, also kann darin niemand extern einspeisen. Die NSSA erlaubt externe Routen als Typ 7. Der ABR R2 wandelt sie beim Übergang nach Area 0 in Typ 5 um.
- **Zu 8:** Hello und Dead müssen beide auf beiden Seiten gleich sein. OSPF prüft die Werte in jedem Hello. Weicht einer ab, wird das Hello verworfen.

</details>

## Teil B – Reparieren

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **4 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

Arbeitsfolge für den gemeinsamen Startstand: 1 → 2 → 4 → 3. Behalte die Reparaturen bei.

**Ticket 1:** R1 und R2 werden keine OSPF-Nachbarn, Area 0 ist getrennt. **Soll:** Die Nachbarschaft steht auf `FULL`.

**Ticket 2:** Auf dem gemeinsamen LAN fehlt R3 als Nachbar. **Soll:** R2 und R3 sind Nachbarn. R4 hat einen eigenen Fehler.

**Ticket 3:** R1 sieht vier einzelne /24 von 10.1.16.0 bis 10.1.19.0. **Soll:** R1 sieht dafür nur 10.1.16.0/22.

**Ticket 4:** R2 und R3 sehen sich, R4 fehlt auf dem gemeinsamen LAN. **Soll:** R4 ist mit DR und BDR `FULL`.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

R1 und R2 werden nicht Nachbarn, `show ip ospf neighbor` ist auf R1 leer, Area 0 ist isoliert.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

Arbeite in der Reihenfolge 1 → 2 → 4 → 3. Auf dem gemeinsamen LAN fehlt R3 als Nachbar. Prüfe auf R3, ob das Interface am OSPF-Austausch teilnimmt. Belege zuerst die Nachbarschaft zu R2. R4 hat einen eigenen Fehler.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Nach Wiederherstellung der Nachbarschaften sieht R1 vier einzelne /24 von 10.1.16.0/24 bis 10.1.19.0/24 statt der Zusammenfassung 10.1.16.0/22.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

Nach Ticket 2 sehen sich R2 und R3, R4 fehlt weiterhin. Vergleiche die Hello- und Dead-Intervalle. Beurteile nach der Reparatur den Zustand passend zu den DR/BDR-Rollen. Ein später beigetretener Router verdrängt keinen amtierenden DR.

</details>

## Verifikation
```
show ip ospf neighbor
show ip ospf interface brief
show ip ospf database [summary|external|nssa-external]
show ip route ospf
show ip protocols
```

| Befehl | Das solltest du nach Schritt 1 bis 5 sehen |
|---|---|
| `show ip route ospf` auf R1 | `O IA 10.1.16.0/22`, `O IA 10.1.234.0/24`, `O E1 198.51.100.0/24` |
| `show ip ospf neighbor` auf R2 | R3 als DR, R4 als BDR, R2 selbst DROTHER |
| `show ip ospf database summary` auf R1 | ein Typ-3-LSA für 10.1.16.0/22 statt vier einzelner |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Welche LSA-Typen sieht ein Router in einer Totally Stubby Area?
<details><summary>Antwort</summary>

**Typ 1 und Typ 2 aus der eigenen Area, dazu eine Default-Route als Typ 3 vom ABR.** Alle anderen Typ-3-LSAs sowie Typ 4 und 5 hält der ABR draußen. Deshalb ist die Tabelle in einer Totally Stubby Area so klein.

</details>

2. Zwei Router hängen im selben Subnetz, bleiben aber in `2WAY`. Ist das ein Fehler?
<details><summary>Antwort</summary>

**Nein, wenn beide DROTHER sind.** Auf Broadcast-Netzen bilden nur DR und BDR mit allen eine volle Adjazenz (FULL). Zwei DROTHERs bleiben untereinander bewusst in 2WAY. Ein Fehler wäre es erst, wenn auch DR oder BDR in 2WAY hängen bleiben.

</details>

3. Warum sieht man auf dem ABR nach `area range` trotzdem die Einzelnetze?
<details><summary>Antwort</summary>

**Weil die Zusammenfassung nur nach außen wirkt.** In der LSDB von Area 1 und in der Routing-Tabelle des ABR bleiben die Einzelnetze stehen. Nur Area 0 bekommt die Summary. Dazu legt der ABR eine Route nach Null0 an, damit Pakete an nicht vorhandene Teilnetze keine Schleife bilden.

</details>

4. R1 kennt dasselbe externe Netz einmal als `O E1` und einmal als `O E2`. Worin unterscheiden sich die Metriken, und welche Route gewinnt?
<details><summary>Antwort</summary>

**Die E1-Route gewinnt.** Bei E1 addiert jeder Router die internen Kosten bis zum ASBR zur externen Metrik. Bei E2 bleibt die externe Metrik unverändert (Standard 20). OSPF zieht E1 einer E2-Route immer vor, unabhängig von der Höhe der Metrik.

</details>

## Teil D – Ausbau

[**Aufgaben zu Teil D**](AUSBAU.md) · 60 min · Startdatei [`topology-ausbau.yaml`](topology-ausbau.yaml), Teil A ist darin fertig konfiguriert.

Drei Stufen ohne Befehlsliste: Referenzbandbreite, zwei parallele Wege, Haupt- und Reservelink in beiden Richtungen, Wartung ohne Paketverlust. Beginne erst, wenn du Teil A und B ohne Lösung schaffst.

## Prüfungsbezug
- Hello- und Dead-Timer, Area-ID, Authentisierung und Area-Typ (Stub-Flag) müssen auf beiden Seiten gleich sein, sonst gibt es keine Nachbarschaft.
- Die DR-Wahl ist nicht präemptiv. Priorität 0 heißt „nie DR“.
- Zusammenfassen geht nur am ABR (`area range`) oder ASBR (`summary-address`).
- E1 addiert die internen Kosten, E2 nicht. Stub sperrt Typ 5, NSSA transportiert Typ 7.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
- `solutions/AUSBAU.md`: Lösung zu Teil D (Spoiler!)
