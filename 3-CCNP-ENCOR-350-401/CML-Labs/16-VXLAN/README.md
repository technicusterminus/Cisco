# Lab 16 – VXLAN: VTEP, VNI und Ingress Replication

Bau-, Reparatur- und Grader-Variante verwenden jeweils 10 GiB pro Leaf.

**Gegenprobe vor der Abgabe** · Kontrolliere mit `show interface ethernet1/1` die MTU auf beiden Leafs und mit `show interface nve1` den Zustand beider Tunnelendpunkte. Ein kleiner Ping kann auch mit MTU 1500 gelingen. Vergleiche deine Vermutung anschließend mit den [drei gemessenen VXLAN-Läufen](../Live-Pruefung/Fehlerkombinationen-48.md).

Für den [Ticket-Grader](README-grader.md) die separate [Grader-Topologie](topology-repair-grader.yaml) verwenden. Die Hauptprüfung mit `abnahme.py` nutzt weiterhin `topology-repair.yaml`.

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 16` starten.

**Vor der Abgabe** prüfe auf beiden Leafs mit `show nve vni` die Zuordnung von VNI 10010 zu `L2 [10]` und mit `show nve peers` den jeweiligen Peer. Auch bei `Up` kann der erste Ping noch Pakete verlieren. Sende auf H1 `ping 10.10.10.12`, warte auf stabile Weiterleitung und wiederhole die Messung. Die Abnahme verlangt 5/5. Bleiben Verluste, prüfe die Access-Ports, VLAN 10 und die MAC-Tabelle beider Leafs.

[Praxis 16B mit zwei Linux-VTEPs](VXLAN-Kompakt/README.md) · Für kleinere Hosts kannst du den kompletten Datenweg einschließlich Paketmitschnitt separat testen.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne LEAF1, prüfe mit `show ip ospf neighbors` die Nachbarschaft zu LEAF2. Erst bei FULL mit dem virtuellen Netz zwischen den Hosts beginnen.

**Nach einem unterbrochenen Start** kann die NX-OS-Konsole bei `loader >` stehen bleiben. Das ist noch keine NX-OS-CLI. Lies in dieser CML-Kopie mit `dir` den Namen der zum Lab gehörenden NX-OS-Datei aus bootflash ab. Starte sie mit `boot <Dateiname>` und warte auf den Bootstrap. Auf dem getesteten 9300v hieß die Datei `nxos64-cs.10.5.3.F.bin`. Prüfe nach der Anmeldung den Hostnamen und die Konfiguration von Ethernet1/1. Fehlt die Startkonfiguration, arbeite mit einem frischen Import weiter.

**Erstanmeldung in beiden Varianten:** Warte auf den Abschluss des NX-OS-Bootstraps. Erscheint `Enter the password for "admin"`, vergib ein eigenes Laborkennwort gemäß den angezeigten Regeln und bestätige es. Melde dich am Login-Prompt mit `admin` und diesem Kennwort an. Ein leerer Eintrag löst die Passwortabfrage erneut aus.

**Dauer:** 75 min · **Niveau:** schwer · **Nodes:** 2× iosv, 2× nxosv9000

Zwei NX-OS-Leafs spannen VLAN 10 über ein geroutetes Underlay als VXLAN-Segment (VNI 10010). Statische Ingress Replication statt EVPN, damit die Grundmechanik sichtbar bleibt. **Ressourcenhungrig:** Prüfe in CML vor dem Start die RAM-Vorgabe des ausgewählten NX-OS-Images und die Compute-Kapazität. Beim geprüften NX-OS 9300v 10.5.3.F waren es 12 GiB je Leaf. Mit zwei IOSv à 512 MiB ergibt das 25 GiB Gast-RAM zuzüglich Controller und Virtualisierung. In einer temporären CML-Kopie funktionierten beide 9300v mit je 10 GiB und zwei IOL-XE-Hosts. Das ist eine Beobachtung für diese Version, keine allgemeine Mindestanforderung. Ein einzeln gestarteter Leaf erlaubt lokale Interface- und VNI-Prüfungen; für Verkehr zwischen H1 und H2 müssen beide Leafs gleichzeitig laufen.

**Lernziele:** Nach diesem Lab kannst du …

- Ein VXLAN-Segment mit VTEPs, VNI und Ingress Replication aufbauen.
- Den Overhead von VXLAN berechnen und die nötige Underlay-MTU begründen.
- Flood-and-Learn und EVPN als Control Plane unterscheiden.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::2.3.b` | VXLAN | 14 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
  H1 ─ LEAF1 (VTEP 10.255.0.1) ═══ routed Underlay ═══ LEAF2 (VTEP 10.255.0.2) ─ H2
  10.10.10.11    Eth1/2   Eth1/1 10.0.12.0/30 Eth1/1   Eth1/2   10.10.10.12
