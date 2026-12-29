# Changelog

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
