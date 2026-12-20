"""Koolex Creators — landscape YouTube film (1920x1080) built for HyperFrames."""
import random, math
OUT = '/home/claude/hftest/yt/index.html'
TOTAL = 132.3
R = random.Random(7)
E = lambda c: f'assets/e/{c}.webp'
P = lambda c: f'assets/p/{c}.png'
h, J = [], []
def t(x): return f'{x:.3f}'

SC = [('A', 0, 5.10), ('B', 5.10, 11.92), ('C', 11.92, 17.70), ('D', 17.70, 25.94), ('E', 25.94, 31.96), ('F', 31.96, 39.08),
      ('G', 39.08, 49.22), ('H', 49.22, 55.10), ('I', 55.10, 61.98), ('J', 61.98, 70.62), ('K', 70.62, 76.74), ('L', 76.74, 86.45),
      ('M', 86.45, 92.80), ('N', 92.80, 100.12), ('O', 100.12, 107.84), ('O2', 107.84, 113.38), ('P', 113.38, 124.02), ('Q', 124.02, TOTAL)]
SCN = {k: (a, b) for k, a, b in SC}


def scene(k, inner, z=2):
    a, b = SCN[k]
    h.append(f'<div id="sc{k}" class="clip scene" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="1" style="z-index:{z}">'
             f'<div class="wrap" id="w{k}">{inner}</div></div>')
    if b < TOTAL:
        J.append(f'leave("#w{k}",{t(b - .42)})')


# ======================================================== persistent background (whole film)
bok = ''.join(f'<i class="bk" id="bk{i}" style="left:{R.randint(0, 1880)}px;top:{R.randint(0, 1040)}px;width:{(s := R.randint(10, 46))}px;height:{s}px;'
              f'opacity:{R.uniform(.25, .6):.2f}"></i>' for i in range(26))
h.append(f'<div id="bg" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="0" style="position:absolute;inset:0;z-index:0">'
         f'<div class="sky"></div><div class="blob" id="bl1"></div><div class="blob" id="bl2"></div><div class="blob" id="bl3"></div>{bok}</div>')
for i, (x, y, d) in enumerate([(260, 140, 34), (-300, 160, 41), (200, -220, 47)]):
    J.append(f'tl.to("#bl{i + 1}",{{x:{x},y:{y},duration:{d},ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL // d) + 1}}},0)')
for i in range(26):
    d = R.uniform(14, 26)
    J.append(f'tl.to("#bk{i}",{{y:{R.randint(-160, -60)},x:{R.randint(-60, 60)},duration:{d:.1f},ease:"sine.inOut",yoyo:true,repeat:{int(TOTAL // d) + 1}}},0)')


def float_(sel, at, dur, amp=14, per=2.6):
    J.append(f'tl.to("{sel}",{{y:-{amp},duration:{per / 2},ease:"sine.inOut",yoyo:true,repeat:{max(1, int(dur / (per / 2)) - 1)}}},{t(at)})')


# ======================================================== A — Congratulations
conf = ''.join(f'<i class="cf" id="cfa{i}" style="left:{R.randint(60, 1860)}px;background:{R.choice(["#ff8fb3", "#b48cff", "#8fb6ff", "#ffd36e", "#8fe3c6"])};'
               f'width:{R.randint(10, 16)}px;height:{R.randint(18, 28)}px"></i>' for i in range(40))
scene('A', f'''<div class="conf">{conf}</div><div class="rays" id="raysA"></div>
<div class="hA"><span class="grad">Congratulations!</span></div>
<div class="ticket" id="tk"><div class="tkava"><img src="{E('1f973')}"></div>
 <div class="tktx"><div class="tk1" id="tk1">You're selected</div><div class="tk2" id="tk2">The new face of <b class="grad">Koolex</b></div></div>
 <div class="tkstar"><img src="{E('2728')}"></div></div>''')
for i in range(40):
    y0 = R.randint(-200, 500)
    J.append(f'tl.fromTo("#cfa{i}",{{y:{y0},rotation:0}},{{y:{y0 + 1100},rotation:{R.randint(-540, 540)},duration:{R.uniform(4.6, 6.5):.2f},ease:"none"}},0)')
