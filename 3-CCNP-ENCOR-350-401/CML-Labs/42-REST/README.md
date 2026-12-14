# 42 · Inventory · Python / REST

**12 Minuten · Befundsimulation** · [Zur Übersicht](../Pruefstrecke.md)

GET /inventory → HTTP 200 JSON. Expected stdout ['R1']. Contract: data = list of objects, up = boolean, name = string.

response → json.loads(body) → list comprehension → stdout

### Einstieg

Importiere `topology.yaml` in CML. Öffne OPS, melde dich mit `cisco` / `cisco` an
und warte mit `cloud-init status --wait`. Starte `python3 /opt/case.py 42`.
Offline genügt aus diesem Ordner `python ../fallkonsole.py 42` mit Python 3.

Lies zuerst den Auftrag als Sollzustand. Öffne alle vier Ansichten per Nummer, auch
Baseline. Notiere jeweils Soll und Ist. Wähle dann **Abgeben** und entscheide über
Befund, kleinsten Eingriff, direkten Nachweis und unabhängige Gegenprobe.
Bei einem intakten Fall bleibt alles unverändert. Vier Punkte sind das Ziel.
Die Zeit wird separat ausgewiesen. Mit j ziehst du ohne Wiederholung bis zu vier Fälle.

### English

Import `topology.yaml`, open OPS (cisco / cisco), wait for `cloud-init status --wait`,
then run `python3 /opt/case.py 42 en`. Offline run `python ../fallkonsole.py 42 en`.
Read the expected state, inspect all four panels including Baseline, then submit.
Identify the deviation, minimal intervention, direct retest and independent control.
A healthy case requires no change. Aim for 4/4 within 12 min. Type y for a new case.

Die Konsole spielt isolierte Unterrichtsdaten ein. Sie bewertet Entscheidungen,
keine produktiven Controller oder Geräte. / Simulated evidence, no live controller.
