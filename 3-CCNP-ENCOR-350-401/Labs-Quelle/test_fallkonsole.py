"""Exercise 32 interactive paths plus wrong answers and packaging."""
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1] / "CML-Labs"
sys.path.insert(0, str(ROOT))
import fallkonsole as app


class Reverse:
    @staticmethod
    def shuffle(values):
        values.reverse()


class Cases(unittest.TestCase):
    def test_package(self):
        for n in range(40, 44):
            doc = yaml.safe_load(next(ROOT.glob(f"{n}-*/topology.yaml")).read_text(encoding="utf8"))
            config = yaml.safe_load(doc["nodes"][0]["configuration"][0]["content"])
            self.assertEqual(config["write_files"][0]["content"], (ROOT / "fallkonsole.py").read_text(encoding="utf8"))
            self.assertIn(f"case.py {n}", doc["lab"]["notes"])

    def test_console(self):
        for n in range(40, 44):
            for lang in ("de", "en"):
                for fault in range(4):
                    for correct in (True, False):
                        answer = str(4 - fault)
                        choices = ["5", "1", "2", "3", "4", "5"] + [answer] * 3 + ["1" if correct else "2"]
                        with patch("builtins.input", side_effect=choices), redirect_stdout(io.StringIO()) as out:
                            app.run(n, lang, Reverse(), fault)
                        self.assertIn("4 / 4" if correct else "3 / 4", out.getvalue())
                        self.assertIn("Enter a listed number" if lang == "en" else "Nummer aus der Liste", out.getvalue())

    def test_two_mistakes_in_each_case(self):
        for n in range(40, 44):
            for fault in range(4):
                for wrong in ((0, 1), (2, 3)):
                    choices = [str(4-fault)]*3 + ["1"]
                    for index in wrong:
                        choices[index] = "2" if choices[index] == "1" else "1"
                    with patch("builtins.input", side_effect=["1","2","3","4","5"]+choices), \
                            redirect_stdout(io.StringIO()) as out:
                        app.run(n, "de", Reverse(), fault)
                    self.assertIn("2 / 4", out.getvalue())

    def test_python(self):
        for fault, expected in enumerate(("HTTPError 401", "KeyError", "stdout []", "stdout ['R1']")):
            self.assertIn(expected, app.replay(fault))


if __name__ == "__main__":
    unittest.main()