J += ['tl.fromTo(".hA",{scale:1.04},{scale:1,duration:2,ease:"power2.out"},0)',
      'tl.fromTo("#raysA",{rotation:0,opacity:.7},{rotation:30,opacity:.7,duration:5.1,ease:"none"},0)',
      'tl.fromTo("#tk",{opacity:0,y:120,rotationX:40,rotationY:-12},{opacity:1,y:0,rotationX:8,rotationY:-6,duration:1.1,ease:"expo.out"},1.25)',
      'tl.to("#tk",{rotationX:0,rotationY:6,duration:2.6,ease:"sine.inOut"},2.4)',
      'tl.fromTo("#tk2",{opacity:0,x:-30},{opacity:1,x:0,duration:.6,ease:"expo.out"},3.6)']

# ======================================================== B — Meet Koolhug
scene('B', f'''<div class="lcol"><div class="kick" id="bMeet">Meet</div><div class="mega grad" id="bName">Koolhug</div>
<div class="chips"><div class="chip" id="bc1"><img src="{E('1f970')}">Super soft cuddle buddy</div>
<div class="chip warm" id="bc2"><img src="{E('2764-fe0f')}">Warm hot-water bottle inside</div></div></div>
<div class="glow" id="bGlow"></div>''')
h.append(f'<div id="vBw" class="vw" style="left:1000px;top:120px;width:820px;z-index:3"><video id="vB" class="clip" data-start="5.100" data-duration="6.820" '
         f'data-track-index="2" muted playsinline src="assets/p/orbit_pink.webm" style="width:820px"></video></div>')
J += ['rise("#bMeet",5.10)', 'tl.fromTo("#bName",{opacity:0,scale:.85,filter:"blur(16px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:1,ease:"expo.out"},5.45)',
      'rise("#bc1",6.7)', 'rise("#bc2",9.95)',
      'tl.fromTo("#vBw",{opacity:0,x:120,scale:.92},{opacity:1,x:0,scale:1,duration:1.1,ease:"expo.out"},5.2)',
      'tl.to("#vBw",{opacity:0,y:-30,filter:"blur(14px)",duration:.4,ease:"power2.in"},11.5)',
      'tl.fromTo("#bGlow",{opacity:0,scale:.6},{opacity:1,scale:1,duration:1.2,ease:"power2.out"},10.0)']

# ======================================================== C — benefits
cards = [('1f338', 'Period cramps', 'Instant relief', 11.92), ('2744-fe0f', 'Winter nights', 'Cozy bed companion', 13.90), ('1f381', 'So cute', 'The perfect gift', 16.0)]
cc = ''.join(f'<div class="bcard" id="cc{i}"><img src="{E(e)}"><div class="bt">{a_}</div><div class="bs">{b_}</div></div>' for i, (e, a_, b_, _) in enumerate(cards))
scene('C', f'<div class="row3">{cc}</div>')
for i, (*_, ts) in enumerate(cards):
    J.append(f'tl.fromTo("#cc{i}",{{opacity:0,rotationY:-70,y:60,filter:"blur(10px)"}},{{opacity:1,rotationY:0,y:0,filter:"blur(0px)",duration:1,ease:"expo.out"}},{t(ts + .05)})')
    float_(f'#cc{i} img', ts + .4, 17.7 - ts - .4, 10, 2.4 + i * .3)

# ======================================================== D — who it's for + loved
scene('D', f'''<div class="hTop" id="dH">Anyone who needs a <b class="grad">warm hug</b></div>
<img class="prodD" id="dP" src="{P('grey')}">
<div class="ochip" id="d1" style="left:250px;top:380px"><img src="{E('1f393')}">College girls</div>
<div class="ochip" id="d2" style="left:1330px;top:330px"><img src="{E('1f3e0')}">Hostel students</div>
<div class="ochip" id="d3" style="left:1300px;top:700px"><img src="{E('1f4bb')}">Work from home</div>
<div class="forthem" id="dF">Koolhug is <b class="grad">for them</b></div>
<div id="hearts">{''.join(f'<img class="ht" id="ht{i}" src="{E(R.choice(["2764-fe0f", "1f497", "1fa77", "1f49c"]))}">' for i in range(14))}</div>''')
J += ['tl.fromTo("#dP",{opacity:0,scale:.8,y:60},{opacity:1,scale:1,y:0,duration:1.1,ease:"expo.out"},17.75)',
      'pop("#d1",17.75)', 'pop("#d2",18.85)', 'pop("#d3",19.6)', 'rise("#dH",20.45)',
      'tl.to("#dH",{opacity:0,y:-20,duration:.35},21.3)', 'rise("#dF",21.5)']
