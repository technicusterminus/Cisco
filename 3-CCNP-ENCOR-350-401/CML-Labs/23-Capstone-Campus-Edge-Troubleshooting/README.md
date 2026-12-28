# Lab 23 – Capstone: Campus und Edge, Fehlersuche im Gesamtnetz

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 23` starten.

**Erster Durchgang:** Importiere `topology-repair.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Öffne SW1 und führe `show etherchannel summary` aus. Notiere, welche Ports tatsächlich gebündelt sind. Beginne dann mit der Arbeitsfolge im Reparatur-Guide.

**Vor der Fehlersuche in CML** prüfe auf R1 und R2 mit `show ip interface brief` den Elternport `Gi0/0`. Meldet IOSv dort `administratively down`, aktiviere ihn mit `no shutdown` im Interface-Modus. Warte auf `up/up`, bevor du die VLAN-Subinterfaces prüfst.

**Dauer:** 150 min · **Niveau:** schwer · **Nodes:** 2× iosvl2, 6× iosv

Ein komplettes kleines Campus-Netz mit Internet-Edge: Access-Switch mit EtherChannel, Distribution-Router mit HSRP, OSPF, NAT, ACL, NTP und SSH. Der Schwerpunkt liegt auf der Reparatur: Zehn Fehler aus allen Schichten, teils voneinander verdeckt, wie in einem echten Troubleshooting-Ticket der Prüfung.

**Lernziele:** Nach diesem Lab kannst du …

- Ein Campus-Netz mit Layer 2, HSRP, OSPF, NAT und ACLs als Ganzes lesen.
- Fehler systematisch von unten nach oben eingrenzen: erst Layer 2, dann Gateway, dann Routing, dann Dienste.
- Mehrere Fehler lösen, bei denen einer den nächsten verdeckt.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.1.a` | 802.1Q und Trunks | 31 |
| `Ziel::3.1.b` | EtherChannel | 34 |
| `Ziel::3.1.c` | RSTP, MST und Schutzfunktionen | 65 |
| `Ziel::3.2.b` | OSPFv2 und OSPFv3 | 86 |
| `Ziel::3.3.a` | NTP und PTP | 32 |
| `Ziel::3.3.b` | NAT und PAT | 29 |
| `Ziel::3.3.c` | HSRP und VRRP | 30 |
| `Ziel::5.1.a` | Lines und lokale Anmeldung | 27 |
| `Ziel::5.2.a` | ACLs | 52 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
                          ISP (8.8.8.8)
                             │ 203.0.113.0/30
                           EDGE (NAT, NTP-Master, Lo0 10.255.0.3)
                     Gi0/0 /          \ Gi0/1
                10.0.13.0/30          10.0.23.0/30
                     R1 ──────────── R2        R1/R2 Gi0/1 ↔ Gi0/1 (10.0.12.0/30)
                  Gi0/0 \            / Gi0/0    HSRP v2, V10 + V20
                          SW1 (Root)
                       Gi0/2-3 ║ Po1 (LACP)
                          SW2 (Access)
                      Gi1/0 │      │ Gi1/1
                       H10 (V10)  H20 (V20)
```

| Netz | Verwendung |
|---|---|
| 10.10.10.0/24 | VLAN 10, VIP .1, R1 .2, R2 .3, H10 .11 |
| 10.10.20.0/24 | VLAN 20, VIP .1, R1 .2, R2 .3, H20 .12 |
| 10.0.12.0/30 | R1 .1 – R2 .2 |
| 10.0.13.0/30 | R1 .1 – EDGE .2 |
| 10.0.23.0/30 | R2 .1 – EDGE .2 |
| 203.0.113.0/30 | ISP .1 – EDGE .2 |
| Loopbacks | R1 10.255.0.1, R2 10.255.0.2, EDGE 10.255.0.3 (NTP-Server), ISP 8.8.8.8 |

