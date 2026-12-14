# Fehlerliste – Lab 30 – Capstone: Routing-Fehlersuche (OSPF, EIGRP, BGP, Redistribution)

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** Kein BGP: R1 hat keine Default-Route, R2/R3/R4 erreichen 203.0.113.1 nicht.
- **So findest du es:** Das Log auf R1 meldet „peer in wrong AS“. `show ip bgp summary` nennt beim Provider eine falsche AS.
- **Ursache:** Falsche AS-Nummer des Providers auf R1.
- **Fix:** `remote-as 65000`.
- **Eingebaut:**

```diff
-  neighbor 198.51.100.2 remote-as 65000
+  neighbor 198.51.100.2 remote-as 65010
```

## Ticket 2 (R1)

- **Symptom:** BGP steht und R1 hat eine Default-Route. Auf R2 fehlt die externe OSPF-Default von R1. R3 kann nach Reparatur der Stub-Nachbarschaft bereits eine Inter-Area-Default von R2 haben.
- **So findest du es:** `show ip route 0.0.0.0` auf R2 meldet „Network not in table“. `show running-config | section router ospf` auf R1 zeigt kein `default-information originate`.
- **Ursache:** R1 gibt die Default nicht in OSPF weiter.
- **Fix:** `default-information originate` unter `router ospf 1` auf R1.
- **Eingebaut:**

```diff
-  default-information originate
```

## Ticket 3 (R2)

- **Symptom:** R2 und R3 bilden keine Nachbarschaft; Mismatched Stub/Transit-Option im Debug.
- **So findest du es:** `debug ip ospf adj` meldet „mismatched Stub/Transit area option bit“. `show ip ospf` auf R2 führt Area 1 nicht als Stub.
- **Ursache:** Area 1 ist nur auf R3 als Stub definiert.
- **Fix:** `area 1 stub` auf R2.
- **Eingebaut:**

```diff
-  area 1 stub
```

## Ticket 4 (R2)

- **Symptom:** Auf R1 in Area 0 fehlt 172.20.4.0/24 als externe OSPF-Route. Prüfe nach dem Fix dort die Type-5-LSA. Auf R3 in der Stub-Area bleibt sie aus; der Rückweg läuft über die Inter-Area-Default von R2.
- **So findest du es:** `show ip ospf database external` auf R1 enthält 172.20.4.0 nicht. Vergleiche die EIGRP-Routen von R2 mit den externen LSAs.
- **Ursache:** R2 speist die EIGRP-Netze nicht in OSPF ein.
- **Fix:** Unter `router ospf 1` den Befehl `redistribute eigrp 100 subnets` ergänzen.
- **Eingebaut:**

```diff
-  redistribute eigrp 100 subnets
+  ! Redistribution fehlt
```

## Ticket 5 (R2)

- **Symptom:** Auf R4 fehlen die OSPF-Routen (R3-Loopback, 10.0.12.0/30); nur die statische Default erreicht R2.
- **So findest du es:** `show ip route` auf R4 enthält keine OSPF-Netze. `show ip eigrp topology` auf R2 zeigt sie ohne gültige Metrik, weil die Seed-Metrik fehlt.
- **Ursache:** Ohne Seed-Metrik übernimmt EIGRP die OSPF-Routen nicht.
- **Fix:** Metrik angeben (`metric 10000 100 255 1 1500`).
- **Eingebaut:**

```diff
-  redistribute ospf 1 metric 10000 100 255 1 1500
+  redistribute ospf 1
```

## Ticket 6 (R4)

- **Symptom:** R4 erreicht 203.0.113.1 trotz statischer Default-Route nicht. Teste mit Quelle Loopback10. Prüfe, ob der erste Hop wirklich R2 ist. Wiederhole den Test nach der Reparatur mit derselben Quelle.
- **So findest du es:** `show ip route 0.0.0.0` auf R4 zeigt `directly connected, via Loopback10`. Die Pakete verlassen R4 also nie Richtung R2.
- **Ursache:** Die statische Default zeigt auf das falsche Ausgangs-Interface. Eine Loopback leitet nichts weiter, R4 verwirft die Pakete. Weil die statische Route Distanz 1 hat, verdrängt sie auch eine Default, die per EIGRP kommt.
- **Fix:** `no ip route 0.0.0.0 0.0.0.0 Loopback10`, dann `ip route 0.0.0.0 0.0.0.0 10.0.24.1` (R2).
- **Eingebaut:**

```diff
- ip route 0.0.0.0 0.0.0.0 10.0.24.1
+ ip route 0.0.0.0 0.0.0.0 Loopback10
```

## Ticket 7 (R3)

- **Symptom:** Das Netz 192.168.3.0/24 fehlt auf R1/R2, Pings von R3-Lo10 ins Internet scheitern am Rückweg.
- **So findest du es:** `show ip route 192.168.3.0` auf R2 findet nichts. `show ip ospf interface brief` auf R3 listet Lo10 nicht.
- **Ursache:** R3 nimmt Lo10 nicht in OSPF auf.
- **Fix:** `network 192.168.3.0 0.0.0.255 area 1` auf R3.
- **Eingebaut:**

```diff
-  network 192.168.3.0 0.0.0.255 area 1
```

## Ticket 8 (ISP)

- **Symptom:** Pings aus den 10er-Netzen an 203.0.113.1 scheitern, obwohl das interne Routing stimmt. Vergleiche auf R2 die Traceroute mit Quelle Loopback0 und auf dem ISP den Rückweg zu dieser Quelle.
- **So findest du es:** `show ip route 10.0.0.0` auf dem ISP findet nichts, obwohl `show run | include ip route` die Route enthält. Ihr Next-Hop 198.51.100.5 liegt in keinem angeschlossenen Netz.
- **Ursache:** Tippfehler im Next-Hop der Rückroute (198.51.100.5 statt .1). Ein Next-Hop, den der Router nicht auflösen kann, macht die statische Route ungültig, sie landet nicht in der Routing-Tabelle.
- **Fix:** Next-Hop 198.51.100.1 (R1).
- **Eingebaut:**

```diff
- ip route 10.0.0.0 255.0.0.0 198.51.100.1
+ ip route 10.0.0.0 255.0.0.0 198.51.100.5
```

