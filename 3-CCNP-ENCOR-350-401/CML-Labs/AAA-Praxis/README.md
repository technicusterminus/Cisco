# AAA-Praxis für SEC01 und Lab 11

**20 Minuten · neun Messaufträge · Python 3.10 oder neuer**

Das lokale Modell trennt Anmeldung, EXEC-Start und Befehlsfreigabe. Du steuerst eine dauerhaft offene R1-Konsole und einen simulierten CLIENT. Der Trainer baut keine Netzwerkverbindung auf, empfängt keine Kennwörter und führt keine IOS-Befehle aus. Alle Zähler sind Modellereignisse. Eine ausgebliebene Antwort zählt sofort einmal pro betroffener Entscheidung. Die reale Wartezeit und Wiederholungsversuche hängen vom Gerät ab.

## Einstieg

Öffne in diesem Ordner ein Terminal. Prüfe zuerst die Installation und starte dann das Modell.

```console
python --version
python -B -m unittest discover -s .
python -B aaa_praxis.py
```

Unter Windows funktioniert alternativ `py -3` anstelle von `python`. Die Tests benötigen weder Pakete noch einen CML-Controller. Verlasse den Trainer mit `quit`. Ein neuer Start setzt den Zustand zurück.

**Erste Messung.** Lies `show running-config` auf R1. Welche der globalen Listen ist auf den VTY-Leitungen wirksam? Melde dich über `client login technik` an. Prüfe `client show privilege` und dann `show aaa servers`. Vergleiche die erwartete Stufe mit der beobachteten. Lies mit `help` die Befundcodes und reiche deine Diagnose mit `diagnose CODE` ein.

## Betriebsauftrag

| Konto | Zentrale Vorgabe | Lokale Vorgabe |
| --- | --- | --- |
| technik | Stufe 15 | kein Konto |
| leser | Stufe 1 | kein Konto |
| reserve | kein Konto | Stufe 15 |
| revision | Anmeldung erlaubt, EXEC gesperrt | kein Konto |

Jede Probe verwendet einen gültigen Nachweis für das jeweilige Modellkonto. Bei erreichbarem Server führt ein dort unbekanntes Konto zur ausdrücklichen Ablehnung. Ein zusätzlicher zentraler Prüfentscheid schützt `show running-config` in der CLIENT-Sitzung. Der Zugriff über die getrennte R1-Konsole bleibt davon unabhängig.

1. Untersuche das anfängliche Rechteproblem. Für die Änderung stehen `configure terminal`, `line vty 0 4`, die IOS-Bindung der vorhandenen EXEC-Liste und `end` zur Verfügung. Lass die Rettungskonsole offen. Eine neue Bindung ändert bestehende Sitzungen nicht.
2. Schließe eine Test-Sitzung **nach der Diagnose** mit `client exit`. Prüfe die beiden regulären Konten in neuen Sitzungen.
3. Vergleiche das Reservekonto bei normalem Betrieb, während `server down` und nach `server up`. Prüfe während des Ausfalls auch ein ausschließlich zentrales Konto.
4. Unterscheide eine verweigerte EXEC-Sitzung von einer einzelnen Befehlsablehnung. Kontrolliere die Berechtigung und die Zähler unmittelbar nach dem geschützten Befehl.

`task` zeigt den aktuellen Auftrag. `score` fasst die belegten Fälle zusammen. Die Zahl in Klammern ist der Zuwachs seit Beginn der aktuellen Anmeldung. Werte LOGIN, EXEC und CMD einzeln aus. Bereits vorhandene Zählerstände belegen keine neue Serverantwort.

<details>
<summary>Starthilfe für die VTY-Bindung</summary>

Prüfe in der Konsole, ob die globale EXEC-Liste OPS heißt. Binde genau diese Liste an die virtuellen Leitungen.

```ios
configure terminal
line vty 0 4
 authorization exec OPS
end
```

</details>

## Transfer zur echten CML-Messung

Für die Gegenprobe auf virtuellen Routern nutze [Lab 11B mit separaten Ubuntu-Diensten](../11-Zugriff-AAA/AAA-Server/README.md). Prüfe dort zuerst die Erreichbarkeit und halte die R1-Konsole offen. Verwende die dort angegebenen Laborkonten ausschließlich in der isolierten Übungsumgebung. Die Modellbefehle `server down`, `client login` und `diagnose` gelten nur im Offline-Trainer.

11B startet mit gebundener EXEC-Liste. Vergleiche dort die Stufen von leser und technik sowie die Versuche mit reserve vor, während und nach dem Ausfall. Das zusätzliche Konto revision, die anfangs fehlende VTY-Bindung und die Befehlsprüfung sind eigene Szenarien des Modells. Das lokale Modell deckt weder RADIUS noch den TACACS+-Protokollablauf ab.
