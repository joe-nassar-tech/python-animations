# 004 · Botanical Bouquet

[Joe Nassar](https://joenassar.info) · [GitHub @joe-nassar-tech](https://github.com/joe-nassar-tech) · [Instagram @joe.nassar.404](https://www.instagram.com/joe.nassar.404/) · [Animation library](../../README.md)

Four sunflowers bloom among crimson roses and lavender sprigs. The newspaper folds around the stems and a red ribbon ties itself. Each sunflower has 532 seeds arranged at the golden angle. Python generates the geometry, the printed paper and the code display from scratch.

## Render the bouquet

Follow the [setup guide](../../SETUP.md) to install 64-bit Python 3.14, the [pinned packages](../../requirements.txt) and FFmpeg with the libx264 encoder. The renderer needs OpenGL 3.3 with 4× multisampling. Install DejaVu Serif and DejaVu Sans Mono to match the paper and terminal lettering.

From the repository root, run either command. The still is a quick way to check the graphics driver before rendering all 900 frames.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe animations/004-botanical-bouquet/studio.py
.\.venv\Scripts\python.exe animations/004-botanical-bouquet/animate.py
```

**Linux or macOS**

```sh
.venv/bin/python animations/004-botanical-bouquet/studio.py
.venv/bin/python animations/004-botanical-bouquet/animate.py
```

Both commands save files in `animations/004-botanical-bouquet/renders/`. Open them in an image viewer or video player. Running the same command again replaces its output.

| File | Contents |
| --- | --- |
| `botanical_bouquet.png` | 2160 × 3840 artwork without the terminal |
| `botanical_bouquet.mp4` | 15 seconds at 1080 × 1920, 60 fps, silent H.264 with synchronized Python excerpts |

## Customize the drawing

- [bouquet.py](bouquet.py) defines the flowers, leaves, folded sheets and ribbon. Start with the calls to `self.sunflower` to change the size or position of a bloom.
- [studio.py](studio.py) shades the petals and veins, draws the newspaper lettering and moves the camera. The same geometry supplies both exports.
- [animate.py](animate.py) controls the pace. Set `DURATION` to change the total length or edit `PHASES` to adjust the speed of individual blooms. The terminal finds excerpts in `bouquet.py` by matching text. Update the corresponding entry in `passages()` when renaming a displayed function.
