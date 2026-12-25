# one-take-camera

Blender ke liye camera kit: ek hi continuous take, tez dives aur whips, chhupe hue scene swaps, aur holds jo kabhi freeze nahi hote. Technique [is reel](https://www.instagram.com/reel/DhUbwPHo29Q/) (@dramakadosa) ko frame by frame dekh kar samjhi gayi hai. Reel ka koi footage, gaana ya model yahan nahi hai; demo scene original hai.

![Demo ke frames](docs/contact_sheet.jpg)

Demo: [`docs/preview.mp4`](docs/preview.mp4). Ek kulhad chai, uske andar gaon, aur aakhri frame wapas pehle frame par.

## Chalao

```bash
pip install bpy                                   # ya apna installed Blender use karo
python render.py --blend chai.blend               # Blender mein kholne ke liye
python render.py --frames 1,60,290                # test stills
python render.py --video chai.mp4 --height 1920 --samples 64
python -m unittest discover -s tests
```

Installed Blender se: `blender -b -P render.py -- --blend chai.blend`

`bpy` 5.3.1 aur Python 3.13 par test hua hai. Video ke liye `ffmpeg` chahiye. Render beech mein ruk jaye to wahi command dobara chalao, wahin se aage badhega. Scene ya camera badlo to pehle `out/` khaali karo.

## Apne scene mein

```python
from camkit import Take, Pose
from camkit.blender import bake

take = Take(Pose(target=(0, 0, 1), dist=40, pitch=12))
take.hold(1.2)                                              # halka push-in
take.dive_in(Pose((0, 0, 1), dist=6, pitch=18), 1.3)        # andar gir jao
take.hold(2)
take.whip_to(Pose((0, 0, 1), dist=15, yaw=90, pitch=86), .5)
bake(take)
```

Poora example: [`examples/use_in_your_scene.py`](examples/use_in_your_scene.py)

| Move | Kaam |
|---|---|
| `hold(dur, push, yaw, pitch, roll)` | Rukna, par halki creep ke saath |
| `dive_in(pose, dur, arc)` | Badi cheez ke andar girna; `arc` rim ke upar se le jaata hai |
| `whip_to(pose, dur)` | Jhatke se nayi jagah |
| `crane(pose, dur)` | Upar uthna ya orbit |
| `surface_swap(surface, reveal, mark)` | Surface se frame bharo, scene badlo, bahar aao |
| `to(pose, dur, ease, arc, fov_kick)` | Baaki sab |

Chalti cheez follow karni ho to `target` mein function do: `target=lambda t: (t * 2, 0, 1)`.

`surface_swap` khud scene nahi badalta. `take.frame("swap")` se frame number lo, aur usi frame par apni lights ya visibility keyframe karo. Demo mein din se raat aise hi hota hai.

## Files

```
camkit/take.py       pose, moves, sampling (Blender ke bina chalta hai)
camkit/easing.py     speed curves
camkit/blender.py    camera par keyframes bake
camkit/voxels.py     block geometry
scenes/chai_take.py  demo ka camera script: direction yahan badlo
scenes/chai_world.py demo ki duniya
docs/                camera grammar aur reel ka shot breakdown
```

Padhne ka order: [`docs/CAMERA_GRAMMAR.md`](docs/CAMERA_GRAMMAR.md), phir [`docs/REEL_BREAKDOWN.md`](docs/REEL_BREAKDOWN.md). Doosri reel ke 20 repos: [`docs/MOTION_STACK.md`](docs/MOTION_STACK.md).
