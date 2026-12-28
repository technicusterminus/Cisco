# Lab 08 – NTP, Syslog und SNMPv3

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 08` starten.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `ping 10.0.12.2` die Verbindung zu R2 prüfen. Lies anschließend mit `show clock` die Ausgangszeit ab und notiere sie für den späteren NTP-Vergleich.

**Dauer:** 75 min aktive Arbeit für den Vollpfad, davon 45 min NTP. Plane bei einem Kaltstart zusätzliche Wartezeit je Stufe ein. Für eine kurze Einheit nutze den [10-Minuten-Fall](#schnelltest) · **Niveau:** leicht bis mittel · **Nodes:** 3× iosv

Management-Plane-Grundlagen: authentifizierte NTP-Hierarchie (Stratum, Server/Peer), Syslog mit Severity und Quell-Interface, SNMPv3 mit authPriv. PTP wird konzeptionell behandelt (Hardwareunterstützung nötig).

**Lernziele:** Nach diesem Lab kannst du …

- NTP mit Authentisierung aufbauen und den Synchronisationszustand lesen.
- Syslog-Level gezielt einstellen.
- SNMPv3 mit authPriv einrichten.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.3.a` | NTP und PTP | 32 |
| `Ziel::4.1` | Diagnose, SNMP und Syslog | 40 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
 R1 (NTP Master, Stratum 3) ──── R2 (Client und Server, Stratum 4) ──── R3 (Client, Stratum 5)
   10.0.12.0/30                       10.0.23.0/30
