"""One Take Camera: sidebar panel for building a take without writing code.

3D View > Sidebar (N) > One Take. The camera maths lives in `camkit`, which
`build_addon.py` copies next to this file.
"""
import math

import bpy
from bpy.props import (BoolProperty, CollectionProperty, EnumProperty, FloatProperty,
                       FloatVectorProperty, IntProperty, PointerProperty)

from mathutils import Vector

from .camkit import Pose, Take, nearest_turn, pose_from_axes
from .camkit.blender import bake, motion_blur

KINDS = (
    ("smooth", "Smooth", "Gentle start and stop: cranes, orbits, reveals"),
    ("dive", "Dive", "Builds speed late and arcs over the edge: falling into a place"),
    ("whip", "Whip", "Still, violent, still: jump to a new angle"),
    ("hold", "Hold", "Stay on the last pose, creeping in slightly so it never freezes"),
    ("glide", "Glide", "Like Smooth with a lower top speed: long, calm dolly moves"),
)       # new kinds go at the end: saved files store the position in this list
MOVES = tuple(k for k in KINDS if k[0] != "hold")
ICONS = {"smooth": "IPO_EASE_IN_OUT", "dive": "IPO_EXPO", "whip": "IPO_BACK", "hold": "PAUSE",
         "glide": "IPO_SINE"}
ARC, KICK = {"dive": 25}, {"dive": 14, "whip": 10}


class OneTakeMove(bpy.types.PropertyGroup):
    kind: EnumProperty(name="Move", items=KINDS, default="smooth")
    seconds: FloatProperty(name="Seconds", default=1.2, min=0.05, soft_max=10)
    anchor: BoolProperty(name="Keep last subject in view", description="When pulling out to "
                         "something new, slide aside only as fast as the view opens")
    push: FloatProperty(name="Creep in", default=0.06, min=-0.9, max=0.9, subtype="FACTOR",
                        description="How much closer the camera gets during the hold")
    target: FloatVectorProperty(name="Look at", subtype="TRANSLATION")
    follow: PointerProperty(name="Follow", type=bpy.types.Object,
                            description="Keep this moving object in frame; 'Look at' "
                                        "becomes an offset from it")
    dist: FloatProperty(name="Distance", default=10, min=0.001, unit="LENGTH")
    yaw: FloatProperty(name="Around", description="Degrees; 0 looks along +Y")
    pitch: FloatProperty(name="Above", default=15,
                         description="Degrees; 0 is eye level, 90 is straight down")
    roll: FloatProperty(name="Roll", description="Degrees")
    fov: FloatProperty(name="Field of view", default=50, min=1, max=170,
                       description="Vertical, in degrees")


class OneTakeSettings(bpy.types.PropertyGroup):
    moves: CollectionProperty(type=OneTakeMove)
    index: IntProperty()
    loop: BoolProperty(name="Close the loop", description="End on the first pose, "
                       "so the video repeats without a jump")
    loop_seconds: FloatProperty(name="Return seconds", default=1.5, min=0.05)
    shake: FloatProperty(name="Handheld", default=0.0, min=0, soft_max=0.5,
                         description="Tiny handheld drift, in degrees")
    portrait: BoolProperty(name="Vertical 1080 x 1920", default=True)
    blur: BoolProperty(name="Motion blur", default=True)
    camera: PointerProperty(name="Camera", type=bpy.types.Object,
                            poll=lambda self, ob: ob.type == "CAMERA",
                            description="Baking replaces this camera's animation. "
                                        "Empty: a new camera is made")


def track(scene, ob, offset, fps, seconds):
    """Position of a moving object as a function of take time."""
    now, start, path = scene.frame_current, scene.frame_start, []
    for i in range(math.ceil(seconds * fps) + 2):
        scene.frame_set(start + i)
        where = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation
        path.append(tuple(where[k] + offset[k] for k in range(3)))
    scene.frame_set(now)

    def at(t):
        x = min(max(t * fps, 0), len(path) - 1)
        i = min(int(x), len(path) - 2)
        return tuple(a + (b - a) * (x - i) for a, b in zip(path[i], path[i + 1]))
    return at


