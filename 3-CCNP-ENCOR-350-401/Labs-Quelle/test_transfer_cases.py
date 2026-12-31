"""Regression tests for the timed transfer console and its nine briefings."""
import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import transfer_cases as transfer


class Transfer(unittest.TestCase):
    def execute(self, n, values, increments=(), reverse=False):
        now = [1000.0]
        stream = io.StringIO()
        inputs, delays = iter(values), iter(increments)

        def answer(prompt):
            self.assertIn("Restzeit", prompt)
            self.assertNotIn("Auswertung ·", stream.getvalue())
            self.assertNotIn("Grund ·", stream.getvalue())
            now[0] += next(delays, 0)
            value = next(inputs)
            if isinstance(value, BaseException):
                raise value
            return value

        with redirect_stdout(stream), patch("builtins.input", answer), \
                patch.object(transfer.time, "monotonic", lambda: now[0]), \
                patch.object(transfer.random.SystemRandom, "shuffle",
                             side_effect=lambda values: values.reverse() if reverse else None):
            code = transfer.run(n)
        return code, stream.getvalue()

    def test_all_cases_and_shuffled_positions(self):
        self.assertEqual(set(transfer.CASES), {20, 21, 22, *range(38, 44)})
        for n, case in transfer.CASES.items():
            with self.subTest(lab=n):
                self.assertEqual(len(case["questions"]), 4)
                self.assertLessEqual(max(map(len, case["brief"].splitlines())), 78)
                for prompt, good, a, b, reason in case["questions"]:
                    self.assertTrue(prompt and reason)
                    self.assertEqual(len({good, a, b}), 3)
                code, text = self.execute(n, ["3"] * 4, reverse=True)
                self.assertEqual(code, 0)
                self.assertIn("Auswertung · 4/4", text)
                self.assertEqual(text.count("Grund · "), 4)
                self.assertEqual(self.execute(n, ["1"] * 4)[0], 0)

    def test_wrong_and_invalid_answers(self):
        code, text = self.execute(20, ["", "11", " 1 ", "2", "1", "1"])
        self.assertEqual(code, 1)
        self.assertIn("Auswertung · 3/4", text)
        self.assertEqual(text.count("Bitte 1, 2 oder 3"), 2)
        self.assertEqual(text.count("Deine Wahl ·"), 1)

    def test_boundary_and_late_answer(self):
        self.assertEqual(self.execute(21, ["1"] * 4, [0, 0, 0, 720])[0], 0)
        code, text = self.execute(21, ["1"] * 4, [0, 0, 0, 720.01])
        self.assertEqual(code, 1)
        self.assertIn("Zeit abgelaufen", text)
        self.assertIn("Auswertung · 3/4", text)
        code, text = self.execute(22, ["abc", "1"], [719, 2])
        self.assertEqual(code, 1)
        self.assertIn("Auswertung · 0/4", text)

    def test_no_result_on_cancel(self):
        for stop in [" X ", KeyboardInterrupt(), EOFError()]:
            code, text = self.execute(39, ["1", stop])
            self.assertEqual(code, 2)
            self.assertNotIn("Grund · ", text)
        self.assertEqual(self.execute(19, [])[0], 1)
