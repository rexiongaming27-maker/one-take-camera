"""Easing curves: f(0)=0, f(1)=1. Pure Python."""
import math


def linear(x):
    return x


def smooth(x):
    """Gentle in/out. Cranes, orbits, slow reveals."""
    return x * x * x * (x * (6 * x - 15) + 10)


def glide(x):
    """Like smooth, but with a lower top speed. Long, calm dolly moves."""
    return x * x * (3 - 2 * x)


def whip(x):
    """Almost still, violent middle, almost still. Whip moves and hidden swaps."""
    return 8 * x ** 4 if x < 0.5 else 1 - 8 * (1 - x) ** 4


def dive(x):
    """Builds speed late, then lands softly. Falling into a world."""
    return smooth(x ** 1.35)


def snap(x):
    """Explodes out, long settle. Pull-outs right after a swap."""
    return 1 - (1 - x) ** 4


def slam(x):
    """Accelerates and does NOT settle. Pushes into a surface that hides a swap."""
    return x ** 3


EASES = {f.__name__: f for f in (linear, smooth, glide, whip, dive, snap, slam)}


def get(e):
    if callable(e):
        return e
    if e not in EASES:
        raise ValueError(f"unknown ease {e!r}; use one of {', '.join(EASES)}")
    return EASES[e]


def bump(x):
    """0 -> 1 -> 0, used for arcs and field-of-view kicks."""
    return math.sin(math.pi * x) ** 2