float_('#d1', 18.5, 7, 12, 3); float_('#d2', 19.5, 6, 12, 3.4); float_('#d3', 20.3, 5.3, 12, 2.8)
for i in range(14):
    x = R.randint(-330, 330)
    J.append(f'tl.fromTo("#ht{i}",{{opacity:0,x:{x},y:0,scale:.4}},{{opacity:1,y:-{R.randint(260, 420)},x:{x + R.randint(-60, 60)},scale:{R.uniform(.7, 1.1):.2f},duration:1.6,ease:"power2.out"}},{t(23.1 + i * .17)})')
    J.append(f'tl.to("#ht{i}",{{opacity:0,duration:.5}},{t(24.6 + i * .06)})')

# ======================================================== E — 4 colours
cols = [('grey', 'Cool Grey', 28.22), ('pink', 'Baby Pink', 29.04), ('purple', 'Soft Lavender', 30.12), ('blue', 'Dreamy Blue', 31.16)]
pe = ''.join(f'<div class="ped" id="pe{i}"><div class="pfl" id="pf{i}"><img src="{P(c)}"></div><div class="shadow"></div><div class="pname">{n}</div></div>' for i, (c, n, _) in enumerate(cols))
dots = ''.join(f'<i class="dot" id="dt{i}" style="background:{c}"></i>' for i, c in enumerate(['#bfc3cc', '#ffb3cc', '#c9b5ff', '#9cc0ff']))
scene('E', f'<div class="hTop" id="eH">Available in <b class="grad">4 dreamy colours</b><div class="dots">{dots}</div></div><div class="row4">{pe}</div>')
J += ['rise("#eH",25.98)'] + [f'pop("#dt{i}",{t(26.76 + i * .12)})' for i in range(4)]
for i, (c, n, ts) in enumerate(cols):
    J.append(f'tl.fromTo("#pe{i}",{{opacity:0,y:120,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.9,ease:"expo.out"}},{t(ts - .1)})')
    float_(f'#pf{i}', ts + .5, 31.96 - ts, 12, 2.6 + i * .25)

# ======================================================== F — your store
scene('F', f'''<div class="hTop" id="fH">Now this can be <b class="grad">your store</b></div>
<div class="browser" id="br"><div class="brbar"><i></i><i></i><i></i><div class="url" id="url"><img src="{E('1f517')}"><span id="urlt"></span></div></div>
 <div class="brhead"><div class="bava"><img src="{E('1f6cd-fe0f')}"></div><div class="bname"><span id="bnm"></span><em id="bcur">|</em></div></div>
 <div class="brprods">{''.join(f'<div class="bp" id="bp{i}"><img src="{P(c)}"><div class="tag" id="tg{i}">Special price ✦</div></div>' for i, c in enumerate(['grey', 'pink', 'purple', 'blue']))}</div></div>
<div class="callout" id="co1" style="left:150px;top:330px">Your name on top</div>
<div class="callout" id="co2" style="left:1460px;top:268px">Your own link</div>
<div class="callout" id="co3" style="left:1450px;top:880px">Special price for followers</div>''')
J += ['rise("#fH",31.98)', 'tl.fromTo("#br",{opacity:0,y:160,rotationX:24,scale:.92},{opacity:1,y:0,rotationX:0,scale:1,duration:1.2,ease:"expo.out"},33.1)',
      'type("#bnm","Riya\'s Store",34.2,.06)', 'tl.to("#bcur",{opacity:0,duration:.01,repeat:11,yoyo:true,repeatDelay:.25},34.2)', 'pop("#co1",34.3)',
      'type("#urlt","koolex.in/riya",35.7,.045)', 'pop("#co2",35.75)']
for i in range(4):
    J.append(f'tl.fromTo("#bp{i}",{{opacity:0,y:40}},{{opacity:1,y:0,duration:.6,ease:"expo.out"}},{t(33.6 + i * .1)})')
    J.append(f'pop("#tg{i}",{t(37.0 + i * .12)})')
J += ['pop("#co3",37.6)']

