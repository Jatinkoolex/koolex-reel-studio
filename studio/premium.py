"""Premium reel engine (HyperFrames + GSAP), the B13 level, fully automatic.

Input: the timing table of the voice. The auto-director tags each part of the story; every part gets
a premium scene from the library below (store reveal, order flood with a 3D product orbit, backend
checklist, comment-box CTA ...), with 3D icons, real HD Koolhug photos, camera moves, a different
transition per cut, sound hits, music and a subtitle for every spoken line.
Every reel differs: palette order, layouts, transitions and music are picked from the seed.
"""
import glob, html, json, math, os, random, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import director  # noqa: E402

W, H = 1080, 1920
HFV = os.environ.get('HF_VERSION', '0.10.55')
EMOJI_DIR = os.environ.get('EMOJI_DIR', os.path.join(ROOT, 'vendor/assets/node_modules/@lobehub/fluent-emoji-3d/assets'))
GSAP = os.environ.get('GSAP_JS', os.path.join(ROOT, 'vendor/assets/node_modules/gsap/dist/gsap.min.js'))
COLORS = ['grey', 'pink', 'purple', 'blue']
MUSIC = [('cine', 80), ('explainer', 104), ('lofi', 84), ('uke', 110), ('synth', 100), ('funk', 108)]
BGS = ['blush', 'lav', 'mint', 'sky', 'peach', 'white']
ENTRANCES = ['slideUp', 'whip', 'zoomIn', 'iris', 'flash', 'slideLeft']
esc = lambda s: html.escape(str(s), quote=True)
HI = re.compile(r'\b(store|STORE|sale|earning|followers|free|content|discount|koolex|Koolex|Koolhug|business|kamai|orders?)\b|(स्टोर|कमाई|फ्री|फॉलोअर्स)', re.I)


def hi(text):
    done = [0]

    def f(m):
        if done[0] >= 2:
            return m.group(0)
        done[0] += 1
        return '<b>' + m.group(0) + '</b>'
    return HI.sub(f, esc(text))


def t(x):
    return f'{x:.3f}'


# ------------------------------------------------------------------ emoji
def emoji_file(e):
    cps = [f'{ord(c):x}' for c in e]
    for cand in ('-'.join(cps), '-'.join(c for c in cps if c != 'fe0f'), '-'.join(cps + ['fe0f'])):
        p = os.path.join(EMOJI_DIR, cand + '.webp')
        if os.path.exists(p):
            return p
    return None


