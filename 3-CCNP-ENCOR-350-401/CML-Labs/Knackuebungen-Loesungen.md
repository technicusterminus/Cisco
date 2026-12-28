# Auflösung der Knackübungen

[Zur Aufgabenstellung](Knackuebungen.md). Vergleiche zuerst deinen **Grund**, dann das Ergebnis. Ein richtiges Ergebnis mit falschem Grund zählt als offen.

## K1

| Variante | Ziel erreicht? | Entscheidung fällt bei |
|---|---|---|
| A | ja | Weight, 1 gegen 0 |
| B | ja | Local Preference, 101 gegen 100 |
| C | **nein** | MED wird nicht verglichen |
| D | ja | AS-Pfad, 2 gegen 4 AS |
| E | **nein** | andere Verkehrsrichtung |

- **Zu 2:** Variante C. MED wird standardmäßig nur verglichen, wenn beide Routen vom **selben Nachbar-AS** kommen. R2 steht in AS 65010, R3 in AS 65020. Stünden beide im selben AS, würde R3 mit MED 0 gegen MED 1 gewinnen. Mit `bgp always-compare-med` auf R1 wirkt C auch hier.
- **Zu 3:** Variante E. Local Preference auf R4 bestimmt, wie AS 65100 seinen eigenen Verkehr sendet. R1 erfährt den Wert nicht.
- **Zu 4:** Ein `clear ip bgp <Nachbar> soft in`, nach dem Entfernen ebenso.

**Stolperstein:** Drei Varianten erreichen das Ziel. Fragt eine Prüfung nach *einer* Antwort, suche nach dem unterscheidenden Wort: Gilt es nur für diesen Router (Weight) oder für das ganze AS (Local Preference)? Fehlt ein Soft-Reset? Darf der Wert überhaupt verglichen werden?

## K2

Mit eingetragenen Standardwerten:

| Next Hop | Weight | LocPrf | AS-Anzahl | Origin | Scheidet aus bei |
|---|---|---|---|---|---|
| 10.1.0.2 | 0 | 90 | 2 | i | Local Preference |
| 10.2.0.2 | 0 | **100** | 3 | i | AS-Pfad |
| 10.3.0.2 | 0 | **100** | 2 | i | **gewinnt** |
| 10.5.0.2 | 0 | **100** | 2 | ? | Origin |

- **Zu 1:** Weight 500 schlägt 0. Alles Weitere wird nicht mehr angesehen.
- **Zu 2:** 10.3.0.2. Die Entscheidung fällt beim **Origin**: `i` schlägt `?`.
- **Zu 3:** 10.5.0.2. Sein AS-Pfad ist mit zwei AS kürzer als der von 10.2.0.2 mit drei.
- **Zu 4:** Die Metric (MED) kommt erst nach dem Origin an die Reihe. Dort ist bereits entschieden. Außerdem kommen beide Routen aus verschiedenen Nachbar-AS, ihr MED wird standardmäßig gar nicht verglichen.

**Stolperstein:** Ein leeres LocPrf-Feld wirkt schlechter als eine 90, zählt aber als 100.

## K3

- **Zu 1:** Die Route für 203.0.113.0/24 läuft von links nach rechts, der Verkehr von rechts nach links. Die Entscheidung trifft **AS 65002**.
- **Zu 2:** B und C passen. B macht den Weg über R4–R2 länger. C gibt R3–R1 den niedrigeren MED, und der wird verglichen, weil beide Routen aus demselben Nachbar-AS 65001 kommen. A wirkt in die falsche Richtung: Es steuert, wie AS 65001 **hinaussendet**.
- **Zu 3:** Variante D. Sie wirkt, aber R3 gehört nicht dir.
- **Zu 4:** Nichts. Local Preference wird vor AS-Pfad und MED verglichen. AS 65002 nutzt dann R4–R2. Prepending und MED sind Hinweise an den Nachbarn, keine Anweisungen.

**Stolperstein:** Bei A stimmen Router und Wert, nur die Richtung nicht. Lies in der Aufgabe zuerst „from“ und „toward“.

## K4

| Fall | R1 | R2 | Active am Ende | Grund |
|---|---|---|---|---|
| a | 90 | 100 | **R1** | R2 ist besser, darf aber nicht ablösen |
| b | 105 | 100 | **R1** | Decrement zu klein |
| c | 90 | 100 | **R2** | Track senkt, Preempt löst ab |
| d | keine Hellos | 100 | **R2** | Hold-Timer läuft ab |
| e | 110 | 100 | **R2** | R1 ist wieder besser, darf aber nicht ablösen |

- **Zu 2:** In a sendet R1 weiter Hellos und ist im Amt. In d kommen keine Hellos mehr an. Es gibt keinen lebenden Active, den R2 ablösen müsste, deshalb ist kein Preempt nötig.
- **Zu 3:** Der Vergleich von a und c. Dort braucht R2 Preempt schon für den **ersten** Wechsel. Fall e zeigt den Rückweg.