def build_take(scene):
    """The panel's list of moves as a camkit Take."""
    s = scene.one_take
    if len(s.moves) < 2:
        raise ValueError("Add at least two entries: a start and one move")
    fps = scene.render.fps / scene.render.fps_base
    seconds = sum(m.seconds for m in s.moves[1:]) + (s.loop_seconds if s.loop else 0)

    def pose(m):
        target = track(scene, m.follow, m.target, fps, seconds) if m.follow else tuple(m.target)
        return Pose(target, m.dist, m.yaw, m.pitch, m.roll, m.fov)
    first = pose(s.moves[0])
    take = Take(first, fps)
    for m in s.moves[1:]:
        if m.kind == "hold":
            take.hold(m.seconds, m.push)
        else:
            take.to(pose(m), m.seconds, m.kind, ARC.get(m.kind, 0), KICK.get(m.kind, 0), m.kind,
                    m.anchor)
    if s.loop:
        last = next((m for m in reversed(s.moves[1:]) if m.kind != "hold"), s.moves[0])
        take.to(first.but(yaw=nearest_turn(first.yaw, last.yaw),
                          roll=nearest_turn(first.roll, last.roll)),
                s.loop_seconds, "smooth", name="loop")
    return take


def last_pose(s):
    return next((m for m in reversed(s.moves) if m.kind != "hold"), None)


def add(s, kind, seconds, pose=None):
    before, m = last_pose(s), s.moves.add()
    m.kind, m.seconds = kind, seconds
    if pose:
        m.target, m.dist, m.pitch, m.fov = pose.target, pose.dist, pose.pitch, pose.fov
        m.yaw = nearest_turn(pose.yaw, before.yaw) if before else pose.yaw
        m.roll = nearest_turn(pose.roll, before.roll) if before else pose.roll
    s.index = len(s.moves) - 1
    return m


def view_pose(region_3d, fov):
    """What the 3D viewport is looking at right now."""
    axes = region_3d.view_matrix.inverted().to_3x3()
    right, up, back = (axes.col[i].normalized() for i in range(3))
    return pose_from_axes(tuple(region_3d.view_location), region_3d.view_distance,
                          tuple(right), tuple(up), tuple(-back), fov)


class ONETAKE_OT_add_view(bpy.types.Operator):
    bl_idname, bl_label = "one_take.add_view", "Add This View"
    bl_description = "Move the camera to what the 3D viewport shows now"
    bl_options = {"REGISTER", "UNDO"}
    kind: EnumProperty(name="Move", items=MOVES, default="smooth")

    @classmethod
    def poll(cls, context):
        return getattr(context.space_data, "region_3d", None) is not None

    def execute(self, context):
        seconds = {"smooth": 1.4, "glide": 2.0, "dive": 1.3, "whip": 0.5}[self.kind]
        add(context.scene.one_take, self.kind, seconds, view_pose(context.space_data.region_3d, 50))
        return {"FINISHED"}


class ONETAKE_OT_add_hold(bpy.types.Operator):
    bl_idname, bl_label = "one_take.add_hold", "Add Hold"
    bl_description = "Stay on the last pose for a moment"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return len(context.scene.one_take.moves) > 0

    def execute(self, context):
        add(context.scene.one_take, "hold", 1.5)
        return {"FINISHED"}


class ONETAKE_OT_edit(bpy.types.Operator):
    bl_idname, bl_label = "one_take.edit", "Edit List"
    bl_description = "Remove or reorder the selected entry"
    bl_options = {"REGISTER", "UNDO"}
    action: EnumProperty(items=[(k, k.title(), "") for k in ("REMOVE", "UP", "DOWN")])

    @classmethod
    def poll(cls, context):
        return len(context.scene.one_take.moves) > 0

    def execute(self, context):
        s = context.scene.one_take
        i, top = min(s.index, len(s.moves) - 1), len(s.moves) - 1
        if self.action == "REMOVE":
            s.moves.remove(i)
            s.index = max(0, min(i, top - 1))
        else:
            j = max(0, min(top, i + (1 if self.action == "DOWN" else -1)))
            s.moves.move(i, j)
            s.index = j
        return {"FINISHED"}