```

| Gerät | Lo0 | Links |
|---|---|---|
| R1 | 1.1.1.1/32 | Gi0/0 10.0.12.1/30 |
| R2 | 2.2.2.2/32 | Gi0/0 10.0.12.2/30, Gi0/1 10.0.23.1/30 |
| R3 | 3.3.3.3/32 | Gi0/0 10.0.23.2/30 |

Das statische Routing ist vorgegeben. R2 fragt R1 unter 10.0.12.1, R3 fragt R2 unter 10.0.23.1. Die Clients senden mit ihrer Loopback-Adresse. Prüfe daher **auf R2** `ping 10.0.12.1 source Loopback0 repeat 3` und **auf R3** `ping 10.0.23.1 source Loopback0 repeat 3`. Bei einem Fehler prüfe den Rückweg zur jeweiligen Loopback. Ein erfolgreicher Ping belegt nur die IP-Erreichbarkeit.

<a id="schnelltest"></a>
## Schnelltest · Warten oder eingreifen?

**10 Minuten, ohne laufenden Controller.** Die Werte sind gekürzte Beobachtungen aus zwei CML-Läufen. Entscheide je Zeile, was du belegen kannst, welchen Befehl du als Nächstes eingibst und ob du etwas ändern würdest.

| Fall | Beobachtung |
|---|---|
| A | Ein Client erreicht seinen Server per Ping 3/3. Reach 0, `assoc in packets` 32 → 44 und `assoc error packets` 32 → 44. Der Server meldet FREQ. |
| B | R3 zeigt `*~10.0.23.1`, Peer-Stratum 4, Reach 377. Lokal steht `Clock is unsynchronized, stratum 5` und FREQ. |
| C | Später zeigt R3 dieselbe Quelle, lokal `Clock is synchronized, stratum 5` und CTRL. Die Uhrzeit auf R1 wurde von Hand gesetzt. |

<details><summary>Auswertung erst nach deiner Entscheidung öffnen</summary>

- **A** – Zwölf Pakete kamen an, zwölf Fehler kamen hinzu. Kontrolliere zuerst `show ntp status` auf dem Server. Warte die Driftmessung ab. Bleibt der Fehler danach bestehen, prüfe die Client-Assoziation und die Authentisierung. Die Zahlen allein benennen keine eindeutige Ursache.
- **B** – R3 hat R2 ausgewählt. Die lokale Uhr misst noch die Drift. Lass die Konfiguration unverändert und prüfe später erneut `show ntp status`. Der Wert 4 gehört zur Quelle, 5 zum Client.
- **C** – Die lokale Synchronisation ist belegt. Ein Vergleich mit einer unabhängigen Referenz wäre nötig, um auch die absolute Uhrzeit zu bestätigen.

[Messungen aus Lab 08](../Live-Pruefung/08-Management.md) · [Vergleichsfall 23, Ticket 8](../Live-Pruefung/Tickets-23-24.md) · [Cisco zur Auswertung der Assoziationen](https://www.cisco.com/c/en/us/support/docs/technical-details/220303-verify-ntp-status-with-the-show-ntp-asso.html)

</details>

## Messprotokoll für Teil A und B

Führe diese drei Befehle auf dem untersuchten Router aus. Bei R2 und R3 prüfst du zusätzlich den Status des jeweils vorgelagerten Routers.

```text
show ntp status
show ntp associations
show ntp associations detail
```

| Gerät / Zeitpunkt | Server-IP, Stern und Peer-Stratum | Reach | Pakete / Fehler gesamt | Lokaler Status, Stratum und Referenz | Nächster Schritt |
|---|---|---|---|---|---|
| Vorher | | | | | |
| Nach zwei neuen Abfragen | | | | | |
| Nach Korrektur oder Wartezeit | | | | | |

Richte dich nach `poll` und dem Anstieg der gesendeten Pakete. Vergleiche Zähler nur für dieselbe Assoziation. Nach einer Neuanlage beginnt eine neue Messreihe. Je nach Image variieren die Feldnamen.

| Was siehst du? | Was prüfst du jetzt? |
|---|---|
| Kein Eintrag für den vorgesehenen Server | Vergleiche Server-IP und Betriebszustand mit dem Plan. |
| Reach 0, gesendete Pakete steigen, empfangene bleiben gleich | Quelladresse, Hin- und Rückweg sowie UDP 123 prüfen. |
| Reach 0, Empfang und Fehler steigen | Serverstatus, Schlüsselzuordnung und neue Meldungen vergleichen. Ein fehlendes Log schließt eine Ablehnung nicht aus. |
| Stern und FREQ, lokal noch unsynchronisiert | Driftmessung läuft. Bei weiterhin gültiger Quelle abwarten und erneut messen. |
| Lokal synchronisiert | Referenz und Stratum mit dem Plan abgleichen. Erst dann die nächste Stufe abnehmen. |

**Reach lesen.** Das Feld zeigt die letzten acht Abfrageintervalle in Oktalschreibweise. Bei acht erfolgreichen Abfragen ab null ergibt sich `1 → 3 → 7 → 17 → 37 → 77 → 177 → 377`. Ein einzelner Ausfall nach 377 ergibt 376. Für die lokale Abnahme ist 377 weder erforderlich noch allein ausreichend.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Gib Konfigurationsbefehle im globalen Konfigurationsmodus ein. Kehre mit `end` für die Messungen zum Prompt mit `#` zurück.

1. **Uhr und Zeitzone.** Prüfe auf allen Geräten `show clock detail`. Setze bei Bedarf im Konfigurationsmodus `clock timezone CET 1` und `clock summer-time CEST recurring last Sun Mar 2:00 last Sun Oct 3:00`. Stelle eine falsche Zeit vor dem NTP-Start nur auf R1 mit `clock set` im privilegierten EXEC-Modus richtig.
   - **Denkfrage** – Warum erschweren unterschiedliche Uhren die Analyse eines Ausfalls?
2. **R1 als Laborquelle.** Richte auf allen drei Routern den gemeinsamen Laborschlüssel mit `ntp authentication-key 1 md5 NtpKey123`, `ntp trusted-key 1` und `ntp authenticate` ein. Aktiviere nur auf R1 `ntp master 3`. Starte das Messprotokoll. Das Verfahren dient der IOSv-Übung im isolierten Lab.
   - **Denkfrage** – Was wäre die Folge einer falsch gestellten Laborquelle? Wie unterscheiden sich Server und Peer?
