"""Render the independent bouquet study and its synchronized Python listing."""

from pathlib import Path
import io
import keyword
import subprocess
import textwrap
import tokenize

import pygame
import bouquet
from studio import Studio

ROOT = Path(__file__).resolve().parent
FPS = 60
# Playback seconds, drawing clock, instantaneous speed. Smoothly brake
# into the first petals and accelerate through the denser floral layers.
PHASES = (
    (0, 0, 3.6),
    (1.2, 3.7, 2.1),
    (3.4, 7.1, 1.24),
    (6.2, 10.4, 1.12),
    (10.6, 16.3, 1.35),
    (14.5, 20.9, 1.16),
    (19, bouquet.WRAP, 1),
)
DURATION = 15
TIMELINE_LENGTH = PHASES[-1][0] + bouquet.FINISH - bouquet.WRAP + 0.35


def drawing_clock(seconds):
    """Cubic Hermite interpolation keeps the camera, strokes and code together."""
    seconds *= TIMELINE_LENGTH / DURATION
    for (a, x, u), (b, y, v) in zip(PHASES, PHASES[1:]):
        if seconds < b:
            t = (seconds - a) / (b - a)
            return (x + (y - x) * t**2 * (3 - 2*t)
                    + (b - a) * t * (1 - t) * (u * (1 - t) - v * t))
    return bouquet.WRAP + seconds - PHASES[-1][0]
WIDTH, HEIGHT = 1080, 1920


def passages():
    # Select by source landmarks so the printed line numbers remain accurate.
    lines = Path(bouquet.__file__).read_text().splitlines()
    sections = [
        (0.2, "def stem", 2),
        (1.5, "def leaf", 2),
        (3.4, "for i in range(5)", 3),
        (4.6, "def petal", 4),
        (6.8, "for k in reversed", 5),
        (9.5, "# Spiral bands", 5),
        (12.0, "def surface", 5),
        (15.1, "for layer, count", 6),
        (18.1, "def petal", 4),
        (20.6, "self.rose(178", 4),
        (23.4, "if bud:", 3),
        (25.0, "self.violet(410", 1),
        (bouquet.WRAP, "WRAP = 26", 3),
        (27.6, "self.wrapper(True)", 1),
        (28.65, "def ribbon", 2),
        (bouquet.TIE, "self.ribbon()", 1),
        (30.42, "# Anyone can buy", 1),
    ]
    for i, (start, anchor, count) in enumerate(sections):
        first = next(n for n, line in enumerate(lines) if anchor in line)
        snippet = textwrap.dedent("\n".join(lines[first : first + count]))
        pieces = []
        for n, line in enumerate(snippet.splitlines(), first + 1):
            if not line.strip():
                continue
            chunks = textwrap.wrap(
                line,
                width=55,
                subsequent_indent="    ",
                break_long_words=False,
                replace_whitespace=False,
            )
            for j, part in enumerate(chunks):
                pieces.append((str(n) if j == 0 else "", part, line.startswith("#")))
        end = sections[i + 1][0] if i + 1 < len(sections) else bouquet.FINISH - 0.6
        total = sum(len(s) for _, s, _ in pieces)
        for number, line, comment in pieces:
            duration = (end - sections[i][0]) * len(line) / total
            yield start, duration, number, line, comment
            start += duration


def syntax(line, comment):
    if comment:
        return ["#eac384"] * len(line)
    palette = ["#c9c3d2"] * len(line)
    try:
        for t in tokenize.generate_tokens(io.StringIO(line).readline):
            x, y = t.start[1], t.end[1]
            if t.type == tokenize.NUMBER:
                color = "#ffb375"
            elif t.type == tokenize.NAME:
                if keyword.iskeyword(t.string):
                    color = "#ff88bc"
                elif t.string.isupper():
                    color = "#e2c27b"
                elif line[y:].startswith("("):
                    color = "#9cdabe"
                else:
                    color = "#d9c8f6"
            else:
                continue
            palette[x:y] = [color] * (y - x)
    except (IndentationError, tokenize.TokenError):
        pass  # A displayed fragment can end mid-expression.
    return palette


class Terminal:
    def __init__(self):
        face = pygame.font.match_font("dejavusansmono,monospace")
        self.font = pygame.font.Font(face, 25)
        self.small = pygame.font.Font(face, 22)
        self.cell = self.font.size("0")[0]
        self.bar = pygame.Surface((WIDTH, 231))
        self.bar.fill("#09080e")
        for word, x, color in [
            ("Joe Nassar", 60, "#fff0e6"),
            ("joenassar.info", 368, "#d8c5d3"),
            ("@joe-nassar-tech", 702, "#d8c5d3"),
        ]:
            self.bar.blit(self.small.render(word, True, color), (x, 16))
        pygame.draw.line(self.bar, "#60364b", (60, 57), (985, 57), 2)
        self.rows = []
        for start, duration, n, line, comment in passages():
            row = pygame.Surface((940, 35))
            row.fill("#09080e")
            row.blit(self.small.render(n.rjust(3), True, "#94768f"), (0, 4))
            for i, (ch, color) in enumerate(zip(line, syntax(line, comment))):
                row.blit(self.font.render(ch, True, color), (62 + i * self.cell, 2))
            self.rows.append((start, duration, row, len(line)))

    def draw(self, image, time):
        if time <= 0.2:
            return
        panel = self.bar.copy()
        index = max(i for i, row in enumerate(self.rows) if row[0] <= time)
        step = min(1, (time - self.rows[index][0]) / min(0.19, self.rows[index][1]))
        scroll = max(0, index - 4 + step * step * (3 - 2 * step))
        # Keep the closing two-line comment above the caption overlay.
        lift = min(1, max(0, (time - 30.42) / 0.85))
        scroll += lift * lift * (3 - 2 * lift)
        panel.set_clip((0, 66, 1060, 159))
        for i in range(max(0, index - 6), index + 1):
            start, duration, row, count = self.rows[i]
            length = min(count, int(count * (time - start) / duration))
            w = 62 + self.cell * length
            y = round(68 + 37 * (i - scroll))
            panel.blit(row, (56, y), (0, 0, w, 35))
            if i == index and (time < bouquet.FINISH - 0.6 or int(time * 2) % 2):
                pygame.draw.rect(panel, "#f8bd78", (57 + w, y + 5, 3, 24))
        panel.set_alpha(min(255, int(255 * (time - 0.2) / 0.48)))
        image.blit(panel, (0, 1374))


def render():
    studio = Studio()
    terminal = Terminal()
    folder = ROOT / "renders"
    folder.mkdir(exist_ok=True)
    movie = folder / "botanical_bouquet.mp4"
    temp = movie.with_suffix(".partial.mp4")
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1080x1920",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-c:v",
        "libx264",
        "-threads",
        "4",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-color_primaries",
        "bt709",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-movflags",
        "+faststart",
        str(temp),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as process:
        for i in range(round(FPS * DURATION)):
            if i % FPS == 0:
                print(f"{i // FPS:02d} / {DURATION} s", flush=True)
            t = drawing_clock(i / FPS)
            frame = studio.frame(t)
            terminal.draw(frame, t)
            process.stdin.write(pygame.image.tobytes(frame, "RGB"))
    if process.returncode:
        raise RuntimeError("FFmpeg did not complete the preview")
    temp.replace(movie)


if __name__ == "__main__":
    render()
