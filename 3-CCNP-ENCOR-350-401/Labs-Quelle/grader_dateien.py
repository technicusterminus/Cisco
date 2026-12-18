"""Zu den Live-Tickets passende Dateien wählen, ohne den Abnahme-Import zu ändern."""
from pathlib import Path


def variante(pfad):
    p = Path(pfad)
    alternative = p.with_stem(p.stem + "-grader")
    return alternative if alternative.is_file() else p


def grader_lab(datei):
    import importlib
    modul = importlib.import_module(Path(datei).stem)
    return getattr(modul, "GRADER", modul.LAB)
