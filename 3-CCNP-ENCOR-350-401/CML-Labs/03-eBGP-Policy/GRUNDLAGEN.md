# Lab 03 · Grundlagen – Sitzung, Passwort, Peer-Group

**Ziel 3.2.c** · 30 min · Einstieg · Startdatei [`topology-grundlagen-iol.yaml`](topology-grundlagen-iol.yaml) (IOL XE, empfohlen) oder [`topology-grundlagen.yaml`](topology-grundlagen.yaml) (IOSv). Die Adressen sind konfiguriert, BGP noch nicht.

Hier geht es nur um die Sitzung selbst: Wer spricht mit wem, was schützt das Passwort, und wozu dient eine Peer-Group? Präfixe und Pfadwahl kommen erst in Teil A.

## Zum Mitzeichnen

```
                 R1  (AS 65001)
      10.12.0.1 /  \ 10.13.0.1
               /    \
    10.12.0.2 /      \ 10.13.0.2
            R2        R3
     (AS 65010)      (AS 65020)
```

Schreib an jedes Kabelende die Adresse. Du brauchst die Skizze in Schritt 3.

Auf IOL XE heißen die Ports `Ethernet0/0` (R1–R2) und `Ethernet0/1` (R1–R3), auf IOSv `GigabitEthernet0/0` und `0/1`. R2 und R3 nutzen jeweils Port 0/0.

## Schritt 0 · Erreichbarkeit

BGP läuft über TCP. Ohne IP-Verbindung gibt es keine Sitzung.

**Prüfen:** Auf R1 gelingen `ping 10.12.0.2` und `ping 10.13.0.2`.

## Schritt 1 · Eine Sitzung aufbauen

`neighbor` nennt immer die Adresse der **Gegenseite**, `remote-as` deren AS-Nummer.

```
R1(config)# router bgp 65001
R1(config-router)# neighbor 10.12.0.2 remote-as 65010
```

**Auftrag:** Konfiguriere die Gegenrichtung auf R2 selbst.

**Prüfen:** `show ip bgp summary` zeigt in der letzten Spalte eine `0`. Das heißt: Sitzung steht, noch keine Präfixe. Steht dort `Idle` oder `Active`, steht die Sitzung **nicht**.

**Beobachten:** `show tcp brief` zeigt die Verbindung. Welcher Router hat Port 179, welcher den zufälligen Port? Wer hat also angerufen?

## Schritt 2 · Passwort setzen

Setze auf **beiden** Seiten dasselbe Passwort. Auf R1:

```
R1(config-router)# neighbor 10.12.0.2 password BgpLab123
```

Baue die Sitzung danach auf R1 mit `clear ip bgp *` neu auf. Das ist hart und gehört nur ins Labor. Hier stellt es sicher, dass du die neue Einstellung prüfst und nicht die alte Sitzung.

**Prüfen:** Die Sitzung kommt wieder hoch.

## Schritt 3 · Kaputt machen und die Meldung lesen

**3a – falsches Passwort.** Ändere **nur auf R2** das Passwort auf `Falsch123` und gib dort `clear ip bgp *` ein. Warte auf der Konsole von R1 auf `%TCP-6-BADAUTH`. Das kann eine Weile dauern.

Notiere von **einer** Meldung, die Port 179 als Ziel nennt:

| Frage | Deine Antwort |
|---|---|
| Welche Adresse steht hinter `from`? Welcher Router ist das? | |
| Welche Adresse steht hinter `to`? Welcher Router ist das? | |
| Welcher Router hat die Meldung ausgegeben? | |
| Welche der beiden Adressen gehört auf R1 in den `neighbor`-Befehl? | |

**3b – fehlendes Passwort. Erst vorhersagen:** Welches Wort ändert sich in der Meldung auf R1, wenn R2 gar kein Passwort mehr hat? Entferne es auf R2 mit `no neighbor 10.12.0.1 password`, gib `clear ip bgp *` ein und vergleiche.

**Rückbau:** Setze auf R2 wieder `BgpLab123`. Weiter geht es erst, wenn die Sitzung steht.

## Schritt 4 · Peer-Group

Jetzt kommt R3 dazu und soll dasselbe Passwort nutzen. Statt es auf R1 pro Nachbar zu tippen, legst du eine Vorlage an:

```
R1(config-router)# neighbor PROVIDER peer-group              <- Gruppe anlegen
R1(config-router)# neighbor PROVIDER password BgpLab123      <- Einstellung der Gruppe
R1(config-router)# no neighbor 10.12.0.2 password            <- Einzelwert entfernen
R1(config-router)# neighbor 10.12.0.2 peer-group PROVIDER    <- Nachbar in die Gruppe
```

`remote-as` bleibt am einzelnen Nachbarn, weil R2 und R3 verschiedene AS-Nummern haben. In die Gruppe kommt nur, was alle gemeinsam haben.

**Auftrag:**

1. Nimm R3 auf R1 in dieselbe Gruppe auf, **ohne** das Passwort noch einmal einzugeben. Lege zuerst sein `remote-as` an.
2. Konfiguriere R3 ohne Peer-Group.
3. Baue auf R2 dieselbe Funktion mit einer Gruppe namens `KUNDE`.

**Erst vorhersagen:** Stört es, dass die Gruppe auf R1 `PROVIDER` und auf R2 `KUNDE` heißt?

**Prüfen:** Gib auf R1 `clear ip bgp *` ein. Danach stehen beide Sitzungen. `show ip bgp peer-group PROVIDER` nennt beide Nachbarn, und in `show running-config | section router bgp` steht das Passwort nur einmal.

## Schritt 5 · Ein Tippfehler im Gruppennamen

**Erst vorhersagen:** Was passiert auf R1 bei diesem Befehl?

```
R1(config-router)# neighbor PROVDER password BgpLab123
```

Probiere es aus. Bekommt R2 darüber ein Passwort?

## Schritt 6 · Ohne Hilfe

Lösche auf allen drei Routern BGP mit `no router bgp <AS>`. Baue beide Sitzungen aus dem Kopf neu auf, auf R1 mit Peer-Group und Passwort.

Beantworte danach auf Papier: Auf Router A erscheint

```
%TCP-6-BADAUTH: Invalid MD5 digest from 172.16.5.9(41022) to 172.16.8.1(179)
```

Welche Adresse hat Router A, welche sein Nachbar B? Schreibe die `neighbor`-Zeilen mit Peer-Group `EDGE` und Passwort `Geheim1` für **beide** Router.

**Abnahme:** Beide Sitzungen stehen nach `clear ip bgp *`, und du kannst zu jeder `neighbor`-Zeile sagen, ob nach `neighbor` ein Gruppenname oder eine Adresse steht und warum.

<details><summary>Hinweis zu Schritt 3</summary>

Die Prüfsumme prüft, wer das Segment bekommt. Wer meldet sich also?

</details>

<details><summary>Hinweis zu Schritt 4: Sitzung kommt nicht hoch</summary>

Vergleiche auf beiden Seiten `show running-config | section router bgp`. Steht das Passwort am selben Gruppennamen, dem der Nachbar zugewiesen ist?

</details>

[Lösung](solutions/GRUNDLAGEN.md) · [Weiter mit Teil A](README.md)
