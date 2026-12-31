"""Regression tests for timed, multi-objective incident selection and live probes."""
from itertools import combinations
from unittest import TestCase
from unittest.mock import Mock, patch

import challenge
import pruefe_lab as grader
from test_traffic_checks import outputs


class ExpertTest(TestCase):
    def test_pool(self):
        tests = 0
        for lab in grader.load_labs([], alt=True):
            if lab["num"] not in challenge.CASES:
                continue
            with self.subTest(lab=lab["num"]):
                tests += 1
                faults = lab["faults"]
                codes = challenge.CASES[lab["num"]][0].split()
                if len(codes) == 1:
                    codes *= len(faults)

                def quality(group):
                    return len(group), len({codes[i-1] for i in group})

                valid = [g for n in (2, 3) for g in combinations(range(1, len(faults)+1), n)
                         if not any(j in faults[i-1].get("nicht_mit", []) for i in g for j in g)]
                selected = challenge.draw(lab)
                self.assertIn(selected, valid)
                self.assertEqual(quality(selected), max(map(quality, valid)))
                with patch.object(grader, "ticket_konfigurieren"), patch.object(grader.time, "sleep"):
                    result = grader.zufall_ziehen(lab, Mock(), len(selected), 42, {}, log=lambda *_: None,
                                                 selection=selected)
                    self.assertEqual(result, list(selected))
                    with self.assertRaises(ValueError):
                        grader.zufall_ziehen(lab, Mock(), 2, 42, {}, selection=[1, 1])
        self.assertEqual(tests, 34)

    def verify(self, n, data):
        # The automatic run acquires a new baseline even between two probes.
        if len(challenge.traffic.PLANS[n][2]) > 1 and len(data) == 3*len(challenge.traffic.PLANS[n][1])+2:
            k = len(challenge.traffic.PLANS[n][1])
            data = data[:2*k+1]+data[k+1:]
        queue = iter(data)
        dev = Mock()
        dev.run.side_effect = lambda host, cmd: "" if "repeat 2 timeout" in cmd else next(queue)
        with patch.object(challenge.random, "randint", side_effect=lambda a, b: 5 if a == 3 else 100), \
                patch.object(challenge.time, "sleep"):
            return challenge.verify_traffic(n, dev)

    def test_freshness(self):
        for n in (10, 14, 17, 18, 29):
            with self.subTest(lab=n):
                data = outputs(n)
                self.assertTrue(self.verify(n, data))
                length = len(challenge.traffic.PLANS[n][1])
                self.assertFalse(self.verify(n, data[:length+1] + data[:length]*5))
                with self.assertRaises(ValueError):
                    self.verify(n, ["--More--"] + data[1:])
        with self.assertRaises(ValueError):
            self.verify(14, [outputs(14)[0], "No response", outputs(14)[2]])
        self.assertFalse(self.verify(29, outputs(29)[:-1] + [outputs(29)[4].replace("50 packets", "55 packets")]))
        with self.assertRaises(ValueError):
            self.verify(14, outputs(14)[:2]+[outputs(14)[2].replace("31", "20")])
