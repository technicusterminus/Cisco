# OSPFv3-ABR · Hinweise und Musterabnahme

**Hinweis 1.** Die hexadezimalen Endwerte 10 und 11 unterscheiden sich nur im letzten Bit. Das gemeinsame /127 beginnt bei ::10. Das Kontrollziel ::12 liegt bereits außerhalb dieses Bereichs.

**Hinweis 2.** Die Range gehört zur Herkunfts-Area 1. Für die Filterung kannst du dagegen die Ziel-Area 0 mit Richtung `in` wählen. Dieses `in` beschreibt die Bekanntgabe *in eine Area*. Es bezeichnet keine Paketflussrichtung an einem Interface.

Wechsle auf R2 über `enable` und `configure terminal` in den Konfigurationsmodus. Zuerst nur die Zusammenfassung setzen und messen:

```text
router ospfv3 1
 address-family ipv6 unicast
  area 1 range 2001:db8:31::10/127
 exit-address-family
 exit
```

Nach der Messung die Prefix-List anlegen und im selben IPv6-Adressfamilienmodus binden:

```text
ipv6 prefix-list BACKBONE seq 10 deny 2001:db8:31::10/127
ipv6 prefix-list BACKBONE seq 20 permit ::/0 le 128
router ospfv3 1
 address-family ipv6 unicast
  area 0 filter-list prefix BACKBONE in
```

| Zustand nach Konvergenz | R1: Inter-Area-Prefix-LSAs und exakte OSPF-Routen für die drei Testziele | Pings von R1 nach ::10 / ::11 / ::12 |
|---|---|---|
| Start oder vollständige Rücknahme | ::10/128, ::11/128, ::12/128 | ja / ja / ja |
| Nur Range | ::10/127 und ::12/128 | ja / ja / ja |
| Range und Filter | nur ::12/128 | nein / nein / ja |
| Nur Filterbindung zurückgenommen | ::10/127 und ::12/128 | ja / ja / ja |

Auf R2 bleiben bei allen Schritten die drei spezifischen Routen aus Area 1 sichtbar. Ein zusätzlicher lokaler Summary-Eintrag kann neben ihnen stehen. Auf R1 ist keine Default-Route vorkonfiguriert. Prüfe genaue Präfixlängen mit der tabellarischen Ausgabe. Eine Zieladressabfrage kann über das längste passende Aggregat erfolgreich sein, obwohl die /128-Einzelroute fehlt.

**Fehler unterscheiden.** Eine /126 ab ::10 würde auch ::12 abdecken. Ein Deny nur für ::10/128 trifft das exportierte /127 nicht. Fehlt das abschließende Permit, können auch Kontrollpräfixe verschwinden. Prüfe deshalb ::12 in allen drei Beobachtungen. Die FULL-Nachbarschaften müssen während der Policy-Änderung bestehen bleiben.

**Rücknahme.** Unter `router ospfv3 1` und `address-family ipv6 unicast` zuerst `no area 0 filter-list prefix BACKBONE in` anwenden und messen. Dann `no area 1 range 2001:db8:31::10/127` setzen. Zuletzt im globalen Modus `no ipv6 prefix-list BACKBONE` ausführen.

Cisco dokumentiert Range und Area-Filter im OSPFv3-Adressfamilienmodell. Auf CML 2.9.1 mit IOSv 15.9(3)M10 wurden nach Aktivierung der Transitports alle Tabellenzustände und die Rücknahme auf dem laufenden Gerät geprüft. [Cisco IPv6-Befehlsreferenz](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/ipv6/command/ipv6-cr-book/ipv6-a1.html) · [Cisco OSPFv3 Area Filtering](https://www.cisco.com/c/en/us/td/docs/routers/ios-xe/ip-routing/b-ip-routing/m_iro-afsupport-v3.html)
