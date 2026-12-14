# Fehlerliste – Lab 15 – LISP: Map-Server, Map-Resolver, xTR

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (xTR2)

- **Symptom:** SITE2 wird auf dem MSMR nie als registriert angezeigt, H1 erreicht H2 nicht.
- **So findest du es:** `show lisp site` auf dem MSMR zeigt SITE2 als nicht registriert. `debug lisp control-plane map-server-registration` meldet einen Authentisierungsfehler.
- **Ursache:** Der Authentifizierungs-Schlüssel auf xTR2 passt nicht zum Site-Key auf dem MSMR: Map-Register wird abgelehnt.
- **Fix:** Key auf xTR2 anpassen.
- **Eingebaut:**

```diff
- key LispKey123
+ key LispFalsch
```

## Ticket 2 (xTR1)

- **Symptom:** xTR1 registriert sein EID-Netz nicht beim MSMR (SITE1 `no`), Rückverkehr von H2 funktioniert nicht.
- **So findest du es:** `show lisp site` zeigt SITE1 mit „no“. `show ip lisp` auf xTR1 meldet die ETR-Funktion als deaktiviert.
- **Ursache:** `ipv4 etr` fehlt: Der Router übernimmt keine ETR-Funktion, sendet keine Map-Register und entkapselt nicht.
- **Fix:** `ipv4 etr` aktivieren.
- **Eingebaut:**

```diff
-   ipv4 etr
```

## Ticket 3 (xTR2)

- **Symptom:** Die lokale Datenbank auf xTR2 meldet NO ROUTE TO EID PREFIX.
- **So findest du es:** Vergleiche das EID-Präfix auf dem MSMR mit dem LAN von xTR2. `show running-config | section router lisp` auf xTR2 zeigt ein anderes Präfix im `database-mapping`.
- **Ursache:** xTR2 registriert ein anderes EID-Präfix (192.168.22.0/24) als im MSMR-Site erlaubt.
- **Fix:** `database-mapping` auf 192.168.2.0/24 korrigieren.
- **Eingebaut:**

```diff
- database-mapping 192.168.2.0/24 locator-set RLOC
+ database-mapping 192.168.22.0/24 locator-set RLOC
```

## Ticket 4 (xTR1)

- **Symptom:** Trotz zweier registrierter Standorte bleibt der Eintrag für 192.168.2.10/32 incomplete.
- **So findest du es:** Vergleiche die Adresse bei ITR Map-Resolver(s) in `show ip lisp` mit dem per Ping erreichten MSMR. Ein statischer Standard-Cacheneintrag allein beweist keine Auflösung.
- **Ursache:** Der explizit konfigurierte Resolver 10.0.99.9 ist falsch. Beim bloßen Weglassen des Befehls verwendete IOSv hier automatisch den Map-Server.
- **Fix:** Entferne den falschen Resolver unter eid-table und setze 10.0.99.1. Warte auf den Ablauf des unvollständigen Eintrags oder entferne ihn gezielt. Prüfe nach erneutem Verkehr 192.168.2.0/24 complete über 10.0.2.1.
- **Eingebaut:**

```diff
-   ipv4 itr map-resolver 10.0.99.1
+   ipv4 itr map-resolver 10.0.99.9
```
