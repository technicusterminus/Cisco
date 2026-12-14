# Fehlerliste – Lab 19 – RESTCONF, NETCONF, YANG und EEM

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (API-CLIENT)

- **Symptom:** Nach Wiederherstellung von HTTPS meldet der GET mit dem alten Profil 401.
- **So findest du es:** Vergleiche Benutzername, URL und Status mit dem erfolgreichen Aufruf aus Teil A. Der HTTP-Modus enable allein verhinderte im CSR-Test den korrekten RESTCONF-Login nicht.
- **Ursache:** Das Client-Profil nutzt den veralteten Namen admin-old.
- **Fix:** Ersetze den Benutzernamen im Client-Aufruf. Lege keinen zusätzlichen Benutzer an. Stelle wie in Teil A mit `ip http authentication local` die vorgesehene lokale HTTP-Methode her. Wiederhole beide Aufrufe und prüfe 401 gegenüber 200 mit Interface-Daten.
- **Eingebaut:** Im Testaufruf der Aufgabe.

```diff
- curl -k -i -u admin
+ curl -k -i -u admin-old
```

## Ticket 2 (CSR1)

- **Symptom:** Die NETCONF-Verbindung auf Port 830 wird abgelehnt (`Connection refused`).
- **So findest du es:** Die Verbindung auf Port 830 wird abgelehnt. `show netconf-yang status` meldet NETCONF als deaktiviert, oder `netconf-yang` fehlt in der Konfiguration.
- **Ursache:** NETCONF-YANG ist nicht aktiviert, der SSH-Subsystem-Listener auf 830 fehlt.
- **Fix:** `netconf-yang` aktivieren.
- **Eingebaut:**

```diff
- netconf-yang
```

## Ticket 3 (CSR1)

- **Symptom:** `curl https://…/restconf/` hängt oder bricht mit Connection refused ab, SSH funktioniert.
- **So findest du es:** `curl` bekommt keine Verbindung. `show ip http server secure status` meldet den HTTPS-Server als deaktiviert.
- **Ursache:** HTTPS-Server ist ausgeschaltet; RESTCONF braucht `ip http secure-server`.
- **Fix:** `ip http secure-server` aktivieren.
- **Eingebaut:**

```diff
- ip http secure-server
+ no ip http secure-server
```

## Ticket 4 (CSR1)

- **Symptom:** Beim Link-Flap auf Gi2 erscheint die EEM-Syslog-Zeile nie, `show event manager policy registered` zeigt das Applet.
- **So findest du es:** `show event manager history events` zeigt kein ausgelöstes Ereignis. Vergleiche das Pattern mit dem echten Text in `show logging`.
- **Ursache:** Das Pattern nutzt die Kurzform `Gi2`, der Syslog-Text enthält `GigabitEthernet2`.
- **Fix:** Pattern auf den vollständigen Interface-Namen anpassen.
- **Eingebaut:**

```diff
- event syslog pattern "Interface GigabitEthernet2, changed state"
+ event syslog pattern "Interface Gi2, changed state"
```

## Ticket 5 (R2)

- **Symptom:** `show track 1` auf CSR1 ist Down (IP SLA 2.2.2.2 schlägt fehl), der gewöhnliche Ping funktioniert aber.
- **So findest du es:** `show ip sla statistics` auf CSR1 meldet Timeouts. Vergleiche `show ip route 1.1.1.1` mit der konfigurierten Default-Route auf R2. Ein unerreichbarer Next Hop kann die Installation ganz verhindern.
- **Ursache:** R2 hat die Rückroute zu CSR1 verfehlt: Default-Route zeigt auf eine falsche Adresse, Echo-Reply kann nicht zurück.
- **Fix:** Entferne die falsche Default-Route und setze sie über 10.0.12.1. Auch eine spezifische Rückroute zu 1.1.1.1 stellt die Messung wieder her, lässt aber den Fehler an der Default-Route bestehen.
- **Eingebaut:**

```diff
- ip route 0.0.0.0 0.0.0.0 10.0.12.1
+ ip route 0.0.0.0 0.0.0.0 10.0.12.11
```

