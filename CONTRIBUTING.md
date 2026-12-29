# Contributing

Bug reports, new presets and new example scenes are welcome.

**Reporting a bug:** include your Blender version, the list of moves (or the `Take` code), and what you expected to see.

**Changing code**

1. `camkit/take.py` and `camkit/easing.py` must stay free of Blender imports, so the maths can be tested anywhere.
2. Add a test for what you fix or add, then run:

   ```bash
   python -m unittest discover -s tests
   python build_addon.py
   blender -b --factory-startup --python-exit-code 1 -P tests/blender_check.py
   ```

3. Add a line to `CHANGELOG.md`.

Only include footage, models and music that you made yourself or that are free to redistribute.
