"""Checks that need Blender. Uses the built add-on zip exactly as a user would get it.

    python build_addon.py
    blender -b --factory-startup --python-exit-code 1 -P tests/blender_check.py
"""
import glob
import importlib
import math
import os
import sys
import tempfile
import zipfile

import bpy
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
zips = sorted(glob.glob(os.path.join(ROOT, "dist", "one_take_camera-*.zip")))
assert zips, "run build_addon.py first"
home = tempfile.mkdtemp()
with zipfile.ZipFile(zips[-1]) as z:
    z.extractall(os.path.join(home, "one_take_camera"))
sys.path.insert(0, home)
addon = importlib.import_module("one_take_camera")
addon.register()

scene, op = bpy.context.scene, bpy.ops.one_take
s = scene.one_take
cube = bpy.data.objects["Cube"]
bpy.context.view_layer.objects.active = cube


def camera_at(frame):
    scene.frame_set(frame)
    m = s.camera.matrix_world
    return m.translation.copy(), -m.to_3x3().col[2].normalized()


def off_centre(frame, point):
    """Degrees between the lens axis and a point."""
    where, forward = camera_at(frame)
    return math.degrees(forward.angle(point - where))


# every preset bakes, and keeps the object in the middle of the frame
for name in ("reveal", "orbit", "rise"):
    cube.location = (3, -2, 1)
    bpy.context.view_layer.update()
    assert op.preset(name=name) == {"FINISHED"}
    assert op.bake() == {"FINISHED"}, name
    for f in range(scene.frame_start, scene.frame_end + 1, 5):
        assert off_centre(f, cube.matrix_world.translation) < .1, (name, f)

# baking twice reuses the camera and leaves no stale keys behind
op.preset(name="orbit")
op.bake()
cams, long_end = len(bpy.data.cameras), scene.frame_end
start, end = camera_at(1), camera_at(long_end)
assert (start[0] - end[0]).length < .05, "orbit does not close"
op.preset(name="rise")
op.bake()
assert len(bpy.data.cameras) == cams
assert s.camera.animation_data.action.frame_range[1] == scene.frame_end

# follow a moving object, at 29.97 fps, starting on frame 101
scene.render.fps, scene.render.fps_base, scene.frame_start = 30, 1.001, 101
for f, x in ((101, 0), (400, 30)):
    cube.location = (x, 0, 0)
    cube.keyframe_insert("location", frame=f)
s.moves.clear()
for kind, seconds, yaw in (("smooth", 1, 0), ("hold", 1, 0), ("whip", .5, 90), ("hold", 1, 0)):
    m = s.moves.add()
    m.kind, m.seconds, m.yaw, m.follow, m.dist = kind, seconds, yaw, cube, 12
s.loop = True
assert op.bake() == {"FINISHED"}
assert scene.frame_start == 101 and scene.render.fps == 30
assert abs(scene.render.fps_base - 1.001) < 1e-6
for f in range(101, scene.frame_end + 1, 4):
    scene.frame_set(f)
    assert off_centre(f, cube.matrix_world.translation.copy()) < 1.5, f

# glide out to a second subject with "keep last subject in view"
first = Vector((0, 0, 0))
drift = {}
for keep in (False, True):
    s.moves.clear()
    s.loop = False
    for kind, x, dist in (("smooth", 0, 2), ("glide", 5, 20)):
        m = s.moves.add()
        m.kind, m.seconds, m.target, m.dist, m.pitch, m.anchor = kind, 2, (x, 0, 0), dist, 0, keep
    assert op.bake() == {"FINISHED"}
    drift[keep] = max(off_centre(f, first)
                      for f in range(scene.frame_start, scene.frame_end + 1))
assert drift[True] < 14.2 < 17 < drift[False], drift      # 14.04 = where it ends up

# a view turned into a pose gives back the same camera
region = type("Region", (), {})()
view = s.camera.matrix_world.normalized()
region.view_distance = 5.0
region.view_location = view.translation - 5 * view.to_3x3().col[2]
region.view_matrix = view.inverted()
pose = addon.view_pose(region, 50)
where, right, up, forward = addon.camkit.basis(pose.at(0))
assert (Vector(where) - view.translation).length < 1e-3
assert (Vector(up) - view.to_3x3().col[1]).length < 1e-3

# mistakes are reported, not crashed on
s.moves.clear()
try:
    op.bake()
    raise SystemExit("an empty list must not bake")
except RuntimeError as e:
    assert "at least two" in str(e)

addon.unregister()
print("BLENDER CHECK OK", bpy.app.version_string)