# ======================================================== G — the deal
scene('G', f'''<div class="hTop" id="gH">The deal? <b class="grad">You choose.</b></div>
<div class="share" id="sh"><div class="shlab" id="shl">30% share</div><div class="track"><div class="fillF" id="fF"></div><div class="fillY" id="fY"></div><div class="knob" id="kn"></div></div>
 <div class="legend"><div class="lg" id="lg1"><img src="{E('1f465')}"><span>Followers</span><b>10% off</b></div><div class="lg" id="lg2"><img src="{E('1f49c')}"><span>You</span><b>20%</b></div></div></div>
<div class="every" id="ev"><span class="grad big">20%</span><div><b>on every sale</b><i>directly yours</i></div></div>''')
J += ['rise("#gH",39.1)', 'tl.fromTo("#sh",{opacity:0,y:60},{opacity:1,y:0,duration:.9,ease:"expo.out"},40.4)',
      'tl.fromTo("#fF",{scaleX:0},{scaleX:1,duration:.9,ease:"power3.inOut"},40.7)', 'tl.set("#fY",{scaleX:0},40.0)',
      'tl.fromTo("#kn",{opacity:0,x:1200},{opacity:1,x:1200,duration:.3},42.4)',
      'tl.to("#kn",{x:400,duration:1.3,ease:"power3.inOut"},42.7)', 'tl.to("#fF",{scaleX:.3333,duration:1.3,ease:"power3.inOut"},42.7)',
      'tl.fromTo("#fY",{scaleX:0},{scaleX:1,duration:1.3,ease:"power3.inOut"},42.7)',
      'pop("#lg1",43.4)', 'pop("#lg2",45.3)',
      'tl.to(["#sh","#gH"],{opacity:0,y:-40,filter:"blur(12px)",duration:.45,ease:"power2.in"},46.0)',
      'tl.fromTo("#ev",{opacity:0,scale:.7,filter:"blur(14px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:.9,ease:"expo.out"},46.4)']

# ======================================================== H — we handle the rest
tiles = [('1f6cd-fe0f', 'Store', 50.90), ('1f4b3', 'Payments', 51.68), ('1f4e6', 'Packing', 52.32), ('1f69a', 'Delivery', 52.92), ('1f504', 'Returns', 53.62), ('1f3a7', 'Support', 54.28)]
tt = ''.join(f'<div class="tile" id="tl{i}"><img src="{E(e)}"><span>{n}</span><i id="tc{i}">✓</i></div>' for i, (e, n, _) in enumerate(tiles))
scene('H', f'<div class="hTop" id="hH">We handle <b class="grad">the rest</b></div><div class="grid6">{tt}</div>')
J += ['rise("#hH",49.25)']
for i, (*_, ts) in enumerate(tiles):
    J.append(f'tl.fromTo("#tl{i}",{{opacity:0,rotationX:-80,y:40}},{{opacity:1,rotationX:0,y:0,duration:.8,ease:"expo.out"}},{t(ts - .08)})')
    J.append(f'tl.fromTo("#tc{i}",{{scale:0}},{{scale:1,duration:.45,ease:"back.out(2.5)"}},{t(ts + .3)})')

# ======================================================== I — you just create
orb = [('1f3ac', 'Reels', 56.44, -470, -110), ('1f4f8', 'Stories', 57.06, 470, -110), ('1f5bc-fe0f', 'Posts', 57.80, -520, 170), ('1f534', 'Lives', 58.60, 520, 170), ('2728', 'Highlights', 59.24, 0, 330)]
ob = ''.join(f'<div class="bub" id="ob{i}" style="left:{960 + dx - 150}px;top:{560 + dy - 60}px"><img src="{E(e)}"><span>{n}</span><b class="lk" id="lk{i}"><img src="{E("1f517")}"></b></div>' for i, (e, n, _, dx, dy) in enumerate(orb))
scene('I', f'<div class="hTop" id="iH">You just <b class="grad">create</b></div><div class="phoneI" id="phI"><div class="scrI"><div class="playI">▶</div></div></div>{ob}')
J += ['rise("#iH",55.12)', 'tl.fromTo("#phI",{opacity:0,y:80,scale:.9},{opacity:1,y:0,scale:1,duration:1,ease:"expo.out"},55.5)']
for i, (e, n, ts, dx, dy) in enumerate(orb):
    J.append(f'tl.fromTo("#ob{i}",{{opacity:0,x:{-dx * .4:.0f},y:{-dy * .4:.0f},scale:.5}},{{opacity:1,x:0,y:0,scale:1,duration:.8,ease:"back.out(1.5)"}},{t(ts - .05)})')
    J.append(f'pop("#lk{i}",{t(60.7 + i * .1)})')
    float_(f'#ob{i} img', ts + .5, 61.98 - ts - .5, 8, 2.2 + i * .2)

