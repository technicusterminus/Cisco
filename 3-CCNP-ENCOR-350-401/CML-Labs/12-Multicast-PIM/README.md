# Lab 12 – Multicast mit IGMP und PIM Sparse Mode

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 12` starten.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R2 mit `show ip ospf neighbor` drei FULL-Nachbarn suchen. Prüfe dann von SRC per Unicast die beiden Empfänger. Erst anschließend Gruppenbeitritte untersuchen.

**Dauer:** 90 min · **Niveau:** mittel bis schwer · **Nodes:** 7× iosv

Multicast-Verteilung über ein Routernetz: IGMP, PIM-SM mit statischem RP, Auto-RP/BSR im Vergleich, SSM, RPF-Check und typische Fehler. Quelle und Empfänger sind IOS-Hosts.

**Lernziele:** Nach diesem Lab kannst du …

- Multicast mit IGMP und PIM Sparse Mode aufbauen.
- Die Rolle des Rendezvous Points und den Wechsel auf den Shortest Path Tree erklären.
- Multicast-Fehler mit `show ip mroute`, `show ip pim neighbor` und der RPF-Prüfung eingrenzen.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.3.d` | Multicast-Verfahren | 46 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
  SRC ── R1 ──── R2 (RP, Lo0 10.255.0.2) ──── R3 ── REC1
        .1 Gi0/0   │  Gi0/1      Gi0/0
                   └── Gi0/2 ── R4 ── REC2
