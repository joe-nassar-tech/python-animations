# The Christmas Hourglass — When Time Becomes Magic

**002** · Joe Nassar · [@joe.nassar.404](https://www.instagram.com/joe.nassar.404/) · [joenassar.info](https://joenassar.info)

[Watch the Reel](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/002-christmas-hourglass/animate_hourglass.mp4) · [Download the Reel cover](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/002-christmas-hourglass/christmas_hourglass.png) · [Animation library](../../README.md)

<a href="https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/002-christmas-hourglass/christmas_hourglass.png"><img src="https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/002-christmas-hourglass/christmas_hourglass.png" width="360" alt="An inverted village spills starlight through a golden hourglass onto a decorated Christmas tree"></a>

Four sparks trace the glass. Golden pillars meet at the rubies, cottages light up under a crescent moon, and a shooting star reaches the church at midnight. Watch what happens when the hourglass turns.

Python draws each frame from geometry, particles and printable characters. The scrolling terminal shows excerpts from the local source files, complete with line numbers. The music and sound effects come from NumPy.

## Play the Reel

The first local run renders the video before playback. Later runs reuse the saved file.

Open the MP4 in a video player, or follow the [Python and FFmpeg setup guide](../../SETUP.md) and run the command for your system from the **project root**.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe animations/002-christmas-hourglass/animate_hourglass.py
```

**macOS or Linux**

```bash
.venv/bin/python animations/002-christmas-hourglass/animate_hourglass.py
```

Press **Space** to replay, **M** to mute or restore the music, and **Esc** to close. If the MP4 is missing, the player renders it before opening the window.

## Preview a single frame

Use this shortcut to check edits without encoding a video. Frame 258 shows the upright village. Try 330 for the turn, 552 for the star, 625 for the engraving or 750 for the finished piece.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe animations/002-christmas-hourglass/christmas_hourglass.py --frame 258
```

**macOS or Linux**

```bash
.venv/bin/python animations/002-christmas-hourglass/christmas_hourglass.py --frame 258
```

Choose any frame from 0 to 779. The script writes a file such as `hourglass-frame-258.png` beside the code, leaving the cover and movie untouched. Omit `--frame 258` to rebuild only the title cover, `christmas_hourglass.png`.

## Rebuild the Reel

Close the player first. The following command replaces the MP4 and PNG in this folder. Save copies of any versions you want to keep.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe animations/002-christmas-hourglass/animate_hourglass.py --render
```

**macOS or Linux**

```bash
.venv/bin/python animations/002-christmas-hourglass/animate_hourglass.py --render
```

- **Video** · 26 seconds, 780 frames, 1080 × 1920 (9:16), 30 fps, H.264 with stereo AAC audio.
- **Cover** · A separate 1080 × 1920 PNG with a gold title and the complete scene. The artwork and title also fit a centered 3:4 crop.
- **Options** · Append `--silent` for an export without audio or `--jobs 1` to reduce memory use.
- **Fonts** · The renderer uses installed fonts. Install DejaVu Serif and DejaVu Sans Mono to match the included artwork closely.

## Inside the hourglass

| File | What to explore |
| --- | --- |
| [christmas_hourglass.py](christmas_hourglass.py) | Times the two close-ups, 180° turn and final wide shot. |
| [drawing.py](drawing.py) | Samples each pen path at equal distances and releases sparks behind the moving tip. |
| [terminal.py](terminal.py) | Reads the drawing functions with `inspect`, colors the code and scrolls it under the matching shot. |
| [cover.py](cover.py) | Bevels the gold title and places the snow crystal and credits. |
| [ascii_light.py](ascii_light.py) | Compares the light in each small cell to the strokes of printable characters, then adds a soft glow. |
| [brass.py](brass.py) | Shapes the pillars with a radius profile, engraves the two elliptical bands, and bends the glass along Bézier curves. |
| [winter.py](winter.py) | Builds the cottages, church, crescent moon, snowy pines, and aurora before the upper scene is inverted. |
| [evergreen.py](evergreen.py) | Rotates the 3D tree and uses depth to hide needles and ornaments behind closer branches. |
| [magic.py](magic.py) | Rotates a single ice-crystal arm six times and guides particles along spirals through the neck. |
| [music_box.py](music_box.py) | Synthesizes the waltz, bells and the stereo sweep heard during the turn. |
| [animate_hourglass.py](animate_hourglass.py) | Sends frames to FFmpeg in order and plays the exported movie. |

**Try a small change.** Edit the colors in `LIGHTS` in [evergreen.py](evergreen.py), render a single still to check your palette, then rebuild the Reel. Frame 552 is a good place to check the ornaments.