```

| Gerät | Loopback0 (VTEP) | Underlay | Access |
|---|---|---|---|
| LEAF1 | 10.255.0.1/32 | Eth1/1 10.0.12.1/30 | Eth1/2 VLAN 10 |
| LEAF2 | 10.255.0.2/32 | Eth1/1 10.0.12.2/30 | Eth1/2 VLAN 10 |

H1/H2 liegen im selben Subnetz 10.10.10.0/24, aber an verschiedenen Leafs: Das ist der Sinn von VXLAN (Layer-2 über Layer 3). Die Management-Schnittstelle `mgmt0` bleibt ungenutzt. Interface-Namen (Eth1/1, Eth1/2) hängen vom CML-Node-Typ ab: gegebenenfalls anpassen.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A.

1. **Underlay prüfen.** Eth1/1 ist geroutet, hat eine MTU von 9216 und bildet mit dem anderen Leaf eine OSPF-Nachbarschaft. Die VTEP-Loopbacks werden bereits angekündigt. Vergleiche `show ip ospf neighbors` und `show ip route 10.255.0.2` auf LEAF1.
   - **Prüfen:** `ping 10.255.0.2 source 10.255.0.1` auf LEAF1 klappt.
2. **Features einschalten.** Setze `feature nv overlay` und `feature vn-segment-vlan-based`.
   - **Denkfrage:** Wozu dient `vn-segment-vlan-based`?
3. **VLAN mit VNI verbinden.** Setze unter `vlan 10` den Befehl `vn-segment 10010`.
   - **Denkfrage:** Wie viele Segmente kann eine VNI unterscheiden, und wie viele eine VLAN-ID?
4. **NVE-Interface.** Konfiguriere `interface nve1` mit `no shutdown`, `source-interface loopback0` und `member vni 10010`. Darunter `ingress-replication protocol static` und `peer-ip` mit der VTEP-Adresse des anderen Leafs.
   - **Prüfen:** `show nve peers` zeigt den anderen Leaf mit State Up.
   - **Denkfrage:** Welche Alternativen zur statischen Ingress Replication gibt es?
5. **Hosts anschließen.** Setze Eth1/2 auf `switchport access vlan 10`. H1 und H2 bekommen 10.10.10.11 und .12.
   - **Prüfen:** H1 pingt H2, obwohl dazwischen ein geroutetes Netz liegt.
6. **Beobachten.** Sieh dir `show nve peers`, `show nve vni` und `show mac address-table` an.
   - **Prüfen:** Die MAC von H2 steht auf LEAF1 mit der VTEP-Adresse von LEAF2 statt einem Port.
   - **Denkfrage:** Wie lernt LEAF1 die MAC von H2? Wie sieht ein VXLAN-Paket aus, und welche MTU braucht das Underlay?
7. **Bezug zu SD-Access und EVPN.**
   - **Denkfrage:** Wo findest du VXLAN in SD-Access wieder? Was ändert EVPN gegenüber Flood-and-Learn?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 2:** Das Feature erlaubt, ein VLAN per `vn-segment` einer VNI zuzuordnen. Ohne es gibt es den Befehl nicht.
- **Zu 3:** Die VNI hat 24 Bit, also rund 16 Millionen Segmente. Die VLAN-ID hat 12 Bit, also 4094 nutzbare VLANs.
- **Zu 4:** Statt einer festen Peer-Liste kann Broadcast-, unbekannter Unicast- und Multicast-Verkehr über eine Multicast-Gruppe im Underlay laufen (`mcast-group`, braucht PIM). Oder EVPN übernimmt: BGP verteilt die Liste der VTEPs und die bekannten MAC- und IP-Adressen.
- **Zu 6:** LEAF1 packt ein ankommendes VXLAN-Paket aus und merkt sich die innere Quell-MAC zusammen mit der äußeren Quell-IP, also dem VTEP von LEAF2. Aufbau eines Pakets: äußerer Ethernet-Header (14 Byte), äußerer IP-Header (20), UDP mit Zielport 4789 (8), VXLAN-Header mit VNI (8), dann der ursprüngliche Frame. Das sind 50 Byte zusätzlicher Ethernet-Overhead auf dem Medium. Die Underlay-MTU muss das gekapselte IP-Paket tragen. Hier ist sie auf 9216 gesetzt.
- **Zu 7:** In SD-Access ist jeder Fabric Edge ein VTEP. Ein virtuelles Netz entspricht einer VRF bzw. VNI, und die SGT steckt im erweiterten VXLAN-Header (VXLAN-GPO). EVPN verteilt MAC- und IP-Adressen per BGP, statt sie durch Fluten zu lernen. Das spart Broadcasts, und Multi-Homing wird möglich.

</details>

## Befundfall ohne CML

**Für den Blindversuch in CML** springe direkt zu [Teil B](#teil-b--reparieren). Die folgenden Messwerte gehören zu einem separaten Einzelfehler. Im Reparaturlab überlagern sich vier Störungen.

**15 Minuten, simulierte Auszüge.** Prüfe den Fall auch dann, wenn du die beiden NX-OS-Leafs nicht gleichzeitig starten kannst. H1 und H2 sollen über VLAN 10 und VNI 10010 kommunizieren. Beide Hosts liegen im selben /24. Der erste Ping scheitert. In diesem Fall gibt es genau eine abweichende Zuordnung.

1. Zeichne den Weg des ersten ARP-Broadcasts von H1 bis H2. Notiere, welche Adresse zum inneren Frame gehört und welche IP-Adressen die äußeren Tunnelenden verwenden.
2. Lies zuerst nur die Transportbefunde. Welche Ursache kannst du damit eingrenzen? Welche Frage zum Overlay bleibt offen?

```text
LEAF1  show ip ospf neighbors           10.255.0.2   FULL   Eth1/1
LEAF1  ping 10.255.0.2 source 10.255.0.1             5/5
LEAF2  ping 10.255.0.1 source 10.255.0.2             5/5
H1     ping 10.10.10.12                              0/5
```

<details>
<summary>Messpunkt 2 öffnen – lokale Zuordnung und Tunnel</summary>

Vergleiche die beiden Zuordnungen jeweils innerhalb eines Leafs und anschließend zwischen beiden Leafs. Benenne die abweichende Zeile und die kleinste Änderung, die den Sollzustand herstellt.

```text
                         LEAF1             LEAF2
