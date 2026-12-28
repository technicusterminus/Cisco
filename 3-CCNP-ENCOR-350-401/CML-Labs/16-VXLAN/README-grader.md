# Lab 16 – VXLAN: VTEP, VNI und Ingress Replication

**CML-Ressourcen.** Beide Topologien reservieren je 10 GiB RAM pro NX-OS-Leaf. Zusätzlich brauchen die beiden Hosts und CML selbst Arbeitsspeicher. Der Repair-Autortest mit fünf Tickets wurde mit dieser Einstellung erfolgreich ausgeführt.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne LEAF1, prüfe mit `show ip ospf neighbors` die Nachbarschaft zu LEAF2. Erst bei FULL mit dem virtuellen Netz zwischen den Hosts beginnen.

**Dauer:** 75 min · **Niveau:** schwer · **Nodes:** 2× iosv, 2× nxosv9000

Zwei NX-OS-Leafs spannen VLAN 10 über ein geroutetes Underlay als VXLAN-Segment (VNI 10010). Statische Ingress Replication statt EVPN, damit die Grundmechanik sichtbar bleibt. **Ressourcenhungrig:** Prüfe in CML vor dem Start die RAM-Vorgabe des ausgewählten NX-OS-Images und die Compute-Kapazität. Beim geprüften NX-OS 9300v 10.5.3.F waren es 12 GiB je Leaf. Mit zwei IOSv à 512 MiB ergibt das 25 GiB Gast-RAM zuzüglich Controller und Virtualisierung. Ein einzeln gestarteter Leaf erlaubt lokale Interface- und VNI-Prüfungen; für Verkehr zwischen H1 und H2 müssen beide Leafs gleichzeitig laufen.

**Lernziele:** Nach diesem Lab kannst du …

- Ein VXLAN-Segment mit VTEPs, VNI und Ingress Replication aufbauen.
- Den Overhead von VXLAN berechnen und die nötige Underlay-MTU begründen.
- Flood-and-Learn und EVPN als Control Plane unterscheiden.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::2.3.b` | VXLAN | 14 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair-grader.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
  H1 ─ LEAF1 (VTEP 10.255.0.1) ═══ routed Underlay ═══ LEAF2 (VTEP 10.255.0.2) ─ H2
  10.10.10.11    Eth1/2   Eth1/1 10.0.12.0/30 Eth1/1   Eth1/2   10.10.10.12
```

| Gerät | Loopback0 (VTEP) | Underlay | Access |
|---|---|---|---|
| LEAF1 | 10.255.0.1/32 | Eth1/1 10.0.12.1/30 | Eth1/2 VLAN 10 |
| LEAF2 | 10.255.0.2/32 | Eth1/1 10.0.12.2/30 | Eth1/2 VLAN 10 |

**Zugang zu den Leafs:** Melde dich an der Konsole mit `admin` und `Lab16Pass_2026` an. Das Konto gilt nur für dieses Lab. Ein NX-OS-Leaf braucht nach dem Start mehrere Minuten, bis die Anmeldung erscheint.

H1/H2 liegen im selben Subnetz 10.10.10.0/24, aber an verschiedenen Leafs: Das ist der Sinn von VXLAN (Layer-2 über Layer 3). Die Management-Schnittstelle `mgmt0` bleibt ungenutzt. Interface-Namen (Eth1/1, Eth1/2) hängen vom CML-Node-Typ ab: gegebenenfalls anpassen.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

1. **Underlay prüfen.** Eth1/1 ist geroutet, hat eine MTU von 9216 und bildet mit dem anderen Leaf eine OSPF-Nachbarschaft. Die VTEP-Loopbacks werden bereits angekündigt. Vergleiche `show ip ospf neighbors` und `show ip route 10.255.0.2` auf LEAF1.
   - **Prüfen:** `ping 10.255.0.2 source 10.255.0.1` auf LEAF1 klappt.
