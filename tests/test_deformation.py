import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_deformation import DEMO, measure, scan


class Strain(unittest.TestCase):
    def test_rigid(self):
        a = [0, 0, 1, 0, 0, 1]
        b = [8, 3, 8, 4, 7, 3]
        low, high, drift = measure([(0, 0, a), (1, .2, b), (2, .4, a)])
        self.assertEqual((low[0], high[0], drift), (1, 1, 0))

    def test_invalid(self):
        a = [0, 0, 1, 0, 0, 1]
        for b in ([0] * 6, [0, 0, -1, 0, 0, 1], a[:-1] + [float("nan")]):
            with self.assertRaises(ValueError):
                measure([(0, 0, a), (1, 1, b)])
        with self.assertRaises(ValueError):
            measure([(0, 0, a), (1, 0, a)])

    def test_example(self):
        data = dict(scan(DEMO))
        self.assertEqual(len(data), 16)
        for clip in ("combat", "combat_rage"):
            for part in ("thimble", "forearm", "hairline", "pleat"):
                old, new = [data[v, clip, part] for v in ("40", "41")]
                self.assertLess(max(1-new[0][0], new[1][0]-1),
                                max(1-old[0][0], old[1][0]-1))
                self.assertLess(new[2], .0001)


if __name__ == "__main__":
    unittest.main()
