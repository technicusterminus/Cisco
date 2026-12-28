# Lab 03 · Teil D – Ausbau: Präfixlänge, Default-Route, geschützte Sitzung

**Ziel 3.2.c** · 80 min · schwer · Startdatei [`topology-ausbau-iol.yaml`](topology-ausbau-iol.yaml) (IOL XE, empfohlen) oder [`topology-ausbau.yaml`](topology-ausbau.yaml) (IOSv). Teil A ist fertig konfiguriert.

Teil A steuert mit Attributen. Hier kommen die Werkzeuge dazu, die **vor** jedem Attribut wirken, und der Schutz der Sitzung selbst.

**Regeln für alle Stufen:** R1 wird nie Transit. Bestehende Route-Maps werden ergänzt, nicht ersetzt. Außer auf R1 änderst du nur, was der Auftrag nennt.

## Stufe 1 · Eingang steuern, auch gegen den Willen des Nachbarn

**Ausgangslage:** Verkehr zum Kunden kommt über ISP-A, weil R1 Richtung ISP-B prependet.

1. Setze auf R4 für alle Routen von R3 (10.34.0.1) die Local Preference 200. **Vorher vorhersagen:** Welchen Weg nimmt R4 danach zu 203.0.113.10?
2. **Auftrag:** Bringe den Verkehr zurück auf ISP-A, **ohne R4 anzufassen** und ohne ein Attribut zu ändern. Fällt ISP-A aus, muss der gesamte Block 203.0.113.0/24 über ISP-B erreichbar bleiben. ISP-B darf nur das /24 sehen.

**Vorhersagen**

- Wie viele Einträge zum Kundennetz hat R4 am Ende, und welcher gewinnt für 203.0.113.10?
- Ein Kollege schlägt `aggregate-address 203.0.113.0 255.255.255.0 summary-only` vor. Was sieht R4 dann noch?

**Abnahme:** `show ip route 203.0.113.10` auf R4 im Normalbetrieb und bei ausgefallenem Link R1–R2. Ein Ping von R1 (Quelle 203.0.113.10) zu 198.51.100.1 gelingt in beiden Zuständen.

Entferne danach die Local Preference auf R4 wieder.

## Stufe 2 · Volle Route hier, Default dort

**Auftrag:** ISP-B liefert R1 künftig **ausschließlich** eine Default-Route. Von ISP-A kommen weiter die einzelnen Präfixe.

**Vorhersagen**

- Du setzt auf R1 für alles von ISP-B die Local Preference 300 (ISP-A hat 200). Über wen läuft Verkehr zu 198.51.100.1?
- ISP-A fällt aus. Ist 198.51.100.1 noch erreichbar, und welche Route benutzt R1?
- Zusätzlich verliert ISP-B seine Verbindung zu R4. Was steht dann in der Tabelle von R1, und was passiert mit den Paketen?

**Auftrag, zweiter Teil:** Sorge dafür, dass ISP-B die Default-Route nur ankündigt, solange er 198.51.100.0/24 selbst kennt.

**Abnahme:** R1 zeigt in allen drei Zuständen eine Tabelle, die der Wirklichkeit entspricht: kein Default, wenn dahinter nichts erreichbar ist.

## Stufe 3 · Sitzung schützen, ohne sie zu verlieren

**Auftrag:** Sichere R1–R2 mit einem Passwort **und** so ab, dass nur ein direkt angeschlossener Nachbar Pakete zur Sitzung beitragen kann. Die Sitzung läuft danach mit beiden Schutzmaßnahmen stabil.

**Vorhersagen**

- Du aktivierst die TTL-Prüfung zuerst nur auf R1. Welche Pakete verwirft R1, und wann merkt man es?
- Du setzt das Passwort zuerst nur auf R1. Wie viel Zeit hast du ungefähr für R2?
- Warum vertragen sich TTL-Prüfung und `ebgp-multihop` nicht?

**Abnahme:** `show ip bgp neighbors 10.12.0.2` belegt die TTL-Prüfung. Die Sitzung überlebt mindestens eine volle Hold-Zeit nach der letzten Änderung.

<details><summary>Hinweis zu Stufe 1</summary>

Die Wegwahl von BGP vergleicht nur Routen mit **gleichem** Präfix. Was entscheidet vorher?

</details>

<details><summary>Hinweis zu Stufe 2</summary>

Eine Default-Route kann an eine Bedingung geknüpft werden. Suche in der Hilfe hinter `default-originate`.

</details>

<details><summary>Hinweis zu Stufe 3</summary>

Ein eBGP-Nachbar sendet normalerweise mit TTL 1. Welche TTL erwartet die Prüfung, und wer muss sie senden?

</details>

[Lösung](solutions/AUSBAU.md) · [Zurück zu Lab 03](README.md)
