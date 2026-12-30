# Lab 03 · Lösung zu den Grundlagen

## Schritt 1

```
R2(config)# router bgp 65010
R2(config-router)# neighbor 10.12.0.1 remote-as 65001
```

Port 179 hat der angerufene Router, den zufälligen Port der Anrufer. Wer anruft, ist nicht festgelegt und kann beim nächsten Aufbau wechseln.

## Schritt 2

```
R2(config-router)# neighbor 10.12.0.1 password BgpLab123
```

## Schritt 3

Meldung auf R1 mit Zielport 179:

| Frage | Antwort |
|---|---|
| `from` | 10.12.0.2, also R2 (Absender) |
| `to` | 10.12.0.1, also R1 (Empfänger) |
| Ausgegeben von | R1, denn der Empfänger prüft die Prüfsumme |
| `neighbor` auf R1 | 10.12.0.2, die Adresse der Gegenseite |

- **3a:** `Invalid MD5 digest`. Eine Prüfsumme kommt an, passt aber nicht zum eigenen Passwort.
- **3b:** `No MD5 digest`. Die Gegenseite schickt keine Prüfsumme mit.

## Schritt 4

```
! R1
router bgp 65001
 neighbor PROVIDER peer-group
 neighbor PROVIDER password BgpLab123
 neighbor 10.12.0.2 remote-as 65010
 neighbor 10.12.0.2 peer-group PROVIDER
 neighbor 10.13.0.2 remote-as 65020
 neighbor 10.13.0.2 peer-group PROVIDER
```

```
! R2
router bgp 65010
 neighbor KUNDE peer-group
 neighbor KUNDE password BgpLab123
 neighbor 10.12.0.1 remote-as 65001
 neighbor 10.12.0.1 peer-group KUNDE
```

```
! R3
router bgp 65020
 neighbor 10.13.0.1 remote-as 65001
 neighbor 10.13.0.1 password BgpLab123
```

Die verschiedenen Gruppennamen stören nicht. Der Name gilt nur lokal und wird nie übertragen. Gleich sein muss das Passwort.

## Schritt 5

Eine Gruppe `PROVDER` gibt es nicht. IOS lehnt den Befehl ab und verlangt sinngemäß zuerst `remote-as` oder `peer-group`. R2 bekommt darüber kein Passwort. Gäbe es zufällig eine zweite Gruppe dieses Namens, nähme IOS den Befehl an, und R2 bliebe trotzdem ohne Passwort. Entscheidend ist, dass Passwort und Nachbar an **derselben** Gruppe hängen.

## Schritt 6

Router A hat die Meldung ausgegeben, also ist er der Empfänger: A = 172.16.8.1, B = 172.16.5.9.

```
! Router A                                    ! Router B
 neighbor EDGE peer-group                      neighbor EDGE peer-group
 neighbor EDGE password Geheim1                neighbor EDGE password Geheim1
 neighbor 172.16.5.9 remote-as <AS von B>      neighbor 172.16.8.1 remote-as <AS von A>
 neighbor 172.16.5.9 peer-group EDGE           neighbor 172.16.8.1 peer-group EDGE
```

Die Adressen liegen in verschiedenen Netzen. Damit eine solche Sitzung wirklich zustande kommt, braucht es zusätzlich Erreichbarkeit und meist `update-source`, bei eBGP auch `ebgp-multihop`.

[Zurück zu den Aufgaben](../GRUNDLAGEN.md)
