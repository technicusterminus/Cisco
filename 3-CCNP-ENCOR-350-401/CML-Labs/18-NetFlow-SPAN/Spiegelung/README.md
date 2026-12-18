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

## Praktische Abnahme · 7 Punkte

Öffne SW1, SW2, TX und ANA2 nebeneinander. Entferne die lokale Session aus Schritt 2. Arbeite mit **Session 2, VLAN 901 und Ethernet0/0 im Empfangsmodus**. Im Grundlab stehen andere Portnummern. Die folgende Messung wiederholt die Gegenprobe aus Schritt 4 mit drei unterscheidbaren Paketgrößen.

1. Prüfe auf TX einmal mit `ping -c 2 192.0.2.12`, ob beide Antworten kommen. Nimm diesen Aufwärmlauf nicht in die Abgabe auf.
2. Gib auf beiden Switches `terminal length 0` und `show monitor session 2` ein. Auf SW1 folgt `show interfaces trunk`. Warte, bis Et0/3 in der **letzten** Tabelle 10 und 901 weiterleitet. Bewahre nur die fertige Anzeige auf.
3. Starte auf ANA2 **einen** Mitschnitt mit `sudo tcpdump -t -l -ni eth0 icmp`. Warte auf `listening on eth0`. Lass ihn während aller drei Zeilen der Tabelle laufen. Verwende keinen Filter nur für Requests. Sonst bleiben Fehler bei der Richtung unsichtbar.

| Phase | SW1 vor der Messung | TX nach der Trunk-Prüfung |
|---|---|---|
| A · Normalbetrieb | Erste Trunk-Anzeige aus Schritt 2 verwenden | `ping -s 51 -c 4 192.0.2.12` |
| B · Gegenprobe | Unter Et0/3 nur `switchport trunk allowed vlan remove 901` setzen, mit `end` zurück und `show interfaces trunk` sichern | `ping -s 52 -c 4 192.0.2.12` |
| C · Wiederherstellung | Unter Et0/3 `switchport trunk allowed vlan add 901` setzen, mit `end` zurück und `show interfaces trunk` erneut bei Forwarding sichern | `ping -s 53 -c 4 192.0.2.12` |

Warte jeweils die Ping-Statistik ab. Beende erst nach C auf ANA2 mit Strg+C. Warte auf `packets dropped by kernel`. Falls du in B abbrichst, stelle VLAN 901 trotzdem wieder her.

Starte im Verzeichnis `3-CCNP-ENCOR-350-401` den lokalen Prüfer mit `python Labs-Quelle/abnahme.py 18 --rspan`. Füge vier Blöcke ein und schließe **jeden** mit `DONE` auf eigener Zeile ab.

- **SW1** · Eine Ausgabe von `show monitor session 2` und genau drei vollständige Ausgaben von `show interfaces trunk` in der Reihenfolge A, B, C.
- **SW2** · Eine Ausgabe von `show monitor session 2`.
- **TX** · Alle drei Ausgaben ab der jeweiligen PING-Zeile einschließlich Statistik.
- **ANA2** · Von `listening on eth0` bis einschließlich der Drop-Statistik, ohne abgeschnittene Zeilen.

Der Einzeltest trägt keinen Abschluss für das ganze Lab ins Lernprofil ein. Für die Gesamtbewertung mit `python Labs-Quelle/abnahme.py 18` verwendest du dieselben vier Blöcke nach NetFlow und den beiden Verständnisfragen.

<details><summary>Messwerte deuten und Fehler eingrenzen</summary>

TX muss dreimal 4/4 Antworten erhalten. Die Originale bleiben auf SW1. ANA2 sieht in A und C je vier Requests mit Sequenzen 0–3 und unterschiedlichen Ping-IDs. Die ICMP-Längen 59 und 61 enthalten jeweils acht Byte Header zusätzlich zur Nutzlast. In B fehlt die Länge 60 vollständig. Acht aufgezeichnete Pakete und null Kernel-Drops schließen die Messung ab.

- **16 Pakete** mit Replies deuten auf beide Richtungen am Quellport hin.
- **Kopien in B** erfordern einen Blick auf die erlaubten VLANs am richtigen Trunk. Eine weiterhin konfigurierte Session ist normal.
- **Keine Kopien in C** erfordern eine Prüfung der aktiven und weitergeleiteten VLANs auf beiden Switches. Prüfe danach Zielport, Session und den laufenden Mitschnitt.
- **Ping-Verlust** macht die Gegenprobe unbrauchbar. Prüfe zunächst die Access-Ports und VLAN 10 auf SW1.

</details>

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