3. **Zeitpfad aufbauen.** Prüfe die beiden Loopback-Pings aus dem Adressplan. Setze zuerst auf R2 und R3 `ntp source Loopback0`. Konfiguriere auf R2 `ntp server 10.0.12.1 key 1` und auf R3 `ntp server 10.0.23.1 key 1`. Du kannst beide Clients sofort vorbereiten. Nimm die Geräte anschließend in der Reihenfolge R1 → R2 → R3 ab.
   - **Wartezeit nutzen** – Im CML-Test dauerte die Driftmessung auf einer Stufe rund 15 Minuten. Sie kann auf den Folgestufen erst später beginnen. Bearbeite in dieser Zeit Schritt 6 bis 9. Ein einzelner Poll ist keine Frist.
   - **Denkfrage** – Wie unterscheiden sich auf R3 das Stratum der Quelle und das lokale Stratum?
4. **Authentisierung isoliert testen.** Beginne erst nach vollständiger Synchronisation. Erfasse die drei Anzeigen auf R3 und den Status von R2. Ändere ausschließlich auf R3 das Schlüsselmaterial von ID 1 mit `ntp authentication-key 1 md5 ProbeFalsch8`. Lass Serveradresse, ID und Vertrauensstellung unverändert. Prüfe den Ping und beobachte mindestens zwei neue Abfragen. Halte den Unterschied zum Ausgangszustand fest. Bereits gesetzte Reach-Bits oder ein Stern können noch sichtbar bleiben.
   - **Rückbau** – Stelle auf R3 auch bei unklarem Ergebnis `ntp authentication-key 1 md5 NtpKey123` wieder her. Warte auf neue akzeptierte Antworten und prüfe erneut Referenz und lokalen Status. Bei unveränderten Zählern ist die Fehlerwirkung noch unbelegt.
   - **Denkfrage** – Welche Aussage erlaubt ein gültiger Authentisierungscode über die Uhrzeit?
5. **Quelle und Rückweg.** Vergleiche auf R3 `ping 10.0.23.1 repeat 3` mit `ping 10.0.23.1 source Loopback0 repeat 3`. Prüfe auf R2 `show ip route 3.3.3.3`. Erkläre den Unterschied der beiden Rückwege.
   - **Denkfrage** – Was bleibt bei einer Loopback-Quelle stabil?