```

| Link | Netz |
|---|---|
| R1 Gi0/0 – R2 Gi0/0 | 10.0.12.0/30 (.1/.2) |
| R2 Gi0/1 – R3 Gi0/0 | 10.0.23.0/30 (.1/.2) |
| R2 Gi0/2 – R4 Gi0/0 | 10.0.24.0/30 (.1/.2) |
| R1 Gi0/1 – SRC | 192.168.1.0/24 (R1 .1, SRC .10) |
| R3 Gi0/1 – REC1 | 192.168.3.0/24 (R3 .1, REC1 .10) |
| R4 Gi0/1 – REC2 | 192.168.4.0/24 (R4 .1, REC2 .10) |

Loopbacks: R1 10.255.0.1, R2 10.255.0.2 (RP), R3 10.255.0.3, R4 10.255.0.4 (jeweils /32). OSPF 1 (Area 0) als Unicast-Underlay ist vorhanden. Multicast-Gruppe für Tests: **239.1.1.1**. Pinge vor Schritt 1 von SRC aus 192.168.3.10 und 192.168.4.10. Auf R2 zeigt `show ip ospf neighbor` drei Nachbarn. Erst danach kommt PIM dazu.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

1. **Multicast einschalten.** Setze auf allen Routern `ip multicast-routing`. Aktiviere `ip pim sparse-mode` auf allen Interfaces, auch auf den LANs und der Loopback des RP.
   - **Prüfen:** `show ip pim neighbor` zeigt auf R2 drei Nachbarn.
2. **Statischer RP.** Setze auf allen Routern `ip pim rp-address 10.255.0.2`.
   - **Prüfen:** `show ip pim rp mapping` nennt überall 10.255.0.2.
   - **Denkfrage:** Warum ist der RP eine Loopback-Adresse? Was passiert, wenn der RP ausfällt?
3. **Empfänger anmelden.** Setze auf REC1 und REC2 unter `interface Gi0/0` den Befehl `ip igmp join-group 239.1.1.1`.
   - **Prüfen:** `show ip igmp groups` auf R3 und R4 zeigt die Gruppe. `show ip mroute 239.1.1.1` auf R2 zeigt einen Eintrag `(*, 239.1.1.1)`.
   - **Denkfrage:** Woher weiß R2 von den Empfängern? Welche Aufgabe hat der IGMP-Querier?
**Vorhersage vor Schritt 4** · Der RP zeigt einen gemeinsamen Baum, aber nur REC1 antwortet. Beweist das einen Ausfall von R4? Notiere zwei konkurrierende Ursachen. Prüfe auf R4 die lokale IGMP-Mitgliedschaft und den RPF-Weg zu 192.168.1.10, dann auf REC2 den Unicast-Rückweg zu SRC. Vergleiche die Ergebnisse mit R3 und REC1. Nach erneuter Aktivierung von Multicast-Routing können die periodischen Joins mehrere Intervalle brauchen.

4. **Quelle starten.** Sende auf SRC `ping 239.1.1.1 repeat 100`.
   - **Erst vorhersagen:** Welcher Eintrag erscheint auf R3 nach kurzer Zeit zusätzlich zu `(*, G)`, und mit welchem Flag?
   - **Prüfen:** REC1 und REC2 antworten (die Antwort kommt per Unicast zurück). `show ip mroute` auf R3 zeigt nach kurzer Zeit einen Eintrag `(192.168.1.10, 239.1.1.1)` mit dem Flag `T`.
   - **Denkfrage:** Was passiert der Reihe nach zwischen R1, dem RP und R3, bis das Flag `T` erscheint?
5. **RPF isoliert stören.** Prüfe nach Aufbau des Quellbaums auf R3 den RPF-Weg zur Quelle und von REC1 den Unicast-Ping zu 192.168.1.10. Erfasse Echo Requests auf R3–REC1. Setze nur auf R3 `ip mroute 192.168.1.10 255.255.255.255 192.168.3.10`. Der falsche RPF-Nachbar liegt auf dem Empfänger-LAN. Wiederhole Multicast- und Unicast-Test; REC2 dient als unabhängige Kontrolle.
   - **Prüfen:** Vergleiche `show ip rpf 192.168.1.10` und `show ip route 192.168.1.10`. RPF zeigt jetzt Richtung Gi0/1, Unicast weiter Richtung Gi0/0. Prüfe am Mitschnitt, ob die Requests auf dem REC1-LAN ausbleiben, während der Unicast-Rückweg funktioniert. Entferne die mroute mit demselben Befehl und vorangestelltem `no`. Warte auf den Quellbaum und belege den wiederhergestellten Empfang.
   - **Denkfrage:** Was prüft der RPF-Check genau?
6. **Auf dem Shared Tree bleiben.** Setze auf R3 `ip pim spt-threshold infinity`.
   - **Prüfen:** `show ip mroute` auf R3 zeigt keinen `(S,G)`-Eintrag mit `T` mehr, die Daten kommen über den RP.
   - **Denkfrage:** Wann ist das sinnvoll?
7. **BSR statt statischem RP.** Entferne `ip pim rp-address` und setze auf R2 `ip pim bsr-candidate Loopback0` und `ip pim rp-candidate Loopback0`.
   - **Prüfen:** `show ip pim rp mapping` auf R3 zeigt den RP mit der Info „learned via bootstrap“.
   - **Denkfrage:** Was unterscheidet BSR von Auto-RP?
8. **Source-Specific Multicast.** Setze `ip pim ssm default` auf allen Routern, `ip igmp version 3` auf R3 Gi0/1 und auf REC1 `ip igmp join-group 232.1.1.1 source 192.168.1.10`.
   - **Erst vorhersagen:** Erwartest du auf R3 für 232.1.1.1 einen `(*, G)`-Eintrag?
   - **Prüfen:** `show ip mroute 232.1.1.1` auf R3 zeigt direkt einen `(S,G)`-Eintrag ohne `(*,G)`.
   - **Denkfrage:** Warum braucht SSM keinen RP?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 2:** Eine Loopback ist immer up und über jeden verfügbaren Weg erreichbar. Fällt der RP aus, finden neue Quellen und Empfänger nicht mehr zueinander. Bestehende Shortest Path Trees laufen weiter. Für Redundanz gibt es Anycast-RP mit MSDP.
- **Zu 3:** REC1 meldet sich per IGMP bei R3. R3 schickt daraufhin einen PIM-Join Richtung RP, und so entsteht `(*,G)` auf dem Weg bis R2. Der IGMP-Querier fragt im LAN regelmäßig nach, ob es noch Empfänger gibt. Bei IGMPv2 übernimmt das der Router mit der niedrigsten IP.
- **Zu 4:** R1 sieht die Quelle und schickt die ersten Pakete in Register-Nachrichten per Unicast an den RP. Der RP packt sie aus und schickt sie den Shared Tree hinunter. Er baut außerdem einen `(S,G)`-Baum zu R1 auf. R3 erhält die ersten Pakete, erfährt so die Quelle und baut einen direkten `(S,G)`-Baum zur Quelle. Sobald Daten darüber ankommen, setzt er das Flag `T`.
- **Zu 5:** Der Router schaut in der Unicast-Tabelle nach, über welches Interface er die Quelle erreicht. Nur Multicast-Pakete, die auf genau diesem Interface ankommen, leitet er weiter. Alle anderen verwirft er. So verhindert Multicast Schleifen.
- **Zu 6:** Wenn es viele Quellen mit wenig Verkehr gibt, spart das Einträge und Zustände in den Routern. Oder wenn der RP ohnehin auf dem besten Weg liegt.
- **Zu 7:** BSR ist Teil des PIMv2-Standards und verteilt die RP-Informationen in PIM-Nachrichten von Router zu Router. Auto-RP ist eine Cisco-Lösung mit den Gruppen 224.0.1.39 (Kandidaten) und 224.0.1.40 (Mapping Agent). Sie braucht Dense Mode oder `ip pim autorp listener`.
- **Zu 8:** Der Empfänger nennt per IGMPv3 die Quelle gleich mit. Der Router kann sofort einen Baum direkt zur Quelle bauen. Der RP wird nur gebraucht, um unbekannte Quellen und Empfänger zusammenzubringen.

</details>

## Teil B – Reparieren

Arbeitsfolge für den gemeinsamen Startstand: 4 → 3 → 2 → 1. Behalte jede Korrektur für die nächste Etappe bei. Nimm nur vorübergehende Testeingriffe zurück. Die Symptomangaben gelten jeweils nach den vorangehenden Reparaturen.

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **4 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** REC1 bekommt keine Pakete, REC2 schon. **Soll:** Ein Ping von SRC an 239.1.1.1 wird von 192.168.3.10 und 192.168.4.10 beantwortet.

**Ticket 2:** REC2 ist der Gruppe beigetreten und bekommt trotzdem nichts. **Soll:** REC2 antwortet auf den Ping von SRC an 239.1.1.1.

**Ticket 3:** SRC sendet, aber kein Router kennt die Quelle. **Soll:** R1 zeigt einen `(S,G)`-Eintrag.

**Ticket 4:** R2 leitet kein Multicast weiter, obwohl seine PIM-Nachbarn sichtbar sind. **Soll:** Ein Testbeitritt der Loopback0 von R2 (`ip igmp join-group 239.1.1.1`, danach entfernen) erzeugt einen Eintrag in `show ip mroute`.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Prüfe vor der Reparatur Unicast-Nachbar, lokale IGMP-Mitgliedschaft und PIM auf R3 getrennt. Warum fehlt der Nachbar zu R2 trotz funktionierendem Unicast? Verifiziere am Ende auf R2 beide Ausgänge im (S,G)-Eintrag und auf SRC mit `ping 239.1.1.1 repeat 4 timeout 1` Antworten von 192.168.3.10 und 192.168.4.10 für dieselbe Sequenznummer.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

REC2 soll der Gruppe beigetreten sein. Prüfe auf R4 den Last Reporter, das RP-Mapping und den RPF-Weg. Warum reicht der lokale IGMP-Beitritt nicht? Prüfe nach der Änderung den Eingang und den Ausgang für (S,G) auf R4 und die Antwort von REC2.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Nach Wiederherstellung von Multicast-Routing auf R2 sendet SRC, aber am ersten Router fehlt der Quellenzustand. Auf R1 gibt es keine `(S,G)`-Einträge.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

Auf R2 fehlt in `show ip mroute` der Eintrag für 239.1.1.1, obwohl die PIM-Nachbarn sichtbar sind. **Nachweis:** Ein Testbeitritt der Loopback0 von R2 (`ip igmp join-group 239.1.1.1`, danach wieder entfernen) erzeugt einen Eintrag. Die Zustellung an REC1 und REC2 prüfst du nach den übrigen Tickets.

</details>

## Verifikation
```
show ip pim neighbor
show ip pim rp mapping
show ip igmp groups
show ip mroute [239.1.1.1]
show ip rpf 192.168.1.10
show ip mfib
```

| Befehl | Das solltest du sehen |
|---|---|
| `show ip mroute 239.1.1.1` auf R2 | `(*, 239.1.1.1)` mit RP 10.255.0.2 und `(192.168.1.10, 239.1.1.1)` |
| Ping von SRC an 239.1.1.1 | Antworten von REC1 und REC2 |
| `show ip rpf 192.168.1.10` auf R3 | RPF-Interface = Uplink zu R2 |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Welche MAC-Adresse gehört zur Gruppe 239.1.1.1?
<details><summary>Antwort</summary>

**01-00-5E-01-01-01.** Die unteren 23 Bit der Gruppenadresse werden an das feste Präfix 01-00-5E angehängt. 239.1.1.1 endet auf 1.1.1, also 01.01.01. Weil 5 Bit verloren gehen, teilen sich 32 Gruppen dieselbe MAC.

</details>

2. Warum sieht ein Empfänger-Router nach dem ersten Datenpaket `(S,G)` mit Flag `T`?
<details><summary>Antwort</summary>

**Er ist auf den Shortest Path Tree zur Quelle gewechselt.** Zuerst kommen die Daten über den RP (Shared Tree, `(*,G)`). Danach baut der letzte Router einen direkten Baum zur Quelle auf. Das Flag `T` zeigt, dass Daten auf diesem Baum ankommen.

</details>

3. Was löst ein `RPF failed` aus?
<details><summary>Antwort</summary>

**Ein Paket kommt auf einem anderen Interface an als dem Rückweg zur Quelle.** Der Router prüft per Unicast-Routing, über welches Interface er die Quelle erreicht. Kommt das Paket woanders an, verwirft er es. Ursachen: asymmetrisches Routing, fehlende Route oder ein falsches statisches `ip mroute`.

</details>

4. Was kann IGMPv3, was IGMPv2 nicht kann?
<details><summary>Antwort</summary>

**IGMPv3 kann Quellen angeben.** Ein Empfänger meldet damit, von welchen Quellen er eine Gruppe empfangen will (Include) oder nicht will (Exclude). Genau das braucht SSM. IGMPv2 kennt nur die Gruppe und hat gegenüber Version 1 die Leave-Nachricht eingeführt.

</details>

## Prüfungsbezug
- Bereiche: 224.0.0.0/24 lokal, 232.0.0.0/8 SSM, 239.0.0.0/8 administrativ.
- PIM-SM: Shared Tree `(*,G)` zum RP, Quellbaum `(S,G)`, Register- und Join-Nachrichten.
- Der RPF-Check prüft das Eingangs-Interface gegen den Unicast-Rückweg zur Quelle.
- IGMPv2: Querier und General Query. IGMPv3: Quellfilter, nötig für SSM.
- Multicast-MAC: 01-00-5E plus die unteren 23 Bit der Gruppenadresse.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
