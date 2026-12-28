# ENCOR · Knackübungen

Prüfungsfragen sind oft deshalb schwer, weil mehrere Antworten in die richtige Richtung zeigen. Hier übst du genau das an acht Fällen: **erst die Technik, dann die Vorhersage, dann die Messung.** Aufgelöst wird nur in der [getrennten Lösungsdatei](Knackuebungen-Loesungen.md).

Alle Aufgaben sind eigene Formulierungen. K2 und K3 gehen auf Papier, die übrigen Fälle kannst du auf Papier lösen und danach in einem vorhandenen Lab nachmessen.

## So gehst du vor

1. **Basis lesen und mitzeichnen.** Die Skizze ist Teil der Aufgabe.
2. **Vorhersagen.** Schreibe zu jeder Variante dein Ergebnis *und* den Grund auf.
3. **Nachmessen**, wenn ein Lab angegeben ist. Ändere immer nur eine Sache und nimm sie danach zurück.
4. **Vergleichen.** Falsch vorhergesagt? Notiere das Wort oder den Wert, der dich auf die falsche Spur gebracht hat.

Pro Fall gibt es drei Punkte: richtige Vorhersage, richtiger Grund, richtige Abgrenzung zur verlockendsten falschen Antwort. Fälle mit weniger als drei Punkten wiederholst du am Folgetag.