6. **Syslog ohne Unterbrechung des Zeitpfads.** Setze `logging buffered 16384 informational` und `logging source-interface Loopback0`. Nutze auf R2 den unten beschriebenen [Logtest](#logtest). Die lokale Anzeige prüft den Puffer. Ein externer Syslog-Empfänger ist in dieser Topologie nicht vorhanden.
   - **Denkfrage** – Welche Severity haben `%LINK-3-UPDOWN` und `%LINEPROTO-5-UPDOWN`?
7. **SNMPv3.** Lege eine Gruppe `MON` mit Sicherheitsstufe `priv` an und einen Benutzer `monitor` mit `auth sha` und `priv aes 128`. Die Read-View `V-ALL` umfasst den gesamten ISO-Teilbaum. Das ist eine breite Leseberechtigung für dieses Lab.
   - **Prüfen:** `show snmp user` und `show snmp group` zeigen Benutzer und Gruppe.
   - **Denkfrage:** Was macht SNMPv3 anders als v1 und v2c?
8. **Zeitstempel.** Setze `service timestamps log datetime msec localtime show-timezone year`.
   - **Prüfen:** Wiederhole den Logtest. Neue Log-Meldungen tragen Datum, Millisekunden und Zeitzone.
   - **Denkfrage:** Warum gibt es für Debug-Meldungen eine eigene Einstellung?
9. **PTP verstehen.** Beschreibe ohne Konfiguration die Rollen Grandmaster, Boundary Clock und Transparent Clock sowie die Nachrichten Sync, Follow_Up und Delay_Req.
   - **Prüfen:** Du kannst für Grandmaster, Boundary Clock und Transparent Clock sagen, ob sie die Zeit vorgibt, neu ausgibt oder nur die Verweilzeit einrechnet, und die vier Nachrichten in der richtigen Reihenfolge aufschreiben.
   - **Denkfrage:** Wovon hängt die Genauigkeit von PTP und NTP ab?
   - **PTP-Konfiguration lesen (Papier):** Auf dem vorgelagerten Taktgeber steht `ptp domain 24`. Der benachbarte Switch nutzt bei gleichem PTP-Profil und Transport `ptp domain 25`. Sage voraus, ob der Switch über diese Verbindung synchronisiert. Welche Einstellung vergleichst du zuerst?

10. **Auszüge interpretieren (NTP und PTP).** Die Prüfung verlangt, Zeitkonfigurationen zu *interpretieren*. Lies die drei Auszüge unten und beantworte die Fragen schriftlich, bevor du die Antworten im README nachliest. PTP läuft auf IOSv nicht, deshalb stammen die PTP-Auszüge von Catalyst-Switches mit Hardware-Zeitstempeln.
   - **Erst vorhersagen:** Synchronisiert R5 in Auszug A? Notiere Ja oder Nein, bevor du weiterliest.
   - **Prüfen:** Du hast alle sechs Fragen beantwortet und jede Antwort mit einer konkreten Zeile aus einem Auszug begründet.

**Auszug A – NTP auf R5**

```
R5# show running-config | include ntp
ntp authentication-key 1 md5 NtpKey123
ntp authenticate
ntp server 10.0.12.1 key 1 prefer
ntp server 10.0.13.1
R5# show ntp associations

  address         ref clock       st   when   poll reach  delay  offset   disp
 ~10.0.12.1       127.127.1.1      3     12     64   377  1.204   0.311  0.190
 ~10.0.13.1       .INIT.          16      -     64     0  0.000   0.000 15937.
 * sys.peer, # selected, + candidate, - outlyer, x falseticker, ~ configured
R5# show ntp status
Clock is unsynchronized, stratum 16, no reference clock
```

**Auszug B – PTP auf SW-B (Catalyst, IOS XE)**

```
SW-B# show ptp clock
 PTP CLOCK INFO
  PTP Device Type: Boundary clock
  PTP Device Profile: Default Profile
  Clock Domain: 0
  Priority1: 128
  Priority2: 128
  Clock Quality:
        Class: 248
  Offset From Master(ns): 14
  Mean Path Delay(ns): 412
  Steps Removed: 1
SW-B# show ptp parent
 PTP PARENT PROPERTIES
  Parent Clock Identity: 0x0:1D:C1:FF:FE:12:34:56
  Grandmaster Clock Identity: 0x0:1D:C1:FF:FE:12:34:56
  Grandmaster Clock Quality:
        Class: 6
  Priority1: 100
SW-B# show ptp port
 Port: TenGigabitEthernet1/1/1     Port state: SLAVE
 Port: GigabitEthernet1/0/10       Port state: MASTER
 Port: GigabitEthernet1/0/11       Port state: MASTER
```

**Auszug C – PTP auf SW-C, angeschlossen an SW-B Gi1/0/10**

```
SW-C# show ptp clock
  PTP Device Type: Boundary clock
  Clock Domain: 1
  Priority1: 128
  Priority2: 128
  Steps Removed: 0
SW-C# show ptp port
 Port: GigabitEthernet1/0/1        Port state: MASTER
```

**Fragen zu den Auszügen**

1. Warum ist R5 in Auszug A nicht synchronisiert, obwohl 10.0.12.1 antwortet (`reach 377`)? Welche eine Zeile fehlt?
2. Was bedeuten `.INIT.` und Stratum 16 bei 10.0.13.1, und was prüfst du dort zuerst?
3. Welche Rolle hat SW-B, und wie weit ist er vom Grandmaster entfernt? Woran erkennst du das?
4. Welcher Port von SW-B zeigt Richtung Grandmaster, und welche Ports geben die Zeit weiter?
5. Warum synchronisiert SW-C nicht auf SW-B, obwohl beide Boundary Clocks sind und das Kabel steckt?
6. Ein zweiter Kandidat mit `Priority1: 128` und Clock Class 6 kommt ins Netz. Wer wird Grandmaster, und in welcher Reihenfolge vergleicht der Best Master Clock Algorithm?

<details><summary>Antworten zu den Auszügen</summary>

1. **Es fehlt `ntp trusted-key 1`.** Mit `ntp authenticate` nimmt R5 nur Server an, deren Schlüssel als vertrauenswürdig markiert ist. Der Schlüssel 1 ist definiert und am Server angegeben, aber nicht vertraut. Deshalb steht vor 10.0.12.1 nur `~` (konfiguriert) und kein `*` (sys.peer), und R5 bleibt auf Stratum 16.
2. **Der Server hat noch nie geantwortet.** `.INIT.` heißt, dass die Verbindung noch im Aufbau ist. Stratum 16 bedeutet „nicht synchronisiert“, `reach 0` heißt, keine der letzten acht Abfragen kam an. Zuerst prüfst du die Erreichbarkeit (`ping 10.0.13.1`) und danach, ob dort überhaupt NTP läuft und keine ACL UDP 123 blockiert.
3. **SW-B ist Boundary Clock und direkter Nachbar des Grandmasters.** `PTP Device Type: Boundary clock` und `Steps Removed: 1`. Parent und Grandmaster haben dieselbe Clock Identity, der Takt kommt also ohne Zwischenstation.
4. **Te1/1/1 zeigt zum Grandmaster (SLAVE), Gi1/0/10 und Gi1/0/11 geben die Zeit weiter (MASTER).** Eine Boundary Clock synchronisiert sich auf genau einem Port und ist auf den anderen selbst Taktgeber für die nachfolgenden Geräte.
5. **Unterschiedliche PTP-Domäne: SW-B nutzt Domain 0, SW-C Domain 1.** PTP-Geräte werten nur Nachrichten aus der eigenen Domäne aus. SW-C sieht deshalb keinen besseren Taktgeber, hält sich selbst für den besten (`Steps Removed: 0`) und sendet als MASTER.
6. **Der bisherige Grandmaster bleibt, weil seine Priority1 100 kleiner ist als 128.** Der Algorithmus vergleicht der Reihe nach Priority1, Clock Class, Clock Accuracy, Offset Scaled Log Variance, Priority2 und zuletzt die Clock Identity. Der kleinere Wert gewinnt. Die gleiche Clock Class spielt erst eine Rolle, wenn Priority1 gleich ist.

</details>


<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 1:** Nur mit gleicher Zeit lassen sich Meldungen verschiedener Geräte in die richtige Reihenfolge bringen. Zertifikate haben ein Gültigkeitsfenster. Eine falsche Uhr kann die Zertifikatsprüfung bei HTTPS oder IPsec scheitern lassen. Bei einem Vorfall brauchst du eine belastbare Zeitleiste.
- **Zu 2:** Sinnvoll ist `ntp master`, wenn es keine externe Zeitquelle gibt, etwa im Labor oder in einem isolierten Netz. Gefährlich wird es, wenn die Uhr falsch geht und alle anderen die falsche Zeit übernehmen. Bei `ntp server` holt sich der Router die Zeit nur. Bei `ntp peer` können sich beide gegenseitig synchronisieren.
- **Zu 3:** R2 zeigt R1 als Peer mit Stratum 3 und lokal Stratum 4. R3 zeigt für R2 Stratum 4 und lokal Stratum 5.
- **Zu 4:** Der Code belegt bei geheim gehaltenem Schlüssel die Integrität der Nachricht und die Kenntnis des Schlüssels beim Absender. Auch eine berechtigte Quelle kann die falsche Zeit liefern.
- **Zu 5:** Die konfigurierte Loopback-Adresse bleibt bei einem Wechsel des Ausgangsports gleich. Der Rückweg muss weiterhin funktionieren. Server und ACLs können sich auf eine feste Adresse verlassen.
- **Zu 6:** Aufbau: `%FACILITY-SEVERITY-MNEMONIC`. Bei `%LINK-3-UPDOWN` ist LINK die Quelle, 3 das Level (Error) und UPDOWN die Art der Meldung. Die Meldung `%LINEPROTO-5-UPDOWN` hat Level 5 (Notifications). Die Level reichen von 0 (Emergency) bis 7 (Debug).
- **Zu 7:** v1 und v2c senden die Community im Klartext. v3 hat Benutzer mit Anmeldung und Verschlüsselung (USM) und regelt per View, wer welche Daten sehen darf (VACM).
- **Zu 8:** Debug- und Log-Meldungen haben getrennte Einstellungen für Zeitstempel. Bei Debugs will man oft die Uptime oder Millisekunden sehen, unabhängig vom Log-Format.
- **Zu 9:** Der Grandmaster ist die gemäß den Auswahlregeln bevorzugte Uhr im Netz, gewählt über den Best Master Clock Algorithm. Eine Boundary Clock synchronisiert sich auf einem Port und gibt die Zeit auf den anderen weiter. Eine Transparent Clock leitet nur weiter und trägt die Zeit ein, die das Paket bei ihr verbracht hat. Bei Two-Step liefert Follow_Up den präzisen Sendezeitpunkt der Sync-Nachricht, Delay_Req und Delay_Resp messen die Laufzeit. Hardware-Zeitstempel und kontrollierte Pfade können die PTP-Genauigkeit erhöhen. Profil, Implementierung und Pfadasymmetrie beeinflussen die erreichbare Genauigkeit. Im Beispiel trennen die Domain-IDs 24 und 25 die beiden Zeitsysteme, daher vergleichen wir zuerst die Domain-Konfiguration am Taktgeber und am Switch.

</details>

## Teil B – Reparieren

Importiere `topology-repair.yaml` als **separates** Lab. Vier Fehler sind gleichzeitig aktiv. Halte pro Ticket zuerst eine Hypothese und einen Befund fest. Übernimm keine vollständige Musterkonfiguration.

Arbeitsfolge für den gemeinsamen Startstand: 1 → 4 → 2 → 3. Notiere auf jedem Gerät `show ntp status`, `show ntp associations` und `show ntp associations detail`. Vergleiche vor und nach jeder Änderung Quelle, Reach, Paket- und Fehlerzuwachs sowie lokale Referenz und Stratum. Prüfe die Zeitkette von R1 über R2 nach R3. Nutze Wartezeit für Ticket 4. FREQ kann bei gültiger Quelle die laufende Driftmessung anzeigen.

**Ticket 1:** Keines der Geräte hat eine gültige Zeit. Beginne bei R1. **Soll:** R1 ist synchron auf Stratum 3, ohne Änderung an den Clients.

**Ticket 2:** R1 ist synchron und von R2 aus erreichbar, R2 übernimmt die Zeit trotzdem nicht. **Soll:** R2 ist synchron auf Stratum 4.

**Ticket 3:** R2 ist synchron, R3 bleibt bei Reach 0. **Soll:** R3 ist synchron auf Stratum 5 und hat genau eine Serveradresse konfiguriert.

**Ticket 4:** Auf R2 fehlen Zustandswechsel von Interfaces im Log-Puffer. **Soll:** Schaltest du eine Test-Loopback aus und wieder ein, steht die Meldung mit aktueller Zeit in `show logging`.

<a id="logtest"></a>
### Logtest auf R2

Prüfe zuerst mit `show ip interface brief`, dass Loopback88 frei ist. Bei belegter Nummer wähle eine freie Nummer und passe den Filter an. Gib die Befehle einzeln ein. Warte nach dem Abschalten und nach dem Einschalten jeweils auf den Zustandswechsel.

```text
show logging | include Buffer logging
configure terminal
interface Loopback88
 shutdown
end
show interfaces Loopback88
configure terminal
interface Loopback88
 no shutdown
end
show logging | include Loopback88
```

Vergleiche die Zeit der letzten Meldung mit dem Test. Eine alte Zeile oder eine Meldung nur auf der Konsole genügt nicht. Entferne nach der letzten Probe im Konfigurationsmodus ausschließlich die selbst angelegte Schnittstelle mit `no interface Loopback88`.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Beginne auf R1 mit `show ntp status`. Gibt es eine Referenz für die vorgesehene Laborquelle auf Stratum 3? Vergleiche einen fehlenden Referenzgeber mit einer bereits ausgewählten Quelle in FREQ. Belege am Ende den lokalen Synchronstatus. Ändere dafür keine Client-Konfiguration.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

R2 übernimmt die Zeit von R1 nicht. Prüfe zuerst R1 und dann auf R2 `ping 10.0.12.1 source Loopback0 repeat 3`. Vergleiche die Serverzuordnung und die Vertrauensstellung der verwendeten Schlüssel-ID auf R2. Notiere keine Schlüsselwerte. Ändere nur die nachweislich abweichende Einstellung. Belege über mehrere Abfragen die Annahme von Antworten und anschließend die lokale Synchronisation auf Stratum 4.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Auf R3 bleibt Reach 0. Welches Gerät soll R3 versorgen? Vergleiche das konfigurierte Ziel mit der Adresse von R2 am gemeinsamen Link. Prüfe beide Ziele mit Quelle Loopback0. Entferne einen falschen Eintrag vollständig. Belege anschließend genau eine konfigurierte Serveradresse, eine gewählte Quelle und lokal Stratum 5. Prüfe vorher, ob R2 bereits synchron ist.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

Auf R2 fehlt eine lokale Meldung der Severity 5. Prüfe `show logging` im Abschnitt Buffer logging. Nutze nur die freie Test-Schnittstelle Loopback88. Schalte sie aus und wieder ein, notiere den Zustand und suche die neue LINEPROTO-Meldung. Wiederhole dieselbe Probe nach der Korrektur. Entferne die Testschnittstelle anschließend. Die Transitports und Loopback0 bleiben aktiv.

</details>

## Verifikation

| Gerät | Gewählte Quelle | Lokaler Sollzustand |
|---|---|---|
| R1 | Eigene Referenz, im Test 127.127.1.1 | Clock is synchronized, stratum 3 |
| R2 | 10.0.12.1 mit Peer-Stratum 3 | Clock is synchronized, stratum 4 |
| R3 | 10.0.23.1 mit Peer-Stratum 4 | Clock is synchronized, stratum 5 |

Vergleiche `show ntp associations` und `show ntp status` **auf demselben Gerät**. Im beobachteten IOS steht `~` für konfiguriert und `*` für ausgewählt. Prüfe den Logtest zusätzlich im lokalen Puffer. Für Teil A kontrolliere auch `show snmp user` und `show snmp group`.

**Transfer** – Bearbeite [Lab 23, Ticket 8](../23-Capstone-Campus-Edge-Troubleshooting/README.md). Dort beziehen beide Clients ihre Zeit direkt von EDGE. Zeichne den abweichenden Zeitpfad vor deiner ersten Messung.

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. R2 zeigt `Clock is unsynchronized`, obwohl `ntp server` gesetzt ist. Die ersten Prüfungen?
<details><summary>Antwort</summary>

Prüfe den Serverstatus, dann die eingetragene Zieladresse und die Erreichbarkeit mit der NTP-Quelle. Vergleiche auf R2 `show ntp associations detail` zweimal. Reach 0 kann auch bei empfangenen, aber verworfenen Paketen auftreten. Prüfe bei gültiger Quelle und FREQ später erneut den lokalen Status.

</details>

2. Was bedeutet Stratum 16?
<details><summary>Antwort</summary>

**Die Uhr ist nicht synchronisiert.** Ein Server mit Stratum 16 gilt als ungültige Zeitquelle. Kein Client übernimmt seine Zeit.

</details>

3. Wieso `authPriv` und nicht `authNoPriv`?
<details><summary>Antwort</summary>

**Weil authNoPriv nur Herkunft und Unverfälschtheit schützt, nicht den Inhalt.** authPriv verschlüsselt zusätzlich die Nutzdaten. Wer mitliest, sieht dann keine Werte mehr.

</details>

4. Welche Schweregrade landen bei `logging buffered informational` im Puffer, und welche Stufe hat `debugging`?
<details><summary>Antwort</summary>

**Die Stufen 0 bis 6.** Informational ist Stufe 6, also kommen Emergencies (0) bis Informational in den Puffer. Debugging ist Stufe 7 und bleibt draußen.

</details>

## Prüfungsbezug
- Das Stratum steigt pro Stufe um 1. Stratum 16 heißt: nicht synchronisiert.
- NTP nutzt UDP 123. Authentisierung per Schlüssel-ID, `trusted-key` nicht vergessen.
- `ntp master` gibt die eigene Uhr als Quelle aus.
- Syslog: UDP 514, Level 0 bis 7.
- SNMPv3: noAuthNoPriv, authNoPriv, authPriv.
- PTP (IEEE 1588): Grandmaster, Best Master Clock Algorithm, Zeitstempel in Hardware.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
