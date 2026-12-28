# Fehlerliste – Lab 03 – eBGP Dual-Homing und Policy

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** Die BGP-Sitzung R1–R2 kommt nicht hoch. **Soll:** `show ip bgp summary` zeigt eine Präfixzahl statt eines Zustands.
- **So findest du es:** Das Log zeigt `%BGP-3-NOTIFICATION … peer in wrong AS`. `show ip bgp summary` listet den Nachbarn mit der konfigurierten, falschen AS.
- **Ursache:** Auf R1 ist die erwartete Remote-AS 65011 statt 65010 eingetragen.
- **Fix:** `remote-as 65010` setzen.
- **Eingebaut:**

```diff
- neighbor 10.12.0.2 remote-as 65010
+ neighbor 10.12.0.2 remote-as 65011
```

## Ticket 2 (R1)

- **Symptom:** Beide Providerpfade sind da, aber ISP-A wird nicht zuverlässig bevorzugt. **Soll:** R1 wählt ISP-A, auch wenn diese Sitzung als letzte hochkommt.
- **So findest du es:** Vergleiche auf R1 die Präfixdetails beider Pfade. Mit `show running-config | include neighbor 10.12.0.2 route-map` siehst du nach Ticket 3 TO-ISPA out. Die Eingangsbindung FROM-ISPA in fehlt.
- **Ursache:** FROM-ISPA ist vorhanden, aber eingehend nicht am Peer gebunden. Beide Pfade verwenden die Standardpräferenz. Der Nachweis ist der fehlende Wert 200 am ISP-A-Pfad.
- **Fix:** `neighbor 10.12.0.2 route-map FROM-ISPA in`, danach `clear ip bgp 10.12.0.2 soft in`.
- **Eingebaut:**

```diff
-  neighbor 10.12.0.2 route-map FROM-ISPA in
```

## Ticket 3 (R1)

- **Symptom:** Dein AS dient als Transit: Bei getrenntem R2–R4-Link lernt R2 das Netz 198.51.100.0/24 über R1. **Soll:** R2 lernt es nicht mehr von R1, R1 selbst behält es.
- **So findest du es:** `show ip bgp neighbors 10.12.0.2 advertised-routes` auf R1 enthält auch Präfixe von ISP-B.
- **Ursache:** Der Ausgangsfilter zu ISP-A fehlt; R1 reicht ISP-B-Routen weiter.
- **Fix:** `neighbor 10.12.0.2 route-map TO-ISPA out` setzen. Auf R1 `clear ip bgp 10.12.0.2 soft out` ausführen. Bei weiterhin ausgeschaltetem R2–R4-Link muss der ISP-B-Pfad auf R1 bleiben und auf R2 verschwinden. Anschließend R2 Gi0/1 wieder aktivieren.
- **Eingebaut:**

```diff
-  neighbor 10.12.0.2 route-map TO-ISPA out
```

## Ticket 4 (R4)

- **Symptom:** R1 hat keine Route zu 198.51.100.1. **Soll:** R1 hat 198.51.100.0/24 über ISP-B installiert.
- **So findest du es:** `show ip bgp` auf R4 enthält 198.51.100.0/24 nicht. Vergleiche das `network`-Statement mit `show ip route 198.51.100.0`: Die Maske muss exakt passen.
- **Ursache:** Das `network`-Statement passt (Maske /25) nicht zur Route in der RIB (/24), also wird nichts angekündigt.
- **Fix:** Maske auf 255.255.255.0 korrigieren.
- **Eingebaut:**

```diff
-  network 198.51.100.0 mask 255.255.255.0
+  network 198.51.100.0 mask 255.255.255.128
```

## Ticket 5 (R1)

- **Symptom:** Beide Provider kennen dein Netz 203.0.113.0/24 nicht. **Soll:** Beide führen es in `show ip bgp`, und 203.0.113.10 antwortet.
- **So findest du es:** `show ip bgp` auf R1 hat 203.0.113.0/24 nicht als lokale Route. `show ip route 203.0.113.0` zeigt nur ein /25 nach Null0, das `network`-Statement verlangt aber /24.
- **Ursache:** Die Null0-Anker-Route (/25) stimmt nicht mit dem `network`-Statement (/24) überein.
- **Fix:** Anker-Route auf /24 korrigieren.
- **Eingebaut:**

```diff
- ip route 203.0.113.0 255.255.255.0 Null0
+ ip route 203.0.113.0 255.255.255.128 Null0
```