**Design-Vorgaben:** SW1 ist STP-Root für VLAN 10 und 20 (Priorität 4096), SW2 hat 61440. Po1 ist ein LACP-Trunk (nur VLAN 10, 20). R1 ist HSRP-Active (Priorität 110, preempt) für beide VLANs, R2 Standby. OSPF 1 Area 0 mit `passive-interface default`. EDGE originiert die Default-Route per OSPF und macht PAT (Quell-Netz 10.10.0.0/16) auf Gi0/2. VLAN 20 darf VLAN 10 nicht erreichen (ACL auf R1/R2, eingehend am VLAN-20-Subinterface). NTP-Quelle ist EDGE. Verwaltung nur per SSH (Benutzer `admin`, Passwort `Lab-Passw0rd!`).

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

Dieses Lab ist vor allem zum Reparieren gedacht (Teil B). Wenn du es selbst bauen willst, gehe Schicht für Schicht vor und prüfe nach jeder Stufe, bevor du weitermachst.

1. **Layer 2.** Lege VLAN 10 und 20 auf SW1 und SW2 an. Bündle die Links zu Po1 mit LACP (SW1 `active`, SW2 `passive`). Die Ports zu R1 und R2 werden feste Trunks (`switchport trunk encapsulation dot1q`, `switchport mode trunk`, `nonegotiate`, erlaubt 10 und 20). Die Ports von H10 und H20 sind Access-Ports mit PortFast. SW1 bekommt `spanning-tree vlan 10,20 priority 4096`, SW2 61440.
   - **Prüfen:** `show etherchannel summary` zeigt `Po1(SU)`. `show spanning-tree root` zeigt SW1 als Root für beide VLANs.
   - **Denkfrage:** Warum bekommt SW2 bewusst die schlechteste Priorität 61440?
2. **Gateway-Redundanz.** Lege auf R1 und R2 die Subinterfaces `Gi0/0.10` und `.20` an. Konfiguriere HSRP Version 2 mit den Gruppen 10 und 20. R1 bekommt Priorität 110 und `preempt`.
   - **Prüfen:** `show standby brief` zeigt R1 Active in beiden Gruppen. H10 und H20 pingen ihr Gateway.
3. **Routing.** Starte OSPF 1 mit `passive-interface default` und `network 10.0.0.0 0.255.255.255 area 0`. Nimm die Uplinks mit `no passive-interface` heraus: auf R1 und R2 Gi0/1 und Gi0/2, auf EDGE Gi0/0 und Gi0/1. EDGE bekommt eine Default-Route zum ISP und `default-information originate`.
   - **Erst vorhersagen:** Welche Default-Route sehen R1 und R2, und mit welchem Code?
   - **Prüfen:** `show ip ospf neighbor` auf EDGE zeigt R1 und R2. R1 und R2 haben eine Route `O*E2 0.0.0.0/0`.
4. **NAT.** Auf EDGE: `access-list 1 permit 10.10.0.0 0.0.255.255`, `ip nat inside` an Gi0/0 und Gi0/1, `ip nat outside` an Gi0/2 und `ip nat inside source list 1 interface GigabitEthernet0/2 overload`.
   - **Prüfen:** H10 und H20 pingen 8.8.8.8. `show ip nat translations` zeigt Einträge aus beiden VLANs.
5. **Segmente trennen.** Lege `ip access-list extended V20-IN` an: zuerst `deny ip 10.10.20.0 0.0.0.255 10.10.10.0 0.0.0.255`, dann `permit ip any any`. Binde sie eingehend an `.20` auf R1 und R2.
   - **Erst vorhersagen:** Erreicht H20 nach der ACL noch das Internet?
   - **Prüfen:** H20 erreicht H10 nicht mehr, das Internet schon. `show access-lists` zählt Treffer auf der Deny-Zeile.
   - **Denkfrage:** Warum muss die ACL auf beiden Routern stehen?