Eth1/2 access VLAN       10                10
vlan 10 → vn-segment     10010             10011
nve1 source Loopback0    10.255.0.1        10.255.0.2
nve1 member vni          10010             10010
static peer-ip           10.255.0.2        10.255.0.1
```

Welche zwei Beobachtungen nach dem Eingriff würden deine Vermutung stützen? Welches Ergebnis müsste am Transportlink gleich bleiben?
</details>

[Nach der eigenen Diagnose mit dem simulierten Fall vergleichen](solutions/Befundfall.md)

## Teil B – Reparieren

Arbeitsfolge für den gemeinsamen Startstand: Läuft nur LEAF2, prüfe lokal Ticket 3 und dann die Zuordnung in Ticket 1. Lasse Peer und Hostverkehr offen. Mit beiden Leafs beginne mit Ticket 4 für den Transport. Prüfe danach den administrativen NVE-Zustand in Ticket 3, die Segmentzuordnung in Ticket 1 und die Replikation in Ticket 2. Behalte die Korrekturen bei. Ein fehlgeschlagener Host-Ping kann bis zum letzten Schritt mehrere Ursachen haben.

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **4 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** H1 und H2 liegen im selben Subnetz und erreichen sich nicht. **Soll:** `show nve vni` führt VNI 10010 auf beiden Leafs als `L2 [10]`.

**Ticket 2:** Die Segmente passen, H1 erreicht H2 trotzdem nicht. **Soll:** Der Ping geht, und LEAF1 lernt die MAC von H2 über den Tunnel.

**Ticket 3:** LEAF2 nimmt am Overlay nicht teil. **Soll:** `show nve interface` meldet den Zustand Up.

**Ticket 4:** LEAF2 erreicht die VTEP-Adresse 10.255.0.1 nicht. **Soll:** Die VTEP-Adressen erreichen sich gegenseitig.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

H1 und H2 im selben Subnetz erreichen sich nicht. Vergleiche auf beiden Leafs `show running-config vlan 10` und `show running-config interface nve1`. Lies bei `show nve vni` auch die Spalte `[BD/VRF]`. Eine identische VNI-Nummer kann auf einem Leaf mit `[UC]` (Unconfigured) statt mit dem lokalen VLAN erscheinen. Belege nach der Korrektur die Zuordnung `L2 [10]` und prüfe den Peer separat.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

Prüfe auf beiden Leafs die Peer-Adressen und ihren Zustand. Welche Zieladresse hat im Underlay eine Route? Vergleiche nach der Reparatur `show nve peers` und `show mac address-table vlan 10`. Prüfe in beiden Richtungen, über welchen Port die lokale und die entfernte MAC gelernt werden. Wiederhole den Host-Ping nach der ersten ARP-Auflösung.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Die Verbindung steht nie. Prüfe auf beiden Leafs den Betriebszustand mit `show nve interface`. Lies zusätzlich in `show interface nve1` die Zeile `admin state` und vergleiche beide Ausgaben nach der Korrektur. Ein lokal aktives NVE belegt noch keine Verbindung zur Gegenstelle.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

LEAF2 erreicht 10.255.0.1 nicht (Ping auf die VTEP-Adresse scheitert), NVE-Peer bleibt down.

</details>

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

## Prüfungsbezug
- VXLAN verpackt Ethernet-Frames in UDP/IP mit Zielport 4789.
- Die VNI hat 24 Bit, der VTEP ist der Tunnelendpunkt.
- Overhead etwa 50 Byte, also mindestens 1550 Byte MTU im Underlay.
- Control Plane: Flood-and-Learn (Multicast oder Ingress Replication) oder EVPN.
- VXLAN streckt Layer 2 über ein Layer-3-Netz.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
