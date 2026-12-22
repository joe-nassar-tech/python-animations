"""Animate luminous_peonies.py. Run once with --render to rebuild the movie."""
import argparse
import copy
import inspect
import keyword
import math
import multiprocessing
import os
from pathlib import Path
import re
import subprocess
import textwrap
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
import pygame
import luminous_peonies as art


MOVIE = Path(__file__).with_suffix(".mp4")
FPS, SECONDS = 30, 15
FRAMES = FPS * SECONDS
# Indexed in the artwork's order: top, left, lower right.
START = np.array([1.72, 1.25, .89])
DURATION = np.array([1.72, 1.59, 1.47])
ease = art.smoothstep


class Animation:
    def __init__(self):
        pygame.font.init()
        self.painter = art.Painter(art.WIDTH, art.HEIGHT)
        self.base = self.painter.scene
        self.scene = self.painter.scene = copy.copy(self.base)
        self.scene.greenery = copy.copy(self.base.greenery)
        self.scene.threads = copy.copy(self.base.threads)
        self.centers = np.array([f.center for f in self.base.flowers], np.float32)
        self.centers += np.array([f.shift for f in self.base.flowers], np.float32)

    def frame(self, index):
        t = index / FPS
        scene, base = self.scene, self.base
        self.painter.scene = scene
        if index == FRAMES-1:
            self.painter.scene = base
            self.painter.bloom_percent = self.painter.glow_percent = 100
            return self.painter.draw()
        # Settle gently into the exact still pose on the last frame.
        motion = ease(0, 1.8, t) * ease((FRAMES-1)/FPS, 12.6, t)
        phase = art.TAU * t / 10
        offsets = np.arange(len(START)) * .74
        sway = motion * np.column_stack((13*np.sin(phase+offsets),
                                         3*np.sin(2*phase+offsets)))
        bloom = np.clip((t-START)/DURATION, 0, 1)
        scene.flowers = []
        for i, amount in enumerate(bloom):
            if amount <= 0:
                continue
            original = base.flowers[i]
            flower = (copy.copy(original) if amount == 1 else
                      art.Flower(i, scene.k, float(amount)))
            flower.shift = original.shift + sway[i]
            flower.lean += .035*motion*math.sin(phase+offsets[i])
            flower.swirl += .8*motion*math.sin(2*phase+offsets[i])
            flower.glow += .085*motion*math.sin(3*phase+offsets[i])
            scene.flowers.append(flower)

        # Each stem reaches its own blossom just as the bud appears.
        def grow(points, owner):
            y = points[:, 1]
            tip = 1340 + (self.centers[:, 1]-1380)*ease(0, START, t)
            visible = ease(-12, 18, y-tip[owner])
            bend = ease(1300, self.centers[owner, 1], y)
            return (points + sway[owner]*bend[:, None]).astype(points.dtype), visible

        green, source = scene.greenery, base.greenery
        green.place, light = grow(source.place, source.owner)
        green.color = source.color * light.astype(np.float32)[:, None]
        green.riser_place, light = grow(source.riser_place, source.riser_owner)
        green.riser_weight = source.riser_weight * light.astype(np.float32)

        threads, source = scene.threads, base.threads
        owner = source.owner
        release = ease(.25, 1, bloom)[owner]
        local = source.place - self.centers[owner]
        wave = phase*2 + local[:, 1]*.022 + local[:, 0]*.013
        drift = motion*np.column_stack((5*np.sin(wave), 3*np.cos(wave)))
        threads.place = (source.place + sway[owner] + drift
                         - .78*(1-release[:, None])*local).astype(source.place.dtype)
        gain = release**2 * (1 + .38*motion*np.cos(wave))
        threads.weight = source.weight * gain.astype(np.float32)
        # Finish the current cycle instead of rewinding the sparkles at the end.
        settle = ease(12.6, (FRAMES-1)/FPS, t)
        twinkle = 4*phase*(1-settle) + 6*art.TAU*settle
        scene.sparkle_light = ((.5 + .5*np.cos(base.sparkle_phase + twinkle))**7
                               * ease(1.65, 3.65, t))
        x, y = base.mist_grid
        scene.mist = art.mist(x, y, art.SMOKE_ANGLE + (phase-art.TAU)*motion)
        scene.mist *= ease(.38, 1.75, t + (y-930)/690)[..., None]
        self.painter.bloom_percent = round(100*bloom.mean())
        self.painter.glow_percent = round(100*ease(.4, 3.4, t))
        return self.painter.draw()