# ======================================================== J — no limit
scene('J', f'''<div class="hTop" id="jH">The best part: <b class="grad">no limit</b> <img class="inl" src="{E('267e-fe0f')}"></div>
<div class="reel" id="rl"><div class="rlscr"><div class="rlplay">▶</div><div class="rlv"><img src="{E('2764-fe0f')}"><b id="rlc">0</b></div></div></div>
<div class="orders" id="ord"><img src="{E('1f4e6')}"><div><b id="oc">0</b><span>orders</span></div></div>
<svg class="chart" id="chart" viewBox="0 0 900 420"><path id="cpath" d="M20,400 C260,390 420,360 560,250 S780,40 880,20" fill="none" stroke="url(#cg)" stroke-width="14" stroke-linecap="round"/>
<defs><linearGradient id="cg" x1="0" x2="1"><stop offset="0" stop-color="#ff5c93"/><stop offset=".5" stop-color="#a35cff"/><stop offset="1" stop-color="#4f8bff"/></linearGradient></defs></svg>
<div class="one" id="one">Sirf <b class="grad">ek reel</b> <img class="inl" src="{E('1f680')}"></div>''')
J += ['rise("#jH",62.6)', 'tl.fromTo("#rl",{opacity:0,y:80,rotationY:-30},{opacity:1,y:0,rotationY:-10,duration:1,ease:"expo.out"},65.1)',
      'tl.to("#rlc",{innerText:98000,snap:"innerText",duration:2.6,ease:"power2.in"},65.4)',
      'tl.fromTo("#ord",{opacity:0,x:80},{opacity:1,x:0,duration:.8,ease:"expo.out"},66.3)',
      'tl.to("#oc",{innerText:4800,snap:"innerText",duration:1.6,ease:"power3.in"},66.4)',
      'tl.fromTo("#cpath",{strokeDasharray:1200,strokeDashoffset:1200},{strokeDashoffset:0,duration:1.6,ease:"power2.inOut"},66.2)',
      'tl.to(["#jH"],{opacity:0,y:-30,duration:.4},68.0)', 'rise("#one",68.15)']

# ======================================================== K — ambassador
scene('K', f'''<div class="hTop" id="kH">50 sales in a month</div>
<svg class="ring" viewBox="0 0 400 400"><circle cx="200" cy="200" r="170" stroke="#e7e1f7" stroke-width="26" fill="none"/>
<circle id="rg" cx="200" cy="200" r="170" stroke="url(#rgg)" stroke-width="26" fill="none" stroke-linecap="round" transform="rotate(-90 200 200)" stroke-dasharray="1068" stroke-dashoffset="1068"/>
<defs><linearGradient id="rgg"><stop offset="0" stop-color="#ff5c93"/><stop offset="1" stop-color="#4f8bff"/></linearGradient></defs></svg>
<div class="ringn"><b id="rn">0</b><span>/ 50</span></div><img class="medal" id="md" src="{E('1f3c5')}">
<div class="amb" id="amb">Koolex <b class="grad">Ambassador</b></div><div class="plus" id="pls">+5% extra on every sale</div>''')
J += ['rise("#kH",70.65)', 'tl.to("#rg",{strokeDashoffset:0,duration:1.8,ease:"power2.inOut"},71.0)', 'tl.to("#rn",{innerText:50,snap:"innerText",duration:1.8,ease:"power2.inOut"},71.0)',
      'tl.to(".ringn",{opacity:0,scale:.6,duration:.3},73.1)',
      'tl.fromTo("#md",{opacity:0,scale:0,rotation:-30},{opacity:1,scale:1,rotation:0,duration:.9,ease:"back.out(2)"},73.3)',
      'rise("#amb",73.5)', 'pop("#pls",75.1)']

