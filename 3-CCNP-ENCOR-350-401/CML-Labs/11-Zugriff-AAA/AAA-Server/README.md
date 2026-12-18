# 11B · Echtes TACACS+ und RADIUS im Übungsnetz

**Ziele 5.1.a und 5.1.b · 35 Minuten** · Starte die [Topologie](topology.yaml) separat. R1 und CLIENT sind IOL-XE-Router. Die CML-Dienste `tacplus` und `radius` laufen auf eigenen Knoten. Alle Adressen liegen in 192.0.2.0/24. Diese isolierte Kopie verwendet ausschließlich Testkonten und Telnet für die gut beobachtbare VTY-Sitzung. Keine externen Verbindungen hinzufügen. In Betriebsnetzen SSH verwenden.

**Vor dem Anmeldetest** · Beim Nachtest am 18. Dezember 2026 war der CLIENT erreichbar, beide Server blieben trotz laufender Knoten ohne ARP-Antwort. Prüfe auf R1 nach den Pings mit `show ip arp` die Einträge für .2, .3 und als Kontrolle .4. Bleiben .2 und .3 auf `Incomplete`, prüfe zuerst die Netzwerkschnittstellen und IP-Adressen der Dienstknoten. Eine fehlende Serverantwort belegt keine Ablehnung der Zugangsdaten. Ein lokaler Fallback bei Nichterreichbarkeit ist ein anderer Testfall als ein explizites Reject. Für das Üben des lokalen Zugriffs steht das [Hauptlab](../README.md) bereit.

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
