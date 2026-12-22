"""Play The Tiny Christmas Island or use --render to build the cover and Reel."""
import argparse
import os
import shutil
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

import score
from tiny_christmas_island import (
    AUTHOR,
    FPS,
    FRAMES,
    HEIGHT,
    POSTER,
    SECONDS,
    TITLE,
    WIDTH,
    Renderer,
    picture,
)

MOVIE = Path(__file__).with_suffix(".mp4")
SIZE = WIDTH, HEIGHT


def render(silent=False):
    """Keep one GL context alive across frames. Write new files only on success."""
    renderer = Renderer(2.)
    print(f"Rendering {TITLE} on {renderer.ctx.info['GL_RENDERER']}", flush=True)
    with TemporaryDirectory(prefix=".island-", dir=MOVIE.parent) as directory:
        folder = Path(directory)
        video = folder/MOVIE.name
        poster = folder/POSTER.name
        pygame.image.save(picture(renderer, 19.8, cover=True), str(poster))
        cmd = ["ffmpeg", "-v", "error", "-xerror", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-"]
        if not silent:
            track = folder/"score.wav"
            score.save(track, SECONDS)
            cmd += ["-i", track, "-c:a", "aac", "-b:a", "192k"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "15", "-threads", "4",
                "-maxrate", "16M", "-bufsize", "20M", "-vf", "scale=out_color_matrix=bt709",
                "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                "-color_trc", "bt709", "-movflags", "+faststart",
                "-metadata", f"title={TITLE}", "-metadata", f"artist={AUTHOR}", video]
        start = time.monotonic()
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
            for i in range(FRAMES):
                pixels = pygame.image.tobytes(picture(renderer, i/FPS), "RGB")
                if i == 0:
                    opening = pixels
                if i == FRAMES-1 and pixels != opening:
                    raise RuntimeError("The loop no longer ends on its first frame.")
                encoder.stdin.write(pixels)
                if (i+1) % FPS == 0:
                    elapsed = time.monotonic()-start
                    print(f"{i+1}/{FRAMES} frames in {elapsed:.1f}s", flush=True)
        if encoder.returncode:
            raise SystemExit(encoder.returncode)
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", video, "-f", "null", "-"],
                       check=True)
        video.replace(MOVIE)
        poster.replace(POSTER)
    print(f"Saved {POSTER.name} and {MOVIE.name}")


def music():
    try:
        pygame.mixer.init(frequency=score.RATE, size=-16, channels=2, buffer=512)
    except pygame.error:
        return None
    audio = subprocess.run(["ffmpeg", "-v", "error", "-i", MOVIE, "-map", "0:a:0",
                            "-ac", "2", "-ar", str(score.RATE), "-f", "s16le", "-"],
                           capture_output=True, check=False)
    if audio.returncode == 0 and audio.stdout:
        return pygame.mixer.Sound(buffer=audio.stdout[:SECONDS*score.RATE*4])


def play(mute=False):
    pygame.display.init()
    desktop = pygame.display.get_desktop_sizes()[0]
    scale = min(.9*desktop[0]/WIDTH, .88*desktop[1]/HEIGHT, 1)
    size = tuple(round(n*scale) for n in SIZE)
    window = pygame.display.set_mode(size)
    pygame.display.set_caption(f"{TITLE}  |  Space replay  |  M sound  |  Esc close")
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
    parser.add_argument("--silent", action="store_true", help="Mute playback or omit music when exporting")
    args = parser.parse_args()
    if not shutil.which("ffmpeg"):
        parser.error("FFmpeg is required. See SETUP.md in the project root.")
    if args.render or not MOVIE.exists():
        render(args.silent)
    if not args.render:
        try:
            play(args.silent)
        finally:
            pygame.quit()


if __name__ == "__main__":
    main()
