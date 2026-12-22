"""Snowfall in D • an original miniature for celesta, pizzicato and strings.

Frequencies use MIDI note numbers. All sound, including the footsteps and
wind, is synthesized here. The empty half second is part of the score.
"""
import wave
from math import pi, sin, tau

import numpy as np

from fir import LIGHTS_ON, ornament_time
from island import IMPACT
from magic import CATCH
from santa import STEP, THROW, WALK

RATE = 48000


class Score:
    def __init__(self, seconds):
        self.mix = np.zeros((seconds*RATE, 2))
        self.rng = np.random.default_rng(2412)

    def add(self, at, signal, pan):
        start = round(at*RATE)
        n = min(len(signal), len(self.mix)-start)
        self.mix[start:start+n] += signal[:n, None]*np.sqrt((1-pan, 1+pan))

    def note(self, at, pitch, volume, voice="celesta", pan=0., duration=1.45):
        t = np.arange(round(duration*RATE))/RATE
        f = 440*2**((pitch-69)/12)
        phase = tau*f*t
        sound = np.zeros_like(t)
        if voice == "strings":
            # Three players with independent bow phase, tuning and vibrato.
            for detune in (.9977, 1., 1.0026):
                vibrato = .17*np.sin(tau*self.rng.uniform(4.3, 5.1)*t)
                phi = phase*detune+vibrato+self.rng.uniform(0, tau)
                for n, weight in enumerate((.66, .187, .114, .07, .042, .022, .019), 1):
                    sound += weight*np.sin(n*phi)
            sound *= np.sin(pi*t/duration)**1.45
        elif voice == "plucked":
            # A short pitch bend on the attack makes each string feel plucked.
            phi = phase-.21*np.exp(-32*t)
            sound = np.sin(phi)+.39*np.sin(2*phi)+.18*np.sin(3*phi)+.073*np.sin(4*phi)
            sound *= (1-np.exp(-190*t))*np.exp(-5.1*t)
        elif voice == "bell":
            for ratio, weight, decay in (
                (.5, .29, 1.75), (1., .81, 1.13), (1.002, .31, 1.52),
                (2.009, .22, 2.8), (2.686, .119, 3.8), (3.98, .065, 7.),
                (5.32, .041, 11.), (7.07, .026, 16.),
            ):
                sound += weight*np.sin(phase*ratio)*np.exp(-decay*t)
            sound *= 1-np.exp(-288*t)
        else:
            sound = np.sin(phase)*np.exp(-3.25*t)
            sound += .24*np.sin(phase*.5)*np.exp(-4.5*t)
            sound += .19*np.sin(phase*2.003)*np.exp(-9.5*t)
            sound += .165*np.sin(phase*3.08)*np.exp(-14*t)
            sound += .055*np.sin(phase*5.41)*np.exp(-21*t)
            sound *= 1-np.exp(-175*t)
        self.add(at, volume*sound*np.minimum(1., (duration-t)*11.), pan)

    def chord(self, at, duration, notes, gain):
        for i, key in enumerate(notes):
            self.note(at, key, gain, "strings", (-1)**i*(.26+.075*i), duration)

    def wind(self, at, length, gain, width, pan=0.):
        """Difference of two moving averages makes a soft band of noise."""
        n = round(RATE*length)
        samples = self.rng.standard_normal(n+width*5).cumsum()
        low = (samples[5*width:]-samples[:n])/5
        band = (samples[width:n+width]-samples[:n]-low)/width**.5
        env = np.sin(np.arange(n)*(pi/n))**2
        self.add(at, gain*env*band, pan)

    def first_snow(self):
        self.chord(0., 3.23, (50, 57, 62, 66, 76), .033)
        self.wind(.04, 2.8, .007, 48)
        self.wind(2.33, .88, .027, 19)
        self.note(IMPACT, 86, .289, "bell", duration=3.7)
        self.chord(3., 2.15, (50, 57, 66, 69), .046)
        self.chord(4.35, 2.09, (43, 55, 62, 71), .052)
        for i, key in enumerate((57, 62, 66, 69, 74, 78, 79, 74, 71, 69)):
            self.note(3.52+i*.246, key, .107, "plucked", .51*sin(i*1.22))
        self.wind(3., 1.73, .014, 26)
        self.wind(4.13, 1.69, .02, 72)

    def woodland(self):
        # Eighth notes at 96 bpm. The baubles and the boots share the pulse.
        for i, (bass, voices) in enumerate((
            (38, (50, 57, 62, 66)), (43, (55, 59, 62, 69)),
            (45, (52, 57, 61, 69)), (38, (50, 57, 62, 66)),
            (47, (54, 59, 62, 69)), (43, (55, 59, 62, 67)),
        )):
            start = 6.+i*4*STEP
            self.chord(start-.26, 1.85, voices, .043)
            self.note(start, bass, .236, "plucked")
            self.note(start+STEP*2, bass+12, .13, "plucked")
            for j, pitch in enumerate(voices):
                self.note(start+j*STEP, pitch, .096, "plucked", -.32+.18*j)
        for i, key in enumerate((69, 74, 78, 81)):
            self.note(6.+i*STEP, key, .154, pan=.23*sin(i))
        for i, key in enumerate((83, 81, 79, 78, 76, 73, 76, 81)):
            self.note(ornament_time(i), key, .20 if i % 4 == 0 else .154, pan=.3*sin(2*i))
            self.note(ornament_time(i)+.025, key+12, .032, pan=-.3*sin(2*i))
        for i, key in enumerate((74, 69, 71, 74, 78, 76)):
            at = WALK+i*STEP
            pan = -.51+.061*i
            self.note(at, key, .139, "plucked", pan)
            self.wind(at-.017, .114, .052, 55, pan)
            self.wind(at+.003, .129, .02, 7, pan)
            self.note(at+.017, 39+i%2, .16, "plucked", pan, duration=.17)
        for at, pitch in ((11.875, 78), (12.19, 83), (12.8125, 79),
                          (13.125, 83), (13.4375, 86), (13.75, 81)):
            self.note(at, pitch, .16, pan=-.18)
        self.chord(13.12, 2.42, (45, 52, 61, 67, 69), .049)
        self.wind(13.82, 1.64, .027, 26)
        for i, key in enumerate((57, 61, 64, 67, 69, 73, 76, 79, 81, 85, 88, 93)):
            self.note(THROW+.093*i, key, .113, pan=-.46+.081*i)

    def light_up(self):
        self.note(LIGHTS_ON, 38, .344, "plucked")
        self.note(LIGHTS_ON, 86, .212, "bell", duration=2.79)
        self.chord(16., 2.19, (50, 57, 62, 66, 74), .077)
        self.chord(17.34, 1.85, (43, 55, 62, 71), .046)
        self.chord(18.45, 1.48, (45, 52, 61, 69), .05)
        self.chord(19.24, 2.71, (38, 50, 57, 62, 66), .053)
        self.wind(15.99, .94, .021, 17)
        for i, pitch in enumerate((50, 57, 62, 66, 69, 74, 78, 81)):
            self.note(LIGHTS_ON+.047*i, pitch, .128, "plucked", .53*sin(i))
        for i, key in enumerate((81, 78, 74, 79, 83, 86, 88, 85, 81, 86)):
            self.note(16.63+STEP*i, key, .179, pan=.24*sin(i))
        for i, key in enumerate((62, 66, 69, 74, 78, 81, 86)):
            self.note(19.36+i*.058, key, .093, "plucked", -.45+.15*i)
        for i in range(4):
            self.wind(20.+i*.156, .175, .038/(i+1), 51, (-1)**i*.32)
            self.note(20.+i*.156, 93-i%2*7, .052/(i+1), "celesta", (-1)**i*.27)
        self.wind(20.06, 1.77, .038, 39, -.5)
        self.wind(20.39, 1.52, .031, 17, .58)

    def master(self):
        # Stereo room response. Fade the entire return before the half-second rest.
        rest = round(CATCH*RATE)
        out = self.mix.copy()
        for start, end in ((0, rest), (round(LIGHTS_ON*RATE), len(out))):
            section = out[start:end]
            for i, delay in enumerate((.031, .059, .084, .13, .206, .298, .419, .607)):
                n = round(delay*RATE)
                section[n:] += (.132*.91**i)*section[:-n, ::-1]
            section[-4800:] *= np.linspace(1, 0, 4800)[:, None]
        out[rest:round(LIGHTS_ON*RATE)] = 0.
        out = np.tanh(1.48*out)
        return (out*(26500/np.max(np.abs(out)))).astype("<i2")


def save(path, seconds):
    track = Score(seconds)
    track.first_snow()
    track.woodland()
    track.light_up()
    with wave.open(str(path), "wb") as wav:
        wav.setparams((2, 2, RATE, seconds*RATE, "NONE", "not compressed"))
        wav.writeframes(track.master().tobytes())
