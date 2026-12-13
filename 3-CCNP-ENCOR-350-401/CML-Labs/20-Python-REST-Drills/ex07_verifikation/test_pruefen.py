import json
import unittest

from pruefen import bewerte, payload


class TestChange(unittest.TestCase):
    def test_json(self):
        for value in (True, False):
            obj = json.loads(payload(value))
            self.assertEqual(set(obj), {"enabled"})
            self.assertIs(obj["enabled"], value)

    def test_type(self):
        for value in (1, 0, "true", None):
            with self.assertRaises(TypeError):
                payload(value)

    def test_status(self):
        for code, result in [(401, "ANMELDUNG"), (403, "RECHTE"), (500, "FEHLER")]:
            with self.subTest(code=code):
                self.assertEqual(bewerte(code, None, {"enabled": True}), result)

    def test_task(self):
        self.assertEqual(bewerte(202, {"taskId": "7"}, None), "OFFEN")
        for body in (None, {}, {"taskId": 7}, {"taskId": ""}):
            self.assertEqual(bewerte(202, body, None), "FORMAT")

    def test_readback(self):
        for code in (200, 204):
            with self.subTest(code=code):
                self.assertEqual(bewerte(code, None, {"enabled": True}), "OK")
                self.assertEqual(bewerte(code, None, {"enabled": False}), "ABWEICHUNG")
                for data in (None, {}, [], {"enabled": "true"}, {"enabled": 0}):
                    self.assertEqual(bewerte(code, None, data), "FORMAT")
