# 39 · Freigabe für ein Wartungsfenster

**15 min nach dem Start · Aufbau auf Lab 19 · isoliertes CML-Netz**

Der Betrieb möchte genau eine Loopback-Beschreibung ändern. Ein Kollege hat ein XML-Fragment vorbereitet. Entscheide vor dem Schreiben, ob der Entwurf den Auftrag erfüllt. Auf der Routerkonsole wird nur der Zugang eingerichtet und der Zustand geprüft.

## Start

1. [topology.yaml](topology.yaml) importieren und beide Geräte starten. Warte auf den vollständigen IOS-XE-Start (im Test rund drei Minuten). Auf **OPS** mit `cisco` / `cisco` anmelden. `cloud-init status --wait`, anschließend `ping -c 3 192.0.2.1`. Bei Problemen auf CSR1 mit `show ip interface brief` Gi1 prüfen.
2. Auf **CSR1** mit `admin` / `Lab#2026!` anmelden, am Prompt `CSR1>` zuerst `enable`. Prüfe `show crypto key mypubkey rsa`. Nur wenn der Schlüssel fehlt, in `configure terminal` mit `crypto key generate rsa general-keys modulus 2048` erzeugen, danach `ip ssh version 2` und `end`. Prüfe `show platform software yang-management process`. Warte, bis die Dienste laufen. Ein erfolgreicher Ping allein bestätigt NETCONF noch nicht.
3. Starte auf **OPS** `python3 /opt/lab.py`. Das Programm öffnet eine SSH-Sitzung auf TCP/830 und fragt nach dem CSR1-Kennwort. Lies zuerst **hello** und **get-config**. Bei `INCOMPLETE` die Infrastruktur prüfen. Nach einem separaten Wipe von CSR1 kann sich der SSH-Schlüssel geändert haben. Prüfe die Geräteidentität vor einem erneuten Verbindungsaufbau.

## Entscheiden und ändern

YANG beschreibt die Datenstruktur. NETCONF transportiert die Änderungen als XML. Der Server muss das direkte Schreiben in running unterstützen. Im IOS-XE-Modell wählt der Schlüssel `<name>` den Loopback-Eintrag aus. `<description>` ist das zu ändernde Blatt. Der erste Teil der Anzeige zeigt pro Interface die bisherige Beschreibung und IP-Adresse.

Vergleiche den neuen Auftrag (**Ticket**) mit dem Entwurf (**proposal**). Wähle `key` bei falschem Listeneintrag, `leaf` bei falscher Beschreibung oder `clean` bei korrektem Entwurf. Gib dann die freigegebene Loopback-Nummer und den vollständigen neuen Text ein. Bei falscher Diagnose, falschem Ziel oder abweichendem Text beendet der Client die Übung vor dem Schreiben. Auch ein korrekter Entwurf muss umgesetzt werden.

Der Client baut aus deinen Eingaben ein echtes **edit-config** mit Standardoperation merge. Er bewertet Diagnose, `<ok/>`, den erneut aus running gelesenen Zielzustand samt IP und den unveränderten zweiten Eintrag. Prüfe zusätzlich auf CSR1 `show interfaces description` und `show ip interface brief`. Warum reicht `<ok/>` allein nicht? Ein neuer Start zieht einen neuen Auftrag auf Basis des aktuellen Zustands. Es wird nicht in startup-config gespeichert.

**Lesehilfe** · Die Capability `:writable-running` im Server-hello erlaubt Änderungen an running. Ein `<ok/>` bestätigt die Ausführung. Vergleiche danach beide Loopbacks mit dem Auftrag.

## English · Maintenance approval

Sign in to CSR1 with `admin` / `Lab#2026!`, use `enable` if needed. Run `show crypto key mypubkey rsa`. Only if missing, use `configure terminal`, `crypto key generate rsa general-keys modulus 2048`, `ip ssh version 2`, `end`. Wait for `show platform software yang-management process` to show running services. Check for `:writable-running` in the server hello.

Import the lab. Log into OPS with `cisco` / `cisco`, wait for cloud-init and ping 192.0.2.1. On CSR1 verify the RSA key and YANG services using step 2. Run `python3 /opt/lab.py` on OPS and enter the router password. Compare the live running configuration and the proposed edit with your ticket. Classify a wrong Loopback name as key, a wrong description as leaf or an accurate proposal as clean. Supply the approved number and description. Only when the diagnosis, key and description match the ticket, the client sends the scoped NETCONF edit and reads running again. Both IP addresses and the other description must remain unchanged. Verify from the console. Re-run for a fresh request. Aim for 900 seconds.
