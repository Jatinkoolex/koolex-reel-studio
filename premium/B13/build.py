"""B13 premium reel -> HyperFrames index.html (1080x1920, 30fps)."""
import random, json
OUT = '/home/claude/hftest/b13/index.html'
TOTAL = 30.6
R = random.Random(13)

# ------------------------------------------------------------------ scenes (start, end)
S = {'s1': (0, 1.84), 's2': (1.84, 5.08), 's3': (5.08, 6.10), 's4': (6.10, 11.36), 's5': (11.36, 15.52),
     's6': (15.52, 19.58), 's7': (19.58, 22.10), 's8': (22.10, 24.76), 's9': (24.76, TOTAL)}

# ------------------------------------------------------------------ captions (Roman Hinglish, every spoken line)
CAPS = [(0.00, 1.80, 'Business shuru karne ke liye <b>kya chahiye?</b>'),
        (1.84, 2.52, 'Ek <b>lakh</b> rupaye?'), (2.56, 3.40, 'Ek <b>warehouse?</b>'), (3.44, 4.20, 'Apni <b>website?</b>'),
        (4.22, 5.06, 'Bahut saari <b>mehnat?</b>'), (5.10, 6.06, '<b>Nahi, nahi.</b>'),
        (6.10, 8.04, 'Agar Instagram par aapki <b>audience</b> hai'), (8.06, 9.20, 'aur aap <b>content</b> bana sakte hain,'),
        (9.22, 11.38, 'toh aapke paas shuruaat ke liye <b>bahut kuch</b> hai.'),
        (11.42, 12.64, '<b>Koolex Creators</b> ke saath'), (12.66, 14.62, 'apna personalized <b>online store</b> banaiye,'),
        (14.64, 15.54, 'bilkul <b>free.</b>'),
        (15.58, 17.74, 'Aapke followers aapke <b>store</b> se shopping karenge,'),
        (17.76, 19.56, 'aur har sale par aapki <b>earning</b> hogi.'),
        (19.62, 22.06, 'Baaki business ka backend <b>Koolex</b> sambhalega.'),
        (22.12, 24.72, 'Shayad aapka pehla <b>business idea</b> aapke Instagram par hi hai.'),
        (24.78, 26.30, 'Is reel par <b>STORE</b> comment kijiye,'),
        (26.32, 28.30, 'hamari team aapko <b>personally</b> saari details batayegi.')]

E = lambda c: f'assets/e/{c}.webp'
h = []   # html body parts
J = []   # timeline js lines


def clip(id_, a, b, inner, cls='scene', style='', z=1, track=0):
    h.append(f'<div id="{id_}" class="clip {cls}" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="{track}" '
             f'style="z-index:{z};{style}">{inner}</div>')


def t(x):
    return f'{x:.3f}'

# ================================================================== S1 HOOK
a, b = S['s1']
clip('s1', a, b, f'''
<div class="bg navy"><div class="blob" id="b1a"></div><div class="blob" id="b1b"></div><div class="blob" id="b1c"></div></div>
<div id="s1cam" class="cam">
  <div class="kick" id="s1k">shuru karne ke liye</div>
  <div class="mega grad" id="s1m">Business</div>
  <div class="q" id="s1q">kya chahiye?</div>
  <img id="s1e" class="e3d" src="{E('1f914')}" style="width:300px;left:390px;top:1000px">
</div>''')
J += [f'tl.fromTo("#s1cam",{{scale:1}},{{scale:1.07,duration:1.7,ease:"power1.inOut"}},0)',
      f'tl.fromTo("#s1m",{{scale:.96}},{{scale:1.04,duration:1.7,ease:"power2.out"}},0)',
      f'tl.fromTo("#s1q",{{scale:1}},{{scale:1.14,duration:.12,yoyo:true,repeat:1,ease:"power2.out"}},1.08)',
      f'tl.fromTo("#s1e",{{rotation:-8,y:0}},{{rotation:10,y:-30,duration:.9,ease:"sine.inOut",yoyo:true,repeat:1}},0)',
      f'tl.to("#s1cam",{{x:-900,filter:"blur(22px)",duration:.22,ease:"power3.in"}},1.62)',
      f'tl.fromTo("#b1a",{{x:-80,y:0}},{{x:120,y:90,duration:1.84,ease:"none"}},0)',
      f'tl.fromTo("#b1b",{{x:60,y:0}},{{x:-140,y:-60,duration:1.84,ease:"none"}},0)']

