"""The Christmas Hourglass — When Time Becomes Magic.

Run this file to draw the Reel cover or pass --frame for an animation still.
"""
import argparse
import math
from pathlib import Path

from ascii_light import ASCII, WIDTH, HEIGHT, CX, CY, TAU, field, smooth, pygame
from brass import Hourglass
from evergreen import Spruce
from magic import Night, Vortex, clock_face
from music_box import SECONDS
from terminal import Terminal
from winter import Village

FPS = 30
FRAMES = FPS*SECONDS
POSTER = Path(__file__).with_suffix(".png")
CREDITS = ("Joe Nassar", "joenassar.info", "@joe.nassar.404")
DISPLAY_NAME = CREDITS[0]


def camera(seconds):
    """Push in for the two miniatures and draw back for the turn."""
    turn = smooth(9.94, 12.04, seconds)
    angle = 180*(1-turn)
    village = smooth(3.91, 5.05, seconds)*smooth(9.99, 8.91, seconds)
    tree = smooth(12.08, 13.16, seconds)*smooth(19.68, 18.61, seconds)
    base = smooth(18.61, 19.68, seconds)*smooth(22.88, 21.75, seconds)
    focus = village+tree
    opening = 1-smooth(.02, 1.42, seconds)
    # Allow the full diagonal of the brass to pass between the sides of the Reel.
    zoom = .831-.327*abs(math.sin(math.radians(angle)))**.71
    zoom += 1.135*opening+.472*focus+.349*base
    center = 750-426*focus-393*base
    return angle, zoom, center, focus+base


def project(canvas, instrument, angle, scale, center):
    """Move only the hourglass. The sky and terminal stay upright."""
    if 0 < angle < 180:
        # Supersample the rotating glyphs to preserve the fine engraved edges.
        turned = pygame.transform.rotozoom(instrument, angle, 2*scale)
        size = tuple(n//2 for n in turned.get_size())
        image = pygame.transform.smoothscale(turned, size)
    else:
        size = 2*round(CX*scale), 2*round(CY*scale)
        image = pygame.transform.smoothscale(instrument, size)
        if angle == 180:
            image = pygame.transform.flip(image, True, True)
    rect = image.get_rect(center=(CX, round(center)))
    canvas.blit(image, rect, special_flags=pygame.BLEND_RGB_MAX)


class ChristmasHourglass:
    def __init__(self):
        self.night = Night()
        self.village = Village()
        self.spruce = Spruce()
        self.glass = Hourglass()
        self.vortex = Vortex()
        self.type = ASCII()
        self.sky = ASCII(WIDTH, Terminal.top)
        self.terminal = Terminal(camera, self.draw, self.frame, CREDITS, SECONDS)

    def draw(self, seconds, cover=False):
        phase = (seconds-18)*TAU/16
        angle, zoom, center, focus = camera(seconds)
        if cover:
            angle, zoom, center, focus = 0, .722, 1068, 0
        sky = self.night.draw(phase, HEIGHT if cover else Terminal.top, focus)
        clock_face(sky, seconds, math.radians(angle), center)
        stage = field(WIDTH, HEIGHT)
        energy = smooth(11.39, 12.7, seconds)
        if energy:
            self.vortex.galaxy(stage, phase+.35, front=False)
            stage *= energy
        upper = lower = None
        if seconds >= 4:
            upper = self.village.draw(phase, seconds)
        if seconds >= 12:
            lower = self.spruce.draw(phase, seconds)
        self.glass.mount(stage, upper, lower, phase, seconds)
        if energy:
            lights = stage if energy == 1 else field(WIDTH, HEIGHT)
            self.vortex.galaxy(lights, phase+.35, front=True)
            self.vortex.flow(lights, phase)
            if energy < 1:
                stage += lights*energy

        output = pygame.Surface((WIDTH, HEIGHT))
        typesetter = self.type if cover else self.sky
        output.blit(typesetter.draw(sky), (0, 0))
        project(output, self.type.draw(stage), angle, zoom, center)
        return output

    def frame(self, index):
        seconds = index/FPS
        canvas = self.draw(seconds)
        self.terminal.draw(canvas, seconds, index, FRAMES)
        return canvas

    def cover(self):
        from cover import title
        canvas = self.draw(22.86, cover=True)
        title(canvas, CREDITS)
        return canvas


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frame", type=int, help=f"Frame number from 0 to {FRAMES-1}")
    args = parser.parse_args()
    artwork = ChristmasHourglass()
    if args.frame is None:
        result, path = artwork.cover(), POSTER
    elif 0 <= args.frame < FRAMES:
        result = artwork.frame(args.frame)
        path = POSTER.with_name(f"hourglass-frame-{args.frame:03}.png")
    else:
        parser.error(f"--frame must be in the range 0 to {FRAMES-1}")
    pygame.image.save(result, str(path))
    print(f"Saved {path}")
