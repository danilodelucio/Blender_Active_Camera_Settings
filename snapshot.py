# Generic copy of the Output panel settings (render path, image format, video
# encoding, color management...) to and from a JSON string.
#
# The settings are read straight from Blender's RNA, so every option of the
# Output panel is included without listing them one by one (and new options in
# future Blender versions come along for free).

import json

# Output settings that live directly on RenderSettings.
# save_output is the checkbox in the Output panel header.
RENDER_PROPS = ("save_output", "filepath", "use_file_extension", "use_render_cache", "use_overwrite", "use_placeholder")

# Nested settings that are not worth copying (curves are edited elsewhere).
SKIP_TYPES = {"CurveMapping"}

# Some options only exist for others (the color depths of a file format, the
# looks of a view transform...): set those first.
PRIORITY = ("media_type", "file_format", "format", "codec", "color_management",
            "display_settings", "display_device", "view_transform", "view_settings")


def _capture(struct):
    data = {}
    for prop in struct.bl_rna.properties:
        name = prop.identifier
        if name == "rna_type":
            continue
        if prop.type == "POINTER":
            if prop.fixed_type.identifier in SKIP_TYPES:
                continue
            child = getattr(struct, name)
            if child is not None and not hasattr(child, "users"):  # nested settings, not a datablock
                data[name] = _capture(child)
            continue
        if prop.is_readonly or prop.type == "COLLECTION":
            continue
        value = getattr(struct, name)
        if prop.type == "ENUM" and prop.is_enum_flag:
            value = sorted(value)
        elif getattr(prop, "is_array", False):
            value = list(value)
        data[name] = value
    return data


def _order(key):
    return (PRIORITY.index(key) if key in PRIORITY else len(PRIORITY), key)


def _apply(struct, data):
    """Set what differs. Two passes: an option refused in the first one may
    become valid once the options it depends on are set."""
    pending = sorted(data, key=_order)
    for _ in range(2):
        failed = []
        for key in pending:
            value = data[key]
            if isinstance(value, dict):
                child = getattr(struct, key, None)
                if child is not None:
                    _apply(child, value)
                continue
            try:
                current = getattr(struct, key)
                if isinstance(current, set):
                    value = set(value)
                elif not isinstance(current, (str, int, float, bool)):
                    current = list(current)
                if current != value:
                    setattr(struct, key, value)
            except (AttributeError, TypeError, ValueError):
                failed.append(key)
        if not failed:
            break
        pending = failed


def capture_output(scene):
    r = scene.render
    data = {name: getattr(r, name) for name in RENDER_PROPS}
    data["image_settings"] = _capture(r.image_settings)
    data["ffmpeg"] = _capture(r.ffmpeg)
    return json.dumps(data, sort_keys=True)


def apply_output(scene, text):
    try:
        data = json.loads(text)
    except ValueError:
        return
    r = scene.render
    _apply(r, data)
