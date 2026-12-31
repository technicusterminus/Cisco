"""Eigenständige Vertiefungsfälle. Die Anzeige mischt die drei Antwortmöglichkeiten."""

import math
import random
import textwrap
import time

LIMIT = 12 * 60

CASES = {
    20: {
        "title": "Die Inventur vor der Stromumschaltung",
        "brief": """Für einen Wartungsbericht brauchst du alle erreichbaren Router als
sortierte Liste eindeutiger Geräte-IDs. Der Snapshot bleibt stabil.
Der Übungsserver zählt ab 1 und liefert höchstens zwei Einträge je
Seite. Nur nextOffset = null beendet die Liste. up ist ein JSON-Boolean.

GET /devices?offset=1   HTTP 200
ID    Rolle    up
D01   switch   true
D02   router   false
nextOffset = 3

GET /devices?offset=3   HTTP 200
D03   router   true
D04   router   true
nextOffset = 5

GET /devices?offset=5   HTTP 200
D05   router   false
nextOffset = null

Ausschnitt aus dem bisherigen Python-Client
    ids = []
    offset = 1
    while offset is not None:
        page = fetch(offset)
        rows = [r for r in page["data"] if r["role"] == "router"]
        ids += [r["id"] for r in rows if r["up"]]
        if len(rows) < 2:
            break
        offset = page["nextOffset"]

fetch liefert ein dekodiertes Objekt oder meldet einen HTTP-Fehler.
Ein unvollständiger Bericht darf den letzten gültigen nicht ersetzen.""",
        "questions": [
            ("Welche Ausgabe und welchen letzten Abruf sagt der Code voraus?",
             "[] nach Offset 1",
             "['D03', 'D04'] nach Offset 5",
             "['D02'] nach Offset 1",
             "Auf der ersten Seite bleibt ein Router übrig. Er ist down. Die Länge der gefilterten "
             "Liste ist 1 und löst den Abbruch vor dem nächsten Abruf aus."),
            ("Welche Änderung korrigiert die Abbruchlogik auch bei einer kurzen Zwischenseite?",
             "Den Längentest entfernen und in jeder Runde nextOffset übernehmen.",
             "Mit der Länge von page['data'] statt der gefilterten Zeilen abbrechen.",
             "Bei leerer Ergebnisliste zum aktuellen Offset zwei addieren, sonst abbrechen.",
             "Die maximale Seitengröße garantiert keine Mindestbelegung. Der Server legt den "
             "Folgeversatz fest. Das JSON-null wird in Python zu None."),
            ("Die korrigierte Schleife erreicht Offset 5. Der Abruf scheitert dauerhaft. Was darf veröffentlicht werden?",
             "Der alte Bericht bleibt markiert erhalten. Der neue Lauf gilt als unvollständig.",
             "D03 und D04 als vollständigen Bestand übernehmen, da beide erreichbar sind.",
             "D03 und D04 als vollständigen Bestand übernehmen, falls der erste Abruf erneut 200 liefert.",
             "Die bisherigen Treffer sind korrekt, aber über die letzte Seite fehlt dem Client "
             "jede aktuelle Information. Ein erneuter Abruf der ersten Seite schließt diese Lücke nicht."),
            ("Welcher Test entlarvt einen Client, der zwar die richtige Liste liefert, aber vorzeitig abbricht?",
             "D03, D04 und die Abruffolge 1, 3, 5 prüfen. Dann im Testdatensatz D05 aktivieren.",
             "D03 und D04 mit dem Endbestand vergleichen und die Länge der ersten Seite prüfen.",
             "Auf der ersten Seite nur aktive Router liefern und die erste Antwort auf HTTP 200 prüfen.",
             "Die letzte Seite enthält zunächst keinen Treffer. Erst die Abruffolge oder der zusätzliche "
             "Treffer D05 zeigt, ob der Client diese Seite wirklich bearbeitet."),
        ],
    },
    21: {
        "title": "Freigabe für Tiefbauarbeiten",
        "brief": """Ein Access-Stack nutzt zwei unabhängige geroutete Port-Channels zu
zwei Cores. Auf jedem Port-Channel läuft eine OSPF-Nachbarschaft.
Beide Wege sind gleich teuer. Jeder einzelne Link trägt 10 Gbit/s.

Bündel  Gegenstelle   Nordtrasse   Südtrasse   Mindestzahl aktiver Links
Po10    Core A        A1           A2          2
Po20    Core B        B1           B2          2

A1, A2, B1 und B2 stehen für jeweils genau einen physischen Link.
Bei Unterschreitung der Mindestzahl fällt das ganze Bündel aus.
Beide Trassen haben getrennte Gebäudeeinführungen.

Last Richtung Rechenzentrum heute 12 Gbit/s, erwartet +25 %.
Bei Ausfall einer Trasse ODER eines Cores müssen mindestens zwei
Links nutzbar bleiben. Die aggregierte rechnerische Auslastung darf
80 % nicht übersteigen. Der größte Einzelfluss benötigt 3 Gbit/s.
Der Betrieb fordert zusätzlich einen Lasttest mit echten Flussprofilen.""",
        "questions": [
            ("Welche Kapazität bleibt heute nach Ausfall der Nordtrasse auf den beiden gerouteten Wegen?",
             "0 Gbit/s",
             "10 Gbit/s",
             "20 Gbit/s",
             "A2 und B2 bleiben physisch verfügbar. Beide Bündel unterschreiten aber ihre "
             "Mindestzahl von zwei Mitgliedern. Damit entfallen beide OSPF-Wege."),
            ("Welche kleinste Anpassung erfüllt die Vorgabe ohne neue Leitungen oder Umverkabelung?",
             "Für beide Bündel an beiden Enden jeweils ein aktives Mitglied genügen lassen.",
             "Nur für Po10 an beiden Enden ein aktives Mitglied genügen lassen.",
             "Für beide Bündel die Mindestzahl beibehalten und die OSPF-Kosten halbieren.",
             "Bei Trassenausfall bleiben zwei einzelne Links in zwei Bündeln. Bei Core-Ausfall "
             "bleibt ein vollständiges Bündel. Eine Kostenänderung aktiviert kein ausgefallenes Bündel."),
            ("Wie hoch ist nach dieser Anpassung die geplante rechnerische Gesamtauslastung bei Ausfall von Core A?",
             "75 %", "60 %", "37,5 %",
             "12 Gbit/s mal 1,25 ergeben 15 Gbit/s. Core B bietet noch 20 Gbit/s. "
             "60 % ignoriert das Wachstum, 37,5 % rechnet mit beiden Cores."),
            ("Welche Abnahme prüft zusätzlich die reale Lastverteilung und beide Ausfallarten?",
             "Trasse und Core getrennt im Lab abschalten. Wege, Last und Drops je Link prüfen.",
             "Ein einzelnes Mitglied aus dem Verkehr nehmen. Restkapazität aus der Zahl aktiver Bündel berechnen.",
             "Einen 15-Gbit/s-Einzelfluss über beide Cores senden und daraus den Trassenausfall ableiten.",
             "Ein Hash kann mehrere große Flüsse auf denselben Link legen. Nur der getrennte Test "
             "mit repräsentativen Flüssen und Messung je Mitglied erfasst diese Überlastung."),
        ],
    },
    22: {
        "title": "Standortbericht für den Bereitschaftsdienst",
        "brief": """Der Dienst report-west soll ausschließlich das Inventar von WEST
lesen. Änderungen und Einsicht in OST bleiben gesperrt. Die folgende
Übungs-API prüft nach erfolgreicher TLS-Prüfung erst das Token, dann
die API-Berechtigung und zuletzt die Standortzuordnung der Identität.
Die Standortzuordnung wird bei jeder Anfrage aus dem Controller gelesen.

Uhrzeit   Anfrage mit report-west                 Status   Audit
09:00     GET /sites/WEST/devices                 401      expired
09:01     Token erneuert, scope inventory.read    200      issued
09:02     GET /sites/WEST/devices                 403      site denied
09:03     GET /sites/OST/devices                  200      14 Geräte

Controller   report-west   Rolle Inventar lesen   Standorte [OST]
Freigabe     report-west   Rolle Inventar lesen   Standorte [WEST]

Für Schreibtests gibt es eine harmlose Simulation der Autorisierung.
Die Simulation ändert keine Geräte. Alle Daten sind Laborwerte.""",
        "questions": [
            ("Welche Erklärung passt zu allen vier Ereignissen?",
             "Das erste Token war abgelaufen. Danach war der falsche Standort freigegeben.",
             "Das neue Token ist gültig, besitzt aber keine allgemeine Leseberechtigung für Inventar.",
             "Die Token-Erneuerung ist fehlgeschlagen. OST lieferte eine erlaubte Antwort ohne Anmeldung.",
             "Der Dienst erhielt mit dem neuen Token Inventardaten aus OST. Die Freigabe und "
             "die aktive Standortliste weichen voneinander ab. Der 401 ist ein früherer, eigener Befund."),
            ("Welches Risiko muss die Einsatzleitung neben dem fehlenden Bericht berücksichtigen?",
             "Die Identität konnte 14 Geräte außerhalb ihres Auftrags einsehen.",
             "Der Dienst konnte nachweislich in OST Geräteeinstellungen überschreiben.",
             "Der Dienst konnte nachweislich Daten beider Standorte gleichzeitig lesen.",
             "Der erfolgreiche GET auf OST belegt unerlaubte Sichtbarkeit. Für Änderungen oder "
             "gleichzeitigen Zugriff auf WEST fehlt ein erfolgreicher Nachweis."),
            ("Welche Änderung hält die Freigabe exakt ein?",
             "Bei report-west die Liste [OST] durch [WEST] ersetzen und die Leserolle beibehalten.",
             "Bei report-west WEST ergänzen und die Berichtsausgabe auf WEST filtern.",
             "Die Standortliste beibehalten und ein neues Token mit inventory.read ausstellen.",
             "Eine Filterung im Bericht lässt die Berechtigung auf OST bestehen. Eine erneute "
             "Token-Ausgabe ändert die Standortliste dieses Controllers nicht."),
            ("Welche Prüfreihe belegt die beabsichtigte Grenze für dieselbe gültige Identität?",
             "WEST lesen erfolgreich, OST lesen verweigert, simuliertes Schreiben in WEST verweigert.",
             "WEST lesen erfolgreich, OST mit abgelaufenem Token abfragen, Schreiben in OST verweigert.",
             "WEST lesen erfolgreich, OST lesen verweigert, Rolle im Freigabedokument nachschlagen.",
             "Die drei Tests unterscheiden erlaubtes Lesen, Standortgrenze und Aktionsgrenze. "
             "Ein 401 mit abgelaufenem Token würde die Standortregel gar nicht erreichen."),
        ],
    },
    38: {
        "title": "Die leere Kurve nach dem Neustart",
        "brief": """Das Monitoring soll ausschließlich den Empfang auf Gi1 auswerten.
Der Router liefert aufeinanderfolgende Messungen über SNMPv3. Das
Inventar ordnet jede Zeile über den numerischen ifIndex zu. Die
Kurzform Gi1 steht für GigabitEthernet1. Der Poller speichert Index
und letzten Zählerwert lokal. Am Router darf sich nichts ändern.

Vor dem Neustart
ifIndex    ifDescr              ifHCInOctets
7          GigabitEthernet1       91000000
8          Loopback38               410000

Nach dem Neustart, Profil A, GET sysName.0 erfolgreich
ifIndex    ifDescr              11:00:00     11:01:00
7          Loopback38                 12           12
9          GigabitEthernet1       100000       850000

Im Intervall gab es keinen Zählerreset. Gi1 erhielt den Testverkehr.
Auftrag im Poller    Gi1, ifHCInOctets.7
Separater Test       Profil B, REPORT usmStatsWrongDigests""",
        "questions": [
            ("Welcher Befund erklärt die leere Kurve trotz erfolgreicher Abfragen mit A?",
             "Die gespeicherte Instanz liefert jetzt den Zähler von Loopback38.",
             "Profil B hat den Lesezugriff von A auf die gesamte Interface-Tabelle aufgehoben.",
             "Der Poller hat den skalaren Gerätenamen mit einer falschen Instanz abgefragt.",
             "Die Tabelle aus Profil A liefert Werte für beide Schnittstellen. Index 7 blieb "
             "erreichbar, bezeichnet aber ein anderes Objekt. Der REPORT gehört zu Profil B."),
            ("Welche Rate für Gi1 ist aus den beiden Messwerten nach dem Neustart ableitbar?",
             "100 000 bit/s", "12 500 bit/s", "750 000 bit/s",
             "Der Zuwachs beträgt 750 000 Oktette in 60 Sekunden. Multipliziert mit 8 und "
             "geteilt durch 60 ergibt das 100 000 bit/s."),
            ("Wie stellst du die künftige Zuordnung ohne Änderung am Router wieder her?",
             "Gi1 erneut im Inventar suchen und bei Indexwechsel die Messreihe neu beginnen.",
             "Die alte Instanz durch 9 ersetzen und den letzten Wert von Index 7 weiterverwenden.",
             "Nach jedem Neustart die höchste vorhandene Instanz für den Uplink auswählen.",
             "Ein Indexwechsel oder Neustart erfordert einen neuen Ausgangswert. Ein Maximalindex "
             "sagt nichts über den Namen der Schnittstelle aus."),
            ("Welche Gegenprobe würde einen weiterhin fest eingetragenen Index am zuverlässigsten aufdecken?",
             "Gi1 in einem Testinventar auf Index 4 legen und die abgefragte Instanz prüfen.",
             "Profil B erneut abfragen und den Anstieg des wrongDigest-Zählers prüfen.",
             "Zwei weitere Werte der Instanz 9 aus demselben unveränderten Inventar vergleichen.",
             "Ein fest eingetragener Wert 9 funktioniert im aktuellen Zustand. Erst eine neue "
             "Zuordnung trennt ihn von einer erneuten Auflösung über das Inventar."),
        ],
    },
    39: {
        "title": "Zwei Teams im selben Wartungsfenster",
        "brief": """Auf einem zweiten Übungsserver darfst du in diesem Fenster nur die
Beschreibung von Loopback38 auf WEST ändern. IP-Adressen und Loopback39
müssen unverändert bleiben. Team B bereitet separat eine Änderung für
morgen vor. Ein gemeinsamer Commit ist nicht freigegeben.

NETCONF hello, Auszug    :candidate, :validate:1.1
                          kein :writable-running
Der gemeinsame candidate enthält alle vorgemerkten Änderungen.
Ein commit übernimmt den gesamten candidate nach running.

get-config vor deinem ersten Schreibzugriff
Schlüssel  running             candidate
38         BLUE   10.39.0.1    BLUE   10.39.0.1
39         GREEN  10.39.0.2    NORTH  10.39.0.2

Team B bestätigt, dass NORTH sein noch benötigter Entwurf ist.
Nach Abstimmung kann Team B den Entwurf extern sichern und selbst
einen sauberen candidate bereitstellen. Die Uhr läuft weiter.""",
        "questions": [
            ("Welche Folge hätte ein erfolgreicher merge für Schlüssel 38 mit sofortigem commit?",
             "WEST und NORTH würden beide in running erscheinen.",
             "Nur WEST würde aktiv, da die aktuelle Sitzung ausschließlich Schlüssel 38 verändert.",
             "Nur NORTH würde aktiv, da der candidate beim ersten Schreibzugriff bereits belegt war.",
             "Der Schlüssel begrenzt das Editieren des Entwurfs. Der Commit übernimmt den "
             "gesamten Entwurf und damit auch den bereits vorgemerkten Wert NORTH."),
            ("Was ist der nächste zulässige Schritt, solange Team B seinen Entwurf noch benötigt?",
             "Schreiben aussetzen und einen abgestimmten, sauberen candidate anfordern.",
             "Den candidate sperren und den fremden Entwurf mit discard-changes entfernen.",
             "Mit edit-config direkt running wählen und den candidate unverändert lassen.",
             "Das Löschen fremder Arbeit ist nicht freigegeben. Der Server bietet keinen "
             "direkten Schreibzugriff auf running. Eine Sperre bereinigt keine vorhandenen Änderungen."),
            ("Der Entwurf ist jetzt sauber. Welche Folge schützt die Freigabe am besten?",
             "Sperren, neu vergleichen, 38 ändern, validieren, Gesamtdifferenz prüfen, committen.",
             "Den letzten Vergleich vor der Sperre verwenden, 38 ändern, validieren und sofort committen.",
             "Candidate sperren, 38 ändern und nach erfolgreichem validate die Sitzung beenden.",
             "Ein erneuter Vergleich unter Sperre erkennt zwischenzeitliche Änderungen. Validate "
             "prüft die Modellregeln. Erst der Vergleich mit dem Auftrag prüft den fachlichen Umfang."),
            ("Welchen Abschluss dokumentierst du nach dem Commit und vor dem Entsperren?",
             "In running weicht nur WEST auf 38 ab. GREEN und die IPs sind unverändert.",
             "candidate zeigt WEST und NORTH mit den bisherigen IPs und der letzte Commit meldet ok.",
             "running zeigt WEST auf 38 und der Server meldet keine Validierungsfehler.",
             "Der erneute Vergleich von running mit der Ausgangslage erfasst auch unerwünschte "
             "Nebenwirkungen. Anschließend die Sperre freigeben, auch bei einem abgebrochenen Ablauf."),
        ],
    },
    40: {
        "title": "Das kleine Formular funktioniert",
        "brief": """Im virtuellen Netz BLUE erreicht der Client an Edge A den Dienst
an Edge B. Große Übertragungen stocken. Der Rückweg funktioniert.
Die Fabric muss innere IPv4-Pakete bis 1500 Byte ohne Fragmentierung
tragen. Alle Messungen im Hinweg verwenden dasselbe Paar von RLOCs
und denselben Pfad. Die Größen sind IP-Gesamtlängen.

LISP          Ziel-EID am erwarteten Edge B registriert und gecacht
VXLAN         VNI 5100 auf beiden Edges
Gruppenregel  SGT 12 nach 30 für den Test erlaubt, keine neuen Denys

Messung am Edge A    innen    außen mit DF    Empfang an Edge B
Probe 1               1450          1500         ja
Probe 2               1451          1501         nein

IP-MTU im Hinweg
A nach T1    1600     T1 nach T2    1500     T2 nach B    1600
T1 meldet pro Probe 2 einen zusätzlichen MTU-Drop Richtung T2.
Die Hardware unterstützt auf beiden Seiten der Strecke 1600 Byte.
Die Kapselung bleibt im Test konstant. DF verbietet Fragmentierung.""",
        "questions": [
            ("Wo wurde der Verlust der zweiten Probe gemessen?",
             "Am Ausgang von T1 in Richtung T2.",
             "An Edge B bei Zuordnung der VNI zum virtuellen Netz BLUE.",
             "Am Eingang von Edge A bei der Auswahl des Ziel-RLOC.",
             "Das äußere Paket wurde bereits erzeugt. Sein Verschwinden passt zum wachsenden "
             "Drop-Zähler auf T1. Ein erfolgreicher kleiner Test allein wäre dafür kein Beleg."),
            ("Welche minimale durchgängige IP-MTU verlangt die gezeigte Kapselung für das Soll?",
             "1550 Byte", "1501 Byte", "1600 Byte",
             "Beide Messungen ergeben 50 Byte Differenz zwischen innerem und äußerem IP-Paket. "
             "Bei 1500 Byte innen werden folglich 1550 Byte außen benötigt."),
            ("Welche Änderung erfüllt den Auftrag auch für Nicht-TCP-Verkehr?",
             "Die IP-MTU der Verbindung T1–T2 an beiden Enden auf 1600 anheben.",
             "An beiden Clientzugängen die IP-MTU auf die nachweislich funktionierenden 1450 senken.",
             "An Edge A die TCP-MSS so begrenzen, dass kein TCP-Segment den Engpass erreicht.",
             "Der Auftrag umfasst vollständige 1500-Byte-Pakete unabhängig vom Transportprotokoll. "
             "Eine MSS-Anpassung betrifft TCP und lässt den Engpass im Underlay bestehen."),
            ("Welche Abnahme prüft die Anforderung und den Erhalt der Segmentierung?",
             "1500 Byte innen mit DF beidseitig prüfen, Drops zählen und gesperrte Gruppe testen.",
             "1500 Byte direkt zwischen den RLOCs senden und die LISP-Registrierung des Zielclients prüfen.",
             "Die erste kleine Probe in beiden Richtungen wiederholen und die VNI auf beiden Edges auslesen.",
             "Ein Test direkt zwischen RLOCs enthält den gemessenen Overlay-Aufschlag nicht. "
             "Ein zusätzlich verweigerter Gruppenfluss kontrolliert die unveränderte Zugriffsgrenze."),
        ],
    },
    41: {
        "title": "Gespräche mit Aussetzern in der Filiale",
        "brief": """In VPN 10 gehen Sprache und Datensicherung zum Standort HQ.
Sprache muss einen SLA-konformen Transport nutzen, Sicherungen
bleiben auf biz-internet. Beide zulässigen TLOCs für das HQ-Präfix
sind installiert. OMP und beide BFD-Sitzungen sind UP.

Abgeschlossene Messfenster, über drei Intervalle stabil
Transport       Verlust   Latenz    Jitter
biz-internet    0,4 %     75 ms     42 ms
mpls            0,8 %    105 ms     15 ms
VOICE maximal   1,0 %    120 ms     20 ms

Wirksame Regeln des Übungsmodells, erster Treffer entscheidet
10   VPN 10 nach HQ, alle Apps    biz-internet fest
20   VPN 10 nach HQ, Sprache      VOICE, bevorzugt biz-internet,
                                   bei SLA-Verletzung geeigneter Ersatz
30   Standard                     unverändert

Neue Gespräche im Test      erkannt als Sprache, Regel 10 +12
Neue Sicherungen im Test    erkannt als Backup, Regel 10 +3
Regel 20                     keine neuen Treffer""",
        "questions": [
            ("Welche Transporte erfüllen zurzeit alle drei VOICE-Grenzen?",
             "Nur mpls", "Beide Transporte", "Nur biz-internet",
             "biz-internet liegt mit 42 ms über dem Jitterlimit. mpls hält alle drei "
             "Grenzen ein. Der Sitzungsstatus allein weist keine Sprachqualität nach."),
            ("Was erklärt die Auswahl bei den zwölf Gesprächen?",
             "Die allgemeine Regel greift bereits vor der für Sprache vorgesehenen Prüfung.",
             "Die Klassifizierung erkennt die Gespräche ausschließlich als Datensicherung.",
             "Die HQ-Route fehlt im OMP und verhindert die Auswahl von mpls.",
             "Die Gespräche wurden erkannt und erhöhten den ersten Zähler. Die spezifische "
             "Regel kam bei diesen neuen Flüssen nicht zum Einsatz."),
            ("Welche kleinste Änderung erhält die geforderte Behandlung der Sicherungen?",
             "Die Sprachregel vor der allgemeinen HQ-Regel auswerten.",
             "In der allgemeinen HQ-Regel den festen Transport auf mpls umstellen.",
             "In VOICE den Jittergrenzwert auf 45 ms anheben und die Reihenfolge beibehalten.",
             "Die spezifische Regel erfasst die Sprache zuerst. Die verbleibenden "
             "Datenflüsse behalten ihre bisherige Transportwahl und der SLA bleibt erhalten."),
            ("Welche Messung zeigt bei unveränderten Pfadwerten die richtige Anwendung der Änderung?",
             "Regeltreffer für Sprache auf mpls und Sicherungen auf biz-internet.",
             "Beide BFD-Sitzungen UP und beide HQ-TLOCs weiterhin installiert.",
             "Neue Gespräche und neue Sicherungen über mpls bei Jitter unter 20 ms.",
             "Nur die Messung je Anwendung prüft gleichzeitig den Ersatzweg für Sprache "
             "und den Erhalt der bisherigen Behandlung der Sicherungen."),
        ],
    },
    42: {
        "title": "Die zweite Änderung am selben Port",
        "brief": """Das Betriebsteam darf nur die Beschreibung von Port 7 auf KASSE setzen.
Ein anderes Team ändert parallel das VLAN. Die Übungs-API verwendet
starke ETags. PATCH mit If-Match gilt nur für die gelesene Version.
Ein erfolgreicher PATCH-Auftrag läuft asynchron.

09:00 GET /ports/7       200  ETag "p8"
      {"description":"ALT","vlan":10,"enabled":true}
09:01 Team B bestätigt die freigegebene Umstellung auf VLAN 20.
09:02 PATCH /ports/7     If-Match "p8"
      {"description":"KASSE"}
      Antwort 412 Precondition Failed
09:03 GET /ports/7       200  ETag "p9"
      {"description":"ALT","vlan":20,"enabled":true}

Für den Folgetest liefert ein angenommener Auftrag HTTP 202 mit einer
Task-ID. Der Task kennt RUNNING, SUCCESS und FAILED. Die Änderung von
Team B muss erhalten bleiben.""",
        "questions": [
            ("Was belegt die Antwort um 09:02 im Zusammenspiel mit den beiden GETs?",
             "Die gelesene Version war überholt und die Schreibbedingung wurde abgewiesen.",
             "Der Auftrag wurde angenommen und wartet auf die Verarbeitung von VLAN 20.",
             "Die Ressource wurde gelöscht und mit der gleichen Portnummer neu angelegt.",
             "Der Versionswert wechselte von p8 auf p9. Das If-Match des ersten Versuchs "
             "passt nicht mehr. Die beiden GETs belegen keinen Austausch des Ports."),
            ("Welcher Folgeauftrag wahrt nach Prüfung der neuen Daten beide Freigaben?",
             'PATCH nur mit description=KASSE und If-Match "p9".',
             'PUT mit dem vollständigen Ausgangsobjekt von 09:00, KASSE und If-Match "p9".',
             'PATCH nur mit description=KASSE und If-Match "*".',
             "Der gezielte PATCH bewahrt das geänderte VLAN. Der Versionsvergleich schützt "
             "vor einer weiteren Änderung seit 09:03. Ein Stern prüft nur die Existenz."),
            ("Der neue Auftrag liefert 202. Der erste Abruf der Task-ID liefert HTTP 200 und RUNNING. Was folgt?",
             "Dieselbe Task-ID mit begrenzter Wartezeit bis zum Endzustand beobachten.",
             "Den Auftrag als abgeschlossen markieren, weil die Statusabfrage HTTP 200 lieferte.",
             "Einen zweiten identischen PATCH absenden und die neuere Task-ID verwenden.",
             "HTTP 200 bestätigt das Lesen des Status. RUNNING beschreibt eine noch laufende "
             "Verarbeitung. Bei Zeitüberschreitung bleibt das Ergebnis offen."),
            ("Welcher Befund erfüllt den Auftrag nach Task-Status SUCCESS?",
             "GET von Port 7 zeigt KASSE, VLAN 20 und enabled=true.",
             "GET von Port 7 zeigt KASSE, VLAN 10 und enabled=true.",
             "GET von Port 7 liefert ein neues ETag und HTTP 200 ohne Auswertung der Felder.",
             "Die Abnahme prüft Zielwert und beide unveränderten Felder gegen die zuletzt "
             "freigegebene Version. Eine neue Versionskennung allein erklärt die Änderung nicht."),
        ],
    },
    43: {
        "title": "Freigabe der zweiten Gebäudeanbindung",
        "brief": """Der neue Weg führt von A über Transit-Switch T nach B. Der Betreiber
fordert vertraulichen Transport auch für Nicht-IP-Nutzdaten auf beiden
physischen Verbindungen. T ist ein vertrauenswürdiger Übergabepunkt.
Für ERP über TCP/443 gilt Mitarbeitende erlauben, Gäste sperren.

Prüfprotokoll mit markierten Nutzdaten
Verbindung   MKA      MACsec-Nutzdaten   Testmuster auf dem Kabel
A–T          aktiv    verschlüsselt      nicht lesbar
T–B          aus      Klartext           lesbar

Identitäten am Zugang           Gruppe am ERP-Durchsetzungspunkt
Mitarbeiter M   SGT 5            SGT 5
Gast G          SGT 9            SGT 5

Effektive Gruppenmatrix am ERP
5 nach 30   TCP/443 erlauben     Treffer +2
9 nach 30   TCP/443 sperren      Treffer +0

Je ein neuer Verbindungsversuch von M und G war erfolgreich.
Der ERP-Server gehört zur Gruppe 30. Das bestehende Gruppenschema
und der Zugang der Mitarbeitenden müssen erhalten bleiben.""",
        "questions": [
            ("Welche zwei Befunde benötigen voneinander unabhängige Korrekturen?",
             "Unverschlüsselte Strecke T–B und falsche Quellgruppe von G bei der Durchsetzung.",
             "Unverschlüsselte Strecke A–T und fehlende Sperrregel für Gruppe 9 nach 30.",
             "Fehlerhafte Zielgruppe des ERP und fehlende Anwendungserkennung für TCP/443.",
             "Die Nutzdaten sind nur auf T–B lesbar. Die Sperrregel existiert, sieht aber "
             "keinen Gastverkehr, weil beide Verbindungen am Prüfpunkt Gruppe 5 tragen."),
            ("Welche Maßnahme erreicht das geforderte Schutzziel für die Leitung?",
             "MACsec mit Vertraulichkeit an T und B für deren gemeinsamen Link einrichten.",
             "Nur für die ERP-Anwendung zwischen M und Server einen TLS-Tunnel erzwingen.",
             "Auf der Strecke A–T die MKA-Schlüssel häufiger wechseln.",
             "Der Schutz einer Ethernet-Verbindung endet am beteiligten Switch. Die zweite "
             "Strecke benötigt eigenen Schutz, der auch Nicht-IP-Nutzdaten erfasst."),
            ("Wie grenzt du den Gastzugriff ein, ohne die Mitarbeiterregel zu beschädigen?",
             "Die Zuordnung von G verfolgen und den ersten Wechsel von 9 auf 5 korrigieren.",
             "Die vorhandene Sperrregel für Gruppe 9 vor die Erlaubnis für Gruppe 5 verschieben.",
             "Die Erlaubnis für Gruppe 5 vorübergehend durch eine Sperre für beide Gruppen ersetzen.",
             "Für den am ERP ermittelten Quellwert 5 kann eine Regel für Gruppe 9 nicht greifen. "
             "Die Messungen grenzen den Fehler auf den Pfad ein, verraten aber noch keinen konkreten Port."),
            ("Welche Abnahme prüft beide Schutzziele und die Verfügbarkeit für Mitarbeitende?",
             "Beide Kabel auf Verschlüsselung prüfen, ERP für M und G testen und beide Regelzähler auswerten.",
             "MKA auf beiden Links bestätigen, G am Zugang als Gruppe 9 sehen und den ERP-Ping von M prüfen.",
             "Auf T–B ein verdecktes Muster zeigen und für beide ERP-Verbindungen einen Timeout nachweisen.",
             "Die Leitungsprüfung betrifft beide Verbindungen. Die beiden neuen TCP-Tests "
             "mit getrennten Zählern belegen erlaubte Nutzung und korrekte Sperre am Ziel."),
        ],
    },
}


