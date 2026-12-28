# Fehlerliste – Lab 17 – QoS mit MQC: Markieren, Policing, Shaping, LLQ

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R1)

- **Symptom:** H1 sendet Pakete mit EF, die Klasse VOICE zählt sie nicht. **Soll:** Fünf EF-Pings von H1 erhöhen den VOICE-Zähler.
- **So findest du es:** `show policy-map interface` zeigt bei VOICE 0 Pakete. `show class-map VOICE` zeigt `match-all` mit zwei DSCP-Werten.
- **Ursache:** `match-all` mit zwei verschiedenen DSCP-Werten kann nie zutreffen (ein Paket hat genau einen DSCP).
- **Fix:** `match-any` verwenden oder nur `match dscp ef` behalten.
- **Eingebaut:**

```diff
- class-map match-any VOICE
-  match dscp ef
+ class-map match-all VOICE
+  match dscp ef
+  match dscp cs5
```

## Ticket 2 (R1)

- **Symptom:** Am WAN-Ausgang wird der Verkehr weder geformt noch priorisiert. **Soll:** Die WAN-Policy wirkt auf Pakete von H1 zu SRV.
- **So findest du es:** `show policy-map interface Gi0/1` zeigt keine Policy. `show running-config | include service-policy` findet sie unter Gi0/0.
- **Ursache:** Die Ausgangs-Policy hängt am LAN-Interface Gi0/0 statt am WAN-Interface Gi0/1; dort entsteht der Engpass.
- **Fix:** Policy an Gi0/1 (output) binden.
- **Eingebaut:**

```diff
- interface GigabitEthernet0/1
-  service-policy output WAN
+ interface GigabitEthernet0/0
+  service-policy output WAN
```

## Ticket 3 (R1)

- **Symptom:** Der Verkehr zum WAN ist viel langsamer als vereinbart. **Soll:** Die Policy formt auf 2 Mbit/s.
- **So findest du es:** `show policy-map interface Gi0/1` zeigt eine Shaping-Rate von 20 000 bit/s, also 1 % des Sollwerts.
- **Ursache:** `shape average` erwartet bit/s. Eingetragen sind 20 000 bit/s statt 2 000 000 bit/s (2 Mbit/s), zwei Nullen fehlen.
- **Fix:** Rate auf 2000000 korrigieren.
- **Eingebaut:**

```diff
- shape average 2000000
+ shape average 20000
```

## Ticket 4 (R1)

- **Symptom:** Auch Pings vom Gast H3 landen in der Klasse VOICE. **Soll:** Nur H1 erhöht den VOICE-Zähler und behält am WAN-Ausgang EF.
- **So findest du es:** `show policy-map interface` am LAN zeigt in der Gast-Klasse `set dscp ef`. In der Voice-Klasse am WAN tauchen Pakete von H3 auf.
- **Ursache:** Der Gast-Verkehr wird auf DSCP EF gesetzt statt auf Default und begrenzt: Missbrauch der Trust Boundary.
- **Fix:** Auf `set dscp default` und einen Policer zurückstellen.
- **Eingebaut:**

```diff
- policy-map MARK
-  class GUEST-CM
-   set dscp default
-   police rate 256000 bps conform-action transmit exceed-action drop
+ policy-map MARK
+  class GUEST-CM
+   set dscp ef
```

## Ticket 5 (R1)

- **Symptom:** Unter Last schwankt die Verzögerung der Sprache, obwohl die Klasse VOICE Pakete zählt. In `show policy-map interface Gi0/1` fehlt der Zusatz `Strict Priority`.
- **So findest du es:** `show policy-map interface Gi0/1` zeigt bei VOICE `Bandwidth 20 (%)` statt `Strict Priority`. In `show running-config | section policy-map QUEUE` steht `bandwidth percent 20`.
- **Ursache:** VOICE bekommt nur eine Mindestbandbreite und keine Prioritätswarteschlange. Pakete der Klasse müssen sich dann in die gewöhnliche Reihenfolge einreihen und warten hinter anderem Verkehr.
- **Fix:** `priority percent 20` statt `bandwidth percent 20` in der Klasse VOICE von QUEUE setzen.
- **Eingebaut:**

```diff
-      priority percent 20
+      bandwidth percent 20
```
