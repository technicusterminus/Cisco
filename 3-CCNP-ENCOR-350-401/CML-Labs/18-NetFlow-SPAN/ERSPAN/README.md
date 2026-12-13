# 18C · Spiegelung zu einer entfernten IP-Adresse

**Ziel 4.3 · 25 Minuten** · [Topologie](topology.yaml) in CML öffnen. Der CSR1000v verbindet TX an Gi2 mit dem Analyse-Netz an Gi1. Die Alpine-Konten sind `cisco` / `cisco`. Der Start von IOS XE kann mehrere Minuten dauern.

1. Sende von TX `ping -c 4 192.0.2.1`. Wiederhole nach der ARP-Auflösung. Auf CSR mit `enable` und `show ip interface brief` beide Ports prüfen. Teste `ping 198.51.100.2` zum Empfänger CAP. Warum reicht hier keine reine VLAN-Spiegelung?
2. Entwirf die ERSPAN-Quelle. Nur an Gi2 eingehende Frames sollen zu 198.51.100.2 gehen. Ursprung ist 198.51.100.1, ERSPAN-ID 10. Prüfe die Session mit `show monitor session 1`.
3. Auf CAP `sudo tcpdump -ni eth0 -vv -XX 'ip proto 47'` starten. Auf TX erneut vier Pings auslösen. Beende mit Strg+C. Alternativ den Link zu CAP in CML mitschneiden und in Wireshark nach `erspan && icmp` filtern.
4. Identifiziere die äußeren Transportadressen, GRE-Protokolltyp, Session-ID und die beiden inneren IPv4-Adressen. Suche nach Replies innerhalb von ERSPAN. Begründe den Unterschied zum Erfolg am Sender. Hintergrundpakete wie ARP können die Zahl der GRE-Pakete erhöhen.
5. Kontrollversuch im Lab. Deaktiviere nur die Monitor-Session mit `shutdown` im Session-Modus. Wiederhole den Ping. Prüfe, ob die Kopien ausbleiben und der Ping weiter gelingt. Stelle `no shutdown` wieder her.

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
