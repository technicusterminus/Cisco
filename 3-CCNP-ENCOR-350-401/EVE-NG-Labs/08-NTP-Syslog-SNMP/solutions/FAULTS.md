# Fehlerliste – Lab 08 – NTP, Syslog und SNMPv3

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** Keines der Geräte hat eine gültige Zeit. Beginne bei R1. **Soll:** R1 ist synchron auf Stratum 3, ohne Änderung an den Clients.
- **So findest du es:** `show ntp status` auf R1 meldet „Clock is unsynchronized, stratum 16, no reference clock“. R1 ist aber als Server für R2 und R3 gedacht.
- **Ursache:** R1 hat keine Zeitquelle und ist unsynchronisiert, der `ntp master`-Befehl fehlt.
- **Fix:** `ntp master 3` auf R1 setzen (und eine Weile warten).
- **Eingebaut:**

```diff
- ntp master 3
```

## Ticket 2 (R2)

- **Symptom:** R1 ist synchron und von R2 aus erreichbar, R2 übernimmt die Zeit trotzdem nicht. **Soll:** R2 ist synchron auf Stratum 4.
- **So findest du es:** `show ntp associations detail` auf R2 zeigt „authenticated: no“ oder „bad authentication“. In der Konfiguration fehlt `ntp trusted-key 1`.
- **Ursache:** Key 1 ist definiert, aber nicht als `trusted-key` freigegeben: Pakete mit dieser Key-ID werden nicht akzeptiert.
- **Fix:** `ntp trusted-key 1` auf R2.
- **Eingebaut:**

```diff
- ntp trusted-key 1
```

## Ticket 3 (R3)

- **Symptom:** R2 ist synchron, R3 bleibt bei Reach 0. **Soll:** R3 ist synchron auf Stratum 5 und hat genau eine Serveradresse konfiguriert.
- **So findest du es:** `show ntp associations` auf R3 zeigt Reach 0. Die Server-Adresse in der Konfiguration gibt es im Netz nicht.
- **Ursache:** Tippfehler in der Server-Adresse.
- **Fix:** Server-Adresse auf 10.0.23.1 korrigieren.
- **Eingebaut:**

```diff
- ntp server 10.0.23.1 key 1
+ ntp server 10.0.23.10 key 1
```

## Ticket 4 (R2)

- **Symptom:** Auf R2 fehlen Zustandswechsel von Interfaces im Log-Puffer. **Soll:** Schaltest du eine Test-Loopback aus und wieder ein, steht die Meldung mit aktueller Zeit in `show logging`.
- **So findest du es:** `show logging | include Trap logging` oder `Buffer logging` auf R2 zeigt „level errors“. Link-Meldungen haben Severity 5 und werden ausgefiltert.
- **Ursache:** Level `errors` (3) blendet Meldungen der Severity 5 (notifications) aus.
- **Fix:** Level auf `informational` oder `notifications` setzen.
- **Eingebaut:**

```diff
- logging buffered 16384 informational
+ logging buffered 16384 errors
```

