# 17B · Lastgrenze und Paketverlust auseinanderhalten

**Ziel 1.4 · 30 Minuten** · Starte eine frische Kopie der [Topologie](topology.yaml). TX und RX laufen auf Ubuntu mit `cisco` / `cisco`. Die zwei Python-Skripte sind beim Erststart installiert. Sie senden nur an die feste Laboradresse und enden nach einem begrenzten Testlauf.

```text
TX 192.0.2.2 ── Gi0/0 R1 Gi0/1 ── 198.51.100.2 RX
                         LIMIT → 2 Mbit/s
```

**Start** · Warte auf `cloud-init status --wait` auf TX und RX sowie den R1-Prompt. Auf TX `ping -c 3 198.51.100.2`. Prüfe beide Default-Routen mit `ip route`. Die Routen werden beim ersten Start gesetzt. Falls sie nach einem Neustart fehlen, führe auf TX `sudo ip route replace default via 192.0.2.1` und auf RX `sudo ip route replace default via 198.51.100.1` aus.

## Messreihe

1. Auf R1 mit `enable` die Ausgangslage sichern. Notiere aus `show policy-map interface GigabitEthernet0/1` die Rate, Queue-Länge und total drops. Halte aus `show interfaces GigabitEthernet0/1` die Total output drops fest. Nimm die Werte direkt vor und nach **jedem** Lauf auf. Beim Wechsel der Policy können Zähler neu beginnen.
2. **Lauf A** · Öffne separate Konsolen. Auf RX `python3 /opt/receive.py` starten. Innerhalb von 60 Sekunden auf TX `python3 /opt/send.py 1` ausführen. Nach zehn Sekunden endet TX. RX wartet nach dem letzten Datagramm zwei Sekunden. Der Parameter 1 steht für 1 Mbit/s UDP-Nutzdaten, 1.250 Pakete zu je 1.000 Byte. Stimmen TX und RX überein?
3. **Lauf B** · Ändere ausschließlich die Ausgangsbegrenzung. Verwende eine zweite Policy namens SLOW mit 500.000 bit/s und derselben Standardklasse. Erkläre vorher, was mit einer zunächst leeren, endlichen Warteschlange passiert. Prüfe die aktive Rate und wiederhole exakt dieselben Kommandos wie in A, einschließlich Neustart des Empfängers.
4. **Rückbau** · Ersetze SLOW durch LIMIT und kontrolliere die Rate. Erkläre den Unterschied zwischen dem Mittelwert der UDP-Nutzdaten und der vom Shaper verrechneten Rate. Berücksichtige Header und die Zeit zum Leeren der Queue.

| Lauf | TX | RX | RX-Dauer | Nutzdatenrate | Δ Queue-Drops | Δ Interface-Drops |
|---|---|---|---|---|---|---|
| A | | | | | | |
| B | | | | | | |

<details><summary>Konfigurationshilfe nach eigenem Versuch</summary>

```ios
configure terminal
interface GigabitEthernet0/1
 no service-policy output LIMIT
 exit
policy-map SLOW
 class class-default
  shape average 500000
  exit
 exit
interface GigabitEthernet0/1
 service-policy output SLOW
end
```

Rückbau auf Gi0/1 mit `no service-policy output SLOW` und `service-policy output LIMIT`. Entferne anschließend bei Bedarf die ungebundene Test-Policy im globalen Modus.
</details>

## Optional · Wo ist die Plattform selbst der Engpass?

Starte RX vor jeder Messung neu. Wiederhole mit `python3 /opt/send.py 4` zuerst bei aktiver LIMIT, dann kurz ohne Ausgangspolicy und danach mit wiederhergestellter LIMIT. Lasse die beiden übrigen Labs dabei möglichst gestoppt. Vergleiche jeweils die Differenzen der beiden Drop-Zähler mit TX minus RX. Die Zähler können dieselben Pakete erfassen, daher nicht addieren. Bei Verlusten ohne Policy darfst du die Lücke zwischen TX und RX nicht vollständig dem Shaper zuschreiben.

**Abnahme** · Der Kontrolllauf unter der Grenze muss zuerst verlässlich sein. Vergleiche TX minus RX mit der Differenz der Queue-Drops in B. Bei Abweichungen zusätzlich an RX `sudo tcpdump -ni ens2 udp port 5017` vor dem Start einschalten und nach der Serie beenden. Trenne beobachtete Pakete, Kernel-Drops des Mitschnitts und Datagramme der Anwendung. Die Messung testet Shaping. Die Behandlung einzelner DSCP-Klassen untersuchst du in [Lab 17](../README.md) und [Transfer G](../../Transfer.md).
