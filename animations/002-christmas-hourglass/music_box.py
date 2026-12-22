"""An original thirteen-bar winter waltz synthesized with NumPy. No samples."""
import math
import wave

import numpy as np

RATE = 48000
BAR = 2
TAU = math.tau

# Bass, four upper voices, and the celesta melody in (eighth note, MIDI note) pairs.
SCORE = (
    (38, (57, 62, 66, 69), ((0, 78), (2, 81), (3, 76), (5, 74))),
    (37, (57, 61, 64, 69), ((0, 73), (2, 76), (4, 81), (5, 78))),
    (31, (55, 59, 62, 69), ((0, 79), (1, 78), (2, 74), (4, 71))),
    (33, (55, 57, 61, 64), ((0, 76), (3, 74), (4, 73))),
    (38, (54, 57, 62, 66), ((0, 74), (2, 76), (4, 78), (5, 81))),
    (37, (57, 61, 64, 69), ((0, 88), (2, 85), (4, 81))),
    (35, (54, 59, 62, 66), ((0, 83), (2, 78), (3, 76), (5, 74))),
    (33, (55, 57, 61, 64), ((0, 73), (1, 76), (2, 79), (4, 81))),
    (35, (54, 59, 62, 69), ((0, 78), (2, 81), (3, 83), (4, 86), (5, 85))),
    (31, (55, 59, 62, 66), ((0, 91), (2, 86), (3, 83), (5, 81))),
    (33, (55, 57, 61, 64), ((0, 79), (2, 76), (3, 73), (5, 76))),
    (38, (54, 57, 62, 66), ((0, 74), (2, 81), (3, 86))),
    (38, (57, 62, 66, 69), ((0, 90), (1, 86), (3, 81))),
)
SECONDS = BAR * len(SCORE)


def score():
    out = np.zeros((RATE*SECONDS, 2), dtype=np.float64)
    rng = np.random.default_rng(1225)

    def play(start, key, gain, pan, voice):
        length = {"bell": 2.8, "harp": 1.6, "bow": 3.15, "bass": 2.16}[voice]
        t = np.arange(round(length*RATE)) / RATE
        a = TAU * 440 * 2**((key-69)/12) * t
        if voice == "bow":
            wavelet = np.zeros_like(t)
            for partial, volume in ((1, 1), (2, .28), (3, .19), (4, .08), (5, .04)):
                wobble = .075*np.sin(TAU*4.6*t + rng.uniform(0, TAU))
                wavelet += volume*np.sin(partial*(a+wobble)+rng.uniform(0, TAU))
                wavelet += volume*.7*np.sin(partial*a*1.003+rng.uniform(0, TAU))
            wavelet *= np.minimum(1, t/.7)*np.minimum(1, (length-t)/1.0)
        elif voice == "bass":
            wavelet = (np.sin(a) + .27*np.sin(2*a) + .19*np.sin(3*a))
            wavelet *= (1-np.exp(-t*13))*np.exp(-t*1.49)
        elif voice == "harp":
            wavelet = np.sin(a)+.29*np.sin(2*a)*np.exp(-t*8)+.14*np.sin(3*a)
            wavelet *= (1-np.exp(-t*120))*np.exp(-t*3.6)
        else:
            # Slightly inharmonic upper partials give the struck metal its attack.
            wavelet = np.sin(a)*np.exp(-2.4*t)+.26*np.sin(1.002*a)*np.exp(-2.9*t)
            wavelet += .32*np.sin(a*.5)*np.exp(-3.9*t)
            wavelet += .235*np.sin(a*2.004)*np.exp(-5.3*t)
            wavelet += .099*np.sin(a*3.926)*np.exp(-9*t)
            wavelet += .043*np.sin(a*5.42)*np.exp(-14*t)
            wavelet *= 1-np.exp(-t*285)
        wavelet *= gain*np.minimum(1, (length-t)*12)
        stereo = wavelet[:, None]*[math.sqrt(1-pan), math.sqrt(1+pan)]
        # Fold every tail into the beginning instead of cutting it at the seam.
        at = round(start*RATE) % len(out)
        n = min(len(out)-at, len(t))
        out[at:at+n] += stereo[:n]
        out[:len(t)-n] += stereo[n:]

    for bar, (bass, chord, melody) in enumerate(SCORE):
        start = bar*BAR
        play(start, bass, .33, 0, "bass")
        play(start, bass+12, .13, -.12, "harp")
        for i, note in enumerate(chord):
            play(start-.44, note, .051, (-1)**i*.54, "bow")
        for tick, voice in enumerate((0, 2, 1, 3, 2, 1)):
            play(start+tick*BAR/6, chord[voice], .103 if tick in (2, 4) else .072,
                 .48*math.sin(tick+bar), "harp")
        for tick, note in melody:
            play(start+tick*BAR/6, note, .242 if tick == 0 else .178,
                 .19*math.sin(bar+tick), "bell")
        if bar in (0, 1, 3, 4, 6, 8, 10):
            for i, note in enumerate(chord[::-1]):
                play(start+1.62+i*.076, note+24, .04, -.65+.39*i, "bell")

    # The four pen tips strike the gold. A lower pair of bells marks midnight.
    for t, note, pan in ((1.12, 90, -.33), (2.27, 88, .38), (3.83, 93, 0),
                         (5.49, 86, -.58), (9.38, 69, .19), (9.54, 81, .19),
                         (12.57, 90, 0), (18.0, 95, 0), (21.86, 93, .52)):
        play(t, note, .095 if t != 9.38 else .24, pan, "bell")
    for start, run in (
        (10.68, (61, 64, 69, 73, 76, 81, 85, 88, 93)),
        (14.31, (57, 61, 64, 69, 73, 76, 79)),
        (17.31, (71, 74, 78, 81, 83, 86, 90, 95)),
        (21.33, (69, 73, 76, 81, 85, 88)),
    ):
        for i, note in enumerate(run):
            play(start+i*.081, note, .07, -.65+1.3*i/len(run), "harp")

    # Filtered air sweeps from left to right as the caps pass the horizontal.
    span = 2*RATE
    t = np.arange(span)/span
    noise = rng.normal(0, 1, span+168)
    sums = np.cumsum(noise)
    air = (sums[36:36+span]-sums[:span])/6-(sums[160:160+span]-sums[:span])/26.67
    air *= .043*np.sin(np.pi*t)**3
    out[10*RATE:12*RATE] += air[:, None]*np.column_stack((1-t, t))

    # Short stereo reflections, then a diffuse decaying tail. All taps wrap.
    dry = out.copy()
    for i, delay in enumerate((.036, .064, .099, .158, .234, .334, .501, .667, 1.0)):
        out += np.roll(dry[:, ::-1], round(delay*RATE), axis=0)*(.113*.87**i)
    for delay in (.093, .137, .209, .293, .379):
        out += .21*np.roll(out[:, ::-1], round(delay*RATE), axis=0)
    out = np.tanh(.85*out)
    return (out*(19600/np.max(np.abs(out)))).astype("<i2")


def save(path):
    with wave.open(str(path), "wb") as wav:
        wav.setparams((2, 2, RATE, RATE*SECONDS, "NONE", "not compressed"))
        wav.writeframes(score().tobytes())
