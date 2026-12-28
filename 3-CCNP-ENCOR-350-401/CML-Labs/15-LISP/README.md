# Lab 15 – LISP: Map-Server, Map-Resolver, xTR

Für den [Ticket-Grader](README-grader.md) die separate [Grader-Topologie](topology-repair-grader.yaml) verwenden. Die Hauptprüfung mit `abnahme.py` nutzt weiterhin `topology-repair.yaml`.

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 15` starten.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf xTR1 mit `ping 10.0.1.2` CORE im Transportnetz prüfen. Ordne anschließend im Plan Endgeräteadresse und Transportadresse verschiedenen Interfaces zu.

**Dauer:** 90 min · **Niveau:** schwer · **Nodes:** 6× iosv

Trennung von Identität (EID) und Ort (RLOC): zwei xTR-Standorte, ein kombinierter Map-Server/Map-Resolver und ein „Internet“-Core, der nur RLOCs kennt. Hinweis: Setzt voraus, dass dein IOSv-Image LISP unterstützt (klassisches IOS 15.x, `router lisp`).

**Lernziele:** Nach diesem Lab kannst du …

- LISP mit Map-Server, Map-Resolver und xTRs aufbauen.
- Erklären, wie EID und RLOC zusammenhängen und wie ein Map-Request abläuft.
- Registrierungsfehler auf dem Map-Server finden.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::2.3.a` | LISP | 18 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
 H1 ─ xTR1 ═══════ CORE ═══════ xTR2 ─ H2
 192.168.1.10   RLOC 10.0.1.1   │ 10.0.2.1   192.168.2.10
                                └── MSMR (10.0.99.1)
