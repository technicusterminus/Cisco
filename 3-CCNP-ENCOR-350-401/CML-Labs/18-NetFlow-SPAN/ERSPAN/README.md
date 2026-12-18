# 18C · Spiegelung zu einer entfernten IP-Adresse

**Ziel 4.3 · 25 Minuten** · [Topologie](topology.yaml) in CML öffnen. Der CSR1000v verbindet TX an Gi2 mit dem Analyse-Netz an Gi1. Die Alpine-Konten sind `cisco` / `cisco`. Der Start von IOS XE kann mehrere Minuten dauern.

1. Sende von TX `ping -c 4 192.0.2.1`. Wiederhole nach der ARP-Auflösung. Auf CSR mit `enable` und `show ip interface brief` beide Ports prüfen. Teste `ping 198.51.100.2` zum Empfänger CAP. Warum reicht hier keine reine VLAN-Spiegelung?
2. Entwirf die ERSPAN-Quelle. Nur an Gi2 eingehende Frames sollen zu 198.51.100.2 gehen. Ursprung ist 198.51.100.1, ERSPAN-ID 10. Prüfe die Session mit `show monitor session 1`.
3. Auf CAP `sudo tcpdump -ni eth0 -vv -XX 'ip proto 47'` starten. Auf TX erneut vier Pings auslösen. Beende mit Strg+C. Alternativ den Link zu CAP in CML mitschneiden und in Wireshark nach `erspan && icmp` filtern.
4. Identifiziere die äußeren Transportadressen, GRE-Protokolltyp, Session-ID und die beiden inneren IPv4-Adressen. Suche nach Replies innerhalb von ERSPAN. Begründe den Unterschied zum Erfolg am Sender. Hintergrundpakete wie ARP können die Zahl der GRE-Pakete erhöhen.
5. Kontrollversuch im Lab. Deaktiviere nur die Monitor-Session mit `shutdown` im Session-Modus. Wiederhole den Ping. Prüfe, ob die Kopien ausbleiben und der Ping weiter gelingt. Stelle `no shutdown` wieder her.

## Praktische Abnahme · 7 Punkte

Öffne CSR, TX und CAP nebeneinander. Plane einen eigenen Durchgang für die Abgabe. Beende alte Mitschnitte und warte nach der Konfiguration auf stabile Erreichbarkeit. Notiere zuerst, welcher Ping bei abgeschalteter Spiegelung noch funktionieren sollte.

1. Gib auf CSR `terminal length 0` ein. Prüfe von CSR mit `ping 198.51.100.2` den Transport und von TX mit `ping -c 2 192.0.2.1` das Original. Wiederhole bei ARP-Verlusten. Diese Ausgaben gehören nicht zur Abgabe.
2. Starte auf CAP **einen durchgehenden Mitschnitt** mit dem folgenden Befehl. Warte auf `listening on eth0`. Das kleine `-xx` liefert den Ethernet-Header und die Hexdaten ohne ASCII-Spalte. Das Format aus Schritt 3 der Erkundung dient nur zum Lesen.

```sh
sudo tcpdump -t -nn -l -xx -i eth0 'ip proto 47'
```

3. Führe die Tabelle zeilenweise aus. Sichere auf CSR vor jeder Serie genau einmal `show monitor session 1`. Warte auf TX jeweils die Ping-Statistik ab.

| Phase | CSR | TX |
|---|---|---|
| A · Spiegelung aktiv | Status und Richtung prüfen | `ping -s 51 -c 4 192.0.2.1` |
| B · Gegenprobe | Nur Session 1 mit `shutdown` abschalten | `ping -s 52 -c 4 192.0.2.1` |
| C · Wiederherstellung | Session 1 mit `no shutdown` reaktivieren | `ping -s 53 -c 4 192.0.2.1` |

Für B und C wechselst du mit `configure terminal` und `monitor session 1 type erspan-source` in den Session-Modus. Nach der Änderung führt `end` zum Show-Befehl zurück. Lass Gi1 und Gi2 eingeschaltet. Stelle die Session auch nach einem Abbruch wieder her.

4. Nach der letzten Antwort auf TX beendest du tcpdump auf CAP mit Strg+C. Warte auf die Drop-Statistik. Vermeide Filter auf einzelne Längen oder ICMP-Richtungen. Beides könnte einen Fehler verdecken.
5. Starte im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 18 --erspan`. Kopiere die folgenden drei Blöcke nacheinander in das lokale Terminal. Schließe jeden Block mit `DONE` auf eigener Zeile ab.

| Block | Vollständige Ausgabe |
|---|---|
| CSR | Drei Session-Anzeigen A, B, C einschließlich der Zeilen `Session 1` |
| TX | Alle drei Ausgaben ab der jeweiligen PING-Zeile bis zur Statistik |
| CAP | Ab `listening on eth0` einschließlich aller Hexzeilen bis `packets dropped by kernel` |

Die Gesamtprüfung `python Labs-Quelle/abnahme.py 18` fragt dieselben drei Blöcke nach 18B ab. Speichere sie dafür zwischen. Die Einzelprüfung schließt das gesamte Lab im Lernprofil nicht ab.

<details><summary>Auswertung und Fehlersuche</summary>

- Auf TX müssen alle zwölf Antworten ankommen. Bei Verlusten zuerst Gi2, Adressierung und ARP prüfen.
- Auf CAP erwartest du **4 / 0 / 4** innere Echo Requests, je Serie mit Sequenz 0 bis 3. Die ICMP-Längen sind 59, 60 und 61 Byte, da zum jeweiligen Nutzdatenumfang acht Byte ICMP-Header hinzukommen. Länge 60 darf im Mitschnitt nicht vorkommen.
- Bei **4 / 4 / 4** prüfe den Status während B. Bei Replies kontrolliere die Quellrichtung. Weitere GRE-Pakete können etwa ARP oder DHCP enthalten. Der Prüfer trennt diese vom Testverkehr.
- Vergleiche bei falscher ID die Zeile `Destination ERSPAN ID` mit dem ERSPAN-Header. Die lokale Session-Nummer 1 und die transportierte ID 10 haben verschiedene Aufgaben.
- Fehlen die Hexdaten oder meldet der Kernel Drops, wiederhole die gesamte Messung mit einem frischen Mitschnitt. Ein leerer Mitschnitt belegt keine erfolgreiche Gegenprobe.

</details>

<details><summary>Konfiguration und Leseschlüssel</summary>

```ios
configure terminal
monitor session 1 type erspan-source
 source interface GigabitEthernet2 rx
 destination
  ip address 198.51.100.2
  origin ip address 198.51.100.1
  erspan-id 10
  exit
 no shutdown
end
show monitor session 1
```

Außen transportiert 198.51.100.1 → 198.51.100.2 GRE (IP-Protokoll 47). Der GRE-Protokolltyp 0x88be identifiziert hier ERSPAN II. In diesem Mitschnitt enthält das zweite 16-Bit-Wort des ERSPAN-Headers in den unteren zehn Bits die Session-ID 10. Innen steht 192.0.2.2 → 192.0.2.1 mit ICMP-Typ 8. Bei der Richtung rx verlassen die Antworten Gi2 ohne Spiegelung.

CAP ist ein Paketanalysator. Der Nachweis endet am empfangenen ERSPAN-Paket. Den Entwurf einer dedizierten IOS-XE-Zielsession mit Ausleitung an einen physischen Port findest du in [Lab 18](../README.md).
</details>