**Stolperstein:** Track und Preempt gehören meist auf **verschiedene** Router. Track auf den, der abgeben soll, Preempt auf den, der übernehmen soll.

## K5

| | HSRP | VRRP |
|---|---|---|
| Herkunft | Cisco | offener Standard |
| Rollen | Active / Standby | Master / Backup |
| Standardpriorität | 100 | 100 |
| Preempt ab Werk | **aus** | **an** |
| Hello-Takt ab Werk | 3 s | 1 s |

- **Zu 1:** In Gruppe 10 bleibt **R1** Active, obwohl R2 mit 120 besser ist. In Gruppe 20 übernimmt **R1** sofort.
- **Zu 2:** `standby 10 preempt` auf R2.
- **Zu 3:** `vrrp … preempt`, denn das ist bereits aktiv. Zeilen mit `standby` gehören zum falschen Protokoll.

**Stolperstein:** Wer gerade HSRP geübt hat, sucht bei VRRP automatisch nach der Preempt-Zeile.

## K6

- **Zu 1:** Ja. `hot-sby` heißt: ausgehandelt, aber kein Platz im Bündel.
- **Zu 2:** Nichts. Der Modus entscheidet nur, wer die Aushandlung beginnt, und die ist gelungen.
- **Zu 3:** `lacp max-bundle`, wahrscheinlich mit dem Wert 2. Drei Ports sind ausgehandelt, zwei gebündelt.
- **Zu 4:** Gi0/2 und Gi0/3. Der wartende Port rückt nach.
- **Zu 5:** `active`/`passive` und `desirable`/`auto`. Bei `passive`/`passive` fragt niemand an. `desirable`/`active` sind zwei verschiedene Protokolle. `on` handelt nicht aus und passt nur zu `on`.

**Im Lab:** Mit `max-bundle 1` zeigt `show etherchannel summary` einen Port mit `(P)` und einen mit `(H)`.

**Stolperstein:** Das Flag `P` für passive lenkt vom Zustand ab. In `show etherchannel summary` bedeutet `(P)` zudem etwas anderes, nämlich gebündelt.

## K7

| Variante | Nachbarschaft | Routen | Grund |
|---|---|---|---|
| a | FULL | **nein** | Timer gleich, aber nur R1 arbeitet mit DR |
| b | keine | nein | Hello 10 gegen 30 |
| c | FULL | **ja** | Timer gleich, beide arbeiten mit DR |
| d | FULL | **ja** | Timer gleich, beide arbeiten ohne DR |
| e | EXSTART/EXCHANGE | nein | MTU im Database-Description-Paket passt nicht |

- **Zu 2:** Hello- und Dead-Timer lassen sich angleichen. Ob ein Typ mit oder ohne DR arbeitet, gehört fest zum Typ. Dafür musst du den Netztyp selbst ändern. Der Dead-Timer folgt bei `ip ospf hello-interval` automatisch mit dem Vierfachen.
- **Zu 3:** *Gar kein Nachbar*: Hello-Angaben passen nicht, etwa Timer oder Area. *EXSTART/EXCHANGE*: MTU. *FULL ohne Routen*: Netztyp mit DR gegen Netztyp ohne DR.

**Stolperstein:** „Multipoint“ klingt nach vielen Geräten und damit nach Broadcast. Es behandelt sie aber als einzelne Punkt-zu-Punkt-Verbindungen. Merkhilfe: „Broadcast“ im Namen = DR, „Point“ im Namen = kein DR.

## K8

- **Zu 1:**
  - **A:** der **IGMP-Beitritt** des Empfängers. Ohne ihn sendet R4 keinen Join. Die Quelle ist sogar schon auf R3 bekannt.
  - **B:** die **SA-Nachricht**. R2 hat die Quelle, R3 den Interessenten, aber die RPs tauschen sich nicht aus.
  - **C:** die **Quellseite**. R2 hat keine Quelle, also kann er auch keine SA senden. Prüfe, ob SRC sendet und ob R1 sie beim RP registriert.
- **Zu 2:** Der Router der Quelle (R1) registriert. Der Router des Empfängers (R4) joint. Der Empfänger (REC) sendet IGMP. Der RP, bei dem die Quelle registriert ist (R2), sendet SA.
- **Zu 3:** Das Register ist die Anmeldung der Quelle. Ein RP ohne Interessenten antwortet mit **Register-Stop**, und der Stream wird nicht weiter verteilt. Dauerhaft fließt er nur über Interfaces, an denen vorher ein Join ankam.
- **Zu 4:** Eine **Route zur Quelle**. Zwischen zwei AS liefert sie üblicherweise BGP. MSDP sagt, *dass* es eine Quelle gibt, BGP sagt, *wie* man hinkommt.

**Stolperstein:** „Empfänger registrieren sich beim RP“ klingt richtig, vertauscht aber die Hälften. Quellen werden registriert, für Empfänger wird gejoint.

---

[Zurück zu den Knackübungen](Knackuebungen.md)