```

| Gerät | Interface | Adresse |
|---|---|---|
| xTR1 | Gi0/0 (LAN) / Gi0/1 (WAN, RLOC) | 192.168.1.1/24 / 10.0.1.1/30 |
| xTR2 | Gi0/0 (LAN) / Gi0/1 (WAN, RLOC) | 192.168.2.1/24 / 10.0.2.1/30 |
| CORE | Gi0/0 / Gi0/1 / Gi0/2 | 10.0.1.2/30 / 10.0.2.2/30 / 10.0.99.2/30 |
| MSMR | Gi0/0 | 10.0.99.1/30 |
| H1 / H2 | Gi0/0 | 192.168.1.10 / 192.168.2.10 |

Der CORE kennt nur die drei /30-Netze (RLOC-Space). Die EID-Netze 192.168.x.0/24 sind dort **nicht** geroutet. xTRs haben eine Default-Route zum CORE, der MSMR ebenfalls.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A.

1. **Underlay prüfen.** Pinge auf xTR1 `ping 10.0.2.1 source 10.0.1.1` und `ping 10.0.99.1`. Danach pingt H1 seinen Kollegen H2.
   - **Prüfen:** Die beiden Pings von xTR1 klappen, der Ping von H1 zu H2 nicht.
   - **Denkfrage:** Warum erreicht H1 seinen Kollegen H2 noch nicht?
2. **Map-Server und Map-Resolver.** Konfiguriere auf dem MSMR `router lisp` mit `site SITE1` und `site SITE2`, jeweils mit `authentication-key` und `eid-prefix`. Schalte `ipv4 map-server` und `ipv4 map-resolver` ein.
   - **Denkfrage:** Was macht der Map-Server, was der Map-Resolver?
3. **xTRs konfigurieren.** Lege auf jedem xTR an: ein `locator-set` mit der eigenen RLOC-Adresse, unter `eid-table default instance-id 0` ein `database-mapping` für das eigene LAN, dazu `ipv4 itr map-resolver 10.0.99.1`, `ipv4 etr map-server 10.0.99.1 key …`, `ipv4 itr` und `ipv4 etr`.
   - **Denkfrage:** Was ist ein ITR, ein ETR, ein PITR und ein PETR?
4. **Registrierung prüfen.**
   - **Prüfen:** `show lisp site` auf dem MSMR zeigt beide Sites mit „yes“. `show ip lisp database` auf den xTRs zeigt das eigene EID-Netz mit dem RLOC.
5. **Daten senden.** Pinge von H1 zu H2.
   - **Prüfen:** Der erste Ping geht oft verloren, danach klappt es. `show ip lisp map-cache` auf xTR1 zeigt 192.168.2.0/24 mit RLOC 10.0.2.1.
   - **Denkfrage:** Was passiert zwischen dem ersten Paket von H1 und dem Eintrag im Map-Cache?
6. **Unbekanntes Ziel.** Pinge von H1 eine Adresse, die es nirgends gibt, z. B. 192.168.99.1.
   - **Prüfen:** `show ip lisp map-cache` zeigt dafür einen negativen Eintrag.
   - **Denkfrage:** Warum lohnt es sich, auch ein „gibt es nicht“ zu speichern?
7. **Bezug zu SD-Access.**
   - **Denkfrage:** Welche LISP-Rollen findest du in SD-Access wieder, und wie hilft LISP bei wandernden Hosts?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 1:** Der Core kennt nur die RLOC-Netze. Die EID-Netze der Hosts sind dort nicht geroutet. Ohne LISP weiß niemand, hinter welchem xTR 192.168.2.10 liegt.
- **Zu 2:** Der Map-Server nimmt die Registrierungen der ETRs an und speichert, welches EID-Netz hinter welchem RLOC liegt. Der Map-Resolver nimmt die Anfragen der ITRs an und leitet sie weiter. Die Antwort kommt am Ende vom zuständigen ETR.
- **Zu 3:** Der ITR (Ingress) verpackt Verkehr, der seine Site verlässt. Der ETR (Egress) packt ankommenden Verkehr aus und registriert seine EIDs. Ein xTR ist beides. PITR und PETR verbinden LISP-Sites mit Netzen ohne LISP: Der PITR nimmt Verkehr von außen an und verpackt ihn, der PETR packt Verkehr zu Zielen ohne LISP aus.
- **Zu 5:** xTR1 hat keinen Cache-Eintrag und schickt einen Map-Request an den Map-Resolver. Der leitet ihn über den Map-Server an xTR2. xTR2 antwortet mit einem Map-Reply direkt an xTR1. xTR1 speichert das Mapping und verpackt die Pakete ab jetzt in UDP 4341 an 10.0.2.1. xTR2 packt sie aus und stellt sie H2 zu.
- **Zu 6:** Ohne den Eintrag würde xTR1 bei jedem Paket erneut nachfragen. Der negative Eintrag sagt für eine Weile: „Gibt es nicht, mach dies oder das damit“, z. B. verwerfen oder an einen PETR schicken.
- **Zu 7:** Der Control Plane Node in SD-Access ist Map-Server und Map-Resolver. Fabric Edges sind xTRs, Border Nodes sind PxTRs. Zieht ein Host um, registriert der neue Edge die EID mit seinem RLOC. Die Adresse des Hosts bleibt gleich, nur das Mapping ändert sich.

</details>

## Teil B – Reparieren

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **4 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

Arbeitsfolge für den gemeinsamen Startstand: 2 → 3 → 1 → 4. Behalte die Reparaturen bei.

**Ticket 1:** xTR2 meldet das richtige Präfix, SITE2 bleibt auf dem MSMR trotzdem ohne Registrierung. **Soll:** SITE2 ist mit ihrem RLOC registriert.

**Ticket 2:** SITE1 ist auf dem MSMR nicht registriert, obwohl xTR1 ihn erreicht. **Soll:** `show lisp site` zeigt SITE1 mit EID-Präfix und RLOC.

**Ticket 3:** SITE2 ist auf dem MSMR nicht registriert. **Soll:** `show ip lisp database` auf xTR2 passt zum LAN des Standorts. Die Registrierung gelingt erst nach Ticket 1.

**Ticket 4:** Beide Standorte sind registriert, H1 erreicht H2 trotzdem nicht. **Soll:** Nach einem Ping steht 192.168.2.0/24 mit Locator im Map-Cache von xTR1.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Arbeite in der Reihenfolge 2 → 3 → 1 → 4. Trotz passendem Präfix in Ticket 3 bleibt SITE2 auf dem MSMR ohne Registrierung. Vergleiche die Anmeldeparameter des richtigen Standorts auf beiden Seiten lokal. Protokolliere keine Schlüssel. Belege die Registrierung mit RLOC und EID. Prüfe die Auflösung von H1 aus erst in Ticket 4.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

Prüfe SITE1 mit `show lisp site` auf dem MSMR. Warte an xTR1, CORE und MSMR auf den IOS-Prompt. Prüfe anschließend die RLOC-Verbindung xTR1 → MSMR und zurück per Ping mit expliziter Quelle. Lies dazu auf xTR1 `show ip cef 10.0.99.1` und auf dem MSMR `show ip cef 10.0.1.1`. Auf IOSv kann die Abfrage einer einzelnen Zieladresse mit `show ip route` trotz funktionierender Standardroute `% Subnet not in table` melden. Prüfe dann auch `show ip route 0.0.0.0`. Vergleiche auf xTR1 in `show ip lisp` die getrennten Rollen ITR und ETR und lies die SITE1-Zeile nach der Korrektur erneut. Notiere EID-Präfix und registrierenden RLOC. SITE2 bleibt eine getrennte Kontrolle.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

SITE2 ist auf dem MSMR nicht registriert. Vergleiche das erwartete EID-Präfix auf dem MSMR mit `show ip lisp database` und der angeschlossenen LAN-Route auf xTR2. Prüfe nach der Änderung, ob der richtige Eintrag aktiv ist. Für die Registrierung ist zusätzlich Ticket 1 offen.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

Prüfe von H1 zuerst das lokale Gateway 192.168.1.1 und von xTR1 den MSMR 10.0.99.1 über das Transportnetz. Falls der MSMR-Ping ausfällt, prüfe auf xTR1 den Weg zu 10.0.99.1 und auf dem MSMR den Rückweg zu 10.0.1.1. Beide Wege müssen über CORE führen. Dokumentiere zuerst diesen Transportbefund, dann den LISP-Zustand. Notiere `show ip lisp map-cache` auf xTR1, löse von H1 einen Ping auf 192.168.2.10 aus und lies denselben Cache erneut. Unterscheide das vollständige Mapping für 192.168.2.0/24 mit Locator, einen vorläufigen Hosteintrag für 192.168.2.10/32 mit `incomplete` und eine negative Antwort. Beim Hosteintrag ist die Auflösung noch offen. Ein statischer Standardeintrag für 0.0.0.0/0 zählt nicht als Mapping für SITE2. Vergleiche mit der SITE2-Registrierung auf dem MSMR und dem tatsächlich verwendeten Resolver in `show ip lisp`. Warte nach einer Änderung den Ablauf des vorläufigen Eintrags ab oder entferne ihn gezielt mit `clear ip lisp map-cache 192.168.2.10/32`. Wiederhole den Ping und prüfe den Locator.

</details>

## Verifikation
```
show lisp site                   ! auf MSMR
show ip lisp                     ! auf xTR
show ip lisp database
show ip lisp map-cache
show ip lisp forwarding eid remote
debug lisp control-plane all     ! kurz
```

| Befehl | Das solltest du sehen |
|---|---|
| `show lisp site` auf dem MSMR | SITE1 und SITE2 registriert (yes) |
| `show ip lisp map-cache` auf xTR1 | 192.168.2.0/24 mit RLOC 10.0.2.1 |
| Ping H1 → H2 | nach dem ersten Verlust erfolgreich |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Welchen Port verwendet LISP für Control-Plane und Data-Plane?
<details><summary>Antwort</summary>

**Control Plane UDP 4342, Daten UDP 4341.**

</details>

2. Was bedeutet ein Negative Map-Cache-Eintrag?
<details><summary>Antwort</summary>

**Für dieses Ziel gibt es kein Mapping.** Das Mapping-System hat geantwortet, dass zu dem Präfix kein EID-zu-RLOC-Eintrag existiert. Der ITR merkt sich das samt Aktion, z. B. Weiterleiten über einen PITR oder Verwerfen, und fragt nicht sofort erneut.

</details>

3. Wozu dient ein PITR?
<details><summary>Antwort</summary>

**Er verbindet Nicht-LISP-Netze mit LISP-Sites.** Der PITR nimmt Verkehr aus dem Internet an und kapselt ihn zur LISP-Site. Die Gegenrichtung übernimmt der PETR: Er entkapselt Verkehr aus der LISP-Site zu Zielen ohne LISP.

</details>

## Prüfungsbezug
- EID = Adresse des Endgeräts, RLOC = Adresse des Routers im Underlay.
- Map-Request/Map-Reply für Anfragen, Map-Register/Map-Notify für Registrierungen.
- LISP-Daten UDP 4341, Control Plane UDP 4342.
- Der ITR verpackt, der ETR packt aus, ein xTR macht beides.
- SD-Access nutzt LISP als Control Plane.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