# ======================================================== L — bonus + UPI payouts
scene('L', f'''<div class="hTop" id="lH">Plus, paid <b class="grad">separately</b> for content</div>
<div class="bonus" id="bon"><img src="{E('1f3a5')}"><span>Content bonus</span><img class="sm" src="{E('2728')}"></div>
<div class="payrow" id="pr"><div class="noti" id="nt"><img src="{E('1f4b0')}"><div><b>Payment received</b><span>Earnings credited to your UPI</span></div><em>UPI</em></div>
<div class="cal" id="cal"><div class="calh">Every month</div><div class="calg">{''.join(f'<i class="{"on" if d == 5 else ""}" id="{"d5" if d == 5 else ""}">{d}</i>' for d in range(1, 15))}</div></div></div>''')
J += ['rise("#lH",76.8)', 'tl.fromTo("#bon",{opacity:0,scale:.7},{opacity:1,scale:1,duration:.9,ease:"back.out(1.6)"},78.9)',
      'tl.to(["#lH","#bon"],{opacity:0,y:-40,filter:"blur(12px)",duration:.45,ease:"power2.in"},81.2)',
      'tl.fromTo("#nt",{opacity:0,y:-80},{opacity:1,y:0,duration:.9,ease:"expo.out"},81.7)',
      'tl.fromTo("#cal",{opacity:0,y:60},{opacity:1,y:0,duration:.9,ease:"expo.out"},84.5)',
      'tl.fromTo("#d5",{scale:1},{scale:1.35,duration:.35,ease:"back.out(3)",yoyo:true,repeat:1},85.3)']

# ======================================================== M — free, zero risk
scene('M', f'''<div class="freeBig" id="fr">Opening a store: <b class="grad">FREE</b></div>
<div class="nos">{''.join(f'<div class="no" id="no{i}"><img src="{E("274c")}">No {w}</div>' for i, w in enumerate(['fee', 'stock', 'target']))}</div>
<div class="risk"><div class="rk" id="rk1">Zero risk</div><div class="rk up" id="rk2">Only upside <img src="{E('1f4c8')}"></div></div>''')
J += ['tl.fromTo("#fr",{opacity:0,scale:.85,filter:"blur(14px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:.9,ease:"expo.out"},86.5)',
      'pop("#no0",88.12)', 'pop("#no1",88.8)', 'pop("#no2",89.6)', 'rise("#rk1",90.4)', 'rise("#rk2",91.2)']

# ======================================================== N — 3 steps
steps = [('Open your store', '1f6cd-fe0f', 93.96), ('Order your Koolhug from it', None, 95.54), ('Share your link', '1f517', 98.16)]
sn = ''.join(f'<div class="st" id="st{i}"><div class="stn">{i + 1}</div>' + (f'<img src="{E(e)}">' if e else f'<img class="pimg" src="{P("pink")}">') + f'<span>{tx}</span></div>' for i, (tx, e, _) in enumerate(steps))
scene('N', f'''<div class="hTop" id="nH">Just <b class="grad">3 steps</b></div><svg class="path3" viewBox="0 0 1500 40"><path id="p3" d="M40,20 L1460,20" stroke="#d9d0f5" stroke-width="6" stroke-dasharray="14 16" fill="none"/></svg><div class="steps3">{sn}</div>''')
J += ['rise("#nH",92.82)', 'tl.fromTo("#p3",{strokeDashoffset:600,opacity:0},{strokeDashoffset:0,opacity:1,duration:5.5,ease:"none"},93.9)']
for i, (*_, ts) in enumerate(steps):
    J.append(f'tl.fromTo("#st{i}",{{opacity:0,y:80,scale:.85}},{{opacity:1,y:0,scale:1,duration:.9,ease:"back.out(1.4)"}},{t(ts)})')

# ======================================================== O — why not free
scene('O', f'''<div class="q" id="q1">Why don't we send Koolhug <b class="grad">free?</b></div>
<div class="why" id="why"><img src="{E('2696-fe0f')}"><div><b>Free product = pressure</b><span id="ws">“I'll have to say good things…”</span></div></div>
<div class="voice" id="vc"><img src="{E('1f5e3-fe0f')}">We don't buy <b class="grad">your voice</b></div>''')
J += ['tl.fromTo("#q1",{opacity:0,scale:.9,filter:"blur(14px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:.9,ease:"expo.out"},100.15)',
      'tl.to("#q1",{y:-170,scale:.8,duration:.8,ease:"power3.inOut"},101.9)', 'rise("#why",102.3)', 'rise("#ws",104.4)',
      'tl.to("#why",{opacity:.25,scale:.92,duration:.5},105.7)', 'tl.fromTo("#vc",{opacity:0,y:60},{opacity:1,y:0,duration:.8,ease:"expo.out"},105.9)']

