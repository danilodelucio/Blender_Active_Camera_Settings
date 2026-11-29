# What Active Camera Settings adds to the Properties editor:
#   * a header-less panel at the top of the Output tab (above Format), a dark
#     box saying which camera the settings go to, with a small icon that opens the add-on
#     preferences;
#   * a note in Output > Frame Range while cameras are bound to timeline markers.

import bpy

from .core import is_linked, uses_camera_markers
from .preferences import enabled_groups


class ACAM_PT_active_camera(bpy.types.Panel):
    bl_label = "Active Camera Settings"
    bl_space_type = "PROPERTIES"
    bl_region_type = "WINDOW"
    bl_context = "output"
    bl_options = {"HIDE_HEADER"}
    bl_order = -1  # above Format

    def draw(self, context):
        cam = context.scene.camera
        row = self.layout.box().row(align=True)  # dark box: easy to spot
        if cam is None:
            row.label(text="No active camera", icon="ERROR")
        elif is_linked(cam):
            row.label(text=f"Loading from: {cam.name} (linked, read only)", icon="LINKED")
        else:
            row.label(text=f"Saving to: {cam.name}", icon="CAMERA_DATA")
        op = row.operator("preferences.addon_show", text="", icon="PREFERENCES", emboss=False)
        op.module = __package__


def draw_frame_range(self, context):
    scene = context.scene
    if "frame_range" in enabled_groups(context) and uses_camera_markers(scene):
        self.layout.label(text="Cameras bound to markers: frame range stays on the scene", icon="MARKER_HLT")


classes = (ACAM_PT_active_camera,)


def register():
    panel = getattr(bpy.types, "RENDER_PT_frame_range", None)
    if panel is not None:
        panel.prepend(draw_frame_range)


def unregister():
    panel = getattr(bpy.types, "RENDER_PT_frame_range", None)
    if panel is not None:
        panel.remove(draw_frame_range)
