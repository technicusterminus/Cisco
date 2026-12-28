# Lab 05 – VLANs, Trunks und EtherChannel

Für den [Ticket-Grader](README-grader.md) die separate [Grader-Topologie](topology-repair-grader.yaml) verwenden. Die Hauptprüfung mit `abnahme.py` nutzt weiterhin `topology-repair.yaml`.

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 05` starten.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf SW1 mit `show interfaces status` Gi0/0 zum SW2 suchen. Der Port muss nach dem Boot connected melden. Trunk und Bündel richtest du anschließend ein.

**Dauer:** 90 min · **Niveau:** leicht bis mittel · **Nodes:** 3× iosvl2, 4× iosv

Drei Switches, Router-on-a-Stick und drei Hosts: 802.1Q-Trunks (Native VLAN, Allowed VLANs, DTP, VTP) und EtherChannel mit LACP, PAgP und statischem Modus.

**Lernziele:** Nach diesem Lab kannst du …

- VLANs, 802.1Q-Trunks und Router-on-a-Stick aufbauen.
- EtherChannel mit LACP bündeln und Modus-Fehler erkennen.
- Mit `show interfaces trunk` und `show etherchannel summary` systematisch Layer 2 prüfen.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.1.a` | 802.1Q und Trunks | 31 |
| `Ziel::3.1.b` | EtherChannel | 34 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
                      ┌── Po1 (LACP, 2 Links) ── SW2 ── H1 (VLAN10)
 R1 ══trunk══ SW1 ════┤
                      └── Po2 (PAgP, 2 Links) ── SW3 ──┬── H2 (VLAN20)
                                                       └── H3 (VLAN10)
