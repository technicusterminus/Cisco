# RM04 · Rückverteilung mit Tags verhindern

Vertiefung · 40 min

R2 und R3 koppeln beide Domänen. Markiere OSPF → EIGRP mit 110 und EIGRP → OSPF mit 100. Sperre den jeweiligen Rückimport vor der Freigabe. Prüfe beide Grenzrouter auch bei Ausfall eines OSPF-Links.

## Verkabelung

- R1 Gi0/0 · 10.12.0.1 ↔ R2 Gi0/0 · 10.12.0.2 /30
- R1 Gi0/1 · 10.13.0.1 ↔ R3 Gi0/0 · 10.13.0.2 /30
- R2 Gi0/1 · 10.24.0.1 ↔ R4 Gi0/0 · 10.24.0.2 /30
- R3 Gi0/1 · 10.34.0.1 ↔ R4 Gi0/1 · 10.34.0.2 /30

## Abnahme

R1 · `show ip ospf database external 172.16.4.4` muss Tag 100 zeigen. R4 · `show ip route 172.16.1.1` muss Tag 110 zeigen. Prüfe beidseits `show route-map`. Schalte R2 Gi0/0 mit `shutdown` ab. Nach Konvergenz muss auf R1 `ping 172.16.4.4 source Loopback0` über R3 gelingen. Aktiviere Gi0/0 wieder mit `no shutdown`.

[Aufbau](topology.yaml) · [Fehlersuche](topology-repair.yaml) · [Kontrollstand](topology-solution.yaml) · [Import und Ablauf](../)

<details>
<summary>Musterlösung für den Aufbau und Diagnose des Fehlerstands</summary>

### R2

~~~ios
configure terminal
route-map TO-OSPF deny 10
 match tag 110
route-map TO-OSPF permit 20
 set tag 100
route-map TO-EIGRP deny 10
 match tag 100
route-map TO-EIGRP permit 20
 set tag 110
router ospf 1
 redistribute eigrp 100 metric 30 metric-type 1 subnets route-map TO-OSPF
router eigrp 100
 redistribute ospf 1 metric 10000 100 255 1 1500 match internal external 1 external 2 route-map TO-EIGRP
end
~~~

### R3

~~~ios
configure terminal
route-map TO-OSPF deny 10
 match tag 110
route-map TO-OSPF permit 20
 set tag 100
route-map TO-EIGRP deny 10
 match tag 100
route-map TO-EIGRP permit 20
 set tag 110
router ospf 1
 redistribute eigrp 100 metric 30 metric-type 1 subnets route-map TO-OSPF
router eigrp 100
 redistribute ospf 1 metric 10000 100 255 1 1500 match internal external 1 external 2 route-map TO-EIGRP
end
~~~



**Fehlerstand und Reparatur**

R3 prüft in TO-OSPF deny 10 auf 111. Mit `no match tag` löschen und `match tag 110` setzen. Ein erfolgreicher Ping allein beweist den Schutz nicht. Solange interne Routen gewinnen, bleibt die falsche Rückimportsperre oft unsichtbar. Ein Tag wirkt erst durch seine Auswertung.

</details>
