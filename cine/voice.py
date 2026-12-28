"""Natural voice-over for the cine reels: the WHOLE script is spoken in one breath (never line by line), several takes are
auditioned, and a listener model scores each take. The best one wins; a take below the bar is not used.
Engines: Sarvam bulbul:v4-flash persona voices (+ v3), Gemini TTS."""
import base64, io, json, os, re, subprocess, sys, urllib.error, urllib.request, wave

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'studio'))
import autowriter as aw   # Gemini keys / model picking
import tts                # Sarvam keys

GB = 'https://generativelanguage.googleapis.com/v1beta/models/'


def post(url, body, headers=None, timeout=180):
    r = urllib.request.Request(url, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', **(headers or {})})
    return json.loads(urllib.request.urlopen(r, timeout=timeout).read())


def err(e):
    return f'{e.code} {e.read().decode("utf8", "ignore")}' if isinstance(e, urllib.error.HTTPError) else str(e)


def sarvam(text, speaker, model='bulbul:v4-flash', pace=1.0, temp=.75):
    last = ''
    for k in tts.keys():
        try:
            d = post(tts.URL, {'text': text, 'target_language_code': 'hi-IN', 'speaker': speaker, 'model': model, 'pace': pace, 'temperature': temp,
                               'speech_sample_rate': 48000}, {'api-subscription-key': k})
            return base64.b64decode(d['audios'][0])
        except Exception as e:
            last = err(e)
            if 'speaker' in last.lower():
                break
    raise RuntimeError('sarvam: ' + last)


def sarvam_v4_voices():
    try:
        sarvam('नमस्ते', 'xx')
    except RuntimeError as e:
        return sorted(set(re.findall(r'[a-z]+_(?:enhi|hi)_[a-z_]+', str(e))))
    return []


def gemini_models():
    for k in aw.all_keys():
        try:
            ms = json.loads(urllib.request.urlopen(f'{GB[:-1]}?pageSize=300&key={k}', timeout=60).read())['models']
            return sorted((m['name'].split('/')[-1] for m in ms if 'tts' in m['name']), reverse=True)
        except Exception as e:
            print('models', err(e)[:150])
    return []


def gemini(parts, voice, who=None):
    """parts = [(text, style), ...]: one continuous take, each line with its own direction"""
    last = ''
    for m in ('gemini-3.8-flash-tts',):          # never the lite model: it sounds cheap (C142 was rejected for its voice)
        for k in aw.all_keys():
            try:
                d = post(GB[:-7] + 'interactions', {
                    'model': m, 'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': t, 'annotations': [{'type': 'speech_metadata', 'style': st, **({'speaker': who[i]} if who else {})}]} for i, (t, st) in enumerate(parts)]}],
                    'response_format': {'type': 'audio'}, 'generation_config': {'speech_config': {'speakers': [{'speaker': k, 'voice': x} for k, x in voice.items()]} if who else [{'voice': voice}]}}, {'x-goog-api-key': k}, 120)
                a = [c['data'] for x in d['steps'] if x.get('type') == 'model_output' for c in x['content'] if c.get('type') == 'audio']
                return join([base64.b64decode(x) for x in a]) if len(a) > 1 else base64.b64decode(a[0])
            except Exception as e:
                last = m + ' ' + err(e)[:260]
    return gemini_say(parts, voice, who)
    raise RuntimeError('gemini: ' + last)


def gemini_say(parts, voice, who=None):
    """The same loved voices on Google's other full speech models. Each model has its own daily limit, so work never has to wait for the first one to reset."""
    last = ''; tx = 'Read this Hindi story aloud. Style: ' + parts[0][1] + '. Short pause after each sentence.\n\n' + '\n'.join(t for t, _ in parts)
    if who: tx = 'Read this Hindi conversation between A and B aloud. ' + '. '.join(f'{x.upper()}: {next(st for (t, st), w in zip(parts, who) if w == x)}' for x in voice) + '. Natural pauses between turns.\n\n' + '\n'.join(f'{w.upper()}: {t}' for (t, _), w in zip(parts, who))
    one = lambda n: {'prebuiltVoiceConfig': {'voiceName': n}}; sc = {'multiSpeakerVoiceConfig': {'speakerVoiceConfigs': [{'speaker': x.upper(), 'voiceConfig': one(n)} for x, n in voice.items()]}} if who else {'voiceConfig': one(voice)}
    for m in ('gemini-3.1-flash-tts-preview', 'gemini-2.5-flash-preview-tts'):
        for k in aw.all_keys():
            try:
                d = post(f'{GB}{m}:generateContent?key={k}', {'contents': [{'parts': [{'text': tx}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': sc}}, timeout=170)
                b = b''.join(base64.b64decode(p['inlineData']['data']) for p in d['candidates'][0]['content']['parts'] if 'inlineData' in p); print('voice model', m, voice, flush=True)
                if b[:4] == b'RIFF': return b
                f = io.BytesIO(); w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(b); w.close(); return f.getvalue()
            except Exception as e:
                last = m + ' ' + err(e)[:200]
    raise RuntimeError('gemini_say: ' + last)


def join(ws):
    fr, pa = [], None
    for w in ws:
        r = wave.open(io.BytesIO(w)); pa = pa or r.getparams(); fr.append(r.readframes(r.getnframes()))
    b = io.BytesIO()
    with wave.open(b, 'wb') as o:
        o.setparams(pa); o.writeframes(b''.join(fr))
    return b.getvalue()


JUDGE = """You are a strict Indian audio director. Listen to this Hinglish voice-over for an Instagram reel. The script is:
%s
Score 1-10 (10 = you would swear it is a real person talking to a friend; 5 = obviously a machine):
human (breath, rhythm, natural pauses), warmth (friendly, respectful), clarity (every word understood), energy (keeps you listening).
List words that are mispronounced, skipped or added. Return JSON {"human":n,"warmth":n,"clarity":n,"energy":n,"wrong":["..."],"note":"one line"}"""


def judge(wav, text):
    mp3 = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-ac', '1', '-b:a', '64k', '-f', 'mp3', '-'], input=wav, capture_output=True, check=True).stdout
    body = {'contents': [{'parts': [{'text': JUDGE % text}, {'inline_data': {'mime_type': 'audio/mp3', 'data': base64.b64encode(mp3).decode()}}]}],
            'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}
    last = ''
    for m in ('gemini-3.8-flash', 'gemini-3.7-flash', 'gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-2.5-flash', 'gemini-3-flash-preview', 'gemini-3.5-flash-lite', 'gemini-3.1-flash-lite', 'gemini-3.1-flash-lite-preview', 'gemini-2.5-flash-lite'):
        for k in aw.all_keys():
            try:
                d = post(f'{GB}{m}:generateContent?key={k}', body, timeout=75)
                r = json.loads(d['candidates'][0]['content']['parts'][0]['text'])
                r = r[0] if isinstance(r, list) else r
                r['wrong'] = [x for x in (r.get('wrong') or []) if str(x).strip().lower() not in ('none', '', 'no', 'nothing', 'n/a')]
                r['score'] = round(.45 * r['human'] + .2 * r['warmth'] + .2 * r['clarity'] + .15 * r['energy'] - .5 * min(3, len(r.get('wrong') or [])), 2)
                return r
            except Exception as e:
                last = m + ' ' + err(e)[:160]
                if '503' in last or 'timed out' in last:
                    break                      # overloaded model: the next one is quicker than waiting
    return {'score': None, 'note': 'judge unavailable ' + last}
