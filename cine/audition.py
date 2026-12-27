import json, os, subprocess, sys
import voice as v
T = ("आप एक दुकान में काम करते हैं... और शायद आपको पता भी नहीं। हर रोज़ शटर आप उठाते हैं, एक नई रील के साथ। "
     "लोग आपकी वजह से आते हैं, आप पर भरोसा करते हैं... और फिर ख़रीद के चले जाते हैं। "
     "बस एक चीज़ अजीब है। बोर्ड पर नाम, किसी और का है। अब सोचिए... वही दुकान, वही लोग, पर बोर्ड पर नाम... आपका।")
STYLE = ("Read this Hinglish script like a warm Indian friend in his late twenties telling a story over chai: relaxed, genuine, a hint of a smile, natural breaths, "
         "real pauses at the dots, a little curiosity in the first line and a quiet reveal in the last. Never like an advertisement or a newsreader. Natural Delhi Hindi accent, medium pace.")
os.makedirs('/tmp/aud', exist_ok=True)
rep = []
def add(name, f):
    try:
        w = f(); w, extra = w if isinstance(w, tuple) else (w, '')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '-', '-b:a', '128k', f'/tmp/aud/{name}.mp3'], input=w, check=True)
        r = {'name': name, 'model': extra, **v.judge(w, T)}
    except Exception as e:
        r = {'name': name, 'error': str(e)[:400]}
    rep.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
vs = v.sarvam_v4_voices(); print('V4', len(vs), ' '.join(vs), flush=True)
gm = v.gemini_models(); print('GTTS', gm, flush=True)
for g in ['Achird', 'Puck', 'Algieba', 'Sulafat', 'Aoede']:
    add('gemini_' + g, lambda: v.gemini(T, g, STYLE, gm))
want = [x for x in vs if any(s in x for s in ('story', 'convers', 'podcast', 'social', 'narrat', 'creator', 'casual', 'friend', 'ads', 'influen'))]
want = sorted(want, key=lambda x: ('enhi' not in x, x))[:12] or vs[:10] or ['shubh_enhi_ads', 'ishita_hi_ads']
for s in want:
    add('v4_' + s, lambda: v.sarvam(T, s, pace=1.0, temp=.8))
for s in ['shubh', 'aditya', 'ritu']:
    add('v3_' + s, lambda: v.sarvam(T, s, 'bulbul:v3', 1.0, .8))
json.dump({'v4': vs, 'gtts': gm, 'takes': rep}, open('/tmp/aud/report.json', 'w'), ensure_ascii=False, indent=1)
