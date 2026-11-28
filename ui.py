# The only thing Blender Active Camera Settings adds to the Properties editor: a label at the
# top of Output > Format saying which camera the settings go to, plus a note in
# Output > Frame Range while cameras are bound to timeline markers.

import bpy

from .core import is_linked, uses_camera_markers
from .preferences import enabled_groups


def draw_format(self, context):
    scene = context.scene
    cam = scene.camera
    row = self.layout.row()
    if cam is None:
        row.label(text="Blender Active Camera Settings: no camera in the scene", icon="ERROR")
    elif is_linked(cam):
        row.label(text=f"Loading from: {cam.name} (linked, read only)", icon="LINKED")
    else:
        row.label(text=f"Saving to: {cam.name}", icon="CAMERA_DATA")


def draw_frame_range(self, context):
    scene = context.scene
    if "frame_range" in enabled_groups(context) and uses_camera_markers(scene):
        self.layout.label(text="Cameras bound to markers: frame range stays on the scene", icon="MARKER_HLT")


_hooks = (("RENDER_PT_format", draw_format), ("RENDER_PT_frame_range", draw_frame_range))


def register():
    for name, fn in _hooks:
        panel = getattr(bpy.types, name, None)
        if panel is not None:
            panel.prepend(fn)


def unregister():
    for name, fn in _hooks:
        panel = getattr(bpy.types, name, None)
        if panel is not None:
            panel.remove(fn)