2. **Features einschalten.** Setze `feature nv overlay` und `feature vn-segment-vlan-based`.
   - **Prüfen:** `show feature | include nve` und `show feature | include vn-segment` melden beide Features als `enabled`.
   - **Denkfrage:** Wozu dient `vn-segment-vlan-based`?
3. **VLAN mit VNI verbinden.** Setze unter `vlan 10` den Befehl `vn-segment 10010`.
   - **Prüfen:** `show vxlan` zeigt die Zuordnung von VLAN 10 zur VNI 10010.
   - **Denkfrage:** Wie viele Segmente kann eine VNI unterscheiden, und wie viele eine VLAN-ID?
4. **NVE-Interface.** Konfiguriere `interface nve1` mit `no shutdown`, `source-interface loopback0` und `member vni 10010`. Darunter `ingress-replication protocol static` und `peer-ip` mit der VTEP-Adresse des anderen Leafs.
   - **Prüfen:** `show nve peers` zeigt den anderen Leaf mit State Up.
   - **Denkfrage:** Welche Alternativen zur statischen Ingress Replication gibt es?
5. **Hosts anschließen.** Setze Eth1/2 auf `switchport access vlan 10`. H1 und H2 bekommen 10.10.10.11 und .12.
   - **Erst vorhersagen:** Klappt der Ping von H1 zu H2, obwohl zwischen den Leafs ein geroutetes Netz liegt?
   - **Prüfen:** H1 pingt H2, obwohl dazwischen ein geroutetes Netz liegt.
6. **Beobachten.** Sieh dir `show nve peers`, `show nve vni` und `show mac address-table` an.
   - **Erst vorhersagen:** Wo steht die MAC von H2 in der MAC-Tabelle von LEAF1: an einem Port oder an etwas anderem?
   - **Prüfen:** Die MAC von H2 steht auf LEAF1 mit der VTEP-Adresse von LEAF2 statt einem Port.
   - **Denkfrage:** Wie lernt LEAF1 die MAC von H2? Wie sieht ein VXLAN-Paket aus, und welche MTU braucht das Underlay?
7. **Bezug zu SD-Access und EVPN.**
   - **Prüfen:** Du nennst die SD-Access-Rolle, die hier ein VTEP übernimmt, und zwei Vorteile von EVPN gegenüber Flood-and-Learn.
   - **Denkfrage:** Wo findest du VXLAN in SD-Access wieder? Was ändert EVPN gegenüber Flood-and-Learn?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 2:** Das Feature erlaubt, ein VLAN per `vn-segment` einer VNI zuzuordnen. Ohne es gibt es den Befehl nicht.
- **Zu 3:** Die VNI hat 24 Bit, also rund 16 Millionen Segmente. Die VLAN-ID hat 12 Bit, also 4094 nutzbare VLANs.
- **Zu 4:** Statt einer festen Peer-Liste kann Broadcast-, unbekannter Unicast- und Multicast-Verkehr über eine Multicast-Gruppe im Underlay laufen (`mcast-group`, braucht PIM). Oder EVPN übernimmt: BGP verteilt die Liste der VTEPs und die bekannten MAC- und IP-Adressen.
- **Zu 6:** LEAF1 packt ein ankommendes VXLAN-Paket aus und merkt sich die innere Quell-MAC zusammen mit der äußeren Quell-IP, also dem VTEP von LEAF2. Aufbau eines Pakets: äußerer Ethernet-Header (14 Byte), äußerer IP-Header (20), UDP mit Zielport 4789 (8), VXLAN-Header mit VNI (8), dann der ursprüngliche Frame. Das sind 50 Byte zusätzlicher Ethernet-Overhead auf dem Medium. Die Underlay-MTU muss das gekapselte IP-Paket tragen. Hier ist sie auf 9216 gesetzt.
- **Zu 7:** In SD-Access ist jeder Fabric Edge ein VTEP. Ein virtuelles Netz entspricht einer VRF bzw. VNI, und die SGT steckt im erweiterten VXLAN-Header (VXLAN-GPO). EVPN verteilt MAC- und IP-Adressen per BGP, statt sie durch Fluten zu lernen. Das spart Broadcasts, und Multi-Homing wird möglich.

