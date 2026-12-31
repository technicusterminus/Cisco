# ENCOR · Prüfbericht zu 378 CML-Varianten

[Zur Einzelwertung aller Varianten](Pruefmodus-378.csv) · [Prüfmodus starten](Pruefmodus.md)

**Offline-Prüfung der automatischen Grundwertung.** Die Varianten wurden als CML-Dateien exportiert und erneut eingelesen. Für die Auswertung standen frühere Konsolenmitschnitte aus 39 Gerätelabs zur Verfügung. In diesem Durchgang liefen keine virtuellen Geräte. Die neun zusätzlichen Analysefälle gehören nicht zu den 378 CML-Varianten.

| Testzustand | Erwartung | Ergebnis |
|---|---|---|
| 198 Varianten mit zwei Störungen | Keine volle Wertung | 198 von 198 erkannt |
| 180 Varianten mit drei Störungen | Keine volle Wertung | 180 von 180 erkannt |
| Nur ein Teil der Störungen behoben | Keine volle Wertung | 1.476 von 1.476 abgewiesen |
| Alle eingebauten Störungen behoben | Volle Grundwertung im Modell | 378 von 378 |
| Historische Fehlerläufe A und B | Keine volle Wertung | 78 von 78 abgewiesen |

## Wie die Prüfung funktioniert

1. Zu jeder exportierten Variante vergleicht das Prüfprogramm die Startkonfiguration mit den geplanten Änderungen. Auf einem zweiten Weg bildet es genau diese Störungen in einer Kopie der archivierten laufenden Konfiguration nach. Dabei berücksichtigt es abweichende IOS-Schreibweisen, etwa benannte Abschnitte für nummerierte ACLs.
2. Die alten Betriebsanzeigen bleiben absichtlich stehen. Ein Router kann also eine scheinbar richtige Route melden, obwohl der dafür erforderliche Eintrag inzwischen fehlt. Die Grundwertung muss den Widerspruch erkennen.
3. Das Programm nimmt die Änderungen einzeln zurück. Bei zwei Störungen gibt es zwei unvollständige Reparaturzustände, bei drei Störungen sechs. Es prüft jede dieser Kombinationen, unabhängig von der Reihenfolge der Eingriffe.
4. Zum Schluss müssen alle bearbeiteten Konfigurationen wieder mit ihrem Ausgangszustand übereinstimmen. Die Wertung muss gleichzeitig vollständig sein. Der Test bricht bei unerwarteten Ergebnissen ab.

Die Nummer einer Variante in der CSV bezeichnet die Reihenfolge im Generator. Sie ist kein Hinweis auf das zufällig vergebene Kürzel einer exportierten Datei. Die Spalte **Archiv unverändert** zeigt die Bewertung des früheren Referenzmitschnitts mit den heutigen Regeln, vor jeder Modellierung. Die Spalten **Offline vorher** und **Offline nachher** zeigen die Grundwertung der jeweiligen Variante. Jeder Wert ist als erreichte Punkte geteilt durch mögliche Punkte zu lesen.

## Drei bisher zu großzügig bewertete Referenzstände

36 der 39 früheren Referenzstände bestehen die aktuelle Grundwertung unverändert. In drei Labs waren physische Trunk-Ports ausdrücklich abgeschaltet. Die früheren Messungen deckten die neuen Kontrollen noch nicht ab. Deshalb wurden bei **30 der 378 Varianten** vor dem Einspielen der Störungen die betreffenden Ports im Modell aktiviert und fehlende Ausgaben durch fest definierte Testdaten ergänzt. Die privaten Originale blieben unverändert.

| Lab | Altes Archiv mit heutigen Regeln | Modellierte Startkontrolle | Zusätzliche Testdaten je Variante |
|---|---:|---|---|
| 05 | 5/7 | R1 Gi0/0 aktiviert | Drei Pings von H1, H2 und H3 zum jeweiligen Gateway |
| 13 | 4/8 | R1 und R2 Gi0/2 aktiviert | Zwei Pings zur entfernten 192.168.2.1, getrennt nach RED und BLUE |
| 23 | 8/10 | R2 Gi0/0 aktiviert | R1-Konfiguration, HSRP-Rollen auf beiden Routern und zwei Gateway-Pings |

Für die übrigen 348 Varianten wurden die archivierten Betriebsanzeigen ohne ergänzte Testausgaben verwendet. Auch dort sind die eingebauten Störungen und ihre Reparatur modelliert. Die beiden historischen Fehlerläufe pro Lab werden zusätzlich mit den gleichen Startkontrollen geprüft. Ein fehlender neuer Nachweis kann so nicht allein den Misserfolg erklären.

## Welche Scheinlösungen jetzt auffallen

- **Trunks und Gateways** · Ein administrativ abgeschalteter Port verhindert die volle Wertung. In 13 reichen lokal erreichbare Nachbarn nicht aus. In 23 muss die ACL auch am aktiven Gateway greifen und beide HSRP-Gruppen müssen die vorgesehenen Rollen zeigen.
- **Lab 37 und 44–48** · Die Bewertung erkennt unter anderem ein suspendiertes VLAN, gestoppte Routingprozesse oder BGP-Nachbarn, fehlende statische Hostrouten trotz alter Routingtabelle, ungewollte IPv4-Erreichbarkeit und Angaben zur falschen SLA-Instanz. Eine gleichwertige Tunnelquelle als Adresse oder eine vollständig angegebene Hostroute mit Schnittstelle und Next Hop sind zulässig.
- **Verkehrsprüfung** · Für 10, 14, 17, 18, 29, 44 und 48 prüfen separate Tests mit festgelegten Ausgaben unter anderem unveränderte Zähler, den falschen Peer, uneindeutige Flow-Datensätze und falsch zugeordnete QoS-Klassen. Für keinen der sieben Fälle lag ein kompletter historischer Satz mit Zählern unmittelbar vor und nach dem angeforderten Ping vor. Die CSV enthält ausschließlich die Grundwertung. Bei einer regulären Abgabe bleibt die zusätzliche Verkehrsprüfung verpflichtend.

## Wiederholen

Im Ordner `3-CCNP-ENCOR-350-401` lassen sich die öffentlichen Tests mit Python und PyYAML ausführen.

```console
python -m unittest discover -s Labs-Quelle -p "test_*.py"
```

Der vollständige Vergleich mit historischen Ausgaben benötigt zusätzlich ein lokales Archiv. Jede Datei ist ein JSON-Objekt mit Gerätenamen als Schlüsseln, darunter je Befehl die zugehörige Textausgabe. Die Dateien heißen beispielsweise `5ok.txt`, `5A.txt` und `5B.txt`. Der Bericht wird nur in eine neue Datei geschrieben.

```console
python Labs-Quelle/replay_exam.py PFAD_ZUM_ARCHIV --lab 5
python Labs-Quelle/replay_exam.py PFAD_ZUM_ARCHIV --csv neuer-bericht.csv
```

**Weiterhin offen** bleiben das Startverhalten der Images, echte Protokollkonvergenz, die Wirkung der Änderungen im laufenden Netz und die Messung mit frischem Verkehr. Die Offline-Prüfung kann diese Aussagen nicht liefern.
