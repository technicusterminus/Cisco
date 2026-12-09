# Lösung Aufgabe 7 – Vergleich der beiden Controller-APIs

| Merkmal | Catalyst Center | SD-WAN Manager |
|---|---|---|
| Anmeldung | `POST /dna/system/api/v1/auth/token` mit HTTP Basic Auth | `POST /j_security_check` als Formular mit `j_username` und `j_password` |
| Erfolg erkennen | Statuscode 200 und ein Token im JSON (`Token`) | Cookie `JSESSIONID` gesetzt und keine HTML-Anmeldeseite im Body |
| Bei jedem Aufruf | Header `X-Auth-Token: <Token>` | Cookie `JSESSIONID` (die Session schickt es selbst mit) |
| Zusätzlich beim Schreiben | nichts, die Rolle entscheidet | Header `X-XSRF-TOKEN` mit dem Wert aus `GET /dataservice/client/token` |
| Nutzdaten | Schlüssel `response` | Schlüssel `data`, Metadaten unter `header` |
| Große Listen | `offset` (1-basiert) und `limit` | `scrollId` aus `pageInfo`, weiter solange `hasMoreData` wahr ist |
| Falsche Zugangsdaten | 401 | 200 mit HTML-Seite |
| Fehlende Berechtigung | 403 | 403 (auch bei fehlendem XSRF-Token) |

## Antworten

1. **Der Fehler fällt erst beim nächsten Aufruf auf.** Die abgelehnte Anmeldung kommt ebenfalls mit 200 zurück, nur mit der HTML-Anmeldeseite und ohne `JSESSIONID`. Der erste Datenabruf scheitert dann mit 401 oder liefert HTML statt JSON, und die Fehlermeldung zeigt auf die falsche Stelle. Deshalb prüft der Client das Cookie und den Inhalt, nicht nur den Statuscode.
2. **Es verhindert Cross-Site Request Forgery.** Ein Browser schickt das Sitzungscookie automatisch mit, auch wenn eine fremde Webseite den Aufruf auslöst. Das XSRF-Token muss der Client dagegen ausdrücklich in einen Header schreiben, und das kann eine fremde Seite nicht. Lesende Aufrufe ändern nichts, deshalb verzichtet der Manager dort darauf.
3. **Die Verwaltungs- bzw. System-IP und die Seriennummer.** Im Catalyst Center ist das `managementIpAddress` (oder `serialNumber`), im SD-WAN Manager die `system-ip` (`deviceId`). Hostnamen sind frei wählbar, können doppelt vorkommen und sich ändern.
4. **Die Control Plane.** Die Abfrage zeigt die DTLS- oder TLS-Verbindungen des Edges zu vSmart (Controller), vBond (Validator) und vManage. Ist ein Edge per Ping erreichbar, die Control Connection aber `down`, stimmt meist die Kontrollebene nicht: Zertifikat, Uhrzeit, Organisationsname, die vBond-Adresse oder eine Firewall, die DTLS blockiert. Ohne Control Connection bekommt der Edge keine Policies und keine OMP-Routen.
