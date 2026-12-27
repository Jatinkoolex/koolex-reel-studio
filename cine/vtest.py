"""Voice samples to choose from: the same lines in several Sarvam voices. Saved to the media branch, logs/aud."""
import voice as v
T = 'क्रिएटर्स, लोग आपकी रील देखकर सामान ख़रीदते हैं। पर उस सेल से, आपको क्या मिलता है? कूलेक्स, आपके नाम का ऑनलाइन स्टोर बनाता है। जब भी कोई उससे ख़रीदेगा, कमाई आपकी होगी।'
V = v.sarvam_v4_voices(); print('sarvam voices', V)
for s in ('sunny_hi_reels', 'ritu_hi_reels', 'aditya_hi_conversational', 'ishita_hi_social', 'manan_hi_conversational', 'rehan_hi_social'):
    try: open(f'/tmp/aud/{s}.wav', 'wb').write(v.sarvam(T, s)); print('OK', s, flush=True)
    except Exception as e: print('NO', s, str(e)[:160], flush=True)
