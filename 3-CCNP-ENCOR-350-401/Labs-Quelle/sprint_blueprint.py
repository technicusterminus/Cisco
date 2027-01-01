"""Primary ENCOR v1.2 objective per item. Training counts, not Cisco scores."""

DOMAINS = (
    ("Architektur", 15),
    ("Virtualisierung", 10),
    ("Infrastruktur", 30),
    ("Network Assurance", 10),
    ("Security", 20),
    ("Automation und KI", 15),
)

# Rows follow DOMAINS. Each ID has just one primary objective, even where
# answering the question involves skills from two different domains.
FORMS = (
    (  # P1
        "K31 D01 D08 D16 S56 S71 X01",
        "K26 D21 S36 S46 S76",
        "T01 K01 K06 K11 K16 K36 K41 K46 B01 S01 S06 S21 S31 S41 S51",
        "S61 S81 S34 X08 X09",
        "K21 D06 D26 S66 SEC01 SEC06 X12 X13 X14 X15",
        "S91 S96 AUT03 AUT08 X38 X39 X40",
    ),
    (  # P2
        "K32 D07 D12 D17 S57 S72 X02",
        "K27 D22 S37 S47 S77",
        "T02 K03 K07 K12 K17 K37 K42 K47 B07 S02 S07 S17 S22 S42 S52",
        "S62 S82 AUT04 S84 X10",
        "K22 D02 D27 S67 SEC02 SEC07 X16 X17 X18",
        "S92 S97 X41 X42 X43 X44 X45",
    ),
    (  # P3
        "K33 D03 D11 D13 D18 S58 S73",
        "K28 D23 S38 S48 S78",
        "K02 K08 K13 K18 K38 K43 B14 S03 S08 S18 S23 S28 S43 S53",
        "K48 S63 S83 S93 X11",
        "T03 K23 S68 SEC03 SEC08 X19 X20 X21 X22 X23",
        "S98 AUT07 X46 X47 X48 X49 X50",
    ),
    (  # P4
        "D04 D09 D14 D19 S59 X03 X04",
        "K29 S49 S79 D10 D20",
        "T04 K04 K09 K14 K19 K24 K39 K44 B03 S04 S09 S19 S24 S44 S54",
        "K34 K49 D29 S64 S94",
        "S69 S74 SEC04 X24 X25 X26 X27 X28 X29",
        "S99 AUT01 AUT06 X51 X52 X53 X54",
    ),
    (  # P5
        "D15 D28 S60 S75 X05 X06 X07",
        "K30 D05 D30 S50 S80",
        "K05 K10 K15 K20 K25 K40 K45 B15 S05 S10 S25 S45 S55 S70",
        "T05 K35 S35 S65 S85 S95",
        "SEC05 X30 X31 X32 X33 X34 X35 X36 X37",
        "K50 S100 AUT02 AUT05 X55 X56 X57",
    ),
)


def breakdown(results):
    """Count even skipped and expired tasks in the denominator."""
    by_key = {r.key: r.status for r in results}
    for rows in FORMS:
        if set(by_key) == set(" ".join(rows).split()):
            return [
                dict(domain=name, weight=weight, total=len(row.split()),
                     correct=sum(by_key[k] == "OK" for k in row.split()))
                for (name, weight), row in zip(DOMAINS, rows)
            ]
    return []
