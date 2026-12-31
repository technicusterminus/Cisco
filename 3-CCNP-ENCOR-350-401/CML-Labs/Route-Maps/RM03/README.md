# RM03 · Selektive Redistribution

Vertiefung zu 3.2.a/b · 35 min

Prüfe auf R2 die Nachbarn mit `show ip ospf neighbor` und `show ip eigrp neighbors`. Übertrage nur die Loopbacks zwischen OSPF 1 und EIGRP 100. Nutze OSPF E1 mit Startmetrik 30 und eine gültige EIGRP-Startmetrik. Halte die Transitnetze lokal.

## Verkabelung

- R1 Gi0/0 · 10.12.0.1 ↔ R2 Gi0/0 · 10.12.0.2 /30
- R2 Gi0/1 · 10.24.0.1 ↔ R4 Gi0/0 · 10.24.0.2 /30

## Abnahme

R1 · `show ip route ospf` zeigt 172.16.4.4 als O E1, ohne 10.24.0.0/30. R4 · `show ip route eigrp` zeigt 172.16.1.1 als D EX, ohne 10.12.0.0/30. R1 · `ping 172.16.4.4 source Loopback0` muss gelingen.

[Aufbau](topology.yaml) · [Fehlersuche](topology-repair.yaml) · [Kontrollstand](topology-solution.yaml) · [Import und Ablauf](../)

<details>
<summary>Musterlösung für den Aufbau und Diagnose des Fehlerstands</summary>

### R2

~~~ios
configure terminal
ip prefix-list LEFT permit 172.16.1.1/32
ip prefix-list RIGHT permit 172.16.4.4/32
route-map TO-OSPF permit 10
 match ip address prefix-list RIGHT
route-map TO-EIGRP permit 10
 match ip address prefix-list LEFT
router ospf 1
 redistribute eigrp 100 metric 30 metric-type 1 subnets route-map TO-OSPF
router eigrp 100
 redistribute ospf 1 metric 10000 100 255 1 1500 route-map TO-EIGRP
end
~~~



**Fehlerstand und Reparatur**

TO-OSPF prüft LEFT und verwirft die EIGRP-Loopback. Unter TO-OSPF permit 10 mit `no match ip address prefix-list LEFT` entfernen und RIGHT setzen. E1 addiert den Weg zum ASBR. Die fünf EIGRP-Werte beschreiben Bandbreite, Verzögerung, Zuverlässigkeit, Last und MTU.

</details>
