# Lab 26 – iBGP mit Route Reflector, Local Preference und Communities

[Automatische Bewertung](../Bewertung.md) · Im ENCOR-Verzeichnis `python Labs-Quelle/abnahme.py 26` starten.

**Erster Durchgang:** Importiere `topology.yaml` als neues CML-Lab. Starte die Knoten und warte auf die Konsolen. Auf R1 mit `show ip route 10.255.0.2` den OSPF-Weg zur R2-Loopback prüfen. Erst wenn der Transport steht, iBGP darüber aufbauen.

**Dauer:** 100 min · **Niveau:** schwer · **Nodes:** 5× iosv

Ein AS mit drei Routern und zwei Upstream-Providern: iBGP über Loopbacks mit Route Reflector, `next-hop-self`, Pfadsteuerung per Local Preference und Markierung per Community. Der OSPF-Underlay liefert die Loopback-Erreichbarkeit.

**Lernziele:** Nach diesem Lab kannst du …

- iBGP mit Route Reflector und Loopback-Peering aufbauen.
- Next-Hop-Probleme in iBGP erkennen und mit `next-hop-self` lösen.
- Mit Local Preference und Communities den Ausgang des ganzen AS steuern.

| Deck-Tag | Thema | Karten im Kompendium |
|---|---|---|
| `Ziel::3.2.c` | Direktes eBGP | 61 |

**So arbeitest du:** Teil A = Bauen (importiere `topology.yaml`), Teil B = Reparieren (importiere `topology-repair.yaml`, dort ist alles gebaut, aber mit Fehlern), Teil C = Üben (Transferfragen zum Selbsttest). Lösungen und Fehlerursachen liegen in `solutions/`, erst nach eigenem Versuch öffnen.

## Topologie

```
                R1 (RR, AS 65001)
          Gi0/0 /          \ Gi0/1
     10.0.12.0/30        10.0.13.0/30
            R2              R3
       Gi0/1 │              │ Gi0/1
    192.0.2.0/30         192.0.2.4/30
          ISP1 (65100)    ISP2 (65200)
```

| Link | Netz |
|---|---|
| R1 Gi0/0 – R2 Gi0/0 | 10.0.12.0/30 (.1/.2) |
| R1 Gi0/1 – R3 Gi0/0 | 10.0.13.0/30 (.1/.2) |
| R2 Gi0/1 – ISP1 Gi0/0 | 192.0.2.0/30 (.1/.2) |
| R3 Gi0/1 – ISP2 Gi0/0 | 192.0.2.4/30 (.5/.6) |

Loopback0 (/32): R1 10.255.0.1, R2 10.255.0.2, R3 10.255.0.3. OSPF 1 Area 0 trägt die internen Netze (nicht die Provider-Links). Provider-Prefixe: ISP1 kündigt 203.0.113.0/24 und 198.51.100.0/24 an, ISP2 kündigt 203.0.113.0/24 und 198.18.0.0/24 an (gleicher Prefix von zwei Providern!).

## Teil A – Bauen
Arbeite die Schritte der Reihe nach ab. Jeder Schritt sagt dir, was du tust, woran du den Erfolg erkennst (**Prüfen**) und worüber du nachdenken sollst (**Denkfrage**). Die Antworten auf die Denkfragen stehen am Ende von Teil A. Bei **Erst vorhersagen** schreibst du deine Erwartung auf, *bevor* du den Befehl eingibst. Die Auflösung steht im **Prüfen** darunter. Lag die Vorhersage daneben, hast du die Stelle gefunden, an der dein Bild vom Protokoll noch nicht stimmt.

1. **Underlay prüfen.** OSPF 1 in Area 0 ist auf R1 bis R3 für die internen Links und Loopbacks vorkonfiguriert. Prüfe die Routen zu den beiden Nachbar-Loopbacks jeweils vor dem Aufbau der iBGP-Sitzungen.
   - **Prüfen:** Sende auf R2 `ping 10.255.0.1 source Loopback0` und auf R3 denselben Test zum Route Reflector. Prüfe anschließend von R2 `ping 10.255.0.3 source Loopback0`. Die feste Quelle testet auch die Rückroute zu der Adresse, von der später die iBGP-Sitzung aufgebaut wird.
