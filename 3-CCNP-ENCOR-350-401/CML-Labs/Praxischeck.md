# Sieben ENCOR-Vertiefungen · Messprotokoll vom 13. Dezember 2026

Wähle den passenden Aufbau. Öffne zuerst die verlinkte Aufgabe. Die Messwerte weiter unten verraten Teile der Lösung. Die sechs neuen YAML-Dateien sind eigenständige Importe. 19B nutzt das vorhandene Lab 19 und die beiden Controller-Fälle teilen sich eine neue Topologie. Alle Tests liefen in getrennten Kopien ohne externe Netzverbindung der Lab-Knoten.

| Ziel | Aufgabe | Aufbau |
|---|---|---|
| 1.4 | [17B Shaping unter Last](17-QoS-MQC/Lasttest/README.md) | IOSv mit zwei Ubuntu-Hosts |
| 2.3.b | [16B VXLAN](16-VXLAN/VXLAN-Kompakt/README.md) | Zwei Ubuntu-VTEPs und zwei isolierte Host-Netzräume |
| 4.3 | [18B SPAN und RSPAN](18-NetFlow-SPAN/Spiegelung/README.md) · [18C ERSPAN](18-NetFlow-SPAN/ERSPAN/README.md) | IOL-L2 und Alpine bzw. CSR1000v und Alpine |
| 4.5 | [21B Catalyst Center](20-Python-REST-Drills/controller_lab/README.md) | Interaktive Fallanalyse, lokal oder API-Aufrufe zwischen Ubuntu-VMs |
| 4.6 | [19B Protokollvergleich](19-Programmierbarkeit-EEM/Protokollvergleich.md) | CSR1000v und API-CLIENT aus Lab 19 |
| 5.1.b | [11B AAA](11-Zugriff-AAA/AAA-Server/README.md) | IOL-XE, TACACS+ und FreeRADIUS |
| 6.4 | [20B SD-WAN Manager](20-Python-REST-Drills/controller_lab/README.md) | Inventar, BFD und Dienstqualität per HTTP |

Beim abschließenden Importvergleich aller 80 YAML-Dateien stimmten jeweils die Anzahl der Knoten und Verbindungen sowie die Lab-Notizen mit dem zurückgelesenen Stand überein. Gestartet wurden für diese Prüfung die sechs Zusatzaufbauten und Lab 19. Astra hat die Aufgaben unabhängig geprüft und die beiden interaktiven Controller-Fälle in Chrome einschließlich der Fehlerpfade durchlaufen.

