# Lab 08 – NTP, Syslog und SNMPv3

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `ping 10.0.12.2` die Verbindung zu R2 prüfen. Lies anschließend mit `show clock` die Ausgangszeit ab und notiere sie für den späteren NTP-Vergleich.

**Dauer:** 75 min · **Niveau:** leicht bis mittel · **Nodes:** 3× iosv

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
 R1 (NTP Master, Stratum 3) ──── R2 (Client, Stratum 4) ──── R3 (Client, Stratum 5)
   10.0.12.0/30                       10.0.23.0/30
```

| Gerät | Lo0 | Links |
|---|---|---|
| R1 | 1.1.1.1/32 | Gi0/0 10.0.12.1/30 |
| R2 | 2.2.2.2/32 | Gi0/0 10.0.12.2/30, Gi0/1 10.0.23.1/30 |
| R3 | 3.3.3.3/32 | Gi0/0 10.0.23.2/30 |

Routing: statisch vorgegeben (jeder Router kennt alle Loopbacks). NTP-Synchronisation dauert einige Minuten, geduldig prüfen mit `show ntp associations`.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

1. **Uhr und Zeitzone.** Setze auf R1 die Uhr mit `clock set`, dazu `clock timezone CET 1` und `clock summer-time CEST recurring last Sun Mar 2:00 last Sun Oct 3:00`.
   - **Prüfen:** `show clock detail` zeigt Datum, Uhrzeit und Zeitzone.
   - **Denkfrage:** Warum ist eine korrekte Uhrzeit für Syslog, Zertifikate und Forensik so wichtig?
2. **NTP-Master.** Mache R1 mit `ntp master 3` zur Zeitquelle mit Stratum 3.
   - **Erst vorhersagen:** Welches Stratum und welche Referenz meldet R1?
   - **Prüfen:** `show ntp status` auf R1 meldet `Clock is synchronized, stratum 3, reference is 127.127.1.1`.
   - **Denkfrage:** Wann ist `ntp master` sinnvoll, wann gefährlich? Was ist der Unterschied zwischen `ntp server` und `ntp peer`?
3. **Hierarchie aufbauen.** Warte auf R1 in `show ntp status` auf `Clock is synchronized` mit Stratum 3. Richte auf R2 `ntp server 10.0.12.1` ein. Sobald R2 selbst synchronisiert ist, richte auf R3 `ntp server 10.0.23.1` ein. In CML dauerte die Driftmessung aufeinanderfolgender Router deutlich länger als ein einzelnes Abfrageintervall. Notiere je Router Referenz, lokales Stratum und Status. Ein Stern neben der Quelle kann bereits während der Driftmessung erscheinen.
   - **Prüfen:** `show ntp associations detail` zeigt Stratum, Reach, Delay, Offset und Jitter. In der Liste trägt die gewählte Quelle ein `*`.
   - **Denkfrage:** Welches Stratum erwartest du auf R2 und R3?
4. **Authentisierung.** Setze auf allen Routern `ntp authenticate`, `ntp authentication-key 1 md5 NtpKey123` und `ntp trusted-key 1`. Die Clients bekommen `ntp server … key 1`. Teste danach einen falschen Schlüssel.
   - **Prüfen:** Halte zuerst R2s und R3s gewählte Quelle (`*` in `show ntp associations`) und den lokalen Status aus `show ntp status` fest. Ändere dann nur auf R3 den Schlüssel der Verbindung zu R2. Pinge R2 erneut und beobachte mehrere Abfragen mit `show ntp associations detail`. Auf IOSv kann auch eine abgelehnte Verbindung als `authenticated` erscheinen. Vergleiche deshalb Reach, Fehlerzähler und die NTP-Meldungen in `show logging`. Stelle denselben Schlüssel wieder her und prüfe erneut Quelle und lokalen Status.
   - **Denkfrage:** Wogegen schützt die Authentisierung?
5. **Quell-Interface.** Setze auf R2 und R3 `ntp source Loopback0`.
   - **Prüfen:** `show running-config | include ntp source` zeigt die Zeile auf R2 und R3, und `show ntp status` bleibt dort nach der Änderung `synchronized`.
   - **Denkfrage:** Warum ist eine Loopback als Absender stabiler?
6. **Syslog.** Aktiviere `logging buffered 16384 informational`, `logging source-interface Loopback0` und `logging host 10.0.23.99` (nur zur Übung, dort läuft kein Server).
   - **Prüfen:** Schalte ein Interface kurz aus und an. `show logging` zeigt die Meldungen.
   - **Denkfrage:** Wie ist eine Meldung wie `%LINK-3-UPDOWN` aufgebaut, und welches Level hat sie?
7. **SNMPv3.** Lege eine Gruppe `MON` mit Sicherheitsstufe `priv` an und einen Benutzer `monitor` mit `auth sha` und `priv aes 128`. Die View erlaubt nur `iso`.
   - **Prüfen:** `show snmp user` und `show snmp group` zeigen Benutzer und Gruppe.
   - **Denkfrage:** Was macht SNMPv3 anders als v1 und v2c?
8. **Zeitstempel.** Setze `service timestamps log datetime msec localtime show-timezone year`.
   - **Erst vorhersagen:** Was steht in einer neuen Log-Zeile, das vorher gefehlt hat?
   - **Prüfen:** Neue Log-Meldungen tragen Datum, Millisekunden und Zeitzone.
   - **Denkfrage:** Warum gibt es für Debug-Meldungen eine eigene Einstellung?
9. **PTP verstehen.** Beschreibe ohne Konfiguration die Rollen Grandmaster, Boundary Clock und Transparent Clock sowie die Nachrichten Sync, Follow_Up und Delay_Req.
   - **Prüfen:** Du kannst für Grandmaster, Boundary Clock und Transparent Clock sagen, ob sie die Zeit vorgibt, neu ausgibt oder nur die Verweilzeit einrechnet, und die vier Nachrichten in der richtigen Reihenfolge aufschreiben.
   - **Denkfrage:** Wovon hängt die Genauigkeit von PTP und NTP ab?
   - **PTP-Konfiguration lesen (Papier):** Auf dem vorgelagerten Taktgeber steht `ptp domain 24`. Der benachbarte Switch nutzt bei gleichem PTP-Profil und Transport `ptp domain 25`. Sage voraus, ob der Switch über diese Verbindung synchronisiert. Welche Einstellung vergleichst du zuerst?

10. **Auszüge interpretieren (NTP und PTP).** Die Prüfung verlangt, Zeitkonfigurationen zu *interpretieren*. Lies die drei Auszüge unten und beantworte die Fragen schriftlich, bevor du die Antworten aufklappst. PTP läuft auf IOSv nicht, deshalb stammen die PTP-Auszüge von Catalyst-Switches mit Hardware-Zeitstempeln.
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

- **Zu 1:** Nur mit gleicher Zeit lassen sich Meldungen verschiedener Geräte in die richtige Reihenfolge bringen. Zertifikate haben ein Gültigkeitsfenster. Geht die Uhr falsch, scheitern IPsec und HTTPS. Bei einem Vorfall brauchst du eine belastbare Zeitleiste.
- **Zu 2:** Sinnvoll ist `ntp master`, wenn es keine externe Zeitquelle gibt, etwa im Labor oder in einem isolierten Netz. Gefährlich wird es, wenn die Uhr falsch geht und alle anderen die falsche Zeit übernehmen. Bei `ntp server` holt sich der Router die Zeit nur. Bei `ntp peer` können sich beide gegenseitig synchronisieren.
- **Zu 3:** R2 Stratum 4, R3 Stratum 5. Jede Stufe zählt eins hoch.
- **Zu 4:** Der Client übernimmt nur Zeit von Servern, die den Schlüssel kennen. Ein Angreifer kann so keine falsche Zeit einschleusen. Neuere Verfahren nutzen SHA-basierte Schlüssel oder NTS.
- **Zu 5:** Eine Loopback ist immer up, unabhängig davon, welches physische Interface gerade funktioniert. Server und ACLs können sich auf eine feste Adresse verlassen.
- **Zu 6:** Aufbau: `%FACILITY-SEVERITY-MNEMONIC`. Bei `%LINK-3-UPDOWN` ist LINK die Quelle, 3 das Level (Error) und UPDOWN die Art der Meldung. Die Level reichen von 0 (Emergency) bis 7 (Debug).
- **Zu 7:** v1 und v2c senden die Community im Klartext. v3 hat Benutzer mit Anmeldung und Verschlüsselung (USM) und regelt per View, wer welche Daten sehen darf (VACM).
- **Zu 8:** Debug- und Log-Meldungen haben getrennte Einstellungen für Zeitstempel. Bei Debugs will man oft die Uptime oder Millisekunden sehen, unabhängig vom Log-Format.
- **Zu 9:** Die Grandmaster ist die beste Uhr im Netz, gewählt über den Best Master Clock Algorithm. Eine Boundary Clock synchronisiert sich auf einem Port und gibt die Zeit auf den anderen weiter. Eine Transparent Clock leitet nur weiter und trägt die Zeit ein, die das Paket bei ihr verbracht hat. Sync und Follow_Up liefern die Zeit der Master-Uhr, Delay_Req und Delay_Resp messen die Laufzeit. Hardware-Zeitstempel und kontrollierte Pfade können die PTP-Genauigkeit erhöhen. Profil, Implementierung und Pfadasymmetrie beeinflussen die erreichbare Genauigkeit. Im Beispiel trennen die Domain-IDs 24 und 25 die beiden Zeitsysteme, daher vergleichen wir zuerst die Domain-Konfiguration am Taktgeber und am Switch.

</details>

## Teil B – Reparieren

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **4 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** Weder R2 noch R3 synchronisieren; `show ntp associations` zeigt auf R2 `~` und Stratum 16 (R1 selbst hat keine Quelle).

**Ticket 2:** R2 erreicht R1 per Ping. Eine Assoziation ist eingerichtet, aber R2 übernimmt die Zeit nicht. Prüfe zuerst den lokalen Status des Zeitservers und werte dann auf R2 mehrere NTP-Abfragen und die zugehörigen Meldungen aus.

**Ticket 3:** R3 bleibt unsynchronisiert, `show ntp associations` zeigt Reach 0 zu 10.0.23.10.

**Ticket 4:** In `show logging` auf R2 fehlen Link-Up-Meldungen (`%LINEPROTO-5-UPDOWN`), obwohl der Link geflappt hat.

## Verifikation
```
show clock detail
show ntp status
show ntp associations detail
show logging
show snmp user
show snmp group
show running-config | include ntp|logging|snmp
```

| Befehl | Das solltest du sehen |
|---|---|
| `show ntp status` auf R2 | „Clock is synchronized, stratum 4“ |
| `show ntp status` auf R3 | „Clock is synchronized, stratum 5“ |
| `show ntp associations` | `*` vor der gewählten Quelle, `~` vor jedem konfigurierten Server |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. R2 zeigt `Clock is unsynchronized`, obwohl `ntp server` gesetzt ist. Die ersten Prüfungen?
<details><summary>Antwort</summary>

**Zuerst `show ntp associations`.** Steht Reach auf 0, kommt keine Antwort: Erreichbarkeit und ACL für UDP 123 prüfen. Kommen Antworten, aber ohne Sync, sind Authentisierung (`trusted-key`, Key-ID, Passwort) oder Stratum 16 beim Server die üblichen Ursachen.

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
