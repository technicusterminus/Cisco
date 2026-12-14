# Abnahme 37–48 vom 14. Dezember 2026

Die zwölf Topologien wurden in isolierten CML-Kopien gestartet. Die folgenden Ergebnisse gelten für ausgewählte Durchläufe. Die Zeitangaben der Aufgaben sind Lernziele.

| Lab | Live beobachtet |
|---|---|
| 37 | 10/10 nach Reparatur. Beide Mitglieder gebündelt, DTP aus, VLAN 10 und 20 mit je 5/5 Antworten. Ein IOSvL2-SVI blieb trotz aktivem VLAN und Forwarding down. Nach erneutem Aktivieren der betroffenen SVIs und ARP-Aufwärmung war der Test erfolgreich. Der Startcheck steht im Lab. |
| 38 | GET lieferte den vollständigen Gerätenamen, WALK acht Zeilen. Das alte Profil erzeugte einen wrongDigest-REPORT. Kontrollabfrage und Durchlauf mit fehlender Instanz bestanden nach Korrektur. Die angepasste Prüfung des Gerätenamens lief direkt auf OPS. |
| 39 | NETCONF über SSH, get-config, edit-config und erneutes Lesen bestanden. Die Änderung betraf genau die freigegebene Beschreibung. Die zweite Loopback-Beschreibung und beide IP-Adressen blieben erhalten. |
| 40–43 | Die Ubuntu-Konsolen in CML zeigten die Messpunkte und vergaben bei bewusst gemischten Antworten Teilpunkte. Astra erreichte offline nach der Überarbeitung jeweils 4/4. Keine echte SD-Fabric, keine externen REST-Dienste, keine Hardware-Firewall. |
| 44 | 9/9. OSPF-Routen, positiver Diensttest, gesperrter Dienst und eingehende ACL geprüft. |
| 45 | 9/9. Beide Präfixe am Transit, nur das vereinbarte Präfix am Empfänger. |
| 46 | 7/7. GRE, OSPF, Erreichbarkeit und Trennung vom Transitnetz geprüft. |
| 47 | 7/7. OSPFv3, IPv6-Erreichbarkeit und lokale IPv4-Loopbacks geprüft. |
| 48 | 12/12. Erlaubte und gesperrte Verbindung, Routing, ACL, IP SLA und Track geprüft. |

Bei 37 und 44–48 wurden die Konsolenausgaben vor und nach der Reparatur zusätzlich durch die Eingabeschnittstelle des Prüfers abgespielt. Alle sechs fehlerhaften Mitschnitte fielen durch, alle sechs reparierten bestanden. Beim ersten Start wurden fehlende VLANs und inaktive OSPF-Prozesse sichtbar. Nach Ergänzung von VTP transparent und expliziten Prozess-IDs samt Router-IDs wurden die betroffenen Labs erneut importiert.

Astra prüfte die Einstiege ohne Lösungsdateien. Die Grundlage waren eigene Offline-Durchläufe für 40–43, CML-Mitschnitte für die sechs IOS-Tickets und gekürzte Befunde für 38/39. Daraus entstanden unter anderem feste Messpunktnummern, die Abgabe nach vier Ansichten und präzisere Lesehilfen für SNMP und NETCONF.

## Lokal reproduzieren

Im ENCOR-Verzeichnis mit Python 3.10+ und PyYAML ausführen.

```text
python -m unittest discover -s Labs-Quelle -p "test_*cases.py"
python Labs-Quelle/test_fallkonsole.py
```

Die lokalen Tests prüfen unter anderem die 24 IOS-Startzustände, die Einbettung der OPS-Programme, Negativfälle und die Bewertung. Sie ersetzen keinen Gerätestart für jede Zufallsvariante. Die Punkte sind auf diese Aufgaben zugeschnitten. Sie erlauben keine Aussage über eine Bestehenswahrscheinlichkeit.
