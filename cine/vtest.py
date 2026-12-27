"""Voice check: are the two loved voices (Gemini Achird, Iapetus) and the judge available now, and how do the Sarvam personas compare?
Saved to the media branch, logs/aud."""
import json
import voice as v
T = ['एक चिड़िया थी, जो रोज़ एक बीज गिराती थी।', 'पहले एक पेड़ उगा। फिर दूसरा। और सूखी ज़मीन, धीरे धीरे जंगल बन गई।', 'क्रिएटर्स, आपकी रील से, किसी और की दुकान बढ़ती है।', 'कूलेक्स, आपके नाम का ऑनलाइन स्टोर बनाता है। अब हर सेल पर, कमाई आपकी।']
S = 'Warm, natural, like a real creator telling a friend a story, unhurried'; out = {}
for n in ('g:Achird', 'g:Iapetus', 'sunny_hi_reels', 'ritu_hi_reels', 'aditya_hi_conversational', 'ishita_hi_social', 'manan_hi_conversational', 'rehan_hi_social'):
    try: w = v.gemini([(t, S) for t in T], n[2:]) if n[:2] == 'g:' else v.sarvam(' '.join(T), n); open(f'/tmp/aud/{n.replace(":", "_")}.wav', 'wb').write(w); j = v.judge(w, ' '.join(T)); out[n] = j; print('OK', n, json.dumps(j, ensure_ascii=False)[:330], flush=True)
    except Exception as e: print('NO', n, str(e)[:330], flush=True)
json.dump(out, open('/tmp/aud/scores.json', 'w'), ensure_ascii=False, indent=1)
