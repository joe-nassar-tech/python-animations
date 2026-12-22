"""A scrolling, syntax-colored view of the Python used in each shot."""
import inspect
import keyword
from pathlib import Path
import re
import textwrap

from ascii_light import WIDTH, HEIGHT, font, pygame, smooth
from brass import glass_radius, Hourglass, Engraving
from evergreen import branches, Spruce, spiral, star
from magic import Vortex
from winter import moon, cottage, chapel
from drawing import stroke


def excerpt(function, anchor, count):
    """Read a few lines of the local file, preserving the editor's line numbers."""
    raw, first = inspect.getsourcelines(function)
    lines = textwrap.dedent("".join(raw)).splitlines()
    offset = next((i for i, line in enumerate(lines) if anchor in line), 0)
    for i, line in enumerate(lines[offset:offset+count], first+offset):
        if line.strip() and not line.strip().startswith(("#", '"""')):
            for part, snippet in enumerate(textwrap.wrap(line, width=59, subsequent_indent="        ")):
                yield (None if part else i), snippet


def colorize(word, following):
    if keyword.iskeyword(word):
        return "#ecabd5"
    if word[0].isdigit() or word[0] in "'\"":
        return "#ffca72"
    if word in ("self", "np", "math", "phase", "time"):
        return "#94c3ff"
    if following == "(":
        return "#76e5ba"
    if word.isupper():
        return "#ffd992"
    return "#dee6ec"


class Terminal:
    """Only draw the four rows in view. Each worker can seek to any frame."""
    top = 1504
    spacing = 35
    bg = "#04090e"

    def __init__(self, camera, scene, frame, credits, duration):
        self.face = font(25, bold=False)
        self.small = font(22, bold=False)
        self.rows, self.cues = [], []
        # Match the excerpt to the brush currently moving on screen.
        for start, fn, anchor, lines in (
            (0, glass_radius, "def glass_radius", 5),
            (1.24, Hourglass.gild, "rim =", 2),
            (2.57, Hourglass.gild, "helix =", 3),
            (3.94, stroke, "gain =", 2),
            (4.66, moon, "r = 49", 3),
            (5.43, cottage, "def cottage", 4),
            (7.08, chapel, "def chapel", 4),
            (8.46, scene, "self.village.draw", 3),
            (9.79, camera, "def camera", 4),
            (11.56, Vortex.flow, "lane =", 3),
            (12.82, branches, "for level in", 5),
            (14.84, spiral, "def spiral", 4),
            (15.92, Spruce.garland, "progress =", 4),
            (17.32, star, "def star", 4),
            (18.65, Spruce.treetop, "star(canvas, phase", 2),
            (19.4, Engraving, "text =", 4),
            (20.86, Engraving.write, "progress =", 3),
            (22.38, scene, "typesetter = ", 4),
            (24.02, frame, "def frame", 5),
        ):
            self.cues.append((start, len(self.rows), Path(inspect.getfile(fn)).name))
            for number, code in excerpt(fn, anchor, lines):
                self.rows.append(self.row(number, code))
        self.cues.append((duration-.23, len(self.rows), ""))
        self.plate = pygame.Surface((WIDTH, HEIGHT-self.top))
        self.plate.fill(self.bg)
        pygame.draw.line(self.plate, "#353736", (54, 0), (WIDTH-54, 0), 2)
        self.plate.blit(font(26).render("$", True, "#ffcc72"), (53, 21))
        command = "python animate_hourglass.py --render"
        self.plate.blit(self.small.render(command, True, "#8eecd1"), (86, 23))
        pygame.draw.line(self.plate, "#18252b", (54, 229), (WIDTH-54, 229), 1)
        anchors = {"midleft": 54, "center": WIDTH//2, "midright": WIDTH-54}
        for text, (align, x) in zip(credits, anchors.items()):
            ink = self.small.render(text, True, "#e0c295")
            rect = ink.get_rect()
            setattr(rect, align, (x, 263))
            self.plate.blit(ink, rect)

    def row(self, number, code):
        strip = pygame.Surface((WIDTH, self.spacing))
        strip.fill(self.bg)
        if number:
            strip.blit(self.small.render(f"{number:3}", True, "#688091"), (47, 2))
        x = 116
        for match in re.finditer(r'''"[^"]*"|'[^']*'|\w+|\s+|[^\s\w]''', code):
            word = match.group()
            if not word.isspace():
                color = colorize(word, code[match.end():match.end()+1])
                strip.blit(self.face.render(word, True, color), (x, 0))
            x += self.face.size(word)[0]
        return strip, x

    def draw(self, canvas, seconds, index, frames):
        panel = self.plate.copy()
        cue = max(i for i, row in enumerate(self.cues[:-1]) if seconds >= row[0])
        start, first, filename = self.cues[cue]
        end, stop, _ = self.cues[cue+1]
        # The first shot already has a few lines on screen.
        first = min(4, stop-1) if cue == 0 else first
        cursor = first+(stop-first)*(seconds-start)/(end-start)
        position = min(cursor, len(self.rows)-.0001)
        row = int(position)
        fraction = position-row
        scroll = round(self.spacing*smooth(.0, .27, fraction))
        panel.set_clip((0, 68, WIDTH, 4*self.spacing))
        for i in range(max(0, row-4), row+1):
            strip, x = self.rows[i]
            y = 68+(i-row+4)*self.spacing-scroll
            if i == row:
                x = round(116+(x-116)*smooth(.15, .92, fraction))
                panel.blit(strip, (0, y), (0, 0, x, self.spacing))
                if int(seconds*5) % 4 or fraction < .92:
                    pygame.draw.rect(panel, "#ffd481", (x+4, y+4, 11, 23))
            else:
                panel.blit(strip, (0, y))
        panel.set_clip(None)
        file_label = self.small.render(filename, True, "#87a8bd")
        panel.blit(file_label, file_label.get_rect(midright=(893, 38)))
        progress = (index+1)/frames
        counter = font(23).render(f"{int(progress*100):3}%", True, "#ffce7a")
        panel.blit(counter, counter.get_rect(midright=(WIDTH-54, 38)))
        pygame.draw.line(panel, "#f3bb68", (54, 0), (54+round((WIDTH-108)*progress), 0), 3)
        canvas.blit(panel, (0, self.top))
