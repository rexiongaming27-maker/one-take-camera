"""One continuous camera take, described as poses. Pure Python, no Blender needed.

A pose is an orbit around a target:
    target  (x, y, z)  what the camera looks at
    dist    distance from the target
    yaw     degrees; 0 looks along +Y, positive turns left
    pitch   degrees; 0 is eye level, 90 is straight down, negative looks up
    roll    degrees around the lens axis
    fov     vertical field of view in degrees

Any channel may be a function of time in seconds, so tracking a moving
subject is just `target=boat_position`.
"""
import math
from dataclasses import dataclass, replace
from . import easing

CHANNELS = ("dist", "yaw", "pitch", "roll", "fov")


def _at(v, t):
    return v(t) if callable(v) else v


@dataclass(frozen=True)
class Pose:
    target: object = (0.0, 0.0, 0.0)
    dist: object = 10.0
    yaw: object = 0.0
    pitch: object = 15.0
    roll: object = 0.0
    fov: object = 50.0

    def at(self, t):
        return Pose(tuple(map(float, _at(self.target, t))),
                    *(float(_at(getattr(self, c), t)) for c in CHANNELS))

    def but(self, **kw):
        """Same pose with some channels changed."""
        return replace(self, **kw)


def pose_from_axes(target, dist, right, up, forward, fov=50.0):
    """Inverse of `basis`: read a pose off any camera's axes (unit vectors)."""
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, -forward[2]))))
    if math.hypot(forward[0], forward[1]) > 1e-4:
        yaw = math.degrees(math.atan2(-forward[0], forward[1]))
    else:                       # straight up/down: put the whole spin into yaw
        yaw = math.degrees(math.atan2(right[1], right[0]))
    _, r0, u0, _ = basis(Pose(yaw=yaw, pitch=pitch))
    roll = math.degrees(math.atan2(sum(a * b for a, b in zip(right, u0)),
                                   sum(a * b for a, b in zip(right, r0))))
    return Pose(tuple(target), dist, yaw, pitch, roll, fov)


def nearest_turn(angle, reference):
    """Same direction as `angle`, written so the move from `reference` is short."""
    return angle + 360 * round((reference - angle) / 360)


def basis(p):
    """(position, right, up, forward) of a resolved pose. Safe at pitch 90."""
    y, q, r = (math.radians(a) for a in (p.yaw, p.pitch, p.roll))
    f = (-math.sin(y) * math.cos(q), math.cos(y) * math.cos(q), -math.sin(q))
    r0 = (math.cos(y), math.sin(y), 0.0)
    u0 = (r0[1] * f[2] - r0[2] * f[1], r0[2] * f[0] - r0[0] * f[2],
          r0[0] * f[1] - r0[1] * f[0])
    c, s = math.cos(r), math.sin(r)
    right = tuple(c * a + s * b for a, b in zip(r0, u0))
    up = tuple(c * b - s * a for a, b in zip(r0, u0))
    pos = tuple(t - p.dist * d for t, d in zip(p.target, f))
    return pos, right, up, f


