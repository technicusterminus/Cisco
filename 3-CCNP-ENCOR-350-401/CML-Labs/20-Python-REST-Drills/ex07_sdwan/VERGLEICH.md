# Aufgabe 7 – Catalyst Center und SD-WAN Manager im Vergleich

Fülle die Tabelle aus, nachdem deine Clients aus Aufgabe 3 und Aufgabe 7 ihre Tests bestehen. Schreibe in jede Zelle, was du in deinem eigenen Code gesehen hast, nicht was du vermutest. Die Musterlösung liegt in `../solutions/ex07_vergleich.md`.

| Merkmal | Catalyst Center (Aufgabe 3) | SD-WAN Manager (Aufgabe 7) |
|---|---|---|
| Wie meldest du dich an (Methode, Pfad, Format der Zugangsdaten)? | | |
| Woran erkennst du eine erfolgreiche Anmeldung? | | |
| Was schickst du bei jedem weiteren Aufruf mit? | | |
| Was brauchst du zusätzlich für schreibende Aufrufe? | | |
| In welchem Schlüssel stehen die Nutzdaten? | | |
| Wie liest du große Listen seitenweise? | | |
| Welcher Statuscode meldet „falsche Zugangsdaten“? | | |
| Wie meldet die API eine fehlende Berechtigung? | | |

## Fragen

1. Dein Kollege prüft nach der Anmeldung am SD-WAN Manager nur `r.status_code == 200`. Was passiert bei einem Tippfehler im Kennwort, und wo fällt der Fehler erst auf?
2. Warum verlangt der SD-WAN Manager das XSRF-Token nur bei schreibenden Aufrufen, und welchen Angriff verhindert es?
3. Beide Controller liefern eine Liste von Geräten. Welche Felder nimmst du, um dasselbe Gerät in beiden Systemen eindeutig zu erkennen, und warum ist der Hostname dafür schlecht geeignet?
4. Welche Schicht der SD-WAN-Architektur beantwortet die Abfrage `device/control/connections`, und was bedeutet es, wenn dort ein Edge mit `down` erscheint, obwohl er per Ping erreichbar ist?
