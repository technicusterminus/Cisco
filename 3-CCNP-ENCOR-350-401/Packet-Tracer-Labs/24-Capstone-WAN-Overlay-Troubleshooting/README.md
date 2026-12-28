# Lab 24 – Capstone: WAN, eBGP und IPsec-Overlay, Fehlersuche

**Dauer:** 150 min · **Niveau:** schwer

Zwei Standorte sind per eBGP an einen ISP angebunden und über einen GRE-Tunnel mit IPsec-Schutz verbunden. Darüber läuft OSPF mit Authentifizierung. Dazu ein VRF-Lite für Gäste am Standort 1. Neun Fehler quer durch Underlay, Overlay und Virtualisierung.

**Lernziele:** Nach diesem Lab kannst du …

- Underlay (eBGP), Overlay (GRE/IPsec) und Routing im Overlay (OSPF) getrennt prüfen.
- Die Reihenfolge der Fehlersuche begründen: Underlay vor IPsec vor OSPF.
- VRF-Lite zur Trennung eines Gastnetzes einsetzen.

| ENCOR-Ziel (`Ziel::…`) | Thema |
|---|---|
| 2.2.a | VRF |
| 2.2.b | GRE und IPsec |
| 3.2.b | OSPFv2 und OSPFv3 |
| 3.2.c | Direktes eBGP |

