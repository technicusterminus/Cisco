# Prüfbericht zum deutschen ENCOR-Deck 5.4

Das [geprüfte Deck](ENCOR_v1.2_Kompendium_5.4_DE.apkg) enthält weiterhin 1.845 Notizen und 1.845 Karten zu 47 Lernzielen. Bei 349 Notizen wurden Fragen, Antworten oder Hinweise korrigiert. Darunter sind 70 Karten mit zugehörigen Textquellen. Eine zuvor doppelte IKEv2-Frage unterscheidet sich jetzt durch die ausdrücklich verlangte Kurzansicht.

| Domäne | Karten einschließlich Befehlen | Geänderte Notizen |
|---|---:|---:|
| Architektur | 235 | 62 |
| Virtualisierung | 182 | 40 |
| Infrastruktur | 653 | 137 |
| Network Assurance | 218 | 35 |
| Security | 334 | 49 |
| Automation und KI | 223 | 26 |
| **Gesamt** | **1.845** | **349** |

## Umfang der Prüfung

Die Einzelprüfung umfasste bei allen 1.845 Karten den vollständigen Wortlaut von Frage, Antwort und vorhandenem Hinweis. Die Lektüre erfolgte in Blöcken, teils getrennt nach Kernantwort und Erläuterung. Geprüft wurden insbesondere die fachliche Aussage, die Eindeutigkeit der Aufgabe, die Übereinstimmung von Beispielen und Lösungen sowie die Voraussetzungen für Befehle. Versionsabhängige Aussagen wurden gezielt überprüft. Eine vollständige Prüfung aller Plattform- und Releasekombinationen fand nicht statt.

## Beispiele für fachliche Korrekturen

| Kartenkennung | Was sich für das Lernen ändert |
|---|---|
| E12-2.2.b-001 | GRE over IPsec ist eine Möglichkeit für verschlüsselte Multicast-Hellos. Auch eine multicastfähige IPsec-VTI kommt infrage. |
| E12-3.2.b-005 | Ab IOS XE 17.13.1a greift eine Änderung der OSPF-Router-ID sofort. Ein Prozessneustart unterbricht Nachbarschaften. |
| E12-3.2.a-058 | Bei EIGRP ist `receive-only` eine eigenständige Alternative zu den übrigen Stub-Optionen. |
| E12-3.2.d-007 | Bei `set ip default next-hop` entscheidet, ob eine explizite Zielroute vorliegt. Eine reine Default-Route genügt dafür nicht. |
| E12-4.1-055 | Auch lokale Filter können eine Lücke in den Syslog-Sequenznummern verursachen. |
| E12-4.2-029 | Die Exporter-Statistik kann bei UDP den erfolgreichen Empfang am Collector nicht bestätigen. |
| E12-4.4-020 | Eine Ersatzroute über Null0 verhindert, dass eine WAN1-Messung beim Wegfall der Host-Route über die WAN2-Default-Route erfolgreich bleibt. |
| E12-4.6-037 | Das NETCONF-Hello über SSH behält auch bei Version 1.1 das bisherige Trennzeichen. Chunked Framing folgt erst nach der Aushandlung. |
| E12-5.1.b-009 | Der klassische TACACS+-Header ist sichtbar. Die Verschleierung des Datenbereichs ersetzt keinen sicheren Transport. |
| E12-5.4.d-014 | Bei MACsec erzeugt und verteilt der MKA Key Server den SAK. |
| E12-6.4-027 | Das Skript für das Template-Deployment wählt die Statusabfrage passend zur zurückgegebenen Auftragskennung. |
| E12-6.6-032 | Das EEM-Applet unterdrückt den passenden CLI-Befehl mit `sync no skip yes`. Bei synchroner Ausführung entscheidet der Exit-Status. |

## Technische Abnahme

- Das geschriebene Archiv wurde erneut geöffnet. ZIP-Prüfsummen und SQLite-Integrität waren fehlerfrei. Die Karten-, Lernverlaufs- und Löschdaten sowie alle Notiz- und Karten-IDs, GUIDs, Tags und Deckzuordnungen stimmen mit dem Ausgangsbestand überein.
- Für alle Notizen wurden die acht Felder, Pflichtinhalte, Lernziel-, Typ- und Schwierigkeitszuordnung, HTML-Verschachtelung, Sortierfeld und Anki-Prüfsumme kontrolliert. Es gibt keine identischen Fragefelder oder doppelten fachlichen Kennungen mehr.
- Alle 414 Textquellenkarten wurden mit den mitgelieferten Parsern geprüft. Frage, Antwort, Hinweis und Quellenfeld stimmen jeweils mit dem Paket überein. Für die übrigen 1.431 Notizen bildet das Paket selbst den Bestand.
- Die vier Bildverweise passen zu den beiden unveränderten Topologiegrafiken. Die zugehörigen STP- und OSPF-Aufgaben wurden mit den Grafiken abgeglichen. Die 2.486 Linkvorkommen wurden auf HTTPS und vorhandenen Hostnamen geprüft. Die Erreichbarkeit aller Ziele wurde nicht getestet.
- Alle 30 Python-Aufgaben mit der Frage „Was gibt dieser Code aus?“ wurden lokal ausgeführt. Sämtliche Ausgaben stimmen überein. Zusätzlich bestanden 17 JSON-Beispiele und zwei XML-Blöcke die Syntaxprüfung.

Ein Import in eine laufende Anki-Installation und Tests auf Netzwerkgeräten wurden nicht durchgeführt. Die Prüfung der Lernstände bezieht sich auf den Datenvergleich im Paket.

SHA-256 des geprüften Pakets: `88e462263b6bc5d9945afa94c08364a38cd3599490c6b57a393a157236a74e5f`

