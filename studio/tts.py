"""Sarvam AI voiceover (Bulbul) for scripts sent without audio.

Jatin's settings: Bulbul v4 Flash, 48 kHz, voice Aditya, speed 1.3x, pitch high.
Keys come from GitHub secrets: SARVAM_API_KEY, SARVAM_API_KEY_2 ... SARVAM_API_KEY_6, or SARVAM_API_KEYS
(comma/newline separated). The bot uses one key until it is out of credit or limited, then moves to the next.
"""
import base64, io, json, os, re, subprocess, urllib.error, urllib.request, wave

URL = 'https://api.sarvam.ai/text-to-speech'


class _NextKey(Exception):
    pass

SPEAKER = os.environ.get('SARVAM_SPEAKER', 'aditya')
PACE = float(os.environ.get('SARVAM_PACE', '1.2'))
PITCH = float(os.environ.get('SARVAM_PITCH', '0'))            # Medium (Jatin's choice)
RATE = int(os.environ.get('SARVAM_RATE', '48000'))
MODELS = [m for m in os.environ.get('SARVAM_MODELS', 'bulbul:v4-flash,bulbul:v4,bulbul:v3,bulbul:v2').split(',') if m]
STATE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'state', 'tts.json')


def keys():
    ks = []
    for n in ['SARVAM_API_KEYS', 'SARVAM_API_KEY', 'SARVAM_API_KEY1'] + [f'SARVAM_API_KEY_{i}' for i in range(2, 11)] + [f'SARVAM_API_KEY{i}' for i in range(2, 11)]:
        for k in re.split(r'[\s,;]+', os.environ.get(n, '') or ''):
            if k and k not in ks:
                ks.append(k)
    return ks


def chunks(text, maxc=450):
    text = re.sub(r'\s+', ' ', text).strip()
    parts = re.split(r'(?<=[.!?।…])\s+', text)
    out, cur = [], ''
    for p in parts:
        while len(p) > maxc:                       # very long sentence: cut at a comma or space
            cut = max(p.rfind(',', 0, maxc), p.rfind(' ', 0, maxc))
            out.append((cur + ' ' + p[:cut]).strip()) if cur else out.append(p[:cut].strip())
            cur, p = '', p[cut + 1:]
        if len(cur) + len(p) + 1 > maxc:
            out.append(cur.strip())
            cur = p
        else:
            cur = (cur + ' ' + p).strip()
    if cur:
        out.append(cur)
    return [c for c in out if c]


def _call(key, model, text, lang, pitch=True):
    body = {'text': text, 'target_language_code': lang, 'speaker': SPEAKER, 'model': model, 'pace': PACE,
            'speech_sample_rate': RATE, 'enable_preprocessing': True}
    if pitch:
        body['pitch'] = PITCH
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), method='POST',
                                 headers={'api-subscription-key': key, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.loads(r.read())
    a = d.get('audios') or ([d['audio']] if d.get('audio') else [])
    if not a:
        raise RuntimeError('Sarvam returned no audio')
    return base64.b64decode(a[0])


def _state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {'key': 0, 'model': None}


def speak(script, out_wav, lang='hi-IN'):
    ks = keys()
    if not ks:
        raise RuntimeError('No Sarvam key yet: add SARVAM_API_KEY in the repo secrets.')
    st = _state()
    parts = chunks(script)
    wavs, ki = [], st.get('key', 0) % len(ks)
    models = ([st['model']] if st.get('model') in MODELS else []) + [m for m in MODELS if m != st.get('model')]
    errors = []
    for text in parts:
        done, tries = False, 0
        while not done and tries < len(ks):
            tries += 1
            try:
                for model in list(models):
                    for pitch in (True, False):
                        try:
                            wavs.append(_call(ks[ki], model, text, lang, pitch))
                            st['model'] = model
                            models = [model] + [m for m in models if m != model]
                            done = True
                            break
                        except urllib.error.HTTPError as e:
                            msg = e.read().decode('utf8', 'ignore')[:300]
                            errors.append(f'key{ki + 1} {model} {e.code}: {msg}')
                            if e.code in (401, 402, 403, 429) or re.search(r'credit|quota|balance|insufficient|exhaust', msg, re.I):
                                raise _NextKey()
                            if e.code == 400 and pitch and re.search(r'pitch', msg, re.I):
                                continue            # no pitch control on this model: retry without it
                            break                   # model not accepted: try the next model
                        except _NextKey:
                            raise
                        except Exception as e:
                            errors.append(f'key{ki + 1} {model}: {e}')
                            break
                    if done:
                        break
            except _NextKey:
                pass
            if not done:
                ki = (ki + 1) % len(ks)             # this key is out of credit or blocked: next key
        if not done:
            raise RuntimeError('Sarvam voice failed: ' + ' | '.join(errors[-4:]))
    st['key'] = ki
    try:
        json.dump(st, open(STATE, 'w'))
    except Exception:
        pass
    # join the pieces with a short natural pause
    frames, params = [], None
    for b in wavs:
        w = wave.open(io.BytesIO(b))
        params = params or w.getparams()
        frames.append(w.readframes(w.getnframes()))
    gap = b'\x00' * int(params.framerate * params.sampwidth * params.nchannels * .18)
    with wave.open(out_wav, 'wb') as o:
        o.setparams(params)
        o.writeframes(gap.join(frames))
    return out_wav


