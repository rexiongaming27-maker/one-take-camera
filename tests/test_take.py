import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from camkit import Take, Pose, basis, nearest_turn, pose_from_axes  # noqa: E402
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

    def test_pose_survives_a_round_trip_through_camera_axes(self):
        for yaw, pitch, roll in ((0, 0, 0), (130, 35, 20), (-75, -40, -160), (20, 90, 0)):
            p = Pose((1, 2, 3), 7, yaw, pitch, roll).at(0)
            _, r, u, f = basis(p)
            back = basis(pose_from_axes(p.target, p.dist, r, u, f).at(0))
            for a, b in zip(basis(p), back):
                self.assertLess(math.dist(a, b), 1e-6, (yaw, pitch, roll))

    def test_nearest_turn_takes_the_short_way(self):
        self.assertAlmostEqual(nearest_turn(-170, 175), 190)
        self.assertAlmostEqual(nearest_turn(10, 725), 730)

    def test_looped_shake_has_no_jump_at_the_seam(self):
        still = Take(Pose()).to(Pose(), 5, "linear")
        for loop, joined in ((True, True), (False, False)):
            ps = still.sample(shake=1, loop=loop)
            step = max(abs(a.yaw - b.yaw) for a, b in zip(ps, ps[1:]))
            seam = abs(ps[-1].yaw - ps[0].yaw)
            self.assertEqual(seam <= step * 1.01, joined)

    def test_glide_is_calmer_than_smooth(self):
        top = {e: max(EASES[e]((i + 1) / 200) - EASES[e](i / 200) for i in range(200))
               for e in ("glide", "smooth")}
        self.assertLess(top["glide"], top["smooth"] * .85)

    def test_anchor_keeps_the_old_subject_in_the_picture(self):
        """Pull out from one thing to another beside it: how far does the first
        one drift from the middle, compared with where it ends up?"""
        def worst(anchor):
            tk = Take(Pose((0, 0, 0), 2)).glide(Pose((5, 0, 0), 20), 2, anchor=anchor)
            ps = [tk.raw(i / 50) for i in range(101)]
            return max(p.target[0] / p.dist for p in ps) / (5 / 20)
        self.assertLessEqual(worst(True), 1.0001)
        self.assertGreater(worst(False), 1.2)

    def test_anchor_changes_neither_end_nor_a_move_at_one_distance(self):
        a, b = Pose((0, 0, 0), 4), Pose((3, 1, 0), 9)
        tk = Take(a).glide(b, 1, anchor=True)
        self.assertEqual(tk.raw(0).target, a.target)
        for u, v in zip(tk.raw(1).target, b.target):
            self.assertAlmostEqual(u, v)
        level = [Take(a).glide(b.but(dist=4), 1, anchor=x).raw(.3) for x in (True, False)]
        self.assertEqual(*level)

    def test_mistakes_get_a_readable_error(self):
        for wrong in (lambda: Take(Pose()).sample(),
                      lambda: Take(Pose()).raw(0),
                      lambda: Take(Pose(dist=0)).hold(1).sample(),
                      lambda: Take(Pose()).to(Pose(), 1, "bouncy"),
                      lambda: Take(Pose()).to(Pose(), 0),
                      lambda: Take(Pose()).hold(1).frame("night")):
            with self.assertRaises(ValueError):
                wrong()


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
        for fps in (24, 25, 30, 60):
            take = S.build(fps)
            path, f = take.sample(), take.frame("night")
            for i in (f - 1, f):
                self.assertLess(path[i - 1].dist, .95, f"{fps} fps, frame {i}")


if __name__ == "__main__":
    unittest.main()
