# ENCOR 48-Betriebsuebergabe · 15 min

Importiere `topology.yaml` als neues Lab, starte alle Knoten und warte auf die Konvergenz. Öffne die Konsole und wechsle mit `enable` zu `#`. Starte jetzt die Uhr. Ein Ticket kann unbegründet sein. Notiere vor jeder Änderung Hypothese, Befund und Gegenprobe. Behalte Verkabelung, Adressen und Gerätenamen bei. Ändere nur, was du belegen kannst.

Beginne mit dem Zustand von Track 7 auf R1. Ein grünes Monitoring allein genügt nicht. R1–R2–R3 nutzen OSPF 1 Area 0 für 10.1.1.1/32, 10.3.3.3/32 und 10.3.3.33/32. IP SLA 7 prüft von Lo1 alle 10 s dauerhaft .3 per ICMP. Track 7 meldet Erreichbarkeit. R2 sperrt per ACL 101 am Eingang von R1 nur Echo von Lo1 nach .33. Mehrere Abweichungen können zusammenwirken.

Warte nach dem Start aller Router mindestens 90 Sekunden. Prüfe vor der Messung auch den Rückweg. Sende einen Aufwärm-Ping je Ziel. Ein Timeout allein belegt keine Filterwirkung.

Nach erfolgreicher Grundprüfung fordert das Programm frische Pings von R1 und die ACL-Zähler von R2 an. Nur beim gesperrten Ziel darf der Deny-Zähler steigen.

## English

Import `topology.yaml` into a new lab, start all nodes and wait for convergence. Open the console and use `enable` for privileged mode. Start your timer. There may be no fault. Record hypothesis, evidence and a countercheck before changing anything. Preserve cabling, addresses and hostnames.

Start with track 7 on R1. Healthy monitoring alone is insufficient. R1–R2–R3 run OSPF 1 area 0 for 10.1.1.1/32, 10.3.3.3/32 and 10.3.3.33/32. IP SLA 7 continuously probes .3 via ICMP from Lo1 every 10 seconds. Track 7 monitors reachability. R2 uses inbound ACL 101 facing R1 to block only Lo1 echo requests to .33. Multiple deviations may interact.

Allow at least 90 seconds after all routers boot. Check the return path and warm up ARP or ND before grading. A timeout alone cannot prove filtering.

After the initial checks, follow the prompts for fresh R1 pings and R2 ACL counters. Only the blocked destination should increment the deny counter.

## Automatische Auswertung · Automatic grading

Im Lab-Ordner mit Python 3.10+ ausführen. Nach Änderungen abwarten, bis Routing und Messungen stabil sind. Wiederhole die Pingprobe nach der ersten ARP-Auflösung. Run from this lab directory. Allow convergence and repeat pings after initial ARP resolution.

```text
python ../../Labs-Quelle/mixed_cases.py 48 grade
```

Kopiere je Gerät den angezeigten Befehlsblock in die CML-Konsole. Füge den vollständigen Mitschnitt samt Befehlen und Prompts in das Programm ein. Schließe jedes Gerät mit einer eigenen Zeile `DONE` ab. Nur vollständige Punktzahl besteht. Bei fehlenden Messwerten die Erfassung wiederholen.

For each node, run the displayed commands in CML. Paste the complete console transcript including commands and prompts into the grader and enter `DONE` on a new line. Repeat incomplete captures. All checks must pass.

Neue Runde mit PyYAML (`python -m pip install pyyaml`). Importiere die erzeugte Datei in ein frisches Lab. Aus vier Störungen entstehen 16 Ausgangslagen einschließlich eines intakten Kontrollfalls. Prüfe nach jedem Eingriff erneut den Hinweg, den Rückweg und die Gegenprobe. Ein Fehler kann den nächsten verdecken.

New round with 16 possible starting states including a healthy control. Import the generated file separately. Recheck both directions after each change. One fault can hide another.

```text
python ../../Labs-Quelle/mixed_cases.py 48 new
```