6. **Zeit und Verwaltung.** EDGE bekommt `ntp master 3`, R1 und R2 `ntp server 10.255.0.3`. Auf allen Routern: `ip domain-name lab.local`, ein lokaler Benutzer, `crypto key generate rsa modulus 2048` (von Hand, steht nicht in der Startkonfiguration), `ip ssh version 2` und an den vty-Lines `login local` und `transport input ssh`.
   - **Prüfen:** `show ntp status` auf R1 und R2 meldet synchronisiert. SSH von R1 auf R2 klappt.
7. **Abnahme.** Prüfe alles zusammen: H10 und H20 pingen 8.8.8.8, H20 pingt H10 nicht. Schalte R1 ab: H10 und H20 kommen über R2 weiter ins Internet.
   - **Prüfen:** Halte die Belege fest: zwei erfolgreiche Pings ins Internet, ein gescheiterter Ping von H20 zu H10 und nach dem Abschalten von R1 `show standby brief` auf R2 mit `Active`.

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 1:** SW2 soll nie Root werden, solange SW1 lebt. Mit 61440 hat er die schlechteste mögliche Priorität. Jeder andere Switch mit Standardwert 32768 würde vor ihm gewinnen, und das Design bleibt vorhersehbar.
- **Zu 5:** Je nachdem, welcher Router gerade HSRP Active ist, läuft der Verkehr aus VLAN 20 über R1 oder R2. Stünde die ACL nur auf R1, wäre die Trennung nach einem Wechsel auf R2 weg.

</details>

## Teil B – Reparieren

Arbeitsfolge für den gemeinsamen Startstand: 7 → 1 → 2 → 6 → 10 → 4 → 3 → 5 → 8 → 9. Behalte jede Korrektur für die nächste Etappe bei. Nimm nur vorübergehende Testeingriffe zurück. Die Symptomangaben gelten jeweils nach den vorangehenden Reparaturen.

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **10 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** H20 erreicht die Adresse 10.10.20.2 von R1 nicht, das virtuelle Gateway kann trotzdem antworten. **Soll:** R1 ist in VLAN 20 erreichbar.

**Ticket 2:** In VLAN 10 sind beide Router HSRP `Active`. **Soll:** R1 ist Active, R2 ist Standby.

**Ticket 3:** Fällt R1 aus, übernimmt R2 das Gateway, H10 und H20 verlieren aber 8.8.8.8. Schalte zum Test die drei physischen Interfaces von R1 ab und danach wieder ein. **Soll:** Beide Pings gehen auch ohne R1.

**Ticket 4:** H10 erreicht 8.8.8.8, H20 nicht. **Soll:** Beide Hosts kommen ins Internet.

**Ticket 5:** H20 kann H10 anpingen, obwohl die Segmente getrennt sein sollen. **Soll:** Der Ping scheitert, das Internet bleibt für H20 erreichbar.

**Ticket 6:** Der Verkehr der Hosts nimmt einen Umweg über SW2. **Soll:** SW1 ist Root für VLAN 10 und 20.

**Ticket 7:** Die Verbindung zwischen SW1 und SW2 ist unzuverlässig, Po1 steht nicht. **Soll:** Po1 zeigt auf beiden Switches `SU` und beide Ports mit `P`.

**Ticket 8:** R2 bekommt keine Zeit. **Soll:** R1 und R2 sind beide mit EDGE synchron. Rechne nach einem Kaltstart mit Wartezeit.

**Ticket 9:** SSH von R1 zu R2 wird abgewiesen, Telnet geht. **Soll:** Es ist umgekehrt.

**Ticket 10:** EDGE erreicht den ISP, H10 und H20 erreichen 8.8.8.8 nicht. **Soll:** R1 und R2 haben eine Default-Route per OSPF.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Nach Wiederherstellung von Po1 erreicht H20 die physische VLAN-20-Adresse von R1 (10.10.20.2) nicht. Das virtuelle Gateway kann über R2 erreichbar bleiben.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

