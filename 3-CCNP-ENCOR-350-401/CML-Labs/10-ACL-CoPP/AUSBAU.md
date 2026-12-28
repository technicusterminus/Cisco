# Lab 10 · Teil D – Ausbau: IPv6, Zeitfenster, Ausnahmen in CoPP

**Ziele 5.2.a, 5.2.b** · 80 min · schwer · Startdatei [`topology-ausbau.yaml`](topology-ausbau.yaml) (Teil A ist fertig konfiguriert)

Teil A filtert IPv4. Hier überträgst du dieselbe Absicht auf IPv6, begrenzt eine Regel zeitlich und prüfst, was `deny` in einer CoPP-Klasse bedeutet.

**Neu in dieser Topologie:** IPv6-Adressen und Routen auf allen Geräten, dazu Telnet auf SRV nur für dieses Lab (Passwort `cisco`).

| Netz | R1 | Gegenüber |
|---|---|---|
| LAN 2001:DB8:10::/64 | ::1 (Gi0/0) | PC1 ::11, PC2 ::12 |
| WAN 2001:DB8:203::/64 | ::1 (Gi0/1) | ISP ::2 |
| DMZ 2001:DB8:172::/64 | ::1 (Gi0/2) | SRV ::10 |
| Internet | – | ISP Lo0 2001:DB8:8::8/128 |

## Stufe 1 · Dieselbe Absicht in IPv6

**Ausgangslage:** Die Regeln aus Teil A gelten nur für IPv4. Belege zuerst, dass der ISP PC1 über IPv6 ungehindert erreicht.

**Auftrag:** Baue für den Eingang an R1 Gi0/1 eine IPv6-Regel mit derselben Wirkung wie `OUTSIDE-IN`. Schließe sie mit einer eigenen Zeile ab, die alles Übrige verwirft **und protokolliert**.

**Vorhersagen**

- Funktioniert der Ping von PC1 zu 2001:DB8:8::8 direkt nach dem Binden? Und nachdem du auf R1 **und** ISP `clear ipv6 neighbors` ausgeführt hast?
- In IPv4 brauchtest du keine Regel für ARP. Was übernimmt diese Aufgabe in IPv6, und auf welcher Schicht?
- Welche ICMPv6-Nachricht darfst du zusätzlich nicht verwerfen, weil Router IPv6-Pakete unterwegs nicht zerlegen?

**Abnahme:** Drei Flüsse je zweimal testen, vor und nach dem Löschen der Nachbartabellen: PC1 → 2001:DB8:8::8 (Ping, erlaubt), ISP → SRV TCP 80 (erlaubt), ISP → PC1 (Ping, verboten).

## Stufe 2 · Wartungsfenster

**Auftrag:** PC2 darf täglich von 22:00 bis 23:00 Uhr per Telnet auf SRV. PC1 darf es nie, PC2 außerhalb des Fensters auch nicht. Alle übrigen Regeln aus Teil A bleiben bestehen. Stelle die Uhr von R1 für den Test mit `clock set`.

**Vorhersagen**

- Die Regel in `LAN-IN` stimmt, die Uhr auch, trotzdem kommt keine Verbindung zustande. Wo gehen die Pakete verloren?
- PC2 ist um 22:59 verbunden. Was passiert um 23:00 mit der **bestehenden** Sitzung?
- Die Uhr von R1 geht falsch. Welche Folge hat das für diese Regel?

**Abnahme:** `show time-range` und `show access-lists` zeigen vor, während und nach dem Fenster den erwarteten Zustand. Belege auch das Verbot für PC1 während des Fensters.

## Stufe 3 · Eine Ausnahme im CoPP

**Ausgangslage:** ICMP zum Router ist auf 64 kbit/s begrenzt. PC1 wird zur Monitoring-Station und soll davon ausgenommen sein.

**Auftrag**

1. Ergänze **eine** Zeile in `ICMP-ACL`, sodass ICMP von PC1 nicht mehr in die Klasse `CM-ICMP` fällt. Für alle anderen gilt die Grenze weiter.
2. Begrenze danach auch den übrigen Verkehr zum Router, ohne ihn zu benennen, auf 100 kbit/s.

**Vorhersagen**

- Die neue Zeile beginnt mit `deny`. Werden die Pings von PC1 verworfen?
- In welcher Klasse zählen sie nach Schritt 1, in welcher nach Schritt 2?
- Hebt Schritt 2 die Ausnahme für PC1 ganz oder teilweise wieder auf?

**Abnahme:** Sende je 20 Pings von PC1 und PC2 an 192.168.10.1. Zeige mit den Differenzen aus `show policy-map control-plane`, welche Klasse gezählt hat.

<details><summary>Hinweis zu Stufe 1</summary>

IPv6-ACLs enthalten am Ende unsichtbare Zeilen, die Nachbarerkennung erlauben. Was geschieht mit ihnen, wenn davor ein eigenes `deny ipv6 any any` steht?

</details>

<details><summary>Hinweis zu Stufe 2</summary>

Verfolge auch die Antwort von SRV. An welchem Interface kommt sie in R1 hinein?

</details>

<details><summary>Hinweis zu Stufe 3</summary>

In einer Class-Map beantwortet die ACL nur eine Frage: Gehört das Paket zu dieser Klasse?

</details>

[Lösung](solutions/AUSBAU.md) · [Zurück zu Lab 10](README.md)