scene('O2', f'''<div class="hTop" id="o2H">Try it like a <b class="grad">genuine customer</b></div>
<img class="prodO" id="o2P" src="{P('purple')}"><div class="ret" id="ret"><div class="r1">Didn't like it?</div><div class="r2"><img src="{E('1f504')}">Return it · full refund</div></div>''')
J += ['rise("#o2H",107.9)', 'tl.fromTo("#o2P",{opacity:0,y:80,scale:.85},{opacity:1,y:0,scale:1,duration:1,ease:"expo.out"},108.3)',
      'rise("#ret",110.8)', 'tl.fromTo("#ret .r2",{opacity:0,x:-30},{opacity:1,x:0,duration:.6,ease:"expo.out"},111.8)']
float_('#o2P', 109, 4.2, 12, 2.8)

# ======================================================== P — no pressure + from the heart
scene('P', f'''<div class="np" id="np"><div class="npq">Liked it, but no content?</div><div class="npa">No problem. <b class="grad">Koolhug is yours.</b></div></div>
<img class="prodP" id="pP" src="{P('pink')}">
<div class="look" id="lk"><img src="{E('1f50d')}">We're looking for <b class="grad">creators like you</b></div>
<div class="heartQ" id="hq"><img id="hb" src="{E('1f497')}"><div>The best recommendation<br><b class="grad">comes from the heart</b></div></div>''')
J += ['rise("#np",113.4)', 'tl.fromTo("#np .npa",{opacity:0},{opacity:1,duration:.5},115.85)',
      'tl.fromTo("#pP",{opacity:0,scale:.8,y:60},{opacity:1,scale:1,y:0,duration:1,ease:"expo.out"},116.6)',
      'tl.to(["#np","#pP"],{opacity:0,y:-40,filter:"blur(12px)",duration:.45,ease:"power2.in"},117.3)',
      'rise("#lk",117.6)', 'tl.to("#lk",{opacity:0,y:-40,filter:"blur(12px)",duration:.4,ease:"power2.in"},120.6)',
      'rise("#hq",121.0)', 'tl.fromTo("#hb",{scale:1},{scale:1.18,duration:.32,ease:"power2.out",yoyo:true,repeat:5},122.9)']

# ======================================================== Q — end card
scene('Q', f'''<div class="wait" id="wt">Your store is <b class="grad">waiting</b></div><div class="grow" id="gr">Let's grow together</div>
<div class="endc" id="ec"><div class="cta">Open your store · <b>totally free</b></div><div class="dom grad">koolex.in</div>
<div class="lineup">{''.join(f'<img id="lu{i}" src="{P(c)}">' for i, c in enumerate(['grey', 'pink', 'purple', 'blue']))}</div><div class="wm">Koolex <span>Creators</span></div></div>''')
J += ['rise("#wt",124.05)', 'rise("#gr",125.6)', 'tl.to(["#wt","#gr"],{opacity:0,y:-40,filter:"blur(12px)",duration:.45,ease:"power2.in"},126.3)',
      'rise("#ec .cta",126.6)', 'tl.fromTo("#ec .dom",{opacity:0,scale:.85,filter:"blur(14px)"},{opacity:1,scale:1,filter:"blur(0px)",duration:1,ease:"expo.out"},127.95)',
      'rise("#ec .wm",129.2)']
for i in range(4):
    J.append(f'tl.fromTo("#lu{i}",{{opacity:0,y:80}},{{opacity:1,y:0,duration:.9,ease:"expo.out"}},{t(128.5 + i * .12)})')
    float_(f'#lu{i}', 129.6, 2.6, 10, 2.4 + i * .3)

CSS = open('/home/claude/yt/style.css').read()
html = f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080">
<script src="assets/gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
{chr(10).join(h)}
<div class="grain"></div>
<audio id="vo" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="8" src="assets/mix.wav"></audio>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
function rise(s,at){{tl.fromTo(s,{{opacity:0,y:40,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.9,ease:"expo.out"}},at);}}
function pop(s,at){{tl.fromTo(s,{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.75,ease:"back.out(1.7)"}},at);}}
function leave(s,at){{tl.to(s,{{opacity:0,y:-30,filter:"blur(14px)",duration:.4,ease:"power2.in"}},at);}}
function type(sel,text,at,step){{for(let i=1;i<=text.length;i++) tl.set(sel,{{textContent:text.slice(0,i)}},at+(i-1)*step);}}
{chr(10).join(J)}
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>'''
open(OUT, 'w').write(html)
print('ok', len(h), 'clips', len(J), 'lines')