Die Befunde dokumentieren einzelne Durchläufe und keine garantierten Durchsatzwerte. Die zusätzlichen Transferfragen, Rückbau- und Variantenaufgaben sind eigenständige Lernaufträge. Die Ziele folgen dem [ENCOR-Blueprint v1.2](https://learningcontent.cisco.com/documents/marketing/exam-topics/350-401-ENCORE-v1.2.pdf).

## Ziel 1-4

**Lab 17B** · Ping nach dem Start 3/3. TX erzeugte über zehn Sekunden UDP-Datagramme mit 1.000 Byte Nutzlast. Die Empfangsrate wurde zwischen erstem und letztem Datagramm ermittelt.

| Angebot | Ausgangspolicy | TX | RX | Nutzdaten am RX | Beobachtung |
|---|---|---:|---:|---:|---|
| 1 Mbit/s | LIMIT 2 Mbit/s | 1.250 | 1.250 | 1,001 Mbit/s | Keine Queue-Drops |
| 1 Mbit/s | SLOW 500 kbit/s | 1.250 | 665 | 0,480 Mbit/s | Queue-Drops +585, Empfang über 11,07 s |
| 4 Mbit/s | LIMIT 2 Mbit/s | 5.000 | 560 | 0,443 Mbit/s | Weitere Verluste außerhalb der ausgewiesenen Shaper-Drops |
| 4 Mbit/s | ohne Policy | 5.000 | 3.074 | 2,460 Mbit/s | Mitschnitt am Empfänger ebenfalls 3.074 |
| 4 Mbit/s | LIMIT erneut | 5.000 | 699 | 0,559 Mbit/s | Mitschnitt am Empfänger ebenfalls 699 |

Bei SLOW stiegen die gesamten Interface-Drops von 10.669 auf 11.254. Die Differenz entspricht den 585 fehlenden Datagrammen. Addieren der beiden Drop-Zähler würde den Verlust doppelt zählen. Schon ohne Policy gingen im höheren Lastfall 1.926 Datagramme verloren. Daraus lässt sich keine verlässliche maximale Shaping-Rate ableiten. LIMIT wurde wieder gebunden.

## Ziel 2-3-b

**Lab 16B** · Im Transportnetz antworteten beide VTEPs mit 2/2. Bei ungleichen VNIs erreichten die Hosts einander mit 0/3 je Richtung. Nach Korrektur auf VTEP2 gelangen je 3/3. Der Mitschnitt auf ens2 enthielt vier Pakete mit VNI 10010 und UDP-Zielport 4789 in beiden Richtungen. Die FDB enthielt dynamische MAC-Einträge mit entfernter VTEP-IP.

Der Controller hatte rund 22,8 GiB frei. Die zwei NX-OS-Leafs des ursprünglichen Aufbaus benötigen bereits 24 GiB ohne Endgeräte. Der Versuch belegt den Linux-Datenpfad. Der gleichzeitige Betrieb beider NX-OS-Leafs bleibt offen.

## Ziel 4-3

- **18B lokal** · SW1 meldete Et0/0 RX Only und Et0/2 als Ziel. TX erhielt vier Antworten. ANA1 erfasste vier Echo Requests mit Sequenzen 0 bis 3.
- **18B entfernt** · SW1 meldete Remote Source, SW2 Remote Destination für VLAN 901. Das VLAN war am Trunk aktiv. ANA2 erfasste vier Echo Requests derselben Serie, TX erhielt 4/4 Antworten. Die begrenzten Mitschnitte belegen die Kopien. Für die strengere Richtungskontrolle im Arbeitsauftrag läuft der Mitschnitt jetzt bis nach der letzten Antwort.
- **18C** · IOL-L2 wies den ERSPAN-Quellbefehl zurück. CSR1000v akzeptierte die Session auf Gi2 mit ID 10. Nach dem Anlernen erhielt TX 4/4 Antworten. CAP erfasste vier GRE-Pakete der erwarteten Länge. Im ausgewerteten Frame standen außen 198.51.100.1 → 198.51.100.2, GRE-Typ 0x88be und ID 10. Innen waren 192.0.2.2 → 192.0.2.1 und ICMP-Typ 8 erkennbar. Der Linux-Analysator empfängt die gekapselten Frames. Die Ausleitung über eine zweite IOS-XE-Zielsession wurde nicht getestet.

## Ziel 4-5

**21B** · Im Browser wurden die erste Hypothese, fehlende Befunde, falsche Entscheidung, Gegenprobe, Auswertung und Neustart geprüft. In CML lieferte die simulierte Task-Abfrage für ID 42 `isError: true`. Die DHCP-Zeiten im Datensatz betrugen 7.900 und 8.100 ms in VLAN 40 gegenüber 210 ms in VLAN 41. Diese Werte sind Lehrdaten, keine Messung eines realen Campus. Die Übung verlangt, den KI-Hinweis mit dem Zeitpunkt der Daten und dem tatsächlich gelesenen Zustand abzugleichen.

## Ziel 4-6

**19B** · Auf CSR1 wurde der RSA-Schlüssel erzeugt und SSHv2 aktiviert. RESTCONF lieferte während des Starts zweimal 502. Nach `DMI-5-SYNC_COMPLETE` folgten GET 200, PATCH 204 und GET 200 mit `ENCOR-Test`. NETCONF auf TCP 830 lieferte im RPC mit message-id 1 für GigabitEthernet2 dieselbe Description in running und bestätigte close-session. Die absichtlich fehlende Ressource ergab 404.

## Ziel 5-1-b

**11B** · Die TACACS+-Konten erreichten bei VTY-Anmeldung auf R1 die EXEC-Stufen 1 und 15. Das lokale Reservekonto wurde bei erreichbarem Server abgewiesen. Nach Umschalten auf eine unbelegte Serveradresse erreichte es auf R1 Stufe 15. Für den separaten RADIUS-Nachtest wurde neu importiert. Nach Ergänzung der FreeRADIUS-Module und des Clients zeigte R1 ein Access-Accept, ein Access-Reject und null Timeouts. Die Einzeltests belegen keine RADIUS-Befehlsautorisierung.

## Ziel 6-4

**20B** · Die lokale API und der Abruf zwischen zwei CML-VMs lieferten für das Lager zwei aktive Tunnel und für die Filiale einen ausgefallenen MPLS-Pfad bei aktivem Internetpfad. Die fehlende deviceId ergab HTTP 400. Ein gültiger Aufruf für die Filiale ergab 200. Die zwei Controller-Übungen verwenden denselben selbst erstellten Simulator mit festen Daten. Produktzugang und Management realer Geräte sind außerhalb dieses Versuchs.

[Zur Zielmatrix](ZIELE.md) · [Zur Lab-Übersicht](README.md)
