# Per-camera storage and the sync between the scene and its active camera.
#
# Each object keeps its own copy of the scene settings (Object.active_camera_settings).
# sync() runs whenever something may have changed (property edits, depsgraph
# updates, frame changes, before saving):
#   * the active camera changed -> load what the new camera stored into the
#     scene (settings it has never stored are taken from the scene instead);
#   * same camera as before      -> save the scene settings into it.
# The camera seen last is kept on the scene (Scene.active_camera_settings_last), so the
# state survives undo, save and reload together with the data.
#
# Two exceptions:
#   * linked cameras (from a library or a library override) cannot be written:
#     they only load what they already store;
#   * when cameras are bound to timeline markers, the frame range stays a scene
#     setting (switching it mid-playback would make no sense).
# Each camera can also turn the Output group off for itself (use_output): it
# then neither stores nor loads the Output panel.

import bpy

from . import snapshot

# (id, label, description, default): what a camera can store, shown as toggles
# in the add-on preferences.
GROUPS = (
    ("resolution", "Resolution", "Resolution X and Y", True),
    ("percentage", "Resolution %", "Resolution scale", True),
    ("aspect", "Pixel Aspect", "Pixel aspect X and Y", True),
    ("frame_rate", "Frame Rate", "Frames per second (including custom rates)", True),
    ("frame_range", "Frame Range",
     "Frame start and end. Stays a scene setting while cameras are bound to timeline markers", True),
    ("frame_step", "Frame Step", "Number of frames to skip forward while rendering", True),
    ("output", "Output",
     "Everything in the Output panel: output path, file format, color depth, compression, "
     "video encoding, color management...", True),
)
# Groups stored as a JSON text instead of numbers.
TEXT_GROUPS = {"output"}
GROUP_IDS = tuple(g[0] for g in GROUPS)


def _read(scene, group):
    if group == "output":
        return snapshot.capture_output(scene)
    r = scene.render
    if group == "resolution":
        return (r.resolution_x, r.resolution_y)
    if group == "percentage":
        return (r.resolution_percentage,)
    if group == "aspect":
        return (r.pixel_aspect_x, r.pixel_aspect_y)
    if group == "frame_rate":
        return (r.fps, r.fps_base)
    if group == "frame_range":
        return (scene.frame_start, scene.frame_end)
    if group == "frame_step":
        return (scene.frame_step,)
    raise KeyError(group)


def _write(scene, group, values):
    if group == "output":
        snapshot.apply_output(scene, values)
        return
    r = scene.render
    if group == "resolution":
        r.resolution_x, r.resolution_y = int(round(values[0])), int(round(values[1]))
    elif group == "percentage":
        r.resolution_percentage = int(round(values[0]))
    elif group == "aspect":
        r.pixel_aspect_x, r.pixel_aspect_y = values[0], values[1]
    elif group == "frame_rate":
        r.fps, r.fps_base = int(round(values[0])), values[1]
    elif group == "frame_range":
        start, end = int(round(values[0])), int(round(values[1]))
        # Blender pushes the other end when start > end: set them in a safe order.
        if start > scene.frame_end:
            scene.frame_end = end
            scene.frame_start = start
        else:
            scene.frame_start = start
            scene.frame_end = end
    elif group == "frame_step":
        scene.frame_step = int(round(values[0]))


def _same(a, b):
    return len(a) == len(b) and all(abs(x - y) < 1e-6 for x, y in zip(a, b))


def _settings_annotations():
    """One "has_<group>" flag + one 2-float "<group>" value per group (one-value
    groups use the first float only)."""
    ann = {}
    for gid, label, _desc, _default in GROUPS:
        ann["has_" + gid] = bpy.props.BoolProperty(name="Has " + label, options={"HIDDEN"})
        if gid in TEXT_GROUPS:
            ann[gid] = bpy.props.StringProperty(name=label, options={"HIDDEN"})
        else:
            ann[gid] = bpy.props.FloatVectorProperty(name=label, size=2, options={"HIDDEN"})
    return ann


def _camera_annotations():
    ann = _settings_annotations()
    # Per-camera switch for the Output group (icon next to the Active Camera
    # field): off = this camera leaves the Output panel as it is.
    ann["use_output"] = bpy.props.BoolProperty(
        name="Store Output",
        description="This camera stores and loads the Output panel settings "
                    "(off: switching to it keeps the current Output settings)",
        default=True)
    return ann


