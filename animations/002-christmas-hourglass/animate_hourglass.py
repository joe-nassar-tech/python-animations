"""Play the Christmas Hourglass, or use --render to export the PNG and Reel."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import chain
import multiprocessing
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import time

from christmas_hourglass import (
    ChristmasHourglass, WIDTH, HEIGHT, FPS, FRAMES, POSTER, SECONDS, DISPLAY_NAME,
)
import music_box
import pygame

MOVIE = Path(__file__).with_suffix(".mp4")
SIZE = WIDTH, HEIGHT
_scene = None


def initialize():
    global _scene
    _scene = ChristmasHourglass()


def pixels(index):
    image = _scene.cover() if index is None else _scene.frame(index)
    return pygame.image.tobytes(image, "RGB")


def render(jobs=3, silent=False):
    """Stream ordered frames to FFmpeg, keeping only a few frames in memory."""
    print(f"Rendering {FRAMES} frames with {jobs} worker(s)...", flush=True)
    with TemporaryDirectory(prefix=".hourglass-", dir=MOVIE.parent) as directory:
        folder = Path(directory)
        video = folder/MOVIE.name
        poster = folder/POSTER.name
        cmd = ["ffmpeg", "-v", "error", "-xerror", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-"]
        if not silent:
            track = folder/"music_box.wav"
            music_box.save(track)
            cmd += ["-i", track, "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-threads", "4",
                "-maxrate", "15M", "-bufsize", "16M", "-vf", "scale=out_color_matrix=bt709",
                "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                "-color_trc", "bt709", "-movflags", "+faststart",
                "-metadata", "title=The Christmas Hourglass — When Time Becomes Magic",
                "-metadata", f"artist={DISPLAY_NAME}", video]
        start = time.monotonic()
        with ProcessPoolExecutor(max_workers=jobs, initializer=initialize,
                                 mp_context=multiprocessing.get_context("spawn")) as pool:
            frames = pool.map(pixels, chain([None], range(FRAMES)), buffersize=2*jobs)
            cover = pygame.image.frombytes(next(frames), SIZE, "RGB")
            pygame.image.save(cover, str(poster))
            with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
                for i, frame in enumerate(frames):
                    encoder.stdin.write(frame)
                    if (i+1) % FPS == 0:
                        elapsed = time.monotonic()-start
                        print(f"{i+1}/{FRAMES} frames in {elapsed:.1f}s", flush=True)
        if encoder.returncode:
            raise SystemExit(encoder.returncode)
        # Don't replace either working file if the render failed.
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", video, "-f", "null", "-"],
                       check=True)
        video.replace(MOVIE)
        poster.replace(POSTER)
    print(f"Saved {POSTER.name} and {MOVIE.name}")


def music():
    try:
        pygame.mixer.init(frequency=music_box.RATE, size=-16, channels=2, buffer=512)
    except pygame.error:
        return None
    audio = subprocess.run(["ffmpeg", "-v", "error", "-i", MOVIE, "-map", "0:a:0",
                            "-ac", "2", "-ar", str(music_box.RATE), "-f", "s16le", "-"],
                           capture_output=True)
    if audio.returncode == 0 and audio.stdout:
        return pygame.mixer.Sound(buffer=audio.stdout[:SECONDS*music_box.RATE*4])


def play(mute=False):
    pygame.display.init()
    desktop = pygame.display.get_desktop_sizes()[0]
    scale = min(.9*desktop[0]/WIDTH, .88*desktop[1]/HEIGHT, 1)
    size = tuple(round(n*scale) for n in SIZE)
    window = pygame.display.set_mode(size)
    pygame.display.set_caption("The Christmas Hourglass  |  Space replay  |  M sound  |  Esc close")
    sound = music()
    if sound:
        sound.set_volume(0 if mute else 1)
    cmd = ["ffmpeg", "-v", "error", "-stream_loop", "-1", "-i", MOVIE, "-an",
           "-vf", f"scale={size[0]}:{size[1]}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    byte_count = size[0]*size[1]*3
    while True:
        with subprocess.Popen(cmd, stdout=subprocess.PIPE) as decoder:
            try:
                index = 0
                while True:
                    replay = False
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            return
                        if event.type == pygame.KEYDOWN:
                            if event.key == pygame.K_ESCAPE:
                                return
                            if event.key == pygame.K_SPACE:
                                replay = True
                            if event.key == pygame.K_m and sound:
                                mute = not mute
                                sound.set_volume(0 if mute else 1)
                    if replay:
                        break
                    frame = decoder.stdout.read(byte_count)
                    if len(frame) != byte_count:
                        raise SystemExit("Could not decode the MP4. Rebuild it with --render.")
                    if index == 0:
                        start = time.monotonic()
                        if sound:
                            sound.play(loops=-1)
                    window.blit(pygame.image.frombuffer(frame, size, "RGB"), (0, 0))
                    pygame.display.flip()
                    index += 1
                    time.sleep(max(0, start+index/FPS-time.monotonic()))
            finally:
                if sound:
                    sound.stop()
                decoder.kill()
                decoder.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true", help="Rebuild the cover and video, then exit")
    parser.add_argument("--jobs", type=int, default=min(3, os.cpu_count() or 1),
                        help="Number of rendering workers. Use 1 to conserve memory.")
    parser.add_argument("--silent", action="store_true", help="Mute playback or omit music when exporting")
    args = parser.parse_args()
    if not shutil.which("ffmpeg"):
        parser.error("FFmpeg is required. See SETUP.md in the project root.")
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")
    if args.render or not MOVIE.exists():
        render(args.jobs, args.silent)
    if not args.render:
        try:
            play(args.silent)
        finally:
            pygame.quit()


if __name__ == "__main__":
    main()
