# Fehlerliste – Lab 07 – First-Hop-Redundanz: HSRP, VRRP und GLBP

**Spoiler.** Erst nach eigener Fehlersuche lesen.

## Ticket 1 (R2)

- **Symptom:** In der HSRP-Gruppe 10 melden sich beide Router als `Active`. **Soll:** R1 ist Active, R2 ist Standby.
- **So findest du es:** `show standby brief` auf R1 und R2 vergleichen: Die Spalte „Virtual IP“ zeigt verschiedene Adressen.
- **Ursache:** Die virtuelle IP auf R2 (10.10.10.10) weicht von R1 (10.10.10.1) ab; beide glauben, einzige Active zu sein.
- **Fix:** VIP auf R2 an R1 angleichen.
- **Eingebaut:**

```diff
- standby 10 ip 10.10.10.1
+ standby 10 ip 10.10.10.10
```

## Ticket 2 (R1)

- **Symptom:** Fällt der Uplink R1 Gi0/2 aus, bleibt R1 HSRP Active und VLAN 10 ist abgeschnitten. **Soll:** Bei ausgefallenem Uplink ist R2 Active.
- **So findest du es:** `show standby` auf R1 nach dem Abschalten des Uplinks: Die Priorität sinkt nur auf 105. `show track 1` ist Down, der Decrement reicht aber nicht.
- **Ursache:** Decrement 5 senkt die Priorität nur auf 105, R2 hat 100: kein Wechsel.
- **Fix:** Decrement größer als die Differenz (z. B. 20).
- **Eingebaut:**

```diff
-  standby 10 track 1 decrement 20
+  standby 10 track 1 decrement 5
```

## Ticket 3 (R2)

- **Symptom:** In VLAN 20 sind beide Router `Master`, Hosts erhalten unregelmäßig Antworten. **Soll:** Es gibt einen Master und einen Backup.
- **So findest du es:** `show vrrp brief` auf R1 und R2: Die Gruppennummern unterscheiden sich, beide sind Master ihrer eigenen Gruppe.
- **Ursache:** VRRP-Gruppennummer 21 auf R2 statt 20: Die Router bilden getrennte Gruppen mit derselben VIP.
- **Fix:** Gruppen-ID auf 20 korrigieren (und `priority 110` ebenfalls unter Gruppe 20).
- **Eingebaut:**

```diff
-  vrrp 20 ip 10.10.20.1
+  vrrp 21 ip 10.10.20.1
```

## Ticket 4 (R1)

- **Symptom:** Der Uplink R1 Gi0/2 ist zurück, R2 bleibt trotzdem Active. **Soll:** R1 übernimmt von selbst wieder.
- **So findest du es:** `show standby` auf R1 zeigt Priorität 110, aber keine Zeile „Preemption enabled“.
- **Ursache:** Ohne `preempt` übernimmt der Router mit höherer Priorität die Active-Rolle nicht zurück.
- **Fix:** `standby 10 preempt` ergänzen.
- **Eingebaut:**

```diff
-  standby 10 preempt
```

