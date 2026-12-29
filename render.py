"""Build the demo and save a .blend, stills, or a video.

    python render.py --blend chai.blend
    python render.py --frames 1,60,200 --out out/
    python render.py --video chai.mp4 --height 960 --samples 24
Inside a Blender install:  blender -b -P render.py -- --blend chai.blend
"""
import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import bpy  # noqa: E402
from camkit.blender import bake, motion_blur  # noqa: E402
from scenes import chai_take, chai_world  # noqa: E402


def use_gpu(scene):
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind
        except TypeError:                          # not in this Blender build
            continue
        prefs.get_devices()
        found = [d for d in prefs.devices if d.type == kind]
        if found:
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = "GPU"
            scene.cycles.denoising_use_gpu = True  # on the CPU this was 3/4 of a frame
            print("rendering on", ", ".join(d.name for d in found))
            return
    print("no supported graphics card found, rendering on the CPU")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--blend"), ap.add_argument("--video")
    ap.add_argument("--frames"), ap.add_argument("--out", default="out")
    ap.add_argument("--height", type=int, default=640)
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--gpu", action="store_true", help="render on the graphics card")
    a = ap.parse_args(argv)
    if a.video and not shutil.which("ffmpeg"):
        ap.error("--video needs ffmpeg on your PATH")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    take = chai_take.build(a.fps)
    chai_world.build(take)
    bake(take, shake=0.12, loop=True)
    motion_blur()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising = a.samples, True
    sc.cycles.max_bounces = 4
    if a.gpu:
        use_gpu(sc)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.view_settings.exposure = 0.45
    sc.render.resolution_y = a.height // 2 * 2
    sc.render.resolution_x = round(a.height * 9 / 16) // 2 * 2
    sc.render.use_persistent_data = True
    print(take.table(), f"\ntotal {take.duration:.2f}s, {sc.frame_end} frames")

    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    if not (a.frames or a.video):
        return
    os.makedirs(a.out, exist_ok=True)
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 95
    todo = ([int(x) for x in a.frames.split(",")] if a.frames
            else range(1, sc.frame_end + 1))
    for f in todo:
        path = os.path.abspath(os.path.join(a.out, f"{f:04d}.jpg"))
        if a.video and os.path.exists(path):
            continue                               # an interrupted render resumes
        sc.frame_set(f)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    if a.video:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps),
                        "-i", os.path.join(a.out, "%04d.jpg"), "-c:v", "libx264",
                        "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                        a.video], check=True)


if __name__ == "__main__":
    main()
