"""Refresh the embedded offline show-command samples from isolated lab faults."""
import importlib
import json
import re
from pathlib import Path

from lablib import full_config


def sections(lines):
    blocks = {}
    for line in lines:
        if not line.strip() or line.strip() == "!":
            continue
        if not line.startswith(" "):
            header = line
            blocks.setdefault(header, [])
        else:
            blocks[header].append(line)
    return blocks


def exhibit(lines, scope):
    if scope.startswith("interface "):
        command = "show running-config " + scope
        output = [scope, *sections(lines)[scope]]
    elif scope.startswith(("router ", "vrf ", "crypto ")):
        command = "show running-config | section ^" + scope + "$"
        output = [scope, *sections(lines)[scope]]
    else:
        command = "show running-config | include ^" + scope
        output = [line for line in lines if line.startswith(scope)]
    return {"cmd": command, "out": "\n".join(output)}


def make_sample(lab, fault):
    node = next(n for n in lab["nodes"] if n["name"] == fault["node"])
    good = full_config(node, True)
    bad = full_config(node, True, [fault])
    before, after = sections(good), sections(bad)
    changed = next(key for key in before if before[key] != after.get(key))
    if changed.startswith("ip "):
        changed = " ".join(changed.split()[:2])
    alternatives = [key for key in after if key.startswith(("router ", "interface ", "vrf ", "crypto ikev2 "))]
    alternatives.sort(key=lambda key: (key.split()[0] != changed.split()[0], key.startswith("interface Loopback")))
    scopes = [changed] + [key for key in alternatives if key != changed][:2]
    samples = [exhibit(bad, scope) for scope in scopes]
    assert samples[0] != exhibit(good, changed)
    return samples


def main():
    samples = {}
    for number in range(1, 7):
        lab = importlib.import_module(f"lab_c{number}").LAB
        for index, fault in enumerate(lab["faults"], 1):
            samples[f"C{number}-{index}"] = make_sample(lab, fault)
    page = Path(__file__).resolve().parents[1] / "Trainer" / "ticket-trainer.html"
    source = page.read_text(encoding="utf-8")
    data = json.dumps(samples, ensure_ascii=False, indent=2)
    source, count = re.subn(r"/\* exhibits:start \*/.*?/\* exhibits:end \*/",
                            lambda _: "/* exhibits:start */\nconst samples = " + data + ";\n/* exhibits:end */",
                            source, flags=re.S)
    assert count == 1
    page.write_text(source, encoding="utf-8")


if __name__ == "__main__":
    main()
