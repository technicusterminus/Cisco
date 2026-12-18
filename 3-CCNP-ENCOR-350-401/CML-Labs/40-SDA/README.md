# 40 · Campus · SD-Access

[Campus & WAN](../../Trainer/architektur.html) · 21 interaktive Fälle zu Architektur, QoS, SD-Access und SD-WAN mit Gegenproben und Prüfungsmodus.

**12 Minuten · Befundsimulation** · [Zur Übersicht](../Pruefstrecke.md)

Client 10.8.0.7 (SGT 12) → ERP 10.9.0.8 (SGT 30), TCP/443 must pass. EID = endpoint IP, RLOC = fabric edge. ERP @ Edge-B 10.0.0.2. VN BLUE = VNI 5100.

LISP maps EID → RLOC | VXLAN carries VN | TrustSec filters SGT → SGT

### Einstieg

Importiere `topology.yaml` in CML. Öffne OPS, melde dich mit `cisco` / `cisco` an
und warte mit `cloud-init status --wait`. Starte `python3 /opt/case.py 40`.
Offline genügt aus diesem Ordner `python ../fallkonsole.py 40` mit Python 3.

Lies zuerst den Auftrag als Sollzustand. Öffne alle vier Ansichten per Nummer, auch
Baseline. Notiere jeweils Soll und Ist. Wähle dann **Abgeben** und entscheide über
Befund, kleinsten Eingriff, direkten Nachweis und unabhängige Gegenprobe.
Bei einem intakten Fall bleibt alles unverändert. Vier Punkte sind das Ziel.
Die Zeit wird separat ausgewiesen. Mit j ziehst du ohne Wiederholung bis zu vier Fälle.

### English

Import `topology.yaml`, open OPS (cisco / cisco), wait for `cloud-init status --wait`,
then run `python3 /opt/case.py 40 en`. Offline run `python ../fallkonsole.py 40 en`.
Read the expected state, inspect all four panels including Baseline, then submit.
Identify the deviation, minimal intervention, direct retest and independent control.
A healthy case requires no change. Aim for 4/4 within 12 min. Type y for a new case.

Die Konsole spielt isolierte Unterrichtsdaten ein. Sie bewertet Entscheidungen,
keine produktiven Controller oder Geräte. / Simulated evidence, no live controller.
