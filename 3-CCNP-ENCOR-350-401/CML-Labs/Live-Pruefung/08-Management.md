# Lab 08 – Zeitquelle, lokale Meldungen und SNMPv3

Im Bau-Lab vom 3. Dezember 2026 erreichte jeder Router den direkt benachbarten Testpartner mit drei von drei Pings.

| Messpunkt | Beobachtung | Aussage |
|---|---|---|
| R1 nach Einrichtung der lokalen Zeitquelle | `*~127.127.1.1` mit Reach 377. Gleichzeitig meldete `show ntp status` zunächst `Clock is unsynchronized, stratum 3` und den Zustand `FREQ`. | Der ausgewählte Referenzpeer und der Synchronisationszustand der lokalen Uhr sind zwei getrennte Beobachtungen. |
| R3 mit einem nur dort bekannten Schlüssel | Der Ping zu R2 gelang 3/3. Nach zwei NTP-Abfragen meldete R3 jeweils `NTP Core (ERROR): Invalid-NAK error`. Die Assoziation zeigte weiterhin das Wort `authenticated`, aber Reach 0. | Die Meldung erschien beim gezielten Schlüsselwechsel. Ein Ping und das Wort `authenticated` reichen für die Abnahme nicht aus. |
| R2 mit lokalem Testinterface | `show logging` enthielt `%LINEPROTO-5-UPDOWN: Line protocol on Interface Loopback88, changed state to up` mit Datum, Millisekunden und Zeitzone. | Die kontrollierte Zustandsänderung erschien im lokalen Puffer. |
| R2 mit SNMPv3 | Der Testbenutzer gehörte zur Gruppe MON. `show snmp user` meldete SHA und AES128. Die Gruppe zeigte `security model:v3 priv` und die Read-View MONREAD. | Das Gerät zeigt die gewünschte lokale Zuordnung. Eine Abfrage durch einen externen SNMP-Manager war kein Teil dieser Messung. |
