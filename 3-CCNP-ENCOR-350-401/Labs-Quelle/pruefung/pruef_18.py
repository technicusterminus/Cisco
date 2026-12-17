"""Prüfdefinition Lab 18 – NetFlow und SPAN. Texte liest alt_labs aus den Lab-Dateien."""

# Record und Exporter in Benutzung lassen sich nicht ändern. Monitor lösen, Objekt ändern, Monitor neu aufbauen.
# Der Monitor wird dabei wieder an Gi0/0 gebunden. Ticket 1 (Monitor nicht gebunden) muss daher als LETZTES
# eingebaut werden, das Einbauen läuft in absteigender Ticketreihenfolge.
def _neu_aufbauen(objekt):
    return (["interface GigabitEthernet0/0", "no ip flow monitor MON input", "no ip flow monitor MON output",
             "exit", "no flow monitor MON"] + objekt +
            ["exit", "flow monitor MON", "record REC", "exporter EXP", "exit",
             "interface GigabitEthernet0/0", "ip flow monitor MON input", "ip flow monitor MON output"])


def _record(match):
    return _neu_aufbauen(["flow record REC"] + match)


def _exporter(ziel):
    return _neu_aufbauen(["flow exporter EXP", f"destination {ziel}"])

LAB = dict(
    num="18",
    checks=[
        ("R1", "show running-config interface GigabitEthernet0/0", r"ip flow monitor MON input"),
        ("R1", "show flow record REC", r"match transport source-port"),
        ("R1", "show running-config | section flow exporter", r"destination 10\.20\.20\.10\b"),
        ("SW1", "show monitor session 1", r"Gi1/2"),
    ],
    # Das SPAN-Ziel gehört nur zu Teil A. Im Repair-Lab steckt SPAN nur als Papier-Ticket, dort ist nichts konfiguriert.
    nur_bau=[("SW1", "show monitor session 1")],
    faults=[
        # Ticket 1: der Flow-Monitor hängt nicht an Gi0/0.
        dict(probe=("R1", "show running-config interface GigabitEthernet0/0", r"ip flow monitor MON input"),
             inject=["interface GigabitEthernet0/0", "no ip flow monitor MON input", "no ip flow monitor MON output"],
             revert=["interface GigabitEthernet0/0", "ip flow monitor MON input", "ip flow monitor MON output"],
             settle=5),
        # Ticket 2: die Flow-Record hat keine Port-Felder.
        dict(probe=("R1", "show flow record REC", r"match transport source-port"),
             inject=_record(["no match transport source-port", "no match transport destination-port"]),
             revert=_record(["match transport source-port", "match transport destination-port"]), settle=10),
        # Ticket 3: der Exporter schickt an 10.20.20.11 statt an den Collector 10.20.20.10.
        dict(probe=("R1", "show running-config | section flow exporter", r"destination 10\.20\.20\.10\b"),
             inject=_exporter("10.20.20.11"), revert=_exporter("10.20.20.10"), settle=10),
    ],
)
