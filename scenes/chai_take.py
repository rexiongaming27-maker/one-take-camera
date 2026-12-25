"""The camera script of the demo. Pure Python: edit this file to re-direct it."""
import math
from camkit import Take, Pose

RIM_Z, CUP_BOTTOM = 9.0, -14.0
LIGHTHOUSE = (-6.5, 9.0)


def houses():
    """(x, y, side, style) of every house; the tests use these as obstacles."""
    out, k = [], 0
    for y in (-11.5, -9, -6.5, -4, -1.5, 1):
        for side in (-1, 1):
            out.append((canal_x(y) + side * 4.3, y, side, k))
            k += 1
        for side in (-1, 1):                     # second row, taller silhouette
            if abs(y) < 9:
                out.append((canal_x(y) + side * 8, y + 1.1, side, k + 2))
    return out


def house_height(style):
    return 2.0 + (style * 7 % 5) * .45


def cup_radius(z):
    return 14.0 + (z - CUP_BOTTOM) * 0.2


def canal_x(y):
    return 1.6 * math.sin(0.4 * y)


def boat(t):
    y = -6 + 2.0 * min(t, 5.6) - 4.0 + 0.7 * max(0.0, t - 5.6)
    return canal_x(y), y, 0.0


def boat_heading(t):
    """Degrees, same convention as camera yaw."""
    y = boat(t)[1]
    return -math.degrees(math.atan(1.6 * 0.4 * math.cos(0.4 * y)))


def above_boat(dz):
    return lambda t: (boat(t)[0], boat(t)[1], dz)


CUP = Pose(target=(0, 0, -1.5), dist=88, yaw=0, pitch=13, fov=50)


def build(fps=24):
    tk = Take(CUP, fps)
    # 1. Establish, then fall into the world inside the object.
    tk.hold(1.2, push=0.05)
    tk.dive_in(Pose(above_boat(1.3), 7.5, lambda t: 0.35 * boat_heading(t - .35),
                    20, fov=58), 1.5, arc=34)
    # 2. Follow from behind; yaw lags the boat by 0.35 s, so turns feel human.
    tk.hold(2.5, push=0.1, pitch=-5, name="follow")
    # 3. Crane up a tall thing, orbiting round to look back at where we came from.
    top = Pose((*LIGHTHOUSE, 6.4), 6.8, 158, 17, fov=58)
    tk.to(top, 1.7, "smooth", arc=24, name="crane")   # arc clears the roofs
    tk.hold(0.9, push=0.05, yaw=8)
    # 4. Fall off the top into a plan view, with roll.
    tk.whip_to(Pose(above_boat(0), 17, 125, 86, 24, 50), 0.6)
    tk.hold(1.0, push=0.08, roll=-10, name="top_down")
    # 5. Tilt back to the horizon and land in a side-on tracking shot.
    side = Pose(above_boat(1.5), 9, 90, 8, 0, 50)
    tk.to(side, 0.8, "smooth", name="tilt_to_horizon")
    tk.hold(1.2, push=0.1, name="side_track")
    # 6. Push into the sail; day becomes night while it fills the frame.
    tk.surface_swap(Pose(above_boat(2.15), 0.75, 90, 0, 0, 40),
                    side.but(dist=10.5, pitch=11), mark="night")
    tk.hold(1.2, push=0.06, yaw=-10)
    # 7. Rise, spin half a turn, leave the cup, land on frame one again.
    tk.to(Pose((0, 0, 0), 34, 180, 84, 150, 50), 1.1, "smooth", arc=38, name="spin_up")
    tk.marks["dawn"] = tk.t
    tk.to(CUP.but(yaw=360, roll=360), 1.5, "smooth", name="loop_close")
    return tk
