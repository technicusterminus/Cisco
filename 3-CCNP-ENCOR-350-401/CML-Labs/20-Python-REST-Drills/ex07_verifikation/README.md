# Übung 07 · Ist der Change wirksam?

Ein Runner soll das Interface eines Testgeräts aktivieren. Alle Eingaben sind lokale Beispieldaten. Du brauchst Python 3 und keine Netzwerkverbindung.

1. Öffne `pruefen.py`. Sage die Ergebnisse dieser vier Aufrufe voraus. Implementiere dann beide Funktionen ohne zusätzliche Pakete.

```python
bewerte(202, {"taskId": "7"}, {"enabled": True})
bewerte(204, None, {"enabled": False})
bewerte(200, {}, {"enabled": "true"})
bewerte(403, {"error": "forbidden"}, None)
```

2. Starte im Übungsordner `python -m unittest -v`. Erkläre beim ersten Fehlschlag, welcher Wert und welcher Typ vorliegen. Prüfe insbesondere False, 0 und den fehlenden Schlüssel getrennt.
3. Erstelle mit `payload(False)` den JSON-Body. Erläutere, weshalb der Python-Ausdruck `str({"enabled": False})` kein gültiges JSON liefert.
4. Übertrage auf NETCONF. Der Server bietet `:candidate` an. Ein zweites Team hat keine offenen Änderungen. Du änderst ausschließlich candidate und liest dort `enabled=true`. Welchen Datastore liest du vor und nach dem Commit, um die aktive Konfiguration zu belegen? Welcher zusätzliche Test belegt den tatsächlichen Linkzustand?
5. Ergänze selbst einen Test für eine noch laufende Aufgabe, während der Zielwert schon stimmt. Weshalb ist das Ergebnis wichtig?

[Referenz und Nachbesprechung](loesung.md) · [Zurück](../README.md)
