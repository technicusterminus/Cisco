# 11B · Echtes TACACS+ und RADIUS im Übungsnetz

**Ziele 5.1.a und 5.1.b · 35 Minuten** · Starte die [Topologie](topology.yaml) separat. R1 und CLIENT sind IOL-XE-Router. Für TACPLUS und RADIUS werden zwei Ubuntu-Knoten mit eigener Adresse verwendet. Importiere die neue YAML als **frisches Lab**. Eine alte Instanz mit den CML-Containern übernimmt den Wechsel nicht. Die Dienste starten aus der eingebetteten Cloud-Init-Konfiguration ohne Paketdownload. Lass nach dem Hochfahren Zeit für die Initialisierung.

**Umfang** · R1 spricht TACACS+ und RADIUS mit zwei kleinen Lab-Diensten. Das TACACS+-Programm aus Lab 11 prüft Anmeldung und EXEC-Rechte. Der RADIUS-Dienst beantwortet nur PAP-Testanfragen von R1 auf UDP 1812 für ein Übungskonto. Accounting, EAP und eine vollständige FreeRADIUS-Installation gehören nicht zum Versuch. Verwende die vorbereiteten Konten und Telnet ausschließlich in diesem isolierten Netz. Keine externen Verbindungen hinzufügen.

**Fehlersuche vor dem Anmeldetest** · Wiederhole beide Pings nach der ARP-Auflösung. Wenn am Router unter `show ip arp` die Einträge .2 oder .3 unvollständig bleiben, prüfe als Kontrolle .4 und auf dem betreffenden Ubuntu-Knoten `ip -br addr show ens2`. Prüfe mit `cloud-init status --wait` die Initialisierung und mit `systemctl is-active tacacs-mini` bzw. `systemctl is-active radius-mini` den Dienst. Die Konsolenanmeldung der Ubuntu-Knoten lautet jeweils `cisco` mit Lab-Kennwort `cisco`. Eine fehlende Serverantwort ist kein Reject.

**Start an R1** · Konsole offen halten. Mit `enable`, `show ip interface brief`, `ping 192.0.2.2` und `ping 192.0.2.3` den Managementpfad prüfen. Bei ARP-Verlust den Ping wiederholen. Lies mit `show running-config | section aaa` und `show running-config | section line vty` die Methodenlisten. Welche Liste steuert Login und welche den Start der EXEC-Sitzung?

| Dienst | Konto | Nur für dieses Lab |
|---|---|---|
| TACACS+ .2 | leser | Lesen-47 |
| TACACS+ .2 | technik | Netz-47 |
| R1 lokal .1 | reserve | Local-47 |
| RADIUS .3 | filiale | Radius-47 |

## Messauftrag

1. Öffne auf CLIENT `telnet 192.0.2.1`. Melde dich als leser an, prüfe den Hostnamen und `show privilege`, beende mit `exit`. Wiederhole mit technik. Notiere den Unterschied zwischen erfolgreichem Login und tatsächlich zugewiesenen Rechten.
2. Versuche dieselbe Anmeldung als reserve bei erreichbarem TACACS+. Prüfe die Reaktion. Beende den Versuch oder melde dich mit einem gültigen Serverkonto an und verlasse die Sitzung. Arbeite jeweils von einem frischen CLIENT-Prompt.
3. Simuliere an der **Konsole von R1** einen ausschließlich für dieses Lab vorgesehenen Serverausfall. Notiere zuvor die korrekte Adresse in `show tacacs`. Ändere in `configure terminal` unter `tacacs server T1` die Adresse mit `address ipv4 192.0.2.99` auf eine unbelegte Adresse. Beende mit `end`. Wiederhole die Anmeldung als reserve, warte die Timeouts ab und prüfe `show privilege` auf **R1**. Stelle sofort danach `address ipv4 192.0.2.2` unter T1 wieder her. Wiederhole Lauf 1.
4. RADIUS separat auf R1 prüfen. Sichere die Ausgangszähler mit `show radius statistics`. Teste `test aaa group radius filiale Radius-47 legacy` und dann `test aaa group radius filiale Falsch legacy`. Vergleiche Accepts, Rejects und Timeouts als Differenzen. Welcher Nachweis fehlt noch für einen RADIUS-basierten VTY-Zugang?
5. Transfer auf einer frischen Kopie. Schreibe die zwei Zeilen, die für Login und EXEC jeweils die Gruppe TACACS+ vor local auswerten. Vergleiche erst anschließend mit der laufenden Konfiguration. Welche Konsequenz hätte eine Vertauschung der Methoden für das lokale Reservekonto?

<details><summary>Abnahme und Auflösung</summary>

```ios
aaa authentication login OPS group tacacs+ local
aaa authorization exec OPS group tacacs+ local
line vty 0 4
 login authentication OPS
 authorization exec OPS
```

Der TACACS+-Server weist leser Stufe 1 und technik Stufe 15 zu. Das lokale Reservekonto scheitert an der ausdrücklichen Ablehnung. Erst beim Ausfall der Gruppe wird local verwendet und die Sitzung erhält Stufe 15. Bei local an erster Stelle kann ein lokaler Treffer die zentrale Entscheidung vorwegnehmen. Die Konsole bleibt als eigener Zugang erhalten.

Bei RADIUS sind je ein Access-Accept und Access-Reject sowie null zusätzliche Timeouts zu erwarten. Ein Reject beweist eine Serverantwort. Der Einzeltest weist die Authentisierung nach. Er prüft weder die VTY-Bindung noch Befehlsautorisierung. Die VTY bleibt in diesem Lab an TACACS+ gebunden.
</details>

[Zurück zu Lab 11](../README.md) · [Weitere Gegenprobe E](../../Transfer.md)
