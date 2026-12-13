# Abnahme · Übung 07

Die vier Ergebnisse sind OFFEN, ABWEICHUNG, FORMAT und RECHTE. Das vereinfachte Schema gilt für diese Übung. Bei realen APIs bestimmt der konkrete Vertrag die Felder und Statuscodes.

```python
import json


def payload(enabled):
    if type(enabled) is not bool:
        raise TypeError("enabled braucht bool")
    return json.dumps({"enabled": enabled})


def bewerte(status, body, gelesen):
    if status == 401:
        return "ANMELDUNG"
    if status == 403:
        return "RECHTE"
    if status == 202:
        task = body.get("taskId") if isinstance(body, dict) else None
        return "OFFEN" if isinstance(task, str) and task else "FORMAT"
    if status not in (200, 204):
        return "FEHLER"
    value = gelesen.get("enabled") if isinstance(gelesen, dict) else None
    if type(value) is not bool:
        return "FORMAT"
    return "OK" if value else "ABWEICHUNG"
```

JSON verlangt doppelte Anführungszeichen um Feldnamen und kleingeschriebenes `false`. Der Python-Dictionary-Text erfüllt beides nicht. Ein String mit Inhalt ist in Python wahr, auch wenn er „false“ enthält.

NETCONF prüft mit `get-config` und Quelle `running` den aktiven Stand vor und nach dem Commit. Die Änderung in candidate allein ist kein Nachweis. Lies zusätzlich den operativen Interfacezustand über `get` im passenden Modell und teste den Datenweg. Ein aktiviertes Interface kann physisch down sein.

Zusatztest im TestCase: `self.assertEqual(bewerte(202, {"taskId": "8"}, {"enabled": True}), "OFFEN")`. Ein passender Wert kann schon vorher vorhanden gewesen sein.
