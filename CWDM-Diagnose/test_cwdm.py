import unittest

from cwdm import candidates, classify, parse_output


class Diagnose(unittest.TestCase):
    def test_jeder_abschnitt(self):
        for n in range(1, 9):
            for gap in range(n + 1):
                data = {}
                for i in range(1, n + 1):
                    data[i, "links"] = "down" if i > gap else "up"
                    data[i, "rechts"] = "down" if i <= gap else "up"
                self.assertEqual(candidates(n, data), [gap])

    def test_luecke_und_einzelfehler(self):
        self.assertEqual(candidates(3, {(3, "links"): "down", (1, "links"): "up"}), [1, 2])
        self.assertEqual(candidates(3, {(1, "links"): "down", (2, "links"): "up"}), [])
        self.assertEqual(candidates(3, {(1, "links"): "up"}), [])

    def test_ios_header(self):
        for body, expected in [
            ("up, line protocol is down", "up"),
            ("down, line protocol is down (notconnect)", "down"),
            ("administratively down, line protocol is down", "admin"),
            ("down, line protocol is down (err-disabled)", "admin")
        ]:
            self.assertEqual(parse_output("Te1/1/1", "TenGigabitEthernet1/1/1 is "+body)["state"], expected)
        self.assertEqual(parse_output("Gi1/0/1", "GigabitEthernet1/0/10 is up, line protocol is up")["state"], "unknown")

    def test_einseitig_admin_und_widerspruch(self):
        for pair, expected in [(("unknown", "down"), "down"), (("admin", "down"), "unklar"),
                               (("up", "down"), "unklar"), (("unknown", "unknown"), "unklar")]:
            self.assertEqual(classify(pair), expected)


if __name__ == "__main__":
    unittest.main()
