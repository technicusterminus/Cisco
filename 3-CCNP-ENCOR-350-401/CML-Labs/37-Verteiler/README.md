# ENCOR 37-Verteiler · 15 min

Importiere `topology.yaml` als neues Lab, starte alle Knoten und warte auf die Konvergenz. Öffne die Konsole und wechsle mit `enable` zu `#`. Starte jetzt die Uhr. Ein Ticket kann unbegründet sein. Notiere vor jeder Änderung Hypothese, Befund und Gegenprobe. Behalte Verkabelung, Adressen und Gerätenamen bei. Ändere nur, was du belegen kannst.

SW1 und SW2 verbinden zwei Verteiler. Prüfe zuerst auf SW1 mit `show etherchannel summary`, welche Ports wirklich gebündelt sind. (P) bedeutet gebündelt. Vergleiche beide Seiten mit `show interfaces gi0/0 switchport` und `show interfaces trunk`.

Gi0/0 und Gi0/1 gehören auf beiden Seiten statisch zu Po1 (kein LACP oder PAgP). Alle drei Schnittstellen tragen ausschließlich VLAN 10 und 20 als feste dot1q-Trunks ohne DTP. VLAN 30 bleibt lokal. Beide VLAN-Interfaces von SW1 (10.37.10.1 und 10.37.20.1) erreichen jeweils die .2 auf SW2. Ein Ping allein sagt nichts über den zweiten Link oder DTP aus.

**IOSvL2-Startcheck vor der Bewertung** · Prüfe `show vlan brief` und `show ip interface brief` auf beiden Seiten. Sind VLAN 10 und 20 aktiv und laut `show interfaces trunk` auf Po1 bereits forwarding, aber ein SVI bleibt down/down, aktualisiere nur dieses SVI mit `configure terminal`, `interface Vlan10` bzw. `interface Vlan20`, `shutdown`, `no shutdown`, `end`. Warte auf up/up. Das virtuelle Image kann den ersten Zustandswechsel verpassen. Sende je einen Aufwärm-Ping für ARP vor der Erfassung.

## English

Import `topology.yaml` into a new lab, start all nodes and wait for convergence. Open the console and use `enable` for privileged mode. Start your timer. There may be no fault. Record hypothesis, evidence and a countercheck before changing anything. Preserve cabling, addresses and hostnames.

Start on SW1 with `show etherchannel summary`. (P) means bundled. Compare `show interfaces gi0/0 switchport` and `show interfaces trunk` on both sides. Require a static Po1 with Gi0/0 and Gi0/1, fixed dot1q trunks carrying only VLANs 10 and 20, DTP disabled throughout. Keep VLAN 30 local. Verify that both SW1 SVIs (10.37.10.1 and 10.37.20.1) reach their .2 peers on SW2. A ping cannot prove redundancy or DTP state.

**IOSvL2 preflight** · Check `show vlan brief` and `show ip interface brief` on both sides. If VLANs are active and forwarding on Po1 but an SVI stays down/down, enter `configure terminal`, select the affected `interface Vlan10` or `interface Vlan20`, issue `shutdown`, `no shutdown` and `end`. Wait for up/up. Warm up ARP with one ping per destination before grading.

## Automatische Auswertung · Automatic grading

Im Lab-Ordner mit Python 3.10+ ausführen. Nach Änderungen abwarten, bis Routing und Messungen stabil sind. Wiederhole die Pingprobe nach der ersten ARP-Auflösung. Run from this lab directory. Allow convergence and repeat pings after initial ARP resolution.

```text
python ../../Labs-Quelle/mixed_cases.py 37 grade
```

Kopiere je Gerät den angezeigten Befehlsblock in die CML-Konsole. Füge den vollständigen Mitschnitt samt Befehlen und Prompts in das Programm ein. Schließe jedes Gerät mit einer eigenen Zeile `DONE` ab. Nur vollständige Punktzahl besteht. Bei fehlenden Messwerten die Erfassung wiederholen.

For each node, run the displayed commands in CML. Paste the complete console transcript including commands and prompts into the grader and enter `DONE` on a new line. Repeat incomplete captures. All checks must pass.

Neue Runde mit PyYAML (`python -m pip install pyyaml`). Importiere die erzeugte Datei in ein frisches Lab. Aus vier Störungen entstehen 16 Ausgangslagen einschließlich eines intakten Kontrollfalls. Prüfe nach jedem Eingriff erneut den Hinweg, den Rückweg und die Gegenprobe. Ein Fehler kann den nächsten verdecken.

New round with 16 possible starting states including a healthy control. Import the generated file separately. Recheck both directions after each change. One fault can hide another.

```text
python ../../Labs-Quelle/mixed_cases.py 37 new
```
