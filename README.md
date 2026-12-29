# One Take Camera

Make a Blender camera fly through your scene in **one continuous take**: dive in, hold, whip to a new angle, rise, and land back on the first frame. Use the sidebar add-on, or describe the take in a few lines of Python.

![Demo: a village inside a cup of chai, filmed in one take](docs/demo.gif)

[Watch the full demo video](docs/preview.mp4). Everything in it, including the scene, is built by the code in this repository.

- **The subject stays in frame.** You choose what to look at, how far, from which side and how high, not raw positions.
- **Holds never freeze.** The camera keeps creeping in a little, so the next move doesn't jolt.
- **Follows moving objects**, loops cleanly, and can hide a scene change inside a surface.
- **Works on any scene.** The result is ordinary camera keyframes that you can edit or render anywhere.

## Use it in Blender, no code

1. Get `one_take_camera-0.3.0.zip`: from the [Releases page](https://github.com/rexiongaming27-maker/one-take-camera/releases) if it is listed there, or download this repository and run `python build_addon.py`, which puts it in `dist/`.
2. In Blender: **Edit > Preferences > Get Extensions**, open the menu at the top right, choose **Install from Disk** and pick the zip.
3. In the 3D View, press **N** and open the **One Take** tab.
4. Select an object, choose a preset, and click **Bake Camera**. Press Space to play it.

To make your own take, look around in the 3D View and click **Add this view** for each stop, with **Add Hold** in between. Pick an object under **Follow** to keep it in frame while it moves.

| Preset | What it does |
|---|---|
| Dive reveal | Wide shot, dive in, hold, whip to the top, crane back out |
| Slow orbit | One full turn that loops |
| Rise | Low and close, then up to a plan view |

Baking replaces the animation on the camera chosen in the panel. If none is chosen, it makes a new camera and leaves yours alone.

## Use it from Python

```python
from camkit import Take, Pose
from camkit.blender import bake

take = Take(Pose(target=(0, 0, 1), dist=40, pitch=12))
take.hold(1.2)                                              # slow push-in
take.dive_in(Pose((0, 0, 1), dist=6, pitch=18), 1.3)        # fall into the scene
take.hold(2)
take.whip_to(Pose((0, 0, 1), dist=15, yaw=90, pitch=86), .5)
bake(take)
```

[`examples/use_in_your_scene.py`](examples/use_in_your_scene.py) is a complete script to paste into Blender's Text Editor. For your own Python environment: `pip install git+https://github.com/rexiongaming27-maker/one-take-camera`

| Move | What it does |
|---|---|
| `hold(dur, push, yaw, pitch, roll)` | Stay, with a slight creep |
| `dive_in(pose, dur, arc)` | Fall into something big; `arc` carries the camera over its edge |
| `whip_to(pose, dur)` | Jump to a new angle |
| `crane(pose, dur)` | Rise or orbit |
| `glide(pose, dur, arc, anchor)` | Long, calm dolly move |
| `surface_swap(surface, reveal, mark)` | Fill the frame with a surface, change the scene, come back out |
| `to(pose, dur, ease, arc, fov_kick, anchor)` | Everything else |

`anchor=True` is for pulling out from one subject to another beside it: the view slides aside only as fast as it opens, so the first subject stays in the picture.

**Pose:** `target`, `dist`, `yaw` (0 looks along +Y), `pitch` (0 is eye level, 90 is straight down), `roll` and `fov`, with angles in degrees. Any of them can be a function of time, so following something is `target=lambda t: (t * 2, 0, 1)`.

**Bake options:** `bake(take, camera=None, smooth=0.05, shake=0.0, portrait=True, loop=False, start=1)`. Use `portrait=False` to keep your scene's resolution.

`surface_swap` does not change the scene itself. Ask for the hidden frame with `take.frame("swap")` and keyframe your lights or visibility there. The demo turns day into night this way.

## Render the demo

```bash
python -m pip install bpy        # or use an installed Blender, see below
python render.py --blend chai.blend                          # open it in Blender
python render.py --frames 1,60,290 --gpu                     # test stills
python render.py --video chai.mp4 --height 1280 --samples 48 --gpu
```

With an installed Blender: `blender -b -P render.py -- --blend chai.blend`

Video needs `ffmpeg`. If a video render stops, run the same command again and it continues. After changing the scene or the camera, empty `out/` first. To direct the demo differently, edit [`scenes/chai_take.py`](scenes/chai_take.py).

## Compatibility

Tested with Blender 5.3.1 on Windows. The add-on is set to allow Blender 4.2 and later, but older versions have not been tried yet; [reports are welcome](https://github.com/rexiongaming27-maker/one-take-camera/issues).

## Learn more

- [Camera grammar](docs/CAMERA_GRAMMAR.md): nine rules for one-take shots
- [Reel breakdown](docs/REEL_BREAKDOWN.md): a real 80-second one-take reel, shot by shot
- [Motion stack](docs/MOTION_STACK.md): related tools
- [Contributing](CONTRIBUTING.md) and [changelog](CHANGELOG.md)

The technique was learned by studying [this reel](https://www.instagram.com/reel/DhUbwPHo29Q/) by @dramakadosa. No footage, music or models from it are included.

[MIT licence](LICENSE).