# ================================================================== S2 MYTHS pile
a, b = S['s2']
cards = [('1f4b0', 'Lakhs?', 1.88), ('1f3ed', 'Warehouse?', 2.60), ('1f310', 'Website?', 3.44), ('1f613', 'Mehnat?', 4.24)]
ci = ''.join(f'<div class="myth" id="m{i}"><img src="{E(c)}"><span>{l}</span></div>' for i, (c, l, _) in enumerate(cards))
clip('s2', a, b, f'''<div class="bg blush"></div><div class="stress" id="s2st"></div>
<div id="s2cam" class="cam"><div class="top" id="s2t">Kya chahiye<span class="grad">…?</span></div><div class="pile">{ci}</div></div>''')
J += [f'tl.fromTo("#s2cam",{{x:900,filter:"blur(18px)"}},{{x:0,filter:"blur(0px)",duration:.3,ease:"expo.out"}},{t(a)})',
      f'tl.fromTo("#s2t",{{opacity:0,y:-30}},{{opacity:1,y:0,duration:.4,ease:"expo.out"}},{t(a + .05)})',
      f'tl.fromTo("#s2st",{{opacity:0}},{{opacity:.55,duration:3.1,ease:"power1.in"}},{t(a)})']
for i, (c, l, ts) in enumerate(cards):
    rot = [-7, 6, -4, 8][i]
    J.append(f'tl.fromTo("#m{i}",{{opacity:0,scale:1.9,y:260,rotation:{rot * 3}}},{{opacity:1,scale:1,y:0,rotation:{rot},duration:.32,ease:"back.out(1.6)"}},{t(ts - .1)})')
    J.append(f'shake("#s2cam",{t(ts + .2)},18)')
    for k in range(i):   # push older cards back into depth
        depth = i - k
        J.append(f'tl.to("#m{k}",{{scale:{1 - .13 * depth:.2f},y:{-175 * depth},filter:"brightness({1 - .16 * depth:.2f})",duration:.35,ease:"power3.out"}},{t(ts)})')

# ================================================================== S3 NAHI NAHI
a, b = S['s3']
ci3 = ''.join(f'<div class="myth" id="n{i}">'
              f'<img src="{E(c)}"><span>{l}</span></div>' for i, (c, l, _) in enumerate(cards))
clip('s3', a, b, f'''<div class="bg blush"></div><div class="stress" style="opacity:.55" id="s3st"></div><div class="flood" id="s3f"></div>
<div id="s3cam" class="cam"><div class="pile" id="s3pile">{ci3}</div>
<div class="stamp" id="st1">NAHI!</div><div class="stamp two" id="st2">NAHI!</div>
<img class="e3d" id="s3x" src="{E('274c')}" style="width:220px;left:430px;top:330px"></div><div class="whiteflash" id="s3w"></div>''')
for i in range(4):
    J.append(f'tl.set("#n{i}",{{y:{-175 * (3 - i)},scale:{1 - .13 * (3 - i):.2f},rotation:{[-7, 6, -4, 8][i]},filter:"brightness({1 - .16 * (3 - i):.2f})"}},{t(a)})')
J += [f'tl.fromTo("#st1",{{opacity:0,scale:3.2,rotation:-30}},{{opacity:1,scale:1,rotation:-12,duration:.2,ease:"power4.in"}},{t(5.02)})',
      f'tl.fromTo("#s3w",{{opacity:.85}},{{opacity:0,duration:.25}},{t(5.12)})', f'shake("#s3cam",5.13,34)']
dirs = [(-900, -600, -60), (900, -500, 50), (-800, 700, -40), (900, 800, 70)]
for i, (dx, dy, r) in enumerate(dirs):
    J.append(f'tl.to("#n{i}",{{x:{dx},y:{dy},rotation:{r},filter:"blur(14px)",opacity:0,duration:.45,ease:"power3.in"}},{t(5.16 + i * .03)})')
