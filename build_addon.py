"""Pack the Blender add-on:  python build_addon.py  ->  dist/one_take_camera-<version>.zip"""
import os
import re
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
FILES = {
    "addon/__init__.py": "__init__.py",
    "addon/blender_manifest.toml": "blender_manifest.toml",
    "LICENSE": "LICENSE",
    "camkit/__init__.py": "camkit/__init__.py",
    "camkit/easing.py": "camkit/easing.py",
    "camkit/take.py": "camkit/take.py",
    "camkit/blender.py": "camkit/blender.py",
}


def version(path, key):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return re.search(rf'^{key}\s*=\s*"([^"]+)"', f.read(), re.M).group(1)


def main():
    v = version("addon/blender_manifest.toml", "version")
    if v != version("camkit/__init__.py", "__version__"):
        raise SystemExit("version differs between blender_manifest.toml and camkit/__init__.py")
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    out = os.path.join(ROOT, "dist", f"one_take_camera-{v}.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for src, dst in FILES.items():
            z.write(os.path.join(ROOT, src), dst)
    print(out)
    return out


if __name__ == "__main__":
    main()