Nach dem Reparieren des Trunks melden in VLAN 10 beide Router `Active`. `show standby brief` auf R1 und R2 zeigt jeweils `Active` und keinen Standby-Partner; Hosts erhalten ARP-Antworten verschiedener Router.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Vor dem Ausfalltest sieht EDGE in `show ip ospf neighbor` nur R1. Simuliere den Ausfall im CML-Lab, indem du auf R1 die drei physischen Router-Interfaces vorübergehend herunterfährst. R2 wird HSRP Active, aber H10 und H20 verlieren den Zugang zu 8.8.8.8. Prüfe die neue Nachbarschaft und beide Pings, solange R1 noch isoliert ist. Aktiviere danach alle drei Interfaces wieder und warte vor Ticket 5 auf die Rückkehr von R1 als Active.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

H10 erreicht 8.8.8.8, H20 nicht, obwohl das Routing stimmt. `show ip nat translations` enthält nur Einträge aus 10.10.10.x.

</details>

<details><summary>Hinweis zu Ticket 5</summary>

H20 kann H10 anpingen, obwohl die Segmente getrennt sein sollen. `show access-lists` zeigt keine Treffer auf der deny-Zeile.

</details>

<details><summary>Hinweis zu Ticket 6</summary>

`show spanning-tree root` zeigt für VLAN 10 und 20 SW2 als Root, Design verlangt SW1. Der Verkehr der Hosts nimmt einen Umweg, SW1 hat `Root port Po1`.

</details>

<details><summary>Hinweis zu Ticket 7</summary>

Prüfe auf beiden Switches mit `show etherchannel summary`, ob Gi0/2 und Gi0/3 als Mitglieder (P) in Po1 arbeiten. Vergleiche das Verfahren und die Aushandlung mit `show etherchannel 1 detail` und `show lacp neighbor`. Halte die tatsächlichen Flags jeder Seite fest. Nach der Reparatur sollen auf beiden Switches Po1(SU), beide Ports (P) und die Partnerports sichtbar sein. Wenn IOSvL2 den Gruppenwechsel als unvollständig zurückweist, lies den bisherigen Modus am Mitgliedsport und verwende ihn auch beim Entfernen der Gruppenzugehörigkeit. Unmittelbar nach dem Moduswechsel können die Mitglieder zunächst `(w)` oder `(s)` zeigen. Warte bei langsamer LACP-Aushandlung rund eine Minute und prüfe die Partner erneut, bevor du weitere Einstellungen änderst. Vergleiche danach auf beiden Switches `show vlan brief` und unter `show interfaces trunk` die beiden Listen „allowed“ und „allowed and active“. VLAN 10 und 20 müssen im lokalen VLAN-Bestand aktiv sein, damit Po1 sie weiterleitet.

</details>

<details><summary>Hinweis zu Ticket 8</summary>

R2 meldet `Clock is unsynchronized` und Reach 0. Vergleiche auf beiden Clients die konfigurierte Serveradresse mit EDGE. Prüfe den Status von EDGE selbst. Direkt nach dem Start kann auch R1 noch unsynchronisiert sein. Dokumentiere nach der Reparatur Peer-Adresse, Paketempfang, Reach und Synchronisation getrennt. Vergleiche in `show ntp associations detail` die Zunahme von Paketen und Fehlern. Prüfe auf EDGE und R2 jeweils `show ntp status`. Bei FREQ läuft die Driftmessung noch. Rechne bei einem Kaltstart mit Wartezeit auf beiden Geräten, auch bei Reach 377. Anders als in Lab 08 fragen R1 und R2 denselben Server direkt ab. Prüfe den Rückweg für die jeweilige Quelladresse und dokumentiere beide lokalen Statusanzeigen. Ein Anstieg von Empfang und Fehlern um denselben Betrag belegt noch keine akzeptierte Zeitquelle.

</details>

<details><summary>Hinweis zu Ticket 9</summary>

