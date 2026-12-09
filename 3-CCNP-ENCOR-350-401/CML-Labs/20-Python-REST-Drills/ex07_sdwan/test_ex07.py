import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mock_api"))
import sdwan_server as server
import ex07_sdwan_client as c


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = server.make_server(0)
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        server.reset()

    def s(self, u="admin", p="Lab#2026!"):
        return c.login(self.base, u, p)

    def test_login_setzt_cookie_und_xsrf(self):
        s = self.s()
        self.assertTrue(s.cookies.get("JSESSIONID"))
        self.assertEqual(len(s.headers.get("X-XSRF-TOKEN", "")), 32)

    def test_login_falsch_trotz_200(self):
        with self.assertRaises(PermissionError):
            c.login(self.base, "admin", "falsch")

    def test_geraete(self):
        devs = c.get_devices(self.s(), self.base)
        self.assertEqual(len(devs), 9)
        self.assertEqual({d["device-type"] for d in devs}, {"vmanage", "vsmart", "vbond", "vedge"})

    def test_unerreichbar(self):
        self.assertEqual(c.unreachable_edges(self.s(), self.base), ["10.0.0.4"])

    def test_control_connections(self):
        s = self.s()
        self.assertTrue(c.control_connections_up(s, self.base, "10.0.0.1"))
        self.assertFalse(c.control_connections_up(s, self.base, "10.0.0.4"))

    def test_alarme_mit_scrollid(self):
        alarme = c.get_all_alarms(self.s(), self.base, count=10)
        self.assertEqual(len(alarme), 23)
        self.assertEqual(alarme[0]["uuid"], "alarm-01")
        self.assertEqual(alarme[-1]["uuid"], "alarm-23")
        self.assertEqual(len({a["uuid"] for a in alarme}), 23)

    def test_rediscover(self):
        self.assertTrue(c.rediscover(self.s(), self.base, "10.0.0.2").startswith("rediscover-"))

    def test_rediscover_ohne_xsrf(self):
        s = self.s()
        del s.headers["X-XSRF-TOKEN"]
        with self.assertRaises(PermissionError):
            c.rediscover(s, self.base, "10.0.0.2")

    def test_rediscover_nur_lesen(self):
        with self.assertRaises(PermissionError):
            c.rediscover(self.s("operator", "View#2026!"), self.base, "10.0.0.2")

    def test_rediscover_unbekannt(self):
        with self.assertRaises(ValueError):
            c.rediscover(self.s(), self.base, "192.0.2.1")


if __name__ == "__main__":
    unittest.main()
