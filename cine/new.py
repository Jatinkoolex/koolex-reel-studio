"""New films written for the loved voices: about 105 words, few commas, one tone per line."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); A = 'Warm and natural, a real creator quietly telling a friend a story, soft smile, unhurried, real pauses between sentences'
T = dict(hook=A + ', a little intrigued', story=A, sting=A + ', softer and slower, letting it land', you=A + ', speaking directly to the listener, caring', offer=A + ', clear and quietly confident', cta=A + ', a friendly invitation')
CAP = '\n\nKoolex (Indian brand) Instagram creators ke liye unke naam ka online store banata hai. Aap share karte hain, har sale par aap kamaate hain. Payment, delivery aur support hum dekhte hain.\n\n'
KH = ('उसमें मिलता है कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Usme milta hai Koolhug. Soft toy, garam paani ki bottle ke saath.')
EA = ('आप बस शेयर कीजिए। हर सेल पर कमाई आपकी। पेमेंट, डिलीवरी और सपोर्ट हमारा काम।', 'Aap bas share kijiye. Har sale par kamai aapki. Payment, delivery aur support hamara kaam.')
FO = ('फ़ॉलोअर्स कितने भी हों, अकाउंट पब्लिक हो।', 'Followers kitne bhi hon, account public ho.')
END = (' कमेंट में स्टोर लिखिए, हम डी एम करेंगे।', ' Comment mein STORE likhiye, hum DM karenge.')
def film(n, slug, engine, mood, rows, cap, q, tag, last):
    L = [dict(say=a, cap=b, tone=T[t]) for (a, b), t, _ in rows]; S = [dict(dict(set='v', lines=[i], sky='s', pop=[]), **s) for i, (_, _, s) in enumerate(rows)]; w = sum(len(l['say'].split()) for l in L); assert w <= 118, w
    json.dump(dict(id=f'P{n}', name=f'P{n}-{slug}', hold=3.0, cast=['g:Achird', 'g:Iapetus'], engine=engine, at=.5, mood=mood, style=A, lines=L, shots=S, caption=cap + CAP + q + ' 👇\n\n#koolex #contentcreatorindia #creatorsofindia #ugccreator ' + tag + '\n\n' + last + ': Comment STORE'), open(f'{H}/scripts/P{n}-{slug}.json', 'w'), ensure_ascii=False, indent=1); print(slug, w, 'words')
film(91, 'Rocket-Kyun-Nahi-Uda', 'rocket', 'rocket', [
 (('रॉकेट पूरा तैयार था। फिर भी वो उड़ा नहीं।', 'Rocket poora taiyaar tha. Phir bhi wo uda nahi.'), 'hook', dict(pad=1)),
 (('इंजन बना। ईंधन भरा। लोग भी जमा हो गए।', 'Engine bana. Eendhan bhara. Log bhi jama ho gaye.'), 'story', dict(pad=1, steam=1, crowd=1, build=1)),
 (('तीन। दो। एक। और कुछ नहीं हुआ।', 'Teen. Do. Ek. Aur kuch nahi hua.'), 'sting', dict(pad=1, crowd=2, count=1)),
 (('सब कुछ था। बस एक बटन लगाना रह गया था।', 'Sab kuch tha. Bas ek button lagana reh gaya tha.'), 'sting', dict(panel=1, big=['Button kahan hai?', .45])),
 (('क्रिएटर्स, आइडिया आपका, रील आपकी, भरोसा भी आपका। बस अपनी दुकान रह गई।', 'Creators, idea aapka, reel aapki, bharosa bhi aapka. Bas apni dukaan reh gayi.'), 'you', dict(parts=1, tags=[.16, .34, .5], ask=.76, big=['Ye rocket AAP hain!', .06])),
 (('कूलेक्स एक इंडियन ब्रांड है। हम वही बटन लगाते हैं। आपके नाम का ऑनलाइन स्टोर।', 'Koolex ek Indian brand hai. Hum wahi button lagaate hain. Aapke naam ka online store.'), 'offer', dict(panel=1, press=.4, go=.7, top='Koolex: Indian brand')),
 (KH, 'offer', dict(fly=1, dim=1, top='Koolhug', pop=[['toy:pink', 540, 820, 1330, .06]])),
 (EA, 'offer', dict(fly=2, flow=1, top='Har sale par kamai', pl=[['Payment', 'hum karenge', '#1fa884', .57, 200, 770, 152, '#9ff0d8'], ['Delivery', 'hum karenge', '#f07a2e', .68, 540, 560, 152, '#ffd29c'], ['Support', 'hum karenge', '#4c6dff', .79, 880, 770, 152, '#b9c8ff']])),
 (FO, 'offer', dict(fly=2, top='Koi bhi creator', pl=[['Followers', 'kitne bhi', '#8a4be0', .04, 290, 640, 196, '#dcc2ff'], ['Account', 'public ho', '#e8354a', .5, 790, 640, 196, '#ffc0c8']])),
 (('अब उड़ान आपकी।' + END[0], 'Ab udaan aapki.' + END[1]), 'cta', dict(land=1, top='Comment kijiye', set='cta'))],
 'Sab taiyaar tha. Phir bhi rocket uda nahi. Kyun? 🚀', 'Aapke rocket mein kya baaki hai?', '#rocket', 'Aakhri button')