Von R1 aus wird SSH zu R2 abgewiesen, Telnet öffnet die Anmeldung. Prüfe auf R2 die erlaubten VTY-Protokolle und getrennt davon mit `show ip ssh`, ob der SSH-Server betriebsbereit ist. Beachte Teil A, Schritt 6. Belege nach der Korrektur die SSH-Anmeldeaufforderung und die Ablehnung von Telnet.

</details>

<details><summary>Hinweis zu Ticket 10</summary>

H10/H20 erreichen 8.8.8.8 nicht. EDGE erreicht den ISP, R1 und R2 haben aber keine Default-Route (`show ip route 0.0.0.0` → `Network not in table`).

</details>

## Verifikation
```
show etherchannel summary          show spanning-tree root
show standby brief                 show ip ospf neighbor
show ip route ospf | include O\*   show ip nat translations
show access-lists                  show ntp status
show ip ssh                        ping 8.8.8.8 source 10.10.10.2
```

| Befehl | Das solltest du sehen |
|---|---|
| `show etherchannel summary` | Po1 `SU` mit `Gi0/2(P) Gi0/3(P)` |
| `show spanning-tree root` / `show standby brief` | SW1 Root, R1 Active für beide VLANs |
| `show ip ospf neighbor` auf EDGE | zwei Nachbarn (R1, R2) |
| `show ip route` auf R1 und R2 | `O*E2 0.0.0.0/0` |
| `show ip nat translations` | Einträge für 10.10.x.x |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. H20 erreicht sein Gateway nicht, H10 schon. Welche Kommandos in welcher Reihenfolge?
<details><summary>Antwort</summary>

**Von unten nach oben: erst Layer 2, dann der Router.** `show vlan brief` und `show interfaces trunk` auf SW2 und SW1 (ist VLAN 20 vorhanden und auf dem Trunk erlaubt?), dann `show spanning-tree vlan 20` (blockiert ein Port?), dann `show standby brief` auf R1. Erst wenn Layer 2 stimmt, lohnt der Blick auf die Router.

</details>

2. Wozu `passive-interface default` im Campus-Design, und was ist die Nebenwirkung eines vergessenen `no passive-interface`?
<details><summary>Antwort</summary>

**Damit sich nur dort Nachbarn bilden, wo sie gewollt sind.** Passive Interfaces senden keine Hellos. Das schützt LAN- und Edge-Ports und spart CPU. Vergisst man auf einem Uplink `no passive-interface`, fehlt die Nachbarschaft ohne Fehlermeldung. Auffallen tut das erst, wenn der Ersatzweg gebraucht wird.

</details>

3. Warum zeigt `show ip nat translations` nichts, obwohl `ip nat inside source` konfiguriert ist?
<details><summary>Antwort</summary>

**Weil das Paket gar nicht übersetzt wird.** Typisch: Inside oder Outside fehlt an einem Interface, die ACL passt nicht auf das Quellnetz, oder es fehlt die Default-Route, sodass das Paket das Outside-Interface nie erreicht.

</details>

4. Nur H10 erreicht das Internet, H20 erreicht bloß sein Gateway. `show ip nat translations` zeigt nur Einträge aus VLAN 10. Was prüfst du?
<details><summary>Antwort</summary>

**Ob VLAN 20 übersetzt wird und wie sein Verkehr bei EDGE ankommt.** Die NAT-ACL muss das Netz von VLAN 20 abdecken. Das Interface, über das dieser Verkehr bei EDGE ankommt, braucht `ip nat inside`. `show ip nat statistics` zählt dazu die Treffer, `traceroute` von H20 zeigt den Weg.

</details>

## Prüfungsbezug
- Eine Troubleshooting-Frage nennt dir selten den Fehler, sondern ein Symptom.
- Vorgehen: erst Layer 1 und 2 (Interface, VLAN, Trunk, Channel, STP), dann Layer 3 (Adressen, Gateway, Routing), dann Dienste (NAT, ACL, NTP, SSH).
- Prüfe immer beide Seiten einer Verbindung.
- Ein Fehler weiter unten kann einen Fehler weiter oben verdecken. Nach jeder Reparatur neu testen.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
