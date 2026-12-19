"""Match each script line to the moment it is spoken in the voice file.

No speech-to-text needed: the voice is split at its pauses, and the pauses are
matched to the script lines by length (longer lines take longer to say).
Writes timing_table.json: [{start, end, text}, ...]
"""
import json, re, subprocess, sys
import numpy as np

SR = 16000


def load(ff, path):
    raw = subprocess.run([ff, '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def speech_segments(ff, path, dur, thr_db=-35.0, min_sil=0.25):
    """Speech = everything between pauses (ffmpeg silencedetect)."""
    err = subprocess.run([ff, '-i', path, '-af', f'silencedetect=noise={thr_db}dB:d={min_sil}', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(v) for v in re.findall(r'silence_start: ([0-9.]+)', err)]
    en = [float(v) for v in re.findall(r'silence_end: ([0-9.]+)', err)]
    segs, s0 = [], 0.0
    for a, b in zip(st, en):
        if a > s0:
            segs.append((s0, a))
        s0 = b
    if len(st) > len(en):          # file ends in silence
        segs.append((s0, st[-1]))
    elif dur - s0 > 0.08:
        segs.append((s0, dur))
    return [(a, b) for a, b in segs if b - a > 0.08]


def split_longest(segs, x):
    """Split the longest segment at its quietest point (between 30% and 70%)."""
    k = max(range(len(segs)), key=lambda i: segs[i][1] - segs[i][0])
    a, b = segs[k]
    hop = int(SR * 0.01)
    lo, hi = int((a + 0.3 * (b - a)) * SR), int((a + 0.7 * (b - a)) * SR)
    seg = x[lo:hi]
    if len(seg) < hop * 3:
        cut = (a + b) / 2
    else:
        m = len(seg) // hop
        e = (seg[:m * hop].reshape(m, hop) ** 2).mean(1)
        cut = (lo + int(np.argmin(e)) * hop + hop / 2) / SR
    return segs[:k] + [(a, cut), (cut, b)] + segs[k + 1:]


def group(segs, lines):
    """Group consecutive pause-separated chunks into len(lines) groups (dynamic programming)."""
    N, M = len(segs), len(lines)
    def weight(l):
        l = re.sub(r'\s+', ' ', l)
        spelled = len(re.findall(r'\b[A-Z](?=[-\s][A-Z]\b)', l))   # S-T-O-R-E is said slowly
        return max(4, len(l) + 5 * spelled)
    ch = [weight(l) for l in lines]
    speech = sum(b - a for a, b in segs)
    rate = speech / sum(ch)
    gaps = [segs[i + 1][0] - segs[i][1] for i in range(N - 1)]
    INF = 1e18
    cost = [[INF] * (N + 1) for _ in range(M + 1)]
    back = [[0] * (N + 1) for _ in range(M + 1)]
    cost[0][0] = 0
    for m in range(1, M + 1):
        for n in range(m, N - (M - m) + 1):
            for k in range(m - 1, n):
                if cost[m - 1][k] >= INF:
                    continue
                d = segs[n - 1][1] - segs[k][0]
                exp = rate * ch[m - 1]
                c = (d - exp) ** 2 / max(exp, 0.3)
                if n < N:
                    c -= 0.8 * gaps[n - 1]  # prefer ending lines at long pauses
                if cost[m - 1][k] + c < cost[m][n]:
                    cost[m][n] = cost[m - 1][k] + c
                    back[m][n] = k
    out, n = [], N
    for m in range(M, 0, -1):
        k = back[m][n]
        out.append((segs[k][0], segs[n - 1][1]))
        n = k
    return out[::-1]


def align(ff, audio_path, lines):
    x = load(ff, audio_path)
    dur = len(x) / SR
    segs = []
    for thr, ms in [(-35, 0.25), (-38, 0.2), (-32, 0.2), (-40, 0.15), (-30, 0.15)]:
        segs = speech_segments(ff, audio_path, dur, thr, ms)
        if len(segs) >= len(lines):
            break
    while len(segs) < len(lines):
        segs = split_longest(segs, x)
    times = group(segs, lines)
    times[0] = (0.0, times[0][1])
    times[-1] = (times[-1][0], round(dur, 3))
    return [{'start': round(a, 3), 'end': round(b, 3), 'text': t} for (a, b), t in zip(times, lines)]


def clean_script(text):
    lines = []
    for raw in text.replace('\r', '').split('\n'):
        l = raw.strip().strip('-•*').strip()
        if not l or re.match(r'^(theme|music|name|title)\s*:', l, re.I):
            continue
        l = re.sub(r'^\(?\d+[\).:]\s*', '', l)            # "1. line" / "1) line"
        l = re.sub(r'^\[[^\]]*\]\s*', '', l)               # "[speaker] line"
        lines.append(l)
    return lines


if __name__ == '__main__':
    import shutil
    ff = shutil.which('ffmpeg')
    lines = clean_script(open(sys.argv[2]).read())
    print(json.dumps(align(ff, sys.argv[1], lines), indent=1, ensure_ascii=False))
