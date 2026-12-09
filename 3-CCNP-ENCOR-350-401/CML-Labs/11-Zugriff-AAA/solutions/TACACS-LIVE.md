# Lösung – Live-Variante AAA mit TACACS+ (`topology-tacacs.yaml`)

**Spoiler.** Erst nach eigenem Versuch lesen.

## R1

```
aaa new-model
aaa authentication login default local
!
tacacs server TAC1
 address ipv4 10.0.13.10
 key TacKey123
aaa group server tacacs+ TACGRP
 server name TAC1
ip tacacs source-interface GigabitEthernet0/1
!
aaa authentication login VTY_LIST group TACGRP local
aaa authorization exec VTY_LIST group TACGRP local
aaa accounting exec default start-stop group TACGRP
!
line vty 0 4
 login authentication VTY_LIST
 authorization exec VTY_LIST
 transport input telnet
```

## Antworten zu den Denkfragen

- **Zu 4:** Der Server liefert bei der Exec-Autorisierung das Attribut `priv-lvl=5`. R1 übernimmt es für die Sitzung, auch ohne lokales Konto. Ohne `authorization exec` bliebe jeder Benutzer auf Level 1.
- **Zu 5:** Die nächste Methode einer Liste kommt nur zum Zug, wenn die vorige **keine** Antwort gibt (ERROR, Zeitüberschreitung, Server nicht erreichbar). Eine Ablehnung (FAIL) ist eine gültige Antwort. Damit ist die Anmeldung entschieden, und `local` wird nicht mehr gefragt. Das gilt auch für `admin`, den der Server nicht kennt: Unbekannt heißt FAIL, nicht ERROR.
- **Zu 6:** Erst wenn der Server nicht antwortet, fällt R1 nach Ablauf des Timeouts auf `local` zurück. Daher die Wartezeit. `netadmin` existiert nur auf dem Server und scheitert deshalb jetzt.
- **Zu 7:** Accounting hält fest, wer sich wann von wo angemeldet hat und, mit Befehls-Accounting, was er getan hat. Ein zentraler Server sammelt das für alle Geräte an einem Ort, unabhängig davon, ob ein Gerät seinen lokalen Puffer überschreibt oder neu startet. Das braucht man für Audits und Fehlersuche nach Änderungen.

## Server

`tacacs/tacacs_server.py` ist ein kleiner TACACS+-Server nach RFC 8907 in reinem Python. Er wurde gegen die unabhängige Client-Bibliothek `tacacs_plus` geprüft: ASCII- und PAP-Anmeldung, Ablehnung, Exec-Autorisierung mit `priv-lvl` und Accounting. Benutzer und Level stehen oben in der Datei unter `BENUTZER`.
