# The Tiny Christmas Island

**003** · Joe Nassar · [@joe.nassar.404](https://www.instagram.com/joe.nassar.404/) · [joenassar.info](https://joenassar.info)

[Watch the Reel](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/003-tiny-christmas-island/animate_island.mp4) · [Open the cover](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/003-tiny-christmas-island/tiny_christmas_island.png) · [Animation library](../../README.md)

<a href="https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/003-tiny-christmas-island/tiny_christmas_island.png"><img src="https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/003-tiny-christmas-island/tiny_christmas_island.png" width="360" alt="A tiny Santa, a sparkling fir and a snowy island inside a glass globe on a walnut base"></a>

A bell chimes as a snowflake lands. Two threads of light trace a floating island, a fir unfolds and Santa walks through the snow with a sack over his shoulder. Follow the star from his mitten to the treetop. The music falls silent for half a second before the lights come on.

The **22-second loop** contains 660 frames at 30 fps. The portrait MP4 is 1080 × 1920 (9:16), with H.264 video and stereo AAC audio. Python builds the models and animates the scene. OpenGL draws the geometry and lighting, NumPy synthesizes the score, and the terminal shows lines from the Python files used for each shot.

The terminal and credits leave 456 pixels clear at the bottom for captions and 152 pixels on the right for Reel controls. To adjust the placement, edit `TOP` and `LEFT` in [terminal.py](terminal.py).

## Play the Reel

The first local run renders the video before playback. Later runs reuse the saved file.

On a phone, open the [MP4](https://raw.githubusercontent.com/joe-nassar-tech/python-animations/a0289617bbd47ef4ab34e3d7efc7b0bd580ad529/animations/003-tiny-christmas-island/animate_island.mp4). If GitHub shows a file preview, choose **Download raw file**.

On a computer, follow the [one-time setup guide](../../SETUP.md). If you have an older installation, [update the project packages](../../SETUP.md#render-your-changes) to install ModernGL. Run the command for your system from the **project root**, the folder containing `requirements.txt`.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe animations/003-tiny-christmas-island/animate_island.py
```

**macOS or Linux**

```bash
.venv/bin/python animations/003-tiny-christmas-island/animate_island.py
```

The player loops the saved MP4. Press **Space** to start over, **M** to mute or restore sound, and **Esc** to close. If the video is missing, the player renders it first.

## Preview a single frame

Drawing a frame needs **OpenGL 3.3** and the included [shaders](shaders/) folder. On Linux the renderer uses EGL. The title and terminal use installed fonts, with DejaVu Serif and DejaVu Sans Mono preferred. The gold lettering on the base is drawn from curves in Python.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe animations/003-tiny-christmas-island/tiny_christmas_island.py --frame 390
```

**macOS or Linux**

```bash
.venv/bin/python animations/003-tiny-christmas-island/tiny_christmas_island.py --frame 390
```

Open `island-frame-390.png` in this folder to see Santa wave. Pick any frame from **0 to 659**. Omit `--frame 390` to replace the title cover instead.

| Frame | Time | Look for | Edit |
| --- | --- | --- | --- |
| 0 | 0 s | Six arms of the falling crystal | [island.py](island.py) |
| 117 | 3.9 s | Light tracing the floating shore | [island.py](island.py) |
| 243 | 8.1 s | Staggered branches and ornaments | [fir.py](fir.py) |
| 390 | 13 s | Santa’s mitten, glasses and footprints | [santa.py](santa.py) |
| 444 | 14.8 s | The spinning star and its trail | [magic.py](magic.py) |
| 465 | 15.5 s | The star landing and the start of the rest | [score.py](score.py) |
| 501 | 16.7 s | Warm light on the snow | [shaders/toy.frag](shaders/toy.frag) |
| 567 | 18.9 s | The pen writing *Joyeux Noël* | [globe.py](globe.py) |
| 591 | 19.7 s | Glass reflections and the finished inscription | [shaders/lens.frag](shaders/lens.frag) |
| 621 | 20.7 s | Swirling snow before the loop resets | [magic.py](magic.py) |

**Try a small change.** In [fir.py](fir.py), replace the first color in `LIGHTS` with `"40dfff"`. Preview frame 501 to see icy blue bulbs among the gold ones. Rebuild the movie to see them in motion.

## Rebuild the Reel

Close the player and save copies of any exports you want to keep. This command replaces `animate_island.mp4` and `tiny_christmas_island.png` after a successful render. It includes the music automatically.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe animations/003-tiny-christmas-island/animate_island.py --render
```

**macOS or Linux**

```bash
.venv/bin/python animations/003-tiny-christmas-island/animate_island.py --render
```

Append `--silent` to export without sound. The terminal prints the graphics device and progress every 30 frames. The star toss and snowstorm take more time because Python samples several moments per frame to smooth the motion.

## How the loop works

- [tiny_christmas_island.py](tiny_christmas_island.py) moves the camera and times the scene. Under the whiteout, it switches back to the original sky and crystal.
- [geometry.py](geometry.py) defines reusable 3D shapes. [renderer.py](renderer.py) sends them to the graphics device and combines shadows, glass reflections and glow.
- [terminal.py](terminal.py) reads source excerpts with `inspect` and draws them after motion blur. [cover.py](cover.py) adds the separate title and evergreen sprigs.
- [animate_island.py](animate_island.py) compares the opening and closing frames pixel by pixel before compression, then checks that FFmpeg can decode the complete export.
