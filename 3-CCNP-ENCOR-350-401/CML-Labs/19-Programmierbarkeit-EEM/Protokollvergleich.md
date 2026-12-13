# 19B · Eine Änderung, zwei Managementprotokolle

**Ziel 4.6 · 20 Minuten** · Starte den [Aufbau aus Lab 19](topology.yaml). Folge dem [SSH-Bootstrap und Teil A, Schritte 1 bis 3](README.md). Warte auf cloud-init und sichere vor dem Schreiben die komplette Konfiguration von Gi2 mit `show running-config interface GigabitEthernet2`. Notiere die bisherige Description oder ihr Fehlen.

1. **Start prüfen.** Auf dem API-CLIENT zuerst `ping -c 3 192.0.2.1`. Auf CSR1 kontrolliere `show platform software yang-management process` und `show logging | include SYNC_COMPLETE`. Ein früher HTTP 502 kann auftreten, obwohl SSH und HTTPS schon arbeiten. Warte auf die Synchronisation und wiederhole denselben GET. Bei dauerhaftem Fehler prüfe den Dienst und die Protokolle, bevor du eine Änderung versuchst.
2. **Lesen.** Auf dem API-CLIENT `python3 /opt/encor/restconf.py`. Prüfe HTTP 200 und notiere Name, Adresse und Description von Gi2. Lies mit dem NETCONF-RPC aus Teil A dieselbe Schnittstelle aus running.
3. **Schreiben.** Auf dem API-CLIENT `python3 /opt/encor/restconf.py --description ENCOR-Test`. Notiere den Status. Bei 204 ist der Body leer. Welche Aussage wäre ohne erneutes Lesen noch ungesichert?
4. **Unabhängiger Nachweis.** Öffne `ssh -p 830 -s admin@192.0.2.1 netconf`. Sende nach dem Server-Hello jede der folgenden Zeilen einzeln. Das Client-Hello verwendet NETCONF 1.0. Der Frame-Abschluss gehört jeweils zur Eingabe.

```xml
<hello xmlns="urn:ietf:params:xml:ns:netconf:base:1.0"><capabilities><capability>urn:ietf:params:netconf:base:1.0</capability></capabilities></hello>]]>]]>
<rpc message-id="1" xmlns="urn:ietf:params:xml:ns:netconf:base:1.0"><get-config><source><running/></source><filter type="subtree"><interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/></filter></get-config></rpc>]]>]]>
<rpc message-id="2" xmlns="urn:ietf:params:xml:ns:netconf:base:1.0"><close-session/></rpc>]]>]]>
```

5. **Gegenprobe.** Vergleiche in der Antwort mit message-id 1 den Namen, die Beschreibung und die IPv4-Adresse im selben Interface-Element. Wiederhole den RESTCONF-GET. Frage danach mit `python3 /opt/encor/restconf.py --path /restconf/data/ietf-interfaces:interfaces/interface=Missing` absichtlich ein fehlendes Objekt ab. Ordne 404, 502 und 204 getrennt ein.
6. **Rückbau.** Stelle im Interface-Modus auf CSR1 die ursprüngliche Description wieder her. War sie leer, nutze `no description`. Vergleiche erneut CLI, GET und running. Kontrolliere, dass Managementzugang und Adresse von Gi2 erhalten blieben.

**Abnahme** · Ein erfolgreicher Write, derselbe neue Wert in zwei unabhängigen Antworten, ein fehlgeschlagener Kontroll-GET und die Wiederherstellung des Ausgangsstands. Ein grüner SSH-Login allein belegt keinen erfolgreichen NETCONF-RPC.
