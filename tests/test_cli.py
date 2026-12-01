import subprocess
import sys
import unittest
from test_graph import ROOT


class CliTests(unittest.TestCase):
    def test_bad_arguments(self):
        for args in (["--package", "bad"], ["--version", "1/2"],
                     ["--repo", "local"], ["--test-repo", "yes"],
                     ["--output", "file.png"], ["--ascii", "yes"],
                     ["--depth", "-1"], ["--filter", ""]):
            with self.subTest(args=args):
                cmd = [sys.executable, str(ROOT / "src/main.py"),
                       "--package", "g:a", "--version", "1", *args]
                result = subprocess.run(cmd, capture_output=True)
                self.assertEqual(result.returncode, 2)

