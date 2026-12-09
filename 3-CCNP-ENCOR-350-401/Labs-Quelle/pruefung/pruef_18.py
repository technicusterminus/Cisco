"""Prüfdefinition Lab 18 – NetFlow und SPAN. Texte liest alt_labs aus den Lab-Dateien."""

# Eine Flow-Record in Benutzung lässt sich nicht ändern. Monitor lösen, Record ändern, Monitor neu aufbauen.
def _neu_aufbauen(match):
    return (["interface GigabitEthernet0/0", "no ip flow monitor MON input", "no ip flow monitor MON output",
             "exit", "no flow monitor MON", "flow record REC"] + match +
            ["exit", "flow monitor MON", "record REC", "exporter EXP", "exit",
             "interface GigabitEthernet0/0", "ip flow monitor MON input", "ip flow monitor MON output"])

LAB = dict(
    num="18",
    checks=[
        ("R1", "show running-config interface GigabitEthernet0/0", r"ip flow monitor MON input"),
        ("R1", "show flow record REC", r"match transport source-port"),
        ("R1", "show flow exporter EXP", r"Destination IP address: 10\.20\.20\.10"),
        ("SW1", "show monitor session 1", r"Gi1/2"),
    ],
    faults=[
        # Ticket 1: der Flow-Monitor hängt nicht an Gi0/0.
        dict(probe=("R1", "show running-config interface GigabitEthernet0/0", r"ip flow monitor MON input"),
             inject=["interface GigabitEthernet0/0", "no ip flow monitor MON input", "no ip flow monitor MON output"],
             revert=["interface GigabitEthernet0/0", "ip flow monitor MON input", "ip flow monitor MON output"],
             settle=5),
        # Ticket 2: die Flow-Record hat keine Port-Felder.
        dict(probe=("R1", "show flow record REC", r"match transport source-port"),
             inject=_neu_aufbauen(["no match transport source-port", "no match transport destination-port"]),
             revert=_neu_aufbauen(["match transport source-port", "match transport destination-port"]), settle=10),
    ],
)
