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


def gemini(text, voice, style, models=None):
    last = ''
    for m in models or gemini_models():
        for k in aw.all_keys():
            try:
                d = post(f'{GB}{m}:generateContent?key={k}', {
                    'contents': [{'parts': [{'text': style + '\n\n' + text}]}],
                    'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}})
                p = d['candidates'][0]['content']['parts'][0]['inlineData']
                raw = base64.b64decode(p['data'])
                if raw[:4] == b'RIFF':
                    return raw, m
                rate = int((re.search(r'rate=(\d+)', p.get('mimeType', '')) or [0, 24000])[1])
                b = io.BytesIO()
                with wave.open(b, 'wb') as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(raw)
                return b.getvalue(), m
            except Exception as e:
                last = m + ' ' + err(e)[:250]
    raise RuntimeError('gemini: ' + last)


JUDGE = """You are a strict Indian audio director. Listen to this Hinglish voice-over for an Instagram reel. The script is:
%s
Score 1-10 (10 = you would swear it is a real person talking to a friend; 5 = obviously a machine):
human (breath, rhythm, natural pauses), warmth (friendly, respectful), clarity (every word understood), energy (keeps you listening).
List words that are mispronounced, skipped or added. Return JSON {"human":n,"warmth":n,"clarity":n,"energy":n,"wrong":["..."],"note":"one line"}"""


def judge(wav, text):
    mp3 = subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-ac', '1', '-b:a', '64k', '-f', 'mp3', '-'], input=wav, capture_output=True, check=True).stdout
    body = {'contents': [{'parts': [{'text': JUDGE % text}, {'inline_data': {'mime_type': 'audio/mp3', 'data': base64.b64encode(mp3).decode()}}]}],
            'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}
    keys, last = aw.all_keys(), ''
    for m in (aw.pick_models(keys[0]) if keys else [])[:4]:
        for k in keys:
            try:
                d = post(f'{GB}{m}:generateContent?key={k}', body)
                r = json.loads(d['candidates'][0]['content']['parts'][0]['text'])
                r = r[0] if isinstance(r, list) else r
                r['score'] = round(.45 * r['human'] + .2 * r['warmth'] + .2 * r['clarity'] + .15 * r['energy'] - .6 * len(r.get('wrong') or []), 2)
                return r
            except Exception as e:
                last = err(e)[:200]
    return {'score': None, 'note': 'judge unavailable ' + last}
