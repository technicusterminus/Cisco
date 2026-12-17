# Fehlerliste – Lab 23 – Capstone: Campus und Edge, Fehlersuche im Gesamtnetz

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (SW1)

- **Symptom:** Nach Wiederherstellung von Po1 erreicht H20 die physische VLAN-20-Adresse von R1 (10.10.20.2) nicht. Das virtuelle Gateway kann über R2 erreichbar bleiben.
- **So findest du es:** `show interfaces trunk` auf SW1: Beim Trunk zu R1 fehlt VLAN 20 in „Vlans allowed on trunk“.
- **Ursache:** Auf dem Trunk SW1 Gi0/0 (zum HSRP-Active R1) ist nur VLAN 10 erlaubt: Das VLAN 20 erreicht R1 nicht.
- **Fix:** `switchport trunk allowed vlan 10,20` auf SW1 Gi0/0 (oder `add 20`).
- **Eingebaut:**

```diff
- interface GigabitEthernet0/0
-  switchport trunk encapsulation dot1q
-  switchport mode trunk
-  switchport nonegotiate
-  switchport trunk allowed vlan 10,20
+ interface GigabitEthernet0/0
+  switchport trunk encapsulation dot1q
+  switchport mode trunk
+  switchport nonegotiate
+  switchport trunk allowed vlan 10
```

## Ticket 2 (R2)

- **Symptom:** Nach dem Reparieren des Trunks melden in VLAN 10 beide Router `Active`. `show standby brief` auf R1 und R2 zeigt jeweils `Active` und keinen Standby-Partner; Hosts erhalten ARP-Antworten verschiedener Router.
- **So findest du es:** `show standby brief` auf R1 und R2 zeigt jeweils Active ohne Standby-Partner. `show standby` zeigt auf R2 Version 1, auf R1 Version 2.
- **Ursache:** R2 verwendet auf dem Subinterface .10 HSRP Version 1, R1 Version 2: die Router sprechen unterschiedliche Multicast-Adressen (224.0.0.2 / 224.0.0.102) und sehen sich nicht.
- **Fix:** `standby version 2` auf R2 `Gi0/0.10` ergänzen.
- **Eingebaut:**

```diff
-  standby version 2
-  standby 10 ip 10.10.10.1
+  standby 10 ip 10.10.10.1
```

## Ticket 3 (EDGE)

- **Symptom:** Vor dem Ausfalltest sieht EDGE in `show ip ospf neighbor` nur R1. Simuliere den Ausfall im CML-Lab, indem du auf R1 die drei physischen Router-Interfaces vorübergehend herunterfährst. R2 wird HSRP Active, aber H10 und H20 verlieren den Zugang zu 8.8.8.8. Prüfe die neue Nachbarschaft und beide Pings, solange R1 noch isoliert ist. Aktiviere danach alle drei Interfaces wieder und warte vor Ticket 5 auf die Rückkehr von R1 als Active.
- **So findest du es:** `show ip ospf neighbor` auf EDGE listet nur R1. `show ip protocols` auf EDGE führt Gi0/1 unter „Passive Interface(s)“.
- **Ursache:** EDGE belässt Gi0/1 (zu R2) passiv: Es gibt keine OSPF-Nachbarschaft zu R2 und damit keinen Rückweg über R2.
- **Fix:** `no passive-interface GigabitEthernet0/1` unter `router ospf 1` auf EDGE.
- **Eingebaut:**

```diff
-  no passive-interface GigabitEthernet0/1
```

## Ticket 4 (EDGE)

- **Symptom:** H10 erreicht 8.8.8.8, H20 nicht, obwohl das Routing stimmt. `show ip nat translations` enthält nur Einträge aus 10.10.10.x.
- **So findest du es:** `show ip nat translations` enthält nur Adressen aus 10.10.10.x. `show access-lists` zeigt, dass die NAT-ACL nur 10.10.10.0/24 erlaubt.
- **Ursache:** Die NAT-ACL erlaubt nur 10.10.10.0/24: Pakete aus VLAN 20 werden nicht übersetzt und mit privater Quelladresse verworfen.
- **Fix:** ACL auf `10.10.0.0 0.0.255.255` (oder zweite Zeile für VLAN 20).
- **Eingebaut:**

```diff
- access-list 1 permit 10.10.0.0 0.0.255.255
+ access-list 1 permit 10.10.10.0 0.0.0.255
```

## Ticket 5 (R1)

- **Symptom:** H20 kann H10 anpingen, obwohl die Segmente getrennt sein sollen. `show access-lists` zeigt keine Treffer auf der deny-Zeile.
- **So findest du es:** `show access-lists` auf R1 zeigt Treffer auf `permit ip any any`, die `deny`-Zeile darunter bleibt bei 0.
- **Ursache:** Die ACL wird von oben nach unten geprüft: `permit ip any any` steht vor dem `deny`, die deny-Zeile wird nie erreicht.
- **Fix:** Reihenfolge ändern (ACL entfernen und mit `deny` zuerst neu anlegen, oder Sequenznummern nutzen).
- **Eingebaut:**

```diff
-  deny ip 10.10.20.0 0.0.0.255 10.10.10.0 0.0.0.255
-  permit ip any any
+  permit ip any any
+  deny ip 10.10.20.0 0.0.0.255 10.10.10.0 0.0.0.255
```

## Ticket 6 (SW2)

