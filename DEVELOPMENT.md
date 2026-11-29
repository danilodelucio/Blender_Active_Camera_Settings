# Active Camera Settings - development notes

## Files
| File | What |
|---|---|
| `__init__.py` | registration, app handlers, message bus subscriptions |
| `core.py` | per-camera storage (`Object.active_camera_settings`), `sync()` and the marker / linked rules |
| `snapshot.py` | generic copy of the Output panel (RenderSettings path options + ImageFormatSettings + FFmpegSettings, read from RNA) to / from JSON |
| `preferences.py` | add-on preferences: which settings each camera stores |
| `ui.py` | header-less panel at the top of the Output tab (dark box: the scene's Active Camera field + per-camera Output toggle + icon opening the prefs), marker note in Output > Frame Range |
| `build.sh` | validate + build with `blender --command extension build` (`dist/Blender_Active_Camera_Settings-<version>.zip`) + install into the real Blender (flatpak); `--zip` = build only |
| `tests/run.sh` (local only, git-ignored) | build, install into a throwaway profile (`~/dl-pipeline/local/acam-test`) and run `tests/check.py` headless |

## How the sync works
- Every object can store a copy of the scene settings: `Object.active_camera_settings` (a PropertyGroup with a
  `has_<group>` flag and a 2-float value per group; groups are listed in `core.GROUPS`).
- `Scene.active_camera_settings_last` holds the name of the camera seen last, so the state lives in the data
  (survives undo, save and reload).
- `core.sync(scene, groups)` is idempotent and only writes what differs:
  - camera changed -> load what the new camera stored, then store what it lacks;
  - same camera -> store the scene settings into it.
  - before loading, the scene is stored into the camera being left (safety net for changes no update caught).
- The Output group is a JSON text (`snapshot.py`); options that depend on others (file format -> color depth,
  view transform -> look) are set first, and anything refused is retried once.
- Called from: message bus (UI edits of the watched properties and `Scene.camera`),
  `depsgraph_update_post`, `frame_change_post`, `save_pre`, and once at `render_init` (farms / command
  line set `scene.camera` right before rendering with no update in between). Paused from `render_init`
  until `render_complete` / `render_cancel`.
- At `render_init` the sync only loads and skips the Output group: farms / `-o` / `-F` own the output path.
- `render_init` is too late for the frame range of an animation render (`-a` decides its frames before):
  scripts should call `view_layer.update()` after switching the camera (README, "Render farms").
- `frame_change_post` runs **before** Blender applies the marker camera, so on frame changes
  `core.marker_camera()` finds the camera the markers are about to make active (same rule as Blender).
- With camera markers, the frame range group is skipped (neither loaded nor saved).
- Linked objects (`library` or `override_library`) are load-only.
- `active_camera_settings.use_output` (per camera, default on): off drops the Output group for that camera
  (`core.camera_groups`), both loading and saving. Turning it back on stores the current Output settings.
- When a camera switch changes the frame range, a one-shot timer (frame changes / operators are not safe inside
  app handlers) moves the playhead to the first frame if it is outside the new range (one frame change, so heavy
  scenes pay it once, like Shift+Left by hand) and frames every open Timeline (`action.view_all`, like Home).

## Publishing on extensions.blender.org
Same steps as B-PASS:
1. Bump `version` in `blender_manifest.toml` (every upload needs a new one).
2. `bash tests/run.sh` (all PASS), then `bash build.sh --zip` -> `dist/Blender_Active_Camera_Settings-<version>.zip`.
3. The GitHub repo must be **public** (`website` in the manifest).
4. <https://extensions.blender.org/submit/>: zip, description, 256x256 icon, featured image 1920x1080, previews.