J += [f'tl.fromTo("#st2",{{opacity:0,scale:3,rotation:25}},{{opacity:1,scale:1,rotation:8,duration:.18,ease:"power4.in"}},{t(5.26)})',
      f'shake("#s3cam",5.37,30)', f'tl.to("#st1",{{y:-40,scale:.92,duration:.2}},{t(5.30)})',
      f'tl.fromTo("#s3x",{{opacity:0,scale:0,rotation:-90}},{{opacity:1,scale:1,rotation:0,duration:.35,ease:"back.out(2)"}},{t(5.40)})',
      f'tl.fromTo("#s3f",{{opacity:0}},{{opacity:1,duration:.35,ease:"power2.inOut"}},{t(5.45)})',
      f'tl.to(["#st1","#st2","#s3x"],{{scale:.6,opacity:0,filter:"blur(10px)",duration:.2,ease:"power3.in"}},{t(5.86)})']

# ================================================================== phone markup (S4, S8)


def phone(pid):
    tiles = ''.join(f'<div class="tile" id="{pid}t{i}" style="background:{g}"><div class="play">▶</div></div>' for i, g in enumerate(
        ['linear-gradient(135deg,#ffb3cf,#ff5c93)', 'linear-gradient(135deg,#c9b0ff,#a35cff)', 'linear-gradient(135deg,#a9c8ff,#4f8bff)',
         'linear-gradient(135deg,#bff1dd,#3fc7a0)', 'linear-gradient(135deg,#ffe2a8,#ffb547)', 'linear-gradient(135deg,#ffc6e0,#c06cff)',
         'linear-gradient(135deg,#d2e4ff,#6aa0ff)', 'linear-gradient(135deg,#ffd1d1,#ff7a7a)', 'linear-gradient(135deg,#e2d6ff,#8f6bff)']))
    return f'''<div class="phone" id="{pid}"><div class="scr" id="{pid}s">
  <div class="ph-top">your.handle</div>
  <div class="ph-prof"><div class="ava"><img src="{E('1f4f8')}"></div>
    <div class="stat"><b>128</b><i>posts</i></div><div class="stat" id="{pid}aud"><b id="{pid}n">0</b><i>audience</i></div><div class="stat"><b>310</b><i>following</i></div></div>
  <div class="ph-name">Your Name <span>Creator</span></div><div class="ph-btn">Edit profile</div>
  <div class="grid">{tiles}</div></div></div>'''

# ================================================================== S4 audience + content
a, b = S['s4']
clip('s4', a, b, f'''<div class="bg lav"><div class="dots"></div></div>
<div id="s4cam" class="cam" style="perspective:1600px">
  <div class="chip3 left" id="c4a"><img src="{E('1f465')}"><span>Audience</span><i id="c4ak">✓</i></div>
  <div class="chip3 right" id="c4b"><img src="{E('1f3ac')}"><span>Content</span><i id="c4bk">✓</i></div>
  <div class="pwrap" id="p4w">{phone('p4')}</div>
  <div class="enough" id="s4e"><img src="{E('2705')}"><span>Bas itna <b class="grad">kaafi hai</b></span></div>
</div>''', style='clip-path:circle(0px at 540px 960px)')
J += [f'tl.to("#s4",{{clipPath:"circle(1300px at 540px 960px)",duration:.45,ease:"power3.in"}},{t(a)})',
      f'tl.fromTo("#p4w",{{y:500,rotationY:-28,rotationX:14,scale:.8}},{{y:0,rotationY:-14,rotationX:6,scale:.9,duration:.9,ease:"expo.out"}},{t(a + .05)})',
      f'tl.fromTo("#c4a",{{opacity:0,x:-160,scale:.6}},{{opacity:1,x:0,scale:1,duration:.5,ease:"back.out(1.5)"}},{t(7.48)})',
      f'tl.to("#p4n",{{innerText:2400,snap:"innerText",duration:.9,ease:"power2.out"}},{t(7.5)})',
      f'tl.fromTo("#p4aud",{{scale:1}},{{scale:1.25,duration:.18,yoyo:true,repeat:1}},{t(7.54)})',
      f'tl.fromTo("#c4b",{{opacity:0,x:160,scale:.6}},{{opacity:1,x:0,scale:1,duration:.5,ease:"back.out(1.5)"}},{t(8.40)})']
for i in range(9):
    J.append(f'tl.fromTo("#p4t{i}",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.35,ease:"back.out(2)"}},{t(8.44 + i * .05)})')