class Reel:
    def __init__(self, tab, seed, name, style=''):
        self.tab, self.name, self.R = tab, name, random.Random(seed)
        self.crazy = bool(re.search(r'cra+z+y|hype|wild|pagal|energetic|mast|fast', style or '', re.I))
        self.h, self.J, self.sfx, self.emojis = [], [], [], {}
        self.dur = tab[-1]['end']
        self.total = round(self.dur + 2.6, 3)
        bgs = BGS[:]
        self.R.shuffle(bgs)
        self.bgs = bgs
        self.ent = ENTRANCES[:]
        self.R.shuffle(self.ent)
        self.music = ('chip', 140) if self.crazy else MUSIC[seed % len(MUSIC)]
        self.hero = COLORS[seed % 4]
        self.store = self.R.choice(["Riya's Store", "Ananya's Store", "Priya's Store", "Simran's Store", "Kavya's Store", "Isha's Store"])
        self.n = 0

    # ---------------------------------------------------------- helpers
    def E(self, e):
        f = emoji_file(e) or emoji_file('✨')
        if not f:
            return ''
        key = os.path.basename(f)
        self.emojis[key] = f
        return 'assets/e/' + key

    def img(self, e, cls='e3d', style=''):
        src = self.E(e)
        return f'<img class="{cls}" src="{src}" style="{style}">' if src else ''

    def P(self, c):
        return f'assets/p/{c}.png'

    def add(self, *lines):
        self.J.extend(lines)

    def s(self, kind, at, g=.8):
        self.sfx.append((round(at, 3), kind, g))

    def ts(self, i):
        return self.tab[i]['start']

    # ---------------------------------------------------------- scene shell
    def scene(self, sid, a, b, inner, bg=None, dark=False):
        bg = bg or ('navy' if dark else self.bgs[self.n % len(self.bgs)])
        self.n += 1
        self.h.append(f'<div id="{sid}" class="clip scene" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="1" style="z-index:{10 * self.n}">'
                      f'<div class="bg {bg}"><div class="blob b1"></div><div class="blob b2"></div></div><div class="cam" id="{sid}c">{inner}</div><div class="flash"></div></div>')
        cam = f'#{sid}c'
        ent = 'slideUp' if a == 0 else self.ent[self.n % len(self.ent)]
        if a > 0:
            if ent == 'slideUp':
                self.add(f'tl.fromTo("#{sid}",{{y:1920}},{{y:0,duration:.45,ease:"expo.out"}},{t(a)})')
            elif ent == 'slideLeft':
                self.add(f'tl.fromTo("#{sid}",{{x:1080}},{{x:0,duration:.42,ease:"expo.out"}},{t(a)})')
            elif ent == 'whip':
                self.add(f'tl.fromTo("#{sid}",{{x:900,filter:"blur(18px)"}},{{x:0,filter:"blur(0px)",duration:.35,ease:"expo.out"}},{t(a)})')
            elif ent == 'zoomIn':
                self.add(f'tl.fromTo("#{sid}",{{scale:1.25,opacity:0,filter:"blur(14px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:.45,ease:"expo.out"}},{t(a)})')
            elif ent == 'iris':
                self.add(f'tl.fromTo("#{sid}",{{clipPath:"circle(0px at 540px 960px)"}},{{clipPath:"circle(1300px at 540px 960px)",duration:.5,ease:"power3.in"}},{t(a)})')
            else:
                self.add(f'tl.fromTo("#{sid} .flash",{{opacity:.9}},{{opacity:0,duration:.35,immediateRender:false}},{t(a)})')
            self.s('whoosh', a - .05, .55)
        # slow living camera
        self.add(f'tl.fromTo("{cam}",{{scale:1}},{{scale:1.045,duration:{max(.5, b - a):.2f},ease:"sine.inOut"}},{t(a)})')
        return cam

    def shake(self, cam, at, amp=18):
        self.add(f'shake("{cam}",{t(at)},{amp})')

    # ---------------------------------------------------------- scenes
    def sc_hook(self, sid, a, b, idx):
        line = director.short(self.tab[idx[0]]['text'], 40)
        ch = director.chips([self.tab[i]['text'] for i in idx], 1)
        e = ch[0][0] if ch else self.R.choice(['🤔', '💭', '👀', '✨'])
        if ch:
            big = ch[0][1] + ('?' if line.rstrip('…').endswith('?') else '')
            lead = line
        else:
            words = line.split()
            big = ' '.join(words[-2:]) if len(words) > 3 else line
            lead = ' '.join(words[:-2]) if len(words) > 3 else ''
        t0 = self.tab[idx[0]]
        if t0.get('big'):                  # script-chosen hook words
            big, lead, e = t0['big'], t0.get('lead', lead), t0.get('emoji', e)
        fs = max(88, min(190, int(1500 / max(4, len(big)))))
        cam = self.scene(sid, a, b, f'''<div class="hk-lead" id="{sid}l">{esc(lead)}</div><div class="hk-big grad" id="{sid}b" style="font-size:{fs}px">{esc(big)}</div>
            {self.img(e, 'e3d hk-e', '')}''', dark=True)
        self.add(f'tl.fromTo("#{sid}b",{{scale:.94}},{{scale:1.04,duration:{max(.6, b - a):.2f},ease:"power2.out"}},{t(a)})',
                 f'tl.fromTo("#{sid} .hk-e",{{rotation:-8,y:0}},{{rotation:10,y:-30,duration:.9,ease:"sine.inOut",yoyo:true,repeat:{max(1, int((b - a) / .9))}}},{t(a)})')
        if len(idx) > 1:
            self.add(f'tl.fromTo("#{sid}b",{{scale:1}},{{scale:1.12,duration:.12,yoyo:true,repeat:1}},{t(self.ts(idx[1]))})')
            self.s('impact', self.ts(idx[1]), .6)

    def chips_scene(self, sid, a, b, idx, dark=False, title=None):
        raw = [self.tab[i]['text'] for i in idx]
        ch = director.chips(raw, 3) or [(self.R.choice(['✨', '💫', '🌸']), director.short(raw[0], 18), 0)]
        lay = self.R.choice(['stack', 'stack', 'orbit'])
        if lay == 'orbit':
            ch = ch[:2]
            pos = [(150, 300), (150, 1120)]
            inner = f'<img class="orb-p" id="{sid}p" src="{self.P(self.R.choice(COLORS))}">'
        else:
            pos = [(150, 470), (150, 760), (150, 1050)]
            inner = ''
        for k, (e, lab, j) in enumerate(ch):
            x, y = pos[k]
            inner += f'<div class="card3 {"dk" if dark else ""} {"sm" if lay == "orbit" else ""}" id="{sid}k{k}" style="left:{x}px;top:{y}px">{self.img(e, "ci")}<span>{esc(lab)}</span></div>'
        if title:
            inner = f'<div class="top" id="{sid}t">{title}</div>' + inner
        cam = self.scene(sid, a, b, inner, dark=dark)
        if lay == 'orbit':
            self.add(f'tl.fromTo("#{sid}p",{{opacity:0,scale:.7,y:80}},{{opacity:1,scale:1,y:0,duration:.8,ease:"expo.out"}},{t(a + .05)})',
                     f'tl.to("#{sid}p",{{y:-22,duration:1.3,ease:"sine.inOut",yoyo:true,repeat:{max(1, int((b - a) / 1.3))}}},{t(a + .9)})')
        if title:
            self.add(f'rise("#{sid}t",{t(a + .05)})')
        for k, (e, lab, j) in enumerate(ch):
            at = max(a + .1 + k * .12, self.ts(idx[min(j, len(idx) - 1)]))
            rot = self.R.choice([-5, -3, 3, 5])
            self.add(f'tl.fromTo("#{sid}k{k}",{{opacity:0,scale:1.7,y:160,rotation:{rot * 3}}},{{opacity:1,scale:1,y:0,rotation:{rot},duration:.4,ease:"back.out(1.6)"}},{t(at)})',
                     f'tl.to("#{sid}k{k} .ci",{{y:-12,duration:1.1,ease:"sine.inOut",yoyo:true,repeat:{max(1, int((b - at) / 1.1))}}},{t(at + .4)})')
            self.s('pop', at, .7)
            if self.crazy:
                self.shake(cam, at + .2, 16)

    def sc_imagine(self, sid, a, b, idx):
        self.chips_scene(sid, a, b, idx, title='<span class="grad">Imagine</span> 💭')

    def sc_store(self, sid, a, b, idx):
        prods = ''.join(f'<div class="prod" id="{sid}r{i}"><div class="pimg"><img src="{self.P(c)}"></div><div class="pn">Koolhug</div><div class="pb">Shop now</div></div>'
                        for i, c in enumerate(self.R.sample(COLORS, 3)))
        cam = self.scene(sid, a, b, f'''<div class="page" id="{sid}pg"><div class="sbar"><div class="pill-kc" id="{sid}kc">✦ Koolex Creators</div>
            <div class="sava">{self.img('🛍️', '')}</div><div class="sname"><span id="{sid}nm"></span><em id="{sid}cu">|</em></div>
            <div class="ssub">Your own online store</div></div><div class="prods">{prods}</div><div class="sweep" id="{sid}sw"></div></div>''', bg='white')
        st = a + .35
        self.add(f'tl.fromTo("#{sid}pg",{{scale:1.1,filter:"blur(10px)"}},{{scale:1,filter:"blur(0px)",duration:.45,ease:"expo.out"}},{t(a)})',
                 f'pop("#{sid}kc",{t(a + .2)})', f'type("#{sid}nm",{json.dumps(self.store)},{t(st)},.07)',
                 f'tl.to("#{sid}cu",{{opacity:0,duration:.01,repeat:9,yoyo:true,repeatDelay:.24}},{t(st)})')
        for i in range(len(self.store)):
            self.s('tick', st + i * .07, .5)
        pt = st + len(self.store) * .07 + .15
        for i in range(3):
            self.add(f'tl.fromTo("#{sid}r{i}",{{opacity:0,y:300,rotationX:-40,scale:.8}},{{opacity:1,y:0,rotationX:0,scale:1,duration:.6,ease:"expo.out"}},{t(pt + i * .18)})')
            self.s('pop', pt + i * .18, .6)
        self.add(f'tl.fromTo("#{sid}sw",{{x:-1400}},{{x:1400,duration:.9,ease:"power2.inOut"}},{t(pt + .8)})')

    def sc_earn(self, sid, a, b, idx):
        n = max(3, min(5, int((b - a) / .8)))
        nt = ''.join(f'<div class="note" id="{sid}o{i}">{self.img("🛍️", "")}<div><b>{esc(self.store)}</b><span>New order! 🎉</span></div><em>now</em></div>' for i in range(n))
        coins = ''.join(f'<img class="coin" id="{sid}co{i}" src="{self.E("🪙")}">' for i in range(12))
        cam = self.scene(sid, a, b, f'''<div class="rays" id="{sid}ry"></div><div class="notes">{nt}</div>''', bg='peach')
        self.h.append(f'<div class="vw" style="left:160px;top:640px;width:760px;z-index:{10 * self.n + 2}"><video class="clip" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="2" muted playsinline src="assets/p/orbit_{self.hero}.webm" style="width:760px"></video></div>')
        self.vids.append((self.hero, b - a + .3))
        self.h.append(f'<div id="{sid}f" class="clip scene" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="3" style="z-index:{10 * self.n + 5};pointer-events:none">'
                      f'<div class="hero6">{coins}</div><div class="earn" id="{sid}e">{self.img("✨", "")}Har sale = <b class="grad">Earning</b></div></div>')
        self.add(f'tl.fromTo("#{sid}ry",{{rotation:0}},{{rotation:40,duration:{b - a:.2f},ease:"none"}},{t(a)})')
        span = max(.8, (b - a) * .55)
        for i in range(n):
            at = a + .5 + i * span / n
            self.add(f'tl.fromTo("#{sid}o{i}",{{opacity:0,y:-160,scale:.9}},{{opacity:1,y:0,scale:1,duration:.38,ease:"back.out(1.4)"}},{t(at)})')
            for k in range(i):
                self.add(f'tl.to("#{sid}o{k}",{{y:{(i - k) * 150},scale:{1 - .06 * (i - k):.2f},opacity:{max(0, 1 - .45 * (i - k)):.2f},filter:"blur({2 * (i - k)}px)",duration:.35,ease:"power2.out"}},{t(at)})')
            self.s('ding', at, .55)
        ce = a + .5 + span + .2
        for i in range(12):
            ang = -math.pi + i * math.pi / 11
            v = self.R.uniform(330, 470)
            self.add(f'tl.fromTo("#{sid}co{i}",{{x:0,y:0,scale:.2,opacity:0}},{{x:{math.cos(ang) * v:.0f},y:{math.sin(ang) * v * .8 - 40:.0f},scale:{self.R.uniform(.8, 1.2):.2f},opacity:1,rotation:{self.R.randint(-200, 200)},duration:.6,ease:"expo.out",immediateRender:false}},{t(ce + i * .015)})',
                     f'tl.to("#{sid}co{i}",{{opacity:0,scale:.3,duration:.35,ease:"power2.in"}},{t(min(b - .3, ce + 1.2))})')
        self.add(f'tl.fromTo("#{sid}e",{{opacity:0,scale:2.2,xPercent:-50}},{{opacity:1,scale:1,xPercent:-50,duration:.25,ease:"power4.in"}},{t(ce - .1)})')
        self.shake(cam, ce + .15, 16)
        self.shake(f'#{sid}f', ce + .15, 16)
        self.s('impact', ce + .1, .7)
        self.s('chime', ce + .15, .8)

    def sc_handle(self, sid, a, b, idx):
        low = ' '.join(self.tab[i]['text'].lower() for i in idx)
        rows = [('📦', 'Shipping'), ('💳', 'Payments'), ('🎧', 'Support')]
        if 'pack' in low:
            rows.insert(1, ('🎁', 'Packing'))
        rw = ''.join(f'<div class="row7" id="{sid}w{i}">{self.img(e, "")}<span>{l}</span><i id="{sid}k{i}">✓</i></div>' for i, (e, l) in enumerate(rows))
        cam = self.scene(sid, a, b, f'''<div class="h7" id="{sid}h">Baaki sab? <b class="grad">Hum.</b></div><div class="rows">{rw}</div>
            <div class="kx" id="{sid}x">Koolex<div class="kxs">sambhalega ✓</div></div>''', dark=True)
        self.add(f'rise("#{sid}h",{t(a + .05)})')
        step = max(.28, min(.6, (b - a - 1.4) / len(rows)))
        for i in range(len(rows)):
            at = a + .4 + i * step
            self.add(f'tl.fromTo("#{sid}w{i}",{{opacity:0,x:-500}},{{opacity:1,x:0,duration:.45,ease:"expo.out"}},{t(at)})',
                     f'tl.fromTo("#{sid}k{i}",{{scale:0,rotation:-90}},{{scale:1,rotation:0,duration:.3,ease:"back.out(3)"}},{t(at + .25)})')
            self.s('pop', at, .6)
            self.s('tick', at + .25, .7)
        kt = a + .4 + len(rows) * step + .1
        if kt < b - .4:
            self.add(f'tl.fromTo("#{sid}x",{{opacity:0,scale:2.4,y:-60}},{{opacity:1,scale:1,y:0,duration:.26,ease:"power4.in"}},{t(kt)})')
            self.shake(cam, kt + .26, 22)
            self.s('impact', kt + .22, .9)

    def sc_discount(self, sid, a, b, idx):
        cam = self.scene(sid, a, b, f'''<div class="top" id="{sid}t">Deal <b class="grad">aap choose karo</b></div>
            <div class="slider"><div class="trk"><div class="fF" id="{sid}f"></div><div class="fY" id="{sid}y"></div><div class="kn" id="{sid}k"></div></div>
            <div class="lgd"><div class="lg" id="{sid}l1">{self.img("👥", "")}<span>Followers</span><b>Discount</b></div>
            <div class="lg" id="{sid}l2">{self.img("💜", "")}<span>You</span><b>Earning</b></div></div></div>''')
        self.add(f'rise("#{sid}t",{t(a + .05)})', f'tl.fromTo("#{sid}f",{{scaleX:0}},{{scaleX:1,duration:.7,ease:"power3.inOut"}},{t(a + .4)})',
                 f'tl.set("#{sid}y",{{scaleX:0}},{t(a)})', f'tl.fromTo("#{sid}k",{{opacity:0,x:760}},{{opacity:1,x:760,duration:.2}},{t(a + 1.0)})',
                 f'tl.to("#{sid}k",{{x:330,duration:1.1,ease:"power3.inOut"}},{t(a + 1.2)})', f'tl.to("#{sid}f",{{scaleX:.434,duration:1.1,ease:"power3.inOut"}},{t(a + 1.2)})',
                 f'tl.fromTo("#{sid}y",{{scaleX:0}},{{scaleX:1,duration:1.1,ease:"power3.inOut"}},{t(a + 1.2)})',
                 f'pop("#{sid}l1",{t(a + 1.5)})', f'pop("#{sid}l2",{t(a + 2.0)})')
        self.s('swish', a + 1.2, .6)
        self.s('pop', a + 1.5, .6)
        self.s('pop', a + 2.0, .6)

    def sc_free(self, sid, a, b, idx):
        conf = ''.join(f'<i class="cf" id="{sid}c{i}" style="background:{self.R.choice(["#ff5c93", "#a35cff", "#4f8bff", "#ffd24a", "#3fc7a0"])};width:{self.R.randint(14, 24)}px;height:{self.R.randint(22, 38)}px"></i>' for i in range(40))
        cam = self.scene(sid, a, b, f'''<div class="free" id="{sid}b"><span>FREE</span></div><div class="conf">{conf}</div>
            <div class="nos"><div class="no" id="{sid}n0">{self.img("✅", "")}No fee</div><div class="no" id="{sid}n1">{self.img("✅", "")}No stock</div></div>''')
        at = a + .3
        self.add(f'tl.fromTo("#{sid}b",{{opacity:0,scale:3.4,rotation:-40}},{{opacity:1,scale:1,rotation:-8,duration:.24,ease:"power4.in"}},{t(at)})')
        self.shake(cam, at + .24, 26)
        self.s('impact', at + .2, 1)
        self.s('chime', at + .25, .9)
        for i in range(40):
            ang = self.R.uniform(0, 6.283)
            v = self.R.uniform(420, 980)
            self.add(f'tl.fromTo("#{sid}c{i}",{{x:0,y:0,opacity:1,rotation:0}},{{x:{math.cos(ang) * v:.0f},y:{math.sin(ang) * v + 520:.0f},rotation:{self.R.randint(-720, 720)},opacity:0,duration:1.3,ease:"power1.out",immediateRender:false}},{t(at + .25)})')
        self.add(f'pop("#{sid}n0",{t(at + .7)})', f'pop("#{sid}n1",{t(at + 1.0)})')

    def phone(self, pid, k=9):
        g = ['#ffb3cf,#ff5c93', '#c9b0ff,#a35cff', '#a9c8ff,#4f8bff', '#bff1dd,#3fc7a0', '#ffe2a8,#ffb547', '#ffc6e0,#c06cff', '#d2e4ff,#6aa0ff', '#ffd1d1,#ff7a7a', '#e2d6ff,#8f6bff']
        tiles = ''.join(f'<div class="tile" id="{pid}t{i}" style="background:linear-gradient(135deg,{g[i]})"><div class="play">▶</div></div>' for i in range(k))
        return f'''<div class="phone"><div class="scr"><div class="ph-top">your.handle</div><div class="ph-prof"><div class="ava">{self.img("📸", "")}</div>
            <div class="stat"><b>128</b><i>posts</i></div><div class="stat"><b id="{pid}n">0</b><i>audience</i></div><div class="stat"><b>310</b><i>following</i></div></div>
            <div class="ph-name">Your Name <span>Creator</span></div><div class="ph-btn">Edit profile</div><div class="grid">{tiles}</div></div></div>'''

    def sc_content(self, sid, a, b, idx):
        cam = self.scene(sid, a, b, f'''<div class="chip3 left" id="{sid}a">{self.img("👥", "")}<span>Audience</span></div>
            <div class="chip3 right" id="{sid}b">{self.img("🎬", "")}<span>Content</span></div><div class="pwrap" id="{sid}p">{self.phone(sid + "ph")}</div>''')
        self.add(f'tl.fromTo("#{sid}p",{{y:500,rotationY:-28,rotationX:14,scale:.8}},{{y:0,rotationY:-10,rotationX:5,scale:.9,duration:.9,ease:"expo.out"}},{t(a + .05)})',
                 f'tl.to("#{sid}phn",{{innerText:2400,snap:"innerText",duration:1.2,ease:"power2.out"}},{t(a + .5)})',
                 f'pop("#{sid}a",{t(a + .5)})', f'pop("#{sid}b",{t(a + 1.0)})',
                 f'tl.to("#{sid}p",{{rotationY:0,rotationX:0,duration:.9,ease:"power2.inOut"}},{t(min(b - 1, a + 2))})')
        for i in range(9):
            self.add(f'tl.fromTo("#{sid}pht{i}",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.35,ease:"back.out(2)"}},{t(a + 1.0 + i * .05)})')
        self.s('pop', a + .5, .6)
        self.s('pop', a + 1.0, .6)

    def sc_followers(self, sid, a, b, idx):
        cam = self.scene(sid, a, b, f'''<div class="myth" id="{sid}m">{self.img("👥", "")}<span>Big followers?</span><div class="strike" id="{sid}s"></div></div>
            <div class="stamp" id="{sid}x">Zaroori nahi!</div><div class="card3 ok" id="{sid}o" style="left:180px;top:1100px">{self.img("🎨", "ci")}<span>Creativity ✓</span></div>''')
        self.add(f'tl.fromTo("#{sid}m",{{opacity:0,scale:1.6,y:160}},{{opacity:1,scale:1,y:0,duration:.35,ease:"back.out(1.6)"}},{t(a + .1)})',
                 f'tl.fromTo("#{sid}s",{{scaleX:0}},{{scaleX:1,duration:.35,ease:"power3.out"}},{t(a + .9)})',
                 f'tl.fromTo("#{sid}x",{{opacity:0,scale:3,rotation:-30}},{{opacity:1,scale:1,rotation:-8,duration:.2,ease:"power4.in"}},{t(a + 1.2)})',
                 f'pop("#{sid}o",{t(min(b - .6, a + 1.9))})')
        self.shake(cam, a + 1.4, 26)
        self.s('scratch', a + .9, .5)
        self.s('impact', a + 1.38, .9)
        self.s('chime', min(b - .6, a + 1.9), .6)

    def sc_invite(self, sid, a, b, idx):
        low = ' '.join(self.tab[i]['text'].lower() for i in idx)
        sub = 'Public Instagram account' if 'public' in low else 'Personally chosen by our team'
        self.scene(sid, a, b, f'''<div class="rays2" id="{sid}r"></div><div class="ticket" id="{sid}k"><div class="tkava">{self.img("🎟️", "")}</div>
            <div><div class="tk1">✦ Invite only</div><div class="tk2">{esc(sub)}</div></div></div>''')
        self.add(f'tl.fromTo("#{sid}k",{{opacity:0,y:160,rotationX:40}},{{opacity:1,y:0,rotationX:6,duration:1,ease:"expo.out"}},{t(a + .1)})',
                 f'tl.fromTo("#{sid}r",{{rotation:0}},{{rotation:30,duration:{b - a:.2f},ease:"none"}},{t(a)})')
        self.s('chime', a + .3, .6)

    def sc_cta(self, sid, a, b, idx, last=False):
        t0 = next((self.tab[i] for i in idx if self.tab[i].get('cta_steps') or self.tab[i].get('cta_head')), {})
        steps = [(x, i) for i, x in enumerate(t0.get('cta_steps') or ['Comment <b>STORE</b>', 'Team aapko <b>DM</b> karegi', 'Saari <b>details</b> milengi'])]
        head = t0.get('cta_head') or 'Comment <b class="grad">STORE</b>'
        sts = ''.join(f'<div class="step" id="{sid}s{i}"><em>{i + 1}</em><span>{s}</span></div>' for s, i in steps)
        self.scene(sid, a, b, f'''<div class="h9" id="{sid}h">{head} {self.img(t0.get('cta_emoji', "👇"), "inl")}</div>
            <div class="cbox" id="{sid}b"><div class="cava"></div><div class="cin"><span id="{sid}tx"></span><em>|</em></div><div class="post" id="{sid}p">Post</div><div class="ripple" id="{sid}rp"></div></div>
            <div class="steps">{sts}</div>''', bg='white')
        self.add(f'tl.fromTo("#{sid}b",{{opacity:0,y:60,scale:.9}},{{opacity:1,y:0,scale:1,duration:.45,ease:"back.out(1.5)"}},{t(a + .1)})',
                 f'tl.fromTo("#{sid}h",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.4,ease:"back.out(1.8)"}},{t(a + .5)})',
                 f'type("#{sid}tx","STORE",{t(a + .6)},.08)',
                 f'tl.fromTo("#{sid}p",{{scale:1,backgroundColor:"#c9cbe0"}},{{scale:1.12,backgroundColor:"#4f8bff",duration:.2,ease:"back.out(3)"}},{t(a + 1.05)})',
                 f'tl.fromTo("#{sid}rp",{{scale:0,opacity:.6}},{{scale:3,opacity:0,duration:.5,ease:"power2.out",immediateRender:false}},{t(a + 1.3)})')
        for i in range(5):
            self.s('tick', a + .6 + i * .08, .7)
        self.s('ding', a + 1.05, .5)
        gap = max(.5, min(1.0, (b - a - 1.8) / 3))
        for i in range(3):
            at = a + 1.5 + i * gap
            self.add(f'tl.fromTo("#{sid}s{i}",{{opacity:0,x:-120}},{{opacity:1,x:0,duration:.45,ease:"expo.out"}},{t(at)})')
            self.s('pop', at, .6)

    def sc_outro(self, sid, a, b, idx):
        lu = ''.join(f'<img id="{sid}u{i}" src="{self.P(c)}">' for i, c in enumerate(COLORS))
        self.scene(sid, a, b, f'''<div class="endk" id="{sid}k">Koolex <span>Creators</span></div><div class="lineup">{lu}</div>
            <div class="endc" id="{sid}c">Comment <b class="grad">STORE</b> {self.img("👇", "inl")}</div>''')
        self.add(f'rise("#{sid}k",{t(a + .1)})', f'rise("#{sid}c",{t(a + .6)})')
        for i in range(4):
            self.add(f'tl.fromTo("#{sid}u{i}",{{opacity:0,y:120}},{{opacity:1,y:0,duration:.8,ease:"expo.out"}},{t(a + .3 + i * .12)})')
        self.s('chime', a + .3, .7)

    # ---------------------------------------------------------- build
    def build(self):
        self.vids = []
        groups, lines = director.make_scenes(self.tab)
        starts = [0.0] + [self.tab[g['idx'][0]]['start'] for g in groups[1:]]
        ends = starts[1:] + [self.total]
        used = set()
        for k, g in enumerate(groups):
            a, b = starts[k], ends[k]
            beat = g['beat'].replace('_b', '')
            sid = f's{k}'
            fn = {'hook': self.sc_hook, 'imagine': self.sc_imagine, 'store': self.sc_store, 'earn': self.sc_earn, 'handle': self.sc_handle,
                  'discount': self.sc_discount, 'free': self.sc_free, 'content': self.sc_content, 'followers': self.sc_followers,
                  'invite': self.sc_invite, 'require': self.sc_invite, 'cta': self.sc_cta, 'outro': self.sc_outro}.get(beat)
            if g['beat'].endswith('_b') or (fn and beat in used and beat not in ('cta',)):
                fn = None
            if beat == 'hook' and k > 0:
                fn = None
            used.add(beat)
            if fn is None:
                self.chips_scene(sid, a, b, g['idx'], dark=(k % 3 == 1))
            else:
                fn(sid, a, b, g['idx'])
        # if the reel never had an ending scene, add the end card in the hold
        if groups[-1]['beat'] not in ('cta', 'outro') and self.total - self.dur > 1.5:
            pass
        self.captions()
        return self

    def captions(self):
        for i, row in enumerate(self.tab):
            words = row['text'].split()
            n = max(1, math.ceil(len(words) / 7))
            per = math.ceil(len(words) / n)
            a0, b0 = row['start'], row['end']
            for c in range(n):
                chunk = ' '.join(words[c * per:(c + 1) * per])
                if not chunk:
                    continue
                ca = a0 + (b0 - a0) * c / n
                cb = a0 + (b0 - a0) * (c + 1) / n if c < n - 1 else (self.tab[i + 1]['start'] if i + 1 < len(self.tab) else b0 + .4)
                cid = f'cp{i}_{c}'
                self.h.append(f'<div id="{cid}" class="clip cap" data-start="{ca:.3f}" data-duration="{max(.3, cb - ca):.3f}" data-track-index="9"><span id="{cid}i">{hi(chunk)}</span></div>')
                self.add(f'tl.fromTo("#{cid}i",{{opacity:0,y:18,scale:.96}},{{opacity:1,y:0,scale:1,duration:.18,ease:"power3.out"}},{t(ca)})')

    def html(self):
        css = open(os.path.join(HERE, 'premium.css')).read()
        return f'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="assets/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{self.total}" data-width="1080" data-height="1920">
{chr(10).join(self.h)}
<div class="grain"></div><div class="vig"></div></div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
function shake(sel, at, amp) {{ const k=[1,-.8,.6,-.45,.3,-.15,0]; k.forEach((v,i)=>tl.to(sel,{{x:v*amp,y:-v*amp*.6,duration:.035,ease:"none"}},at+i*.035)); }}
function type(sel, text, at, step) {{ for (let i=1;i<=text.length;i++) tl.set(sel,{{textContent:text.slice(0,i)}},at+(i-1)*step); }}
function rise(s,at){{tl.fromTo(s,{{opacity:0,y:40,filter:"blur(12px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.7,ease:"expo.out"}},at);}}
function pop(s,at){{tl.fromTo(s,{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.6,ease:"back.out(1.7)"}},at);}}
{chr(10).join(self.J)}
window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>'''


# ------------------------------------------------------------------ assets + render
def prepare(reel, pdir):
    from PIL import Image
    os.makedirs(pdir + '/assets/e', exist_ok=True)
    os.makedirs(pdir + '/assets/p', exist_ok=True)
    os.makedirs(pdir + '/assets/fonts', exist_ok=True)
    for f in glob.glob(os.path.join(ROOT, 'assets/fonts/poppins-latin-*-normal.woff2')):
        shutil.copy(f, pdir + '/assets/fonts/')
    shutil.copy(GSAP, pdir + '/assets/gsap.min.js')
    for k, f in reel.emojis.items():
        shutil.copy(f, pdir + '/assets/e/' + k)
    for c in COLORS:
        src = os.path.join(ROOT, 'assets/hd', c + '.png')
        if not os.path.exists(src):
            src = os.path.join(ROOT, 'assets/img', c + '.png')
        im = Image.open(src)
        w = 900
        im = im.resize((w, int(im.size[1] * w / im.size[0])), Image.LANCZOS)
        im.crop(im.getbbox()).save(f'{pdir}/assets/p/{c}.png')
    for c, secs in reel.vids:
        out = f'{pdir}/assets/p/orbit_{c}.webm'
        if not os.path.exists(out):
            subprocess.run([sys.executable, os.path.join(ROOT, 'premium', 'parallax.py'), c, f'{max(2.5, secs):.2f}', out], check=True,
                           env=dict(os.environ, KOOLEX_ASSETS=os.path.join(ROOT, 'assets')))
    json.dump({'id': 'reel', 'name': reel.name}, open(pdir + '/meta.json', 'w'))
    json.dump({'paths': {'blocks': 'compositions', 'components': 'compositions/components', 'assets': 'assets'}}, open(pdir + '/hyperframes.json', 'w'))
    open(pdir + '/index.html', 'w').write(reel.html())


def mix(reel, wav, out):
    os.environ['RDIR'] = os.path.dirname(wav)
    os.environ['BPM'] = str(reel.music[1])
    os.environ.setdefault('MUSV', '0.42')
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    src = open(os.path.join(HERE, 'render.py')).read()
    cut = src.find('\ndef main')
    g = {'__name__': 'premium_mix', '__file__': os.path.join(HERE, 'render.py')}
    exec(compile(src if cut < 0 else src[:cut], 'render.py', 'exec'), g)
    import audio
    m = audio.Mix(reel.total)
    m.music(reel.music[0], drop=None, bpm=reel.music[1])
    for at, k, gn in reel.sfx:
        if 0 <= at < reel.total:
            m.sfx(k, at, gn * (1.0 if reel.crazy else .8))
    m.render(out)


def make(tab, wav, work, name, seed, style='', out_mp4=None):
    reel = Reel(tab, seed, name, style).build()
    pdir = os.path.join(work, 'hf')
    shutil.rmtree(pdir, ignore_errors=True)
    os.makedirs(pdir)
    prepare(reel, pdir)
    json.dump(tab, open(os.path.join(work, 'timing_table.json'), 'w'), ensure_ascii=False)
    vw = os.path.join(work, 'voice.wav')
    if os.path.abspath(wav) != os.path.abspath(vw):
        shutil.copy(wav, vw)
    wav = vw
    mixwav = os.path.join(work, 'mix.wav')
    mix(reel, wav, mixwav)
    silent = os.path.join(work, 'video.mp4')
    r = subprocess.run(['npx', '--yes', f'hyperframes@{HFV}', 'render', '-o', silent, '--fps', '30'], cwd=pdir, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(silent):
        raise RuntimeError('premium render failed: ' + (r.stdout + r.stderr)[-1500:])
    out_mp4 = out_mp4 or os.path.join(work, name + '.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', mixwav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out_mp4], check=True)
    return out_mp4, reel


if __name__ == '__main__':      # local test: python premium.py timing.json voice.wav workdir name [seed] [style]
    tab = json.load(open(sys.argv[1]))
    out, reel = make(tab, sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 7, sys.argv[6] if len(sys.argv) > 6 else '')
    print(out, reel.music, len(reel.h), 'clips')
