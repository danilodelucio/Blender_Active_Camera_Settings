# Active Camera Settings
# Resolution, frame rate and frame range stored per camera: the scene settings
# follow the Active Camera.
# Author: Danilo de Lucio (danilodelucio.com)
# SPDX-License-Identifier: GPL-3.0-or-later

import bpy
from bpy.app.handlers import persistent

from . import core, preferences, ui

_classes = (*core.classes, *preferences.classes, *ui.classes)

# What the UI can edit that should reach the camera right away
# (the depsgraph / frame handlers below catch everything else).
_WATCHED = (
    (bpy.types.Scene, "camera"),
    (bpy.types.Scene, "frame_start"),
    (bpy.types.Scene, "frame_end"),
    (bpy.types.Scene, "frame_step"),
    # Whole types: any of their options (resolution, frame rate, output path,
    # file format, encoding, color management...).
    bpy.types.RenderSettings,
    bpy.types.ImageFormatSettings,
    bpy.types.FFmpegSettings,
    bpy.types.ColorManagedViewSettings,
    bpy.types.ColorManagedDisplaySettings,
    bpy.types.ColorManagedInputColorspaceSettings,
    bpy.types.Stereo3dFormat,
)
_owner = object()


def _sync(scene, frame_change=False, render_start=False):
    changed = core.sync(scene, preferences.enabled_groups(), frame_change, render_start)
    if "frame_range" in changed and not bpy.app.background:
        # After the handler returns: changing the frame or running operators
        # inside app handlers is not safe.
        name = scene.name
        bpy.app.timers.register(lambda: _after_range_change(name), first_interval=0.0)


def _after_range_change(scene_name):
    """A camera switch brought a new frame range: move the playhead into it
    when it is outside (one frame change, like pressing Shift+Left), then
    frame the range in every open Timeline (like pressing Home)."""
    scene = bpy.data.scenes.get(scene_name)
    if scene is not None and not scene.frame_start <= scene.frame_current <= scene.frame_end:
        scene.frame_current = scene.frame_start
    _fit_timelines()
    return None  # run once


def _fit_timelines():
    """Frame the scene range in every open Timeline."""
    wm = bpy.context.window_manager
    for window in wm.windows if wm else ():
        for area in window.screen.areas:
            if area.ui_type != "TIMELINE":
                continue
            region = next((r for r in area.regions if r.type == "WINDOW"), None)
            if region is None:
                continue
            try:
                with bpy.context.temp_override(window=window, area=area, region=region):
                    bpy.ops.action.view_all()
            except RuntimeError:
                pass  # this area can't be framed right now: skip it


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
    # here so the render uses that camera's settings (but not its Output: the
    # farm decides where files go), then pause until it ends.
    _sync(scene, render_start=True)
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
