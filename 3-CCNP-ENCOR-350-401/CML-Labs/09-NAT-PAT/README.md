# Lab 09 – NAT und PAT

Für den [Ticket-Grader](README-grader.md) die separate [Grader-Topologie](topology-repair-grader.yaml) verwenden. Die Hauptprüfung mit `abnahme.py` nutzt weiterhin `topology-repair.yaml`.

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 09` starten.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf PC1 mit `ping 192.168.10.1` den Innenpfad bis R1 prüfen. Markiere auf der Skizze, an welchem Router später die Quelladresse wechseln soll.

**Dauer:** 75 min · **Niveau:** mittel · **Nodes:** 1× unmanaged_switch, 5× iosv

Edge-Router mit LAN, DMZ und ISP: PAT (Overload), dynamisches NAT mit Pool, statisches NAT und Port-Forwarding. Du lernst die vier NAT-Adressbegriffe, die Reihenfolge der Operationen und die typischen Fehler.

**Lernziele:** Nach diesem Lab kannst du …

- Statisches NAT, dynamisches NAT und PAT unterscheiden und konfigurieren.
- Inside, Outside und die NAT-ACL korrekt zuordnen.
- Mit `show ip nat translations` und `statistics` Übersetzungsprobleme eingrenzen.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.3.b` | NAT und PAT | 29 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
 PC1 ─┐                          ┌─ SRV (DMZ 172.16.0.10, HTTP)
      ├─ SW ── R1 ──────────── ISP ── Lo0 8.8.8.8
 PC2 ─┘  LAN   Gi0/0 Gi0/1 .2   (203.0.113.0/30)
 192.168.10.0/24  R1 Gi0/2 = DMZ 172.16.0.0/24
