"""Paste into Blender's Text Editor, set REPO, press Run.
Select the object you want to film first. Works on any existing scene."""
import sys
import bpy

REPO = "/path/to/one-take-camera"
sys.path.insert(0, REPO)
from camkit import Take, Pose            # noqa: E402
from camkit.blender import bake, motion_blur  # noqa: E402

ob = bpy.context.object
c = tuple(ob.matrix_world.translation)
size = max(ob.dimensions) or 2.0

take = Take(Pose(c, dist=size * 5, pitch=12))
take.hold(1.5)
take.dive_in(Pose(c, size * 1.8, yaw=25, pitch=15), 1.2, arc=25)
take.hold(1.5, yaw=6)
take.whip_to(Pose(c, size * 3, yaw=120, pitch=85, roll=20), 0.5)
take.hold(1.2, roll=-8)
take.crane(Pose(c, size * 5, yaw=360, pitch=12, roll=0), 1.8)

bake(take, shake=0.1)
motion_blur()
print(take.table())