**So arbeitest du:** Teil A = Bauen, Teil B = Reparieren, Teil C = Üben. Die Konfigurationsdateien liegen in `build/` (Ausgangszustand zum Einfügen in die CLI), `repair/` (fertig gebaut, mit Fehlern) und `solutions/` (Musterlösung und Fehlerliste, erst nach eigenem Versuch öffnen). Anleitung zum Einfügen: siehe [Arbeiten mit den Dateien](../README.md#arbeiten-mit-den-dateien).

## Topologie

```mermaid
graph LR
  n0["R1<br/>2911"]
  n1["R2<br/>2911"]
  n2["ISP<br/>2911"]
  n3["H1<br/>PC-PT"]
  n4["H3<br/>PC-PT"]
  n5["H2<br/>PC-PT"]
  n0 ---|"Gi0/0 ↔ Gi0/0"| n2
  n1 ---|"Gi0/0 ↔ Gi0/1"| n2
  n0 ---|"Gi0/1 ↔ Fa0"| n3
  n0 ---|"Gi0/2 ↔ Fa0"| n4
  n1 ---|"Gi0/1 ↔ Fa0"| n5
```

**Entwurfsskizze (aus dem CML-Lab; Portnamen der Switches siehe Verkabelungstabelle):**

```
   H1 ── R1 (AS 65001) ── Gi0/0 ──┐                 ┌── Gi0/0 ── R2 (AS 65002) ── H2
   H3 ─ (VRF GUEST)                ISP (AS 65000, Lo0 192.0.2.1)
                                  Gi0/0 ↔ R1, Gi0/1 ↔ R2

   Overlay:  R1 Tunnel0 (10.99.0.1) ═══ GRE + IPsec ═══ Tunnel0 (10.99.0.2) R2
```

### Geräte

| Gerät | Modell in Packet Tracer | Rolle |
|---|---|---|
| R1 | 2911 | Router |
| R2 | 2911 | Router |
| ISP | 2911 | Router |
| H1 | PC-PT | Host |
| H3 | PC-PT | Host |
| H2 | PC-PT | Host |

### Verkabelung

| Von | Port | Nach | Port | Kabel |
|---|---|---|---|---|
| R1 | Gi0/0 | ISP | Gi0/0 | Copper Cross-Over |
| R2 | Gi0/0 | ISP | Gi0/1 | Copper Cross-Over |
| R1 | Gi0/1 | H1 | Fa0 | Copper Cross-Over |
| R1 | Gi0/2 | H3 | Fa0 | Copper Cross-Over |
| R2 | Gi0/1 | H2 | Fa0 | Copper Cross-Over |

### Adressplan (Ausgangszustand)

| Gerät | Interface | Adresse | Maske | Gateway | DNS |
|---|---|---|---|---|---|
| R1 | Gi0/0 | 198.51.100.1 | 255.255.255.252 | | |
| R1 | Gi0/1 | 192.168.1.1 | 255.255.255.0 | | |
| R1 | Gi0/2 | 192.168.3.1 | 255.255.255.0 | | |
| R1 | Tunnel0 | 10.99.0.1 | 255.255.255.252 | | |
| R2 | Gi0/0 | 203.0.113.1 | 255.255.255.252 | | |
| R2 | Gi0/1 | 192.168.2.1 | 255.255.255.0 | | |
| R2 | Tunnel0 | 10.99.0.2 | 255.255.255.252 | | |
| ISP | Loopback0 | 192.0.2.1 | 255.255.255.255 | | |
| ISP | Gi0/0 | 198.51.100.2 | 255.255.255.252 | | |
| ISP | Gi0/1 | 203.0.113.2 | 255.255.255.252 | | |
| H1 | Fa0 (GUI) | 192.168.1.10 | 255.255.255.0 | 192.168.1.1 |  |
| H3 | Fa0 (GUI) | 192.168.3.10 | 255.255.255.0 | 192.168.3.1 |  |
| H2 | Fa0 (GUI) | 192.168.2.10 | 255.255.255.0 | 192.168.2.1 |  |

| Link | Netz |
|---|---|
| R1 Gi0/0 – ISP Gi0/0 | 198.51.100.0/30 (R1 .1, ISP .2) |
| R2 Gi0/0 – ISP Gi0/1 | 203.0.113.0/30 (R2 .1, ISP .2) |
| R1 Gi0/1 – H1 | 192.168.1.0/24 (R1 .1, H1 .10) |
| R2 Gi0/1 – H2 | 192.168.2.0/24 (R2 .1, H2 .10) |
| R1 Gi0/2 – H3 | 192.168.3.0/24 in **VRF GUEST** (R1 .1, H3 .10) |
| Tunnel0 | 10.99.0.0/30 (R1 .1, R2 .2), MTU 1400 |

eBGP: R1 (AS 65001) und R2 (AS 65002) sprechen mit dem ISP (AS 65000) und kündigen ihr Transportnetz an (R1 `198.51.100.0/30`, R2 `203.0.113.0/30`). Der ISP filtert eingehend nach Kunden-Prefix-Listen und kündigt zusätzlich `192.0.2.1/32` an. Das Overlay (GRE, IPsec-Profil `PROF`, PSK `LabKey123`) trägt OSPF 1 Area 0 mit MD5-Authentifizierung (Key 1 `OspfKey`) und die beiden Kunden-LANs.
> **Packet-Tracer-Hinweis:** **Eignung: teilweise.** Stand Packet Tracer 8.x: VRF-Lite: eingeschränkt. Je nach PT-Version nur teilweise oder gar nicht vorhanden. Wenn `ip vrf` nicht akzeptiert wird: Lab in CML/EVE-NG. IPsec mit Crypto-Map: eingeschränkt. Braucht `securityk9`-Lizenz am 2911 (`license boot module c2900 technology-package securityk9`). IPsec-VTI (Tunnel Protection): nicht vorhanden. VTI/Profile gibt es nicht; stattdessen Crypto-Map (siehe Lab 14/25 im CCNA-Paket). Akzeptiert PT einen Befehl nicht, ist das ein PT-Limit und kein Fehler von dir; solche Schritte machst du in CML oder EVE-NG.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter.

Auch dieses Lab ist vor allem zum Reparieren gedacht. Wenn du es selbst baust, gehe von unten nach oben vor: erst das Underlay, dann IPsec, dann das Routing im Tunnel.

1. **Underlay mit eBGP.** Die Interface-Adressen sind gesetzt. Konfiguriere auf ISP, R1 und R2 die eBGP-Sessions (`router bgp`, `neighbor … remote-as`) und kündige die Transportnetze mit `network … mask …` an. Der ISP bekommt pro Kunde eine Prefix-List für die Eingangsrichtung, die nur dessen Transportnetz erlaubt (z. B. `ip prefix-list FROM-R1 seq 5 permit 198.51.100.0/30`), dazu `network 192.0.2.1 mask 255.255.255.255`.
   - **Prüfen:** `show ip bgp summary` zeigt alle Sessions Established. R1 pingt 203.0.113.1, R2 pingt 198.51.100.1.
2. **IPsec-Profil.** Lege auf R1 und R2 an: `crypto isakmp policy 10` (AES 256, SHA, pre-share, Gruppe 2), `crypto isakmp key LabKey123 address <Gegenstelle>`, `crypto ipsec transform-set TS esp-aes 256 esp-sha-hmac` mit `mode transport` und `crypto ipsec profile PROF` mit diesem Transform-Set.
   - **Prüfen:** `show crypto isakmp policy` zeigt die Policy 10 mit AES 256, und `show crypto ipsec transform-set` meldet für TS den Modus `Transport`.
   - **Denkfrage:** Warum reicht der Transport-Mode, wenn GRE ohnehin verpackt? Und was würdest du an der Policy in einem echten Netz ändern?
3. **GRE-Tunnel.** Lege `interface Tunnel0` an: IP 10.99.0.1/30 bzw. .2/30, `tunnel source GigabitEthernet0/0`, `tunnel destination <Gegenstelle>`, `ip mtu 1400` und `tunnel protection ipsec profile PROF`.
   - **Prüfen:** `show interfaces tunnel0` zeigt up/up, `show crypto isakmp sa` QM_IDLE. In `show crypto ipsec sa` steigen encaps und decaps.
4. **Routing im Tunnel.** Starte OSPF 1 auf Tunnel0 und dem Kunden-LAN (Gi0/1 passiv). Schütze den Tunnel mit `ip ospf authentication message-digest` und `ip ospf message-digest-key 1 md5 OspfKey`.
   - **Erst vorhersagen:** Welchen Weg zeigt ein Traceroute von H1 zu H2: über den ISP oder durch den Tunnel?
   - **Prüfen:** `show ip ospf neighbor` zeigt FULL über Tunnel0. H1 pingt H2. Ein Traceroute zeigt den Tunnel als Weg, nicht den ISP.
5. **Gastnetz mit VRF-Lite.** Lege auf R1 `ip vrf GUEST` mit `rd 65001:100` an. Binde Gi0/2 mit `ip vrf forwarding GUEST` ein und setze die IP-Adresse neu. Dahinter hängt H3.
   - **Erst vorhersagen:** Welche Netze enthält die Routing-Tabelle der VRF GUEST?
   - **Prüfen:** `show ip route vrf GUEST` enthält nur das Gast-Netz. H3 erreicht sein Gateway, aber weder 192.168.1.10 noch 10.99.0.2.
   - **Denkfrage:** Wie würdest du dem Gastnetz kontrolliert Zugang zum Internet geben?
   - **Prüfen:** Halte die Belege fest: `show ip bgp summary` mit einer Präfixzahl statt eines Zustands bei beiden Sessions, `show interfaces Tunnel0` up/up, `show ip ospf neighbor` mit FULL, Ping H1 → H2 erfolgreich, Ping von H3 erfolglos.
6. **Abnahme.** Beide BGP-Sessions Established, Tunnel0 up/up, OSPF-Nachbar FULL, H1 und H2 erreichen sich, H3 ist isoliert.
   - **Prüfen:** Halte die Belege fest: `show ip bgp summary` mit einer Präfixzahl statt eines Zustands bei beiden Sessions, `show interfaces Tunnel0` up/up, `show ip ospf neighbor` mit FULL, Ping H1 → H2 erfolgreich, Ping von H3 erfolglos.

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 2:** GRE setzt schon einen neuen äußeren IP-Header mit den Tunnel-Adressen davor. Der Tunnel-Mode würde einen weiteren IP-Header hinzufügen, also nur 20 Byte Ballast. In einem echten Netz würdest du statt SHA-1 und DH-Gruppe 2 mindestens SHA-256 und DH-Gruppe 14 nehmen, besser gleich IKEv2.
- **Zu 5:** Mit einer Default-Route in der VRF, deren Next-Hop in der globalen Tabelle liegt: `ip route vrf GUEST 0.0.0.0 0.0.0.0 <Next-Hop> global`. Für den Rückweg braucht die globale Tabelle eine Route ins Gastnetz, und meist NAT. Damit Gäste trotzdem nicht ins interne Netz kommen, sichert man den Übergang mit einer ACL oder Firewall ab.

</details>

## Teil B – Reparieren

Baue die Topologie wie oben (oder behalte deine aus Teil A), setze alle Geräte zurück (`erase startup-config`, `reload` bzw. neues Gerät) und füge dann die Dateien aus `repair/` ein. Es stecken **9 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann Layer für Layer eingrenzen, beheben und beweisen. Ändere nur, was kaputt ist.

Arbeitsfolge für den gemeinsamen Startstand: 1 → 2 → 3 → 4 → 5 → 7 → 6 → 8 → 9. Behalte die Reparaturen bei.

**Ticket 1:** Die eBGP-Sitzung R1–ISP kommt nicht zustande, der Ping zum Nachbarn geht. **Soll:** `show ip bgp summary` zeigt eine Präfixzahl. Auch 0 heißt, dass die Sitzung steht.

**Ticket 2:** R1 erreicht die Transportadresse 203.0.113.1 von R2 nicht. **Soll:** R1 lernt 203.0.113.0/30 per BGP.

**Ticket 3:** R2 erreicht 198.51.100.1 nicht, obwohl R1 das Netz an den ISP ankündigt. **Soll:** R2 lernt 198.51.100.0/30 per BGP.

**Ticket 4:** Beide Transportadressen sind erreichbar, über Tunnel0 fließt aber nichts. **Soll:** R1 und R2 verhandeln miteinander. Zum Abschluss kommt IKE erst mit Ticket 5.

**Ticket 5:** IKE zwischen R1 und R2 kommt nicht zum Abschluss. **Soll:** `QM_IDLE`, und Pings gehen durch den Tunnel.

**Ticket 6:** Der OSPF-Nachbar bleibt in `EXSTART` oder `EXCHANGE` hängen. **Soll:** Er erreicht `FULL`.

**Ticket 7:** Pings gehen durch den Tunnel, es erscheint aber kein OSPF-Nachbar. **Soll:** Der Nachbar steht in der Tabelle. `FULL` wird er erst nach Ticket 6.

**Ticket 8:** Der OSPF-Nachbar ist `FULL`, H1 erreicht H2 trotzdem nicht. **Soll:** Der Ping von H1 zu H2 geht.

**Ticket 9:** Der Gast H3 erreicht H1. **Soll:** H3 erreicht sein eigenes Gateway, der Ping zu H1 scheitert.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Die eBGP-Session zwischen R1 und ISP kommt nicht zustande, obwohl R1 den ISP-Nachbarn 198.51.100.2 anpingen kann. **Nachweis:** `show ip bgp summary` zeigt danach eine Präfixzahl statt eines Zustands. Auch 0 bedeutet eine aufgebaute Sitzung.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

R1 lernt das Transportnetz von R2 nicht (`show ip bgp` ohne 203.0.113.0/30), R1 erreicht 203.0.113.1 nicht, der Tunnel kommt von R1 aus nicht hoch.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

R2 erreicht 198.51.100.1 nicht: Im BGP-Table von R2 fehlt 198.51.100.0/30, obwohl R1 es in seinen advertised-routes zum ISP führt.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

Nach der Underlay-Korrektur ist Tunnel0 auf R1 `up/up`, aber R2 sieht keinen Tunnel-Verkehr und `show crypto isakmp sa` ist leer.

</details>

<details><summary>Hinweis zu Ticket 5</summary>

`show crypto isakmp sa` bleibt in `MM_KEY_EXCH`/`MM_NO_STATE`, der OSPF-Nachbar fehlt, Pings durch den Tunnel scheitern.

</details>

<details><summary>Hinweis zu Ticket 6</summary>

Nach der Authentisierungskorrektur bleibt der OSPF-Nachbar in `EXSTART`/`EXCHANGE` hängen (`%OSPF-5-ADJCHG` wechselt, `Neighbor ... stuck`).

</details>

<details><summary>Hinweis zu Ticket 7</summary>

Nach der IPsec-Korrektur kommt kein OSPF-Nachbar hoch; das Log meldet `%OSPF-4-ERRRCV: Received invalid packet: Mismatch Authentication Key`.

</details>

<details><summary>Hinweis zu Ticket 8</summary>

OSPF-Nachbar `FULL`, aber H1 erreicht H2 nicht; R1 hat keine Route nach 192.168.2.0/24.

</details>

<details><summary>Hinweis zu Ticket 9</summary>

H3 (Gast) kann H1 erreichen. Nach der Reparatur soll H3 sein eigenes Gateway erreichen, der Ping zu H1 muss scheitern. `show ip route vrf GUEST` ist leer, die Gast-LAN liegt in der globalen Routing-Tabelle.

</details>

## Verifikation
```
show ip bgp summary           show ip bgp
show crypto isakmp sa         show crypto ipsec sa | include encaps|decaps
show interfaces tunnel0       show ip ospf neighbor
show ip route                 show ip route vrf GUEST
ping 192.168.2.10 source 192.168.1.1
```

| Befehl | Das solltest du sehen |
|---|---|
| `show ip bgp` | R1 lernt 203.0.113.0/30, R2 lernt 198.51.100.0/30 |
| `show crypto isakmp sa` | QM_IDLE |
| `show ip ospf neighbor` | FULL über Tunnel0 |
| `show ip route` auf R1 | 192.168.2.0/24 per OSPF über Tunnel0 |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Tunnel0 ist up/up, aber die OSPF-Nachbarschaft bleibt in INIT. Welche Ursachen kommen in Frage?
<details><summary>Antwort</summary>

**Hellos kommen nur in eine Richtung an.** INIT heißt: Der Router empfängt Hellos, findet seine eigene Router-ID darin aber nicht. Der Nachbar hört ihn also nicht. Ursachen: Der Tunnel trägt nur in eine Richtung (IPsec-Mismatch, ACL, Rückroute) oder OSPF-Parameter passen nicht (Authentisierung, Netztyp).

</details>

2. Warum ist `network 198.51.100.0 mask 255.255.255.252` im BGP wirkungslos, wenn das Interface heruntergefahren ist?
<details><summary>Antwort</summary>

**Weil BGP nur Präfixe ankündigt, die genau so in der Routing-Tabelle stehen.** Ist das Interface down, fehlt die verbundene Route. Dann erzeugt das `network`-Statement keine Ankündigung.

</details>

3. Was ist der Unterschied zwischen VRF-Lite und MPLS-L3VPN?
<details><summary>Antwort</summary>

**VRF-Lite trennt nur lokal, MPLS-L3VPN transportiert die Trennung durchs Netz.** Bei VRF-Lite hat jedes Gerät eigene Tabellen, und jede VRF braucht eigene Interfaces bis zum Nachbarn. MPLS-L3VPN überträgt die VRF-Routen zwischen den PE-Routern per MP-BGP mit Route Distinguisher, Route Target und Labels.

</details>

4. Warum setzt man bei GRE über IPsec `ip tcp adjust-mss`, und welcher Wert passt zu `ip mtu 1400`?
<details><summary>Antwort</summary>

**Damit TCP-Segmente gar nicht erst zu groß werden.** Die MSS ist die MTU minus 40 Byte für IP- und TCP-Header, also 1360. Der Router schreibt den Wert in die SYN-Pakete. Beide Endpunkte senden danach kleinere Segmente, und nichts muss fragmentiert werden.

</details>

## Prüfungsbezug
- Ein GRE-Tunnel ohne Keepalive bleibt up/up, solange das Quell-Interface up ist, auch wenn die Gegenstelle fehlt.
- Ist das Tunnelziel im Underlay nicht erreichbar, geht der Tunnel auf up/down.
- OSPF über einen Tunnel hängt in EXSTART, wenn die MTU auf beiden Seiten verschieden ist.
- IPsec: Phase 1 (Policy, PSK) und Phase 2 (Transform-Set, Profil) müssen auf beiden Seiten passen.
- eBGP: erst AS-Nummer, Nachbaradresse und Filter prüfen, dann das `network`-Statement (muss exakt in der Routing-Tabelle stehen).

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
