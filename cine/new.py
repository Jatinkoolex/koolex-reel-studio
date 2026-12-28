"""New films written for the loved voices: about 105 words, few commas, one tone per line."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); A = 'Warm and natural, a real creator quietly telling a friend a story, soft smile, unhurried, real pauses between sentences'
T = dict(hook=A + ', a little intrigued', story=A, sting=A + ', softer and slower, letting it land', you=A + ', speaking directly to the listener, caring', offer=A + ', clear and quietly confident', cta=A + ', a friendly invitation')
CAP = '\n\nKoolex (Indian brand) Instagram creators ke liye unke naam ka online store banata hai. Aap share karte hain, har sale par aap kamaate hain. Payment, delivery aur support hum dekhte hain.\n\n'
KH = ('उसमें मिलता है कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Usme milta hai Koolhug. Soft toy, garam paani ki bottle ke saath.')
EA = ('आप बस शेयर कीजिए। हर सेल पर कमाई आपकी। पेमेंट, डिलीवरी और सपोर्ट हमारा काम।', 'Aap bas share kijiye. Har sale par kamai aapki. Payment, delivery aur support hamara kaam.')
FO = ('फ़ॉलोअर्स कितने भी हों, अकाउंट पब्लिक हो।', 'Followers kitne bhi hon, account public ho.')
END = (' कमेंट में स्टोर लिखिए, हम डी एम करेंगे।', ' Comment mein STORE likhiye, hum DM karenge.')
def film(n, slug, engine, mood, rows, cap, q, tag, last, at=.5, tone=None, who=None, cast=None):
    L = [dict(say=a, cap=b, tone=tone if isinstance(tone, str) else T[t]) for (a, b), t, _ in rows]; S = [dict(dict(set='v', lines=[i], sky='s', pop=[]), **s) for i, (_, _, s) in enumerate(rows)]; w = sum(len(l['say'].split()) for l in L); assert w <= 118, w
    for l, x in zip(L, who or ''): l.update(who=x, tone=tone[x])
    json.dump(dict(id=f'P{n}', name=f'P{n}-{slug}', hold=3.0, cast=cast or ['g:Achird', 'g:Iapetus'], engine=engine, at=at, mood=mood, style=tone if isinstance(tone, str) else A, lines=L, shots=S, caption=cap + CAP + q + ' 👇\n\n#koolex #contentcreatorindia #creatorsofindia #ugccreator ' + tag + '\n\n' + last + ': Comment STORE'), open(f'{H}/scripts/P{n}-{slug}.json', 'w'), ensure_ascii=False, indent=1); print(slug, w, 'words')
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
KX = ('कूलेक्स एक इंडियन ब्रांड है। हम आपके नाम का ऑनलाइन स्टोर बनाते हैं।', 'Koolex ek Indian brand hai. Hum aapke naam ka online store banate hain.')
film(92, 'Shatranj-Ka-Raaz', 'shatranj', 'shatranj', [
 (('शतरंज का सबसे ख़ास मोहरा राजा नहीं होता।', 'Shatranj ka sabse khaas mohra raja nahi hota.'), 'hook', dict(army=1, steps=[], pz=2, cam=[.5, 2.5, 2.35, 560])),
 (('वो है छोटा सा प्यादा। जो हमेशा सबसे आगे चलता है।', 'Wo hai chhota sa pyaada. Jo hamesha sabse aage chalta hai.'), 'story', dict(army=1, foes=1, steps=[.5, .72], pz=5, cam=[.5, 2.6, 2.5, 470], cam2=[.5, 1.7, 2.3, 470])),
 (('वार वो झेलता है। और जीत राजा की कहलाती है।', 'Vaar wo jhelta hai. Aur jeet raja ki kehlaati hai.'), 'sting', dict(army=1, foes=1, steps=[], pz=3, sad=1, hits=[.12, .32], jeet=.6, cam=[.5, 1.7, 2.3, 470], cam2=[.5, 2.2, 2.4, 620])),
 (('पर एक राज़ है। जो प्यादा आख़िरी ख़ाने तक पहुँचता है, वो सबसे ताक़तवर बन जाता है।', 'Par ek raaz hai. Jo pyaada aakhri khaane tak pahunchta hai, wo sabse taaqatwar ban jaata hai.'), 'story', dict(steps=[.3, .42, .54], pz=3, glow=1, turn=.68, cam=[.5, 2.1, 2.3, 520], cam2=[.5, 2.5, 2.35, 560])),
 (('क्रिएटर्स, सबसे आगे आप चलते हैं। अब ताज की बारी आपकी।', 'Creators, sabse aage aap chalte hain. Ab taaj ki baari aapki.'), 'you', dict(wall=.3, big=['Ye pyaada AAP hain!', .34])),
 (KX, 'offer', dict(store=1, rise=.5, glow=2, cam=[.5, 2.5, 2.35, 560], top='Ab apna store', pop=[['card:KOOLEX/Indian brand/#d32440', 540, 480, 690, .05]])),
 (KH, 'offer', dict(store=1, dim=1, cam=[.5, 2.5, 2.35, 560], top='Koolhug', pop=[['toy:blue', 540, 900, 1375, .06]])),
 (EA, 'offer', dict(store=1, flow=1, cam=[.5, 2.5, 2.35, 560], top='Har sale par kamai', pc=[['rook', 'Payment', 'hum karenge', .57, 200, '#17a673'], ['knight', 'Delivery', 'hum karenge', .68, 540, '#e07a16'], ['bishop', 'Support', 'hum karenge', .79, 880, '#3a57e8']])),
 (FO, 'offer', dict(cam=[.5, 2.5, 2.35, 560], top='Koi bhi creator', pc=[['pawns', 'Followers', 'kitne bhi', .04, 285, '#7a45d8'], ['queen', 'Account', 'public ho', .5, 795, '#d32440', 300]])),
 (('अब चाल आपकी।' + END[0], 'Ab chaal aapki.' + END[1]), 'cta', dict(store=1, cta2=1, cam=[.5, 2.5, 2.35, 560], top='Comment kijiye', set='cta'))],
 'Shatranj ka sabse khaas mohra raja nahi hota. Phir kaun? ♟️👑', 'Aap khud ko kaunsa mohra maante hain?', '#shatranj', 'Ab chaal aapki')
V3 = [[0, 200, 330], [1, 880, 350]]
film(93, 'Khaali-Frame', 'gallery', 'gallery', [
 (('इस म्यूज़ियम की सबसे क़ीमती तस्वीर ख़ाली है।', 'Is museum ki sabse keemti tasveer khaali hai.'), 'hook', dict(cam=[540, .86, 60], cam2=[540, .9, 60], vis=V3)),
 (('बाक़ी दीवारों पर मशहूर चीज़ें हैं। जूते, जूस, बैग।', 'Baaki deewaron par mashhoor cheezein hain. Joote, juice, bag.'), 'story', dict(cam=[1000, 1.0], path=[[0, 1000, 1.0], [.06, 1700, 1.05], [.52, 1700, 1.28], [.68, 2300, 1.28], [.82, 2900, 1.28]], lit=[.1, .7, .84])),
 (('इन्हें मशहूर किया क्रिएटर्स की रील ने। पर उनका नाम कहीं नहीं लिखा।', 'Inhe mashhoor kiya creators ki reel ne. Par unka naam kahin nahi likha.'), 'sting', dict(cam=[2900, 1.28], path=[[0, 2900, 1.28], [.02, 2300, 1.0], [.5, 2300, 1.2]], blank=.62, big=['Creator ka naam?', .55])),
 (('इसीलिए वो फ़्रेम ख़ाली है। ज़रा पास आइए। इसमें कौन दिखता है?', 'Isiliye wo frame khaali hai. Zara paas aaiye. Isme kaun dikhta hai?'), 'story', dict(main=1, cam=[1000, .95], cam2=[540, 1.12], go=.6, drop=.62, vis=V3)),
 (('आप। क्रिएटर्स, ये जगह हमेशा से आपकी थी।', 'Aap. Creators, ye jagah hamesha se aapki thi.'), 'you', dict(main=2, cam=[540, 1.12], cam2=[540, 1.0], turn=.04, vis=[[0, 170, 330], [1, 910, 350]], big=['Ye frame AAPKA hai!', .3])),
 (KX, 'offer', dict(main=3, rise=.5, cam=[540, 1.0], top='Koolex: Indian brand', vis=[[0, 90, 300], [1, 990, 300]], face=1)),
 (KH, 'offer', dict(cam=[4200, 1.0], toy=1, top='Koolhug')),
 (EA, 'offer', dict(cam=[5900, 1.0], cam2=[6100, 1.0], coin=.47, top='Har sale par kamai', wall=[['Payment', 'hum karenge', .57, 200, 226], ['Delivery', 'hum karenge', .68, 540, 226], ['Support', 'hum karenge', .79, 880, 226]])),
 (FO, 'offer', dict(cam=[7600, 1.0], cam2=[7680, 1.0], top='Koi bhi creator', wall=[['Followers', 'kitne bhi', .04, 292, 350], ['Account', 'public ho', .5, 788, 350]])),
 (('अब नाम आपका।' + END[0], 'Ab naam aapka.' + END[1]), 'cta', dict(main=4, cam=[540, .82, 84], cam2=[540, .84, 84], face=1, vis=[[0, 90, 300], [1, 990, 300]], top='Comment kijiye', set='cta'))],
 'Museum ki sabse keemti tasveer khaali kyun hai? 🖼️', 'Aapki tasveer ke neeche kya likha hona chahiye?', '#museum', 'Ab naam aapka')
film(94, 'Cheenti-Ka-Pahaad', 'cheenti', 'cheenti', [
 (('ये छोटी सी चींटी रोज़ एक पहाड़ उठाती है।', 'Ye chhoti si cheenti roz ek pahaad uthaati hai.'), 'hook', dict(hill=1, walk=150)),
 (('मीठा वो ढूँढती है। मेहनत वो करती है। पर ढेर किसी और का बड़ा होता है।', 'Meetha wo dhoondhti hai. Mehnat wo karti hai. Par dher kisi aur ka bada hota hai.'), 'story', dict(heap=1)),
 (('ज़रा ऊपर देखिए। इसने क्या क्या उठा रखा है।', 'Zara upar dekhiye. Isne kya kya utha rakha hai.'), 'story', dict(tower=1, plain=1, climb=[[0, 0], [.1, 1000], [.62, 40]])),
 (('आइडिया। शूट। एडिट। और रात भर की जाग।', 'Idea. Shoot. Edit. Aur raat bhar ki jaag.'), 'sting', dict(tower=1, tags=[.03, .2, .36, .54], climb=[[0, 40], [.18, 300], [.34, 620], [.52, 900], [.8, 1120]])),
 (('क्रिएटर्स, ये चींटी आप हैं। अब ये मिठास अपने घर ले जाइए।', 'Creators, ye cheenti aap hain. Ab ye mithaas apne ghar le jaaiye.'), 'you', dict(tower=1, climb=[[0, 1120], [.02, 0]], look=.3, big=['Ye cheenti AAP hain!', .3])),
 (KX, 'offer', dict(tower=1, fall=.02, store=1, rise=.26, top='Koolex: Indian brand')),
 (KH, 'offer', dict(store=1, dim=1, top='Koolhug', pop=[['toy:pink', 540, 900, 1375, .06]])),
 (EA, 'offer', dict(px=700, heap=2, top='Har sale par kamai', grow=[[196, 'mushroom', .57, 'Payment', 'hum karenge', '#17905a'], [540, 'mushroom', .68, 'Delivery', 'hum karenge', '#e8740c'], [884, 'mushroom', .79, 'Support', 'hum karenge', '#4c6dff']])),
 (FO, 'offer', dict(px=1200, small=1, top='Koi bhi creator', grow=[[290, 'daisy', .04, 'Followers', 'kitne bhi', '#7a45d8'], [790, 'daisy', .5, 'Account', 'public ho', '#d3224a']])),
 (('अब ढेर आपका।' + END[0], 'Ab dher aapka.' + END[1]), 'cta', dict(store=1, cta2=1, pals=1, top='Comment kijiye', set='cta'))],
 'Ye chhoti si cheenti roz ek pahaad uthaati hai 🐜', 'Aap roz kya kya uthaate hain? Idea, shoot, edit?', '#cheenti', 'Ab dher aapka')
film(95, 'Reel-Kitni-Door-Gayi', 'safar', 'safar', [
 (('आपकी एक रील कितनी दूर जाती है? चलिए देखते हैं।', 'Aapki ek reel kitni door jaati hai? Chaliye dekhte hain.'), 'hook', dict(z=[[0, 0]])),
 (('आपके कमरे से निकली। गली में पहुँची। फिर पूरे शहर में।', 'Aapke kamre se nikli. Gali mein pahunchi. Phir poore sheher mein.'), 'story', dict(z=[[0, 0], [.04, 1], [.36, 2], [.68, 3]], tags=[['Aapka kamra', .16, .34], ['Aapki gali', .46, .66], ['Poora sheher', .8, 1.2]])),
 (('किसी ने पहाड़ों में देखी। किसी ने समंदर किनारे। सबने दिल भेजा।', 'Kisi ne pahaadon mein dekhi. Kisi ne samundar kinaare. Sabne dil bheja.'), 'story', dict(z=[[0, 3], [.02, 4, 1.1]], ping=.25, pin='Aap yahan', tags=[['Itni door!', .3, 1.2]])),
 (('रील इतनी दूर गई। पर कमाई घर तक नहीं लौटी।', 'Reel itni door gayi. Par kamai ghar tak nahi lauti.'), 'sting', dict(z=[[0, 4]], ping=-1, pin='Aap yahan', big=['Kamai kahan gayi?', .5])),
 (('क्रिएटर्स, पहुँच आपकी है। बस घर तक का रास्ता बाक़ी है।', 'Creators, pahunch aapki hai. Bas ghar tak ka raasta baaki hai.'), 'you', dict(z=[[0, 4], [.3, 0, 2.6]], ping=-1, pin='Aap yahan')),
 (KX, 'offer', dict(z=[[0, 0]], shop=1, open=.3, top='Koolex: Indian brand')),
 (KH, 'offer', dict(z=[[0, 0]], shop=1, dim=1, top='Koolhug', pop=[['toy:purple', 540, 900, 1375, .06]])),
 (EA, 'offer', dict(z=[[0, 4], [.42, 2, .9]], home=1, pin='Aapka ghar', ground=400, top='Har sale par kamai', lit=[[.6, 'Payment', 'hum karenge', '#17905a'], [.7, 'Delivery', 'hum karenge', '#d2700f'], [.8, 'Support', 'hum karenge', '#4c6dff']])),
 (FO, 'offer', dict(z=[[0, 2], [0, 3, .8]], ground=400, top='Koi bhi creator', signs=[['Followers', 'kitne bhi', .1, 285, '#7a45d8'], ['Account', 'public ho', .5, 795, '#d3224a']])),
 (('अब कमाई घर आएगी।' + END[0], 'Ab kamai ghar aayegi.' + END[1]), 'cta', dict(z=[[0, 3], [0, 2, .8]], ground=600, top='Comment kijiye', set='cta'))],
 'Aapki ek reel kitni door jaati hai? 📱🌍', 'Aapki reel sabse door kahan dekhi gayi? Sheher ka naam likhiye', '#reelsindia', 'Ab kamai ghar tak')
film(96, 'Ek-Percent-Battery', 'ekpercent', 'ekpercent', [
 (('मैं आपका फ़ोन हूँ। मेरी बैटरी एक परसेंट बची है।', 'Main aapka phone hoon. Meri battery ek percent bachi hai.'), 'hook', dict(bg=['#27a9ee', '#45b8f5'], face='worry', low=1, hs=1.02)),
 (('जाने से पहले एक राज़ बता दूँ। मैंने आपकी हर रील देखी है।', 'Jaane se pehle ek raaz bata doon. Maine aapki har reel dekhi hai.'), 'story', dict(bg=['#8a5cff', '#9a70ff'], face='whisper', low=1, grid=1, hs=.95, big=['Ek raaz...', .06])),
 (('बत्तीस बार रीटेक। फिर भी आपने हार नहीं मानी।', 'Battees baar retake. Phir bhi aapne haar nahi maani.'), 'story', dict(bg=['#ff7f66', '#ff927c'], face='happy', low=1, screen='takes', scr=['#2b2a5c', '#4a3f9c'], big=['Haar nahi maani!', .6])),
 (('और लोग रोज़ पूछते हैं। ये कहाँ से लिया?', 'Aur log roz poochte hain. Ye kahan se liya?'), 'sting', dict(bg=['#2fc4b2', '#48d0bf'], face='wow', low=1, hs=.92, ask=[['Link?', 250, 480, .12], ['Kahan milega?', 740, 400, .26], ['Ye kahan se liya?', 330, 640, .5, '#e8354a'], ['Mujhe bhi!', 850, 600, .7]])),
 (('क्रिएटर्स, भरोसा वो आप पर करते हैं। तो दुकान भी आपकी होनी चाहिए।', 'Creators, bharosa wo aap par karte hain. To dukaan bhi aapki honi chahiye.'), 'you', dict(bg=['#ff8fb8', '#ffa3c6'], face='love', low=1, hx=305, hs=.86, flip=.62)),
 (('कूलेक्स एक इंडियन ब्रांड है। वो आपके नाम का ऑनलाइन स्टोर बनाता है।', 'Koolex ek Indian brand hai. Wo aapke naam ka online store banata hai.'), 'offer', dict(bg=['#ffc81f', '#ffd54a'], face='happy', nohero=1, store=1, open=.03, top='Koolex: Indian brand')),
 (KH, 'offer', dict(bg=['#ffd9ec', '#ffe6f3'], nohero=1, top='Koolhug', pop=[['toy:blue', 540, 920, 1385, .05]])),
 (('आप बस शेयर कीजिए। हर सेल पर कमाई आपकी। पेमेंट, डिलीवरी और सपोर्ट उनका काम।', 'Aap bas share kijiye. Har sale par kamai aapki. Payment, delivery aur support unka kaam.'), 'offer', dict(bg=['#2fb878', '#45c58a'], face='happy', low=1, flow=1, hs=.86, top='Har sale par kamai', tiles=[['Payment', 'Koolex', .57, 190, 520, '#4c6dff'], ['Delivery', 'Koolex', .68, 540, 520, '#ff7a1f'], ['Support', 'Koolex', .79, 890, 520, '#8a4be0']])),
 (FO, 'offer', dict(bg=['#ffb52e', '#ffc352'], face='wow', low=1, hs=.8, top='Koi bhi creator', tiles=[['Followers', 'kitne bhi', .04, 285, 560, '#8a4be0', 440], ['Account', 'public ho', .5, 795, 560, '#e8354a', 440]])),
 (('कमेंट में स्टोर लिखिए, वो डी एम करेंगे। और हाँ, चार्जर लगा दीजिए।', 'Comment mein STORE likhiye, wo DM karenge. Aur haan, charger laga dijiye.'), 'cta', dict(bg=['#8a5cff', '#9a70ff'], face='happy', low=1, hx=800, hs=.8, store=1, nogirl=1, sx=300, sw=520, plug=.8, top='Comment kijiye', set='cta'))],
 'Aapke phone ki battery 1% hai. Aur use ek raaz batana hai 🪫', 'Aapka phone aapke baare mein kya bataata?', '#1percent', 'Charger baad mein', at=.24)
film(97, 'Sach-Ya-Jhooth', 'signal', 'signal', [
 (('क्रिएटर्स, सच या झूठ? गाड़ी सिर्फ़ सच पर चलेगी।', 'Creators, sach ya jhooth? Gaadi sirf sach par chalegi.'), 'hook', dict(drive=.5, nosign=1)),
 (('कमाने के लिए लाखों फ़ॉलोअर्स चाहिए। झूठ। कितने भी चलेंगे। बस अकाउंट पब्लिक हो।', 'Kamaane ke liye laakhon followers chahiye. Jhooth. Kitne bhi chalenge. Bas account public ho.'), 'story', dict(sign=['Laakhon followers', 'chahiye'], stop=.3, v=.44, go=.6, card=['Kitne bhi chalenge', 'bas account public ho'])),
 (('अपनी दुकान खोलना मुश्किल है। झूठ। हम आपके नाम का ऑनलाइन स्टोर बना देते हैं।', 'Apni dukaan kholna mushkil hai. Jhooth. Hum aapke naam ka online store bana dete hain.'), 'story', dict(sign=['Dukaan kholna', 'mushkil hai'], stop=.24, v=.38, go=.5, card=['Hum bana dete hain', 'aapke naam ka online store'])),
 (('हम यानी कूलेक्स। एक इंडियन ब्रांड। बिल्कुल सच।', 'Hum yaani Koolex. Ek Indian brand. Bilkul sach.'), 'offer', dict(sign=['Koolex ek', 'Indian brand hai'], stop=.3, v=.68, go=.76, ok=1, card=['Bilkul sach!', ''])),
 (('स्टोर में मिलता है कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Store mein milta hai Koolhug. Soft toy, garam paani ki bottle ke saath.'), 'offer', dict(drive=.35, nosign=1, dim=1, top='Koolhug', pop=[['toy:pink', 540, 900, 1375, .05]])),
 (('पैकिंग और डिलीवरी आपको करनी होगी। झूठ। पेमेंट, डिलीवरी और सपोर्ट हमारा काम।', 'Packing aur delivery aapko karni hogi. Jhooth. Payment, delivery aur support hamara kaam.'), 'offer', dict(sign=['Delivery aapko', 'karni hogi'], stop=.26, v=.42, go=.54, lit=[['Payment', .54, 192, '#1c56b8'], ['Delivery', .66, 540, '#e07a16'], ['Support', .78, 888, '#7a45d8']])),
 (('आप बस शेयर करेंगे। और हर सेल पर कमाएँगे। ये भी सच।', 'Aap bas share karenge. Aur har sale par kamaayenge. Ye bhi sach.'), 'you', dict(sign=['Har sale par', 'kamai aapki'], stop=.3, v=.76, go=.82, ok=1, flow=1, card=['Kamai aapki!', ''])),
 (('आख़िरी सवाल। अपना स्टोर आपको मिल सकता है? सौ परसेंट सच।', 'Aakhri sawaal. Apna store aapko mil sakta hai? Sau percent sach.'), 'you', dict(sign=['Apna store', 'mil sakta hai?'], stop=.26, v=.68, go=.76, ok=1, card=['100% sach!', ''])),
 (('कमेंट में स्टोर लिखिए। हम डी एम करेंगे।', 'Comment mein STORE likhiye. Hum DM karenge.'), 'cta', dict(store=1, sc=.84, drive=.3, nosign=1, cx=250, cs=.72, top='Comment kijiye', set='cta'))],
 'Sach ya jhooth? Creators, khel kar dekhiye 🚦', 'Aapke kitne jawaab sahi hue? Number likhiye', '#sachyajhooth', 'Aakhri signal', at=.3, tone='Cheerful and natural, a friendly young creator playing a true or false game with friends, smiling voice, a real little pause before each answer, lively but never shouting')
film(98, 'Jinn-Ki-Chhutti', 'jinn', 'jinn', [
 (('मैं हूँ चिराग़ का जिन्न। तीन इच्छाएँ माँगिए।', 'Main hoon chiraag ka jinn. Teen ichchhaayein maangiye.'), 'hook', dict(who='b', mood='proud')),
 (('मैं क्रिएटर हूँ। मुझे अपने नाम का ऑनलाइन स्टोर चाहिए।', 'Main creator hoon. Mujhe apne naam ka online store chahiye.'), 'you', dict(who='a', mood='proud', wish=['1', 'Apne naam ka store'])),
 (('ये तो कूलेक्स पहले से बना देता है। इंडियन ब्रांड है। दूसरी इच्छा?', 'Ye to Koolex pehle se bana deta hai. Indian brand hai. Doosri ichchha?'), 'offer', dict(who='b', mood='shock', wish=['1', 'Apne naam ka store'], tick=.4, item=['shop', .16, 'KOOLEX', '#e8354a'], glad=1)),
 (('पेमेंट, डिलीवरी और सपोर्ट कोई और सँभाल ले।', 'Payment, delivery aur support koi aur sambhaal le.'), 'you', dict(who='a', mood='proud', wish=['2', 'Kaam koi aur sambhaale'], lit=[['Payment', .08, 640, '#3a57e8'], ['Delivery', .3, 780, '#e07a16'], ['Support', .52, 920, '#7a45d8']])),
 (('वो भी कूलेक्स करता है। मेरे लिए कुछ छोड़ा ही नहीं।', 'Wo bhi Koolex karta hai. Mere liye kuch chhoda hi nahi.'), 'offer', dict(who='b', mood='sulk', wish=['2', 'Kaam koi aur sambhaale'], tick=.3, glad=1, lit=[['Payment', -1, 640, '#17905a'], ['Delivery', -1, 780, '#17905a'], ['Support', -1, 920, '#17905a']])),
 (('और हर सेल पर कमाई मेरी हो?', 'Aur har sale par kamai meri ho?'), 'you', dict(who='a', mood='sulk', wish=['3', 'Har sale par kamai'])),
 (('वो भी होती है। आपको बस शेयर करना है।', 'Wo bhi hoti hai. Aapko bas share karna hai.'), 'offer', dict(who='b', mood='shock', wish=['3', 'Har sale par kamai'], tick=.3, item=['coins', .12, 'KAMAI AAPKI', '#17905a'], glad=1)),
 (('उस स्टोर में मिलेगा क्या?', 'Us store mein milega kya?'), 'you', dict(who='a', mood='glad', top='Store mein kya?')),
 (('कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ। एक मैंने भी रख लिया।', 'Koolhug. Soft toy, garam paani ki bottle ke saath. Ek maine bhi rakh liya.'), 'offer', dict(who='b', mood='glad', item=['toy', .02, 'Toy + bottle', '#e8354a'], glad=1, top='Koolhug')),
 (('पर मेरे फ़ॉलोअर्स कम हैं।', 'Par mere followers kam hain.'), 'you', dict(who='a', mood='proud', hold=1, top='Followers kam hain?')),
 (('कितने भी चलेंगे। बस अकाउंट पब्लिक हो।', 'Kitne bhi chalenge. Bas account public ho.'), 'offer', dict(who='b', mood='proud', glad=1, top='Kitne bhi chalenge', item=['log', .08, 'Account public', '#7a45d8'])),
 (('मैं तो चला छुट्टी पर। आप कमेंट में स्टोर लिखिए, वो डी एम करेंगे।', 'Main to chala chhutti par. Aap comment mein STORE likhiye, wo DM karenge.'), 'cta', dict(who='b', mood='cool', hold=1, leave=.3, store=1, top='Comment kijiye', set='cta'))],
 'Jinn ne teen ichchhaayein maangi… phir khud chhutti par chala gaya 🧞', 'Aap jinn se pehli ichchha kya maangte?', '#jinn', 'Jinn ki zaroorat nahi', at=.44, who='babababababb',
 tone=dict(a='young Indian woman, a creator, natural, curious and a little cheeky, talking to a friend', b='funny, warm, slightly dramatic lamp spirit who slowly realises he has no work left, natural comic timing, never shouting'), cast=[dict(a='Erinome', b='Achird'), dict(a='Leda', b='Iapetus'), dict(a='Leda', b='Achird')])
B0 = 3610
film(99, 'Paani-Ke-Neeche', 'iceberg', 'iceberg', [
 (('लोगों को दिखती है बस तीस सेकंड की रील।', 'Logon ko dikhti hai bas tees second ki reel.'), 'hook', dict(cy=[[0, -240]])),
 (('पर क्रिएटर्स, पानी के नीचे आपकी पूरी दुनिया है।', 'Par creators, paani ke neeche aapki poori duniya hai.'), 'story', dict(cy=[[0, -240], [.3, 640, 2.0]])),
 (('सोचना। लिखना। दस बार शूट। आधी रात की एडिटिंग।', 'Sochna. Likhna. Das baar shoot. Aadhi raat ki editing.'), 'story', dict(cy=[[0, 640], [.02, 760, .7], [.18, 1260, .8], [.36, 1760, .8], [.6, 2260, .9]], tags=[['SOCHNA', 1640, .04, '#e8354a'], ['LIKHNA', 2140, .22, '#e07a16'], ['10 BAAR SHOOT', 2640, .4, '#7a45d8'], ['RAAT KI EDITING', 3140, .64, '#0f7a8a']])),
 (('और सबसे नीचे, लोगों का भरोसा। यही आपका असली ख़ज़ाना है।', 'Aur sabse neeche, logon ka bharosa. Yahi aapka asli khazaana hai.'), 'story', dict(cy=[[0, 2260], [.02, B0, 1.7]], chest=[540, 1.5], glow=.42, big=['Aapka khazaana!', .55])),
 (('पर इस ख़ज़ाने से कमाई अब तक किसी और की हुई।', 'Par is khazaane se kamai ab tak kisi aur ki hui.'), 'sting', dict(cy=[[0, B0]], chest=[540, 1.5], steal=.36)),
 (KX, 'offer', dict(cy=[[0, B0]], sub=.02, store=1, rise=.5, top='Koolex: Indian brand')),
 (KH, 'offer', dict(cy=[[0, B0]], store=1, dim=1, top='Koolhug', pop=[['toy:purple', 540, 900, 1375, .06]])),
 (EA, 'offer', dict(cy=[[0, B0]], chest=[540, 1.25], refill=1, flow=1, top='Har sale par kamai', fish=[['Payment', 'hum karenge', .57, 190, 620, '#ff6f7d'], ['Delivery', 'hum karenge', .68, 540, 840, '#ff9d2e'], ['Support', 'hum karenge', .79, 890, 620, '#a88bff']])),
 (FO, 'offer', dict(cy=[[0, B0]], chest=[540, 1.0], top='Koi bhi creator', fish=[['Followers', 'kitne bhi', .04, 290, 660, '#a88bff', 1.15], ['Account', 'public ho', .5, 790, 660, '#ff6f7d', 1.15]])),
 (('अब कमाई भी आपकी।' + END[0], 'Ab kamai bhi aapki.' + END[1]), 'cta', dict(cy=[[0, B0]], store=1, sw=640, top='Comment kijiye', set='cta'))],
 'Log sirf reel dekhte hain. Paani ke neeche ki duniya nahi 🧊', 'Aapki reel ke neeche sabse zyada mehnat kis cheez ki hai?', '#behindthescenes', 'Khazaana aapka')
film(100, 'Chai-Par-Baat', 'tapri', 'tapri', [
 (('सुनो, तुम्हारी रील देखकर मैंने वही बोतल ख़रीद ली।', 'Suno, tumhari reel dekhkar maine wahi bottle khareed li.'), 'hook', dict(who='a')),
 (('सच में? मुझे तो पता भी नहीं चला।', 'Sach mein? Mujhe to pata bhi nahi chala.'), 'you', dict(who='b', mb='wow', show=[['reel', .02]])),
 (('तो उस सेल पर तुम्हें क्या मिला?', 'To us sale par tumhein kya mila?'), 'you', dict(who='a', ma='think', mb='think', show=[['reel', -1]])),
 (('एक थैंक यू।', 'Ek thank you.'), 'sting', dict(who='b', mb='sad', ma='wow', show=[['text', .05, 'THANK YOU', 540, '#7a8299']])),
 (('तो अपना स्टोर क्यों नहीं खोलतीं?', 'To apna store kyun nahi kholti?'), 'you', dict(who='a', mb='think', show=[['text', .1, 'Apna store?', 540, '#e07a16']])),
 (('पेमेंट, डिलीवरी, सपोर्ट। ये सब कौन सँभालेगा?', 'Payment, delivery, support. Ye sab kaun sambhaalega?'), 'you', dict(who='b', mb='sad', show=[['box', .02, 'Payment', 210, '#3a57e8'], ['box', .2, 'Delivery', 540, '#e07a16'], ['box', .36, 'Support', 870, '#7a45d8']])),
 (('कूलेक्स। इंडियन ब्रांड है। वो क्रिएटर्स के नाम का ऑनलाइन स्टोर बनाता है। बाक़ी काम भी उनका।', 'Koolex. Indian brand hai. Wo creators ke naam ka online store banata hai. Baaki kaam bhi unka.'), 'offer', dict(who='a', mb='wow', shop=470, open=.3, top='Koolex: Indian brand')),
 (('और उसमें मिलता क्या है?', 'Aur usme milta kya hai?'), 'you', dict(who='b', mb='think', shop=470, top='Store mein kya?')),
 (('कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Koolhug. Soft toy, garam paani ki bottle ke saath.'), 'offer', dict(who='a', dim=1, top='Koolhug', pop=[['toy:blue', 540, 900, 1375, .02]])),
 (('पर मेरे फ़ॉलोअर्स तो कम हैं।', 'Par mere followers to kam hain.'), 'you', dict(who='b', mb='sad', show=[['text', .08, 'Followers kam hain', 540, '#7a8299']])),
 (('कितने भी चलेंगे। बस अकाउंट पब्लिक हो। और हर सेल पर कमाई तुम्हारी।', 'Kitne bhi chalenge. Bas account public ho. Aur har sale par kamai tumhari.'), 'offer', dict(who='a', mb='wow', show=[['log', .02], ['coins', .62]])),
 (('तो मुझे करना क्या है?', 'To mujhe karna kya hai?'), 'you', dict(who='b', show=[['coins', -1]])),
 (('कमेंट में स्टोर लिखो। वो डी एम करेंगे। और आज की चाय तुम्हारी तरफ़ से।', 'Comment mein STORE likho. Wo DM karenge. Aur aaj ki chai tumhari taraf se.'), 'cta', dict(who='a', mb='wow', top='Comment kijiye', set='cta'))],
 'Do dost, do chai aur ek sawaal ☕', 'Aapki reel dekhkar kisi ne kuch khareeda hai?', '#chai', 'Agli chai aapki', at=.13, who='ababababababa',
 tone=dict(a='relaxed young Indian man chatting with a close friend over tea, warm, natural, slightly teasing', b='young Indian woman, a creator, chatting with a close friend over tea, natural, expressive, a little shy about money'), cast=[dict(a='Achird', b='Erinome'), dict(a='Iapetus', b='Leda'), dict(a='Achird', b='Leda')])
film(101, 'Live-Commentary', 'commentary', 'commentary', [
 (('नमस्कार। आज मैदान में उतरे हैं, एक क्रिएटर।', 'Namaskar. Aaj maidaan mein utre hain, ek creator.'), 'hook', dict(who='a')),
 (('और ये लीजिए, बारहवाँ रीटेक। क्या मेहनत है।', 'Aur ye lijiye, baarahvaan retake. Kya mehnat hai.'), 'story', dict(who='b', scr='retake', ma='wow')),
 (('रील गई हवा में। और ये हुई वायरल। छक्का!', 'Reel gayi hawa mein. Aur ye hui viral. Chhakka!'), 'story', dict(who='a', scr='six', mb='wow')),
 (('लोग ख़रीद भी रहे हैं। पर रन गए किसके खाते में?', 'Log khareed bhi rahe hain. Par run gaye kiske khaate mein?'), 'sting', dict(who='b', scr='score', at=.55, ma='think')),
 (('अरे, किसी और की टीम को।', 'Are, kisi aur ki team ko.'), 'sting', dict(who='a', scr='score', at=-1, mb='sad')),
 (('ये तो नाइंसाफ़ी है। पर रुकिए, मैदान में आ रहा है कूलेक्स।', 'Ye to naainsaafi hai. Par rukiye, maidaan mein aa raha hai Koolex.'), 'offer', dict(who='b', scr='entry', ma='wow')),
 (('इंडियन ब्रांड है। क्रिएटर को उनके नाम का ऑनलाइन स्टोर बनाकर देता है।', 'Indian brand hai. Creator ko unke naam ka online store banakar deta hai.'), 'offer', dict(who='a', scr='store')),
 (('स्टोर में है कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Store mein hai Koolhug. Soft toy, garam paani ki bottle ke saath.'), 'offer', dict(who='b', scr='toy')),
 (('पेमेंट, डिलीवरी, सपोर्ट। पूरी फ़ील्डिंग कूलेक्स की।', 'Payment, delivery, support. Poori fielding Koolex ki.'), 'offer', dict(who='a', scr='field', lit=[.02, .2, .38], mb='wow')),
 (('और अब हर सेल पर, रन क्रिएटर के खाते में।', 'Aur ab har sale par, run creator ke khaate mein.'), 'you', dict(who='b', scr='score', own=1, at=.35)),
 (('फ़ॉलोअर्स कितने भी हों। बस अकाउंट पब्लिक हो।', 'Followers kitne bhi hon. Bas account public ho.'), 'offer', dict(who='a', scr='log')),
 (('आप भी खेलेंगे? कमेंट में स्टोर लिखिए। वो डी एम करेंगे।', 'Aap bhi khelenge? Comment mein STORE likhiye. Wo DM karenge.'), 'cta', dict(who='b', ma='wow', top='Comment kijiye', set='cta'))],
 'Agar creator ke din ki live commentary hoti 🏏🎙️', 'Aapke aaj ke din ki commentary ek line mein likhiye', '#cricketlovers', 'Agla chhakka aapka', at=.4, who='abababababab',
 tone=dict(a='lively, friendly Indian cricket commentator, natural excitement, warm, never shouting', b='senior Indian cricket commentator, calm, witty and warm, natural, dry humour'), cast=[dict(a='Achird', b='Iapetus'), dict(a='Iapetus', b='Achird'), dict(a='Achird', b='Charon')])
film(102, 'Khoya-Paaya', 'khoya', 'khoya', [
 (('नमस्ते। मैं क्रिएटर हूँ। मेरा कुछ खो गया है।', 'Namaste. Main creator hoon. Mera kuch kho gaya hai.'), 'hook', dict(who='b', bell=1, mb='sad')),
 (('छाता? चश्मा? या एक जूता?', 'Chhaata? Chashma? Ya ek joota?'), 'story', dict(who='a', point=[['umb', .02, 210], ['spec', .34, 540], ['shoe', .66, 870]], mb='think')),
 (('नहीं। रील तो चलती है। पर कमाई हाथ नहीं आती।', 'Nahi. Reel to chalti hai. Par kamai haath nahi aati.'), 'sting', dict(who='b', mb='sad', ma='think', show=[['text', .45, 'Kamai kahan hai?', 540, '#e8354a']])),
 (('अच्छा, आप हैं! आपका डिब्बा तो कब से यहीं पड़ा है।', 'Achha, aap hain! Aapka dibba to kab se yahin pada hai.'), 'story', dict(who='a', ma='wow', mb='wow', drop=.45)),
 (('मेरा डिब्बा? इसमें है क्या?', 'Mera dibba? Isme hai kya?'), 'you', dict(who='b', mb='wow', pbox=1)),
 (('आपके नाम का ऑनलाइन स्टोर। कूलेक्स ने बनाया है। इंडियन ब्रांड है।', 'Aapke naam ka online store. Koolex ne banaya hai. Indian brand hai.'), 'offer', dict(who='a', mb='wow', lid=.04, shop=540, rise=.08, top='Koolex: Indian brand')),
 (('और इसमें मिलेगा क्या?', 'Aur isme milega kya?'), 'you', dict(who='b', mb='think', opened=1, shop=540, top='Store mein kya?')),
 (('कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Koolhug. Soft toy, garam paani ki bottle ke saath.'), 'offer', dict(who='a', opened=1, dim=1, top='Koolhug', pop=[['toy:pink', 540, 900, 1375, .02]])),
 (('पेमेंट और डिलीवरी कौन देखेगा?', 'Payment aur delivery kaun dekhega?'), 'you', dict(who='b', mb='think', opened=1, show=[['box', .02, 'Payment', 210, '#3a57e8'], ['box', .3, 'Delivery', 540, '#e07a16'], ['box', .5, 'Support', 870, '#7a45d8']])),
 (('सब कूलेक्स। और हर सेल पर कमाई आपकी।', 'Sab Koolex. Aur har sale par kamai aapki.'), 'offer', dict(who='a', mb='wow', opened=1, show=[['coins', .3]])),
 (('पर मेरे फ़ॉलोअर्स कम हैं।', 'Par mere followers kam hain.'), 'you', dict(who='b', mb='sad', opened=1, show=[['text', .08, 'Followers kam hain', 540, '#5d6b7e']])),
 (('कितने भी चलेंगे। बस अकाउंट पब्लिक हो।', 'Kitne bhi chalenge. Bas account public ho.'), 'offer', dict(who='a', opened=1, show=[['log', .02]])),
 (('कमेंट में स्टोर लिखिए। वो डी एम करेंगे। और हाँ, ये एक जूता भी लेते जाइए।', 'Comment mein STORE likhiye. Wo DM karenge. Aur haan, ye ek joota bhi lete jaaiye.'), 'cta', dict(who='a', mb='wow', opened=1, shoe=.68, top='Comment kijiye', set='cta'))],
 'Khoya Paaya counter par ek dibba kab se pada hai. Us par aapka naam hai 📦', 'Aapka kya kho gaya hai? Neend, chain ya kamai?', '#khoyapaaya', 'Apna dibba le jaaiye', at=.12, who='babababababaa',
 tone=dict(a='older Indian man at a lost and found counter, kind, dry humour, unhurried and natural', b='young Indian woman, a creator, natural, a little lost at first, then delighted'), cast=[dict(a='Iapetus', b='Erinome'), dict(a='Achird', b='Erinome'), dict(a='Charon', b='Leda')])
film(103, 'Pehla-Dhakka', 'domino', 'domino', [
 (('एक रील क्या क्या कर सकती है? ज़रा देखिए।', 'Ek reel kya kya kar sakti hai? Zara dekhiye.'), 'hook', dict(chain=2, poke=.9)),
 (('रील से व्यू। व्यू से भरोसा। और भरोसे से ऑर्डर।', 'Reel se view. View se bharosa. Aur bharose se order.'), 'story', dict(chain=1, falls=[.02, .3, .55, .84])),
 (('ऑर्डर से कमाई भी हुई। पर वो किसी और की तरफ़ लुढ़क गई।', 'Order se kamai bhi hui. Par wo kisi aur ki taraf ludhak gayi.'), 'sting', dict(chain=1, roll=.42, big=['Kamai!', .1, '#c07f00'])),
 (('क्रिएटर्स, पहला धक्का आपका था। तो कमाई भी आपकी होनी चाहिए।', 'Creators, pehla dhakka aapka tha. To kamai bhi aapki honi chahiye.'), 'you', dict(chain=2, poke=.12, wig=1, girl=1, bg=['#ffd0b0', '#fff0c9'], big=['Pehla dhakka AAPKA!', .2])),
 (('कूलेक्स एक इंडियन ब्रांड है। हम बस दिशा बदलते हैं। आपके नाम के ऑनलाइन स्टोर की तरफ़।', 'Koolex ek Indian brand hai. Hum bas disha badalte hain. Aapke naam ke online store ki taraf.'), 'offer', dict(bg=['#a9e4ff', '#e9fbff'], turn=.42, rise=.62, top='Koolex: Indian brand')),
 (KH, 'offer', dict(bg=['#a9e4ff', '#e9fbff'], store=1, dim=1, top='Koolhug', pop=[['toy:purple', 540, 900, 1375, .05]])),
 (EA, 'offer', dict(bg=['#c8f5d8', '#f3ffe9'], flow=1, top='Har sale par kamai', drop=[['Payment', 'hum karenge', .57, 192, '#3a57e8', 310, 340], ['Delivery', 'hum karenge', .68, 540, '#e07a16', 310, 340], ['Support', 'hum karenge', .79, 888, '#7a45d8', 310, 340]])),
 (FO, 'offer', dict(bg=['#ffe3b0', '#fff6dc'], top='Koi bhi creator', drop=[['Followers', 'kitne bhi', .03, 285, '#7a45d8', 440, 420], ['Account', 'public ho', .5, 795, '#e8354a', 440, 420]])),
 (('अब अगला धक्का आपका।' + END[0], 'Ab agla dhakka aapka.' + END[1]), 'cta', dict(bg=['#cdbcff', '#ffe3f1'], store=1, sw=620, top='Comment kijiye', set='cta'))],
 'Ek reel girti hai… aur phir sab kuch hil jaata hai 🎯', 'Aapki reel ne sabse bada kya kiya hai?', '#satisfying', 'Pehla dhakka aapka', at=.46)
film(104, 'Shak-Kijiye', 'scanner', 'scanner', [
 (('एक अनजान ब्रांड कहे, आपका अपना स्टोर बना देंगे। शक होगा ना?', 'Ek anjaan brand kahe, aapka apna store bana denge. Shak hoga na?'), 'hook', dict(alarm=1, c='#e8354a')),
 (('होना भी चाहिए। इसलिए क्रिएटर्स, हमें अच्छे से जाँचिए।', 'Hona bhi chahiye. Isliye creators, humein achhe se jaanchiye.'), 'you', dict(wait=1, c='#e8354a', big=['Humein jaanchiye!', .42, '#17905a'])),
 (('हम कौन हैं? कूलेक्स। इंडियन ब्रांड। कूलेक्स डॉट इन पर ख़ुद देख लीजिए।', 'Hum kaun hain? Koolex. Indian brand. koolex.in par khud dekh lijiye.'), 'offer', dict(bag=1, x='id', num='1', c='#3a57e8', q='Hum kaun hain?', ok=.19, res=[['text', .19, 540, 'KOOLEX', 'Indian brand  |  koolex.in', '#e8354a']])),
 (('बिकेगा क्या? कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Bikega kya? Koolhug. Soft toy, garam paani ki bottle ke saath.'), 'offer', dict(bag=1, x='toy', num='2', c='#e07a16', q='Bikega kya?', ok=.24, dim=.26, pop=[['toy:blue', 540, 900, 1375, .9]])),
 (('काम कौन करेगा? पेमेंट, डिलीवरी और सपोर्ट, सब हम।', 'Kaam kaun karega? Payment, delivery aur support, sab hum.'), 'offer', dict(bag=1, x='gear', num='3', c='#7a45d8', q='Kaam kaun karega?', ok=.76, res=[['box', .32, 200, 'Payment', '', '#3a57e8'], ['box', .47, 540, 'Delivery', '', '#e07a16'], ['box', .62, 880, 'Support', '', '#7a45d8']])),
 (('आपको क्या मिलेगा? आपके नाम का ऑनलाइन स्टोर। और हर सेल पर कमाई।', 'Aapko kya milega? Aapke naam ka online store. Aur har sale par kamai.'), 'you', dict(bag=1, x='shop', num='4', c='#17905a', q='Aapko kya milega?', ok=.28, res=[['shop', .28, 280], ['text', .66, 770, 'Kamai', 'har sale par', '#17905a', 460]])),
 (('कौन जुड़ सकता है? फ़ॉलोअर्स कितने भी हों। बस अकाउंट पब्लिक हो।', 'Kaun jud sakta hai? Followers kitne bhi hon. Bas account public ho.'), 'offer', dict(bag=1, x='log', num='5', c='#e8354a', q='Kaun jud sakta hai?', ok=.3, res=[['text', .3, 290, 'Followers', 'kitne bhi', '#7a45d8', 460], ['text', .62, 790, 'Account', 'public ho', '#3a57e8', 460]])),
 (('जाँच पूरी। कमेंट में स्टोर लिखिए। हम डी एम करेंगे, वहाँ भी सब पूछिए।', 'Jaanch poori. Comment mein STORE likhiye. Hum DM karenge, wahan bhi sab poochiye.'), 'cta', dict(shopout=1, nobag=1, **{'pass': 1}, top='Comment kijiye', set='cta'))],
 'Shak kijiye. Phir jaanchiye. 🛄', 'Aapka sabse bada sawaal kya hai? Yahin poochiye', '#sachkya', 'Jaanch poori', at=.2)
film(105, 'Do-Mummy', 'balcony', 'balcony', [
 (('सुनिए, आपकी बेटी दिन भर फ़ोन पर क्या करती है?', 'Suniye, aapki beti din bhar phone par kya karti hai?'), 'hook', dict(who='a', ma='think')),
 (('रील बनाती है। क्रिएटर है।', 'Reel banati hai. Creator hai.'), 'story', dict(who='b', ma='wow', show=[['text', .4, 'CREATOR hai!', 540, '#7a45d8']])),
 (('अच्छा? तो कुछ कमाती भी है?', 'Achha? To kuch kamaati bhi hai?'), 'story', dict(who='a', ma='think', mb='think')),
 (('लोग उसकी रील देखकर सामान ख़रीदते हैं। और उसे मिलता है, थैंक यू।', 'Log uski reel dekhkar saamaan khareedte hain. Aur use milta hai, thank you.'), 'sting', dict(who='b', mb='sad', ma='wow', show=[['reel', .04], ['text', .78, 'THANK YOU', 540, '#7a8299']])),
 (('थैंक यू से घर चलता है क्या?', 'Thank you se ghar chalta hai kya?'), 'sting', dict(who='a', ma='wow', mb='sad', show=[['text', -1, 'THANK YOU', 540, '#7a8299']])),
 (('इसीलिए अब उसके नाम का ऑनलाइन स्टोर बनेगा। कूलेक्स बनाता है। इंडियन ब्रांड है।', 'Isiliye ab uske naam ka online store banega. Koolex banata hai. Indian brand hai.'), 'offer', dict(who='b', ma='wow', shop=470, open=.22, top='Koolex: Indian brand')),
 (('और उसमें बिकता क्या है?', 'Aur usme bikta kya hai?'), 'you', dict(who='a', ma='think', shop=470, top='Store mein kya?')),
 (('कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Koolhug. Soft toy, garam paani ki bottle ke saath.'), 'offer', dict(who='b', dim=1, top='Koolhug', pop=[['toy:pink', 540, 900, 1375, .02]])),
 (('पेमेंट, डिलीवरी, सपोर्ट? वो सब?', 'Payment, delivery, support? Wo sab?'), 'you', dict(who='a', ma='think', show=[['box', .02, 'Payment', 210, '#3a57e8'], ['box', .24, 'Delivery', 540, '#e07a16'], ['box', .44, 'Support', 870, '#7a45d8']])),
 (('वो सब कूलेक्स का। और हर सेल पर कमाई बेटी की।', 'Wo sab Koolex ka. Aur har sale par kamai beti ki.'), 'offer', dict(who='b', ma='wow', show=[['coins', .36]])),
 (('मेरा बेटा भी रील बनाता है। पर फ़ॉलोअर्स कम हैं।', 'Mera beta bhi reel banata hai. Par followers kam hain.'), 'you', dict(who='a', ma='sad', show=[['text', .6, 'Followers kam hain', 540, '#5d6b7e']])),
 (('कितने भी चलेंगे, बस अकाउंट पब्लिक हो। उससे कहिए, कमेंट में स्टोर लिखे। वो डी एम करेंगे।', 'Kitne bhi chalenge, bas account public ho. Usse kahiye, comment mein STORE likhe. Wo DM karenge.'), 'cta', dict(who='b', ma='wow', top='Comment kijiye', set='cta'))],
 'Do mummy, ek balcony aur ek bada sawaal 😄', 'Aapki mummy aapke kaam ko kya bolti hain?', '#mummy', 'Mummy ko bhi bataiye', at=.56, who='abababababab',
 tone=dict(a='middle-aged Indian mother gossiping on the balcony, curious, warm, playful, natural', b='middle-aged Indian mother, proud of her daughter, warm and matter of fact, natural'), cast=[dict(a='Gacrux', b='Sulafat'), dict(a='Gacrux', b='Erinome'), dict(a='Kore', b='Gacrux')])
film(106, 'Mehnat-Machine', 'vending', 'vending', [
 (('इस मशीन में मेहनत डालिए। देखिए, क्या निकलता है।', 'Is machine mein mehnat daaliye. Dekhiye, kya nikalta hai.'), 'hook', dict(girl=1)),
 (('एक रील डाली। थैंक यू निकला।', 'Ek reel daali. Thank you nikla.'), 'story', dict(girl=1, **{'in': [.08]}, out=[['ty', .5, 620, -.08]], count=[['1 reel', .06, '#7a45d8'], ['1 thank you', .52, '#e8354a']])),
 (('दस रील डालीं। दस थैंक यू निकले। और तीन दिल।', 'Das reel daali. Das thank you nikle. Aur teen dil.'), 'story', dict(girl=1, **{'in': [.02, .08, .14, .2, .26]}, out=[['ty', .36, 420, -.2], ['ty', .41, 760, .16], ['ty', .46, 590, .05], ['ty', .51, 890, -.12], ['ty', .56, 500, .22], ['ty', .6, 700, -.24], ['heart', .8, 610, .06]], count=[['10 reels', .03, '#7a45d8'], ['10 thank you', .4, '#e8354a'], ['aur 3 dil', .8, '#e0508a']])),
 (('क्रिएटर्स, मशीन ख़राब नहीं है। बस, ये मशीन किसी और की है।', 'Creators, machine kharaab nahi hai. Bas, ye machine kisi aur ki hai.'), 'sting', dict(girl=1, sign=.6, out=[['ty', -9, 420, -.2], ['ty', -9, 890, -.12], ['ty', -9, 620, .1]], big=['Kisi aur ki machine!', .64, '#46527a'])),
 (('कूलेक्स एक इंडियन ब्रांड है। हम आपको आपकी अपनी मशीन देते हैं। आपके नाम का ऑनलाइन स्टोर।', 'Koolex ek Indian brand hai. Hum aapko aapki apni machine dete hain. Aapke naam ka online store.'), 'offer', dict(swap=.32, girl=2, top='Koolex: Indian brand')),
 (KH, 'offer', dict(own=1, dim=1, top='Koolhug', pop=[['toy:blue', 540, 900, 1385, .05]])),
 (EA, 'offer', dict(own=1, girl=2, flow=1, top='Har sale par kamai', slots=[['Payment', 'hum karenge', .57, 192, '#3a57e8'], ['Delivery', 'hum karenge', .68, 540, '#e07a16'], ['Support', 'hum karenge', .79, 888, '#7a45d8']])),
 (FO, 'offer', dict(own=1, girl=2, top='Koi bhi creator', slots=[['Followers', 'kitne bhi', .04, 285, '#7a45d8', 440], ['Account', 'public ho', .5, 795, '#3a57e8', 440]])),
 (('अब अपनी मशीन चलाइए।' + END[0], 'Ab apni machine chalaiye.' + END[1]), 'cta', dict(own=1, girl=2, top='Comment kijiye', set='cta'))],
 'Mehnat daali. Thank you nikla. 🎰', 'Aapki machine se aaj kya nikla?', '#thankyou', 'Apni machine', at=.46)
film(107, 'Aaina-Bolta-Hai', 'aaina', 'aaina', [
 (('आईना, आईना, बताओ। सबसे मेहनती क्रिएटर कौन?', 'Aaina, aaina, batao. Sabse mehnati creator kaun?'), 'hook', dict(who='a', ma='think')),
 (('आप। रात के दो बजे भी एडिट कर रही हैं।', 'Aap. Raat ke do baje bhi edit kar rahi hain.'), 'story', dict(who='b', ma='wow', show=[['text', .16, 'Raat ke 2 baje', 540, '#3a57e8']])),
 (('और सबसे ज़्यादा कमाता कौन है?', 'Aur sabse zyada kamaata kaun hai?'), 'story', dict(who='a', ma='smile', mb='think')),
 (('वो, जिसका सामान आपकी रील से बिकता है।', 'Wo, jiska saamaan aapki reel se bikta hai.'), 'sting', dict(who='b', mb='sad', ma='wow', show=[['reel', .2]])),
 (('ये तो ग़लत बात है।', 'Ye to galat baat hai.'), 'sting', dict(who='a', ma='sad', mb='smile', show=[['reel', -1]])),
 (('तो अपना स्टोर खोलिए। कूलेक्स इंडियन ब्रांड है। वो आपके नाम का ऑनलाइन स्टोर बनाता है।', 'To apna store kholiye. Koolex Indian brand hai. Wo aapke naam ka online store banata hai.'), 'offer', dict(who='b', lit=1, ma='wow', shop=470, open=.12, top='Koolex: Indian brand')),
 (('उसमें बिकेगा क्या?', 'Usme bikega kya?'), 'you', dict(who='a', lit=1, ma='think', shop=470, top='Store mein kya?')),
 (('कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Koolhug. Soft toy, garam paani ki bottle ke saath.'), 'offer', dict(who='b', lit=1, dim=1, top='Koolhug', pop=[['toy:purple', 540, 900, 1375, .02]])),
 (('पेमेंट, डिलीवरी, सपोर्ट। ये सब मुझसे नहीं होगा।', 'Payment, delivery, support. Ye sab mujhse nahi hoga.'), 'you', dict(who='a', lit=1, ma='sad', show=[['box', .02, 'Payment', 210, '#3a57e8'], ['box', .2, 'Delivery', 540, '#e07a16'], ['box', .36, 'Support', 870, '#7a45d8']])),
 (('वो सब कूलेक्स करता है। आप बस शेयर कीजिए। हर सेल पर कमाई आपकी।', 'Wo sab Koolex karta hai. Aap bas share kijiye. Har sale par kamai aapki.'), 'offer', dict(who='b', lit=1, ma='wow', show=[['text', .04, 'Sab Koolex karega', 540, '#7a45d8'], ['coins', .6]])),
 (('फ़ॉलोअर्स कम हों, तो भी?', 'Followers kam hon, to bhi?'), 'you', dict(who='a', lit=1, ma='think', show=[['text', .1, 'Followers kam?', 540, '#5d6b7e']])),
 (('कितने भी चलेंगे। बस अकाउंट पब्लिक हो।', 'Kitne bhi chalenge. Bas account public ho.'), 'offer', dict(who='b', lit=1, show=[['log', .03]])),
 (('आईना, आईना, अब मैं क्या करूँ?', 'Aaina, aaina, ab main kya karun?'), 'you', dict(who='a', lit=1, ma='smile')),
 (('कमेंट में स्टोर लिखिए। कूलेक्स आपको डी एम करेगा।', 'Comment mein STORE likhiye. Koolex aapko DM karega.'), 'cta', dict(who='b', lit=1, ma='wow', top='Comment kijiye', set='cta'))],
 'Aaina, aaina, batao: sabse mehnati creator kaun? 🪞', 'Aapka aaina aapse kya kehta?', '#aaina', 'Aaine ne sach bol diya', at=.2, who='ababababababab',
 tone=dict(a='young Indian creator, tired but playful, talking to her own mirror late at night, natural', b='a wise, warm, slightly cheeky magical mirror, calm and caring, natural'), cast=[dict(a='Leda', b='Gacrux'), dict(a='Leda', b='Sulafat'), dict(a='Kore', b='Gacrux')])
film(108, 'Do-Hazaar-Sattaais', 'samay', 'samay', [
 (('ये टाइम मशीन है। चलिए, आपका अगला साल देखते हैं।', 'Ye time machine hai. Chaliye, aapka agla saal dekhte hain.'), 'hook', dict(see='tunnel', yr='2026')),
 (('पहला रास्ता। सब वैसा ही है। रील आपकी, और बदले में थैंक यू।', 'Pehla raasta. Sab waisa hi hai. Reel aapki, aur badle mein thank you.'), 'story', dict(jump=0, land=.2, see='sad', ty=.62, top='Raasta 1')),
 (('साल बदल गया। पर कमाई नहीं बदली।', 'Saal badal gaya. Par kamai nahi badli.'), 'sting', dict(see='sad', ty=-9, big=['Kamai wahi ki wahi', .5, '#5d6b7e'])),
 (('क्रिएटर्स, अब दूसरा रास्ता देखिए। यहाँ एक दुकान पर आपका नाम लिखा है।', 'Creators, ab doosra raasta dekhiye. Yahan ek dukaan par aapka naam likha hai.'), 'you', dict(jump=.12, land=.46, **{'from': 'sad'}, y0='2027', see='good', shopat=.62, top='Raasta 2')),
 (('ये दुकान कूलेक्स ने बनाई। कूलेक्स एक इंडियन ब्रांड है। ये आपका ऑनलाइन स्टोर है।', 'Ye dukaan Koolex ne banayi. Koolex ek Indian brand hai. Ye aapka online store hai.'), 'offer', dict(see='good', top='Koolex: Indian brand')),
 (KH, 'offer', dict(see='good', dim=1, top='Koolhug', pop=[['toy:pink', 540, 900, 1385, .05]])),
 (EA, 'offer', dict(see='good', flow=1, top='Har sale par kamai', slots=[['Payment', 'hum karenge', .57, 192, '#3a57e8'], ['Delivery', 'hum karenge', .68, 540, '#e07a16'], ['Support', 'hum karenge', .79, 888, '#7a45d8']])),
 (FO, 'offer', dict(see='good', top='Koi bhi creator', slots=[['Followers', 'kitne bhi', .04, 285, '#7a45d8', 440], ['Account', 'public ho', .5, 795, '#3a57e8', 440]])),
 (('दूसरा रास्ता आज से शुरू होता है।' + END[0], 'Doosra raasta aaj se shuru hota hai.' + END[1]), 'cta', dict(see='good', top='Comment kijiye', set='cta'))],
 '2027 ke do raaste. Aap kaunsa chunenge? ⏳', 'Raasta 1 ya raasta 2?', '#newyear2027', 'Raasta 2', at=.5)
film(109, 'Exposure-Ka-Bhoot', 'bhoot', 'bhoot', [
 (('मैं एक्सपोज़र का भूत हूँ! पैसे नहीं, सिर्फ़ एक्सपोज़र दूँगा!', 'Main exposure ka bhoot hoon! Paise nahi, sirf exposure doonga!'), 'hook', dict(who='b', mb='boo', ma='wow')),
 (('अरे, आप फिर आ गए?', 'Arre, aap phir aa gaye?'), 'story', dict(who='a', ma='think')),
 (('मैं तो हर डी एम में आता हूँ। फ़्री में रील बना दो।', 'Main to har DM mein aata hoon. Free mein reel bana do.'), 'story', dict(who='b', mb='boo', show=[['text', .5, 'Free mein reel?', 540, '#7a45d8']])),
 (('और एक्सपोज़र से बिजली का बिल भरता है क्या?', 'Aur exposure se bijli ka bill bharta hai kya?'), 'sting', dict(who='a', ma='think', mb='smile', show=[['text', .4, 'Bijli ka bill?', 540, '#e07a16']])),
 (('नहीं। इसीलिए तो अंधेरा है।', 'Nahi. Isiliye to andhera hai.'), 'sting', dict(who='b', mb='sad', ma='smile')),
 (('तो सुनिए। कूलेक्स इंडियन ब्रांड है। वो क्रिएटर के नाम का ऑनलाइन स्टोर बनाता है।', 'To suniye. Koolex Indian brand hai. Wo creator ke naam ka online store banata hai.'), 'offer', dict(who='a', on=.18, ma='wow', shop=440, open=.3, top='Koolex: Indian brand')),
 (('स्टोर? उसमें क्या बिकता है?', 'Store? Usme kya bikta hai?'), 'you', dict(who='b', on=-1, shop=440, top='Store mein kya?')),
 (('कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Koolhug. Soft toy, garam paani ki bottle ke saath.'), 'offer', dict(who='a', on=-1, dim=1, top='Koolhug', pop=[['toy:blue', 540, 900, 1375, .02]])),
 (('और पैसे किसे मिलते हैं?', 'Aur paise kise milte hain?'), 'you', dict(who='b', on=-1, ma='wow', show=[['text', .2, 'Paise kise?', 540, '#5d6b7e']])),
 (('हर सेल पर क्रिएटर को। पेमेंट, डिलीवरी, सपोर्ट, सब कूलेक्स करता है।', 'Har sale par creator ko. Payment, delivery, support, sab Koolex karta hai.'), 'offer', dict(who='a', on=-1, ma='wow', show=[['coins', .02], ['text', .44, 'Baaki sab Koolex', 540, '#7a45d8']])),
 (('फ़ॉलोअर्स कम हों, तो भी?', 'Followers kam hon, to bhi?'), 'you', dict(who='b', on=-1, mb='sad', show=[['text', .1, 'Followers kam?', 540, '#5d6b7e']])),
 (('कितने भी चलेंगे। बस अकाउंट पब्लिक हो।', 'Kitne bhi chalenge. Bas account public ho.'), 'offer', dict(who='a', on=-1, show=[['log', .03]])),
 (('मैं भी क्रिएटर बनूँगा! क्या करना है?', 'Main bhi creator banunga! Kya karna hai?'), 'you', dict(who='b', on=-1, ma='wow')),
 (('कमेंट में स्टोर लिखिए। कूलेक्स आपको डी एम करेगा।', 'Comment mein STORE likhiye. Koolex aapko DM karega.'), 'cta', dict(who='a', on=-1, ma='smile', top='Comment kijiye', set='cta'))],
 'Exposure ka bhoot aapke DM mein bhi aata hai? 👻', 'Is bhoot ne aapko aakhri baar kya kaha tha?', '#bhoot', 'Bhoot bhagaane ka mantra', at=.2, who='bababababababa',
 tone=dict(a='young Indian woman creator, calm, amused, natural comic timing', b='a silly, harmless ghost with a playful spooky voice, funny, warm'), cast=[dict(a='Leda', b='Achird'), dict(a='Kore', b='Puck'), dict(a='Leda', b='Iapetus')])
film(110, 'Aap-So-Jaaiye', 'lori', 'lori', [
 (('आप सो जाइए। आपकी रील अभी जाग रही है।', 'Aap so jaaiye. Aapki reel abhi jaag rahi hai.'), 'hook', dict(fly=1)),
 (('रात के तीन बजे, कोई उसे देख रहा है। कोई सेव कर रहा है। कोई उसे देखकर कुछ ख़रीद रहा है।', 'Raat ke teen baje, koi use dekh raha hai. Koi save kar raha hai. Koi use dekhkar kuch khareed raha hai.'), 'story', dict(fly=1, count=[['Raat 3 baje', .03, '#3a57e8'], ['Dekha', .28, '#7a45d8'], ['Save kiya', .48, '#e0508a'], ['Khareeda', .72, '#17905a']])),
 (('सुबह हुई। और आपके पास क्या आया? बस एक थैंक यू।', 'Subah hui. Aur aapke paas kya aaya? Bas ek thank you.'), 'sting', dict(dawn=.02, wake=1, note=.72)),
 (('क्रिएटर्स, आपकी रील रात भर काम करती है। अब वो आपके लिए काम करे।', 'Creators, aapki reel raat bhar kaam karti hai. Ab wo aapke liye kaam kare.'), 'you', dict(fly=1, big=['Ab AAPKE liye!', .6, '#7a45d8'])),
 (KX, 'offer', dict(dream=.4, top='Koolex: Indian brand')),
 (KH, 'offer', dict(dim=1, top='Koolhug', pop=[['toy:pink', 540, 900, 1385, .05]])),
 (EA, 'offer', dict(toy=1, fly=2, top='Har sale par kamai', slots=[['Payment', 'hum karenge', .57, 192, '#3a57e8'], ['Delivery', 'hum karenge', .68, 540, '#e07a16'], ['Support', 'hum karenge', .79, 888, '#7a45d8']])),
 (FO, 'offer', dict(toy=1, fly=1, top='Koi bhi creator', slots=[['Followers', 'kitne bhi', .04, 285, '#7a45d8', 440], ['Account', 'public ho', .5, 795, '#3a57e8', 440]])),
 (('सोने से पहले, बस एक काम।' + END[0], 'Sone se pehle, bas ek kaam.' + END[1]), 'cta', dict(toy=1, fly=2, top='Comment kijiye', set='cta'))],
 'Aap so jaaiye. Aapki reel jaag rahi hai. 🌙', 'Aap raat ko kitne baje sote hain?', '#goodnight', 'Shubh raatri', at=.5, tone='Very soft, calm bedtime voice, like a gentle lullaby told to a tired friend, warm, slow, close to the microphone, but clear')
film(111, 'Ek-Saada-Kaagaz', 'origami', 'origami', [
 (('ये एक सादा काग़ज़ है। देखिए, ये क्या बनता है।', 'Ye ek saada kaagaz hai. Dekhiye, ye kya banta hai.'), 'hook', dict(shape='sheet')),
 (('एक मोड़। दो मोड़। और बन गई एक चिड़िया।', 'Ek mod. Do mod. Aur ban gayi ek chidiya.'), 'story', dict(fold=['bird', .04, .1])),
 (('क्रिएटर्स, आप भी यही करते हैं। एक आइडिया से पूरी रील बना देते हैं।', 'Creators, aap bhi yahi karte hain. Ek idea se poori reel bana dete hain.'), 'you', dict(shape='bird', phone=.6, big=['Aap bhi yahi karte hain', .2, '#7a45d8'])),
 (('पर वो चिड़िया उड़कर किसी और के घर बैठ जाती है। आपके पास बचता है, थैंक यू।', 'Par wo chidiya udkar kisi aur ke ghar baith jaati hai. Aapke paas bachta hai, thank you.'), 'sting', dict(shape='bird', far=1, away=.16, note=.7, c=['#c9d3ea', '#8d9cc4'])),
 (('अब वही काग़ज़ अपने लिए मोड़िए। कूलेक्स एक इंडियन ब्रांड है। हम आपके नाम का ऑनलाइन स्टोर बनाते हैं।', 'Ab wahi kaagaz apne liye modiye. Koolex ek Indian brand hai. Hum aapke naam ka online store banate hain.'), 'offer', dict(own=1, fold=['store', .1, .075], top='Koolex: Indian brand')),
 (KH, 'offer', dict(own=1, shape='store', dim=1, top='Koolhug', pop=[['toy:blue', 540, 900, 1385, .05]])),
 (EA, 'offer', dict(own=1, shape='store', flow=1, top='Har sale par kamai', slots=[['Payment', 'hum karenge', .57, 192, '#3a57e8'], ['Delivery', 'hum karenge', .68, 540, '#e07a16'], ['Support', 'hum karenge', .79, 888, '#7a45d8']])),
 (FO, 'offer', dict(own=1, shape='store', top='Koi bhi creator', slots=[['Followers', 'kitne bhi', .04, 285, '#7a45d8', 440], ['Account', 'public ho', .5, 795, '#3a57e8', 440]])),
 (('अगला मोड़ आपका।' + END[0], 'Agla mod aapka.' + END[1]), 'cta', dict(own=1, shape='store', top='Comment kijiye', set='cta'))],
 'Ek saada kaagaz. Do mod. Aur phir… 🕊️', 'Aap is kaagaz se kya banaate?', '#origami', 'Agla mod aapka', at=.5)
film(112, 'Dakiya-Aaya', 'dakiya', 'dakiya', [
 (('डाकिया रोज़ आता है, पर आपके घर कभी नहीं रुकता।', 'Dakiya roz aata hai, par aapke ghar kabhi nahi rukta.'), 'hook', dict(**{'pass': 1}, ride=1)),
 (('उसके पास वो पार्सल हैं, जो लोगों ने आपकी रील देखकर मँगाए।', 'Uske paas wo parcel hain, jo logon ne aapki reel dekhkar mangaye.'), 'story', dict(ride=1, **{'pass': 1}, give=[.08, .3, .52, .74], big=['Aapki reel dekhkar!', .55, '#7a45d8'])),
 (('और उनकी कमाई? वो भी किसी और के घर पहुँच जाती है।', 'Aur unki kamai? Wo bhi kisi aur ke ghar pahunch jaati hai.'), 'sting', dict(ride=1, empty=1, **{'pass': 1}, big=['Kamai kisi aur ki', .45, '#5d6b7e'])),
 (('पर आज वो आपके दरवाज़े पर रुका। क्रिएटर्स, आपके लिए एक चिट्ठी आई है।', 'Par aaj wo aapke darwaze par ruka. Creators, aapke liye ek chitthi aayi hai.'), 'you', dict(stop=.2, empty=1, wave=1, env=.6)),
 (('उसमें लिखा है, हम कूलेक्स हैं, एक इंडियन ब्रांड। और हम आपके नाम का ऑनलाइन स्टोर बनाते हैं।', 'Usme likha hai, hum Koolex hain, ek Indian brand. Aur hum aapke naam ka online store banate hain.'), 'offer', dict(empty=1, env=-1, open=.06)),
 (KH, 'offer', dict(shopat=-1, dim=1, top='Koolhug', pop=[['toy:purple', 540, 900, 1385, .05]])),
 (EA, 'offer', dict(shopat=-1, flow=1, top='Har sale par kamai', slots=[['Payment', 'hum karenge', .57, 192, '#3a57e8'], ['Delivery', 'hum karenge', .68, 540, '#e07a16'], ['Support', 'hum karenge', .79, 888, '#7a45d8']])),
 (FO, 'offer', dict(shopat=-1, wave=1, top='Koi bhi creator', slots=[['Followers', 'kitne bhi', .04, 285, '#7a45d8', 440], ['Account', 'public ho', .5, 795, '#3a57e8', 440]])),
 (('इस चिट्ठी का जवाब दीजिए।' + END[0], 'Is chitthi ka jawaab dijiye.' + END[1]), 'cta', dict(shopat=-1, wave=1, top='Comment kijiye', set='cta'))],
 'Dakiya aaj aapke darwaze par ruka hai 📮', 'Aapko aakhri chitthi kab mili thi?', '#dakiya', 'Chitthi ka jawaab', at=.5, tone='A warm storyteller sharing a small village memory with a close friend, smiling, alive and expressive, natural ups and downs')
R0 = [['Mehnat', 'A+', -9], ['Creativity', 'A+', -9], ['Views', 'A+', -9]]
film(113, 'Deal-Ka-Report-Card', 'marks', 'marks', [
 (('ये आपकी ब्रांड डील का रिपोर्ट कार्ड है। देखिए, कितने नंबर आए।', 'Ye aapki brand deal ka report card hai. Dekhiye, kitne number aaye.'), 'hook', dict(hold=1, rows=[['Mehnat', '?', -9], ['Creativity', '?', -9], ['Views', '?', -9], ['Kamai', '?', -9]])),
 (('मेहनत में ए प्लस। क्रिएटिविटी में ए प्लस। व्यूज़ में भी ए प्लस।', 'Mehnat mein A plus. Creativity mein A plus. Views mein bhi A plus.'), 'story', dict(rows=[['Mehnat', 'A+', .1], ['Creativity', 'A+', .42], ['Views', 'A+', .74]], big=['Sab mein A+', .78, '#17905a'])),
 (('और कमाई में? बस एक थैंक यू।', 'Aur kamai mein? Bas ek thank you.'), 'sting', dict(rows=R0 + [['Kamai', 'Thank you', .55]])),
 (('क्रिएटर्स, फ़ेल आप नहीं हुए। फ़ेल वो डील हुई।', 'Creators, fail aap nahi hue. Fail wo deal hui.'), 'you', dict(rows=R0 + [['Kamai', 'Thank you', -9]], stamp=.56, big=['Aap fail nahi hue', .16, '#17905a'])),
 (('अब नया रिपोर्ट कार्ड देखिए। ' + KX[0], 'Ab naya report card dekhiye. ' + KX[1]), 'offer', dict(own=1, flip=.04, old=R0 + [['Kamai', 'Thank you', -9]], shopat=.62, top='Koolex: Indian brand')),
 (KH, 'offer', dict(own=1, dim=1, top='Koolhug', pop=[['toy:pink', 540, 900, 1385, .05]])),
 (EA, 'offer', dict(own=1, top='Har sale par kamai', rows=[['Kamai', 'Aapki', .4], ['Payment', 'Koolex', .57, '#3a57e8'], ['Delivery', 'Koolex', .68, '#e07a16'], ['Support', 'Koolex', .79, '#7a45d8']])),
 (FO, 'offer', dict(own=1, girl=1, top='Koi bhi creator', rows=[['Followers', 'Kitne bhi', .06], ['Account', 'Public', .6, '#3a57e8']])),
 (('इस बार पूरे नंबर आपके।' + END[0], 'Is baar poore number aapke.' + END[1]), 'cta', dict(own=1, girl=1, top='Comment kijiye', set='cta', rows=[['Store', 'Aapka', -9], ['Kamai', 'Aapki', -9]]))],
 'Aapki brand deal ka report card aa gaya hai 📝', 'Aapki pichhli deal ko kitne number denge?', '#reportcard', 'Poore number', at=.5)
film(114, 'Captain-Bol-Raha-Hoon', 'vimaan', 'vimaan', [
 (('मैं आपका कैप्टन बोल रहा हूँ। आपकी रील उड़ान भर चुकी है।', 'Main aapka captain bol raha hoon. Aapki reel udaan bhar chuki hai.'), 'hook', dict(ding=1)),
 (('बाहर देखिए। व्यूज़, लाइक और शेयर, सब दिख रहे हैं।', 'Baahar dekhiye. Views, likes aur shares, sab dikh rahe hain.'), 'story', dict(low=1, pops=[['Views', .3, 230, 480, '#7a45d8'], ['Likes', .44, 560, 660, '#e8354a'], ['Shares', .58, 850, 450, '#17905a']])),
 (('बस एक सूचना है। आपकी कमाई किसी और की फ़्लाइट में चली गई है।', 'Bas ek soochna hai. Aapki kamai kisi aur ki flight mein chali gayi hai.'), 'sting', dict(other=.3)),
 (('क्रिएटर्स, घबराइए मत। हम रास्ता बदल रहे हैं।', 'Creators, ghabraiye mat. Hum raasta badal rahe hain.'), 'you', dict(bank=.45, dusk=1, big=['Raasta badal rahe hain', .5, '#7a45d8'])),
 (('कूलेक्स एक इंडियन ब्रांड है। हम आपको आपके नाम के ऑनलाइन स्टोर तक ले जाते हैं।', 'Koolex ek Indian brand hai. Hum aapko aapke naam ke online store tak le jaate hain.'), 'offer', dict(own=1, dusk=1, land=.42, top='Koolex: Indian brand')),
 (KH, 'offer', dict(ground=1, dusk=1, dim=1, top='Koolhug', pop=[['toy:blue', 540, 900, 1385, .05]])),
 (EA, 'offer', dict(ground=1, dusk=1, flow=1, top='Har sale par kamai', slots=[['Payment', 'hum karenge', .57, 192, '#3a57e8'], ['Delivery', 'hum karenge', .68, 540, '#e07a16'], ['Support', 'hum karenge', .79, 888, '#7a45d8']])),
 (FO, 'offer', dict(ground=1, dusk=1, top='Koi bhi creator', slots=[['Followers', 'kitne bhi', .04, 285, '#7a45d8', 440], ['Account', 'public ho', .5, 795, '#3a57e8', 440]])),
 (('आपकी मंज़िल आ गई है।' + END[0], 'Aapki manzil aa gayi hai.' + END[1]), 'cta', dict(ground=1, dusk=1, top='Comment kijiye', set='cta'))],
 'Namaskaar. Main aapka captain bol raha hoon. ✈️', 'Aapki reel kahan tak udi hai?', '#captain', 'Boarding shuru', at=.5, tone='A calm, warm Indian airline captain speaking to passengers, friendly, reassuring, lightly amused, clear')
film(115, 'Haathi-Aur-Rassi', 'haathi', 'haathi', [
 (('ये हाथी पेड़ उखाड़ सकता है। पर ये पतली रस्सी नहीं तोड़ता।', 'Ye haathi ped ukhaad sakta hai. Par ye patli rassi nahi todta.'), 'hook', dict(rope=1, down=1, ex=430)),
 (('क्योंकि बचपन में इसने कोशिश की थी, और तब रस्सी नहीं टूटी।', 'Kyunki bachpan mein isne koshish ki thi, aur tab rassi nahi tooti.'), 'story', dict(rope=1, baby=1, tug=1, sad=1, big=['Bachpan mein', .05, '#8a5a2c'])),
 (('आज ये इतना बड़ा है, पर कोशिश करना भूल गया।', 'Aaj ye itna bada hai, par koshish karna bhool gaya.'), 'sting', dict(rope=1, sad=1, down=1, ex=430)),
 (('क्रिएटर्स, आपकी रस्सी ये सोच है, कि कमाई सिर्फ़ ब्रांड डील से होगी।', 'Creators, aapki rassi ye soch hai, ki kamai sirf brand deal se hogi.'), 'you', dict(rope=1, down=1, ex=430, tagq=.55, big=['Aapki rassi kya hai?', .1, '#7a45d8'])),
 (('इसे तोड़ दीजिए। ' + KX[0], 'Ise tod dijiye. ' + KX[1]), 'offer', dict(rope=1, snap=.1, shop=.62, ex=430, tagq=-9, s=.86, top='Koolex: Indian brand')),
 (KH, 'offer', dict(own=1, shop=-9, s=.78, ex=500, dim=1, top='Koolhug', pop=[['toy:purple', 540, 900, 1385, .05]])),
 (EA, 'offer', dict(own=1, walk=1, up=1, flow=1, shop=-9, s=.78, ex=500, top='Har sale par kamai', slots=[['Payment', 'hum karenge', .57, 192, '#3a57e8'], ['Delivery', 'hum karenge', .68, 540, '#e07a16'], ['Support', 'hum karenge', .79, 888, '#7a45d8']])),
 (FO, 'offer', dict(own=1, walk=1, up=1, shop=-9, s=.78, ex=500, top='Koi bhi creator', slots=[['Followers', 'kitne bhi', .04, 285, '#7a45d8', 440], ['Account', 'public ho', .5, 795, '#3a57e8', 440]])),
 (('अब चलिए।' + END[0], 'Ab chaliye.' + END[1]), 'cta', dict(own=1, up=1, shop=-9, s=.72, ex=500, top='Comment kijiye', set='cta'))],
 'Itna bada haathi, aur itni patli rassi. 🐘', 'Aapki rassi kya hai?', '#haathi', 'Rassi todiye', at=.36)
film(116, 'Nai-Ki-Dukaan', 'nai', 'nai', [
 (('आपकी रील देखकर कल तीन लोग मेरी दुकान पर आए।', 'Aapki reel dekhkar kal teen log meri dukaan par aaye.'), 'hook', dict(who='a', ma='wow')),
 (('अरे वाह! तो आपकी कमाई बढ़ गई?', 'Arre waah! To aapki kamai badh gayi?'), 'story', dict(who='b', mb='wow', show=[['text', .02, '3 naye customer', 540, '#17905a']])),
 (('हाँ जी। और आपको क्या मिला?', 'Haan ji. Aur aapko kya mila?'), 'story', dict(who='a', ma='think')),
 (('मुझे तो आपका थैंक यू मिला।', 'Mujhe to aapka thank you mila.'), 'sting', dict(who='b', mb='sad', show=[['text', .45, 'THANK YOU', 540, '#7a8299']])),
 (('मेहनत आपकी और कमाई मेरी? ये तो ग़लत बात है।', 'Mehnat aapki aur kamai meri? Ye to galat baat hai.'), 'sting', dict(who='a', ma='sad', show=[['text', .02, 'Mehnat aapki', 540, '#e07a16'], ['text', .34, 'Kamai meri?', 540, '#e8354a']])),
 (('इसीलिए अब मेरा ऑनलाइन स्टोर बनेगा। कूलेक्स इंडियन ब्रांड है। वो क्रिएटर्स के नाम का स्टोर बनाता है।', 'Isiliye ab mera online store banega. Koolex Indian brand hai. Wo creators ke naam ka store banata hai.'), 'offer', dict(who='b', ma='wow', shop=450, open=.2, top='Koolex: Indian brand')),
 (('उसमें कैंची बिकेगी क्या?', 'Usme kainchi bikegi kya?'), 'you', dict(who='a', ma='think', shop=450, top='Store mein kya?')),
 (('नहीं, कूलहग। सॉफ़्ट टॉय, गरम पानी की बोतल के साथ।', 'Nahi, Koolhug. Soft toy, garam paani ki bottle ke saath.'), 'offer', dict(who='b', dim=1, top='Koolhug', pop=[['toy:blue', 540, 900, 1375, .08]])),
 (('और पेमेंट, डिलीवरी कौन देखेगा?', 'Aur payment, delivery kaun dekhega?'), 'you', dict(who='a', ma='think', show=[['box', .08, 'Payment', 210, '#3a57e8'], ['box', .3, 'Delivery', 540, '#e07a16'], ['box', .5, 'Support', 870, '#7a45d8']])),
 (('सपोर्ट भी कूलेक्स देखता है। और हर सेल पर कमाई मेरी।', 'Support bhi Koolex dekhta hai. Aur har sale par kamai meri.'), 'offer', dict(who='b', ma='wow', show=[['text', .03, 'Sab Koolex karega', 540, '#7a45d8'], ['coins', .52]])),
 (('मेरा बेटा भी क्रिएटर है, पर फ़ॉलोअर्स कम हैं।', 'Mera beta bhi creator hai, par followers kam hain.'), 'you', dict(who='a', ma='sad', show=[['text', .55, 'Followers kam?', 540, '#5d6b7e']])),
 (('कितने भी चलेंगे, बस अकाउंट पब्लिक हो। कमेंट में स्टोर लिखिए, कूलेक्स डी एम करेगा।', 'Kitne bhi chalenge, bas account public ho. Comment mein STORE likhiye, Koolex DM karega.'), 'cta', dict(who='b', ma='wow', top='Comment kijiye', set='cta'))],
 'Nai ki dukaan par sabse sachchi baatein hoti hain 💈', 'Aapki reel ne kiski dukaan chalayi hai?', '#naikidukaan', 'Apni dukaan', at=.5, who='abababababab',
 tone=dict(a='a friendly middle-aged Indian barber chatting while cutting hair, warm, curious, natural', b='a young Indian man, a creator, relaxed and cheerful, talking to his regular barber, natural'), cast=[dict(a='Iapetus', b='Achird'), dict(a='Achird', b='Puck'), dict(a='Charon', b='Achird')])
D = 'A warm storyteller sharing a small secret with a close friend, smiling, alive and expressive, natural ups and downs'
film(117, 'Nal-Aapka-Paani-Kiska', 'pipe', 'pipe', [
 (('नल आपके घर में है, पर पानी किसी और की बाल्टी में जा रहा है।', 'Nal aapke ghar mein hai, par paani kisi aur ki baalti mein ja raha hai.'), 'hook', dict(fill=.3)),
 (('आप रील बनाते हैं, लोग देखते हैं, और फिर सामान भी ख़रीदते हैं।', 'Aap reel banate hain, log dekhte hain, aur phir saamaan bhi khareedte hain.'), 'story', dict(fill=.96, count=[['Reel', .02, '#7a45d8'], ['Views', .34, '#3a57e8'], ['Order', .68, '#17905a']])),
 (('पर उस कमाई का पाइप किसी और की तरफ़ मुड़ा हुआ है।', 'Par us kamai ka pipe kisi aur ki taraf muda hua hai.'), 'sting', dict(big=['Kamai kisi aur ki', .4, '#5f6a8c'])),
 (('क्रिएटर्स, आपका नल एकदम ठीक है। बस एक पाइप घुमाना है।', 'Creators, aapka nal ekdum theek hai. Bas ek pipe ghumaana hai.'), 'you', dict(hint=1, big=['Bas ek pipe!', .6, '#e07a16'])),
 (('ये काम कूलेक्स करता है, जो एक इंडियन ब्रांड है। वो आपके नाम का ऑनलाइन स्टोर बनाता है।', 'Ye kaam Koolex karta hai, jo ek Indian brand hai. Wo aapke naam ka online store banata hai.'), 'offer', dict(turn=.04, shopq=.62, top='Koolex: Indian brand')),
 (KH, 'offer', dict(own=1, shopq=-9, dim=1, top='Koolhug', pop=[['toy:pink', 540, 900, 1385, .05]])),
 (EA, 'offer', dict(own=1, shopq=-9, nob=1, girl=2, gx=800, top='Har sale par kamai', slots=[['Payment', 'hum karenge', .57, 192, '#3a57e8'], ['Delivery', 'hum karenge', .68, 540, '#e07a16'], ['Support', 'hum karenge', .79, 888, '#7a45d8']])),
 (FO, 'offer', dict(own=1, shopq=-9, nob=1, girl=2, gx=800, top='Koi bhi creator', slots=[['Followers', 'kitne bhi', .04, 285, '#7a45d8', 440], ['Account', 'public ho', .5, 795, '#3a57e8', 440]])),
 (('अब पानी आपका।' + END[0], 'Ab paani aapka.' + END[1]), 'cta', dict(own=1, shopq=-9, nob=1, girl=2, gx=800, top='Comment kijiye', set='cta'))],
 'Nal aapka. Paani kiska? 🚰', 'Aapka pipe abhi kis taraf muda hai?', '#satisfying', 'Bas ek pipe', at=.4, tone=D)
film(118, 'Tota-Card-Nikalega', 'tota', 'tota', [
 (('ये तोता आपका कल बता सकता है। चलिए, एक कार्ड निकालते हैं।', 'Ye tota aapka kal bata sakta hai. Chaliye, ek card nikaalte hain.'), 'hook', dict(wig=1, card=['Aapka kal', 'kaisa hoga?', '#7a45d8', -9, 'q', 7])),
 (('पहला कार्ड कहता है, आप बहुत मेहनती हैं।', 'Pehla card kehta hai, aap bahut mehnati hain.'), 'story', dict(hop=1, card=['Aap mehnati hain', 'Card 1', '#17905a', .1, 'star', 0])),
 (('दूसरा कार्ड कहता है, आपकी मेहनत से किसी और की दुकान चल रही है।', 'Doosra card kehta hai, aapki mehnat se kisi aur ki dukaan chal rahi hai.'), 'sting', dict(used=1, hop=1, card=['Dukaan kisi aur ki', 'Card 2', '#5f6a8c', .08, 'other', 1])),
 (('क्रिएटर्स, अब तीसरा कार्ड ध्यान से देखिए। इसपर आपका नाम लिखा है।', 'Creators, ab teesra card dhyaan se dekhiye. Ispar aapka naam likha hai.'), 'you', dict(used=2, hop=1, flap=1, card=['Aapke naam ka!', 'Card 3', '#e0407a', .3, 'shop', 2])),
 (('ये कूलेक्स है, एक इंडियन ब्रांड, जो आपके नाम का ऑनलाइन स्टोर बनाता है।', 'Ye Koolex hai, ek Indian brand, jo aapke naam ka online store banata hai.'), 'offer', dict(used=3, stay=1, card=['KOOLEX', '', '#d32440', -9, 'shop', 7], top='Koolex: Indian brand')),
 (KH, 'offer', dict(used=3, shopat=1, dim=1, top='Koolhug', pop=[['toy:blue', 540, 900, 1385, .05]])),
 (EA, 'offer', dict(used=3, shopat=1, flow=1, top='Har sale par kamai', slots=[['Payment', 'hum karenge', .57, 192, '#3a57e8'], ['Delivery', 'hum karenge', .68, 540, '#e07a16'], ['Support', 'hum karenge', .79, 888, '#7a45d8']])),
 (FO, 'offer', dict(used=3, shopat=1, top='Koi bhi creator', slots=[['Followers', 'kitne bhi', .04, 285, '#7a45d8', 440], ['Account', 'public ho', .5, 795, '#3a57e8', 440]])),
 (('आख़िरी कार्ड आपके हाथ में है।' + END[0], 'Aakhri card aapke haath mein hai.' + END[1]), 'cta', dict(used=3, shopat=1, flap=1, top='Comment kijiye', set='cta'))],
 'Tota card nikalega 🦜', 'Aapka pehla card kya kehta?', '#tota', 'Aakhri card', at=.5, tone=D)
