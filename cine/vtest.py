"""Which voices answer right now? Prints availability per model; saves short samples."""
import voice as v
T = 'क्रिएटर्स, लोग आपकी रील देखकर चीज़ें ख़रीदते हैं। पर उस सेल से, आपको क्या मिलता है? कूलेक्स आपके नाम का ऑनलाइन स्टोर बनाता है। जब भी कोई उससे ख़रीदे, आप कमाते हैं।'
for m in ('gemini-3.8-flash-tts', 'gemini-3.8-flash-lite-tts'):
    for i, k in enumerate(v.aw.all_keys()):
        try:
            d = v.post(v.GB[:-7] + 'interactions', {'model': m, 'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': 'नमस्ते।', 'annotations': [{'type': 'speech_metadata', 'style': 'friendly'}]}]}], 'response_format': {'type': 'audio'}, 'generation_config': {'speech_config': {'speakers': [{'voice': 'Achird'}]}}}, {'x-goog-api-key': k}, 60)
            print(m, 'key', i, 'OK', flush=True)
        except Exception as e: print(m, 'key', i, v.err(e)[:140].replace(chr(10), ' '), flush=True)
print('sarvam voices', v.sarvam_v4_voices())
for s in ('sunny_hi_reels',):
    try: open(f'/tmp/aud/{s}.wav', 'wb').write(v.sarvam(T, s)); print('sarvam', s, 'OK')
    except Exception as e: print('sarvam', s, str(e)[:200])
print('judge', v.judge(open('/tmp/aud/sunny_hi_reels.wav', 'rb').read(), T))