```

| Gerät | Interface | Adresse | NAT-Rolle |
|---|---|---|---|
| R1 | Gi0/0 | 192.168.10.1/24 | inside |
| R1 | Gi0/1 | 203.0.113.1/30 | outside |
| R1 | Gi0/2 | 172.16.0.1/24 | inside (DMZ) |
| ISP | Gi0/0 / Lo0 | 203.0.113.2/30 / 8.8.8.8/32 | – |
| PC1/PC2 | Gi0/0 | 192.168.10.11 / .12 | – |
| SRV | Gi0/0 | 172.16.0.10/24 (HTTP-Server an) | – |

Der ISP kennt das Supernetz 203.0.113.0/24 (via R1), daher sind alle Adressen des /24 für NAT nutzbar. R1 hat Default zum ISP.

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A.

1. **Problem erkennen.** PC1 pingt 8.8.8.8, ohne Erfolg. Schalte auf dem ISP kurz `debug ip icmp` ein.
   - **Prüfen:** Der ISP sieht die Anfrage von 192.168.10.11.
   - **Denkfrage:** Warum kommt trotzdem keine Antwort zurück?
2. **PAT einrichten.** Setze `ip nat inside` an Gi0/0 und `ip nat outside` an Gi0/1. Lege eine Standard-ACL 1 für 192.168.10.0/24 an und aktiviere `ip nat inside source list 1 interface Gi0/1 overload`.
   - **Prüfen:** Pinge 8.8.8.8 von beiden PCs kurz nacheinander und lies auf R1 sofort `show ip nat translations`. Vergleiche bei den ICMP-Zeilen die privaten Adressen unter Inside local und die gemeinsame Adresse 203.0.113.1 unter Inside global. Die Zahl nach dem Doppelpunkt bezeichnet bei diesen Pings die ICMP-Echo-ID. Bei TCP und UDP steht an dieser Stelle ein Port.
   - **Denkfrage:** Wozu braucht PAT die Ports?
3. **Die vier Adressbegriffe.** Nimm eine Zeile aus `show ip nat translations` für PC1 → 8.8.8.8.
   - **Denkfrage:** Welche Adresse ist Inside Local, Inside Global, Outside Local und Outside Global? Welche davon ändert NAT hier?
4. **Dynamisches NAT mit Pool.** Lege einen Pool `POOL` mit 203.0.113.16 bis 203.0.113.19 an und binde PC2 per ACL 2 daran, diesmal ohne `overload`.
   - **Übergang von PAT zum Pool:** Grenze ACL 1 auf PC1 und ACL 2 auf PC2 ein. Lasse die alte dynamische Übersetzung von PC2 ablaufen oder lösche sie im Übungslab. Prüfe auf dem ISP mit `show ip route 203.0.113.16`, ob der Rückweg zu den Pool-Adressen über R1 führt.
   - **Prüfen:** PC2 erscheint mit einer Adresse aus dem Pool. Prüfe die Belegung in `show ip nat statistics`. In diesem Aufbau gibt es nur einen Pool-Client, daher kannst du eine Erschöpfung des Pools hier nicht nachweisen.
5. **Statisches NAT.** SRV soll aus dem Internet erreichbar sein: `ip nat inside source static 172.16.0.10 203.0.113.10`. Setze an Gi0/2 `ip nat inside`.
   - **Prüfen:** `telnet 203.0.113.10 80` vom ISP baut eine Verbindung auf.
   - **Denkfrage:** Warum klappt das hier ohne Weiteres, und was müsste R1 tun, wenn 203.0.113.10 direkt im Transfernetz /30 läge?
6. **Port-Forwarding.** Leite TCP 8080 der Interface-Adresse 203.0.113.1 auf SRV Port 80 weiter: `ip nat inside source static tcp 172.16.0.10 80 interface Gi0/1 8080`.
   - **Prüfen:** `telnet 203.0.113.1 8080` vom ISP erreicht den Webserver.
7. **Reihenfolge verstehen.**
   - **Denkfrage:** Was passiert zuerst, Routing oder NAT, wenn ein Paket von innen nach außen geht? Und von außen nach innen? Welche Adressen muss deshalb eine ACL am Outside-Interface in Eingangsrichtung enthalten?
8. **Debug und Aufräumen.** Nutze kurz `debug ip nat detailed`, danach `undebug all` und `clear ip nat translation *`.
   - **Denkfrage:** Warum ist `clear ip nat translation *` im Betrieb heikel?

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 1:** Die Quelle ist eine private Adresse. Der ISP hat dafür keine Route zurück, also verwirft er die Antwort.
- **Zu 2:** Alle Hosts teilen sich eine öffentliche Adresse. Erst der Quellport macht jede Verbindung eindeutig, und R1 weiß, an wen die Antwort gehört.
- **Zu 3:** Inside Local = 192.168.10.11 (PC1, wie innen bekannt). Inside Global = 203.0.113.1 (PC1, wie außen sichtbar). Outside Local und Outside Global sind beide 8.8.8.8, weil das Ziel nicht übersetzt wird. NAT ändert hier nur die Quelladresse von Inside Local auf Inside Global.
- **Zu 5:** Der ISP kennt das ganze 203.0.113.0/24 über R1 und schickt die Pakete für .10 dorthin. Läge die Adresse direkt im Transfernetz, würde der ISP per ARP nach ihr fragen. R1 müsste dann für diese Adresse antworten. IOS legt dafür bei statischem NAT automatisch einen Alias an.
- **Zu 7:** Von innen nach außen: erst Routing, dann NAT. Von außen nach innen: erst NAT, dann Routing. Eine Eingangs-ACL am Outside-Interface sieht das Paket noch vor der Übersetzung, also mit der globalen Adresse. Sie muss 203.0.113.10 enthalten, nicht 172.16.0.10.
- **Zu 8:** Der Befehl löscht auch aktive Übersetzungen. Laufende Verbindungen brechen dann ab.

</details>

## Teil B – Reparieren

Importiere `topology-repair.yaml`. Die vier Tickets umfassen drei Fehler und eine Gegenprobe mit zwei PCs. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** PC1 und PC2 erreichen 8.8.8.8 nicht, auf R1 entstehen für sie keine Übersetzungen. Dahinter stecken zwei Fehler, Ticket 1 und Ticket 2. **Soll:** `show ip nat statistics` passt zum Netzplan.

**Ticket 2:** Der erste Fehler ist behoben, für die PCs entstehen weiterhin keine Übersetzungen. **Soll:** PC1 erreicht 8.8.8.8 und steht in `show ip nat translations`.

**Ticket 3:** Gegenprobe nach Ticket 2. Pinge 8.8.8.8 von PC1 und direkt danach von PC2. Prüfe die Übersetzungen, solange beide ICMP-Einträge bestehen. Wie unterscheidet R1 die Rückpakete, wenn beide PCs dieselbe öffentliche Adresse nutzen? Belege die Zuordnung je PC und kontrolliere beide Ping-Ergebnisse.

**Ticket 4:** Der ISP erreicht den Server unter 203.0.113.10 nicht. **Soll:** Der Ping geht, die separate TCP-Weiterleitung funktioniert weiter.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

PC1 und PC2 erreichen 8.8.8.8 nicht. Notiere die bereits vorhandenen Serverzuordnungen vor dem ersten Ping. Welche neuen ICMP-Einträge für die PCs fehlen nach dem Test? Vergleiche die in `show ip nat statistics` aufgeführten Inside- und Outside-Interfaces mit dem Netzplan.

</details>

<details><summary>Hinweis zu Ticket 2</summary>

Auch nach der Schnittstellenkorrektur fehlen dynamische Übersetzungen für beide PCs. Vergleiche die tatsächlichen Quelladressen mit den Auswahlregeln auf R1. Prüfe nach der Korrektur erneut von PC1 aus.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

Der ISP erreicht den Server unter 203.0.113.10 nicht. Vergleiche Inside Global mit dem Ziel des ISP und Inside Local mit der Serveradresse. Bei `Static entry in use` kann noch ein ICMP-Eintrag vom Test aktiv sein. Warte ihn ab oder bestätige im isolierten Lab das Entfernen der zugehörigen Einträge. Wiederhole den Ping nach der Korrektur und nochmals nach der ARP-Auflösung. Kontrolliere die separate TCP-Weiterleitung.

</details>

## Verifikation
```
show ip nat translations [verbose]
show ip nat statistics
show access-lists
debug ip nat
```

| Befehl | Das solltest du sehen |
|---|---|
| `show ip nat translations` | Bei PAT für beide PCs dieselbe Inside-Global-Adresse 203.0.113.1 mit getrennten ICMP-Identifiern. Beim späteren Pool-Test nutzt PC2 eine Pool-Adresse. |
| | SRV statisch als 203.0.113.10 |
| | 203.0.113.1:8080 → 172.16.0.10:80 |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. PC1 kann den ISP erreichen, PC2 nicht. Welche drei Dinge prüfst du?
<details><summary>Antwort</summary>

**Die NAT-ACL, die Inside/Outside-Zuordnung und ob `overload` gesetzt ist.** Passt die ACL auf das Subnetz von PC2? Sind die Interfaces richtig markiert? Ein Miss kann auch beim Anlegen einer neuen Übersetzung auftreten. Vergleiche die tatsächlich erzeugten Einträge mit der Regel und prüfe bei einem Pool zusätzlich die Belegung.

</details>

2. Warum sieht man in `show ip nat translations` bei PAT mehrere Zeilen pro Host?
<details><summary>Antwort</summary>

**Weil PAT jede Verbindung einzeln übersetzt.** Bei TCP und UDP helfen die Ports bei der Zuordnung, bei ICMP-Echos der Identifier. Ein Host mit mehreren offenen Verbindungen erscheint daher mehrfach.

</details>

3. Wozu braucht man `ip nat inside source static tcp … interface`?
<details><summary>Antwort</summary>

**Für Port-Forwarding.** Ein Dienst im inneren Netz wird über einen Port der äußeren Interface-Adresse erreichbar. Dafür braucht man keine eigene öffentliche Adresse.

</details>

## Prüfungsbezug
- Inside Local = Adresse des Hosts innen. Inside Global = wie der Host außen erscheint.
- NAT ohne `overload` braucht so viele Pool-Adressen wie gleichzeitige Hosts.
- Statisches NAT gilt in beide Richtungen, dynamisches nur für Verbindungen von innen.
- Von innen: Routing vor NAT. Von außen: NAT vor Routing.
- Ohne `ip nat inside` und `ip nat outside` an den Interfaces wird nichts übersetzt.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
