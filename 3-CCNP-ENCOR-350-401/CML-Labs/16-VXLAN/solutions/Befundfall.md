# Lab 16 – Diagnose zum simulierten Befundfall

H1 sendet einen Broadcast mit seiner eigenen MAC als Quelle. LEAF1 repliziert ihn zum statischen Peer über die äußeren IPs 10.255.0.1 und 10.255.0.2. LEAF2 hat VLAN 10 dem Segment 10011 zugeordnet. Das eingehende Segment 10010 hat dort somit keine passende Zuordnung zu VLAN 10. Korrigiere auf LEAF2 nur die Zuordnung von VLAN 10 auf 10010. Die statischen Peer-Adressen bleiben bestehen.

Prüfe danach mit `show nve vni` auf beiden Leafs das aktive Segment 10010 mit VLAN 10 und wiederhole den Host-Ping nach der ARP-Auflösung. Prüfe zusätzlich die entfernte MAC über NVE und wiederhole den Ping zwischen den VTEP-Loopbacks. Die Loopback-Pings waren bereits vor der Änderung erfolgreich. Bleibt der Host-Ping erfolglos, untersuche die Access-Ports und die MAC-Lerntabelle beider Seiten.

[Zurück zum Befundfall](../README.md#befundfall-ohne-cml)
