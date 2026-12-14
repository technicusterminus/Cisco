# Fehlerliste – Lab 08 – NTP, Syslog und SNMPv3

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** Die gesamte Zeitkette bleibt unsynchronisiert. Auf R1 steht nach dem Start Stratum 16 ohne Referenz. Welche lokale Voraussetzung fehlt?
- **So findest du es:** `show ntp status` auf R1 meldet „Clock is unsynchronized, stratum 16, no reference clock“. R1 versorgt R2, R2 wiederum R3.
- **Ursache:** R1 hat keine Zeitquelle und ist unsynchronisiert, der `ntp master`-Befehl fehlt.
- **Fix:** `ntp master 3` auf R1 setzen. Während FREQ die Konfiguration stehen lassen. Mit `show ntp status` lokal synchron und Stratum 3 nachweisen.
- **Eingebaut:**

```diff
- ntp master 3
```

## Ticket 2 (R2)

- **Symptom:** R2 erreicht R1, synchronisiert aber trotz eingerichtetem Server nicht.
- **So findest du es:** Prüfe zuerst auf R1 den lokalen Synchronstatus. Vergleiche auf R2 die für den Server verwendete Schlüssel-ID mit den vertrauenswürdigen IDs. Lies `show ntp associations detail` und `show ntp status` zusammen. Die Texte für abgelehnte Pakete sind imageabhängig.
- **Ursache:** Key 1 ist definiert, aber nicht als `trusted-key` freigegeben: Pakete mit dieser Key-ID werden nicht akzeptiert.
- **Fix:** `ntp trusted-key 1` auf R2 ergänzen. Belasse Serveradresse und Schlüsselmaterial unverändert. Prüfe nach Synchronisation von R1 die Assoziation zu 10.0.12.1 und anschließend den lokalen Status auf Stratum 4.
- **Eingebaut:**

```diff
- ntp trusted-key 1
```

## Ticket 3 (R3)

- **Symptom:** R3 fragt 10.0.23.10 ab und zeigt Reach 0. R2 ist bereits synchron. Seine Adresse am gemeinsamen Link 10.0.23.0/30 lautet 10.0.23.1.
- **So findest du es:** `show ntp associations` auf R3 zeigt Reach 0. Die Server-Adresse in der Konfiguration gibt es im Netz nicht.
- **Ursache:** Tippfehler in der Server-Adresse.
- **Fix:** Auf R3 `no ntp server 10.0.23.10`, dann `ntp server 10.0.23.1 key 1`. Prüfe, dass nur das richtige Ziel verbleibt. Nach Synchronisation von R2 muss R3 die Referenz 10.0.23.1 und Stratum 5 melden.
- **Eingebaut:**

```diff
- ntp server 10.0.23.1 key 1
+ ntp server 10.0.23.10 key 1
```

## Ticket 4 (R2)

- **Symptom:** In `show logging` auf R2 fehlen Link-Up-Meldungen (`%LINEPROTO-5-UPDOWN`), obwohl der Link geflappt hat.
- **So findest du es:** `show logging | include Buffer logging` zeigt auf R2 errors. Die gesuchte LINEPROTO-Meldung hat Severity 5. Trap logging betrifft den Versand an entfernte Empfänger.
- **Ursache:** Level `errors` (3) blendet Meldungen der Severity 5 (notifications) aus.
- **Fix:** `logging buffered 16384 informational` setzen. Wiederhole den Loopback88-Test. Prüfe die neue LINEPROTO-5-UPDOWN-Zeile im Puffer und entferne das Testinterface.
- **Eingebaut:**

```diff
- logging buffered 16384 informational
+ logging buffered 16384 errors
```

