# Fehlerliste – Lab 05 – VLANs, Trunks und EtherChannel

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (SW2)

- **Symptom:** Das Bündel Po1 zwischen SW1 und SW2 kommt nicht zustande. **Soll:** Po1 steht auf beiden Switches, beide Mitglieder tragen ein `P`, und der Ausfall eines Links trennt H1 nicht.
- **So findest du es:** `show etherchannel summary` auf SW1 zeigt die Ports mit `(s)`. Auf SW2 zeigt derselbe Befehl den Modus `on`, also kein Protokoll, während SW1 LACP spricht.
- **Ursache:** Statischer Modus `on` auf SW2 trifft LACP `active` auf SW1: LACPDUs werden nicht beantwortet, der Channel wird nicht gebildet.
- **Fix:** SW2 auf `passive` oder `active` zurückstellen.
- **Praxishinweis:** Nach dem Wechsel können die Ports suspendiert oder err-disabled bleiben (EtherChannel-Schutz von Spanning Tree). Dann hilft `shutdown` und `no shutdown` auf den Ports beider Switches.
- **Eingebaut:**

```diff
- channel-group 1 mode passive
+ channel-group 1 mode on
```

## Ticket 2 (SW3)

- **Symptom:** Der Verkehr von H2 (VLAN 20) kommt nicht bis SW1. **Soll:** SW1 lernt die MAC-Adresse von H2 in VLAN 20.
- **So findest du es:** `show interfaces trunk` auf SW3: In der Zeile „Vlans allowed on trunk“ fehlt VLAN 20 bei Po2.
- **Ursache:** VLAN 20 fehlt in der Allowed-Liste von Po2 auf SW3.
- **Fix:** `switchport trunk allowed vlan 10,20` auf Po2 setzen.
- **Eingebaut:**

```diff
- interface Port-channel2
-  switchport trunk encapsulation dot1q
-  switchport mode trunk
-  switchport trunk native vlan 99
-  switchport trunk allowed vlan 10,20
+ interface Port-channel2
+  switchport trunk encapsulation dot1q
+  switchport mode trunk
+  switchport trunk native vlan 99
+  switchport trunk allowed vlan 10
```

## Ticket 3 (R1)

- **Symptom:** Die Frames von H2 erreichen den Trunk zu R1, trotzdem antwortet 10.10.20.1 nicht. **Soll:** Beide Gateways antworten.
- **So findest du es:** `show interfaces Gi0/0.20` auf R1 zeigt „Encapsulation 802.1Q Virtual LAN, Vlan ID 21“.
- **Ursache:** Das Subinterface erwartet VLAN-Tag 21 statt 20.
- **Fix:** `encapsulation dot1Q 20` setzen.
- **Eingebaut:**

```diff
- interface GigabitEthernet0/0.20
-  encapsulation dot1Q 20
+ interface GigabitEthernet0/0.20
+  encapsulation dot1Q 21
```

## Ticket 4 (SW3)

- **Symptom:** H3 (10.10.10.13) erreicht weder H1 noch sein Gateway. **Soll:** Beide Pings gehen.
- **So findest du es:** `show vlan brief` auf SW3 zeigt den Port von H3 in VLAN 20, die Adresse von H3 gehört aber zu VLAN 10.
- **Ursache:** Der Access-Port von H3 liegt in VLAN 20, die Adresse gehört aber zu VLAN 10.
- **Fix:** `switchport access vlan 10` am Port Gi1/1 setzen.
- **Eingebaut:**

```diff
- interface GigabitEthernet1/1
-  switchport mode access
-  switchport access vlan 10
+ interface GigabitEthernet1/1
+  switchport mode access
+  switchport access vlan 20
```

## Ticket 5 (SW1)

- **Symptom:** Die Hosts verlieren ihr Gateway, `show interfaces trunk` auf SW1 führt den Port zu R1 nicht mehr auf.
- **So findest du es:** `show interfaces GigabitEthernet1/0 switchport` zeigt `Administrative Mode: dynamic auto` und `Operational Mode: static access`. Ein Router spricht kein DTP und kann deshalb nie aushandeln.
- **Ursache:** Der Port zu R1 steht auf `dynamic auto`. `dynamic auto` wartet nur auf eine Anfrage, und R1 sendet keine. Es entsteht kein Trunk, die Subinterfaces bleiben ohne Gegenstelle.
- **Fix:** Den Port fest auf Trunk stellen und DTP abschalten.
- **Eingebaut:**

```diff
- interface GigabitEthernet1/0
-  switchport trunk encapsulation dot1q
-  switchport mode trunk
-  switchport nonegotiate
+ interface GigabitEthernet1/0
+  switchport trunk encapsulation dot1q
+  switchport mode dynamic auto
```

## Ticket 6 (SW1)

- **Symptom:** `show etherchannel summary` auf SW1 zeigt Po2 nur noch mit einem Mitglied. Dafür taucht ein Port-Channel auf, der im Plan nicht vorkommt.
- **So findest du es:** In `show etherchannel summary` steht Gi0/3 nicht unter Po2, sondern unter Po3. `show running-config interface GigabitEthernet0/3` zeigt `channel-group 3 mode desirable`.
- **Ursache:** Gi0/3 ist der falschen Channel-Gruppe zugeordnet. Zu einem Bündel gehören nur Ports mit derselben Gruppennummer. Gi0/3 bildet deshalb ein eigenes Po3, das auf der Gegenseite keinen Partner hat, und Po2 läuft nur über einen Link.
- **Fix:** `no channel-group 3 mode desirable` (IOSvL2 verlangt den bisherigen Modus), dann `channel-group 2 mode desirable` an Gi0/3. Danach `no interface Port-channel3`. Bleibt der Port suspendiert, gleiche seine Trunk-Einstellungen an Po2 an.
- **Eingebaut:**

```diff
- interface range GigabitEthernet0/2 - 3
-  channel-group 2 mode desirable
+ interface GigabitEthernet0/2
+  channel-group 2 mode desirable
+ interface GigabitEthernet0/3
+  channel-group 3 mode desirable
```
