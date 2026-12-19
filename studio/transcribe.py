"""Speech-to-text for reels sent without a script.

Uses faster-whisper (free, runs on GitHub's computer). Returns the timing table
[{start, end, text}, ...] with short subtitle-sized lines, covering the whole voice.
"""
import os, re

MODEL = os.environ.get('WHISPER_MODEL', 'medium')
PROMPT = ('Koolex Creators. Koolhug. आपके followers आपके store से shopping करेंगे और हर sale पर आपकी earning होगी। '
          'Instagram, reel, content, discount, payment, shipping, support, comment STORE, DM.')
FIX = [(r'\bcool ?hug\b', 'Koolhug'), (r'\bcool ?ex\b', 'Koolex'), ('कूलेक्स', 'Koolex'), ('कूल ?हग', 'Koolhug')]


def _clean(t):
    t = re.sub(r'\s+', ' ', t).strip()
    for a, b in FIX:
        t = re.sub(a, b, t, flags=re.I)
    if re.search(r'comment|कमेंट|लिख', t, re.I):          # the CTA word is always written STORE
        t = re.sub(r'स्टोर|\bstore\b', 'STORE', t, flags=re.I)
    return t


def transcribe(wav, dur):
    from faster_whisper import WhisperModel
    m = WhisperModel(MODEL, device='cpu', compute_type='int8', cpu_threads=os.cpu_count() or 2)
    import shutil, subprocess, numpy as np        # decode with ffmpeg (the library's own decoder breaks on some versions)
    ff = shutil.which('ffmpeg')
    raw = subprocess.run([ff, '-v', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, np.float32).copy()
    segs, _ = m.transcribe(pcm, language='hi', initial_prompt=PROMPT, word_timestamps=True, beam_size=5,
                           vad_filter=True, condition_on_previous_text=False)
    words = []
    for s in segs:
        for w in (s.words or []):
            if w.word.strip():
                words.append([w.start, w.end, w.word.strip()])
    if not words:
        raise RuntimeError('Voice not understood — please send the script too.')
    # cut into subtitle lines: at pauses, sentence ends, or every ~7 words
    lines, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        gap = words[i + 1][0] - w[1] if i + 1 < len(words) else 9
        end = re.search(r'[।.!?]$', w[2])
        if gap > 0.35 or end or len(cur) >= 7:
            if len(cur) >= 2 or gap > 0.35 or end or not lines:
                lines.append(cur); cur = []
    if cur:
        lines.append(cur)
    tab = []
    for ln in lines:
        txt = _clean(' '.join(w[2] for w in ln)).rstrip('।.。,')
        if not txt:
            continue
        if tab and (ln[-1][1] - ln[0][0] < 0.5 or len(txt) < 4):      # too short: join previous line
            tab[-1]['end'] = round(ln[-1][1], 3); tab[-1]['text'] += ' ' + txt
            continue
        tab.append({'start': round(ln[0][0], 3), 'end': round(ln[-1][1], 3), 'text': txt})
    tab[0]['start'] = 0.0
    tab[-1]['end'] = round(dur, 3)
    return tab