class SourceTerminal:
    """Scroll real excerpts from the animation beneath the flowers."""
    height = 280
    background = "#09080e"

    def __init__(self):
        pygame.font.init()
        face = pygame.font.match_font("dejavusansmono,monospace")
        self.font = pygame.font.Font(face, 24)
        self.header = pygame.Surface((art.WIDTH, self.height))
        self.header.fill(self.background)
        self.panel = self.header.copy()
        self.rows = []
        self.label(art.DISPLAY_NAME, 42, 10, "#ffe6ef")
        self.label(art.WEBSITE, 398, 10, "#e3cad9")
        self.label(art.INSTAGRAM, 828, 10, "#e3cad9")
        pygame.draw.line(self.header, "#583347", (42, 52), (1038, 52), 2)
        self.label("$", 42, 64, "#ff97c1")
        self.label(f"python {Path(__file__).name} --render", 78, 64, "#a5e1c4")
        lines, first = inspect.getsourcelines(Animation.frame)
        for offset, line in enumerate(textwrap.dedent("".join(lines)).splitlines()):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            for part, segment in enumerate(textwrap.wrap(
                    line, width=66, subsequent_indent="        ", break_long_words=False)):
                self.rows.append(self.code_row(first + offset if not part else None, segment))
            if line.strip() == "scene.flowers.append(flower)":
                break

    def label(self, text, x, y, color):
        self.header.blit(self.font.render(text, True, color), (x, y))

    def code_row(self, number, segment):
        row = pygame.Surface((art.WIDTH, 32))
        row.fill(self.background)
        if number:
            row.blit(self.font.render(f"{number:3}", True, "#977d94"), (30, 0))
        x = 100
        for token in re.findall(r"\w+|\s+|[^\w\s]+", segment):
            color = "#e8dfea"
            if keyword.iskeyword(token):
                color = "#ff91be"
            elif token.isnumeric():
                color = "#ffca90"
            elif token in ("art", "np", "math", "self"):
                color = "#a8c8ff"
            elif token in ("frame", "Flower", "ease", "bloom"):
                color = "#98e0ce"
            if not token.isspace():
                row.blit(self.font.render(token, True, color), (x, 0))
            x += self.font.size(token)[0]
        return row

    def draw(self, index):
        self.panel.blit(self.header, (0, 0))
        counter = f"frame {index+1:03}/{FRAMES}"
        self.panel.blit(self.font.render(counter, True, "#ffaccf"), (854, 64))
        # Pause on whole lines between short, eased scrolls.
        position = (len(self.rows)-5) * index / (FRAMES-1)
        step = int(position)
        scroll = round(32 * (step + ease(.23, .84, position-step)))
        first, shift = divmod(scroll, 32)
        self.panel.set_clip((0, 108, art.WIDTH, 160))
        for i, row in enumerate(self.rows[first:first+6]):
            visible = 32-shift if i == 0 else shift if i == 5 else 32
            row.set_alpha(round(255 * ease(10, 32, visible)))
            self.panel.blit(row, (0, 108 + 32*i - shift))
        self.panel.set_clip(None)
        return self.panel


def init_worker():
    global animation
    if animation is None:
        # Spawned workers start with a fresh interpreter on Windows and macOS.
        animation = Animation()
        return
    # Each process needs its own file position for font glyph reads.
    painter = animation.painter
    painter.hud_font = art.load_font(max(11, round(art.HUD_SIZE * painter.k)))


