"""Prüfdefinition Lab 17 – QoS mit MQC. Texte liest alt_labs aus den Lab-Dateien.
Ticket 1 wird per Runtime so gesetzt, dass VOICE EF nicht mehr trifft (die match-all-Variante des Repair-Labs
lässt sich nicht ändern, solange die Klasse in einer Policy hängt). Der Zustand der Repair-Topologie
(match-all mit EF und CS5) erfüllt die Prüfung ebenfalls nicht."""

VOICE_OK = r"(?s)Class Map match-any VOICE.*?Match\s+dscp ef"
WAN = "show running-config | section policy-map WAN"
MARK = "show running-config | section policy-map MARK"

LAB = dict(
    num="17",
    checks=[
        ("R1", "show class-map VOICE", VOICE_OK),
        ("R1", "show policy-map interface GigabitEthernet0/1", r"Service-policy output: WAN"),
        ("R1", WAN, r"shape average 2000000"),
        ("R1", MARK, r"set dscp default"),
    ],
    faults=[
        # Ticket 1: VOICE matcht nicht auf EF (match-all mit zwei Bedingungen im Repair-Lab).
        dict(probe=("R1", "show class-map VOICE", VOICE_OK),
             inject=["class-map match-any VOICE", "no match dscp ef", "match dscp cs5"],
             revert=["class-map match-any VOICE", "no match dscp cs5", "match dscp ef"], settle=5),
        # Ticket 2: die Policy WAN hängt an Gi0/0 statt an Gi0/1.
        dict(probe=("R1", "show policy-map interface GigabitEthernet0/1", r"Service-policy output: WAN"),
             inject=["interface GigabitEthernet0/1", "no service-policy output WAN",
                     "interface GigabitEthernet0/0", "service-policy output WAN"],
             revert=["interface GigabitEthernet0/0", "no service-policy output WAN",
                     "interface GigabitEthernet0/1", "service-policy output WAN"], settle=10),
        # Ticket 3: Shaper auf 20 kbit/s statt 2 Mbit/s.
        dict(probe=("R1", WAN, r"shape average 2000000"),
             inject=["policy-map WAN", "class class-default", "shape average 20000"],
             revert=["policy-map WAN", "class class-default", "shape average 2000000"], settle=5),
        # Ticket 4: der Gast wird auf EF gesetzt, statt auf default begrenzt.
        dict(probe=("R1", MARK, r"set dscp default"),
             inject=["policy-map MARK", "class GUEST-CM",
                     "no police rate 256000 bps conform-action transmit exceed-action drop", "set dscp ef"],
             revert=["policy-map MARK", "class GUEST-CM", "set dscp default",
                     "police rate 256000 bps conform-action transmit exceed-action drop"], settle=5),
        # Ticket 5: VOICE hat nur `bandwidth percent`, keine Prioritätswarteschlange.
        dict(probe=("R1", "show running-config | section policy-map QUEUE", r"priority percent 20"),
             inject=["policy-map QUEUE", "class VOICE", "no priority percent 20", "bandwidth percent 20"],
             revert=["policy-map QUEUE", "class VOICE", "no bandwidth percent 20", "priority percent 20"], settle=5),
    ],
)
