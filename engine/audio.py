"""Music + sound effects + voiceover mix for Koolex reels (all synthesized, no downloads)."""
import numpy as np, soundfile as sf
from scipy.signal import lfilter, resample_poly

SR = 44100
mtf = lambda m: 440 * 2 ** ((m - 69) / 12)


def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    return lfilter([1 - a], [1, -a], x)


def hp(x, fc):
    return x - lp(x, fc)


def env(n, a, d):
    e = np.ones(n); ai = max(1, int(a * SR)); e[:ai] = np.linspace(0, 1, ai)
    return e * np.exp(-np.arange(n) / SR / d)


class Mix:
    def __init__(self, total):
        self.T = total; self.N = int((total + 1) * SR)
        self.mus = np.zeros(self.N); self.fx = np.zeros(self.N); self.vo = np.zeros(self.N)
        self.R = np.random.default_rng(7)

    def add(self, buf, x, t, g=1.0):
        i = int(t * SR)
        if i < 0:
            x = x[-i:]; i = 0
        j = min(len(buf), i + len(x))
        if i < len(buf) and j > i:
            buf[i:j] += x[:j - i] * g

    # ---------------- music ----------------
    def music(self, style='tense_bright', drop=None, bpm=104):
        beat = 60 / bpm; bar = 4 * beat; T = self.T
        tense = [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 55, 59]]
        bright = [[60, 64, 67], [55, 59, 62], [57, 60, 64], [53, 57, 60]]
        chill = [[62, 66, 69], [57, 61, 64], [59, 62, 66], [55, 59, 62]]
        if drop is None: drop = 0 if style != 'tense_bright' else T * 0.3
        tb = np.arange(int(bar * SR)) / SR
        def pluck(f, d=.6):
            n = int(d * SR); t = np.arange(n) / SR
            return (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) * np.exp(-t * 6) + .2 * np.sin(6 * np.pi * f * t) * np.exp(-t * 9)) * np.exp(-t * 4.5)
        b = 0
        while b * bar < T + bar:
            t0 = b * bar; hi = t0 >= drop - bar * .25
            prog = chill if style == 'chill' else (bright if (style == 'bright' or hi) else tense)
            ch = prog[b % 4]
            pad = sum(np.sin(2 * np.pi * mtf(m) * tb) + .4 * np.sin(2 * np.pi * mtf(m) * 1.004 * tb) for m in ch)
            pad = lp(pad, 1100) * np.minimum(1, tb / .3) * np.minimum(1, (bar - tb) / .25)
            self.add(self.mus, pad, t0, .045 if hi else .035)
            for bt in ([0, 1.5, 2.5] if hi else [0, 2]):
                n = int(beat * 1.2 * SR); t = np.arange(n) / SR
                self.add(self.mus, np.tanh(2.2 * np.sin(2 * np.pi * mtf(ch[0] - 24) * t)) * env(n, .005, .35), t0 + bt * beat, .15)
            for k in range(4):
                n = int(.32 * SR); t = np.arange(n) / SR; f = 48 + 90 * np.exp(-t * 32)
                kick = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 10)
                if hi or k in (0, 2): self.add(self.mus, kick, t0 + k * beat, .45)
                if k in (1, 3) and hi:
                    n2 = int(.2 * SR); self.add(self.mus, hp(self.R.normal(0, 1, n2), 1200) * np.exp(-np.arange(n2) / SR * 26), t0 + k * beat, .12)
            steps = 16 if hi else 8
            for k in range(steps):
                n = int(.04 * SR); self.add(self.mus, hp(self.R.normal(0, 1, n), 7000) * np.exp(-np.arange(n) / SR * 110), t0 + k * bar / steps, .05 if k % 2 else .075)
            arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12, ch[0] + 24, ch[2] + 12, ch[1] + 12, ch[2] + 12]
            for k, m in enumerate(arp): self.add(self.mus, pluck(mtf(m)), t0 + k * beat / 2, .07 if hi else .05)
            b += 1
        if style == 'tense_bright' and drop > 1.6:
            n = int(1.6 * SR); t = np.arange(n) / SR
            self.add(self.mus, lp(hp(self.R.normal(0, 1, n), 1500) * (t / 1.6) ** 2.5, 7000), drop - 1.6, .16)
        e = int(T * SR); fe = int(2.0 * SR)
        self.mus[e - fe:e] *= np.linspace(1, 0, fe) ** 1.4; self.mus[e:] = 0

    # ---------------- sound effects ----------------
    def sfx(self, k, t, g=1.0):
        R = self.R; a = lambda x, gg: self.add(self.fx, x, t, gg * g)
        if k == 'pop':
            n = int(.11 * SR); tt = np.arange(n) / SR; f = 650 + 1000 * tt / .11; a(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 32), .13)
        elif k == 'tick':
            n = int(.07 * SR); tt = np.arange(n) / SR; a(np.sin(2 * np.pi * 2600 * tt) * np.exp(-tt * 55), .07)
        elif k in ('swish', 'whoosh', 'rise'):
            d = {'swish': .3, 'whoosh': .5, 'rise': .6}[k]; n = int(d * SR); tt = np.arange(n) / SR
            y = lp(R.normal(0, 1, n), 2500) * np.sin(np.pi * tt / d) ** 1.6
            self.add(self.fx, y, t - d * .5, {'swish': .07, 'whoosh': .13, 'rise': .1}[k] * g)
        elif k == 'thump':
            n = int(.45 * SR); tt = np.arange(n) / SR; f = 40 + 120 * np.exp(-tt * 25)
            a(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7) + hp(R.normal(0, 1, n), 800) * np.exp(-tt * 30) * .4, .5)
        elif k == 'impact':
            self.sfx('thump', t, g * .9); self.sfx('ding', t + .05, g * .5)
        elif k == 'ding':
            for i, m in enumerate([84, 88, 91, 96]):
                n = int(1.2 * SR); tt = np.arange(n) / SR
                self.add(self.fx, (np.sin(2 * np.pi * mtf(m) * tt) + .25 * np.sin(6 * np.pi * mtf(m) * tt)) * np.exp(-tt * 3.5), t + i * .06, .13 * g)
        elif k == 'chime':
            for i, m in enumerate([88, 95]):
                n = int(1.0 * SR); tt = np.arange(n) / SR; self.add(self.fx, np.sin(2 * np.pi * mtf(m) * tt) * np.exp(-tt * 4), t + i * .12, .16 * g)
        elif k == 'buzz':
            n = int(.35 * SR); tt = np.arange(n) / SR; a(lp(np.sign(np.sin(2 * np.pi * 150 * tt)) * np.exp(-tt * 6), 1800), .08)
        elif k == 'scratch':
            n = int(.45 * SR); tt = np.arange(n) / SR; f = 900 * np.exp(-tt * 6) + 120
            self.add(self.fx, hp(R.normal(0, 1, n), 400) * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4), t - .05, .55 * g)
            self.sfx('thump', t, g * .8)

    # ---------------- voice ----------------
    def voice(self, wav, t, fx=None):
        a, sr = sf.read(wav)
        if a.ndim > 1: a = a.mean(1)
        if sr != SR: a = resample_poly(a, SR, sr)
        if fx == 'phone': a = hp(lp(a, 5000), 300) * 1.3
        self.add(self.vo, a, t)

    def render(self, out, music_gate=None):
        vo = self.vo
        if np.max(np.abs(vo)) > 0: vo = vo / np.max(np.abs(vo)) * .9
        envv = lfilter([.003], [1, -.997], np.abs(vo)); envv = envv / (envv.max() or 1)
        mus = self.mus * (1 - .6 * np.clip(envv * 4, 0, 1))
        if music_gate:
            gate = np.ones(self.N)
            for a, b, lvl in music_gate: gate[int(a * SR):int(b * SR)] = lvl
            mus *= lfilter([.002], [1, -.998], gate) if True else gate
        L = vo + mus * .5 + self.fx * .7; Rr = vo + np.roll(mus * .5 + self.fx * .7, int(.012 * SR))
        st = np.stack([L, Rr], 1)[:int(self.T * SR)]
        st = np.tanh(st * 1.05) / np.tanh(1.05); st = st / (np.max(np.abs(st)) or 1) * .95
        sf.write(out, st.astype(np.float32), SR)
