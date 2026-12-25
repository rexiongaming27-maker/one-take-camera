"""Many coloured blocks as one mesh."""
import numpy as np
import bpy

_C = np.array([(x, y, z) for z in (-.5, .5) for y in (-.5, .5) for x in (-.5, .5)])
_F = np.array([(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3),
               (0, 4, 6, 2), (1, 3, 7, 5)])


def hexc(h):
    """'#rrggbb' to linear RGB."""
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


class Voxels:
    def __init__(self, seed=1):
        self.rows, self.rng = [], np.random.default_rng(seed)

    def add(self, pos, size, color, vary=0.08, spin=0.0):
        """One block. size is a number or (x, y, z); spin is radians about Z."""
        s = (size,) * 3 if np.isscalar(size) else size
        c = np.clip(hexc(color) * (1 + self.rng.uniform(-vary, vary)), 0, 1)
        self.rows.append((*pos, *s, *c, spin))

    def build(self, name, material):
        a = np.array(self.rows, float)
        v = _C[None] * a[:, None, 3:6]
        c, s = np.cos(a[:, 9])[:, None], np.sin(a[:, 9])[:, None]
        v = np.stack([v[..., 0] * c - v[..., 1] * s,
                      v[..., 0] * s + v[..., 1] * c, v[..., 2]], -1)
        v = (v + a[:, None, :3]).reshape(-1, 3)
        f = (_F[None] + np.arange(len(a))[:, None, None] * 8).reshape(-1, 4)
        me = bpy.data.meshes.new(name)
        me.from_pydata(v.tolist(), [], f.tolist())
        col = me.attributes.new("Col", "FLOAT_COLOR", "FACE")
        rgba = np.ones((len(a), 4))
        rgba[:, :3] = a[:, 6:9]
        col.data.foreach_set("color", np.repeat(rgba, 6, 0).ravel())
        me.materials.append(material)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def material(name, emission=0.0, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "Col"
    nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emission:
        nt.links.new(at.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emission
    return m
