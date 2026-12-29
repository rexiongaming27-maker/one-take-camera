"""Bake a Take onto a Blender camera."""
import math
import bpy
from mathutils import Matrix
from .take import basis


def bake(take, camera=None, smooth=0.05, shake=0.0, portrait=True,
         loop=False, start=1):
    """Keyframe every frame from `start`. Creates a camera if none is given;
    a given camera loses its old animation, so baking again is safe."""
    poses, last = take.sample(smooth, shake, loop), None
    scene = bpy.context.scene
    if camera is None:
        camera = bpy.data.objects.new("OneTake", bpy.data.cameras.new("OneTake"))
        scene.collection.objects.link(camera)
    camera.animation_data_clear()
    data = camera.data
    data.animation_data_clear()
    data.sensor_fit = "VERTICAL"
    data.clip_start, data.clip_end = 0.05, 2000
    camera.rotation_mode = "QUATERNION"
    scene.camera, scene.render.fps = camera, round(take.fps)
    if portrait:
        scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
    scene.frame_start, scene.frame_end = start, start + len(poses) - 1
    for i, p in enumerate(poses, start):
        pos, r, u, f = basis(p)
        q = Matrix([(r[k], u[k], -f[k]) for k in range(3)]).to_quaternion()
        if last and last.dot(q) < 0:
            q.negate()          # avoid the long way round between keys
        last = q.copy()
        camera.location, camera.rotation_quaternion = pos, q
        data.lens = data.sensor_height / (2 * math.tan(math.radians(p.fov) / 2))
        camera.keyframe_insert("location", frame=i)
        camera.keyframe_insert("rotation_quaternion", frame=i)
        data.keyframe_insert("lens", frame=i)
    return camera


def motion_blur(shutter=0.6):
    r = bpy.context.scene.render
    r.use_motion_blur, r.motion_blur_shutter = True, shutter