```

| VLAN | Name | Subnetz | Gateway (R1 Subinterface) |
|---|---|---|---|
| 10 | USERS | 10.10.10.0/24 | .1 (`Gi0/0.10`) |
| 20 | SERVERS | 10.10.20.0/24 | .1 (`Gi0/0.20`) |
| 99 | NATIVE | – | ungenutzt |

H1 10.10.10.11 (SW2 Gi1/0), H2 10.10.20.12 (SW3 Gi1/0), H3 10.10.10.13 (SW3 Gi1/1). Verkabelung: SW1 Gi0/0–0/1 ↔ SW2 Gi0/0–0/1, SW1 Gi0/2–0/3 ↔ SW3 Gi0/0–0/1, SW1 Gi1/0 ↔ R1 Gi0/0.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A.

1. **VLANs anlegen.** Lege auf allen Switches VLAN 10 (USERS), 20 (SERVERS) und 99 (NATIVE) an. Stelle VTP auf `vtp mode transparent`.
   - **Prüfen:** `show vlan brief` zeigt die drei VLANs, `show vtp status` den Modus Transparent.
   - **Denkfrage:** Warum ist ein neuer Switch im VTP-Modus Server oder Client gefährlich?
2. **Trunk zum Router.** Mache SW1 Gi1/0 zum festen Trunk (`switchport trunk encapsulation dot1q`, `switchport mode trunk`, `switchport nonegotiate`), mit Native VLAN 99 und den erlaubten VLANs 10 und 20. R1 bekommt die Subinterfaces `Gi0/0.10` und `Gi0/0.20` mit `encapsulation dot1Q` und je einer IP-Adresse.
   - **Prüfen:** `show interfaces trunk` auf SW1 listet den Trunk. Später pingt H1 sein Gateway 10.10.10.1.
3. **EtherChannel mit LACP.** Bündle die beiden Links SW1–SW2 zu Po1: SW1 `channel-group 1 mode active`, SW2 `mode passive`. Konfiguriere Po1 als Trunk (VLAN 10 und 20, Native 99).
   - **Prüfen:** `show etherchannel summary` zeigt `Po1(SU)` und beide Ports mit `(P)`.
   - **Denkfrage:** Welche Modus-Paare bilden einen Channel: active/passive, passive/passive, on/active?
4. **EtherChannel mit PAgP.** Bündle SW1–SW3 zu Po2: SW1 `mode desirable`, SW3 `mode auto`.
   - **Prüfen:** `show etherchannel summary` zeigt `Po2(SU)` mit Protokoll PAgP.
   - **Denkfrage:** Was unterscheidet PAgP von LACP?
5. **Hosts anschließen.** Konfiguriere die Ports von H1 (VLAN 10), H2 (VLAN 20) und H3 (VLAN 10) als Access-Ports mit `spanning-tree portfast`.
   - **Prüfen:** H1 pingt H3 (gleiches VLAN, nur über Layer 2) und H2 (anderes VLAN, über R1).
6. **Lastverteilung.** Setze `port-channel load-balance src-dst-ip`.
   - **Prüfen:** `show etherchannel load-balance` zeigt die neue Methode.
   - **Denkfrage:** Warum nutzt eine einzelne Verbindung immer nur einen Link des Bündels?
7. **Native VLAN falsch setzen.** Stelle auf SW3 an Po2 bewusst Native VLAN 1 ein.
   - **Prüfen:** Das Log meldet `%CDP-4-NATIVE_VLAN_MISMATCH`. Stelle danach wieder 99 ein.
   - **Denkfrage:** Welchen Angriff erschwert ein ungenutztes Native VLAN?
8. **Trunks ausdünnen.** Erlaube auf jedem Trunk nur die VLANs, die dahinter wirklich gebraucht werden.
   - **Prüfen:** `show interfaces trunk` hat drei Blöcke: allowed, allowed and active, forwarding. Achte darauf, dass jedes benötigte VLAN in allen dreien steht.

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 1:** Hat der neue Switch eine höhere Revisionsnummer, übernehmen alle anderen seine VLAN-Datenbank. Fehlen dort VLANs, verschwinden sie im ganzen Netz, und die Ports darin gehen offline. Im Modus Transparent gleicht ein Switch nichts ab.
- **Zu 3:** active/active und active/passive bilden einen Channel. passive/passive nicht, weil keine Seite anfängt. on/active auch nicht: `on` sendet keine LACP-Nachrichten.
- **Zu 4:** PAgP ist Cisco-eigen und kennt die Modi desirable und auto. LACP ist der IEEE-Standard (802.3ad) mit active und passive. Beide bündeln bis zu 8 aktive Links. LACP kann zusätzlich bis zu 8 Ports als Reserve halten.
- **Zu 6:** Der Switch berechnet aus den gewählten Feldern einen Hash, und der bestimmt den Link. Gleiche Verbindung, gleicher Hash, gleicher Link. So kommen die Pakete einer Verbindung nie in falscher Reihenfolge an.
- **Zu 7:** Double Tagging (VLAN Hopping): Ein Angreifer im Native VLAN schickt einen Frame mit zwei Tags. Der erste Switch entfernt das äußere Tag, der nächste leitet nach dem inneren weiter. Ist das Native VLAN ein ungenutztes VLAN wie 99, sitzt kein Angreifer darin.

</details>

## Teil B – Reparieren

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **4 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

Arbeitsfolge für den gemeinsamen Startstand: 1 → 4 → 2 → 3. Behalte die Reparaturen bei. Prüfe zuerst auf R1 mit `show ip interface brief` den physischen Port zum Switch. Steht er auf `administratively down`, aktiviere ihn. Das ist die Startkontrolle und kein weiterer Fehler.

**Ticket 1:** Das Bündel Po1 zwischen SW1 und SW2 kommt nicht zustande. **Soll:** Po1 steht auf beiden Switches, beide Mitglieder tragen ein `P`, und der Ausfall eines Links trennt H1 nicht.

**Ticket 2:** Der Verkehr von H2 (VLAN 20) kommt nicht bis SW1. **Soll:** SW1 lernt die MAC-Adresse von H2 in VLAN 20.

**Ticket 3:** Die Frames von H2 erreichen den Trunk zu R1, trotzdem antwortet 10.10.20.1 nicht. **Soll:** Beide Gateways antworten.

**Ticket 4:** H3 (10.10.10.13) erreicht weder H1 noch sein Gateway. **Soll:** Beide Pings gehen.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Prüfe zuerst auf R1 mit `show ip interface brief` den physischen Trunk Gi0/0 und aktiviere ihn bei administratively down. Vergleiche für Po1 Protokoll und Mitglieder auf SW1 und SW2. Ein lokales SU allein genügt nicht. Löse vor einem Protokollwechsel die alte Kanalzuordnung an beiden Mitgliedern der betroffenen Seite. Warte auf Bündelung und STP. Prüfe H1 → Gateway. Schalte für den Ausfalltest Gi0/0 auf beiden Switches ab, da der virtuelle Link einen einseitigen Ausfall verzögert melden kann. Prüfe die verbleibende Verbindung und aktiviere beide Ports wieder.

Vergleiche auf beiden Switches die Protokollspalte, die Flags von Po1 und die Flags jedes Mitgliedsports. Lies mit `show lacp neighbor` ab, ob beide Partnerports tatsächlich miteinander sprechen. Schalte nach der Reparatur in der Testkopie ein einzelnes Mitglied kurz ab, prüfe den Zustand des Bündels und stelle das Mitglied wieder her. Belege zum Schluss, dass beide Ports wieder ein `P` tragen.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

Prüfe nach 1 zuerst Ticket 4, dann 2 und 3. H2 bleibt ohne Antwort von 10.10.20.1. Verfolge VLAN 20 über beide Enden von Po2 mit `show interfaces trunk`. Belege die Weiterleitung und prüfe auf SW1, ob die MAC von H2 in VLAN 20 ankommt. Das Gateway hat einen weiteren Fehler.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Nach Ticket 2 erreicht VLAN 20 den Trunk zu R1, aber H2 erreicht 10.10.20.1 weiterhin nicht. Vergleiche die Tags der beiden Subinterfaces mit dem VLAN-Plan. Prüfe am Ende beide Gateways.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

H3 (10.10.10.13) erreicht weder H1 noch das Gateway.

</details>

## Verifikation
```
show vlan brief
show interfaces trunk
show etherchannel summary
show etherchannel load-balance
show lacp neighbor
show pagp neighbor
show vtp status
```

| Befehl | Das solltest du sehen |
|---|---|
| `show etherchannel summary` auf SW1 | `Po1(SU)` mit `Gi0/0(P) Gi0/1(P)` (LACP), `Po2(SU)` mit PAgP |
| Ping von jedem Host | jeder Host erreicht sein Gateway, H1 erreicht H2 über R1 |
| `show interfaces trunk` | Native VLAN 99 auf allen Trunks |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Zwei Switches stehen auf `dynamic auto`. Entsteht ein Trunk?
<details><summary>Antwort</summary>

**Nein, es entsteht kein Trunk.** `dynamic auto` wartet nur und fragt selbst nicht. Zwei wartende Seiten bleiben Access-Ports. Mindestens eine Seite muss `dynamic desirable` oder `trunk` sein.

</details>

2. Ein Port ist in einem Channel gelistet, aber als `s` (suspended) markiert. Typische Ursache?
<details><summary>Antwort</summary>

**Die Parameter oder der Modus passen nicht zur Gegenseite.** Zum Beispiel `on` gegen `active`, eine andere VLAN-Liste oder andere Speed- und Duplex-Werte. Der Switch nimmt den Port dann nicht ins Bündel auf.

</details>

3. Wozu `switchport nonegotiate`?
<details><summary>Antwort</summary>

**Es schaltet DTP ab, also das Aushandeln eines Trunks.** So kann ein angeschlossenes Gerät keinen Trunk erzwingen. Voraussetzung: Der Port steht fest auf `access` oder `trunk`.

</details>

## Teil D – Ausbau

[**Aufgaben zu Teil D**](AUSBAU.md) · 70 min · Startdatei [`topology-ausbau.yaml`](topology-ausbau.yaml), Teil A ist darin fertig konfiguriert.

Drei Stufen ohne Befehlsliste: LACP-Reserveport, Mindestzahl aktiver Links, Layer-3-EtherChannel, drei Diagnosefälle. Beginne erst, wenn du Teil A und B ohne Lösung schaffst.

## Prüfungsbezug
- LACP: active/active und active/passive bilden einen Channel, passive/passive nicht.
- PAgP: desirable/desirable und desirable/auto bilden einen Channel.
- `on` verhandelt nichts und passt nur zu `on`.
- Speed, Duplex, Trunk-Modus, Native VLAN und erlaubte VLANs müssen auf allen Mitgliedsports gleich sein.
- DTP: auto/auto ergibt Access, desirable baut einen Trunk auf, `switchport nonegotiate` schaltet DTP ab.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
- `solutions/AUSBAU.md`: Lösung zu Teil D (Spoiler!)
