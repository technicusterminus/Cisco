# RM05 · PBR mit zwei WAN-Ausgängen

3.2.d · 25 min

R3 und R4 simulieren dasselbe Dienstziel 203.0.113.9. Leite auf R2 nur Pakete von 192.0.2.1 zu diesem Ziel über R4. Der übrige Verkehr soll über R3 laufen. Ändere keine statische Route.

## Verkabelung

- R1 Gi0/0 · 10.12.0.1 ↔ R2 Gi0/0 · 10.12.0.2 /30
- R2 Gi0/1 · 10.23.0.1 ↔ R3 Gi0/0 · 10.23.0.2 /30
- R2 Gi0/2 · 10.24.0.1 ↔ R4 Gi0/0 · 10.24.0.2 /30

## Abnahme

R1 · `traceroute 203.0.113.9 source 192.0.2.1 numeric` und `traceroute 203.0.113.9 source 10.12.0.1 numeric`. Da beide Ziele gleich heißen, prüfe auf R2 zusätzlich `show ip policy`, `show route-map WAN` und die Ausgangszähler mit `show interfaces accounting`. Sende pro Quelle 50 Pings, etwa `ping 203.0.113.9 source 192.0.2.1 repeat 50`. Nur diese Quelle soll Gi0/2 nutzen, die andere Gi0/1.

[Aufbau](topology.yaml) · [Fehlersuche](topology-repair.yaml) · [Kontrollstand](topology-solution.yaml) · [Import und Ablauf](../)

<details>
<summary>Musterlösung für den Aufbau und Diagnose des Fehlerstands</summary>

### R2

~~~ios
configure terminal
access-list 101 permit ip host 192.0.2.1 host 203.0.113.9
route-map WAN permit 10
 match ip address 101
 set ip next-hop 10.24.0.2
interface GigabitEthernet0/0
 ip policy route-map WAN
end
~~~



**Fehlerstand und Reparatur**

Die Policy hängt auf Gi0/1. Dort mit `no ip policy route-map WAN` lösen und auf Gi0/0 eingehend anwenden. R2-eigene Pings durchlaufen diese Policy nicht. Ohne Treffer gilt die normale Routingtabelle.

</details>
