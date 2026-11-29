# What Active Camera Settings adds to the Properties editor:
#   * a header-less panel at the top of the Output tab (above Format): a dark
#     box with the scene's Active Camera field (the camera the settings go to,
#     which can be switched right there), a per-camera Output toggle and a
#     small icon that opens the add-on preferences;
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
        scene = context.scene
        cam = scene.camera
        row = self.layout.box().row(align=True)  # dark box: easy to spot
        # The scene's own Active Camera field: switch cameras right here.
        if cam is None:
            row.prop(scene, "camera", text="Active Camera", icon="ERROR")
        elif is_linked(cam):
            row.prop(scene, "camera", text="Active Camera (linked, read only)", icon="LINKED")
        else:
            row.prop(scene, "camera", text="Active Camera", icon="CAMERA_DATA")
        if cam is not None and "output" in enabled_groups(context):
            sub = row.row(align=True)
            sub.enabled = not is_linked(cam)
            sub.prop(cam.active_camera_settings, "use_output", text="", icon="OUTPUT")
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
