# Active Camera Settings
### Your camera settings, stored in each camera

[![Blender 4.2+](https://img.shields.io/badge/Blender-4.2%2B-E87D0D?logo=blender&logoColor=white)](https://www.blender.org/download/)
[![Release](https://img.shields.io/github/v/release/danilodelucio/Blender_Active_Camera_Settings?label=release&color=blue)](https://github.com/danilodelucio/Blender_Active_Camera_Settings/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/danilodelucio/Blender_Active_Camera_Settings/total?color=brightgreen)](https://github.com/danilodelucio/Blender_Active_Camera_Settings/releases)
[![License: GPL-3.0](https://img.shields.io/github/license/danilodelucio/Blender_Active_Camera_Settings?color=lightgrey)](LICENSE)
[![Stars](https://img.shields.io/github/stars/danilodelucio/Blender_Active_Camera_Settings?color=yellow)](https://github.com/danilodelucio/Blender_Active_Camera_Settings/stargazers)

<img width="1920" height="822" alt="Blender Active Camera Settings - cover v4" src="https://github.com/user-attachments/assets/7d4215d9-a648-441a-b46b-42915c39f6e7" />

<br>✅ Resolution, frame rate, frame range and **Output** settings stored **per camera**;
<br>✅ Switch the **Active Camera** and the scene settings follow;
<br>✅ Nothing to click: changes are saved into the active camera as you make them;
<br>✅ Set up once in the Preferences, no extra panels;
<br>✅ Works with cameras bound to timeline markers;
<br>✅ Saved in your `.blend` file;
<br>✅ Free and open source, for personal **and commercial** work.

<img width="1920" height="1080" alt="Blender Active Camera Settings - artwork (Stored Settings per Camera) v1" src="https://github.com/user-attachments/assets/166b70cc-a371-41ee-82b0-406e86ebac18" />

# 🎥 How it works
Blender keeps the resolution, frame rate and frame range in the **Scene**, so every camera shares them. **Active Camera Settings** gives each camera its own:

- Pick a camera in _Scene → Active Camera_;
- Set the resolution, frame rate and frame range in the **Output** tab, as usual;
- Pick another camera and set its own values.

That's it! Switching back to a camera brings its settings back, and the **Timeline** frames the new range for you (just like pressing `Home`). If the playhead is outside the new range, it jumps to its first frame.

<img width="2177" height="921" alt="Screencast_20261129_170852" src="https://github.com/user-attachments/assets/913485e6-c333-457c-ae48-a01932e48733" />

> _A camera that has never stored anything simply keeps the current settings and starts from there._

# 📷 Always know where your settings go

At the top of the **Output** tab, above _Format_, a small dark box shows the camera your settings are being saved to. It's the same **Camera** field as in the Scene tab, so you can switch cameras right there. The little ⚙️ icon next to it opens the add-on preferences.

<img width="388" height="438" alt="image" src="https://github.com/user-attachments/assets/b9a37361-4dd0-40e8-9885-68215bffa449" />

# ⚙️ Choose what each camera stores

Go to _Edit → Preferences → Add-ons → Active Camera Settings_ and tick what you want per camera:

- **Resolution** (X and Y)
- **Resolution %**
- **Pixel Aspect**
- **Frame Rate**
- **Frame Range**
- **Frame Step**
- **Output**: everything in the Output panel (its on/off checkbox, output path, file format, color depth, compression, video encoding, color management...)

<img width="898" height="421" alt="image" src="https://github.com/user-attachments/assets/b27ad149-b519-4c4b-b48b-71cbc7dd5d9b" /><br>

> _Everything is on by default: untick what you'd rather keep as a scene setting._

# 💡 Good to know
- **Cameras bound to timeline markers:** when the markers switch the camera, the resolution and frame rate follow, but the **frame range stays a scene setting** (it would be odd for the timeline to jump while it plays). The Frame Range panel shows a note when this applies.
- **Linked cameras** (from another `.blend` file) can't be written, so they only **load** what they already store. The box shows them as _linked, read only_.
- Everything is stored inside each camera, in the `.blend` file. It's still there after you restart Blender, and it travels with the file.

# 🖥️ Render farms & command line
The settings live inside each camera, so the computer that renders needs **Active Camera Settings** installed to switch them.

- **Add-on installed on the farm** (or your terminal): pick any camera and the render uses its own resolution, pixel aspect and frame rate.
- **Output path and format:** the farm (or `-o` / `-F` in the terminal) always decides where the files go. Each camera's **Output** settings are applied when you switch cameras inside Blender, never when a render starts, so they can't override the farm's own output.
- **Add-on not installed:** Blender renders with the settings of the camera that was active when you saved the file. So before sending, make the camera you want to render the **Active Camera** and save (one file per camera if you need several).

When rendering from the terminal with a script that picks the camera, add `bpy.context.view_layer.update()` right after it, so the **frame range** follows too (the resolution and frame rate follow either way):

```
blender -b shot.blend --python-expr "import bpy; bpy.context.scene.camera = bpy.data.objects['Camera_CloseUp']; bpy.context.view_layer.update()" -a
```

# 🧡 Blender Compatibility
- **Active Camera Settings** was developed in **Blender 5.3** and works with **Blender 4.2 or newer**.

# 📥 Download & Install
There are two ways to install **Active Camera Settings**. Pick the one you like best:

<details>
<summary><b>🧩 Get Extensions (inside Blender)</b></summary>
<br>

**Active Camera Settings** is available from [my own extensions repository](https://danilodelucio.github.io/blender-extensions/). Add it to Blender once and install right from **Get Extensions**:

- Go to _Edit → Preferences → Get Extensions_;
- Open the **Repositories** menu (top right) and click **+ → Add Remote Repository**;
- Paste this URL:
  ```
  https://danilodelucio.github.io/blender-extensions/index.json
  ```
- Tick **Check for Updates on Startup** and click **Create**;
- Search for **Active Camera Settings** and click **Install**.

<img width="372" height="266" alt="image" src="https://github.com/user-attachments/assets/0c5301d7-7126-4c9d-93f7-b0fbbfedd74d" />
<img width="394" height="247" alt="image" src="https://github.com/user-attachments/assets/e55182d0-8db3-4f4c-bf22-493be2027119" />

> _This is the recommended way: Blender will let you know when a new version is out, and you can update it from the same place. Adding the repository installs nothing by itself, it only makes my add-ons available to search and install._

</details>

<details>
<summary><b>📦 Download Zip</b></summary>
<br>

- ⬇️ [**Download Active Camera Settings**](https://github.com/danilodelucio/Blender_Active_Camera_Settings/releases/download/v0.1.0/Blender_Active_Camera_Settings-0.1.0.zip);
- In Blender, go to _Edit → Preferences → Add-ons_;
- Click the **⌄** menu at the top right and choose **Install from Disk...**;
- Select the `.zip` you downloaded (no need to unzip it).

> _Installed this way, Blender won't update it for you. Come back here for new versions, or switch to **Get Extensions** to get updates automatically._

</details>

Now open the **Output** properties tab and look for the **Active Camera** box above _Format_.

<img width="460" height="265" alt="image" src="https://github.com/user-attachments/assets/615cd5c3-48ae-4d99-b452-c0bf4d05ce95" />

Enjoy!

# 📜 License

**Active Camera Settings** is free and open source, released under the [GNU GPL v3](LICENSE) (the same license as Blender itself), and you can use it for personal **and commercial** projects, at no cost.

# ☕ Support me!

![Supporters Page](https://danilodelucio.com/wp-content/uploads/2025/12/supporter-badges.jpg)

## Enjoying this tool?
Support me with a coffee on my [Supporters](https://www.danilodelucio.com/supporters) page — get a badge and join the wall of supporters! 😎

You can also ⭐ _star this repository_ ⭐ — it helps a lot with visibility and motivates me to keep developing tools for VFX.

Sharing this project or sending me a positive message would help me in the same way.

# Cheers! 🥂
