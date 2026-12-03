# Lab 08 – Zeitquelle, lokale Meldungen und SNMPv3

Im Bau-Lab vom 3. Dezember 2026 erreichte jeder Router den direkt benachbarten Testpartner mit drei von drei Pings.

**Zeitkette nach der Konvergenz.** Mit aktiviertem NTP-Schlüssel zeigte R1 `Clock is synchronized, stratum 3, reference is 127.127.1.1`, R2 Stratum 4 mit Referenz 10.0.12.1 und R3 Stratum 5 mit Referenz 10.0.23.1. Jeder Router erreichte den Zustand `CTRL`. Auf R3 erschienen die gültige Quelle und das lokale Stratum 5 schon im vorhergehenden Zustand `FREQ`, während dieselbe Ausgabe noch `Clock is unsynchronized` meldete.

Die erneute Schlüsselgegenprobe nach vollständiger Synchronisation lieferte auf R3 einen erfolgreichen Ping (3/3), Reach 0 und eine neue `Invalid-NAK`-Meldung. Nach Wiederherstellung der gültigen Zuordnung nahm R3 eine Antwort mit Peer-Stratum 4 und null Assoziationsfehlern an. Bei der unabhängigen Schlusskontrolle um 21:50 UTC meldeten alle drei Router wieder `Clock is synchronized`. Auf R3 war 10.0.23.1 erneut mit Stern ausgewählt und Reach auf 3 gestiegen.

| Messpunkt | Beobachtung | Aussage |
|---|---|---|
| R1 nach Einrichtung der lokalen Zeitquelle | `*~127.127.1.1` mit Reach 377. Gleichzeitig meldete `show ntp status` zunächst `Clock is unsynchronized, stratum 3` und den Zustand `FREQ`. | Der ausgewählte Referenzpeer und der Synchronisationszustand der lokalen Uhr sind zwei getrennte Beobachtungen. |
| R3 mit einem nur dort bekannten Schlüssel | Der Ping zu R2 gelang 3/3. Nach zwei NTP-Abfragen meldete R3 jeweils `NTP Core (ERROR): Invalid-NAK error`. Die Assoziation zeigte weiterhin das Wort `authenticated`, aber Reach 0. | Die Meldung erschien beim gezielten Schlüsselwechsel. Ein Ping und das Wort `authenticated` reichen für die Abnahme nicht aus. |
| R2 mit lokalem Testinterface | `show logging` enthielt `%LINEPROTO-5-UPDOWN: Line protocol on Interface Loopback88, changed state to up` mit Datum, Millisekunden und Zeitzone. | Die kontrollierte Zustandsänderung erschien im lokalen Puffer. |
| R2 mit SNMPv3 | Der Testbenutzer gehörte zur Gruppe MON. `show snmp user` meldete SHA und AES128. Die Gruppe zeigte `security model:v3 priv` und die Read-View MONREAD. | Das Gerät zeigt die gewünschte lokale Zuordnung. Eine Abfrage durch einen externen SNMP-Manager war kein Teil dieser Messung. |
