# Fehlerliste – Lab 24 – Capstone: WAN, eBGP und IPsec-Overlay, Fehlersuche

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** Die BGP-Session R1–ISP kommt nicht hoch (`Idle`/`Active`), im Log steht `%BGP-3-NOTIFICATION: sent to neighbor 198.51.100.2 2/2 (peer in wrong AS)`.
- **So findest du es:** Das Log zeigt `peer in wrong AS`. `show ip bgp summary` auf R1 nennt beim ISP-Nachbarn eine andere AS als die echte.
- **Ursache:** Auf R1 ist der Nachbar-AS mit 65010 statt 65000 konfiguriert.
- **Fix:** `neighbor 198.51.100.2 remote-as 65000`.
- **Eingebaut:**

```diff
-  neighbor 198.51.100.2 remote-as 65000
+  neighbor 198.51.100.2 remote-as 65010
```

## Ticket 2 (R2)

- **Symptom:** R1 lernt das Transportnetz von R2 nicht (`show ip bgp` ohne 203.0.113.0/30), R1 erreicht 203.0.113.1 nicht, der Tunnel kommt von R1 aus nicht hoch.
- **So findest du es:** `show ip bgp` auf R1 enthält 203.0.113.0/30 nicht. `show running-config | section router bgp` auf R2 zeigt kein `network`-Statement dafür.
- **Ursache:** R2 kündigt sein Transportnetz nicht an: `network 203.0.113.0 mask 255.255.255.252` fehlt.
- **Fix:** `network`-Statement unter `router bgp 65002` ergänzen.
- **Eingebaut:**

```diff
-  network 203.0.113.0 mask 255.255.255.252
```

## Ticket 3 (ISP)

- **Symptom:** R2 erreicht 198.51.100.1 nicht: Im BGP-Table von R2 fehlt 198.51.100.0/30, obwohl R1 es ankündigt. Auf R1 steht der Präfix in den advertised-routes zum ISP. Vergleiche ihn mit der Eingangsfilterung und dem BGP-Eintrag auf ISP.
- **So findest du es:** Auf R1 muss `show ip bgp neighbors 198.51.100.2 advertised-routes` das /30 zeigen. Prüfe auf ISP `show ip prefix-list FROM-R1` und `show ip bgp 198.51.100.0`. Eine Connected-Route am ISP beweist keine BGP-Annahme.
- **Ursache:** Die eingehende Prefix-Liste des ISP für R1 erlaubt den falschen Prefix (198.51.100.4/30): R1s Ankündigung wird verworfen.
- **Fix:** Prefix-Liste auf `198.51.100.0/30` korrigieren und `clear ip bgp 198.51.100.1 soft in`.
- **Eingebaut:**

```diff
- ip prefix-list FROM-R1 seq 5 permit 198.51.100.0/30
+ ip prefix-list FROM-R1 seq 5 permit 198.51.100.4/30
```

## Ticket 4 (R1)

- **Symptom:** Beide Transportadressen sind erreichbar. Über Tunnel0 fließen keine Nutzdaten. Vergleiche bei R1 und R2 die Tunnelziele mit den physischen Gegenstellen. Halte Line Protocol, IKE-Zustand und IPsec-Zähler getrennt fest. Prüfe nach der Korrektur erneut, bevor du Ticket 5 bearbeitest.
- **So findest du es:** `show interfaces Tunnel0` auf R1 zeigt als Ziel die Adresse des ISP, nicht die von R2.
- **Ursache:** Die Tunnel-Destination auf R1 zeigt auf die Adresse des ISP statt auf R2: Die konfigurierte Gegenstelle passt nicht zum Tunnelpartner. R2 kann unabhängig davon bereits IKE-Verhandlungen in Richtung R1 starten.
- **Fix:** `tunnel destination 203.0.113.1`.
- **Eingebaut:**

```diff
-  tunnel destination 203.0.113.1
+  tunnel destination 203.0.113.2
```

## Ticket 5 (R2)

