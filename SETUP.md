# Set up Python Animations

[Back to the animation library](README.md)

These steps are for running or editing the code on a computer. To watch on a phone, choose an MP4 in the [animation library](README.md#animation-library).

## 1. Download and open the project

1. [Download the ZIP](https://github.com/joe-nassar-tech/python-animations/archive/refs/heads/main.zip) and extract it. Keep the files together.
2. Open the extracted folder, usually called `python-animations-main`. You should see `README.md`, `requirements.txt`, and `animations`.
3. On Windows, right-click inside the folder and choose **Open in Terminal**. On macOS or Linux, open Terminal, type `cd ` with a trailing space, drag the folder into the window, and press Enter.

If you already use Git, you can clone the project instead.

```bash
git clone https://github.com/joe-nassar-tech/python-animations.git
cd python-animations
```

## 2. Install the tools

Use **64-bit Python 3.14** and **FFmpeg**. The player uses FFmpeg to read video and audio. Exporting also needs FFmpeg's `libx264` encoder. The Python packages are pinned in [requirements.txt](requirements.txt). You don't need to install them globally.

Choose your operating system below. If you install new tools, reopen the terminal in the project folder before checking their versions.

### Windows

Install Python 3.14 from [Python for Windows](https://www.python.org/downloads/windows/). Include the Python launcher if prompted. In PowerShell, install FFmpeg with Windows Package Manager.

```powershell
winget install --id Gyan.FFmpeg -e
```

If you don't have `winget`, choose a Windows build from [FFmpeg downloads](https://ffmpeg.org/download.html), extract it, and add the folder containing `ffmpeg.exe` to your user PATH.

Open a fresh PowerShell window in the project folder and run one command at a time.

```powershell
py -3.14 --version
ffmpeg -version
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe animations/001-luminous-peonies/animate_peonies.py
```

### macOS

With [Homebrew](https://brew.sh/) installed, run the following command.

```bash
brew install python@3.14 ffmpeg
```

Continue to [Create the environment](#create-the-environment).

### Linux

On Ubuntu or Debian, install FFmpeg, DejaVu fonts and the graphics libraries for the island.

```bash
sudo apt update
sudo apt install ffmpeg fonts-dejavu-core libegl1 libgl1-mesa-dri
```

If your distribution provides Python 3.14, install `python3.14` and `python3.14-venv` through its package manager. Otherwise, use a Python version manager such as [uv](https://docs.astral.sh/uv/getting-started/installation/) and run `uv python install 3.14`. Keep your system Python in place.

### Create the environment

On **macOS and Linux**, run these commands from the project folder.

```bash
python3.14 --version
ffmpeg -version
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
.venv/bin/python animations/001-luminous-peonies/animate_peonies.py
```

## 3. Check playback

Python should report `3.14.x`, and `pip check` should report no broken requirements. A window should play a 15-second loop with three pink peonies and a scrolling code panel. **Space** replays the movie. **Esc** closes the window.

The same environment runs [The Christmas Hourglass](animations/002-christmas-hourglass/README.md) and [The Tiny Christmas Island](animations/003-tiny-christmas-island/README.md). Next time, choose one of the [playback commands](README.md#play-an-animation). Using the Python executable inside `.venv` selects the correct packages without activating the environment.

## Render your changes

For **003 · The Tiny Christmas Island**, [preview one frame](animations/003-tiny-christmas-island/README.md#preview-a-single-frame) before you [rebuild the Reel](animations/003-tiny-christmas-island/README.md#rebuild-the-reel). Drawing the 3D scene requires an OpenGL 3.3 context. Linux uses EGL. Playing the included MP4 skips 3D rendering.

If you set up this project before the island was added, install the updated packages from the project root.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS or Linux**

```bash
.venv/bin/python -m pip install -r requirements.txt
```

For **002 · The Christmas Hourglass**, follow the [hourglass export instructions](animations/002-christmas-hourglass/README.md#rebuild-the-reel). The renderer draws a separate cover and synthesizes the music in Python. You can also [preview a single frame](animations/002-christmas-hourglass/README.md#preview-a-single-frame) before exporting the full 26 seconds.

### 001 · Luminous Peonies

Close the player first. **Rendering replaces the MP4 in the animation folder.** Save a separate copy if you want to keep the original. The commands below reuse its soundtrack and use two workers to limit memory use. Rendering all 450 frames can take several minutes. Allow time for the 3D models to load before the first progress message.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe animations/001-luminous-peonies/animate_peonies.py --render --jobs 2 --audio animations/001-luminous-peonies/animate_peonies.mp4
```

**macOS or Linux**

```bash
.venv/bin/python animations/001-luminous-peonies/animate_peonies.py --render --jobs 2 --audio animations/001-luminous-peonies/animate_peonies.mp4
```

- For a silent video, omit `--audio` and the path after it. If the MP4 is missing, the normal playback command renders a silent video before opening the player.
- For your own soundtrack, replace the audio path with a file containing an AAC audio track.
- For the still image, use the playback command with `luminous_peonies.py` in place of `animate_peonies.py`. It replaces the PNG and opens a preview. Fonts can change the appearance of the letters between computers.

## Troubleshooting

| What you see | What to try |
| --- | --- |
| Python or FFmpeg command not found | Reopen the terminal and check the version commands. On Windows, try `python --version` if `py` is missing. If it reports 3.14, use `python -m venv .venv`. |
| Cannot find `requirements.txt` | Run `dir` on Windows or `ls` on macOS and Linux. Open the folder containing that file. |
| No module named `pygame`, `numpy` or `moderngl` | Repeat the installation command using the Python executable inside `.venv`. The package named `pygame-ce` supplies the `pygame` import. |
| Unknown encoder `libx264` | Install an FFmpeg build with H.264 encoding support. |
| OpenGL 3.3 unavailable | Update the graphics driver and try the island preview from a local desktop. On Ubuntu or Debian, check that `libegl1` and `libgl1-mesa-dri` are installed. You can still open the included MP4. |
| Rendering runs out of memory | Close other memory-intensive applications. For 001 and 002, add `--jobs 1`. |
| No window appears | Use a desktop session with a display. The player needs a graphical window. |
| The video looks the same after editing | Run the render command, wait for it to finish, then reopen the player. The peonies have 450 frames, the hourglass has 780 and the island has 660. |
