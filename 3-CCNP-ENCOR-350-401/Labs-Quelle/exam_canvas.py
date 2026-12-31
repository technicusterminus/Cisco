"""Present an operational assignment on the exported CML workbench."""
import re
import textwrap


def lab_access(lab, notes):
    """Keep local console access in the private workbench, never in the terminal."""
    if not lab.get("konsole_login"):
        return ""
    user, password, enable = lab["konsole_login"]
    access = f"\n\n## Lokaler Labzugang\n\nKonsole `{user}` / `{password}`"
    if enable != password:
        access += f" · Enable `{enable}`"
    # Additional test accounts are only documented in the guided notes.
    for label, pattern in (
        ("VTY", r"Kennwort von `([^`\n]+)` hier `([^`\n]+)`"),
        ("Linux", r"Linux-Konsole meldest du dich mit `([^`\n]+)` / `([^`\n]+)`"),
    ):
        match = re.search(pattern, notes)
        if match:
            access += f"\n\n{label} `{match[1]}` / `{match[2]}`"
    return access


def render(doc, heading, brief, panel, minutes):
    """Replace guided annotations in place without touching devices or zones."""
    # Generated layout: header, one labelled rectangle per zone, task panel.
    # Reject an unfamiliar structure rather than importing a guided fallback.
    panels = doc["annotations"]
    expected = ["rectangle", "text", "text", "text", "text"]
    expected += ["rectangle", "text"] * ((len(panels) - 8) // 2)
    expected += ["rectangle", "text", "text"]
    if [a["type"] for a in panels] != expected:
        raise ValueError("Unbekanntes CML-Layout für " + heading)
    panels[1]["text_content"] = "ENCOR · Wartungsfenster"
    panels[2]["text_content"] = heading
    panels[3]["text_content"] = brief
    panels[4]["text_content"] = f"Details im Tab Notizen · Zeitbudget {minutes} Minuten"
    panels[-2]["text_content"] = "Sollzustand"
    panels[-1]["text_content"] = textwrap.fill(panel, width=66, break_on_hyphens=False)