- **Symptom:** `show crypto isakmp sa` bleibt in `MM_KEY_EXCH`/`MM_NO_STATE`, der OSPF-Nachbar fehlt, Pings durch den Tunnel scheitern.
- **So findest du es:** `show crypto isakmp sa` bleibt in MM_KEY_EXCH oder MM_NO_STATE. `debug crypto isakmp` meldet einen Fehler bei der Authentisierung.
- **Ursache:** Der Pre-shared Key auf R2 weicht von R1 ab (LabKey321 vs. LabKey123): Phase 1 scheitert bei der Authentifizierung.
- **Fix:** PSK auf beiden Seiten angleichen.
- **Eingebaut:**

```diff
- crypto isakmp key LabKey123 address 198.51.100.1
+ crypto isakmp key LabKey321 address 198.51.100.1
```

## Ticket 6 (R2)

- **Symptom:** Nach der Authentisierungskorrektur bleibt der OSPF-Nachbar in `EXSTART`/`EXCHANGE` hängen (`%OSPF-5-ADJCHG` wechselt, `Neighbor ... stuck`).
- **So findest du es:** `show ip ospf neighbor` zeigt EXSTART oder EXCHANGE. `show ip interface Tunnel0 | include MTU` zeigt auf R1 1400 und auf R2 einen größeren Wert (hier 1434 mit aktivem IPsec).
- **Ursache:** MTU-Mismatch: R1 hat Tunnel-MTU 1400, R2 einen höheren automatisch ermittelten Wert: OSPF verwirft die DBD-Pakete.
- **Fix:** `ip mtu 1400` auf Tunnel0 von R2.
- **Eingebaut:**

```diff
-  ip mtu 1400
```

## Ticket 7 (R2)

- **Symptom:** Nach der IPsec-Korrektur funktioniert der Ping durch den Tunnel, aber es erscheint kein OSPF-Nachbar. Vergleiche die OSPF-Authentisierung auf beiden Seiten. Prüfe nach der Reparatur den neuen Zustand in der Nachbartabelle.
- **So findest du es:** `show ip ospf interface Tunnel0` zeigt auf beiden Seiten MD5, die Keys vergleichst du in der Konfiguration.
- **Ursache:** Der MD5-Key auf R2 weicht ab: OSPF verwirft jedes Paket.
- **Fix:** Gleichen Key `OspfKey` auf beiden Seiten setzen.
- **Eingebaut:**

```diff
-  ip ospf message-digest-key 1 md5 OspfKey
+  ip ospf message-digest-key 1 md5 OspfKey2
```

## Ticket 8 (R2)

- **Symptom:** OSPF-Nachbar `FULL`, aber H1 erreicht H2 nicht; R1 hat keine Route nach 192.168.2.0/24.
- **So findest du es:** `show ip route 192.168.2.0` auf R1 findet nichts. `show ip ospf interface brief` auf R2 listet das LAN nicht.
- **Ursache:** R2 bindet sein LAN nicht in OSPF ein: Das Netz wird nicht angekündigt.
- **Fix:** `network 192.168.2.0 0.0.0.255 area 0` unter `router ospf 1` auf R2.
- **Eingebaut:**

```diff
-  network 192.168.2.0 0.0.0.255 area 0
```

## Ticket 9 (R1)

- **Symptom:** H3 (Gast) kann H1 erreichen. Nach der Reparatur soll H3 sein eigenes Gateway erreichen, der Ping zu H1 muss scheitern. `show ip route vrf GUEST` ist leer, die Gast-LAN liegt in der globalen Routing-Tabelle.
- **So findest du es:** `show ip vrf interfaces` auf R1 listet Gi0/2 nicht unter GUEST.
- **Ursache:** Gi0/2 gehört nicht zum VRF GUEST: Es gibt keine Isolation, das Interface nutzt die globale Tabelle.
- **Fix:** `ip vrf forwarding GUEST` am Interface, danach IP neu setzen.
- **Eingebaut:**

```diff
-  ip vrf forwarding GUEST
```

