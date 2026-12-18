"""Optional one-way due list and explicit review tag transfer via AnkiConnect."""
import argparse
from collections import Counter
import json
from pathlib import Path
from urllib.request import Request, urlopen

import encor_hub

TAG = "ENCOR::Nacharbeiten"
DECK = 'deck:"ENCOR::Kompendium"'


def call(action, **params):
    data = json.dumps(dict(action=action, params=params, version=6)).encode()
    with urlopen(Request("http://127.0.0.1:8765", data, {"Content-Type":"application/json"}), timeout=30) as response:
        value = json.load(response)
    if value.get("error"):
        raise RuntimeError(value["error"])
    return value["result"]


def sync(cards, status=None, api=call):
    ids = api("findNotes", query=DECK)
    if not ids:
        raise ValueError("Deck ENCOR::Kompendium nicht gefunden oder leer.")
    due = set(api("findNotes", query=DECK+" is:due"))
    notes = {}
    for i in range(0, len(ids), 250):
        for note in api("notesInfo", notes=ids[i:i+250]):
            front = min(note["fields"].values(), key=lambda f:f["order"])["value"]
            notes[front] = note if front not in notes else None
    counts = Counter(front for block in cards.values() for front, _ in block)
    result, add, remove = {}, [], []
    matched = 0
    if status is not None and (status.get("version") != 1 or not isinstance(status.get("ids"), dict)):
        raise ValueError("Ungültiger Export.")
    for code, block in cards.items():
        for i, (front, _) in enumerate(block):
            note = notes.get(front)
            if not note or counts[front]!=1:
                continue
            matched += 1
            ident = note["noteId"]
            if ident in due:
                result.setdefault(code, []).append(i)
            if status is not None:
                miss = status["ids"].get(code, {}).get(str(i))
                if miss is True and TAG not in note["tags"]:
                    add.append(ident)
                if miss is False and TAG in note["tags"]:
                    remove.append(ident)
    if not matched:
        raise ValueError("Keine eindeutigen englischen Vorderseiten erkannt.")
    for action, group in [("addTags",add), ("removeTags",remove)]:
        if group:
            api(action, notes=group, tags=TAG)
    return result, matched, len(add), len(remove)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", type=Path, help="Kartenstatus aus dem Trainer als Tag übernehmen")
    args = parser.parse_args()
    status = json.loads(args.apply.read_text("utf8")) if args.apply else None
    data, found, added, removed = sync(encor_hub.cards(), status)
    target = Path.home()/".encor-due.json"
    target.write_text(json.dumps(data), encoding="utf8")
    print(f"{found} erkannt, {sum(map(len,data.values()))} fällig, {added} markiert, {removed} entmarkiert.")
