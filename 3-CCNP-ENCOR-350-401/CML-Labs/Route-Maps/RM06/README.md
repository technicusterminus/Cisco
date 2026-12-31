# RM06 · BGP-Pfadwahl in drei Versuchen

3.2.c + Vertiefung · 45 min

R2 und R3 simulieren zwei unabhängige Zugänge desselben Provider-AS. Beide erzeugen 203.0.113.0/24. Setze zuerst auf R2 ausgehend MED 80 und auf R3 MED 20. Bevorzuge danach auf R1 eingehend R2 mit Local Preference 200. Setze zuletzt auf R1 für R3 Weight 50 und verlängere nur zu R3 den AS-Pfad des eigenen /24 um zwei Einträge. Filtere den Export auf das eigene Netz.

## Verkabelung

- R1 Gi0/0 · 10.12.0.1 ↔ R2 Gi0/0 · 10.12.0.2 /30
- R1 Gi0/1 · 10.13.0.1 ↔ R3 Gi0/0 · 10.13.0.2 /30

## Abnahme

R1 · `show ip bgp 203.0.113.0` nach jeder Stufe. Best Path zuerst R3, dann R2, zuletzt R3. R2 und R3 · `show ip bgp 192.0.2.0` zeigt einmal bzw. dreimal 65001. Die Provider sind untereinander nicht verbunden. Du kannst die Pfadlänge belegen, aber keine gemeinsame Rückwegentscheidung.

[Aufbau](topology.yaml) · [Fehlersuche](topology-repair.yaml) · [Kontrollstand](topology-solution.yaml) · [Import und Ablauf](../)

<details>
<summary>Musterlösung für den Aufbau und Diagnose des Fehlerstands</summary>

### R2

~~~ios
configure terminal
route-map MED permit 10
 set metric 80
router bgp 65002
 neighbor 10.12.0.1 route-map MED out
end
~~~

### R3

~~~ios
configure terminal
route-map MED permit 10
 set metric 20
router bgp 65002
 neighbor 10.13.0.1 route-map MED out
end
~~~

### R1

~~~ios
configure terminal
ip prefix-list OWN permit 192.0.2.0/24
route-map VIA2 permit 10
 set local-preference 200
route-map VIA3 permit 10
 set weight 50
route-map DIRECT permit 10
 match ip address prefix-list OWN
route-map LONG permit 10
 match ip address prefix-list OWN
 set as-path prepend 65001 65001
router bgp 65001
 neighbor 10.12.0.2 route-map VIA2 in
 neighbor 10.13.0.2 route-map VIA3 in
 neighbor 10.12.0.2 route-map DIRECT out
 neighbor 10.13.0.2 route-map LONG out
end
~~~

Für Stufe 2 auf R1 zunächst nur VIA2 und die zugehörige neighbor-Zeile setzen. Nach jeder Stufe auf den geänderten Routern `clear ip bgp * soft out` für Export und auf R1 `clear ip bgp * soft in` für Import ausführen.

**Fehlerstand und Reparatur**

VIA3 setzt Weight 0. Unter permit 10 mit `set weight 50` korrigieren. Weight wirkt nur auf R1 und wird vor Local Preference ausgewertet. MED ist hier vergleichbar, weil beide Nachbarn zum selben AS gehören.

</details>