2. **iBGP mit Route Reflector.** Mache R1 zum Route Reflector: `neighbor 10.255.0.2 remote-as 65001` und `neighbor 10.255.0.3 remote-as 65001`, jeweils mit `update-source Loopback0` und `route-reflector-client`. R2 und R3 peeren nur mit R1, ebenfalls über ihre Loopback.
   - **Prüfen:** `show ip bgp summary` auf R1 zeigt zwei Nachbarn Established.
   - **Denkfrage:** Warum bräuchte iBGP ohne Route Reflector eine Vollvermaschung? Wie verhindern ORIGINATOR_ID und CLUSTER_LIST Schleifen?
3. **eBGP zu den Providern.** Verbinde R2 mit ISP1 (AS 65100) und R3 mit ISP2 (AS 65200).
   - **Prüfen:** `show ip bgp summary` auf R2 und R3 zeigt die Provider Established, mit empfangenen Präfixen.
4. **Next-Hop setzen.** Die Provider-Links stehen nicht im OSPF. Setze auf R2 und R3 `neighbor 10.255.0.1 next-hop-self`.
   - **Erst vorhersagen:** Welchen Next-Hop zeigt R1 für die Provider-Präfixe vorher und nachher, und warum ist der alte nicht nutzbar?
   - **Prüfen:** `show ip bgp` auf R1 zeigt die Provider-Präfixe jetzt mit Next-Hop 10.255.0.2 bzw. .3 und dem Zeichen `>`.
   - **Denkfrage:** Was passiert ohne `next-hop-self`?
5. **Local Preference.** Lege auf R2 die Route-Map `ISP1-IN` mit `set local-preference 200` an und binde sie eingehend an ISP1.
   - **Erst vorhersagen:** Welchen Pfad wählt R3 nach der Änderung auf R2?
   - **Prüfen:** `show ip bgp 203.0.113.0` auf R3 zeigt den Pfad über R2 als besten.
   - **Denkfrage:** Warum gewinnt dieser Pfad, obwohl R3 einen direkten Weg zu ISP2 hat? Über welchen Ausgang leitet R3 ein Paket an 203.0.113.1? Prüfe den Hinweg mit `show ip cef 203.0.113.1` auf R3 und R1.
6. **Communities.** Ergänze in `ISP1-IN` die Zeile `set community 65001:100 additive`. Setze global `ip bgp-community new-format` und auf R1, R2 und R3 `neighbor … send-community`.
   - **Prüfen:** `show ip bgp community 65001:100` auf R3 zeigt die Präfixe von ISP1.
   - **Denkfrage:** Wozu sind Communities gut?
7. **Pfadauswahl wiederholen.** Schreibe die Best-Path-Reihenfolge aus dem Kopf auf und vergleiche mit dem Prüfungsbezug unten.
   - **Prüfen:** Vergleiche deine Liste mit dem Prüfungsbezug unten und zähle, wie viele Kriterien in der richtigen Reihenfolge stehen.

<details><summary>Antworten zu den Denkfragen</summary>

