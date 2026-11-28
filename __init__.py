# Blender Active Camera Settings
# Resolution, frame rate and frame range stored per camera: the scene settings
# follow the Active Camera.
# Author: Danilo de Lucio (danilodelucio.com)
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy
from bpy.app.handlers import persistent

from . import core, preferences, ui

_classes = (*core.classes, *preferences.classes)

# Properties edited in the UI that should reach the camera right away
# (the depsgraph / frame handlers below catch everything else).
_WATCHED = (
    (bpy.types.Scene, "camera"),
    (bpy.types.Scene, "frame_start"),
    (bpy.types.Scene, "frame_end"),
    (bpy.types.Scene, "frame_step"),
    (bpy.types.RenderSettings, "resolution_x"),
    (bpy.types.RenderSettings, "resolution_y"),
    (bpy.types.RenderSettings, "resolution_percentage"),
    (bpy.types.RenderSettings, "pixel_aspect_x"),
    (bpy.types.RenderSettings, "pixel_aspect_y"),
    (bpy.types.RenderSettings, "fps"),
    (bpy.types.RenderSettings, "fps_base"),
)
_owner = object()


def _sync(scene, frame_change=False):
    core.sync(scene, preferences.enabled_groups(), frame_change)


def _on_property_change(*_args):
    _sync(bpy.context.scene)


def _subscribe():
    bpy.msgbus.clear_by_owner(_owner)
    for key in _WATCHED:
        bpy.msgbus.subscribe_rna(key=key, owner=_owner, args=(), notify=_on_property_change)


@persistent
def _on_depsgraph(scene, _depsgraph=None):
    _sync(scene)


@persistent
def _on_frame_change(scene, _depsgraph=None):
    _sync(scene, frame_change=True)


@persistent
def _on_save(*_args):
    for scene in bpy.data.scenes:
        _sync(scene)


@persistent
def _on_load(*_args):
    _subscribe()  # file loads drop message bus subscriptions


@persistent
def _on_render_start(scene, *_args):
    # Renders started from a script or the command line (render farms) can set
    # scene.camera right before rendering, with no update in between: sync once
    # here so the render uses that camera's settings, then pause until it ends.
    _sync(scene)
    core.set_rendering(True)


@persistent
def _on_render_end(*_args):
    core.set_rendering(False)


_handlers = (
    ("depsgraph_update_post", _on_depsgraph),
    ("frame_change_post", _on_frame_change),
    ("save_pre", _on_save),
    ("load_post", _on_load),
    ("render_init", _on_render_start),
    ("render_complete", _on_render_end),
    ("render_cancel", _on_render_end),
)


def register():
    for cls in _classes:
        bpy.utils.register_class(cls)
    core.register_props()
    ui.register()
    for name, fn in _handlers:
        getattr(bpy.app.handlers, name).append(fn)
    _subscribe()


def unregister():
    bpy.msgbus.clear_by_owner(_owner)
    for name, fn in _handlers:
        lst = getattr(bpy.app.handlers, name)
        if fn in lst:
            lst.remove(fn)
    ui.unregister()
    core.unregister_props()
    for cls in reversed(_classes):
        bpy.utils.unregister_class(cls)
