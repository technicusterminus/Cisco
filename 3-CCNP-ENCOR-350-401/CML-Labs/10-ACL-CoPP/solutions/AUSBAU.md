# Lab 10 · Lösung zu Teil D

## Stufe 1

```
! R1
ipv6 access-list OUTSIDE-IN6
 permit icmp any any nd-na
 permit icmp any any nd-ns
 permit icmp any any packet-too-big
 permit icmp any any echo-reply
 permit tcp any any established
 permit tcp any host 2001:DB8:172::10 eq www
 permit udp any eq domain any
 deny ipv6 any any log
interface GigabitEthernet0/1
 ipv6 traffic-filter OUTSIDE-IN6 in
```

- **Ohne die beiden `nd`-Zeilen** funktioniert der Ping zunächst weiter, weil die Nachbareinträge noch bestehen. Nach `clear ipv6 neighbors` auf beiden Seiten bricht er ab. Dieser Fehler zeigt sich im Betrieb oft erst Stunden nach der Änderung.
- **ARP** ist ein eigenes Protokoll und wird von einer IP-ACL nicht erfasst. Die Nachbarerkennung von IPv6 benutzt **ICMPv6**, also IPv6-Pakete, und läuft deshalb durch die ACL. IOS erlaubt sie am Ende unsichtbar, aber dein eigenes `deny ipv6 any any` steht davor.
- **`packet-too-big`** wird für die Ermittlung der Pfad-MTU gebraucht. Fehlt sie, klappen Pings und kleine Anfragen, große Übertragungen bleiben hängen.
- Am Interface heißt der Befehl `ipv6 traffic-filter`, nicht `access-group`.

## Stufe 2

```
! R1
time-range WARTUNG
 periodic daily 22:00 to 23:00
ip access-list extended LAN-IN
 25 permit tcp host 192.168.10.12 host 172.16.0.10 eq telnet time-range WARTUNG
ip access-list extended DMZ-IN
 7 permit tcp host 172.16.0.10 eq telnet host 192.168.10.12 established
```

- **Verlust auf dem Rückweg.** Die Antwort von SRV kommt an Gi0/2 herein. `DMZ-IN` erlaubt bisher nur Antworten von Port 80 und verwirft den Rest Richtung LAN.
- **Um 23:00** wird die Zeile in `LAN-IN` inaktiv. ACLs merken sich keine Verbindungen. Schon das nächste Paket von PC2 fällt auf Zeile 30, und die offene Sitzung friert ein.
- **Falsche Uhr:** Das Fenster öffnet zur falschen Zeit. Zeitgesteuerte Regeln setzen verlässliches NTP voraus.
- Zeile 25 muss **vor** Zeile 30 stehen. Eine am Ende angehängte Zeile würde nie erreicht.

## Stufe 3

```
! R1
ip access-list extended ICMP-ACL
 5 deny icmp host 192.168.10.11 any
policy-map COPP
 class class-default
  police rate 100000 bps conform-action transmit exceed-action drop
```

Prüfe vorher mit `show access-lists ICMP-ACL`, dass die vorhandene Zeile die Nummer 10 trägt. Die Ausnahme muss davor stehen.

- **`deny` verwirft hier nichts.** Es bedeutet: Dieses Paket gehört nicht zur Klasse. Der Router prüft die nächste Klasse weiter.
- Nach Schritt 1 zählen die Pings von PC1 in **`class-default`**, ohne Grenze. Pings von PC2 zählen weiter in `CM-ICMP`.
- Nach Schritt 2 gilt für PC1 die Grenze von `class-default`. Er teilt sich die 100 kbit/s mit **allem**, was keiner anderen Klasse angehört. Unter Last kann er dadurch schlechter gestellt sein als vorher. Sauberer ist eine eigene Klasse für die Monitoring-Station mit eigener Rate **vor** `CM-ICMP`.

Eine Grenze auf `class-default` betrifft auch Protokolle, die du vergessen hast zu klassifizieren. In einem Netz mit OSPF oder BGP gehören diese vorher in eine eigene Klasse.
