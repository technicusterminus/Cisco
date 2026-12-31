# ENCOR 45-Partnernetz · 15 min

Importiere `topology.yaml` als neues Lab, starte alle Knoten und warte auf die Konvergenz. Öffne die Konsole und wechsle mit `enable` zu `#`. Starte jetzt die Uhr. Ein Ticket kann unbegründet sein. Notiere vor jeder Änderung Hypothese, Befund und Gegenprobe. Behalte Verkabelung, Adressen und Gerätenamen bei. Ändere nur, was du belegen kannst.

Beginne auf R1 mit `show ip bgp summary`. R1/2/3 verwenden AS 65001/2/3 über direkte eBGP-Nachbarn. R3 kündigt 10.3.3.3 und 10.3.3.33 als /32 an R2 an. R2 exportiert mit EXPORT ausschließlich .3 an R1. R1 kündigt 10.1.1.1/32 an. Prüfe Hin- und Rückweg ab Lo1. Vermeide statische Routen.

Warte nach dem Start aller Router mindestens 90 Sekunden. Prüfe vor der Messung auch den Rückweg. Sende einen Aufwärm-Ping je Ziel. Ein Timeout allein belegt keine Filterwirkung.

## English

Import `topology.yaml` into a new lab, start all nodes and wait for convergence. Open the console and use `enable` for privileged mode. Start your timer. There may be no fault. Record hypothesis, evidence and a countercheck before changing anything. Preserve cabling, addresses and hostnames.

Start with `show ip bgp summary` on R1. R1/2/3 use AS 65001/2/3 over direct eBGP sessions. R3 advertises 10.3.3.3 and 10.3.3.33 as /32s to R2. R2 uses EXPORT to advertise only .3 to R1. R1 advertises 10.1.1.1/32. Verify both directions from Lo1. No static routes.

Allow at least 90 seconds after all routers boot. Check the return path and warm up ARP or ND before grading. A timeout alone cannot prove filtering.

## Automatische Auswertung · Automatic grading

Im Lab-Ordner mit Python 3.10+ ausführen. Nach Änderungen abwarten, bis Routing und Messungen stabil sind. Wiederhole die Pingprobe nach der ersten ARP-Auflösung. Run from this lab directory. Allow convergence and repeat pings after initial ARP resolution.

```text
python ../../Labs-Quelle/mixed_cases.py 45 grade
```

Kopiere je Gerät den angezeigten Befehlsblock in die CML-Konsole. Füge den vollständigen Mitschnitt samt Befehlen und Prompts in das Programm ein. Schließe jedes Gerät mit einer eigenen Zeile `DONE` ab. Nur vollständige Punktzahl besteht. Bei fehlenden Messwerten die Erfassung wiederholen.

For each node, run the displayed commands in CML. Paste the complete console transcript including commands and prompts into the grader and enter `DONE` on a new line. Repeat incomplete captures. All checks must pass.

Neue Runde mit PyYAML (`python -m pip install pyyaml`). Importiere die erzeugte Datei in ein frisches Lab. Aus vier Störungen entstehen 16 Ausgangslagen einschließlich eines intakten Kontrollfalls. Prüfe nach jedem Eingriff erneut den Hinweg, den Rückweg und die Gegenprobe. Ein Fehler kann den nächsten verdecken.

New round with 16 possible starting states including a healthy control. Import the generated file separately. Recheck both directions after each change. One fault can hide another.

```text
python ../../Labs-Quelle/mixed_cases.py 45 new
```
