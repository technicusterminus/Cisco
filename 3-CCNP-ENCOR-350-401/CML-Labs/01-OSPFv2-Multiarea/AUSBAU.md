# Lab 01 · Teil D – Ausbau: Kosten, parallele Wege, Wartung

**Ziel 3.2.b** · 60 min · schwer · Startdatei [`topology-ausbau.yaml`](topology-ausbau.yaml) (Teil A ist fertig konfiguriert)

Teil A baut Nachbarschaften, Areas und Summaries. Hier geht es darum, **welchen** Weg OSPF nimmt und wie du ihn im laufenden Betrieb änderst.

**Neu in dieser Topologie:** ein zweiter Link zwischen R1 und R2. Er hat Adressen, aber noch kein OSPF.

```
          Link 1: Gi0/0 – Gi0/0   10.0.12.0/30 (.1/.2)
 R1 ════                                              ════ R2 (ABR) ── LAN 10.1.234.0/24 ── R3, R4
          Link 2: Gi0/1 – Gi0/2   10.0.12.4/30 (.5/.6)
```

**Regeln für alle Stufen:** Die Areas, die Summary und die Authentisierung bleiben erhalten. Kein Link in Area 0 läuft ohne Authentisierung. Miss an 10.1.234.0/24 und 198.51.100.0/24, nicht an den Loopbacks.

## Stufe 1 · Kosten, die etwas aussagen

**Ausgangslage:** Ein Gigabit-Link und ein 100-Gigabit-Link hätten in diesem Netz dieselben OSPF-Kosten.

**Auftrag**

1. Nimm Link 2 in Area 0 auf. Er soll ohne DR-Wahl auskommen und dieselbe Authentisierung nutzen wie Link 1.
2. Passe die Kostenberechnung so an, dass ein 100-Gigabit-Link die Kosten 1 hätte. Verwende dafür keinen festen Kostenwert am Interface.

**Vorhersagen**, bevor du konfigurierst:

- Welche Metrik zeigt R1 für 10.1.234.0/24 heute, welche nach der Umstellung auf allen Routern?
- Welche Metrik zeigt R1, solange du **nur R1** umgestellt hast?
- Wie viele Next Hops stehen danach in der Routing-Tabelle von R1?

**Abnahme:** Vier Router rechnen mit derselben Grundlage. R1 und R2 sehen einander zweimal als `FULL/  -`. R1 hat zwei gleich teure Wege zum LAN.

## Stufe 2 · Hauptweg und Reserve

**Auftrag:** Link 1 trägt den gesamten Verkehr, Link 2 übernimmt nur beim Ausfall. Das gilt für **beide** Richtungen. Kein Link wird abgeschaltet, keine Nachbarschaft geht verloren.

**Vorhersagen**

- Du änderst zuerst nur R1. Welchen Weg nimmt der Verkehr von R2 zu R1 danach?
- Welche Metrik hat 198.51.100.0/24 (E1) auf R1 im Normalbetrieb und welche beim Ausfall von Link 1?
- Wie wäre die Antwort, wenn R4 die Route als E2 verteilen würde?

**Abnahme:** Zeige für beide Richtungen den gewählten Next Hop, zuerst im Normalbetrieb, dann mit abgeschaltetem Link 1. Belege die beiden Metriken von 198.51.100.0/24.

## Stufe 3 · Wartung ohne Paketverlust

**Auftrag:** Link 1 soll für eine Wartung abgeschaltet werden, während von R1 aus ein Dauerping zu 10.1.234.4 mit Quelle Loopback0 läuft. Es darf **kein** Paket verloren gehen.

**Vorhersagen**

- Warum kann ein einfaches Abschalten Pakete kosten, obwohl die Reserve bereitsteht?
- In welcher Reihenfolge gehst du vor, und woran erkennst du vor dem Abschalten, dass der Link leer ist?

**Abnahme:** Der Dauerping läuft über Ableiten, Abschalten, Einschalten und Zurückholen ohne Verlust. Notiere zu jedem Schritt den Next Hop auf R1 **und** auf R2.

<details><summary>Hinweis zu Stufe 1</summary>

Die Kosten sind Referenzbandbreite geteilt durch Interface-Bandbreite. Die Referenz wird im OSPF-Prozess gesetzt, in Mbit/s.

</details>

<details><summary>Hinweis zu Stufe 2</summary>

OSPF-Kosten gelten nur für die ausgehende Richtung eines Interfaces.

</details>

<details><summary>Hinweis zu Stufe 3</summary>

Mach den Link zuerst unattraktiv und schalte ihn erst danach ab.

</details>

[Lösung](solutions/AUSBAU.md) · [Zurück zu Lab 01](README.md)
