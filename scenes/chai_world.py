"""Original demo world: a village inside a clay cup of chai."""
import math
import bpy
from camkit.voxels import Voxels, material, hexc
from scenes import chai_take as S

TAU = math.tau


def _cup(mat):
    v = Voxels(2)
    for z in range(int(S.CUP_BOTTOM), int(S.RIM_Z) + 1):
        r = S.cup_radius(z) + (0.6 if z == S.RIM_Z else 0)
        n = int(TAU * r / 1.05)
        col = "#8f4a2c" if z % 6 == 0 else "#b5653c"
        for i in range(n):
            a = TAU * i / n
            v.add((r * math.cos(a), r * math.sin(a), z), (1.5, 1.12, 1.02), col, .1, a)
    v.build("Cup", mat)


def _table(mat):
    v = Voxels(3)
    for x in range(-90, 91, 9):
        for y in range(-70, 200, 30):
            v.add((x, y + (x % 2) * 15, S.CUP_BOTTOM - 1.5), (8.8, 29.7, 1.5), "#5b3524", .2)
    for x, y, s in ((-27, -8, .3), (27, 6, -.5), (29, 3, .4)):
        for k in range(2 if x < 0 else 1):
            v.add((x, y, S.CUP_BOTTOM + .4 + 2.2 * k + (2.2 if x == 29 else 0)),
                  (13, 8, 2), "#d99a4e", .05, s + .2 * k)
    v.build("Table", mat)


def _water(mat):
    v, r = Voxels(4), S.cup_radius(0) - .6
    for i in range(-20, 21):
        for j in range(-20, 21):
            x, y = i * .85, j * .85
            if math.hypot(x, y) < r:
                z = -.25 + .05 * math.sin(i * 1.3 + j * .7)
                v.add((x, y, z), (.86, .86, .3), "#b9763f", .13)
    v.build("Chai", mat)


def _house(v, w, x, y, side, k):
    walls = ("#e8b18a", "#7fb0a6", "#d97b6c", "#e9d3a4", "#8d9fc4")
    roofs = ("#7c3b34", "#3f5f66", "#a34a35")
    h, d = S.house_height(k), 2.1
    v.add((x, y, h / 2 - .1), (d, 2.3, h), walls[k % 5])
    for s in range(3):
        v.add((x, y, h + .12 + s * .3), (d + .5 - s * .75, 2.6, .3), roofs[k % 3])
    v.add((x - side * 1.35, y, .06), (.9, 2.3, .22), "#8a6a50")
    face = x - side * (d / 2 + .02)
    v.add((face, y + .1, .55), (.1, .5, .95), "#4b2f2a")
    for lvl in range(1, int(h)):
        for o in (-.7, .75):
            w.add((face, y + o, lvl + .45), (.08, .45, .5), "#ffc66b", .15)
            v.add((face - side * .1, y + o, lvl + .12), (.25, .6, .1), "#4f7a4b")


def _tree(v, x, y, s):
    v.add((x, y, .6 * s), (.3 * s, .3 * s, 1.4 * s), "#6b4630")
    for i in range(26):
        a, h = v.rng.uniform(0, TAU), v.rng.uniform(0, 1)
        r = .9 * s * math.sin(math.pi * (.2 + .75 * h))
        v.add((x + r * math.cos(a), y + r * math.sin(a), (1.2 + 1.3 * h) * s),
              .62 * s, "#5d8f4e", .25, a)