J += [f'tl.to("#p4w",{{rotationY:0,rotationX:0,scale:.96,duration:.8,ease:"power2.inOut"}},{t(9.2)})',
      f'tl.fromTo(["#c4ak","#c4bk"],{{scale:0}},{{scale:1,duration:.3,ease:"back.out(3)",stagger:.12}},{t(9.68)})',
      f'tl.fromTo("#s4e",{{opacity:0,y:40,scale:.8}},{{opacity:1,y:0,scale:1,duration:.5,ease:"back.out(1.6)"}},{t(9.75)})',
      f'tl.to(["#c4a","#c4b","#s4e"],{{opacity:0,filter:"blur(8px)",duration:.2}},{t(10.95)})',
      f'tl.to("#p4w",{{scale:4.2,y:-120,duration:.42,ease:"power3.in"}},{t(10.94)})',
      f'tl.to("#p4s",{{backgroundColor:"#ffffff",duration:.2}},{t(11.15)})']

# ================================================================== S5 store reveal
a, b = S['s5']
prods = [('pink', 'Koolhug Pink'), ('blue', 'Koolhug Blue'), ('purple', 'Koolhug Purple')]
pc = ''.join(f'<div class="prod" id="pr{i}"><div class="pimg"><img src="assets/p/{p}.png"></div><div class="pn">{n}</div><div class="pb">Shop now</div></div>'
             for i, (p, n) in enumerate(prods))
conf = ''.join(f'<i class="cf" id="cf{i}" style="background:{R.choice(["#ff5c93", "#a35cff", "#4f8bff", "#ffd24a", "#3fc7a0"])};'
               f'width:{R.randint(14, 24)}px;height:{R.randint(22, 38)}px"></i>' for i in range(46))
clip('s5', a, b, f'''<div class="bg white"></div>
<div id="s5cam" class="cam" style="perspective:1800px"><div id="s5page">
  <div class="sbar"><div class="pill-kc" id="s5kc">✦ Koolex Creators</div>
    <div class="sava"><img src="{E('1f6cd-fe0f')}"></div><div class="sname"><span id="s5name"></span><em id="s5cur">|</em></div>
    <div class="ssub" id="s5sub">Personalized online store</div></div>
  <div class="prods">{pc}</div><div class="sweep" id="s5sw"></div></div>
  <div class="free" id="s5free"><span>FREE</span></div><div class="conf">{conf}</div></div>''')
J += [f'tl.fromTo("#s5page",{{scale:1.12,filter:"blur(10px)"}},{{scale:1,filter:"blur(0px)",duration:.4,ease:"expo.out"}},{t(a)})',
      f'tl.fromTo("#s5kc",{{opacity:0,y:-30,scale:.7}},{{opacity:1,y:0,scale:1,duration:.4,ease:"back.out(2)"}},{t(11.86)})',
      'type("#s5name","Riya\'s Store",12.0,.075)',
      f'tl.to("#s5cur",{{opacity:0,duration:.01,repeat:9,yoyo:true,repeatDelay:.24}},{t(12.0)})',
      f'tl.fromTo("#s5sub",{{opacity:0}},{{opacity:1,duration:.3}},{t(12.95)})']
for i in range(3):
    J.append(f'tl.fromTo("#pr{i}",{{opacity:0,y:300,rotationX:-40,scale:.8}},{{opacity:1,y:0,rotationX:0,scale:1,duration:.6,ease:"expo.out"}},{t(13.0 + i * .2)})')
J += [f'tl.fromTo("#s5page",{{rotationX:0,rotationY:0}},{{rotationX:6,rotationY:-8,duration:.9,ease:"power2.inOut"}},{t(13.86)})',
      f'tl.fromTo("#s5sw",{{x:-1400}},{{x:1400,duration:.8,ease:"power2.inOut"}},{t(13.9)})',
      f'tl.fromTo("#s5free",{{opacity:0,scale:3.5,rotation:-40}},{{opacity:1,scale:1,rotation:-10,duration:.22,ease:"power4.in"}},{t(14.66)})',
      'shake("#s5cam",14.9,26)']
