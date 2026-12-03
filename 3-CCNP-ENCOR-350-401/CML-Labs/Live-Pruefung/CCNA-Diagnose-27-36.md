# Diagnose aus CCNA-Sicht – Labs 27 bis 36

Die nachstehenden Beobachtungen stammen aus separaten CML-Reparaturinstanzen vom 3. Dezember 2026. Jede Aussage gilt für den genannten Diagnoseweg.

## 27 – Redistribution, Ticket 6

Auf R1 war R2 bereits FULL. Richtung R3 waren beide Transitports up/up. Ein Ping von R3 an 10.0.13.1 erhielt eine Antwort auf zwei Echo Requests. Trotzdem fehlte der Nachbar. `show ip ospf interface brief` zeigte auf R1 Gi0/1 Area 0, auf R3 Gi0/0 Area 1. R3 protokollierte `mismatched area ID from backbone area`.

Nach Zuordnung von R3 Gi0/0 zu Area 0 sah R1 die Nachbarn 10.255.0.2 und 10.255.0.3 als FULL. R1 lernte 10.255.0.3/32 über 10.0.13.2 als OSPF-Intra-Area-Route mit Metrik 2. Tickets 1 bis 5 sind in diesem Durchlauf offen.

## 36 – EEM, Ticket 1

Auf R1 beendete `write memory` das normale Speichern mit `[OK]`. Das Applet BACKUP meldete eine angestoßene Sicherung und stand in der Ereignishistorie als `Actv success`. Trotzdem blieb `dir flash: | include backup.cfg` leer. In der registrierten Aktionsfolge war der Kopierbefehl der erste CLI-Schritt.

Nach Ergänzung von `enable` als erster Applet-Aktion löste derselbe Befehl wieder BACKUP aus. Diesmal listete R1 die Datei `backup.cfg` mit 4770 Bytes und dem Zeitstempel des zweiten Laufs. Im Ereignisverlauf standen anschließend beide Läufe als erfolgreich. Tickets 2 bis 4 sind in diesem Durchlauf offen.
