# ENCOR · Prüfmodus für Lab 01–48

[**Kurztraining mit 50 IOS-Aufträgen**](Kurztraining.md) · 24 variable Netzvorlagen, 16 Praxislabs, 170 Einfach- und 57 Mehrfachauswahlfragen. Alle fünf 120-Minuten-Prüfungen enthalten jetzt eine freie Fehlersuche auf mehreren Geräten mit automatischer Bewertung. [Windows-Start](../ENCOR-Kurztraining.cmd)

[Offline-Prüfbericht zu 378 Varianten](Pruefmodus-Offline.md) · [Einzelwertung vor und nach der Reparatur](Pruefmodus-378.csv)

**Starte unter Windows [ENCOR-Pruefmodus.cmd](../ENCOR-Pruefmodus.cmd)** im heruntergeladenen ENCOR-Ordner. Wähle eine Nummer von 01 bis 48, Enter für einen Zufallsfall oder **R** für eine Trainingsrunde. Als ersten Versuch empfehle ich 44. Wenn du bereits mehrere Labs ohne Hilfen gelöst hast, wähle R.

Du übernimmst ein Netz nach einem Wartungsfenster. Entscheide selbst, wo du anfängst, welche Beobachtung zwei plausible Ursachen trennt und woran du eine zu weit gehende Reparatur erkennst. Die geführten Übungen und die reguläre [Abnahme](Bewertung.md) bleiben separat verfügbar.

## Einrichtung

Verwende Python ab 3.10. Für die CML-Dateien brauchst du PyYAML sowie die Geräte-Images des jeweiligen Labs auf deinem Controller. Die Analysefälle laufen lokal. Alle Befehle hier gelten im Ordner `3-CCNP-ENCOR-350-401`.

```console
python -m pip install PyYAML
python Labs-Quelle/pruefmodus.py --menue
```

| Einstieg | Befehl |
|---|---|
| BGP-Auftrag mit Zeitmessung und Abnahme | `python Labs-Quelle/pruefmodus.py 26` |
| Unbekannter Einzelauftrag | `python Labs-Quelle/pruefmodus.py` |
| Trainingsrunde mit fünf Abschnitten | `python Labs-Quelle/pruefmodus.py --runde` |
| Analysefall ohne CML | `python Labs-Quelle/pruefmodus.py 41` |
| Nur eine neue Importdatei erzeugen | `python Labs-Quelle/pruefmodus.py 17 --nur-datei --ordner Uebung` |

## Dein erster Durchgang in CML

1. **Importieren.** Das Terminal zeigt den Pfad zur Datei `exam-NN-xxxxxxxx.yaml`. Importiere sie in CML als neues Lab. Starte alle Geräte. Lass das Terminal offen. Die Startkonfigurationen in der YAML würden Teile der Aufgabe vorwegnehmen.
2. **Vorbereiten.** Warte die Startkonvergenz ab. Bei 11, 16 und 19 findest du lokale Labzugänge in den CML-Notizen. In 19 gehört die SSH-Startkontrolle auf CSR1 vor die Zeitmessung. Die [Hinweise zur Erstanmeldung](19-Programmierbarkeit-EEM/README.md) helfen bei einem frischen Image.
3. **Diagnostizieren.** Drücke im Terminal Enter und lies den Betriebsauftrag in CML. Notiere vor dem Eingriff zwei Ursachen und einen konkreten Befund, der zwischen ihnen entscheidet. Ein guter Befund nennt das Gerät, den beobachteten Wert und was du bei der anderen Ursache erwarten würdest.
4. **Reparieren und prüfen.** Ändere so wenig wie möglich. Wiederhole die Messung nach jedem Eingriff. Prüfe mindestens eine Funktion, die intakt bleiben soll. Nimm vorübergehende Ausfälle zurück. Halte den Messwert und die Gegenprobe im Terminal fest. Damit endet deine Zeit.
5. **Abgeben.** Erst jetzt fragt die technische Abnahme die Ausgaben ab. Kopiere ausschließlich Daten aus dieser Labkopie. Beende jeden Block mit `DONE` auf einer eigenen Zeile. Für 01–19 und 23–36 fügst du je Befehl die Ausgabe ein. In 37 und 44–48 benötigt die Auswertung den ganzen Mitschnitt je Gerät inklusive Prompts und Befehlen. In einzelnen Labs folgen weitere Verkehrstests.
6. **Nachbesprechen.** Erkläre ohne Blick auf die Konfiguration, woran die zweite Hypothese scheiterte. Falls die Abnahme grün ist, du aber den Gegenbeweis nicht führen kannst, wiederhole das Thema mit einer neuen Variante. Stoppe das Lab in CML nach dem Durchgang.

