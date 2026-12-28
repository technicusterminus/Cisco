# Fehlerliste – Lab 16 – VXLAN: VTEP, VNI und Ingress Replication

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (LEAF2)

- **Symptom:** H1 und H2 liegen im selben Subnetz und erreichen sich nicht. **Soll:** `show nve vni` führt VNI 10010 auf beiden Leafs als `L2 [10]`.
- **So findest du es:** Vergleiche `show run vlan 10` mit `show run interface nve1`. In `show nve vni` steht [UC] statt [10].
- **Ursache:** VLAN 10 ist auf LEAF2 auf VNI 10011 gemappt, auf LEAF1 auf 10010: Das Segment stimmt nicht überein.
- **Fix:** VNI auf beiden Leafs identisch machen.
- **Eingebaut:**

```diff
-   vn-segment 10010
+   vn-segment 10011
```

## Ticket 2 (LEAF1)

- **Symptom:** Die Segmente passen, H1 erreicht H2 trotzdem nicht. **Soll:** Der Ping geht, und LEAF1 lernt die MAC von H2 über den Tunnel.
- **So findest du es:** `show nve peers` auf LEAF1 zeigt 10.255.0.22 Down oder keinen Peer. `show running-config interface nve1` zeigt eine Peer-IP, die es nicht gibt.
- **Ursache:** Die Ingress-Replication-Peerliste zeigt auf eine falsche VTEP-Adresse.
- **Fix:** Peer-IP auf 10.255.0.2 korrigieren.
- **Eingebaut:**

```diff
-       peer-ip 10.255.0.2
+       peer-ip 10.255.0.22
```

## Ticket 3 (LEAF2)

- **Symptom:** LEAF2 nimmt am Overlay nicht teil. **Soll:** `show nve interface` meldet den Zustand Up.
- **So findest du es:** `show nve interface` auf LEAF2 meldet State Down. Prüfe mit `show interface nve1` zusätzlich den administrativen Zustand.
- **Ursache:** Das NVE-Interface ist administrativ ausgeschaltet.
- **Fix:** `no shutdown` am nve1.
- **Eingebaut:**

```diff
- interface nve1
-   no shutdown
+ interface nve1
+   shutdown
```

## Ticket 4 (LEAF1)

- **Symptom:** LEAF2 erreicht die VTEP-Adresse 10.255.0.1 nicht. **Soll:** Die VTEP-Adressen erreichen sich gegenseitig.
- **So findest du es:** `show ip route 10.255.0.1` auf LEAF2 findet nichts. `show ip ospf interface brief` auf LEAF1 listet Loopback0 nicht.
- **Ursache:** Die VTEP-Loopback wird nicht ins Underlay-OSPF aufgenommen: Der Gegen-VTEP hat keine Route.
- **Fix:** `ip router ospf 1 area 0.0.0.0` an Loopback0 ergänzen.
- **Eingebaut:**

```diff
- interface loopback0
-   ip address 10.255.0.1/32
-   ip router ospf 1 area 0.0.0.0
+ interface loopback0
+   ip address 10.255.0.1/32
```

