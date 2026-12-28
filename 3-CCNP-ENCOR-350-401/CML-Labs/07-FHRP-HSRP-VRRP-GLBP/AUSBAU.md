# Lab 07 · Teil D – Ausbau: Absichern, Ausfälle erkennen, migrieren

**Ziel 3.3.c** · 80 min · schwer · Startdatei [`topology-ausbau.yaml`](topology-ausbau.yaml) (Teil A und OSPF sind fertig konfiguriert)

Teil A lässt Rollen wechseln. Hier prüfst du, ob sie **aus dem richtigen Grund** wechseln, und änderst Gateways im laufenden Betrieb.

**Regeln für alle Stufen:** Virtuelle Adressen und Rollen aus der Tabelle in [Lab 07](README.md) gelten weiter. Lass auf dem betroffenen Host einen Dauerping zu 8.8.8.8 laufen und notiere die Verluste.

## Stufe 1 · HSRP absichern und beruhigen

**Auftrag**

1. Schütze Gruppe 10 mit einer MD5-Authentisierung.
2. R1 soll nach einer Rückkehr nicht sofort wieder übernehmen, sondern erst nach 60 Sekunden, damit sein Routing vorher fertig ist.

**Vorhersagen**

- Du hast die Authentisierung erst auf R1 gesetzt. Welche Rollen zeigen R1 und R2, und wer beantwortet ARP für 10.10.10.1?
- Schalte R1 Gi0/0 ab und wieder ein. Wie lange dauert es bis zum Rückwechsel?
- Verzögert die Einstellung auch die **erste** Übernahme durch R2?

**Abnahme:** Beide Router zeigen dieselbe Rollenverteilung und MD5. Die gemessene Zeit bis zum Rückwechsel steht in deinem Protokoll.

## Stufe 2 · Der Uplink ist oben, aber tot

**Störung nachstellen:** R3 hört R1 nicht mehr, die Leitung bleibt elektrisch in Ordnung.

```
R3(config)# ip access-list extended STILLE
R3(config-ext-nacl)# deny ip any any
R3(config-ext-nacl)# interface GigabitEthernet0/0
R3(config-if)# ip access-group STILLE in
```

**Vorhersagen für den Stand aus Teil A**

- Wechselt HSRP? Was meldet `show track`?
- Über welchen Weg erreicht H1 danach 8.8.8.8, wenn R1 Active bleibt?
- Ein Kollege überwacht stattdessen die **Route** zu 8.8.8.8/32. Erkennt das die Störung?

**Auftrag:** R1 soll die Active-Rolle abgeben, sobald **entweder** das Interface ausfällt **oder** R3 über genau diesen Uplink nicht mehr antwortet. HSRP darf dabei nur **ein** Objekt überwachen.

**Abnahme:** Drei Zustände mit Priorität und Active-Router: Normalbetrieb, `STILLE` aktiv, Interface abgeschaltet. Entferne `STILLE` danach wieder.

## Stufe 3 · VLAN 20 auf VRRPv3 umstellen

**Auftrag:** Stelle VLAN 20 auf beiden Routern auf VRRPv3 um. Virtuelle Adresse, Gruppennummer und Rollen bleiben gleich. H2 merkt möglichst wenig.

**Vorhersagen**

- R2 spricht schon Version 3, R1 noch Version 2. Welche Rollen siehst du?
- Bleibt die alte VRRP-Konfiguration beim Umschalten erhalten?
- Teil A von VRRP ließe sich mit einem Passwort versehen. Geht das bei Version 3 noch?

**Auftrag, zweiter Teil:** Schreibe vor der Umstellung eine Reihenfolge mit höchstens sechs Schritten auf, die einen Zustand mit zwei Mastern so kurz wie möglich hält.

**Abnahme:** `show vrrp` nennt Version 3, R2 ist Master, R1 Backup. Notiere die verlorenen Pings von H2.

<details><summary>Hinweis zu Stufe 2</summary>

Frage nicht: „Gibt es noch eine Route?“, sondern: „Antwortet der Nachbar auf **diesem** Interface?“ Mehrere Objekte lassen sich zu einem verknüpfen.

</details>

<details><summary>Hinweis zu Stufe 3</summary>

Das Umschalten auf Version 3 ist ein globaler Befehl. Danach sieht die Konfiguration am Interface anders aus.

</details>

[Lösung](solutions/AUSBAU.md) · [Zurück zu Lab 07](README.md)
