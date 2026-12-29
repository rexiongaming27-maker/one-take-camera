# Changelog

## 0.3.0

- New `glide` move: like `smooth` with a lower top speed, for long, calm dolly moves.
- New `anchor=True` for `to()` and `glide()`: when the camera pulls out to a new target, the old one stays in the picture.
- Both are in the Blender panel: the **Glide** move and **Keep last subject in view**.

## 0.2.0

- Blender add-on: build a take from the 3D View sidebar, with presets, "add this view" and object following.
- `pip install` support through `pyproject.toml`.
- `bake(loop=True)`: handheld shake now ends where it began, so looping videos no longer jump at the seam.
- `bake(start=...)`: begin on any frame. Baking again onto the same camera clears its old keys first.
- Clear error messages for empty takes, zero distance, unknown eases and unknown marks.
- `render.py --gpu`, and a check for `ffmpeg` before rendering instead of after.
- Documentation in English.

## 0.1.0

- First release: poses, moves, surface swaps, Blender baking and the chai demo.