for i in range(46):
    ang = R.uniform(0, 6.283); v = R.uniform(420, 980)
    import math
    dx, dy = math.cos(ang) * v, math.sin(ang) * v - 380
    J.append(f'tl.fromTo("#cf{i}",{{x:0,y:0,opacity:1,rotation:0}},{{x:{dx:.0f},y:{dy + 900:.0f},rotation:{R.randint(-720, 720)},opacity:0,duration:1.3,ease:"power1.out",immediateRender:false}},{t(14.9 + R.uniform(0, .08))})')

# ================================================================== S6 orders + earning
a, b = S['s6']
notes = [16.62, 17.14, 17.84, 18.30]
nt = ''.join(f'<div class="note" id="o{i}"><img src="{E("1f6cd-fe0f")}"><div><b>Riya\'s Store</b><span>New order! 🎉</span></div><em>now</em></div>' for i in range(4))
coins = ''.join(f'<img class="coin" id="co{i}" src="{E("1fa99")}">' for i in range(12))
clip('s6', a, b, '<div class="bg peach"><div class="rays" id="s6r"></div></div>')
clip('s6f', a, b, f'''<div id="s6cam" class="cam"><div class="notes">{nt}</div>
<div class="hero6">{coins}</div>
<div class="cnt" id="s6c"><img src="{E('1f4e6')}"><span>Orders <b id="s6n">0</b></span></div>
<div class="earn" id="s6e"><img src="{E('2728')}">Har sale = <b class="grad">Earning</b></div></div>''', z=5, track=4)
h.append(f'<video id="v6" class="clip" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="2" muted playsinline src="assets/p/hf_pink.webm" '
         f'style="position:absolute;left:160px;top:610px;width:760px;z-index:3"></video>')
J += [f'tl.fromTo("#s6cam",{{y:-1920}},{{y:0,duration:.4,ease:"expo.out"}},{t(a)})',
      f'tl.fromTo("#s6r",{{rotation:0}},{{rotation:40,duration:4,ease:"none"}},{t(a)})',
      f'tl.fromTo("#s6c",{{opacity:0,x:120}},{{opacity:1,x:0,duration:.4,ease:"back.out(1.6)"}},{t(16.5)})',
      f'tl.to("#s6n",{{innerText:24,snap:"innerText",duration:2.4,ease:"power1.in"}},{t(16.6)})']
for i, ts in enumerate(notes):
    J.append(f'tl.fromTo("#o{i}",{{opacity:0,y:-160,scale:.9}},{{opacity:1,y:0,scale:1,duration:.38,ease:"back.out(1.4)"}},{t(ts)})')
    for k in range(i):
        J.append(f'tl.to("#o{k}",{{y:{(i - k) * 26},scale:{1 - .05 * (i - k):.2f},opacity:{1 - .22 * (i - k):.2f},duration:.3,ease:"power2.out"}},{t(ts)})')
for i in range(12):
    ang = -3.1416 + i * 3.1416 / 11; v = R.uniform(330, 470)
    J.append(f'tl.fromTo("#co{i}",{{x:0,y:0,scale:.2,opacity:0,rotation:0}},{{x:{math.cos(ang) * v:.0f},y:{math.sin(ang) * v * .8 - 40:.0f},scale:{R.uniform(.8, 1.2):.2f},opacity:1,rotation:{R.randint(-200, 200)},duration:.6,ease:"expo.out"}},{t(18.56 + i * .015)})')
    J.append(f'tl.to("#co{i}",{{opacity:0,scale:.3,duration:.35,ease:"power2.in"}},{t(19.2)})')
J += [f'tl.fromTo("#s6e",{{opacity:0,scale:2.2,xPercent:-50}},{{opacity:1,scale:1,xPercent:-50,duration:.25,ease:"power4.in"}},{t(18.5)})', 'shake("#s6cam",18.76,16)']