- **Zu 2:** Ein iBGP-Router gibt Routen, die er per iBGP gelernt hat, nicht an andere iBGP-Nachbarn weiter. So verhindert BGP Schleifen im eigenen AS. Ohne Hilfe muss deshalb jeder mit jedem peeren: n × (n − 1) ÷ 2 Sessions. Der Route Reflector darf Routen an seine Clients weiterreichen. ORIGINATOR_ID trägt die Router-ID des Ursprungs, ein Router verwirft Routen mit seiner eigenen ID. CLUSTER_LIST sammelt die Cluster-IDs der Reflectoren, ein Reflector verwirft Routen, in denen seine ID schon steht.
- **Zu 4:** iBGP gibt den Next-Hop des Providers (192.0.2.2) unverändert weiter. R1 und R3 kennen dieses Netz nicht, die Route ist „inaccessible“ und wird nicht benutzt.
- **Zu 5:** Local Preference steht in der Best-Path-Reihenfolge weit vorne, noch vor der Länge des AS-Pfads. 200 schlägt 100. R3 löst den BGP-Next-Hop 10.255.0.2 über R1 auf; R1 leitet zum Ausgang R2 weiter. Eine Echo-Antwort hängt zusätzlich vom Rückweg zur gewählten Quelladresse ab.
- **Zu 6:** Mit einer Community markierst du Routen. Andere Router können dann nach dieser Markierung handeln, etwa Local Preference setzen oder filtern, ohne Prefix-Listen zu pflegen.

</details>

## Teil B – Reparieren

Arbeitsfolge für den gemeinsamen Startstand: 6 → 1 → 5 → 2 → 3 → 4. Behalte jede Korrektur für die nächste Etappe bei. Nimm nur vorübergehende Testeingriffe zurück. Die Symptomangaben gelten jeweils nach den vorangehenden Reparaturen.

Importiere `topology-repair.yaml`. Alle Geräte sind vollständig konfiguriert, aber es stecken **6 Fehler** drin. Behandle jede Meldung als Ticket: erst Symptom nachstellen, dann die Ursache eingrenzen (Layer für Layer), dann beheben und das Ergebnis beweisen. Ändere nur, was kaputt ist.

**Ticket 1:** Die iBGP-Sitzung R1–R3 kommt nicht hoch, R1–R2 läuft. **Soll:** Beide Sitzungen zeigen eine Präfixzahl.

**Ticket 2:** R1 bekommt 198.51.100.0/24 von R2, kann die Route aber nicht nutzen, und auf R3 fehlt sie. **Soll:** R1 und R3 haben das Netz in der Routingtabelle.

**Ticket 3:** Der Verkehr zu 203.0.113.0/24 verlässt das AS über ISP2. **Soll:** Alle Router bevorzugen ISP1.

**Ticket 4:** R2 setzt die Community 65001:100, auf R3 kommt sie nicht an. **Soll:** `show ip bgp community 65001:100` zeigt sie auch auf R3.

**Ticket 5:** Die eBGP-Sitzung R3–ISP2 kommt nicht dauerhaft hoch. **Soll:** Sie bleibt stehen.

**Ticket 6:** R1 und R3 erreichen die Loopback 10.255.0.2 von R2 nicht, obwohl die Links stehen. **Soll:** 10.255.0.2 antwortet.

## Hinweise zu Teil B

Jeder Hinweis nennt, wo du messen kannst. Manche nennen die Ursache fast wörtlich. Nimm sie erst nach einem eigenen Versuch.

<details><summary>Hinweis zu Ticket 1</summary>

Nach der Reparatur von Ticket 6 läuft R1–R2. Die Sitzung R1–R3 bleibt in `Active` oder `Idle`. Prüfe auf R1 die Erreichbarkeit von 10.255.0.3 mit Quelle Loopback0. Vergleiche in `show ip bgp summary` die letzte Spalte beider Nachbarn. Woran erkennst du eine aufgebaute Sitzung, selbst wenn der Peer noch kein Präfix liefert?

</details>

<details><summary>Hinweis zu Ticket 2</summary>

Nach Wiederherstellung der Sitzungen sieht R1 für das ISP1-exklusive 198.51.100.0/24 einen unerreichbaren Next Hop. R3 erhält dieses Präfix nicht vom RR.

</details>

<details><summary>Hinweis zu Ticket 3</summary>

Der Verkehr zu 203.0.113.0/24 verlässt das AS über ISP2, obwohl ISP1 bevorzugt sein soll.