def render_frame(index):
    surface = animation.frame(index)
    pixels = pygame.image.tobytes(surface, "RGB")
    if index == FRAMES-1:
        still = Path(art.__file__).with_suffix(".png")
        if still.exists():
            match = pixels == pygame.image.tobytes(pygame.image.load(still), "RGB")
            print("Uncompressed final frame matches original PNG:", match, flush=True)
    return pixels


animation = None


def render(jobs, audio):
    import sys

    global animation
    context = multiprocessing.get_context("fork" if sys.platform == "linux" else "spawn")
    if context.get_start_method() == "fork":
        animation = Animation()
    terminal = SourceTerminal()
    # Concurrent exports must never share an encoder's output file.
    temp = MOVIE.with_suffix(f".{os.getpid()}.partial.mp4")
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo",
           "-pix_fmt", "rgb24", "-s", f"{art.WIDTH}x{art.HEIGHT}",
           "-r", str(FPS), "-i", "-"]
    if audio:
        cmd += ["-i", audio, "-map", "0:v", "-map", "1:a:0", "-c:a", "copy"]
    cmd += ["-t", str(SECONDS), "-c:v", "libx264", "-threads", "3",
            "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", temp]
    with context.Pool(jobs, initializer=init_worker) as pool:
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
            for i, pixels in enumerate(pool.imap(render_frame, range(FRAMES))):
                # Compose after the artwork comparison so the PNG stays independent.
                encoder.stdin.write(memoryview(pixels)[:art.WIDTH*(art.HEIGHT-terminal.height)*3])
                encoder.stdin.write(pygame.image.tobytes(terminal.draw(i), "RGB"))
                if (i+1) % FPS == 0:
                    print(f"{i+1}/{FRAMES} frames", flush=True)
    if encoder.returncode:
        raise SystemExit(encoder.returncode)
    temp.replace(MOVIE)


def soundtrack():
    """Load the short movie soundtrack once, including for Space replays."""
    try:
        pygame.mixer.init(frequency=44100, size=-16, channels=2)
    except pygame.error:
        return None
    pcm = subprocess.run([
        "ffmpeg", "-loglevel", "error", "-i", MOVIE,
        "-map", "0:a:0",
        "-t", str(SECONDS), "-ac", "2", "-ar", "44100", "-f", "s16le", "-"
    ], capture_output=True)
    return pygame.mixer.Sound(buffer=pcm.stdout) if pcm.returncode == 0 else None


def play():
    pygame.display.init()
    w, h = pygame.display.get_desktop_sizes()[0]
    scale = min(w*.95/art.WIDTH, h*.88/art.HEIGHT, 1)
    size = round(art.WIDTH*scale), round(art.HEIGHT*scale)
    window = pygame.display.set_mode(size)
    pygame.display.set_caption("Peonies | Space to replay | Esc to quit")
    sound = soundtrack()
    cmd = ["ffmpeg", "-loglevel", "error", "-i", MOVIE, "-an",
           "-vf", f"scale={size[0]}:{size[1]}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    while True:
        with subprocess.Popen(cmd, stdout=subprocess.PIPE) as decoder:
            try:
                for i in range(FRAMES):
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                            return
                        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                            break
                    else:
                        data = decoder.stdout.read(size[0]*size[1]*3)
                        if len(data) != size[0]*size[1]*3:
                            raise RuntimeError("Incomplete video")
                        if i == 0:
                            start = time.monotonic()
                            if sound:
                                sound.play()
                        window.blit(pygame.image.frombuffer(data, size, "RGB"), (0, 0))
                        pygame.display.flip()
                        time.sleep(max(0, start+(i+1)/FPS-time.monotonic()))
                        continue
                    break
            finally:
                if sound:
                    sound.stop()
                decoder.kill()
                decoder.wait()


if __name__ == "__main__":
    import shutil

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true", help="Export the MP4 and exit")
    parser.add_argument("--audio", help="Copy AAC audio from a reference video")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    if not shutil.which("ffmpeg"):
        parser.error("Install FFmpeg, reopen your terminal and run ffmpeg -version. See SETUP.md.")
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")
    if args.render or not MOVIE.exists():
        render(args.jobs, args.audio)
    if not args.render:
        play()