# ================================================================== S7 Koolex backend
a, b = S['s7']
rows = [('1f4e6', 'Shipping', 19.88), ('1f4b3', 'Payments', 20.18), ('1f3a7', 'Support', 20.50)]
rw = ''.join(f'<div class="row7" id="r{i}"><img src="{E(c)}"><span>{l}</span><i id="rk{i}">✓</i></div>' for i, (c, l, _) in enumerate(rows))
clip('s7', a, b, f'''<div class="bg navy"><div class="blob" id="b7a"></div><div class="blob" id="b7b"></div></div>
<div id="s7cam" class="cam"><div class="h7" id="h7">Baaki ka <b class="grad">backend?</b></div><div class="rows">{rw}</div>
<div class="kx" id="kx">Koolex<div class="kxs">sambhalega ✓</div><div class="sweep dark" id="s7sw"></div></div></div>''')
J += [f'tl.fromTo("#s7cam",{{opacity:0}},{{opacity:1,duration:.06}},{t(a)})',
      f'tl.fromTo("#h7",{{opacity:0,filter:"blur(10px)"}},{{opacity:1,filter:"blur(0px)",duration:.25}},{t(19.62)})']
for i, (c, l, ts) in enumerate(rows):
    J.append(f'tl.fromTo("#r{i}",{{opacity:0,x:-500,rotationY:50}},{{opacity:1,x:0,rotationY:0,duration:.45,ease:"expo.out"}},{t(ts)})')
    J.append(f'tl.fromTo("#rk{i}",{{scale:0,rotation:-90}},{{scale:1,rotation:0,duration:.3,ease:"back.out(3)"}},{t(ts + .25)})')
J += [f'tl.fromTo("#kx",{{opacity:0,scale:2.6,y:-80}},{{opacity:1,scale:1,y:0,duration:.26,ease:"power4.in"}},{t(20.72)})',
      'shake("#s7cam",20.98,24)', f'tl.fromTo("#s7sw",{{x:-900}},{{x:900,duration:.7,ease:"power2.inOut"}},{t(21.05)})',
      f'tl.fromTo("#b7a",{{x:-100}},{{x:160,duration:2.6,ease:"none"}},{t(a)})',
      f'tl.to("#s7cam",{{opacity:0,filter:"blur(12px)",duration:.16}},{t(21.94)})']

# ================================================================== S8 idea
a, b = S['s8']
clip('s8', a, b, f'''<div class="bg mint"></div>
<div id="s8cam" class="cam"><div class="h8"><span id="w8a">Pehla</span> <span id="w8b">business</span><div id="w8c" class="grad big8">idea?</div></div>
<div class="glowrays" id="s8r"></div><img class="e3d" id="s8b" src="{E('1f4a1')}" style="width:230px;left:720px;top:600px">
<div class="pwrap small" id="p8w">{phone('p8')}</div></div>''')
J += [f'tl.fromTo("#s8cam",{{opacity:0,filter:"blur(12px)"}},{{opacity:1,filter:"blur(0px)",duration:.2}},{t(a)})',
      f'tl.fromTo("#p8w",{{y:400,scale:.5}},{{y:0,scale:.55,duration:.6,ease:"expo.out"}},{t(a)})',
      'tl.set("#p8n",{innerText:"2.4K"},' + t(a) + ')']
for i in range(9):
    J.append(f'tl.set("#p8t{i}",{{opacity:1}},{t(a)})')
for w, ts in [('#w8a', 22.60), ('#w8b', 22.86)]:
    J.append(f'tl.fromTo("{w}",{{opacity:0,filter:"blur(8px)"}},{{opacity:1,filter:"blur(0px)",duration:.15}},{t(ts)})')
J += [f'tl.fromTo("#w8c",{{opacity:0,scale:2}},{{opacity:1,scale:1,duration:.3,ease:"back.out(1.8)"}},{t(23.08)})',
      f'tl.fromTo("#s8b",{{opacity:0,scale:0,y:120}},{{opacity:1,scale:1,y:0,duration:.5,ease:"back.out(2.2)"}},{t(23.10)})',
      f'tl.fromTo("#s8r",{{opacity:0,scale:.4,rotation:0}},{{opacity:1,scale:1,rotation:60,duration:1.6,ease:"power2.out"}},{t(23.12)})',
      f'tl.fromTo("#p8w",{{scale:.55}},{{scale:.6,duration:.16,yoyo:true,repeat:1}},{t(23.72)})',
      f'tl.to("#s8cam",{{y:-1920,filter:"blur(20px)",duration:.34,ease:"power3.in"}},{t(24.44)})']