- **Symptom:** `show spanning-tree root` zeigt für VLAN 10 und 20 SW2 als Root, Design verlangt SW1. Der Verkehr der Hosts nimmt einen Umweg, SW1 hat `Root port Po1`.
- **So findest du es:** `show spanning-tree root` zeigt SW2 als Root. `show spanning-tree vlan 10` auf SW2 nennt Priorität 0 plus VLAN-ID.
- **Ursache:** SW2 hat Priorität 0 (statt 61440) und gewinnt die Root-Wahl im Access-Bereich: Das Spanning Tree weicht vom Design ab.
- **Fix:** Priorität auf 61440 zurücksetzen (und per `spanning-tree vlan 10,20 root primary` oder Root Guard schützen).
- **Eingebaut:**

```diff
- spanning-tree vlan 10,20 priority 61440
+ spanning-tree vlan 10,20 priority 0
```

## Ticket 7 (SW2)

- **Symptom:** Po1 bündelt nicht: `show etherchannel summary` zeigt auf SW1 `(s)`/`(I)`-Ports, die Verbindung zu H10 und H20 ist unzuverlässig oder fällt ganz aus.
- **So findest du es:** `show etherchannel summary` auf SW1 zeigt Ports mit `(s)` oder `(I)`. Auf SW2 steht der Modus `on`, auf SW1 `active`.
- **Ursache:** SW1 verhandelt per LACP (`active`), SW2 steht auf `on` und sendet keine LACPDUs: Die Seiten finden nicht zusammen.
- **Fix:** Auf SW2 die beiden Mitglieder Gi0/2 und Gi0/3 mit `no channel-group` lösen. Bleibt Po1 als leeres statisches Bündel bestehen, die Trunkparameter sichern und den leeren Port-Channel im Übungslab neu anlegen. Beide Ports mit `channel-group 1 mode passive` oder `active` aufnehmen und Po1 als dot1q-Trunk für 10,20 einrichten. Auf beiden Seiten müssen LACP, `Po1(SU)` und zweimal `(P)` erscheinen.
- **Praxishinweis:** Weist IOSvL2 den Wechsel der Gruppe als unvollständig zurück, entferne die Gruppe zuerst mit dem bisherigen Modus (`no channel-group 1 mode on`) und setze sie dann neu. Prüfe danach auf beiden Switches `show vlan brief` und `show interfaces trunk`: VLAN 10 und 20 müssen lokal aktiv sein, damit Po1 sie weiterleitet.
- **Eingebaut:**

```diff
-  channel-group 1 mode passive
+  channel-group 1 mode on
```

## Ticket 8 (R2)

- **Symptom:** R2 meldet `Clock is unsynchronized` und Reach 0. Vergleiche auf beiden Clients die konfigurierte Serveradresse mit EDGE. Prüfe den Status von EDGE selbst. Direkt nach dem Start kann auch R1 noch unsynchronisiert sein. Dokumentiere nach der Reparatur Peer-Adresse, Paketempfang, Reach und Synchronisation getrennt. Vergleiche in `show ntp associations detail` die Zunahme von Paketen und Fehlern. Prüfe auf EDGE und R2 jeweils `show ntp status`. Bei FREQ läuft die Driftmessung noch. Rechne bei einem Kaltstart mit Wartezeit auf beiden Geräten, auch bei Reach 377. Anders als in Lab 08 fragen R1 und R2 denselben Server direkt ab. Prüfe den Rückweg für die jeweilige Quelladresse und dokumentiere beide lokalen Statusanzeigen. Ein Anstieg von Empfang und Fehlern um denselben Betrag belegt noch keine akzeptierte Zeitquelle.
- **So findest du es:** `show ntp associations` auf R2 zeigt Reach 0 zu einer Adresse, die es nicht gibt.
- **Ursache:** Tippfehler in der NTP-Server-Adresse (…33 statt …3).
- **Fix:** Auf R2 `no ntp server 10.255.0.33`, dann `ntp server 10.255.0.3`. Prüfe auf EDGE den lokalen Referenztakt. Bei `FREQ` kann die Driftmessung noch laufen. Unterscheide den Eingang von NTP-Paketen, den Reach-Wert und die Synchronisation.
- **Eingebaut:**

```diff
- ntp server 10.255.0.3
+ ntp server 10.255.0.33
```

## Ticket 9 (R2)

- **Symptom:** Von R1 aus wird SSH zu R2 abgewiesen, Telnet öffnet die Anmeldung. Prüfe auf R2 die erlaubten VTY-Protokolle und getrennt davon mit `show ip ssh`, ob der SSH-Server betriebsbereit ist. Beachte Teil A, Schritt 6. Belege nach der Korrektur die SSH-Anmeldeaufforderung und die Ablehnung von Telnet.
- **So findest du es:** `show running-config | section line vty` auf R2 zeigt `transport input telnet`.
- **Ursache:** `transport input telnet` erlaubt auf den vty-Lines kein SSH, und Telnet überträgt Zugangsdaten im Klartext.
- **Fix:** Auf R2 `transport input ssh` unter `line vty 0 4`. Wenn `show ip ssh` noch fehlende Schlüssel meldet, prüfe Host- und Domainnamen und erzeuge nur bei Bedarf mit `crypto key generate rsa modulus 2048` den fehlenden Schlüssel.
- **Eingebaut:**

```diff
-  login local
-  transport input ssh
+  login local
+  transport input telnet
```

## Ticket 10 (EDGE)

- **Symptom:** H10/H20 erreichen 8.8.8.8 nicht. EDGE erreicht den ISP, R1 und R2 haben aber keine Default-Route (`show ip route 0.0.0.0` → `Network not in table`).
- **So findest du es:** `show ip route 0.0.0.0` auf R1 meldet „Network not in table“. `show running-config | section router ospf` auf EDGE zeigt kein `default-information originate`.
- **Ursache:** EDGE gibt die statische Default-Route nicht per OSPF weiter: `default-information originate` fehlt.
- **Fix:** `default-information originate` unter `router ospf 1` auf EDGE.
- **Eingebaut:**

```diff
-  default-information originate
```

