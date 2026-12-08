# Fehlerliste – Lab 38 – Route-Maps als BGP-Policy: Communities, continue und Filter in beide Richtungen

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R2)

- **Symptom:** R1 bevorzugt 100.64.10.0/24 nicht über ISP-A. In `show ip bgp 100.64.10.0` auf R1 hat der Pfad über 10.0.12.2 Local Preference 100 und keine Community 65300:10. `FROM-A` auf R1 entspricht der Musterlösung.

Vergleiche die Communities dieses Präfixes auf R2 und auf R1. Belege die Reparatur mit `localpref 200` auf dem Pfad über 10.0.12.2.
- **So findest du es:** `show ip bgp 100.64.10.0` auf R2 zeigt `Community: 65300:10`, auf R1 fehlt sie beim Pfad über 10.0.12.2. `show ip bgp neighbors 10.0.12.1 | include [Cc]ommunity` auf R2 nennt keine `Community attribute sent to this neighbor`.
- **Ursache:** IOS sendet Communities nur an Nachbarn mit `send-community`. Ohne die Zeile auf R2 kommt das Präfix bei R1 ohne `65300:10` an, `match community C10` trifft nicht.
- **Fix:** Auf R2 unter `router bgp 65100`: `neighbor 10.0.12.1 send-community`, danach `clear ip bgp 10.0.12.1 soft out`.
- **Eingebaut:**

```diff
- neighbor 10.0.12.1 send-community
```

## Ticket 2 (R1)

- **Symptom:** 100.64.10.0/24 hat auf R1 über ISP-A korrekt Local Preference 200, trägt dort aber nicht die Herkunftsmarke 65001:100. Alle anderen Netze von ISP-A haben die Marke.
- **So findest du es:** `show route-map FROM-A` auf R1: Sequenz 10 hat kein `Continue`. `show ip bgp 100.64.20.0` trägt die Marke, `show ip bgp 100.64.10.0` nicht.
- **Ursache:** Ohne `continue` endet die Auswertung beim ersten Treffer. Nur Routen, die Sequenz 10 *nicht* treffen, erreichen Sequenz 20 und bekommen die Marke.
- **Fix:** In `FROM-A` Sequenz 10 `continue 20`, danach `clear ip bgp 10.0.12.2 soft in`.
- **Eingebaut:**

```diff
- continue 20
```

## Ticket 3 (R1)

- **Symptom:** R1 hat 100.64.30.128/25 in der BGP-Tabelle, über beide Provider.
- **So findest du es:** `show ip prefix-list TOO-LONG` auf R1 nennt `ge 26`. Das Präfix ist genau /25 und fällt nicht darunter.
- **Ursache:** `ge 26` fängt erst ab /26. Die Vorgabe „länger als /24“ verlangt `ge 25`.
- **Fix:** `ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 25`, danach `clear ip bgp * soft in`.
- **Eingebaut:**

```diff
-ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 25
+ip prefix-list TOO-LONG seq 5 permit 0.0.0.0/0 ge 26
```

## Ticket 4 (R1)

- **Symptom:** ISP-B beschwert sich: R1 kündige fremde Netze an. Auf R3 meldet `show ip bgp neighbors 10.0.13.1 routes` mehr als die zwei Netze des Kunden.
- **So findest du es:** `show ip bgp neighbors 10.0.13.2 advertised-routes` auf R1 enthält Netze von R4. `show ip as-path-access-list 1` nennt `.*`. `show ip bgp filter-list 1` listet die ganze Tabelle.
- **Ursache:** `.*` passt auf jeden AS-Pfad. Die ausgehenden Route-Maps lassen damit alles durch, R1 wird zum Transit zwischen den Providern.
- **Fix:** `no ip as-path access-list 1`, dann `ip as-path access-list 1 permit ^$`, danach `clear ip bgp * soft out`.
- **Eingebaut:**

```diff
-ip as-path access-list 1 permit ^$
+ip as-path access-list 1 permit .*
```

## Ticket 5 (R1)

- **Symptom:** 100.64.20.0/24 läuft über ISP-A statt über ISP-B. 100.64.10.0/24 hat auf beiden Pfaden Local Preference 200.
- **So findest du es:** `show route-map FROM-B` auf R1: Sequenz 10 prüft `C10`. `show ip bgp 100.64.20.0` nennt beim Pfad über 10.0.13.2 die Community 65300:20, aber LP 100.
- **Ursache:** `FROM-B` wertet die falsche Community-Liste aus. Damit bekommt über ISP-B das Netz mit 65300:10 die höhere Präferenz statt das mit 65300:20.
- **Fix:** In `FROM-B` Sequenz 10: `no match community C10`, `match community C20`, danach `clear ip bgp 10.0.13.2 soft in`.
- **Eingebaut:**

```diff
- match community C20
+ match community C10
```
