# RM02 · Standard-ACL und Prefix List

3.2.c · 25 min

Teste auf R1 zuerst `access-list 10 permit host 192.0.2.0` mit `match ip address 10` in EXPORT permit 10 ausgehend zu R2. Vergleiche /24 und beide /25. Ersetze den Match durch eine Prefix List, die ausschließlich die beiden /25 innerhalb von 192.0.2.0/24 erlaubt.

## Verkabelung

- R1 Gi0/0 · 10.12.0.1 ↔ R2 Gi0/0 · 10.12.0.2 /30

## Abnahme

R1 · `show ip prefix-list HALF`. R2 · `show ip bgp` nach jedem Versuch. Die Standard-ACL trifft /24 und das untere /25 anhand derselben Netzadresse. Am Ende dürfen nur 192.0.2.0/25 und 192.0.2.128/25 übrig bleiben.

[Aufbau](topology.yaml) · [Fehlersuche](topology-repair.yaml) · [Kontrollstand](topology-solution.yaml) · [Import und Ablauf](../)

<details>
<summary>Musterlösung für den Aufbau und Diagnose des Fehlerstands</summary>

### R1

~~~ios
configure terminal
ip prefix-list HALF seq 5 permit 192.0.2.0/24 ge 25 le 25
route-map EXPORT permit 10
 match ip address prefix-list HALF
router bgp 65001
 neighbor 10.12.0.2 route-map EXPORT out
end
~~~

Auf R1 im EXEC-Modus mit `clear ip bgp 10.12.0.2 soft out` die Ankündigungen erneut senden.

**Fehlerstand und Reparatur**

Ohne ge 25 ist das /24 ebenfalls erlaubt. Ersetze auf R1 die Zeile mit `no ip prefix-list HALF seq 5` und der vollständigen Regel oben. Beim Wechsel vom ACL-Versuch zuerst unter EXPORT permit 10 `no match ip address 10` ausführen.

</details>