class Take:
    """Chain moves; each one starts exactly where the previous one ended."""

    def __init__(self, start, fps=24):
        self.fps, self.pose, self.t = fps, start, 0.0
        self.segments, self.marks = [], {}

    # ---- the two primitives -------------------------------------------
    def to(self, pose, dur, ease="smooth", arc=0.0, fov_kick=0.0, name="move",
           anchor=False):
        """Move to `pose`. arc adds pitch mid-move (goes over obstacles);
        fov_kick widens the lens mid-move (sells speed); anchor slides the
        view aside only as fast as it opens, so that a pull-out to a new
        target keeps the old one in the picture."""
        if dur <= 0:
            raise ValueError("duration must be positive")
        self.segments.append((self.t, self.t + dur, self.pose, pose,
                              easing.get(ease), arc, fov_kick, name, anchor))
        self.t += dur
        self.pose = pose
        return self

    def hold(self, dur, push=0.06, yaw=0.0, pitch=0.0, roll=0.0, name="hold"):
        """A hold that is never dead: creeps in by `push` (0.06 = 6%)."""
        a, t0, t1 = self.pose, self.t, self.t + dur

        def drift(channel, amount):
            base = getattr(a, channel)
            if not amount:
                return base
            return lambda t: _at(base, t) + amount
        b = a.but(dist=lambda t: _at(a.dist, t) * (1 - push),
                  yaw=drift("yaw", yaw), pitch=drift("pitch", pitch),
                  roll=drift("roll", roll))
        return self.to(b, dur, "linear", name=name)

    # ---- named moves ----------------------------------------------------
    def dive_in(self, pose, dur=1.3, arc=30, fov_kick=14):
        return self.to(pose, dur, "dive", arc, fov_kick, "dive_in")

    def whip_to(self, pose, dur=0.5, fov_kick=10):
        return self.to(pose, dur, "whip", 0, fov_kick, "whip")

    def crane(self, pose, dur=1.6):
        return self.to(pose, dur, "smooth", name="crane")

    def glide(self, pose, dur=2.0, arc=0.0, anchor=False):
        return self.to(pose, dur, "glide", arc, 0, "glide", anchor)

    def surface_swap(self, surface, reveal, mark="swap", into=0.5, out=0.65):
        """Push until a surface fills the frame, swap the world, pull out."""
        self.to(surface, into, "slam", name="push_into_surface")
        self.to(surface, 2 / self.fps, "linear", name="covered")
        self.marks[mark] = self.t - 1 / self.fps
        return self.to(reveal, out, "snap", name="reveal")

    # ---- evaluation -------------------------------------------------------
    @property
    def duration(self):
        return self.t

    def raw(self, t):
        if not self.segments:
            raise ValueError("this take has no moves yet; add hold(), to(), ...")
        t = min(max(t, 0.0), self.t)
        t0, t1, a, b, ease, arc, kick, _, anchor = next(
            (s for s in self.segments if t < s[1]), self.segments[-1])
        x = (t - t0) / (t1 - t0)
        k, m = ease(x), easing.bump(x)
        p, q = a.at(t), b.at(t)
        if p.dist <= 0 or q.dist <= 0:
            raise ValueError(f"pose distance must be above 0 (at {t:.2f}s)")
        mix = lambda u, v: u + (v - u) * k
        # geometric, so the subject grows at an even perceived rate
        dist = math.exp(mix(math.log(p.dist), math.log(q.dist)))
        gap, side = q.dist - p.dist, k
        if anchor and abs(gap) > 1e-6 * p.dist:
            side = (dist - p.dist) / gap
        return Pose(
            tuple(u + (v - u) * side for u, v in zip(p.target, q.target)),
            dist,
            mix(p.yaw, q.yaw), mix(p.pitch, q.pitch) + arc * m,
            mix(p.roll, q.roll), mix(p.fov, q.fov) + kick * m)

    def sample(self, smooth=0.05, shake=0.0, loop=False):
        """One pose per frame. `smooth` (seconds) rounds the joints between
        moves; `shake` adds tiny deterministic handheld drift in degrees;
        `loop` makes that drift end where it began, for looping videos."""
        n = round(self.t * self.fps)
        if not n:
            raise ValueError("this take has no moves yet; add hold(), to(), ...")

        def rate(w):            # whole number of cycles over the take
            turn = math.tau * self.fps / n
            return max(1, round(w / turn)) * turn if loop else w
        drift = [(rate(a), rate(b))
                 for a, b in ((1.9, 3.7), (2.3, 4.1), (1.3, 2.9))]
        sub = [i * smooth for i in (-2, -1.5, -1, -.5, 0, .5, 1, 1.5, 2)]
        w = [math.exp(-.5 * (s / smooth) ** 2) if smooth else 1. for s in sub]
        out = []
        for i in range(n):
            t = i / self.fps
            # shrink the window near a swap: smoothing must not uncover it
            near = min((abs(t - m) for m in self.marks.values()), default=9)
            k = min(1.0, near / (4 * smooth)) if smooth else 0
            ps = [self.raw(t + s * k) for s in sub]
            avg = lambda g: sum(a * g(p) for a, p in zip(w, ps)) / sum(w)
            sh = [shake * (math.sin(t * a) + .6 * math.sin(t * b + 1))
                  for a, b in drift]
            out.append(Pose(
                tuple(avg(lambda p, j=j: p.target[j]) for j in range(3)),
                math.exp(avg(lambda p: math.log(p.dist))),
                avg(lambda p: p.yaw) + sh[0], avg(lambda p: p.pitch) + sh[1],
                avg(lambda p: p.roll) + sh[2], avg(lambda p: p.fov)))
        return out

    def frame(self, mark):
        """1-based Blender frame of a named mark."""
        if mark not in self.marks:
            raise ValueError(f"no mark {mark!r}; this take has: "
                             + (", ".join(self.marks) or "none"))
        return round(self.marks[mark] * self.fps) + 1

    def table(self):
        return "\n".join(f"{s[0]:6.2f}s  {s[1]-s[0]:5.2f}s  {s[7]}"
                         for s in self.segments)
