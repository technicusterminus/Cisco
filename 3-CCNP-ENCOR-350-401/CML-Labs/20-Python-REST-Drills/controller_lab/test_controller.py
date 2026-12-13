import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen

from server import Handler, ThreadingHTTPServer


class ControllerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.base = "http://127.0.0.1:" + str(server.server_port)
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)
        threading.Thread(target=server.serve_forever, daemon=True).start()

    def get(self, path):
        with urlopen(self.base + path, timeout=3) as response:
            self.assertEqual(response.status, 200)
            return json.load(response)

    def test_paths(self):
        with urlopen(self.base + "/", timeout=3) as response:
            self.assertIn(b"Controller-Labor", response.read())
        for path, status in [("/dataservice/device/bfd/sessions", 400),
                             ("/dataservice/device/bfd/sessions?deviceId=unknown", 404),
                             ("/missing", 404)]:
            with self.assertRaises(HTTPError) as error:
                self.get(path)
            self.assertEqual(error.exception.code, status)
            error.exception.close()

    def test_wan(self):
        devices = self.get("/dataservice/device")["data"]
        measurements = self.get("/lab/path")
        self.assertEqual(len(devices), 2)
        for device in devices:
            self.assertEqual(device["reachability"], "reachable")
            rows = self.get("/dataservice/device/bfd/sessions?deviceId=" + device["system-ip"])["data"]
            outage = device["host-name"] == "Filiale"
            self.assertEqual([r["local-color"] for r in rows if r["state"] == "down"],
                             ["mpls"] if outage else [])
            m = measurements[device["host-name"]]
            self.assertEqual(m["RTT_ms"] > m["SLA_max_ms"], outage)

    def test_assurance(self):
        task = self.get("/lab/issue")["Änderungsauftrag"]["taskId"]
        self.assertTrue(self.get("/dna/intent/api/v1/task/" + task)["response"]["isError"])
        rows = self.get("/lab/clients")["Messungen"]
        self.assertEqual({r["Zugang"] for r in rows if r["DHCP_ms"] > 1000}, {"Kabel", "WLAN"})
        config = self.get("/lab/effective")
        self.assertEqual([v for v in config if config[v]["Ist"] != config[v]["Soll"]], ["VLAN40"])
