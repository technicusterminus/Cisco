# Lösung – Live-Variante SPAN, RSPAN und ERSPAN (`topology-span.yaml`)

**Spoiler.** Erst nach eigenem Versuch lesen.

## SW1

```
monitor session 1 source interface Ethernet0/1 both
monitor session 1 destination interface Ethernet0/2
!
! Schritt 3, danach wieder both
monitor session 1 source interface Ethernet0/1 rx
!
! RSPAN (Session 1 vorher entfernen, falls nötig: no monitor session 1)
vlan 999
 remote-span
interface Ethernet0/0
 switchport trunk allowed vlan 10,999
monitor session 2 source interface Ethernet0/1 both
monitor session 2 destination remote vlan 999
```

## SW2

```
vlan 999
 remote-span
interface Ethernet0/0
 switchport trunk allowed vlan 10,999
monitor session 2 source remote vlan 999
monitor session 2 destination interface Ethernet0/2
```

## CSR1

```
monitor session 3 type erspan-source
 source interface GigabitEthernet1 both
 destination
  erspan-id 10
  ip address 10.1.1.1
  origin ip address 10.1.1.2
 no shutdown
```

## Antworten zu den Denkfragen

- **Zu 2:** Der Zielport ist kein normaler Switchport mehr. Er lernt keine MAC-Adressen und leitet eingehenden Verkehr standardmäßig nicht weiter. Erst mit `ingress` an der Destination würde er Pakete des Analysegeräts annehmen.
- **Zu 3:** Mit `rx` kopiert der Switch nur, was an Et0/1 hereinkommt, also die Echo Requests von H1. Die Replies verlassen Et0/1 und gehören zur Richtung `tx`.
- **Zu 5:** Die Kopien tragen auf dem Trunk VLAN-Tag 999. Ein Access-Port in VLAN 999 würde alle gespiegelten Pakete an sein Endgerät ausliefern. Das wäre ein Leck, und der Port bekäme Verkehr, den niemand erwartet. Deshalb lernt ein RSPAN-VLAN auch keine MAC-Adressen und flutet die Kopien nur zu den Zielsessions.
- **Zu 6:** Die Quelle ist bewiesen, sobald die GRE-Pakete mit ERSPAN-ID 10 und den richtigen äußeren Adressen auf dem Draht liegen. Ob RZ sie auspackt, ist Aufgabe der Gegenstelle. Ein echtes Ziel braucht eine `erspan-destination`-Session mit derselben ERSPAN-ID und einem Zielport für den Sniffer, oder ein Analysegerät, das ERSPAN selbst auspacken kann (z. B. Wireshark).
- **Zu 7:** SPAN kopiert innerhalb eines Switches auf einen Zielport. RSPAN trägt die Kopien per Layer 2 in einem eigenen VLAN über Trunks zu einem anderen Switch, kommt also nicht über Router hinweg. ERSPAN verpackt die Kopien in GRE und kann sie über ein geroutetes Netz schicken. Dafür kostet es Bandbreite und Header-Overhead, und große Pakete können die MTU sprengen.