</details>

<details><summary>Hinweis zu Ticket 4</summary>

R3 zeigt `show ip bgp community 65001:100` leer, obwohl R2 die Community setzt und R1 sie hat.

</details>

<details><summary>Hinweis zu Ticket 5</summary>

Die eBGP-Sitzung R3–ISP2 kommt nicht dauerhaft hoch. Beobachte mehrere Verbindungsversuche und prüfe die Notification im Log.

</details>

<details><summary>Hinweis zu Ticket 6</summary>

R1 und R3 erreichen 10.255.0.2 nicht, die iBGP-Session zu R2 bleibt unten, obwohl der Link steht.

</details>

## Verifikation
```
show ip bgp summary
show ip bgp
show ip bgp 203.0.113.0
show ip bgp community 65001:100
show ip route bgp
```

| Befehl | Das solltest du sehen |
|---|---|
| `show ip bgp summary` auf R1 | zwei iBGP-Peers (die Clients) |
| `show ip bgp 203.0.113.0` auf R3 | bester Pfad über R2, Next-Hop 10.255.0.2, LocPrf 200 |
| `show ip route bgp` auf R3 | 198.18.0.0/24 direkt über ISP2 |

## Teil C – Üben

Beantworte zuerst selbst, dann klappe die Antwort auf.

1. R1 sieht das ISP1-exklusive Präfix als `inaccessible`. Warum fehlt es auf R3, und wo korrigierst du den Next Hop?
<details><summary>Antwort</summary>

**Der Next-Hop 192.0.2.2 ist im IGP unbekannt.** iBGP gibt den eBGP-Next-Hop unverändert weiter, und R1 kann ihn nicht auflösen. Der RR reflektiert diesen unbrauchbaren Pfad nicht an R3. Lösung: `next-hop-self` auf R2 zum RR, oder die Provider-Links ins IGP aufnehmen, z. B. als passives OSPF-Interface.

</details>

2. Warum reicht `route-reflector-client` allein nicht, wenn Communities beim Client ankommen sollen?
<details><summary>Antwort</summary>

**Weil Communities ohne `send-community` gar nicht verschickt werden.** Das gilt pro Nachbar und ist standardmäßig aus. Auch der RR muss `send-community` zum Client gesetzt haben.

</details>

3. Zwei Pfade zum selben Prefix: Local-Pref 200 mit AS-Pfad 3 Hops, Local-Pref 100 mit 1 Hop. Wer gewinnt?
<details><summary>Antwort</summary>

**Der Pfad mit Local Preference 200.** Local Preference steht in der Best-Path-Reihenfolge vor der Länge des AS-Pfads. Die drei Hops spielen also keine Rolle mehr.

</details>

4. Was unterscheidet die Communities `no-export` und `no-advertise`?
<details><summary>Antwort</summary>

**`no-export` hält eine Route im eigenen AS, `no-advertise` gibt sie an gar keinen Nachbarn weiter.** Mit `no-export` darf der Router die Route an iBGP-Nachbarn weitergeben, aber nicht an eBGP-Nachbarn. Mit `no-advertise` bleibt sie auf dem Router, der sie empfangen hat.

</details>

## Prüfungsbezug
- iBGP-Router geben iBGP-Routen nicht an andere iBGP-Nachbarn weiter. Route Reflector oder Confederation lösen das.
- Bei iBGP bleibt der Next-Hop unverändert, außer mit `next-hop-self`.
- Local Preference gilt im eigenen AS (Standard 100, höher gewinnt). MED gilt zwischen benachbarten AS (niedriger gewinnt).
- Communities werden nur mit `send-community` verschickt.
- Administrative Distanz: eBGP 20, iBGP 200.

## Lösungen

- `solutions/<Gerät>.cfg`: Konfiguration zu Teil A (ohne Basis-IP-Adressen)
- `solutions/FAULTS.md`: Fehlerliste zu Teil B (Spoiler!)
