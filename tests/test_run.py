"""Run the sample that matches this OS. The other sample is for the other OS."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = json.loads((ROOT / "commands.example.json").read_text(encoding="utf-8"))
_tmpdir = tempfile.mkdtemp(prefix="command-pit-test-")
_commands = Path(_tmpdir) / "commands.json"
_commands.write_text(json.dumps(EXAMPLE), encoding="utf-8")
os.environ["VESPER_COMMANDS_PATH"] = str(_commands)

sys.path.insert(0, str(ROOT))

from server import RunRequest, run_command, run_env


class RunTests(unittest.TestCase):
    def test_path_keeps_the_platform_separator(self) -> None:
        home_bin = str(Path.home() / "bin")
        with mock.patch.dict(os.environ, {"PATH": f"one{os.pathsep}two"}):
            env = run_env()
        parts = env["PATH"].split(os.pathsep)
        self.assertEqual(parts, [home_bin, "one", "two"])

    def test_sample_echo_for_this_os(self) -> None:
        command_id = "example-echo-windows" if sys.platform == "win32" else "example-echo"
        result = run_command(RunRequest(command_id=command_id))
        self.assertTrue(result.ok, result.error)
        self.assertIn("hello from Nasty Command Pit", result.stdout)


if __name__ == "__main__":
    unittest.main()