# ================================================================== S9 CTA
a, b = S['s9']
st = [('Comment <b>STORE</b>', 25.56), ('Team aapko <b>DM</b> karegi', 26.54), ('Saari <b>details</b> milengi', 27.54)]
sts = ''.join(f'<div class="step" id="sp{i}"><em>{i + 1}</em><span>{s}</span></div>' for i, (s, _) in enumerate(st))
clip('s9', a, b, f'''<div class="bg blushw"></div>
<div id="s9cam" class="cam"><div class="h9" id="h9">Comment <b class="grad">STORE</b> <img src="{E('1f447')}"></div>
<div class="cbox" id="cb"><div class="cava"></div><div class="cin"><span id="ctxt"></span><em id="ccur">|</em><i id="cph">Add a comment…</i></div><div class="post" id="cpost">Post</div><div class="ripple" id="crip"></div></div>
<div class="steps" id="sps">{sts}</div>
<div class="endk" id="endk">Koolex <span>Creators</span></div></div>''')
h.append(f'<div id="v9w" style="position:absolute;left:330px;top:965px;width:420px;z-index:4"><video id="v9" class="clip" data-start="25.000" data-duration="{TOTAL - 25:.3f}" data-track-index="3" muted playsinline src="assets/p/hf_blue.webm" style="width:420px"></video></div>')
J += [f'tl.fromTo("#s9cam",{{y:1920}},{{y:0,duration:.4,ease:"expo.out"}},{t(a)})',
      f'tl.fromTo("#cb",{{opacity:0,y:60,scale:.9}},{{opacity:1,y:0,scale:1,duration:.45,ease:"back.out(1.5)"}},{t(24.85)})',
      f'tl.set("#cph",{{opacity:0}},{t(25.28)})', 'type("#ctxt","STORE",25.30,.07)',
      f'tl.fromTo("#cpost",{{scale:1,backgroundColor:"#c9cbe0"}},{{scale:1.12,backgroundColor:"#4f8bff",duration:.2,ease:"back.out(3)"}},{t(25.66)})',
      f'tl.fromTo("#crip",{{scale:0,opacity:.6}},{{scale:3,opacity:0,duration:.5,ease:"power2.out"}},{t(25.92)})',
      f'tl.fromTo("#h9",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.4,ease:"back.out(1.8)"}},{t(25.3)})']
for i, (s, ts) in enumerate(st):
    J.append(f'tl.fromTo("#sp{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.45,ease:"expo.out"}},{t(ts)})')
J += [f'tl.to(["#sps","#cb"],{{opacity:0,y:-40,filter:"blur(8px)",duration:.3,ease:"power2.in"}},{t(28.35)})',
      f'tl.fromTo("#endk",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.5,ease:"expo.out"}},{t(28.5)})',
      f'tl.fromTo("#v9w",{{opacity:0,y:160,scale:.7}},{{opacity:1,y:0,scale:1,duration:.7,ease:"back.out(1.4)"}},{t(25.05)})',
      f'tl.to("#v9w",{{y:-150,scale:1.45,duration:.7,ease:"power3.inOut"}},{t(28.3)})']

# ================================================================== captions
for i, (ca, cb_, tx) in enumerate(CAPS):
    h.append(f'<div id="cap{i}" class="clip cap" data-start="{ca:.3f}" data-duration="{cb_ - ca:.3f}" data-track-index="9"><span id="capi{i}">{tx}</span></div>')
    J.append(f'tl.fromTo("#capi{i}",{{opacity:0,y:18,scale:.96}},{{opacity:1,y:0,scale:1,duration:.18,ease:"power3.out"}},{t(ca)})')

# ------------------------------------------------------------------ write
CSS = open('/home/claude/b13/style.css').read()
html = f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="assets/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-motion-blur="on">
{chr(10).join(h)}
<div class="grain"></div><div class="vig"></div>
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
function shake(sel, at, amp) {{ const k=[1,-.8,.6,-.45,.3,-.15,0]; k.forEach((v,i)=>tl.to(sel,{{x:v*amp,y:-v*amp*.6,duration:.035,ease:"none"}},at+i*.035)); }}
function type(sel, text, at, step) {{ for (let i=1;i<=text.length;i++) tl.set(sel,{{textContent:text.slice(0,i)}},at+(i-1)*step); }}
{chr(10).join(J)}
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>'''
open(OUT, 'w').write(html)
print('ok', len(h), 'clips,', len(J), 'tweens')
