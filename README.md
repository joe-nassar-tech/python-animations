# Python Animations

**Joe Nassar** · [Instagram @joe.nassar.404](https://www.instagram.com/joe.nassar.404/) · [joenassar.info](https://joenassar.info)

Seen the flowers on Instagram? Watch the full animation, run it on your computer, or explore the Python code that opens each petal.

[Download the video](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/main/animations/001-luminous-peonies/animate_peonies.mp4) · [Download the project ZIP](https://github.com/joe-nassar-tech/python-animations/archive/refs/heads/main.zip) · [Set up Python and FFmpeg](SETUP.md)

## Animation library

| No. | Animation | Duration | Format | Files |
| --- | --- | --- | --- | --- |
| 001 | [Luminous Peonies](animations/001-luminous-peonies/) | 15 s | 1080 × 1920 · 30 fps | [MP4](animations/001-luminous-peonies/animate_peonies.mp4) · [PNG](animations/001-luminous-peonies/luminous_peonies.png) · [Source](animations/001-luminous-peonies/animate_peonies.py) |

<a href="animations/001-luminous-peonies/luminous_peonies.png"><img src="animations/001-luminous-peonies/luminous_peonies.png" width="270" alt="Three glowing pink peonies drawn with tiny text characters on black"></a>

## Run Luminous Peonies

**On your phone**, open the video link above. No installation is needed.

**On a computer**, follow the [one-time setup guide](SETUP.md) for Windows, macOS, or Linux. Then open a terminal in the folder containing this README and run the command for your system.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe animations/001-luminous-peonies/animate_peonies.py
```

**macOS or Linux**

```bash
.venv/bin/python animations/001-luminous-peonies/animate_peonies.py
```

The player loops the included MP4. Press **Space** to start over or **Esc** to close it.

## How the Python files work together

Open an animation’s folder to find its Python scripts. The filenames vary by animation. Here’s how to choose which file to run or edit, using Luminous Peonies as an example.

| Script | What it does | Luminous Peonies example |
| --- | --- | --- |
| Artwork | Draws the scene and saves a PNG. Edit this file to change shapes, colors, lighting, or texture. | [`luminous_peonies.py`](animations/001-luminous-peonies/luminous_peonies.py) |
| Animation | Plays the MP4. With `--render`, it updates the scene frame by frame and exports a new video. Edit this file to change motion, timing, or the scrolling terminal. | [`animate_peonies.py`](animations/001-luminous-peonies/animate_peonies.py) |

**Keep both scripts in the same folder.** The animation script imports the artwork script and calls it to draw each frame. You can run the animation directly without generating the PNG first.

**Try a small change.** In `animate_peonies.py`, change `START` to `np.array([.89, 1.25, 1.72])` to open the top flower first. [Render a new video](SETUP.md#render-your-changes) to see the difference. Playing the saved movie alone won't show edits to the code.
