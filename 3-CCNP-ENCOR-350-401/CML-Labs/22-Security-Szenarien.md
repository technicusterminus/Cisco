# Lab 22 – Security-Szenarien: REST-API, Threat Defense, Endpoint, NGFW, TrustSec/MACsec

[Automatische Bewertung](Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 22` starten.

[Weiter zu D–F](Transfer.md) · Identität, Linkschutz, Befehlsrechte und Dienstzugriff an getrennten Messpunkten prüfen.

**Erster Durchgang:** Ohne CML. Lies Fall 1 zum API-Skript. Markiere die schützenswerte Information und beschreibe einen sinnvollen Umgang damit, bevor du den Lösungsschlüssel öffnest.

**Dauer:** ca. 2,5 h · **Art:** Fallstudien ohne CML (Papier-/Denkaufgaben mit Lösungsschlüssel)

Szenarien zu den Security-Themen, die sich nicht sinnvoll im CML nachstellen lassen. Du bewertest Entwürfe, liest Konfigurationen und begründest Entscheidungen.

**Lernziele:** Nach diesen Fällen kannst du …

- REST-Zugriffe sicher gestalten: Tokens, TLS und keine Passwörter im Code.
- Threat Defense, Endpoint Security und NGFW einordnen und ihre Aufgaben unterscheiden.
- TrustSec (SGT klassifizieren, verteilen, durchsetzen) und MACsec mit MKA erklären.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::5.3` | REST-API-Sicherheit | 27 |
| `Ziel::5.4.a` | Threat Defense | 29 |
| `Ziel::5.4.b` | Endpoint Security | 29 |
| `Ziel::5.4.c` | Next-Generation Firewall | 25 |
| `Ziel::5.4.d` | TrustSec und MACsec | 28 |

Warum ohne CML? Threat Defense, Endpoint-Schutz, Next-Generation-Firewalls und TrustSec brauchen ISE, Firewalls, Lizenzen oder Hardware, die sich in einer kostenfreien Lab-Umgebung nicht sinnvoll nachbauen lassen. Du übst hier stattdessen das, was die Prüfung fragt: Komponenten zuordnen, Entwürfe begründen, Konfigurationen lesen und Schwachstellen finden.

## Fall 1: Ein API-Skript im Git-Repository

**Szenario.** Ein Teamkollege veröffentlicht ein Python-Skript, das mit `requests.get(url, auth=('admin','Lab#2026!'), verify=False)` einen Controller abfragt. Das Skript liegt in einem Team-Repository.

**Aufgaben**

1. Nenne fünf Sicherheitsmängel.
2. Wie sähe eine bessere Variante aus (Secrets, TLS-Prüfung, Token, Rechte)?
3. Welcher HTTP-Statuscode erscheint bei fehlendem/ungültigem Token (401) und bei fehlender Berechtigung (403)?

**Lösung:** in [`22-Security-Szenarien-Loesungen.md`](22-Security-Szenarien-Loesungen.md) unter „Fall 1: Ein API-Skript im Git-Repository“. Erst nach eigener Bearbeitung öffnen.

## Fall 2: REST-API-Authentifizierungsverfahren vergleichen

**Szenario.** Für eine neue Automationsplattform stehen Basic Auth, API-Key, Bearer-Token (JWT/OAuth 2.0) und mTLS zur Wahl.

**Aufgaben**

1. Ordne zu: Wer hält welches Geheimnis, wie lange gültig, wie widerrufbar?
2. Welches Verfahren eignet sich für Dienst-zu-Dienst, welches für Nutzer mit Delegation (OAuth-Scopes)?
3. Wozu dienen Rate-Limiting, Eingabevalidierung und Audit-Logging an einer API?

**Lösung:** in [`22-Security-Szenarien-Loesungen.md`](22-Security-Szenarien-Loesungen.md) unter „Fall 2: REST-API-Authentifizierungsverfahren vergleichen“. Erst nach eigener Bearbeitung öffnen.

## Fall 3: Bedrohungsabwehr im Netz (Threat Defense)

**Szenario.** Ein Mitarbeiter öffnet einen präparierten Link. Ein Download-Trojaner startet, kontaktiert einen Command-and-Control-Server und scannt das interne Netz.

**Aufgaben**

1. Welche Schutzschichten greifen an welcher Stelle: DNS-Security, Web-/URL-Filter, IPS, Datei-Reputation/Sandboxing, Segmentierung, Endpoint-Schutz?
2. Was unterscheidet IDS und IPS (Inline, Aktion Block/Drop)? Wie funktionieren signaturbasierte und verhaltensbasierte Erkennung?
3. Wie hilft Threat Intelligence (Talos) und die Korrelation mehrerer Quellen (XDR)?

**Lösung:** in [`22-Security-Szenarien-Loesungen.md`](22-Security-Szenarien-Loesungen.md) unter „Fall 3: Bedrohungsabwehr im Netz (Threat Defense)“. Erst nach eigener Bearbeitung öffnen.

## Fall 4: Endpoint Security und Zugangskontrolle

**Szenario.** Laptops sollen nur ins Netz, wenn sie einen aktuellen Virenschutz und Patchstand haben. Gäste dürfen nur ins Internet.

**Aufgaben**

1. Welche Rolle haben 802.1X, ISE, Posture und MDM? Welcher Ablauf entsteht von der Anmeldung bis zur Zuweisung von VLAN/SGT/dACL?
2. Was leistet ein EDR gegenüber klassischem Virenschutz (Verhaltensüberwachung, Rückwärts-Analyse, Isolation)?
3. Wie behandelst du Geräte ohne Supplicant (IoT, Drucker): MAB, Profiling?

**Lösung:** in [`22-Security-Szenarien-Loesungen.md`](22-Security-Szenarien-Loesungen.md) unter „Fall 4: Endpoint Security und Zugangskontrolle“. Erst nach eigener Bearbeitung öffnen.

## Fall 5: Next-Generation Firewall: Regelwerk lesen

**Szenario.** Eine Secure Firewall (FTD, vom FMC verwaltet) hat folgende Access-Control-Regeln in dieser Reihenfolge: (1) Block `Social-Media` (Anwendung), (2) Allow `Web-Browsing` mit IPS und Dateirichtlinie, (3) Allow `Any` zu `DNS`, (4) Default Action: Block.

**Aufgaben**

1. Wie wird ein HTTPS-Aufruf auf eine Social-Media-Seite behandelt, wenn SSL-Entschlüsselung aus ist, und wie, wenn sie aktiv ist? Warum ist Application Visibility ohne Entschlüsselung eingeschränkt?
2. Welche Funktionen unterscheiden eine NGFW von einer zustandsbehafteten Firewall (AVC, URL-Filter, IPS, Malware-Schutz, Identity)?
3. Welche Rolle spielen Prefilter-Regeln, NAT-Policy und Default Action in der Verarbeitungsreihenfolge?

**Lösung:** in [`22-Security-Szenarien-Loesungen.md`](22-Security-Szenarien-Loesungen.md) unter „Fall 5: Next-Generation Firewall: Regelwerk lesen“. Erst nach eigener Bearbeitung öffnen.

## Fall 6: TrustSec: SGT klassifizieren, verteilen, durchsetzen

**Szenario.** Zwei Switches (Access und Distribution) sollen Verkehr zwischen `Employees (SGT 10)` und `Servers (SGT 20)` per SGACL steuern. Ein Teil der Switches kann keine Inline-Tags.

**Aufgaben**

1. Beschreibe Classification (statisch, dynamisch über 802.1X/ISE), Propagation (Inline Tagging, SXP) und Enforcement (SGACL).
2. Warum nutzt man SXP (TCP 64999), und wo setzt man Enforcement sinnvoll (nah am Ziel)?
3. Lies die Konfiguration: `cts role-based sgt-map 10.1.1.10 sgt 20`, `cts role-based enforcement`, `cts sxp enable`. Was bewirkt jede Zeile?

**Lösung:** in [`22-Security-Szenarien-Loesungen.md`](22-Security-Szenarien-Loesungen.md) unter „Fall 6: TrustSec: SGT klassifizieren, verteilen, durchsetzen“. Erst nach eigener Bearbeitung öffnen.

## Fall 7: MACsec und MKA zwischen zwei Switches

**Szenario.** Zwei Switches in getrennten Gebäuden sind über eine Dark-Fiber-Strecke verbunden. Der Verkehr soll auf Layer 2 verschlüsselt werden, ohne IPsec.

**Aufgaben**

1. Beschreibe MACsec (IEEE 802.1AE): Hop-by-Hop-Verschlüsselung, Integrität, Replay-Schutz, Overhead (SecTAG + ICV, bis zu 32 Byte), EtherType 0x88E5.
2. Wozu dient MKA (MACsec Key Agreement, 802.1X-2010)? Wie ist die Schlüsselhierarchie (CAK → SAK)?
3. Lies die Konfiguration: `key chain MKA macsec / key 01 / cryptographic-algorithm aes-128-cmac / key-string …`, `mka policy POL / macsec-cipher-suite gcm-aes-128`, `interface Gi1/0/1 / macsec / mka policy POL / mka pre-shared-key key-chain MKA`.
4. Wie vergleichst du MACsec und IPsec (Layer, Ende-zu-Ende vs. Hop-by-Hop, Overhead, Hardwareunterstützung)?

**Lösung:** in [`22-Security-Szenarien-Loesungen.md`](22-Security-Szenarien-Loesungen.md) unter „Fall 7: MACsec und MKA zwischen zwei Switches“. Erst nach eigener Bearbeitung öffnen.

## Fall 8: Defense in Depth: Entwurf für ein Rechenzentrum

**Szenario.** Ein Rechenzentrum mit Webserver, Anwendungsserver und Datenbank soll gegen externe und interne Angriffe geschützt werden.

**Aufgaben**

1. Schlage eine Segmentierung vor (Zonen, VRFs, SGTs) und platziere NGFW, IPS, WAF, Endpoint-Schutz.
2. Wie schützt du die Verwaltungsebene (AAA, MFA, Jump Host, Out-of-Band-Netz)?
3. Welche Protokollierung/Telemetrie brauchst du für die Erkennung (Syslog, NetFlow, Endpoint-Telemetrie, SIEM)?

**Lösung:** in [`22-Security-Szenarien-Loesungen.md`](22-Security-Szenarien-Loesungen.md) unter „Fall 8: Defense in Depth: Entwurf für ein Rechenzentrum“. Erst nach eigener Bearbeitung öffnen.

