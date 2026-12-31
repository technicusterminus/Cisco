# RM08 · Ticket · Freigabe mit Nebenwirkung

3.2.c · 20 min

Nach einer Änderung ist die Sitzung aktiv, aber die Routingrichtlinie stimmt nicht. Starte mit dem Fehlerstand. R1 darf nur 192.0.2.0/24 und 203.0.113.0/24 exportieren. Nur das erste Netz erhält MED 60. R2 darf weiterhin seine eigenen Routen senden. Finde zwei unabhängige Fehler, ohne die Sitzung hart zurückzusetzen.

## Verkabelung

- R1 Gi0/0 · 10.12.0.1 ↔ R2 Gi0/0 · 10.12.0.2 /30

## Abnahme

R1 · `show ip bgp summary`, `show running-config | section router bgp` und `show ip prefix-list SECOND`. Dokumentiere auf R2 mit `show ip bgp` die Anzahl vor der Reparatur, nach dem Richtungswechsel und nach dem Listenfix. Erwartet werden 3 → 1 → 2. Prüfe MED und Ausschluss von 198.51.100.0/24 separat.

[Aufbau](topology.yaml) · [Fehlersuche](topology-repair.yaml) · [Kontrollstand](topology-solution.yaml) · [Import und Ablauf](../)

<details>
<summary>Musterlösung für den Aufbau und Diagnose des Fehlerstands</summary>

### R1

~~~ios
configure terminal
ip prefix-list FIRST seq 5 permit 192.0.2.0/24
ip prefix-list SECOND seq 5 permit 203.0.113.0/24
route-map EXPORT permit 10
 match ip address prefix-list FIRST
 set metric 60
route-map EXPORT permit 20
 match ip address prefix-list SECOND
router bgp 65001
 neighbor 10.12.0.2 route-map EXPORT out
end
~~~

Auf R1 im EXEC-Modus mit `clear ip bgp 10.12.0.2 soft out` die Ankündigungen erneut senden.

**Fehlerstand und Reparatur**

Entferne auf R1 unter router bgp 65001 mit `no neighbor 10.12.0.2 route-map EXPORT in` die falsche Bindung und setze EXPORT out. Aktualisiere beide Richtungen weich. SECOND verweigert den Match, daher greift das implizite Ende. Entferne global mit `no ip prefix-list SECOND seq 5` den Eintrag und setze die permit-Zeile aus der Lösung.

</details>
