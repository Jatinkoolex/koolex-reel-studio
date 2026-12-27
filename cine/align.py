"""Find exactly when each script line is spoken in one continuous voice take, and measure how faithfully the script was read."""
import difflib, os, re, subprocess
import numpy as np

norm = lambda s: re.sub(r'[^\u0900-\u097fa-z0-9]', '', s.lower().replace('\u093c', '').replace('़', '').replace('ँ', 'ं'))


def words(wav):
    from faster_whisper import WhisperModel
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, np.float32).copy()
    m = WhisperModel(os.environ.get('WHISPER_MODEL', 'medium'), device='cpu', compute_type='int8', cpu_threads=os.cpu_count() or 2)
    segs, _ = m.transcribe(pcm, language='hi', word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                           initial_prompt='कूलेक्स, कूलहग, स्टोर, रील, सेल, ऑर्डर, पार्सल, पेमेंट, डिलीवरी, सपोर्ट, कमेंट, लिंक, इंस्टाग्राम')
    return [(w.start, w.end, w.word.strip()) for s in segs for w in (s.words or []) if w.word.strip()], pcm


def align(wav, lines):
    ws, pcm = words(wav)
    H, T = '', []                                   # heard characters + time of each
    for a, b, w in ws:
        n = norm(w)
        for i, c in enumerate(n):
            H += c
            T.append(a + (b - a) * i / len(n))
    T.append(ws[-1][1])
    S, own = '', []
    for i, l in enumerate(lines):
        n = norm(l['say']); S += n; own += [i] * len(n)
    sm = difflib.SequenceMatcher(None, S, H, autojunk=False)
    pts = [(0, 0)] + [(b.a + k, b.b + k) for b in sm.get_matching_blocks() for k in range(b.size) if b.size > 1] + [(len(S), len(H))]
    xs, ys = zip(*sorted(set(pts)))
    at = lambda i: T[int(min(len(T) - 1, max(0, round(np.interp(i, xs, ys)))))]
    hop = 160
    e = np.sqrt(np.convolve(pcm[:len(pcm) // hop * hop].reshape(-1, hop).__pow__(2).mean(1), np.ones(5) / 5, 'same'))
    quiet = e < max(.004, .06 * np.percentile(e, 95))
    def snap(t, d):                                 # move a boundary to the real pause next to it
        i = int(t * 100)
        for k in range(45):
            for j in (i - k, i + k):
                if 0 < j < len(quiet) and quiet[j]:
                    while 0 < j < len(quiet) - 1 and quiet[j]:
                        j += d
                    return j / 100
        return t
    tab, p = [], 0
    for i, l in enumerate(lines):
        n = own.count(i)
        a, b = at(p), at(p + n); p += n
        tab.append([snap(a, 1) if i else max(0, snap(a, 1)), b, l['cap']])
    for i in range(len(tab)):
        nxt = tab[i + 1][0] if i + 1 < len(tab) else len(pcm) / 16000
        b = nxt - .02
        j = int(b * 100) - 1
        while j > int(tab[i][0] * 100) + 30 and j < len(quiet) and quiet[j]:
            j -= 1
        tab[i][1] = max(tab[i][0] + .3, min(b, j / 100 + .06))
    per = []
    for i in range(len(lines)):
        A = norm(lines[i]['say']); lo, hi = own.index(i), own.index(i) + len(A)
        hit = sum(1 for x in xs if lo <= x < hi); per.append(round(hit / len(A), 2))
    return [dict(start=round(a, 3), end=round(b, 3), text=c) for a, b, c in tab], round(sm.ratio(), 3), per, ' '.join(w[2] for w in ws)
