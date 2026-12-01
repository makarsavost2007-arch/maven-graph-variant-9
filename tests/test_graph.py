import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from graph import bfs, fixture, transpose


class GraphTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture(ROOT / "examples/repo.json", "1")

    def test_depth(self):
        self.assertEqual(bfs("A", self.data.get, 0, None), {"A": []})

    def test_cycle(self):
        graph = bfs("A", self.data.get, 10, None)
        self.assertEqual(graph["D"], ["A"])
        self.assertEqual(len(graph), 4)

    def test_filter(self):
        self.assertNotIn("B", bfs("A", self.data.get, 10, "B"))

    def test_reverse(self):
        rev = transpose(self.data)
        self.assertEqual(bfs("B", rev.get, 1, None)["B"], ["A", "E"])

