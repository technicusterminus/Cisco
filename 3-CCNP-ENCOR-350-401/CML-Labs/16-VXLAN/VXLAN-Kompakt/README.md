# 16B · Zwei VTEPs auf kleinem Compute-Host

**Ziel 2.3.b · 25 Minuten** · [Topologie](topology.yaml) separat starten. Zwei Ubuntu-Knoten ersetzen die beiden großen NX-OS-VMs. Jeder betreibt einen eigenen Host im Netzwerk-Namespace `h`. Die beiden Hosts haben keine IP-Route über das Transportnetz. Linux verwendet statische Replikation. Die Namespaces und virtuellen Links entstehen beim ersten cloud-init-Durchlauf und sind flüchtig. Starte für einen neuen Versuch nach einem Reboot mit einem frischen Import. NX-OS-CLI und EVPN gehören nicht zu diesem Versuch.

```text
h 10.16.0.1 — br10 — VTEP1 192.0.2.1 ══ ens2 ══ 192.0.2.2 VTEP2 — br10 — h 10.16.0.2
```

1. Melde dich als `cisco` mit Passwort `cisco` an. Warte auf `cloud-init status --wait`. Prüfe auf VTEP1 zuerst `ping -c 3 192.0.2.2`, dann `sudo ip netns exec h ping -c 3 -W 1 10.16.0.2`. Erkläre, weshalb beide Pings unterschiedliche Wege prüfen.
2. Beginne den Mitschnitt auf dem CML-Link mit Filter `udp.port == 4789`. Alternativ auf VTEP1 `sudo tcpdump -ni ens2 udp port 4789` ausführen und auf VTEP2 den Host-Ping zur .1 wiederholen. Notiere äußere IPs, VNI und das innere Protokoll. Schon die ARP-Anfrage kann scheitern.
3. Vergleiche `ip -d link show vx10`, `bridge link` und `bridge fdb show dev vx10` auf beiden Seiten. Soll sind VNI 10010, Zielport 4789, jeweils die andere Transportadresse und eine lokale Bindung an br10. Welche Einzelabweichung erklärt das Ergebnis?
4. Ändere nur das betroffene VXLAN-Interface. Belege die erfolgreiche Host-Kommunikation in beiden Richtungen, eine dynamisch gelernte entfernte MAC mit passendem `dst` sowie den unveränderten Transport-Ping. Die Null-MAC ist der statische Flooding-Eintrag.

<details><summary>Auflösung nach eigener Diagnose</summary>

Auf VTEP2 ist die VNI 10011. Der folgende Eingriff ersetzt nur vx10 im isolierten Lab. Die Bridge und der Host bleiben bestehen.

```sh
sudo ip link del vx10
sudo ip link add vx10 type vxlan id 10010 local 192.0.2.2 remote 192.0.2.1 dev ens2 dstport 4789
sudo ip link set vx10 master br10
sudo ip link set vx10 up
sudo ip netns exec h ping -c 3 10.16.0.1
```

Die äußeren IPs bleiben gleich. Die korrigierte VNI identifiziert jetzt an beiden Enden dasselbe L2-Segment. Vergleiche anschließend die Bindung mit der Spalte BD/VRF im [NX-OS-Lab](../README.md).
</details>