def _village(mat, glow):
    v, w = Voxels(5), Voxels(6)
    for h in S.houses():
        _house(v, w, *h)
    for x, y, s in ((-9.5, 5, 1.2), (-11, 7.5, 1), (-3.8, 11.3, 1), (7.5, 12, 1.2),
                    (10.5, 7.5, 1), (-9.2, 11, 1.3), (5, 13.6, .9)):
        for a in range(7):
            v.add((x + math.cos(a) * .7, y + math.sin(a) * .7, 0), (1.1, 1.1, .4), "#7a9a55")
        _tree(v, x, y, s)
    lx, ly = S.LIGHTHOUSE
    for i in range(30):
        a = i * 2.4
        r = 2.3 * math.sqrt(i / 30)
        v.add((lx + r * math.cos(a), ly + r * math.sin(a), .1), (1, 1, .7), "#8b8378", .2, a)
    for z in range(12):
        r = 1.05 - z * .035
        for i in range(12):
            a = TAU * i / 12
            v.add((lx + r * math.cos(a), ly + r * math.sin(a), .5 + z * .5), (.35, .56, .5),
                  "#c8443a" if z // 2 % 2 else "#f0e6d2", .05, a)
    v.add((lx, ly, 6.3), (2.5, 2.5, .2), "#4b3a3a")
    w.add((lx, ly, 6.8), (.9, .9, .8), "#ffd980", 0)
    for s in range(4):
        v.add((lx, ly, 7.35 + s * .22), (1.9 - s * .5, 1.9 - s * .5, .22), "#c8443a")
    v.build("Village", mat)
    w.build("Windows", glow)


def _sail_colour(a, b):
    """A sun with rays: red disc, yellow ring, teal and cream wedges."""
    r = math.hypot(a, b)
    if r < 3:
        return "#d6453d"
    if r < 5:
        return "#f2c14e"
    wedge = int((math.atan2(b, a) / TAU + 1) * 12) % 2
    return "#2d8a86" if wedge else "#f4ead5"


def _boat(mat, glow, take):
    v, g = Voxels(7), Voxels(8)
    for i in range(-4, 5):                                    # hull along +Y
        half = .62 * math.cos(i / 4.6 * math.pi / 2) + .12
        lift = .035 * i * i
        v.add((0, i * .34, .08 + lift), (half * 2, .35, .22), "#6b3f2a")
        for s in (-1, 1):
            v.add((s * half, i * .34, .3 + lift), (.14, .35, .3), "#c96a3a")
    v.add((0, .2, 1.75), (.1, .1, 3.2), "#6b4630")
    for a in range(-10, 11):                                  # patterned sail, faces X
        for b in range(-10, 11):
            v.add((.09, .2 + a * .125, 2.15 + b * .125), (.06, .126, .126),
                  _sail_colour(a, b), .05)
    # boatman
    v.add((0, -.95, .62), (.34, .22, .42), "#f4ead5")
    v.add((0, -.95, .98), .3, "#8a5638")
    v.add((0, -.95, 1.17), (.36, .36, .14), "#d6453d")
    g.add((0, 1.35, 1.0), .22, "#ffb347", 0)
    v.add((0, 1.35, .8), (.06, .06, .5), "#4b2f2a")
    body, lamp = v.build("Boat", mat), g.build("BoatLamp", glow)
    lamp.parent = body
    for f in range(1, round(take.duration * take.fps) + 1):
        t = (f - 1) / take.fps
        x, y, _ = S.boat(t)
        body.location = (x, y, .05 * math.sin(t * 2.4))
        # sail stays square to the side-on camera once the boat reaches open water
        k = max(0.0, min(1.0, (t - 8) / 1.5))
        body.rotation_euler = (0, .03 * math.sin(t * 1.9) * (1 - k),
                               math.radians(S.boat_heading(t)) * (1 - k))
        body.keyframe_insert("location", frame=f)
        body.keyframe_insert("rotation_euler", frame=f)


def _steam(mat, take):
    n, end = 14, take.duration
    for i in range(n):
        v = Voxels(20 + i)
        for _ in range(7):
            v.add(v.rng.uniform(-1.6, 1.6, 3), v.rng.uniform(.8, 1.8), "#fff4e4", .03)
        ob = v.build(f"Steam{i}", mat)
        for f in range(1, round(end * take.fps) + 2, 6):
            u = ((f - 1) / take.fps / end * 3 + i / n) % 1    # whole cycles: it loops
            ob.location = (5 * math.sin(i * 2.1 + 5 * u), 5 * math.cos(i * 1.7), 13 + 22 * u)
            ob.scale = (max(.01, math.sin(math.pi * u) * .8),) * 3
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)


DAY = dict(sun=5.0, tint="#ffe0ba", sky="#f0c6b4", amb=1.25, glow=1.5)
NIGHT = dict(sun=2.2, tint="#9db8ff", sky="#34499a", amb=1.3, glow=9.0)


def _lighting(take, glow):
    sc = bpy.context.scene
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sc.collection.objects.link(sun)
    sun.rotation_euler, sun.data.angle = (math.radians(50), 0, math.radians(38)), .05
    world = bpy.data.worlds.new("Sky")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    em = next(n for n in glow.node_tree.nodes if n.type == "BSDF_PRINCIPLED")

    def key(look, f):
        sun.data.energy, sun.data.color = look["sun"], hexc(look["tint"])
        bg.inputs[0].default_value = (*hexc(look["sky"]), 1)
        bg.inputs[1].default_value = look["amb"]
        em.inputs["Emission Strength"].default_value = look["glow"]
        for owner, path in ((sun.data, "energy"), (sun.data, "color"),
                            (bg.inputs[0], "default_value"), (bg.inputs[1], "default_value"),
                            (em.inputs["Emission Strength"], "default_value")):
            owner.keyframe_insert(path, frame=f)
    swap = take.frame("night")
    key(DAY, 1)
    key(DAY, swap - 1)
    key(NIGHT, swap)                                   # hidden: the sail fills the frame
    key(NIGHT, take.frame("dawn"))
    key(DAY, take.frame("dawn") + round(1.2 * take.fps))   # visible blend on the way out


def build(take):
    solid, glow = material("Solid"), material("Glow", emission=1.0)
    _cup(solid), _table(solid), _water(material("Tea", rough=.35))
    _village(solid, glow), _boat(solid, glow, take), _steam(solid, take)
    _lighting(take, glow)
