# Lab 30 – Capstone: Routing-Fehlersuche (OSPF, EIGRP, BGP, Redistribution)

**Dauer:** 150 min · **Niveau:** schwer

Ein Unternehmensnetz mit OSPF (Area 0 und Stub-Area 1), einem EIGRP-Standort, eBGP zum Provider und Default-Route-Weitergabe. Acht Fehler quer durch alle Protokolle, teils voneinander verdeckt: Die Aufgabe ist reine Fehlersuche, wie in der Prüfung.

**Lernziele:** Nach diesem Lab kannst du …

- Ein Netz mit BGP, OSPF (inklusive Stub-Area), EIGRP und Redistribution durchgängig verfolgen.
- Hinweg und Rückweg getrennt prüfen.
- Unter Zeitdruck Fehler in der richtigen Reihenfolge abarbeiten.

| ENCOR-Ziel (`Ziel::…`) | Thema |
|---|---|
| 3.2.a | EIGRP und OSPF vergleichen |
| 3.2.b | OSPFv2 und OSPFv3 |
| 3.2.c | Direktes eBGP |

**So arbeitest du:** Teil A = Bauen, Teil B = Reparieren, Teil C = Üben. Die Konfigurationsdateien liegen in `build/` (Ausgangszustand zum Einfügen in die CLI), `repair/` (fertig gebaut, mit Fehlern) und `solutions/` (Musterlösung und Fehlerliste, erst nach eigenem Versuch öffnen). Anleitung zum Einfügen: siehe [Arbeiten mit den Dateien](../README.md#arbeiten-mit-den-dateien).

## Topologie

```mermaid
graph LR
  n0["ISP<br/>2911"]
  n1["R1<br/>2911"]
  n2["R2<br/>2911"]
  n3["R3<br/>2911"]
  n4["R4<br/>2911"]
  n1 ---|"Gi0/0 ↔ Gi0/0"| n0
  n1 ---|"Gi0/1 ↔ Gi0/0"| n2
  n2 ---|"Gi0/1 ↔ Gi0/0"| n3
  n2 ---|"Gi0/2 ↔ Gi0/0"| n4
```

**Entwurfsskizze (aus dem CML-Lab; Portnamen der Switches siehe Verkabelungstabelle):**

```
   ISP (65000, Lo10 203.0.113.0/24)
     │ 198.51.100.0/30
     R1 (AS 65001, OSPF ASBR, default-originate)
     │ 10.0.12.0/30 (Area 0)
     R2 (ABR + ASBR zu EIGRP)
  Gi0/1 /      \ Gi0/2
 10.0.23.0/30   10.0.24.0/30
 R3 (Area 1 stub)   R4 (EIGRP 100, Lo10 172.20.4.0/24)
 Lo10 192.168.3.0/24
```

### Geräte

| Gerät | Modell in Packet Tracer | Rolle |
|---|---|---|
| ISP | 2911 | Router |
| R1 | 2911 | Router |
| R2 | 2911 | Router |
| R3 | 2911 | Router |
| R4 | 2911 | Router |

### Verkabelung

| Von | Port | Nach | Port | Kabel |
|---|---|---|---|---|
| R1 | Gi0/0 | ISP | Gi0/0 | Copper Cross-Over |
| R1 | Gi0/1 | R2 | Gi0/0 | Copper Cross-Over |
| R2 | Gi0/1 | R3 | Gi0/0 | Copper Cross-Over |
| R2 | Gi0/2 | R4 | Gi0/0 | Copper Cross-Over |

### Adressplan (Ausgangszustand)

| Gerät | Interface | Adresse | Maske | Gateway | DNS |
|---|---|---|---|---|---|
| ISP | Loopback0 | 2.2.2.2 | 255.255.255.255 | | |
| ISP | Loopback10 | 203.0.113.1 | 255.255.255.0 | | |
| ISP | Gi0/0 | 198.51.100.2 | 255.255.255.252 | | |
| R1 | Loopback0 | 10.255.0.1 | 255.255.255.255 | | |
| R1 | Gi0/0 | 198.51.100.1 | 255.255.255.252 | | |
| R1 | Gi0/1 | 10.0.12.1 | 255.255.255.252 | | |
| R2 | Loopback0 | 10.255.0.2 | 255.255.255.255 | | |
| R2 | Gi0/0 | 10.0.12.2 | 255.255.255.252 | | |
| R2 | Gi0/1 | 10.0.23.1 | 255.255.255.252 | | |
| R2 | Gi0/2 | 10.0.24.1 | 255.255.255.252 | | |
| R3 | Loopback0 | 10.255.0.3 | 255.255.255.255 | | |
| R3 | Loopback10 | 192.168.3.1 | 255.255.255.0 | | |
| R3 | Gi0/0 | 10.0.23.2 | 255.255.255.252 | | |
| R4 | Loopback0 | 10.255.0.4 | 255.255.255.255 | | |
| R4 | Loopback10 | 172.20.4.1 | 255.255.255.0 | | |
| R4 | Gi0/0 | 10.0.24.2 | 255.255.255.252 | | |

| Link | Netz |
|---|---|
| ISP Gi0/0 – R1 Gi0/0 | 198.51.100.0/30 (ISP .2, R1 .1), eBGP |
| R1 Gi0/1 – R2 Gi0/0 | 10.0.12.0/30 (.1/.2), OSPF Area 0 |
| R2 Gi0/1 – R3 Gi0/0 | 10.0.23.0/30 (.1/.2), OSPF Area 1 (Stub) |
| R2 Gi0/2 – R4 Gi0/0 | 10.0.24.0/30 (.1/.2), EIGRP 100 |

Loopback0: R1 10.255.0.1, R2 .2, R3 .3 (Area 1), R4 .4 (EIGRP). R3 Lo10 192.168.3.1/24, R4 Lo10 172.20.4.1/24, ISP Lo10 203.0.113.1/24. **Soll:** Alle internen Netze erreichen 203.0.113.1 über eine Default-Route (aus BGP in OSPF, R4 per statischer Default auf R2); R4s Netz ist in OSPF sichtbar; der ISP hat statische Rückrouten für die internen Netze.
> **Packet-Tracer-Hinweis:** **Eignung: geeignet.** Alle verwendeten Funktionen gibt es in Packet Tracer; Ausgabeformate einzelner `show`-Befehle weichen leicht ab.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter.

Dieses Lab ist vor allem zum Reparieren gedacht. Wenn du es selbst baust, gehe von außen nach innen vor: Provider, OSPF, EIGRP, dann die Verbindung dazwischen.

1. **Provider.** Baue eBGP zwischen R1 (AS 65001) und ISP (AS 65000) auf. Der ISP schickt mit `neighbor 198.51.100.1 default-originate` eine Default-Route und kündigt 203.0.113.0/24 an. Für den Rückweg bekommt der ISP statische Routen zu 10.0.0.0/8, 172.20.0.0/16 und 192.168.0.0/16, alle über R1.
   - **Prüfen:** `show ip bgp summary` auf R1 zeigt den ISP Established. `show ip route` auf R1 enthält `B* 0.0.0.0/0`.
2. **OSPF.** Area 0 zwischen R1 und R2, Area 1 als Stub zwischen R2 und R3 (`area 1 stub` auf beiden). R1 gibt die Default-Route mit `default-information originate` in OSPF weiter. Die Loopbacks von R3 bekommen `ip ospf network point-to-point`.
   - **Erst vorhersagen:** Welche Default-Route mit welchem Code sieht R3 in der Stub-Area?
   - **Prüfen:** R2 hat `O*E2 0.0.0.0/0`, R3 eine Default-Route `O*IA` vom ABR.
3. **EIGRP-Standort.** Starte EIGRP 100 auf R2 und R4 für den Link und Lo10 von R4, mit `no auto-summary`. R4 bekommt `ip route 0.0.0.0 0.0.0.0 10.0.24.1`.
   - **Prüfen:** `show ip eigrp neighbors` zeigt R2 und R4 als Nachbarn.
4. **Redistribution.** Setze auf R2 `redistribute eigrp 100 subnets` unter OSPF und `redistribute ospf 1 metric 10000 100 255 1 1500` unter EIGRP.
   - **Erst vorhersagen:** Mit welchem Code erscheinen die OSPF-Netze auf R4?
   - **Prüfen:** R1 sieht `O E2 172.20.4.0/24`, R4 sieht die OSPF-Netze als `D EX`.
   - **Denkfrage:** Warum braucht es hier keine Tags?
5. **Abnahme.** Pinge von R3 und R4 mit `ping 203.0.113.1 source Loopback10`. Prüfe `show ip route` auf allen Routern.
   - **Prüfen:** Beide Pings klappen. Du findest die Codes `B`, `O*E2`, `O IA`, `O E2` und `D EX`.

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 4:** Es gibt nur einen Punkt, an dem Routen zwischen OSPF und EIGRP wechseln. Eine Route kann nicht über einen zweiten Punkt in ihre Ursprungsdomäne zurückfließen. Tags braucht man erst bei zwei oder mehr Punkten (siehe Lab 27).

</details>

## Teil B – Reparieren

Baue die Topologie wie oben (oder behalte deine aus Teil A), setze alle Geräte zurück (`erase startup-config`, `reload` bzw. neues Gerät) und füge dann die Dateien aus `repair/` ein. Es stecken **8 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann Layer für Layer eingrenzen, beheben und beweisen. Ändere nur, was kaputt ist.

Arbeitsfolge für den gemeinsamen Startstand: 1 → 3 → 2 → 4 → 7 → 5 → 6 → 8. Behalte die Reparaturen bei.

**Ticket 1:** R1 hat keine Default-Route, niemand erreicht 203.0.113.1. **Soll:** R1 lernt die Default-Route per BGP und erreicht 203.0.113.1 mit Quelle 198.51.100.1.

**Ticket 2:** R1 hat eine Default-Route, R2 nicht. **Soll:** R2 lernt sie als externe OSPF-Route.

**Ticket 3:** R2 und R3 werden keine OSPF-Nachbarn. **Soll:** Die Nachbarschaft steht.

**Ticket 4:** Auf R1 in Area 0 fehlt 172.20.4.0/24 als externe OSPF-Route. Auf R3 in der Stub-Area bleibt sie auch danach aus, dort läuft der Rückweg über die Default-Route von R2. **Nachweis:** Auf R1 die Type-5-LSA für das Netz.

**Ticket 5:** R4 kennt keine Netze aus dem OSPF-Teil. **Soll:** 10.0.12.0/30 und die Loopback von R3 stehen in der Tabelle.

**Ticket 6:** R4 erreicht 203.0.113.1 trotz Default-Route nicht. **Soll:** Mit Quelle Loopback10 ist R2 der erste Hop.

**Ticket 7:** R1 und R2 kennen das Netz 192.168.3.0/24 nicht. **Soll:** Beide lernen es per OSPF.

**Ticket 8:** Das interne Routing stimmt, Pings aus den 10er-Netzen an 203.0.113.1 scheitern trotzdem. **Soll:** R2 erreicht 203.0.113.1 mit Quelle Loopback0.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Kein BGP: R1 hat keine Default-Route, R2/R3/R4 erreichen 203.0.113.1 nicht.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

BGP steht und R1 hat eine Default-Route. Auf R2 fehlt die externe OSPF-Default von R1. R3 kann nach Reparatur der Stub-Nachbarschaft bereits eine Inter-Area-Default von R2 haben.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

R2 und R3 bilden keine Nachbarschaft; Mismatched Stub/Transit-Option im Debug.

</details>

<details><summary>Hinweis zu Ticket 5</summary>

Auf R4 fehlen die OSPF-Routen (R3-Loopback, 10.0.12.0/30); nur die statische Default erreicht R2.

</details>

<details><summary>Hinweis zu Ticket 6</summary>

R4 erreicht 203.0.113.1 nicht, schon der erste Hop im Traceroute bleibt stumm. Die Default-Route steht aber in `show ip route`.

</details>

<details><summary>Hinweis zu Ticket 7</summary>

Das Netz 192.168.3.0/24 fehlt auf R1/R2, Pings von R3-Lo10 ins Internet scheitern am Rückweg.

</details>

<details><summary>Hinweis zu Ticket 8</summary>

Pings aus den 10er-Netzen an 203.0.113.1 scheitern auf dem Rückweg, obwohl das Routing intern stimmt. Der Traceroute zeigt den Hinweg bis zum ISP.

</details>

## Verifikation
```
show ip bgp summary           show ip route bgp
show ip ospf neighbor         show ip route ospf
show ip eigrp neighbors       show ip route eigrp
ping 203.0.113.1 source Loopback10
```

| Befehl | Das solltest du sehen |
|---|---|
| `show ip bgp summary` auf R1 | ISP Established |
| `show ip route` auf R2 und R3 | eine Default-Route (`O*E2` bzw. `O*IA`) |
| `show ip route ospf` auf R1 | `O E2 172.20.4.0/24` |
| Ping von R3 und R4 an 203.0.113.1 | erfolgreich |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. Alle OSPF-Nachbarschaften sind `FULL`, aber R3 hat keine Default-Route. Prüfpunkte in Reihenfolge?
<details><summary>Antwort</summary>

**Den Weg der Default-Route verfolgen: BGP, dann OSPF, dann Stub.** Auf R1: `show ip route 0.0.0.0` (kommt die Default per BGP?) und ob `default-information originate` gesetzt ist. Auf R2: Steht die Default als `O*E2` in der Tabelle? Ist Area 1 auf beiden Seiten `stub`? Dann erzeugt der ABR die Default für R3.

</details>

2. Ping R4-Loopback → 203.0.113.1 scheitert, `traceroute` endet an R1. Wo liegt vermutlich das Problem?
<details><summary>Antwort</summary>

**Hinter R1, und zwar wahrscheinlich auf dem Rückweg.** Bis R1 ist der Hinweg da. Entweder fehlt die BGP-Default auf R1, oder der ISP kennt 172.20.0.0/16 nicht und schickt die Antwort nicht zurück. Prüfe `show ip route` auf dem ISP.

</details>

3. Warum ist die Redistribution an einem Punkt hier ohne Tags ungefährlich?
<details><summary>Antwort</summary>

**Weil es nur einen Punkt zwischen den Domänen gibt.** Eine Route kann nicht über einen zweiten Punkt zurückfließen. Erst bei zwei Redistributionspunkten braucht man Tags oder Filter (siehe Lab 27).

</details>

4. Warum braucht R1 `default-information originate`, obwohl er die Default-Route schon per BGP hat?
<details><summary>Antwort</summary>

**OSPF verteilt eine Default-Route nicht von selbst.** Erst `default-information originate` lässt R1 ein Typ-5-LSA für 0.0.0.0/0 erzeugen, und zwar nur, solange er selbst eine Default-Route in der Routingtabelle hat. Mit dem Zusatz `always` würde er sie auch ohne eigene Default-Route ankündigen.

</details>

## Prüfungsbezug
- Vorgehen bei Routing-Fehlern: erst die Nachbarschaft (Zustand bei OSPF, EIGRP, BGP), dann die Routen (welcher Code, welche Distanz), dann die Weiterleitung (Next-Hop, Rückweg).
- Bei Redistribution immer die Metrik (EIGRP: fünf Werte) und `subnets` prüfen.
- In OSPF kommt eine Default-Route nur mit `default-information originate`. In Stub-Areas erzeugt der ABR sie selbst.
- Ein Ping braucht Hin- und Rückweg.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
