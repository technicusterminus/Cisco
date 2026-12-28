# Lab 07 · Lösung zu Teil D

## Stufe 1

```
! R1 und R2
interface GigabitEthernet0/0.10
 standby 10 authentication md5 key-string HsrpLab123
! nur R1
interface GigabitEthernet0/0.10
 standby 10 preempt delay minimum 60
```

- **Einseitig gesetzt:** Beide verwerfen die Hellos des anderen. Nach Ablauf der Hold-Zeit halten sich **beide** für Active, und beide beantworten ARP für 10.10.10.1. Im Log stehen Meldungen zur Authentisierung.
- **Rückwechsel:** R1 übernimmt frühestens nach 60 Sekunden. Miss die Zeit, statt sie nur aus der Konfiguration abzulesen.
- **Erste Übernahme:** nein. Fällt R1 ganz aus, wartet R2 nur die Hold-Zeit ab. Die Verzögerung steht auf R1 und betrifft nur dessen Preemption.

## Stufe 2

**Stand aus Teil A:** Track 1 beobachtet nur das Line-Protocol, das oben bleibt. HSRP wechselt nicht. R1 verliert die OSPF-Nachbarschaft zu R3, weil dessen Hellos ihn nicht mehr aufführen, und lernt 8.8.8.8 über R2. H1 sendet also zu R1, R1 weiter zu R2: ein Umweg, aber kein Ausfall.

**Track auf die Route** hilft nicht. Die Route existiert weiter, nur über einen anderen Next Hop. Das Objekt bleibt Up.

```
! R1
ip sla 10
 icmp-echo 10.0.13.2 source-interface GigabitEthernet0/2
 timeout 2000
 frequency 5
ip sla schedule 10 life forever start-time now
track 3 ip sla 10 reachability
track 10 list boolean and
 object 1
 object 3
interface GigabitEthernet0/0.10
 no standby 10 track 1
 standby 10 track 10 decrement 20
```

| Zustand | Track 1 | Track 3 | Track 10 | R1 | Active |
|---|---|---|---|---|---|
| Normalbetrieb | Up | Up | Up | 110 | R1 |
| `STILLE` aktiv | Up | **Down** | Down | 90 | R2 |
| Interface aus | **Down** | Down | Down | 90 | R2 |

`boolean and` heißt: Die Liste ist nur Up, wenn **alle** Objekte Up sind. Fällt eines aus, wird sie Down. Mit `boolean or` würde ein einziges gesundes Objekt genügen, und Zustand 2 bliebe unbemerkt.

## Stufe 3

```
! R2 (R1 ebenso, dort priority 100)
fhrp version vrrp v3
interface GigabitEthernet0/0.20
 vrrp 20 address-family ipv4
  priority 110
  address 10.10.20.1 primary
```

- **Gemischter Betrieb:** Beide Router werden Master. Sie werten die Ankündigungen der jeweils anderen Version nicht aus.
- **Alte Konfiguration:** Rechne damit, dass die Zeilen der Version 2 beim Umschalten wegfallen. Sichere sie vorher mit `show running-config | section 0/0.20`.
- **Passwort:** VRRPv3 kennt keine Authentisierung mehr. Schutz muss von Layer 2 kommen.

**Mögliche Reihenfolge**

1. Konfiguration beider Router sichern und die neuen Zeilen vorbereiten.
2. Auf R1 die alte VRRP-Gruppe 20 entfernen. R2 bleibt alleiniger Master.
3. R1 auf Version 3 umstellen, Gruppe 20 neu anlegen, aber mit `shutdown` in der VRRP-Gruppe.
4. R2 auf Version 3 umstellen und Gruppe 20 sofort neu anlegen. Hier entsteht die einzige kurze Lücke.
5. Auf R2 prüfen, dass er Master ist.
6. Auf R1 die Gruppe mit `no shutdown` aktivieren.

So gibt es zu keinem Zeitpunkt zwei Master. Kennt dein Image `shutdown` in der Gruppe nicht, lege die Gruppe auf R1 erst in Schritt 6 an.
