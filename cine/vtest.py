"""Voice hunt: the two loved voices (Achird, Iapetus) on EVERY Google speech model, because each model has its own daily limit. Full real script, scored. Saved to media branch logs/aud."""
import base64, io, json, wave, time
import voice as v, autowriter as aw
spec = json.load(open('scripts/P92-Shatranj-Ka-Raaz.json')); L = [(l['say'], l['tone']) for l in spec['lines']]; txt = ' '.join(a for a, _ in L); S = spec['style']; out = {}
def pcm(b, rate=24000):
    if b[:4] == b'RIFF': return b
    f = io.BytesIO(); w = wave.open(f, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(b); w.close(); return f.getvalue()
def old(m, voice, k):
    d = v.post(f'{v.GB}{m}:generateContent?key={k}', {'contents': [{'parts': [{'text': f'Read this Hindi story aloud. Style: {S}. Short pause after each sentence.\n\n' + '\n'.join(a for a, _ in L)}]}], 'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voice}}}}}, timeout=170)
    return pcm(b''.join(base64.b64decode(p['inlineData']['data']) for p in d['candidates'][0]['content']['parts'] if 'inlineData' in p))
def new(m, voice, k):
    d = v.post(v.GB[:-7] + 'interactions', {'model': m, 'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': t, 'annotations': [{'type': 'speech_metadata', 'style': s}]} for t, s in L]}], 'response_format': {'type': 'audio'}, 'generation_config': {'speech_config': [{'voice': voice}]}}, {'x-goog-api-key': k}, 170)
    a = [c['data'] for x in d['steps'] if x.get('type') == 'model_output' for c in x['content'] if c.get('type') == 'audio']; return v.join([base64.b64decode(x) for x in a]) if len(a) > 1 else base64.b64decode(a[0])
ms = v.gemini_models(); print('MODELS', ms, 'keys', len(aw.all_keys()), flush=True)
for m in ms:
    if 'lite' in m: continue
    for voice in ('Achird', 'Iapetus'):
        done = False; seen = []
        for i, k in enumerate(aw.all_keys()):
            for f in (new, old):
                try:
                    w = f(m, voice, k); n = f'{m}_{voice}'; open(f'/tmp/aud/{n}.wav', 'wb').write(w); j = v.judge(w, txt); out[n] = j; print('OK', f.__name__, 'key', i, n, len(w), json.dumps(j, ensure_ascii=False)[:380], flush=True); done = True; break
                except Exception as e: seen.append(f'{f.__name__}{i}: ' + v.err(e)[:200].replace('\n', ' '))
            if done: break
        if not done: print('NO', m, voice, *seen[:4], sep='\n   ', flush=True)
json.dump(out, open('/tmp/aud/scores.json', 'w'), ensure_ascii=False, indent=1)