class ONETAKE_OT_preset(bpy.types.Operator):
    bl_idname, bl_label = "one_take.preset", "Start From a Preset"
    bl_description = "Replace the list with a ready-made take around the active object"
    bl_options = {"REGISTER", "UNDO"}
    name: EnumProperty(name="Preset", items=(
        ("reveal", "Dive reveal", "Wide, dive in, hold, whip to the top, crane back out"),
        ("orbit", "Slow orbit", "One full turn that loops"),
        ("rise", "Rise", "Low and close, then up to a plan view")))

    @classmethod
    def poll(cls, context):
        return context.object is not None

    def execute(self, context):
        s, ob = context.scene.one_take, context.object
        corners = [ob.matrix_world @ v for v in map(Vector, ob.bound_box)]
        low = [min(c[k] for c in corners) for k in range(3)]
        high = [max(c[k] for c in corners) for k in range(3)]
        c = tuple((a + b) / 2 for a, b in zip(low, high))
        r = math.dist(low, high) / 2 or 1.0
        s.moves.clear()
        s.loop = False
        if self.name == "reveal":
            script = (("smooth", 1, Pose(c, r * 9, 0, 12)), ("hold", 1.2, None),
                      ("dive", 1.3, Pose(c, r * 3, 25, 15)), ("hold", 1.6, None),
                      ("whip", 0.5, Pose(c, r * 5, 120, 85, 20)), ("hold", 1.2, None),
                      ("smooth", 1.8, Pose(c, r * 9, 360, 12, 0)))
        elif self.name == "orbit":
            script = (("smooth", 1, Pose(c, r * 4, 0, 15)),
                      ("smooth", 6, Pose(c, r * 4, 360, 15)))
        else:
            script = (("smooth", 1, Pose(c, r * 2.6, -20, 3)), ("hold", 1.2, None),
                      ("smooth", 2.4, Pose(c, r * 6, 60, 80)), ("hold", 1.0, None))
        for kind, seconds, pose in script:
            m = add(s, kind, seconds, pose)
            if pose:
                m.yaw, m.roll = pose.yaw, pose.roll      # presets mean their full turns
        return {"FINISHED"}


class ONETAKE_OT_bake(bpy.types.Operator):
    bl_idname, bl_label = "one_take.bake", "Bake Camera"
    bl_description = "Turn the list into camera keyframes"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        scene, s = context.scene, context.scene.one_take
        fps, base = scene.render.fps, scene.render.fps_base
        try:
            take = build_take(scene)
            s.camera = bake(take, s.camera, shake=s.shake, portrait=s.portrait,
                            loop=s.loop, start=scene.frame_start)
        except ValueError as e:
            self.report({"ERROR"}, str(e))
            return {"CANCELLED"}
        finally:
            scene.render.fps, scene.render.fps_base = fps, base
        if s.blur:
            motion_blur()
        self.report({"INFO"}, f"{take.duration:.1f}s, frames "
                              f"{scene.frame_start}-{scene.frame_end}")
        return {"FINISHED"}


class ONETAKE_UL_moves(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_prop, index):
        row = layout.row(align=True)
        if index == 0:
            row.label(text="Start", icon="CAMERA_DATA")
        else:
            row.prop(item, "kind", text="", emboss=False, icon=ICONS[item.kind])
            row.prop(item, "seconds", text="", emboss=False)


class ONETAKE_PT_panel(bpy.types.Panel):
    bl_label, bl_category = "One Take Camera", "One Take"
    bl_space_type, bl_region_type = "VIEW_3D", "UI"

    def draw(self, context):
        s, col = context.scene.one_take, self.layout.column()
        col.operator_menu_enum("one_take.preset", "name", text="Preset for active object")
        row = col.row()
        row.template_list("ONETAKE_UL_moves", "", s, "moves", s, "index", rows=5)
        side = row.column(align=True)
        for action, icon in (("REMOVE", "REMOVE"), ("UP", "TRIA_UP"), ("DOWN", "TRIA_DOWN")):
            side.operator("one_take.edit", text="", icon=icon).action = action
        row = col.row(align=True)
        row.operator_menu_enum("one_take.add_view", "kind", text="Add this view")
        row.operator("one_take.add_hold")
        if s.moves:
            m = s.moves[min(s.index, len(s.moves) - 1)]
            box = col.box().column()
            if s.index and m.kind == "hold":
                box.prop(m, "push")
            else:
                for name in ("target", "follow", "dist", "yaw", "pitch", "roll", "fov"):
                    box.prop(m, name)
                if s.index:
                    box.prop(m, "anchor")
        col.separator()
        for name in ("camera", "shake", "portrait", "blur", "loop"):
            col.prop(s, name)
        if s.loop:
            col.prop(s, "loop_seconds")
        col.operator("one_take.bake", icon="REC")


CLASSES = (OneTakeMove, OneTakeSettings, ONETAKE_OT_add_view, ONETAKE_OT_add_hold,
           ONETAKE_OT_edit, ONETAKE_OT_preset, ONETAKE_OT_bake, ONETAKE_UL_moves,
           ONETAKE_PT_panel)


def register():
    for c in CLASSES:
        bpy.utils.register_class(c)
    bpy.types.Scene.one_take = PointerProperty(type=OneTakeSettings)


def unregister():
    del bpy.types.Scene.one_take
    for c in reversed(CLASSES):
        bpy.utils.unregister_class(c)
