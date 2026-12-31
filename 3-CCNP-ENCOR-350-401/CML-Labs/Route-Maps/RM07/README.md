# RM07 · Communities übertragen und auswerten

Vertiefung zu 3.2.c · 30 min

Markiere nur 192.0.2.0/24 mit 65001:70. R2 soll dafür Local Preference 170 setzen und alle anderen Netze unverändert übernehmen. Verwende auf beiden Seiten das Format AA:NN.

## Verkabelung

- R1 Gi0/0 · 10.12.0.1 ↔ R2 Gi0/0 · 10.12.0.2 /30

## Abnahme

R2 · `show ip bgp community 65001:70` liefert genau ein Netz. Vergleiche `show ip bgp 192.0.2.0` mit `show ip bgp 203.0.113.0` auf Local Preference 170 bzw. 100. Alle drei Präfixe bleiben sichtbar.

[Aufbau](topology.yaml) · [Fehlersuche](topology-repair.yaml) · [Kontrollstand](topology-solution.yaml) · [Import und Ablauf](../)

<details>
<summary>Musterlösung für den Aufbau und Diagnose des Fehlerstands</summary>

### R1

~~~ios
configure terminal
ip bgp-community new-format
ip prefix-list GOLD permit 192.0.2.0/24
route-map EXPORT permit 10
 match ip address prefix-list GOLD
 set community 65001:70 additive
route-map EXPORT permit 20
router bgp 65001
 neighbor 10.12.0.2 route-map EXPORT out
 neighbor 10.12.0.2 send-community
end
~~~

### R2

~~~ios
configure terminal
ip bgp-community new-format
ip community-list standard GOLD permit 65001:70
route-map IMPORT permit 10
 match community GOLD
 set local-preference 170
route-map IMPORT permit 20
router bgp 65002
 neighbor 10.12.0.1 route-map IMPORT in
end
~~~

Auf R1 im EXEC-Modus mit `clear ip bgp 10.12.0.2 soft out` die Ankündigungen erneut senden.

**Fehlerstand und Reparatur**

R1 setzt die Community lokal in der Exportregel, überträgt sie aber nicht. Ergänze send-community wie oben. Die leeren permit-Sequenzen erhalten die übrigen Routen.

</details>
