"""Small offline fixtures. No private captures are read by the test suite."""
import unittest
from unittest.mock import patch

import abnahme as a
import replay_exam as replay
from test_abnahme import evidence, trunk_samples


def capture(n):
    rows = {}
    for (host, cmd), text in evidence(n).items():
        rows.setdefault(host, {})[cmd] = text
    return rows


class ReplayTests(unittest.TestCase):
    def test_partial_and_full_repair_replay(self):
        for n in (10, 13, 16, 29):
            with self.subTest(lab=n):
                rows = capture(n)
                cfg = {host: x[replay.mixed.RUN] for host, x in rows.items() if replay.mixed.RUN in x}
                good = replay.targets(n)
                groups, docs = list(replay.groups(n)), replay.pruefmodus.exam_choices(n)
                for index in (0, 6):
                    old, new, count = replay.verify(n, docs[index], good, groups[index], rows, cfg)
                    self.assertNotEqual(old, new)
                    self.assertEqual(count, 2 if index == 0 else 6)
                with self.assertRaisesRegex(ValueError, "Fehlerbild"):
                    replay.verify(n, docs[1], good, groups[0], rows, cfg)
                # A grader returning a perfect score in every state is not a successful replay.
                with patch.object(replay, "score", return_value=(1, 1)), self.assertRaisesRegex(
                        ValueError, "Reparaturmaske"):
                    replay.verify(n, docs[0], good, groups[0], rows, cfg)

    def test_adjacent_commands_and_partial_repairs(self):
        original = {"R1": "hostname R1\ninterface Loopback0\n one\n two\n three\nend\n"}
        edits = [(replay.Edit("R1", cmd),) for cmd in ("one", "two", "three")]
        broken, fixes = replay.inject(1, original, edits, False)
        self.assertIn("Loopback0\nend", broken["R1"])
        self.assertIn("Loopback0\n one\n three\nend", replay.repair(broken, fixes, 5)["R1"])
        self.assertEqual(replay.repair(broken, fixes, 7), original)

    def test_no_invented_positive_control_overwrites_a_real_failure(self):
        rows = capture(13)
        cmd = "ping vrf BLUE 192.168.2.1 source 10.1.1.1"
        rows["R1"][cmd] = "Success rate is 0 percent (0/5)"
        del rows["R1"][cmd.replace("BLUE", "RED")]
        copy, ports, added = replay.prepare(13, rows)
        self.assertEqual((ports, added), (0, 1))
        self.assertNotIn(cmd.replace("BLUE", "RED"), rows["R1"])
        self.assertEqual(copy["R1"][cmd], rows["R1"][cmd])
        self.assertFalse(all(a.evaluate(13, {(h, c): t for h, row in copy.items() for c, t in row.items()}).values()))

    def test_disabled_parent_and_children_fail_even_with_green_traffic(self):
        for n, (port, hosts) in a.TRUNKS.items():
            for host in hosts:
                key = host, replay.mixed.RUN
                for suffix in ("", ".100" if n == 13 else ".10"):
                    with self.subTest(lab=n, host=host, subif=suffix):
                        data = evidence(n)
                        parent = "interface " + port + suffix + "\n"
                        self.assertIn(parent, data[key])
                        data[key] = data[key].replace(parent, parent + " shutdown\n")
                        self.assertFalse(all(a.evaluate(n, data).values()))
                if n != 7:
                    archive = capture(n)
                    parent = "interface " + port + "\n"
                    archive[host][key[1]] = archive[host][key[1]].replace(parent, parent + " shutdown\n")
                    model, ports, added = replay.prepare(n, archive)
                    self.assertEqual((ports, added), (1, 0))
                    self.assertNotEqual(model, archive)
                    self.assertEqual(model, capture(n))

    def test_local_or_misdirected_evidence_is_insufficient(self):
        for n in (5, 13, 23):
            for key, sample in trunk_samples(n).items():
                with self.subTest(lab=n, key=key):
                    data = evidence(n)
                    wrong = ["", sample + "\n" + sample]
                    if "ping" in key[1]:
                        wrong += [sample.replace("100 percent", "0 percent"),
                                  sample.replace("Echos to ", "Echos to 198.51.100.1, instead of ")]
                    if "vrf" in key[1]:
                        wrong.append(sample.replace("RED", "OTHER").replace("BLUE", "RED"))
                    if key[1] == "show running-config":
                        wrong += [sample.replace("ip access-group V20-IN in", ""),
                                  sample.replace("deny ip", "permit ip")]
                    if "standby" in key[1]:
                        wrong += [sample.splitlines()[0], sample.replace("local", "unknown"),
                                  sample.replace("10.10.20.1", "10.10.20.7")]
                    for value in wrong:
                        self.assertFalse(all(a.evaluate(n, {**data, key: value}).values()))

    def test_variant_and_intermediate_counts(self):
        variants = [len(g) for n in (*a.IOS, *replay.mixed.SLUG) for g in replay.groups(n)]
        self.assertEqual((variants.count(2), variants.count(3)), (198, 180))
        self.assertEqual(sum((1 << count) - 2 for count in variants), 1476)


if __name__ == "__main__":
    unittest.main()
