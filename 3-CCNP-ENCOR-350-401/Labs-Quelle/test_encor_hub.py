"""Integration of local case results without changing CML files."""
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import encor_hub as hub


class ProfileCases(unittest.TestCase):
    def test_local_case_sessions(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(
            hub, "JOURNAL", Path(tmp) / "log"
        ), patch.dict(os.environ, ENCOR_PROFILE="1"), patch(
            "random.SystemRandom.shuffle", return_value=None
        ), redirect_stdout(io.StringIO()):
            for n in range(40, 44):
                inputs = []
                for case in range(4, 0, -1):
                    inputs += list("12345") + [str(case)] * 3 + ["4", "y"]
                with patch("builtins.input", side_effect=inputs):
                    self.assertEqual(hub.case_session(n), 0)
            events = [json.loads(line) for line in hub.JOURNAL.read_text().splitlines()]
            self.assertEqual(len(events), 16)
            self.assertTrue(all(e[2] for e in events))
            self.assertEqual({e[1] for e in events}, set(range(40, 44)))

    def test_opt_in(self):
        with patch.dict(os.environ, ENCOR_PROFILE="0"), patch.object(hub, "JOURNAL") as journal:
            hub.record(40, False, "Test")
            journal.open.assert_not_called()
