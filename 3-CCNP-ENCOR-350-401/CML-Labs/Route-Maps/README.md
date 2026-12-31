# Route Maps für CCNP ENCOR 350-401

[Zur Labübersicht](../) · Acht eigenständige Übungen mit IOSv. Für den Einstieg empfehlen sich RM01 → RM02 → RM05 → RM06 → RM08. Die Vertiefungen zu Redistribution, Tags und Communities bereiten auch auf ENARSI vor. Die Zeitangaben gelten pro Durchgang.

| Lab | Thema | Bezug und Zeit | Router |
|---|---|---|---|
| [RM01](RM01/) | Sequenzen und implizites Deny | 3.2.c · 20 min | 2 |
| [RM02](RM02/) | Standard-ACL und Prefix List | 3.2.c · 25 min | 2 |
| [RM03](RM03/) | Selektive Redistribution | Vertiefung zu 3.2.a/b · 35 min | 3 |
| [RM04](RM04/) | Rückverteilung mit Tags verhindern | Vertiefung · 40 min | 4 |
| [RM05](RM05/) | PBR mit zwei WAN-Ausgängen | 3.2.d · 25 min | 4 |
| [RM06](RM06/) | BGP-Pfadwahl in drei Versuchen | 3.2.c + Vertiefung · 45 min | 3 |
| [RM07](RM07/) | Communities übertragen und auswerten | Vertiefung zu 3.2.c · 30 min | 2 |
| [RM08](RM08/) | Ticket · Freigabe mit Nebenwirkung | 3.2.c · 20 min | 2 |

## So arbeitest du mit den Labs

1. Lade im jeweiligen Ordner die YAML-Datei über **Raw** herunter. Importiere in Cisco Modeling Labs 2.x über **Import Lab** genau einen Stand. Du brauchst das IOSv-Image deiner CML-Installation.
2. Wähle **topology.yaml** zum Aufbau, **topology-repair.yaml** für das Ticket oder **topology-solution.yaml** zum Vergleichen. Die Stände sind unabhängig. Starte alle Knoten und lies den Auftrag im Notizen-Tab.
3. Prüfe mit `show ip interface brief` die Links. Bei BGP muss `show ip bgp summary` für jeden Peer eine Zahl in State/PfxRcd zeigen. Auch 0 bedeutet hier eine aktive Sitzung. Die statischen Null0-Netze dienen als BGP-Testpräfixe. Verwende dafür die BGP-Tabelle als Nachweis.
4. Notiere vor jeder Änderung deine Vorhersage. Prüfe danach einen Treffer und einen Gegenfall. Bei BGP aktualisierst du nach Policy-Änderungen die betroffene Richtung mit einem Soft-Reset. Die Lösungen stehen aufklappbar im jeweiligen README.
5. Bewerte dich mit je einem Punkt für korrekten Treffer, Gegenprobe, Erklärung der Reihenfolge und Reparatur ohne Nebenwirkung. Diese Zusatzreihe nutzt manuelle Abnahme und läuft unabhängig vom Hauptlab-Grader.

## Was bedeutet ein fehlender Treffer?

Eine Liste mit deny liefert für das zugehörige match keinen Treffer. IOS prüft dann die nächste Sequenz. Eine passende deny-Sequenz der Route Map beendet dagegen die Auswertung. Bei BGP und Redistribution entfällt damit die Freigabe. Bei PBR übernimmt die normale Routingtabelle. Eine Sequenz ohne match trifft alle verbleibenden Kandidaten.

Für längere Szenarien eignen sich [eBGP](../03-eBGP-Policy/), [PBR mit IP SLA](../04-PBR-IPSLA/), [Communities](../26-iBGP-RouteReflector-Communities/) und [Routing-Fehlersuche](../30-Capstone-Routing-Troubleshooting/).
