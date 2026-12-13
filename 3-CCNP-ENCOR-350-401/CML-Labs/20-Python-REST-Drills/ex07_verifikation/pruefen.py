"""Lokaler Modellvertrag. Keine Verbindung zu Geräten."""


def payload(enabled):
    """Gib JSON-Text mit genau dem booleschen Feld enabled zurück.
    Bei anderen Eingabetypen wirf TypeError.
    """
    raise NotImplementedError


def bewerte(status, body, gelesen):
    """Prüfe das Ziel enabled=True. Die erste zutreffende Regel gewinnt.

    401 -> ANMELDUNG, 403 -> RECHTE
    202 -> OFFEN bei nichtleerer String-taskId im Antwortobjekt, sonst FORMAT
    andere Statuscodes außer 200 und 204 -> FEHLER
    Bei 200 oder 204 zählt das separat gelesene Objekt.
    Kein Objekt, fehlendes enabled oder kein boolescher Wert -> FORMAT
    True -> OK, False -> ABWEICHUNG
    """
    raise NotImplementedError