| Fall | Thema | Ziel | Nachmessen in |
|---|---|---|---|
| [K1](#k1--vier-hebel-ein-weg) | BGP: vier Hebel, ein Weg | 3.2.c | [Lab 03](03-eBGP-Policy/) |
| [K2](#k2--wer-rückt-nach) | BGP-Tabelle lesen | 3.2.c | Papier |
| [K3](#k3--hinweg-oder-rückweg) | BGP: Hinweg oder Rückweg? | 3.2.c | Papier |
| [K4](#k4--wer-ist-active) | HSRP: Hold, Track, Preempt | 3.3.c | [Lab 07](07-FHRP-HSRP-VRRP-GLBP/) |
| [K5](#k5--gleicher-befehl-andere-wirkung) | HSRP gegen VRRP | 3.3.c | [Lab 07](07-FHRP-HSRP-VRRP-GLBP/) |
| [K6](#k6--der-port-auf-der-bank) | EtherChannel: Zustand vor Modus | 3.1.b | [Lab 05](05-VLAN-Trunk-EtherChannel/) |
| [K7](#k7--full-und-trotzdem-kein-weg) | OSPF-Netztypen und MTU | 3.2.b | [Lab 34](34-OSPF-Filter-Netztyp-MTU/) |
| [K8](#k8--wo-reißt-die-kette) | PIM Sparse Mode und MSDP | 3.3.d | [Lab 32](32-Multicast-SSM-Bidir-MSDP/) |

---

## K1 · Vier Hebel, ein Weg

**Basis.** BGP misst keine Geschwindigkeit. Es vergleicht Eigenschaften der Routen in fester Reihenfolge, und der erste Unterschied entscheidet:

| Reihenfolge | Eigenschaft | Gewinnt | Ohne Angabe |
|---|---|---|---|
| 1 | Weight | höher | 0 bei gelernten Routen |
| 2 | Local Preference | höher | 100 |
| 3 | lokal erzeugt | vor gelernt | |
| 4 | AS-Pfad | kürzer | |
| 5 | Origin | `i` vor `e` vor `?` | |
| 6 | MED (Spalte Metric) | niedriger | 0 |

Du kannst den gewünschten Weg **besser** oder den anderen **schlechter** machen. Eine Route-Map mit `in` verändert Routen, die du empfängst, mit `out` Routen, die du sendest.

**Zeichnen.** R1 (AS 65001) links, R2 (AS 65010) oben, R3 (AS 65020) unten, R4 (AS 65100) mit 198.51.100.0/24 rechts. Schreibe an R2 `10.12.0.2` und an R3 `10.13.0.2`.

**Ausgangslage.** Alle Eigenschaften sind gleich, R1 nutzt den Weg über R2. **Ziel:** R1 soll 198.51.100.0/24 über R3 erreichen.

| Variante | Änderung |
|---|---|
| A | auf R1: `neighbor 10.13.0.2 weight 1` |
| B | auf R1: Route-Map mit `set local-preference 101`, Nachbar 10.13.0.2, `in` |
| C | auf R1: Route-Map mit `set metric 1`, Nachbar 10.12.0.2, `in` |
| D | auf R1: Route-Map mit `set as-path prepend 65010 65010`, Nachbar 10.12.0.2, `in` |
| E | auf R4: Route-Map mit `set local-preference 200` für die Routen von R3, `in` |

**Vorhersagen**

1. Welche Varianten erreichen das Ziel? Nenne jeweils die Stelle in der Reihenfolge, an der die Entscheidung fällt.
2. Eine Variante wirkt in diesem Netz nicht, würde aber funktionieren, wenn R2 und R3 im **selben** AS stünden. Welche, und warum?
3. Welche Variante verändert einen anderen Verkehr als den gefragten?
4. Was fehlt in allen Varianten, damit bereits gelernte Routen den neuen Wert sofort bekommen?

<details><summary>Hinweis</summary>

Schreibe zu jeder Variante drei Dinge auf: Welcher Nachbar steht im Befehl? Wird dessen Route besser oder schlechter? Darf BGP diesen Wert hier überhaupt vergleichen?

</details>

**Nachmessen in Lab 03.** Starte mit der fertigen Lösung aus Teil A und stelle den Gleichstand her:

```
R1(config)# router bgp 65001
R1(config-router)# no neighbor 10.12.0.2 route-map FROM-ISPA in
R1(config-router)# end
R1# clear ip bgp 10.12.0.2 soft in
R1# clear ip bgp 10.13.0.2
```

Der letzte Befehl baut die Sitzung zu R3 neu auf. Dadurch ist der Weg über R2 der ältere und gewinnt den Gleichstand. Das ist nur im Lab in Ordnung. Prüfe mit `show ip bgp 198.51.100.0`, dass R2 `best` ist, und wiederhole diesen Schritt **vor jeder Variante**. Wende eine Variante auf R1 mit `clear ip bgp <Nachbar> soft in` an.

[Lösung K1](Knackuebungen-Loesungen.md#k1)

---

## K2 · Wer rückt nach?

**Basis.** Jede Zeile der BGP-Tabelle ist ein Angebot für dasselbe Ziel. `*` heißt gültig, `>` heißt bester Weg. Fällt der beste Weg aus, vergleicht BGP die übrigen neu.

**Zeichnen.** R1 links, das Ziel rechts, dazwischen fünf Nachbarn untereinander. Streiche beim Lösen durch, wer ausscheidet, und schreibe den Grund daneben.

```text
     Network           Next Hop     Metric LocPrf Weight Path
 *   198.51.100.0/24   10.1.0.2          0     90      0 65011 65100 i
 *                     10.2.0.2         20             0 65012 65012 65100 i
 *                     10.3.0.2         50             0 65013 65100 i
 *>                    10.4.0.2                90    500 65014 65014 65014 65100 i
 *                     10.5.0.2         10             0 65015 65100 ?
```

**Vorhersagen**

1. Warum ist 10.4.0.2 der beste Weg, obwohl er den längsten AS-Pfad hat?
2. 10.4.0.2 fällt aus. Wer übernimmt, und an welcher Eigenschaft fällt die Entscheidung?
3. Danach fällt auch der neue Gewinner aus. Wer folgt?
4. Jemand sagt: „10.5.0.2 hat die Metric 10 und ist deshalb besser als 10.3.0.2 mit 50.“ Was antwortest du?

<details><summary>Hinweis</summary>

Trage zuerst in jedes leere LocPrf-Feld den Standardwert ein. Zähle danach die AS-Nummern. Der letzte Buchstabe gehört nicht zum AS-Pfad.

</details>

[Lösung K2](Knackuebungen-Loesungen.md#k2)

---

## K3 · Hinweg oder Rückweg?

**Basis.** Routen und Verkehr laufen in entgegengesetzter Richtung. Wer eine Route **empfängt**, entscheidet über den Verkehr, den er **sendet**. Local Preference bleibt im eigenen AS.

**Zeichnen.** Links AS 65001 mit R1 (oben) und R2 (unten), rechts AS 65002 mit R3 (oben) und R4 (unten). Verbinde R1–R3 und R2–R4 per eBGP, innerhalb der AS läuft iBGP. Links liegt 203.0.113.0/24.

**Auftrag.** Du verwaltest **nur AS 65001**. Verkehr **von AS 65002 zu 203.0.113.0/24** soll über R3–R1 hereinkommen, nicht über R4–R2.

| Variante | Änderung |
|---|---|
| A | auf R1: `bgp default local-preference 300` |
| B | auf R2: 203.0.113.0/24 mit zweimal vorangestelltem eigenem AS an R4 senden |
| C | auf R1 MED 10 an R3 senden, auf R2 MED 50 an R4 |
| D | auf R3: `bgp default local-preference 300` |

**Vorhersagen**

1. Zeichne zwei Pfeile: Richtung der Route und Richtung des Verkehrs. Wer trifft die Entscheidung?
2. Welche Varianten passen zum Auftrag, welche wirkt in die falsche Richtung?
3. Welche Variante würde technisch wirken, verstößt aber gegen den Auftrag?
4. AS 65002 setzt auf R4 für alle empfangenen Routen Local Preference 200. Was bleibt von deinen Maßnahmen übrig?

[Lösung K3](Knackuebungen-Loesungen.md#k3)

---

## K4 · Wer ist Active?

**Basis.** Drei Mechanismen greifen ineinander:

- **Hold-Timer:** Kommen keine Hellos mehr, gilt der Active als ausgefallen.
- **Track:** Fällt ein überwachtes Objekt aus, sinkt die eigene Priorität.
- **Preempt:** Ein Router mit höherer Priorität darf einen **noch lebenden** Active ablösen. Bei HSRP ist das standardmäßig aus.

**Zeichnen.** R1 und R2 über einem gemeinsamen LAN, dazwischen gestrichelt die virtuelle IP. Beide haben einen eigenen Uplink nach oben. R1 hat Priorität 110, R2 hat 100. R1 ist Active.

| Fall | Decrement auf R1 | Preempt R1 | Preempt R2 | Ereignis |
|---|---|---|---|---|
| a | 20 | ja | **nein** | Uplink von R1 fällt aus |
| b | **5** | ja | ja | Uplink von R1 fällt aus |
| c | 20 | ja | ja | Uplink von R1 fällt aus |
| d | 20 | ja | **nein** | LAN-Interface von R1 fällt aus |
| e | 20 | **nein** | ja | wie c, danach kommt der Uplink zurück |

**Vorhersagen**

1. Notiere je Fall beide Prioritäten und den Active am Ende.
2. In a und d fehlt R2 das Preempt. Warum endet es trotzdem verschieden?
3. „Preempt heißt, dass zurückgewechselt werden darf.“ Welcher Fall zeigt, dass der Satz zu eng ist?

<details><summary>Hinweis</summary>

Frage bei jedem Fall zuerst: Kommen im LAN noch Hellos von R1 an?

</details>

**Nachmessen in Lab 07**, VLAN 10, mit der fertigen Lösung aus Teil A. Für a und d auf R2 `no standby 10 preempt` setzen, für b auf R1 `standby 10 track 1 decrement 5`, für e auf R1 `no standby 10 preempt`. Uplink ist R1 Gi0/2, das LAN-Interface R1 Gi0/0. Vergleiche `show standby brief` auf beiden Routern und stelle nach jedem Fall die Lösung wieder her.

[Lösung K4](Knackuebungen-Loesungen.md#k4)

---

## K5 · Gleicher Befehl, andere Wirkung

**Basis.** HSRP und VRRP lösen dieselbe Aufgabe mit unterschiedlichen Voreinstellungen.

**Zeichnen.** Eine Tabelle mit zwei Spalten, HSRP und VRRP. Trage aus dem Gedächtnis ein: Herkunft, Rollennamen, Standardpriorität, Preempt ab Werk, Hello-Takt ab Werk.

**Aufgabe.** In beiden Gruppen läuft alles stabil. Nun erhöhst du **auf dem Reserverouter** die Priorität auf 120, sonst nichts.

| Gruppe | Bisher | Befehl |
|---|---|---|
| HSRP 10 | R1 Active mit 110, R2 Standby ohne `preempt` | auf R2: `standby 10 priority 120` |
| VRRP 20 | R2 Master mit 110, R1 Backup, kein `preempt` in der Konfiguration | auf R1: `vrrp 20 priority 120` |

**Vorhersagen**

1. Wer leitet danach in Gruppe 10 weiter, wer in Gruppe 20?
2. Mit welchem einzelnen Befehl gleichst du das Verhalten von HSRP an VRRP an?
3. Eine Aufgabe verlangt: „Der Router muss übernehmen, sobald er die höchste Priorität hat“, und nennt **VRRP**. Welche Zeile ist in den Antworten überflüssig?

**Nachmessen in Lab 07.** Setze in VLAN 10 auf R2 zuerst `no standby 10 preempt`. Prüfe mit `show standby brief` und `show vrrp brief`.

[Lösung K5](Knackuebungen-Loesungen.md#k5)

---

## K6 · Der Port auf der Bank

**Basis.** Ein EtherChannel braucht zwei getrennte Dinge: eine **erfolgreiche Aushandlung** und einen **freien Platz** im Bündel.

| Protokoll | fragt an | wartet nur |
|---|---|---|
| LACP | `active` | `passive` |
| PAgP | `desirable` | `auto` |

LACP nutzt bis zu 8 aktive Links, weitere warten als Hot-Standby. `lacp max-bundle` verkleinert die Zahl der Plätze. Über den Platz entscheidet die LACP-Portpriorität, der **niedrigere** Wert gewinnt.

**Zeichnen.** Zwei Switches mit drei Kabeln. Daneben ein Spielfeld und eine Bank.

```text
SW1# show lacp internal                  (gekürzt)
                       LACP port
Port      Flags  State     Priority
Gi0/1     SA     bndl      100
Gi0/2     SA     bndl      200
Gi0/3     SP     hot-sby   300
```

SW1 entscheidet über die Plätze.

**Vorhersagen**

1. Ist die Aushandlung auf Gi0/3 gelungen? Woran erkennst du das?
2. Jemand möchte Gi0/3 auf `active` stellen. Was ändert sich dadurch am Zustand?
3. Welche Einstellung hält Gi0/3 draußen, und welchen Wert hat sie wahrscheinlich?
4. Gi0/1 fällt aus. Welche Ports sind danach gebündelt?
5. Welche Paare bilden einen Channel: `active`/`passive`, `passive`/`passive`, `desirable`/`active`, `desirable`/`auto`, `on`/`active`?

<details><summary>Hinweis</summary>

Lies zuerst die Spalte State, erst danach die Flags.

</details>

**Nachmessen in Lab 05** mit der fertigen Lösung. Setze auf SW1 unter `interface Port-channel1` den Befehl `lacp max-bundle 1` und vergleiche `show etherchannel summary` und `show lacp internal`. Kennt dein Switch-Image den Befehl nicht (`lacp ?`), bleibt es beim Papierfall. Nimm die Änderung mit `no lacp max-bundle` zurück.

[Lösung K6](Knackuebungen-Loesungen.md#k6)

---

## K7 · FULL und trotzdem kein Weg

**Basis.** Der Netztyp gilt **pro Interface** und beantwortet zwei Fragen: Finden sich Nachbarn von selbst? Gibt es einen DR?

| Netztyp | Nachbarn automatisch | DR | Hello/Dead |
|---|---|---|---|
| Broadcast | ja | ja | 10/40 |
| Non-Broadcast | nein, `neighbor` | ja | 30/120 |
| Point-to-Point | ja | nein | 10/40 |
| Point-to-Multipoint | ja | nein | 30/120 |

Mit DR beschreibt ein Router: „Ich hänge am Segment des DR.“ Ohne DR: „Ich bin direkt mit diesem Nachbarn verbunden.“ Nur wenn beide Seiten dieselbe Art der Beschreibung verwenden, kann SPF den Link nutzen.

**Zeichnen.** R1 und R2 mit einem Kabel. Schreibe an jede Seite den Netztyp und darunter den Satz, mit dem dieser Router den Link beschreibt.

| Variante | R1 | R2 |
|---|---|---|
| a | Broadcast | Point-to-Point |
| b | Broadcast | Non-Broadcast, sonst nichts |
| c | Broadcast | Non-Broadcast mit `ip ospf hello-interval 10` und `neighbor` für R1 |
| d | Point-to-Point | Point-to-Multipoint mit `ip ospf hello-interval 10` |
| e | Point-to-Point, `ip mtu 1400` | Point-to-Point, MTU 1500 |

**Vorhersagen**

1. Notiere je Variante: Zustand der Nachbarschaft und ob R1 Routen über R2 lernt.
2. Zwei Unterschiede kannst du durch Konfiguration der Timer ausgleichen, einen nicht. Welcher bleibt?
3. Ordne die drei Befunde ihrer Ursache zu: *gar kein Nachbar*, *EXSTART/EXCHANGE*, *FULL ohne Routen*.

<details><summary>Hinweis</summary>

Prüfe in dieser Reihenfolge: Timer, Nachbarn gefunden, MTU, DR auf beiden Seiten gleich.

</details>

**Nachmessen in Lab 34** auf dem Link R1 Gi0/0 (10.0.12.1) – R2 Gi0/0 (10.0.12.2), fertige Lösung als Startstand. Prüfe nach jeder Änderung `show ip ospf neighbor` und danach `show ip route ospf`. Für e zusätzlich auf R1 `clear ip ospf process`.

[Lösung K7](Knackuebungen-Loesungen.md#k7)

---

## K8 · Wo reißt die Kette?

**Basis.** Im Sparse Mode treffen sich zwei Hälften am Rendezvous Point (RP):

- **Quellseite:** Die Quelle sendet einfach. Ihr Router meldet sie mit **PIM Register** beim RP.
- **Empfängerseite:** Der Empfänger meldet sich per **IGMP** bei seinem Router. Der schickt einen **PIM Join (\*,G)** zum RP.

Jeder Join trägt auf seinem Weg das Interface, an dem er ankam, in die Ausgangsliste ein. Der Stream läuft diese Spur rückwärts. Haben zwei RPs je eine Hälfte, teilen sie sich aktive Quellen per **MSDP Source-Active (SA)** mit.

**Zeichnen.** SRC – R1 – R2 (RP) – R3 (RP) – R4 – REC. Bestellungen in einer Farbe von rechts nach links, den Stream in einer zweiten von links nach rechts.

| Beobachtung | A | B | C |
|---|---|---|---|
| R4 kennt REC per IGMP | nein | ja | ja |
| R3 hat (\*,G) mit Ausgang zu R4 | nein | ja | ja |
| R2 hat (S,G) von SRC | ja | ja | nein |
| SA-Eintrag auf R3 | ja | nein | nein |
| REC empfängt | nein | nein | nein |

**Vorhersagen**

1. Welches Glied fehlt in A, B und C jeweils **zuerst**?
2. Ergänze: Wer registriert, wer joint, wer sendet IGMP, wer sendet SA?
3. Das Register schickt Daten ungefragt zum RP. Warum gilt Sparse Mode trotzdem als Pull-Verfahren? Was antwortet ein RP ohne Interessenten?
4. MSDP meldet eine Quelle in einer anderen Domäne. Welche zweite Information braucht der RP noch, damit sein Join (S,G) ankommt, und woher kommt sie zwischen zwei AS üblicherweise?

**Nachmessen in Lab 32**, Teil A Schritt 5 und 6. Halte vor und nach dem Einrichten von MSDP fest, welche Zeile der Tabelle sich zuerst ändert (`show ip mroute`, `show ip msdp sa-cache`).

[Lösung K8](Knackuebungen-Loesungen.md#k8)

---

[Zur Lösungsdatei](Knackuebungen-Loesungen.md) · [Transferfälle A–I](Transfer.md) · [Zurück zur Lab-Übersicht](README.md)