ACAM_CameraSettings = type("ACAM_CameraSettings", (bpy.types.PropertyGroup,), {
    "__doc__": "The scene settings an object stores while it is the active camera",
    "__annotations__": _camera_annotations(),
})


def is_linked(obj):
    """Objects from a library (or library overrides) cannot store settings."""
    return obj.library is not None or obj.override_library is not None


def uses_camera_markers(scene):
    return any(m.camera is not None for m in scene.timeline_markers)


def marker_camera(scene):
    """The camera the timeline markers make active at the current frame (same
    rule as Blender: the last camera marker at or before the frame, else the
    first one), or None when no marker is bound to a camera. Needed because
    frame_change_post runs before Blender switches scene.camera."""
    best = first = None
    frame = scene.frame_current
    for m in scene.timeline_markers:
        if m.camera is None:
            continue
        if first is None or m.frame < first.frame:
            first = m
        if m.frame <= frame and (best is None or m.frame >= best.frame):
            best = m
    m = best or first
    return m.camera if m else None


def active_groups(scene, enabled):
    """The enabled groups that apply to this scene right now."""
    if uses_camera_markers(scene):
        return [g for g in enabled if g != "frame_range"]
    return list(enabled)


def camera_groups(cam, groups):
    """The groups this camera takes part in (Output can be turned off per camera)."""
    if not cam.active_camera_settings.use_output:
        return [g for g in groups if g != "output"]
    return groups


def _stored(store, group):
    value = getattr(store, group)
    return value if group in TEXT_GROUPS else tuple(value)


def _differs(group, stored, current):
    if group in TEXT_GROUPS:
        return stored != current
    return not _same(stored[:len(current)], current)


def _load(scene, cam, groups):
    """Load what the camera stored; returns the groups that changed the scene."""
    store = cam.active_camera_settings
    changed = []
    for g in groups:
        if getattr(store, "has_" + g):
            stored = _stored(store, g)
            if _differs(g, stored, _read(scene, g)):
                _write(scene, g, stored)
                changed.append(g)
    return changed


def _save(scene, cam, groups):
    store = cam.active_camera_settings
    for g in groups:
        current = _read(scene, g)
        if getattr(store, "has_" + g) and not _differs(g, _stored(store, g), current):
            continue  # nothing changed: no write, no extra update
        setattr(store, g, current if g in TEXT_GROUPS else (current + (0.0,))[:2])
        setattr(store, "has_" + g, True)


_rendering = False
_busy = False


def sync(scene, enabled, frame_change=False, render_start=False):
    """Bring the scene and its active camera in line (see the top of the file).
    Safe to call any number of times: it only writes what differs.
    On frame changes, the camera the markers are about to make active wins.
    Returns the groups a camera switch changed in the scene (else empty).
    render_start: a render is starting (maybe from a farm / the command line,
    right after a script picked the camera): only load, and never the Output
    group, since the farm sets its own output path and format (-o / -F)."""
    global _busy
    if _busy or _rendering or scene is None:
        return []
    _busy = True
    changed = []
    try:
        cam = scene.camera
        if frame_change:
            cam = marker_camera(scene) or cam
        groups = active_groups(scene, enabled)
        if render_start:
            groups = [g for g in groups if g != "output"]
        key = cam.name_full if cam is not None else ""
        last = scene.active_camera_settings_last
        if last != key:
            # Safety net: store the scene into the camera we are leaving first,
            # in case one of its changes was not caught yet.
            prev = bpy.data.objects.get(last) if last else None
            if prev is not None and prev != cam and not is_linked(prev) and not render_start:
                _save(scene, prev, camera_groups(prev, groups))
            scene.active_camera_settings_last = key
            if cam is not None:
                changed = _load(scene, cam, camera_groups(cam, groups))
        if cam is not None and not is_linked(cam) and not render_start:
            _save(scene, cam, camera_groups(cam, groups))  # fills what the camera has never stored
    finally:
        _busy = False
    return changed


def set_rendering(state):
    global _rendering
    _rendering = state


def register_props():
    bpy.types.Object.active_camera_settings = bpy.props.PointerProperty(type=ACAM_CameraSettings)
    bpy.types.Scene.active_camera_settings_last = bpy.props.StringProperty(options={"HIDDEN"})


def unregister_props():
    del bpy.types.Scene.active_camera_settings_last
    del bpy.types.Object.active_camera_settings


classes = (ACAM_CameraSettings,)
