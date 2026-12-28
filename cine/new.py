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