## Prüfliste nach Kartenkennung

Die Tabelle ergänzt den jeweiligen Präfix um die Endnummern der gelesenen und der geänderten Karten. Lücken in den Nummern sind bereits im Ausgangsbestand vorhanden.

| Präfix | Gelesene Endnummern | Anzahl | Geänderte Endnummern |
|---|---|---:|---|
| E12-1.1.a- | 001–007, 009–010, 012–014, 016–033 | 30 | 001–004, 006–007, 009–010, 012, 016, 023, 027–028 |
| E12-1.1.b- | 002–032 | 31 | 002–004, 006–008, 011, 017–018, 022, 028, 030–031 |
| E12-1.2.a- | 001–038 | 38 | 005, 020, 030, 032, 034 |
| E12-1.2.b- | 001–002, 005–024 | 22 | 002, 006, 013–014, 018–021 |
| E12-1.3.a- | 001–031 | 31 | 006, 011, 020, 027 |
| E12-1.3.b- | 001–019 | 19 | 007 |
| E12-1.4- | 001–024, 026–065 | 64 | 007, 009–010, 013, 018–019, 024, 027–030, 039, 042, 049, 052, 058, 060, 062 |
| E12-2.1.a- | 001–003, 006–012 | 10 | 001, 009 |
| E12-2.1.b- | 001–004, 007–012 | 10 | — |
| E12-2.1.c- | 001–006, 008–017 | 16 | 002, 010, 013, 017 |
| E12-2.2.a- | 001–034 | 34 | 014, 021, 024, 030 |
| E12-2.2.b- | 001–027, 029–073 | 72 | 001–002, 008, 010, 012–014, 019, 021–022, 024, 030, 032, 037, 043, 045, 052–054, 056–057, 066–067 |
| E12-2.3.a- | 001–023 | 23 | 016, 023 |
| E12-2.3.b- | 001–017 | 17 | 001, 003, 008–009, 012 |
| E12-3.1.a- | 001–058 | 58 | 001, 003, 013, 016, 019, 024–025, 043, 049, 055 |
| E12-3.1.b- | 001–019, 021, 023–047 | 45 | 001–002, 010–011, 019, 028, 030, 032, 047 |
| E12-3.1.c- | 001–089 | 89 | 001, 004–005, 007, 010, 016, 021, 023–024, 033, 054, 062, 071, 078 |
| E12-3.2.a- | 001–061 | 61 | 004, 008–009, 012–013, 020–021, 031, 038, 042–044, 046, 057–058 |
| E12-3.2.b- | 001–115 | 115 | 005, 008–011, 015, 017, 025, 035, 041, 068, 070, 073–074, 080–081, 084, 087–088, 092, 094, 096, 099, 101, 104, 109 |
| E12-3.2.c- | 001–085 | 85 | 002, 006–008, 011, 017–018, 022–023, 027, 030, 032, 036, 043, 045–046, 052, 056, 058–059, 062, 072–073, 076, 078, 082 |
| E12-3.2.d- | 001–022 | 22 | 006–008, 018 |
| E12-3.3.a- | 001–040 | 40 | 008, 012, 020, 024, 027–028, 032 |
| E12-3.3.b- | 001–039 | 39 | 014, 023, 025–026, 029–030, 038 |
| E12-3.3.c- | 001–041 | 41 | 002–003, 010, 016, 023–025, 035, 039 |
| E12-3.3.d- | 001–058 | 58 | 003–004, 006, 012, 021, 025, 039, 041, 046, 058 |
| E12-4.1- | 001–019, 021–062 | 61 | 002, 004, 008, 016, 024, 027, 029, 033–034, 037–038, 041–042, 045, 047, 055 |
| E12-4.2- | 001–030 | 30 | 003, 009, 013, 029 |
| E12-4.3- | 001–029 | 29 | 015 |
| E12-4.4- | 001–030 | 30 | 009, 011, 015, 017, 020 |
| E12-4.5- | 001–008, 011, 013–015, 017–026 | 22 | 007, 022 |
| E12-4.6- | 001–046 | 46 | 002, 013–014, 027, 037, 040, 046 |
| E12-5.1.a- | 001–036 | 36 | 002, 007, 020, 035 |
| E12-5.1.b- | 001–053 | 53 | 004, 006, 009, 029, 042–043, 052 |
| E12-5.2.a- | 001–061 | 61 | 038, 046, 051–052, 059 |
| E12-5.2.b- | 001–027 | 27 | 002, 006, 010, 012, 018, 021, 023, 025, 027 |
| E12-5.3- | 001–003, 006–029 | 27 | 003, 008, 017, 020–021, 023, 025 |
| E12-5.4.a- | 001–029 | 29 | 004, 020, 024 |
| E12-5.4.b- | 001–003, 006–037 | 35 | 009, 013, 020–021, 026 |
| E12-5.4.c- | 001–003, 006–032 | 30 | 003, 017–018, 021 |
| E12-5.4.d- | 001–036 | 36 | 002–003, 005–006, 014 |
| E12-6.1- | 001–028, 030–053 | 52 | 009, 021 |
| E12-6.2- | 001–005, 007–027 | 26 | 008, 025 |
| E12-6.3- | 001–027 | 27 | 011, 016, 020 |
| E12-6.4- | 002–011, 013–029 | 27 | 022, 027 |
| E12-6.5- | 001–029 | 29 | 006–007, 009, 014, 019–021, 024–027 |
| E12-6.6- | 001–037 | 37 | 019, 029, 032 |
| E12-6.7- | 001, 003–007, 009–027 | 25 | 021, 024, 026 |
