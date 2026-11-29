# Add-on preferences (Edit > Preferences > Add-ons > Active Camera Settings): which
# settings every camera stores, set once. Nothing else to configure: the
# Properties editor only gets a small label (see ui.py).

import bpy

from .core import GROUPS, GROUP_IDS

GITHUB_URL = "https://github.com/danilodelucio/Blender_Active_Camera_Settings"


def get_prefs(context=None):
    context = context or bpy.context
    addon = context.preferences.addons.get(__package__)
    return addon.preferences if addon else None


def enabled_groups(context=None):
    prefs = get_prefs(context)
    if prefs is None:
        return ()
    return tuple(g for g in GROUP_IDS if getattr(prefs, "store_" + g))


def _prefs_annotations():
    return {
        "store_" + gid: bpy.props.BoolProperty(name=label, description=desc, default=default)
        for gid, label, desc, default in GROUPS
    }


def _draw(self, context):
    layout = self.layout

    box = layout.box()
    box.label(text="How it works", icon="CAMERA_DATA")
    col = box.column(align=True)
    col.label(text="The settings below are saved into the scene's Active Camera as you change them.")
    col.label(text="Switching the Active Camera loads what the new camera saved.")
    col.label(text="A camera that never saved anything keeps the current settings and starts from them.")

    box = layout.box()
    box.label(text="Each camera stores", icon="PROPERTIES")
    grid = box.grid_flow(columns=2, even_columns=True, align=True)
    for gid, _label, _desc, _default in GROUPS:
        grid.prop(self, "store_" + gid)

    box = layout.box()
    box.label(text="Good to know", icon="INFO")
    col = box.column(align=True)
    col.label(text="Output can be turned off per camera, with the icon next to the Active Camera field.")
    col.label(text="Cameras bound to timeline markers: the frame range stays a scene setting.")
    col.label(text="Linked cameras (from another file) can't be written: they only load what they store.")
    col.label(text="Everything is saved in the .blend file, inside each camera.")

    row = layout.row()
    row.operator("wm.url_open", text="Active Camera Settings on GitHub", icon="URL").url = GITHUB_URL


ACAM_Preferences = type("ACAM_Preferences", (bpy.types.AddonPreferences,), {
    "bl_idname": __package__,
    "__annotations__": _prefs_annotations(),
    "draw": _draw,
})

classes = (ACAM_Preferences,)