def _clock(seconds):
    minutes, remainder = divmod(math.ceil(seconds), 60)
    return f"{minutes:02d}:{remainder:02d}"


def _line(prefix, text):
    print(textwrap.fill(text, width=78, initial_indent=prefix,
                        subsequent_indent=" " * len(prefix), break_on_hyphens=False))


def run(n):
    """Run one timed case. Late submissions never earn credit."""
    if n not in CASES:
        print("Kein Transferfall für diese Labnummer.")
        return 1
    case = CASES[n]
    questions = case["questions"]
    print(f"\nLab {n} · {case['title']} · 12 Minuten")
    print("Wähle 1, 2 oder 3. Enter gibt die Antwort verbindlich ab. X bricht ab.")
    print("Die Zeit läuft ab Anzeige des Falls. Bei jeder Eingabe wird die Frist geprüft.")
    print("Du bestehst mit vier richtigen Antworten in der Zeit. Hinweise folgen am Ende.")
    rng = random.SystemRandom()
    answers = []
    start = time.monotonic()
    submitted = start
    print("\n" + case["brief"])
    try:
        for i, (prompt, correct, other, last, _) in enumerate(questions, 1):
            options = [correct, other, last]
            rng.shuffle(options)
            print()
            _line(f"{i}/{len(questions)}  ", prompt)
            for idx, option in enumerate(options, 1):
                _line(f"  {idx}) ", option)
            while True:
                submitted = time.monotonic()
                left = start + LIMIT - submitted
                if left <= 0:
                    break
                value = input(f"Restzeit {_clock(left)} · Auswahl > ").strip().lower()
                submitted = time.monotonic()
                if submitted > start + LIMIT:
                    break
                if value == "x":
                    print("Abgebrochen. Keine Auswertung.")
                    return 2
                if value in ("1", "2", "3"):
                    answers.append(options[int(value) - 1])
                    break
                print("Bitte 1, 2 oder 3 wählen. X bricht den Fall ab.")
            if len(answers) < i:
                break
    except (KeyboardInterrupt, EOFError):
        print("\nAbgebrochen. Keine Auswertung.")
        return 2

    if len(answers) < len(questions):
        print("\nZeit abgelaufen. Offene und verspätete Antworten zählen nicht.")
    points = sum(answer == row[1] for answer, row in zip(answers, questions))
    passed = points == len(questions)
    print(f"\nAuswertung · {points}/{len(questions)} · {_clock(submitted - start)} · "
          f"{'Bestanden' if passed else 'Offen'}")
    for i, (prompt, correct, _, _, reason) in enumerate(questions, 1):
        choice = answers[i - 1] if i <= len(answers) else None
        print()
        _line(f"{i}. ", prompt)
        if choice and choice != correct:
            _line("Deine Wahl · ", choice)
        if not choice:
            print("Keine fristgerechte Abgabe.")
        _line("Richtig · " if choice == correct else "Lösung · ", correct)
        _line("Grund · ", reason)
    return 0 if passed else 1
