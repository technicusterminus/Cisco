# Fehlerliste – Lab 11 – Gerätezugriff und AAA

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** Der TACACS+-Server ist im Lab nicht erreichbar, und damit ist für die VTY keine Anmeldung vorgesehen. **Soll:** Fällt der Server aus, gelten die lokalen Konten.
- **So findest du es:** `show running-config | include aaa authentication` zeigt die Methodenliste nur mit `group`, ohne `local` am Ende. `debug aaa authentication` meldet beim Anmelden einen Timeout ohne weitere Methode.
- **Ursache:** Die Methodenliste hat kein Fallback `local`: bei Server-Timeout gibt es keine weitere Methode.
- **Fix:** `local` als letzte Methode ergänzen (Aussperr-Schutz).
- **Eingebaut:**

```diff
- aaa authentication login VTY_LIST group TACGRP local
+ aaa authentication login VTY_LIST group TACGRP
```

## Ticket 2 (R1)

- **Symptom:** `admin` landet nach der Anmeldung in `R1>`. **Soll:** `admin` hat ohne `enable` Level 15.
- **So findest du es:** `show privilege` nach dem Login zeigt Level 1. In der Konfiguration fehlt `aaa authorization exec`, oder die Line verweist nicht darauf.
- **Ursache:** Ohne Exec-Autorisierung gilt das Default-Privileg der Line (1), das Privileg des Benutzers wird nicht übernommen.
- **Fix:** `aaa authorization exec VTY_LIST group TACGRP local` setzen und auf der Line mit `authorization exec VTY_LIST` verknüpfen.
- **Eingebaut:**

```diff
- aaa authorization exec VTY_LIST group TACGRP local
```

## Ticket 3 (R1)

- **Symptom:** Die VTY-Anmeldung folgt nicht der Regel aus Ticket 1. **Soll:** Eine neue Sitzung von R2 aus wird nach dieser Regel geprüft.
- **So findest du es:** Das Log meldet „no method list“. Vergleiche den Namen unter `line vty` mit `show running-config | include aaa authentication login`: Bindestrich gegen Unterstrich.
- **Ursache:** Die Line referenziert eine nicht existierende Methodenliste (`VTY-LIST` statt `VTY_LIST`).
- **Fix:** Namen der Methodenliste angleichen.
- **Eingebaut:**

```diff
- login authentication VTY_LIST
+ login authentication VTY-LIST
```

## Ticket 4 (R1)

- **Symptom:** Audit-Befund: Untätige VTY-Sitzungen laufen nie ab. **Soll:** Nach fünf Minuten Leerlauf endet die Sitzung, die Konsole bleibt unverändert.
- **So findest du es:** `show running-config | section line vty` zeigt `exec-timeout 0 0`.
- **Ursache:** `exec-timeout 0 0` deaktiviert das Idle-Timeout der vty-Lines.
- **Fix:** `exec-timeout 5 0` setzen (je nach Policy).
- **Eingebaut:**

```diff
-  transport input telnet
-  exec-timeout 5 0
- line con 0
+  transport input telnet
+  exec-timeout 0 0
+ line con 0
```

## Ticket 5 (R1)

- **Symptom:** `helpdesk` (Privilege 5) meldet sich an, aber `show ip interface brief` liefert `% Invalid input detected`. `ping` funktioniert.
- **So findest du es:** `show running-config | include privilege exec` zeigt nur die Zeile für `ping`. Auf Level 5 sieht `helpdesk` mit `?` keinen `show`-Befehl.
- **Ursache:** Der Befehl `show ip interface brief` ist nicht auf Privilege-Level 5 gesenkt. Standardmäßig liegt `show` auf Level 15 oder 1 nur mit eingeschränkten Unterbefehlen, also fehlt dem Benutzer der Befehl.
- **Fix:** `privilege exec level 5 show ip interface brief` im globalen Konfigurationsmodus ergänzen.
- **Eingebaut:**

```diff
-privilege exec level 5 show ip interface brief
```