Die Importdateien bleiben lokal liegen. Verwende denselben Ausgabeordner, damit frühere Varianten bei der nächsten Auslosung berücksichtigt werden. Der Prüfmodus meldet sich nicht am Controller an. Du importierst und stoppst die Labkopien selbst. Ohne laufende Sitzung kannst du die technische Prüfung mit `python Labs-Quelle/abnahme.py 26` für die jeweilige Nummer nachholen. Für den Einzelauftrag 18A verwende `python Labs-Quelle/abnahme.py 18 --netflow`.

## Umfang und Wertung

| Labs | Was sich pro Durchgang ändert | Zeitbudget |
|---|---|---|
| 01–19, 23–36 | Zehn Kombinationen pro Lab aus jeweils zwei oder drei Störungen. Die Anforderungen bleiben gleich. | 25 oder 30 Minuten |
| 37 und 44–48 | Acht Varianten pro Lab mit drei gleichzeitigen Störungen. Der Betriebsauftrag steht auf Deutsch und Englisch in den Notizen. | 25 Minuten, in 48 30 Minuten |
| 20–22 und 38–43 | Je ein zusätzlicher Analysefall mit vier Entscheidungen. Die Optionen werden gemischt. Der Sachverhalt bleibt beim Wiederholen gleich. | 12 Minuten |

**In einer Trainingsrunde** wechselst du zwischen drei CML-Aufträgen und zwei Analysefällen. Das Programm wählt Campus, WAN oder Betrieb und zieht für jeden Abschnitt eine passende Labnummer. Innerhalb der Runde wiederholt sich keine Nummer. Es gelten fünf einzelne Zeitbudgets. Plane zusätzlich Zeit für den Start der Geräte und die Abgabe der Ausgaben ein. Die Zusammenfassung nennt die Abschnitte, die du wiederholen solltest.

**Für die technische Wertung** müssen alle automatischen Prüfungen innerhalb des jeweiligen Auftrags erfolgreich sein. Die Zeitvorgabe gilt bis zur Abgabe der Gegenprobe. Auch nach Ablauf kannst du die technische Abnahme noch auswerten. Das Programm prüft die Zeit bei Eingaben. Freitext, Begründungen und zusätzliche Messungen bewertest du selbst. Der Prüfmodus schreibt keine Ergebnisse ins reguläre Lernprofil.

**In den Analysefällen** ist die erste gültige Antwort verbindlich. Erst am Schluss siehst du die richtigen Antworten und Begründungen. Alle vier Entscheidungen müssen rechtzeitig richtig sein. Für 38 und 39 bleiben die praktischen Übungen auf OPS ein eigener Lernschritt.

### Woran du eine belastbare Diagnose erkennst

| Thema | Gute Gegenprobe |
|---|---|
| BGP, Lab 26 | Der bevorzugte Pfad kann funktionieren, während der andere Provider als Ausweichweg ausfällt. Belege zusätzlich die Nutzbarkeit eines exklusiv über ihn angebotenen Netzes. |
| QoS, Lab 17 | Zwei Sender markieren gleich. Vergleiche für jeden Sender getrennt die Zählerdifferenzen am Ein- und Ausgang. |
| OSPF, Lab 34 | Prüfe dasselbe Präfix in Datenbank und Routingtabelle. Vergleiche mit einem erlaubten Präfix hinter derselben Grenze. |
| Tracking, Lab 35 | Protokolliere Messziel und Nutzdienst vor, während und nach dem Ausfall. Die Messung soll das Problem weiterhin erkennen, während Nutzverkehr ausweicht. |
| ACL, Lab 44 | Ein gescheiterter Ping kann ebenso an einer fehlenden Route liegen. Belege den Weg zum gesperrten Ziel und den erlaubten Kontrollverkehr. |

### Grenzen der Bewertung

- Die Abnahme verwendet die vorhandenen Regeln und deine Mitschnitte. Sie prüft ausgewählte Merkmale und Betriebszustände. Für 10, 14, 17, 18, 29, 44 und 48 fordert sie nach erfolgreicher Grundprüfung frischen Verkehr und Zählervergleiche. Eine technisch andere Lösung kann an einer verbindlichen Vorgabe oder an den Erkennungsregeln scheitern.
- Lab 18 prüft hier NetFlow im Grundaufbau. RSPAN und ERSPAN nutzen eigene Topologien. Die vollständige Abnahme mit `abnahme.py 18` umfasst weiterhin alle Teile.
- In diesem Modus bezeichnet 37 den [Verteiler](37-Verteiler/README.md). Der separate [Live-Grader](../Trainer/Lernprofil.md) nutzt für 37 das Routenfilter-Lab. Er zeigt den englischen Auftrag im Terminal an und entfernt die Beschriftungen aus der Testkopie. Dort gelten eigene Tickets und Zeitvorgaben von 20 Minuten mit `--blind` oder 15 Minuten mit `--expert`.
- Die Kombinationen lassen sich lokal gegen die Bewertung testen. Das bestätigt weder die Laufzeitfunktion auf jedem CML-Image noch eine bestimmte Prüfungsnote. Die Zeitbudgets und die Anforderung, alle Teilprüfungen zu erfüllen, sind Trainingsvorgaben.
