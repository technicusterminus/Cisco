# 18B · Lokales SPAN und RSPAN mit echten Kopien

**Ziel 4.3 · 35 Minuten** · [Topologie](topology.yaml) in CML importieren. Zwei IOL-L2-Switches und vier Alpine-Endgeräte. Anmeldung an den Hosts `cisco` / `cisco`. Bei beiden Switches zunächst `enable`. Die VLANs der Endgeräte und die Trunk-Liste sind vorbereitet. Es gibt noch keine Monitor-Session.

| Anschluss | Zweck |
|---|---|
| SW1 Et0/0 und Et0/1 | TX 192.0.2.11 und RX 192.0.2.12 in VLAN 10 |
| SW1 Et0/2 und SW2 Et0/2 | ANA1 und ANA2 ohne Test-IP |
| Et0/3 beidseits | Trunk mit erlaubten VLANs 10 und 901 |

1. Auf TX zuerst `ping -c 2 192.0.2.12`. Warte bei Bedarf auf STP. Starte auf ANA1 `sudo tcpdump -ni eth0 icmp`. Wiederhole den Ping nach dem MAC-Lernen. Erwartest du am Analyseport bereits eine Kopie? Beende den Mitschnitt mit Strg+C.
2. Spiegle auf SW1 ausschließlich den **Eingang** von TX nach ANA1. Belege Richtung und Ziel mit `show monitor session 1`. Starte auf ANA1 `sudo tcpdump -ni eth0 icmp`, auf TX `ping -c 4 192.0.2.12`. Prüfe vier Requests ohne Replies auf ANA1 und vier Replies am Sender. Warte jeweils bis nach der letzten Antwort am Sender und beende den vollständigen Mitschnitt mit Strg+C.
3. Entferne die lokale Session. Richte VLAN 901 als RSPAN-VLAN auf beiden Switches ein. SW1 soll die Kopien in dieses VLAN einspeisen, SW2 sie nur auf Et0/2 ausgeben. Kontrolliere je Switch `show monitor session 2`, `show vlan remote-span` und `show interfaces trunk`. Warte auf Forwarding für 901. Wiederhole die Serie mit ANA2.
4. Gegenprobe auf der Lab-Kopie. Entferne auf SW1 am Trunk mit `switchport trunk allowed vlan remove 901` nur das Transport-VLAN. Der Originalping bleibt erfolgreich. Prüfe, ob noch Kopien ankommen. Stelle 901 mit `switchport trunk allowed vlan add 901` wieder her und wiederhole den Test. Erkläre, warum die Anzeige einer konfigurierten Session allein nicht genügt.

<details><summary>Vergleichskonfiguration im globalen Konfigurationsmodus</summary>

SW1 lokal

```ios
monitor session 1 source interface Ethernet0/0 rx
monitor session 1 destination interface Ethernet0/2
```

SW1 Umstellung

```ios
no monitor session 1
vlan 901
 remote-span
 exit
monitor session 2 source interface Ethernet0/0 rx
monitor session 2 destination remote vlan 901
```

SW2

```ios
vlan 901
 remote-span
 exit
monitor session 2 source remote vlan 901
monitor session 2 destination interface Ethernet0/2
```

RX bezeichnet die Richtung aus Sicht von SW1 am Quellport. Die Ping-Antworten verlassen diesen Port. Der Trunk trägt die Kopien zu SW2, während beide Testhosts lokal an SW1 hängen.
</details>

[Weiter zur Spiegelung über IP](../ERSPAN/README.md)
