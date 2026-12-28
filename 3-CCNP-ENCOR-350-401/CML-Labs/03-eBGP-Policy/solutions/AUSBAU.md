# Lab 03 · Lösung zu Teil D

## Stufe 1

```
! R4, nur für den Versuch
route-map FROM-ISPB permit 10
 set local-preference 200
router bgp 65100
 neighbor 10.34.0.1 route-map FROM-ISPB in
```

Danach auf R4 `clear ip bgp 10.34.0.1 soft in`. R4 wechselt auf ISP-B: Local Preference wird **vor** der AS-Pfad-Länge verglichen. Prepending ist nur ein Hinweis, den der Nachbar übergehen kann.

```
! R1
ip route 203.0.113.0 255.255.255.128 Null0
ip route 203.0.113.128 255.255.255.128 Null0
ip prefix-list NUR-24 seq 5 permit 203.0.113.0/24
route-map TO-ISPB permit 10
 match ip address prefix-list NUR-24
router bgp 65001
 network 203.0.113.0 mask 255.255.255.128
 network 203.0.113.128 mask 255.255.255.128
```

Danach auf R1 `clear ip bgp * soft out`. Die beiden `match`-Zeilen in `TO-ISPB` (AS-Pfad und Präfix) müssen **beide** zutreffen.

R4 hat drei Einträge: zwei /25 über ISP-A und das /24 über ISP-B. Für 203.0.113.10 gewinnt das /25, weil die Routing-Tabelle zuerst die **längste Übereinstimmung** sucht. Die Local Preference auf R4 wirkt nur noch auf das /24. Fällt R1–R2 aus, verschwinden die /25, und das /24 übernimmt.

`summary-only` unterdrückt die /25 gegenüber **allen** Nachbarn. R4 sieht dann nur noch das /24. Ohne die Local Preference auf R4 fiele das nicht auf, weil das Prepending weiterhin ISP-A bevorzugt. Der Test ist also nur mit ihr aussagekräftig.

**In der Praxis:** Viele Provider nehmen aus dem Internet nichts Längeres als /24 an. Die Methode funktioniert dort nur mit größeren Blöcken oder nach Absprache.

## Stufe 2

```
! R3
ip prefix-list NUR-DEFAULT seq 5 permit 0.0.0.0/0
router bgp 65020
 neighbor 10.13.0.1 default-originate
 neighbor 10.13.0.1 prefix-list NUR-DEFAULT out
```

- Mit Local Preference 300 für ISP-B bleibt der Verkehr zu 198.51.100.1 bei **ISP-A**. Das /24 und die Default-Route sind verschiedene Präfixe und werden nie miteinander verglichen.
- Fällt ISP-A aus, nutzt R1 die Default-Route. Das Ziel bleibt erreichbar.
- Verliert R3 zusätzlich R4, kündigt er die Default-Route trotzdem weiter an. R1 sendet Pakete zu R3, und dort werden sie verworfen: ein schwarzes Loch.

```
! R3, zweiter Teil
ip prefix-list INTERNET seq 5 permit 198.51.100.0/24
route-map NUR-WENN-INTERNET permit 10
 match ip address prefix-list INTERNET
router bgp 65020
 neighbor 10.13.0.1 default-originate route-map NUR-WENN-INTERNET
```

Achte beim Test darauf, dass R3 das /24 wirklich nur von R4 lernt. R1 gibt es wegen des No-Transit-Filters nicht weiter. Rechne bis zum Rückzug der Default-Route mit einer Verzögerung.

## Stufe 3

```
! R1                                          ! R2
router bgp 65001                              router bgp 65010
 neighbor 10.12.0.2 password BgpLab123         neighbor 10.12.0.1 password BgpLab123
 neighbor 10.12.0.2 ttl-security hops 1        neighbor 10.12.0.1 ttl-security hops 1
```

- **TTL-Prüfung nur auf R1:** R1 erwartet mindestens TTL 254, R2 sendet noch mit TTL 1. R1 verwirft alles von R2. Sichtbar wird es spätestens, wenn die Hold-Zeit (Standard 180 s) abläuft.
- **Passwort nur auf R1:** Segmente ohne gültige Prüfsumme werden verworfen, im Log steht `%TCP-6-BADAUTH`. Auch hier trägt die Hold-Zeit die Sitzung noch eine Weile. In diesem Fenster muss R2 folgen. Je nach IOS-Version kann die Sitzung sofort neu aufgebaut werden, deshalb gehört die Änderung in ein Wartungsfenster.
- **`ebgp-multihop`** erlaubt mehrere Hops, `ttl-security hops 1` verlangt genau einen. IOS lehnt die Kombination ab.

Das Passwort schützt vor gefälschten TCP-Segmenten. Die TTL-Prüfung hält Pakete entfernter Absender fern, weil deren TTL unterwegs sinkt und sich nicht auf 254 fälschen lässt.
