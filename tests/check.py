# Headless check of Active Camera Settings, run by tests/run.sh inside a throwaway
# Blender profile with the built zip installed:
#   blender -b --factory-startup --python tests/check.py -- <work dir>
import os
import sys

import bpy

work = sys.argv[sys.argv.index("--") + 1]
os.makedirs(work, exist_ok=True)
fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def tick():
    """Let the add-on react the way it does in the UI (depsgraph update)."""
    bpy.context.view_layer.update()


def state(scene=None):
    s = scene or bpy.context.scene
    r = s.render
    return (r.resolution_x, r.resolution_y, r.fps, s.frame_start, s.frame_end)


def new_cam(name):
    obj = bpy.data.objects.new(name, bpy.data.cameras.new(name))
    bpy.context.scene.collection.objects.link(obj)
    return obj


def setup(res, fps, rng):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = res
    s.render.fps = fps
    s.frame_start, s.frame_end = rng
    tick()


check("add-on registered", hasattr(bpy.types.Object, "active_camera_settings"))
bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene

a, b = new_cam("CamA"), new_cam("CamB")
scene.camera = a
tick()
setup((1920, 1080), 24, (1, 100))
check("A stored its values", a.active_camera_settings.has_resolution and tuple(a.active_camera_settings.resolution) == (1920, 1080))

scene.camera = b
tick()
check("new camera B keeps current settings", state() == (1920, 1080, 24, 1, 100))
setup((1280, 720), 30, (10, 50))

scene.camera = a
tick()
check("back to A loads A", state() == (1920, 1080, 24, 1, 100))
scene.camera = b
tick()
check("back to B loads B", state() == (1280, 720, 30, 10, 50))

# Frame range where the new start is past the current end.
scene.camera = a
tick()
setup((2048, 858), 25, (200, 300))
scene.camera = b
tick()
scene.camera = a
tick()
check("frame range past the old end", state() == (2048, 858, 25, 200, 300))

# Resolution % is off by default: it stays a scene setting.
scene.render.resolution_percentage = 50
tick()
scene.camera = b
tick()
check("resolution % not per camera by default", scene.render.resolution_percentage == 50)

# Persistence: save, reload, switch.
path = os.path.join(work, "acam_test.blend")
bpy.ops.wm.save_as_mainfile(filepath=path)
bpy.ops.wm.open_mainfile(filepath=path)
scene = bpy.context.scene
a, b = bpy.data.objects["CamA"], bpy.data.objects["CamB"]
check("stored values survive reload", tuple(a.active_camera_settings.resolution) == (2048, 858))
scene.camera = a
tick()
check("switch after reload loads A", state() == (2048, 858, 25, 200, 300))

# Markers: switching changes resolution / fps but not the frame range.
scene.camera = a
tick()
m1 = scene.timeline_markers.new("A", frame=200)
m1.camera = a
m2 = scene.timeline_markers.new("B", frame=250)
m2.camera = b
scene.frame_set(260)
check("marker switched the camera", scene.camera == b)
check("marker switch loads resolution + fps", state()[:3] == (1280, 720, 30))
check("marker switch keeps the frame range", state()[3:] == (200, 300))
scene.timeline_markers.clear()

# Linked camera: loads what it stores, never written.
bpy.ops.wm.read_homefile(use_empty=True)
lib_cam = new_cam("LibCam")
bpy.context.scene.camera = lib_cam
tick()
setup((3840, 1600), 48, (1, 10))
lib_path = os.path.join(work, "acam_lib.blend")
bpy.ops.wm.save_as_mainfile(filepath=lib_path)

bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene
local = new_cam("Local")
scene.camera = local
tick()
setup((1000, 500), 12, (5, 6))
with bpy.data.libraries.load(lib_path, link=True) as (src, dst):
    dst.objects = ["LibCam"]
linked = dst.objects[0]
scene.collection.objects.link(linked)
scene.camera = linked
tick()
check("linked camera loads its values", state() == (3840, 1600, 48, 1, 10))
scene.render.resolution_x = 640
tick()
check("linked camera is not written", tuple(linked.active_camera_settings.resolution) == (3840, 1600))
scene.camera = local
tick()
check("local camera unaffected by linked edits", state() == (1000, 500, 12, 5, 6))

# Farm / command line: a script switches the camera right before rendering,
# with no update in between. The render must still use that camera's settings.
bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_percentage = 10
fa, fb = new_cam("FarmA"), new_cam("FarmB")
scene.camera = fb
tick()
setup((1000, 500), 30, (1, 2))
scene.camera = fa
tick()
setup((1920, 1080), 24, (1, 5))
scene.camera = fb  # no tick(): like a farm script
out = os.path.join(work, "farm.png")
scene.render.filepath = out
scene.render.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
img = bpy.data.images.load(out)
check("render right after a camera switch uses its resolution", tuple(img.size) == (100, 50))

print("RESULT", "OK" if not fails else "FAILED: " + ", ".join(fails))
