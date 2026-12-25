import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from camkit import Take, Pose, basis  # noqa: E402
from camkit.easing import EASES  # noqa: E402
from scenes import chai_take as S  # noqa: E402


class Core(unittest.TestCase):
    def test_easings_hit_both_ends(self):
        for n, f in EASES.items():
            self.assertAlmostEqual(f(0), 0, msg=n)
            self.assertAlmostEqual(f(1), 1, msg=n)

    def test_basis_is_orthonormal_even_straight_down(self):
        for pitch in (-90, 0, 45, 90):
            _, r, u, f = basis(Pose(pitch=pitch, yaw=33, roll=20).at(0))
            for a, b in ((r, u), (u, f), (r, f)):
                self.assertAlmostEqual(sum(x * y for x, y in zip(a, b)), 0)
            self.assertAlmostEqual(sum(x * x for x in u), 1)

    def test_moving_target_stays_centred_in_hold(self):
        tk = Take(Pose(target=lambda t: (t, 0, 0))).hold(2)
        self.assertAlmostEqual(tk.raw(1.5).target[0], 1.5)

    def test_moves_join_without_a_jump(self):
        tk = Take(Pose()).hold(1).whip_to(Pose(yaw=90), .5).hold(1)
        for s in tk.segments[1:]:
            a, b = tk.raw(s[0] - 1e-6), tk.raw(s[0] + 1e-6)
            self.assertAlmostEqual(a.yaw, b.yaw, places=2)
            self.assertAlmostEqual(a.dist, b.dist, places=2)


class Demo(unittest.TestCase):
    def setUp(self):
        self.take = S.build()
        self.path = self.take.sample()

    def test_loop_returns_to_first_frame(self):
        a, b = basis(self.path[0]), basis(self.take.raw(self.take.duration))
        for u, v in zip(a[:3], b[:3]):
            self.assertLess(math.dist(u, v), .6)

    def test_camera_never_crosses_the_cup_wall(self):
        for i, p in enumerate(self.path, 1):
            x, y, z = basis(p)[0]
            if S.CUP_BOTTOM < z < S.RIM_Z + 1:
                gap = abs(math.hypot(x, y) - S.cup_radius(z))
                self.assertGreater(gap, 1.0, f"frame {i}")
            if math.hypot(x, y) < 18:
                self.assertGreater(z, .4, f"frame {i} is under the chai")

    def test_camera_never_enters_a_house(self):
        for i, p in enumerate(self.path, 1):
            x, y, z = basis(p)[0]
            for hx, hy, _, style in S.houses():
                inside = (abs(x - hx) < 1.5 and abs(y - hy) < 1.5
                          and z < S.house_height(style) + 1.1)
                self.assertFalse(inside, f"frame {i}")

    def test_swap_happens_while_covered(self):
        for f in (self.take.frame("night") - 1, self.take.frame("night")):
            self.assertLess(self.path[f - 1].dist, .95)


if __name__ == "__main__":
    unittest.main()