</details>

## Teil B – Reparieren

Importiere `topology-repair-grader.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **5 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** H1 und H2 liegen im selben Subnetz und erreichen sich nicht. **Soll:** `show nve vni` führt VNI 10010 auf beiden Leafs als `L2 [10]`.

**Ticket 2:** Die Segmente passen, H1 erreicht H2 trotzdem nicht. **Soll:** Der Ping geht, und LEAF1 lernt die MAC von H2 über den Tunnel.

**Ticket 3:** LEAF2 nimmt am Overlay nicht teil. **Soll:** `show nve interface` meldet den Zustand Up.

**Ticket 4:** LEAF2 erreicht die VTEP-Adresse 10.255.0.1 nicht. **Soll:** Die VTEP-Adressen erreichen sich gegenseitig.

**Ticket 5:** `show nve peers` und `show nve vni` sehen auf beiden Leafs gut aus, trotzdem erreicht H1 den H2 nicht.

## Verifikation
```
show nve peers
show nve vni
show vxlan
show mac address-table
show ip ospf neighbors
ping 10.10.10.12                   ! von H1
```

| Befehl | Das solltest du sehen |
|---|---|
| `show nve peers` auf LEAF1 | Peer-IP 10.255.0.2, State Up |
| `show nve vni` | VNI 10010 Up, Modus static/ingress replication |
| Ping H1 → H2 | erfolgreich über das geroutete Underlay |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Wieso ist die Quell-Portnummer im äußeren UDP-Header pseudozufällig?
<details><summary>Antwort</summary>

**Damit das Underlay die Last per ECMP verteilen kann.** Der Quellport wird aus dem inneren Flow berechnet. So nehmen verschiedene Flows verschiedene Pfade, ein Flow bleibt aber auf einem Pfad.

</details>

2. Welche MTU braucht das Underlay bei Host-MTU 1500?
<details><summary>Antwort</summary>

**Mindestens 1550 Byte.** 1500 Byte Nutzlast plus etwa 50 Byte VXLAN-Overhead: 14 Ethernet + 20 IP + 8 UDP + 8 VXLAN. In der Praxis nimmt man im Underlay gleich Jumbo-Frames.

</details>

3. Was ist der Vorteil von EVPN gegenüber Flood-and-Learn?
<details><summary>Antwort</summary>

**EVPN verteilt MAC- und IP-Adressen per BGP, statt sie durch Fluten zu lernen.** Dadurch gibt es weniger Flooding (ARP-Suppression), Multi-Homing und saubere Mobilität von Hosts.

</details>

4. Was ist ein VTEP, und welche Adresse verwendet er als äußere Quelle?
<details><summary>Antwort</summary>

**Der Endpunkt, der Frames in VXLAN ein- und auspackt.** Als äußere Quell-IP nimmt er die Adresse seines NVE-Quellinterfaces, hier Loopback0. Deshalb muss diese Adresse im Underlay geroutet sein, sonst kommt kein NVE-Peer zustande.

</details>

## Prüfungsbezug
- VXLAN verpackt Ethernet-Frames in UDP/IP mit Zielport 4789.
- Die VNI hat 24 Bit, der VTEP ist der Tunnelendpunkt.
- Overhead etwa 50 Byte, also mindestens 1550 Byte MTU im Underlay.
- Control Plane: Flood-and-Learn (Multicast oder Ingress Replication) oder EVPN.
- VXLAN streckt Layer 2 über ein Layer-3-Netz.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS-grader.md`: Fehlerliste zu Teil B (Spoiler!)
