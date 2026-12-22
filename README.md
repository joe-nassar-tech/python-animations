# Python Animations

**Joe Nassar** · [Instagram @joe.nassar.404](https://www.instagram.com/joe.nassar.404/) · [joenassar.info](https://joenassar.info)

Seen one of these animations on Instagram? Watch the full Reel, explore the artwork, or run the Python code on your computer.

[Download the project ZIP](https://github.com/joe-nassar-tech/python-animations/archive/refs/heads/main.zip) · [Set up Python and FFmpeg](SETUP.md)

## Botanical Bouquet · 004

Four sunflowers open among crimson roses and lavender sprigs. Newspaper folds around the stems, then a satin bow ties itself. The terminal types the Python that draws each part.

[Set up the environment](SETUP.md), then run these commands from the repository root with the virtual environment active.

```sh
python animations/004-botanical-bouquet/studio.py
python animations/004-botanical-bouquet/animate.py
```

Open `animations/004-botanical-bouquet/renders/` for the finished PNG and silent MP4. [Explore the math and adjust the timing](animations/004-botanical-bouquet/README.md).

## Animation library

<a href="animations/004-botanical-bouquet/"><img src="docs/gallery/botanical-bouquet.webp" width="200" alt="Botanical Bouquet with four golden sunflowers, crimson roses, lavender flowers and a red bow"></a>
<a href="https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/003-tiny-christmas-island/tiny_christmas_island.png"><img src="https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/003-tiny-christmas-island/tiny_christmas_island.png" width="200" alt="Santa waves beside a glowing tree in a snow globe with Joyeux Noël in gold"></a>
<a href="https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/002-christmas-hourglass/christmas_hourglass.png"><img src="https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/002-christmas-hourglass/christmas_hourglass.png" width="200" alt="A gold hourglass with an inverted winter village and a glowing Christmas tree"></a>
<a href="https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/001-luminous-peonies/luminous_peonies.png"><img src="https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/001-luminous-peonies/luminous_peonies.png" width="200" alt="Three glowing pink peonies drawn with tiny text characters on black"></a>

| No. | Animation | Duration | Format | Files |
| --- | --- | --- | --- | --- |
| 004 | [Botanical Bouquet](animations/004-botanical-bouquet/) | 15 s | 1080 × 1920 · 60 fps | [Render guide](animations/004-botanical-bouquet/README.md) · [Source](animations/004-botanical-bouquet/bouquet.py) |
| 003 | [The Tiny Christmas Island](animations/003-tiny-christmas-island/) | 22 s | 1080 × 1920 · 30 fps | [MP4](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/003-tiny-christmas-island/animate_island.mp4) · [Cover](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/003-tiny-christmas-island/tiny_christmas_island.png) · [Source](animations/003-tiny-christmas-island/tiny_christmas_island.py) |
| 002 | [The Christmas Hourglass](animations/002-christmas-hourglass/) | 26 s | 1080 × 1920 · 30 fps | [MP4](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/002-christmas-hourglass/animate_hourglass.mp4) · [Cover](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/002-christmas-hourglass/christmas_hourglass.png) · [Source](animations/002-christmas-hourglass/christmas_hourglass.py) |
| 001 | [Luminous Peonies](animations/001-luminous-peonies/) | 15 s | 1080 × 1920 · 30 fps | [MP4](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/001-luminous-peonies/animate_peonies.mp4) · [PNG](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/001-luminous-peonies/luminous_peonies.png) · [Source](animations/001-luminous-peonies/animate_peonies.py) |

**The Tiny Christmas Island** · One snowflake draws an island. Santa brings the last ornament. Watch his mitten and listen for the half second of silence as the star lands. [Explore the 3D scene, the Python terminal and the score](animations/003-tiny-christmas-island/README.md).

**The Christmas Hourglass — When Time Becomes Magic** · Watch the glass and gold frame draw themselves around a snowy village. At midnight, the hourglass turns and a Christmas tree grows from a falling spark. The terminal beneath the scene scrolls through the Python behind each shot. [Explore the drawing, code and music](animations/002-christmas-hourglass/README.md).

## Play animations 001–003

Open an archived MP4 above or follow the [setup guide](SETUP.md) and choose a command below. The first run renders the movie locally and can take several minutes. Subsequent runs play the saved movie.

**Windows PowerShell** · Run one line at a time.

```powershell
.\.venv\Scripts\python.exe animations/003-tiny-christmas-island/animate_island.py
.\.venv\Scripts\python.exe animations/002-christmas-hourglass/animate_hourglass.py
.\.venv\Scripts\python.exe animations/001-luminous-peonies/animate_peonies.py
```

**macOS or Linux** · Run one line at a time.

```bash
.venv/bin/python animations/003-tiny-christmas-island/animate_island.py
.venv/bin/python animations/002-christmas-hourglass/animate_hourglass.py
.venv/bin/python animations/001-luminous-peonies/animate_peonies.py
```

The player loops the local MP4. Press **Space** to start over or **Esc** to close it. In both Christmas animations, press **M** to toggle the music.

## How the Python files work together

Open an animation’s folder to find its Python scripts. The filenames vary by animation. Here’s how to choose which file to run or edit, using Luminous Peonies as an example.

| Script | What it does | Luminous Peonies example |
| --- | --- | --- |
| Artwork | Draws the scene and saves a PNG. Edit this file to change shapes, colors, lighting, or texture. | [`luminous_peonies.py`](animations/001-luminous-peonies/luminous_peonies.py) |
| Animation | Plays the MP4. With `--render`, it updates the scene frame by frame and exports a new video. In Luminous Peonies, this file also controls timing and the scrolling terminal. | [`animate_peonies.py`](animations/001-luminous-peonies/animate_peonies.py) |

**Keep each animation’s files together.** The animation script imports the artwork script and calls it to draw each frame. You can run the animation directly without generating the PNG first.

For The Tiny Christmas Island, [preview a single frame](animations/003-tiny-christmas-island/README.md#preview-a-single-frame) to try a new light color or see how the tree grows. Keep the `shaders` folder beside the Python scripts.

For The Christmas Hourglass, the [source guide](animations/002-christmas-hourglass/README.md#inside-the-hourglass) shows where to edit the drawing, camera, terminal and music. [Preview one frame](animations/002-christmas-hourglass/README.md#preview-a-single-frame) to check your changes before rendering all 780 frames.

**Try a small change.** In `animate_peonies.py`, change `START` to `np.array([.89, 1.25, 1.72])` to open the top flower first. [Render a new video](SETUP.md#render-your-changes) to see the difference. Playing the saved movie alone won't show edits to the code.
