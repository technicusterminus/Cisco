# RM01 · Sequenzen und implizites Deny

3.2.c · 20 min

R1 kündigt drei /24 an. Sperre 198.51.100.0/24 explizit in Sequenz 10. Gib 192.0.2.0/24 in 20 mit MED 40 frei. Lass 203.0.113.0/24 am impliziten Ende scheitern. Was würde eine leere permit-Sequenz 5 ändern?

## Verkabelung

- R1 Gi0/0 · 10.12.0.1 ↔ R2 Gi0/0 · 10.12.0.2 /30

## Abnahme

R1 · `show route-map EXPORT` und `show ip bgp neighbors 10.12.0.2 advertised-routes`. R2 · `show ip bgp` zeigt nur 192.0.2.0/24 mit Metric 40.

[Aufbau](topology.yaml) · [Fehlersuche](topology-repair.yaml) · [Kontrollstand](topology-solution.yaml) · [Import und Ablauf](../)

<details>
<summary>Musterlösung für den Aufbau und Diagnose des Fehlerstands</summary>

### R1

~~~ios
configure terminal
ip prefix-list STOP seq 5 permit 198.51.100.0/24
ip prefix-list OK seq 5 permit 192.0.2.0/24
route-map EXPORT deny 10
 match ip address prefix-list STOP
route-map EXPORT permit 20
 match ip address prefix-list OK
 set metric 40
router bgp 65001
 neighbor 10.12.0.2 route-map EXPORT out
end
~~~

Auf R1 im EXEC-Modus mit `clear ip bgp 10.12.0.2 soft out` die Ankündigungen erneut senden.

**Fehlerstand und Reparatur**

Sequenz 5 trifft alle Präfixe und beendet die Auswertung vor dem Setzen der MED. Auf R1 mit `no route-map EXPORT permit 5` entfernen. STOP muss den Kandidaten erlauben, damit das deny der Route Map greift.

</details>
