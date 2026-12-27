"""Founder reel: Jatin speaks straight to the viewer ("Hi, main Jatin..."). Clean, big type, large real product photos.

spec = {"engine": "founder", "lines": [{say, cap}], "scenes": [{"type": ..., "lines": [i], ...}]}
types: hello{big, sub} product{big} inside{big, label} count{num, big} who{n, big, e:[3 emoji], c} ask{big}
       store{name, big} sale{big, notes:[..]} handle{big, rows:[[emoji, text]..]} you{big, e} cta{big, steps:[3]}
[word] in "big" = highlighted. Words appear as they are spoken.
"""
import json, os, re, shutil, subprocess
import premium
from premium import t, esc

HERE = os.path.dirname(os.path.abspath(__file__))
NAVY, CREAM = '#0e1b4d', '#fff6ea'
PAL = [dict(hi='#ff5c93', a='#ffd9e4', b='#dcd3ff', c='#cfe6ff', hero='pink'),
       dict(hi='#4f8bff', a='#cfe6ff', b='#ffe3c4', c='#d3f3e4', hero='blue'),
       dict(hi='#8a55ff', a='#e2d8ff', b='#ffd9e4', c='#d3f3e4', hero='purple'),
       dict(hi='#ff7a45', a='#ffe3c4', b='#cfe6ff', c='#ffd9e4', hero='grey')]


class Founder(premium.Reel):
    def __init__(self, tab, spec, seed, name):
        super().__init__(tab, seed, name)
        self.spec, self.pal = spec, PAL[seed % len(PAL)]
        self.music = tuple(spec.get('music', ('lofi', 84)))
        self.total = round(self.dur + 3.0, 3)

    def lineup(self, sid, a, y=1500, w=430):
        out = ''
        for j, c in enumerate(['pink', 'blue', 'purple', 'grey']):
            out += f'<img id="{sid}v{j}" class="pr" src="{self.P(c)}" style="left:{-60 + j * 262}px;top:{y + (j % 2) * 34}px;width:{w}px">'
            self.add(f'tl.fromTo("#{sid}v{j}",{{y:420}},{{y:0,duration:.55,ease:"back.out(1.3)"}},{t(a + .15 + j * .09)})')
        return out

    def shell(self, sid, a, b, bg, inner, enter):
        self.n += 1
        end = min(self.total, b + .5)
        self.h.append(f'<div id="{sid}" class="clip scene" data-start="{a:.3f}" data-duration="{end - a:.3f}" data-track-index="1" style="z-index:{10 * self.n}">'
                      f'<div class="bgf" style="background:{bg}"></div><div class="cam" id="{sid}c">{inner}</div></div>')
        if a > 0:
            if enter == 'wipe':
                self.add(f'tl.fromTo("#{sid}",{{clipPath:"inset(100% 0% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 0%)",duration:.42,ease:"expo.inOut"}},{t(a - .1)})'.replace(t(a - .1), t(a)))
            elif enter == 'side':
                self.add(f'tl.fromTo("#{sid}",{{x:1080}},{{x:0,duration:.42,ease:"expo.out"}},{t(a)})')
            elif enter == 'up':
                self.add(f'tl.fromTo("#{sid}",{{y:1920}},{{y:0,duration:.45,ease:"expo.out"}},{t(a)})')
            if enter != 'cut':
                self.s('whoosh', a, .4)
        self.add(f'tl.fromTo("#{sid}c",{{scale:1}},{{scale:1.035,duration:{max(.5, b - a):.2f},ease:"none"}},{t(a)})')

    def big(self, sid, text, y, size, a, b, color=NAVY, hi=None, mid=False, still=False, hic='#fff'):
        hi = hi or self.pal['hi']
        out, k = '<div class="ln">', 0
        toks = re.findall(r'\[[^\]]+\]|\n|[^\s\[]+', text)
        n = max(1, sum(x != '\n' for x in toks))
        step = min(.24, max(.06, (b - a) * .6 / n))
        for w in toks:
            if w == '\n':
                out += '</div><div class="ln">'
                continue
            mark = w.startswith('[')
            iid = f'{sid}b{int(y)}w{k}'
            at = a + .1 + k * step
            if mark:
                out += f'<span class="w" id="{iid}" style="color:{hic}"><i id="{iid}i" style="background:{hi}"></i><u>{esc(w[1:-1])}</u></span> '
            else:
                out += f'<span class="w" id="{iid}"><u>{esc(w)}</u></span> '
            if not still:
                self.add(f'tl.fromTo("#{iid}",{{opacity:0,y:46}},{{opacity:1,y:0,duration:.34,ease:"power3.out"}},{t(at)})')
                if mark:
                    self.add(f'tl.fromTo("#{iid}i",{{scaleX:0}},{{scaleX:1,duration:.32,ease:"power3.inOut"}},{t(at + .08)})')
                    self.s('pop', at + .1, .45)
            k += 1
        return f'<div class="big{" mid" if mid else ""}" style="top:{y}px;font-size:{size}px;color:{color}">{out}</div></div>'

    def prod(self, pid, c, x, y, w, a, b, enter=True, push=.06, rot=0):
        """large real photo with floor shadow and slow drift"""
        self.add(f'tl.fromTo("#{pid}p",{{scale:1,rotation:{rot}}},{{scale:{1 + push},rotation:{rot + 2},duration:{max(.6, b - a):.2f},ease:"sine.inOut"}},{t(a)})')
        if enter:
            self.add(f'tl.fromTo("#{pid}",{{opacity:0,y:240}},{{opacity:1,y:0,duration:.6,ease:"back.out(1.25)"}},{t(a + .05)})')
        return (f'<div id="{pid}" class="pr" style="left:{x - w / 2}px;top:{y}px;width:{w}px"><div class="shadow" style="left:12%;width:76%;bottom:-24px;height:70px"></div>'
                f'<img id="{pid}p" src="{self.P(c)}" style="width:{w}px;position:relative;transform-origin:50% 80%"></div>')

    # ------------------------------------------------ scenes
    def sc_hello(self, sid, s, a, b, p):
        still = a == 0
        inner = (self.big(sid, s['big'], 280, s.get('size', 148), a, b, '#fff', still=still)
                 + f'<div class="sig" id="{sid}g" style="top:{s.get("sig_y", 730)}px;color:{p["a"]}">{esc(s.get("sub", "founder, Koolex"))}</div>'
                 + self.prod(sid + 'p', p['hero'], 560, 880, 900, a, b, enter=False, push=.04))
        self.shell(sid, a, b, NAVY, inner, 'cut')
        self.add(f'tl.fromTo("#{sid}g",{{x:0}},{{x:26,duration:{b - a:.2f},ease:"sine.out"}},{t(a)})')

    def sc_product(self, sid, s, a, b, p):
        inner = self.big(sid, s['big'], 270, s.get('size', 128), a, b) + self.prod(sid + 'p', p['hero'], 530, 620, 900, a, b, push=.05)
        self.shell(sid, a, b, p['a'], inner, 'wipe')

    def sc_inside(self, sid, s, a, b, p):
        # same photo, camera pushes to the hot-water bottle on its right side
        d = max(1.2, b - a)
        inner = (f'<div id="{sid}z" class="pr" style="left:80px;top:620px;width:900px;transform-origin:88% 74%"><img src="{self.P(p["hero"])}" style="width:900px"></div>'
                 + self.big(sid, s['big'], 270, s.get('size', 112), a, b)
                 + f'<div class="pill" id="{sid}l" style="right:130px;top:830px;background:{NAVY};color:#fff">{esc(s.get("label", "Hot water bottle"))}</div>')
        self.shell(sid, a, b, p['a'], inner, 'cut')
        self.add(f'tl.fromTo("#{sid}z",{{scale:1,x:0}},{{scale:1.5,x:-190,duration:{min(1.3, d * .5):.2f},ease:"power3.inOut"}},{t(a + .15)})',
                 f'tl.fromTo("#{sid}l",{{opacity:0,scale:.5}},{{opacity:1,scale:1,duration:.35,ease:"back.out(2)"}},{t(a + min(1.3, d * .5) + .1)})')
        self.s('pop', a + min(1.3, d * .5) + .1, .6)

    def sc_count(self, sid, s, a, b, p):
        inner = (f'<div id="{sid}n" class="big mid" style="top:200px;font-size:900px;line-height:1;color:{p["hi"]}">{esc(s.get("num", 3))}</div>'
                 + self.big(sid, re.sub(r'^\s*\[?\d+\]?\s*', '', s['big']) or 'tarah ke log', 1130, s.get('size', 120), a, b, '#fff', mid=True) + self.lineup(sid, a))
        self.shell(sid, a, b, NAVY, inner, 'up')
        self.add(f'tl.fromTo("#{sid}n",{{scale:1.9,opacity:0}},{{scale:1,opacity:1,duration:.34,ease:"power4.in"}},{t(a + .12)})')
        self.shake(f'#{sid}c', a + .46, 16)
        self.s('thump', a + .44, .8)

    def phone(self, pid, x, y, rot, screen, a, scale=1):
        self.add(f'tl.fromTo("#{pid}",{{opacity:0,y:420,rotation:{rot + 12}}},{{opacity:1,y:0,rotation:{rot},duration:.6,ease:"back.out(1.2)"}},{t(a + .08)})')
        return f'<div class="phone" id="{pid}" style="left:{x}px;top:{y}px"><div class="scr"><div class="isl"></div>{screen}</div></div>'

    def sc_who(self, sid, s, a, b, p):
        i = int(s.get('n', 1))
        bg = [p['a'], p['b'], p['c']][(i - 1) % 3]
        dark = [p['hi'], '#0e1b4d', '#ff8a3d'][(i - 1) % 3]
        es = (s.get('e') or ['🎬'])[:3]
        pos = [(100, 90, 230), (30, 330, 180), (165, 470, 170)]
        pics = ''
        for j, e in enumerate(es):
            x, y, w = pos[j]
            pics += self.img(e, 'pr', f'left:{x}px;top:{y}px;width:{w}px').replace('<img ', f'<img id="{sid}e{j}" ', 1)
            at = a + .4 + j * .22
            self.add(f'tl.fromTo("#{sid}e{j}",{{opacity:0,scale:.3}},{{opacity:1,scale:1,duration:.4,ease:"back.out(2)"}},{t(at)})',
                     f'tl.to("#{sid}e{j}",{{y:-22,rotation:{6 if j % 2 else -6},duration:.75,ease:"sine.inOut",yoyo:true,repeat:{max(1, int((b - at) / .75))}}},{t(at + .4)})')
        icons = ''.join(f'<div class="ic" style="top:{420 + j * 70}px">{self.img(e, "")}</div>' for j, e in enumerate(['❤️', '💬', '✈️']))
        scr = (f'<div style="position:absolute;inset:0;background:{dark}"></div>{pics}{icons}<div class="user"><b></b>aapki reel</div>'
               f'<div class="bar" id="{sid}br"></div>')
        x = 500 if i % 2 else 110
        inner = (self.big(sid, s['big'], 250, s.get('size', 116), a, b)
                 + self.phone(sid + 'ph', x, 575, 5 if i % 2 else -5, scr, a)
                 + f'<div class="big" id="{sid}k" style="top:710px;left:{110 if i % 2 else 680}px;width:330px;font-size:420px;line-height:1;color:{NAVY}">{i}</div>'
                 + self.prod(sid + 'p', ['pink', 'blue', 'purple'][(i - 1) % 3], 540, 1490, 700, a, b))
        self.shell(sid, a, b, bg, inner, 'side')
        self.add(f'tl.fromTo("#{sid}br",{{scaleX:0}},{{scaleX:1,duration:{max(.6, b - a):.2f},ease:"none"}},{t(a)})',
                 f'tl.fromTo("#{sid}k",{{opacity:0,x:{-160 if i % 2 else 160}}},{{opacity:1,x:0,duration:.45,ease:"expo.out"}},{t(a + .1)})')

    def sc_ask(self, sid, s, a, b, p):
        inner = (self.big(sid, s['big'], 470, s.get('size', 190), a, b, '#fff', hi=NAVY, mid=True)
                 + self.prod(sid + 'p', p['hero'], 540, 1060, 760, a, b))
        self.shell(sid, a, b, p['hi'], inner, 'up')

    def sc_store(self, sid, s, a, b, p):
        nm = s.get('name', 'Aapka Naam')
        cells = ''
        for j, (c, l) in enumerate(zip(['pink', 'blue', 'purple', 'grey'], ['Pink', 'Blue', 'Lavender', 'Grey'])):
            cells += f'<div class="cellp" id="{sid}q{j}" style="left:{12 + (j % 2) * 206}px;top:{222 + (j // 2) * 250}px"><img src="{self.P(c)}"><span>{l}</span></div>'
            self.add(f'tl.fromTo("#{sid}q{j}",{{opacity:0,y:120}},{{opacity:1,y:0,duration:.4,ease:"back.out(1.5)"}},{t(a + .55 + j * .13)})')
        scr = f'<div class="st-h" style="background:{p["hi"]}"><small>Koolhug store</small><div><span id="{sid}nm"></span></div></div>{cells}'
        inner = self.big(sid, s['big'], 250, s.get('size', 112), a, b) + self.phone(sid + 'ph', 310, 570, -3, scr, a) + self.lineup(sid, a)
        self.shell(sid, a, b, CREAM, inner, 'wipe')
        full = nm + ' Store'
        self.add(f'type("#{sid}nm",{json.dumps(full)},{t(a + .5)},.055)', f'tl.to("#{sid}ph",{{scale:1.03,rotation:1,duration:{max(.8, b - a - .8):.2f},ease:"sine.inOut"}},{t(a + .75)})')
        for j in range(len(full)):
            self.s('tick', a + .5 + j * .055, .5)

    def sc_sale(self, sid, s, a, b, p):
        notes = s.get('notes') or ['Aapke store se nayi sale']
        out = ''
        for j in range(3):
            at = a + .35 + j * min(.55, (b - a) / 4.5)
            out += (f'<div class="nt" id="{sid}n{j}" style="top:{650 + j * 186}px"><img src="{self.P(["pink", "blue", "purple"][j])}"><div>{esc(notes[j % len(notes)])}'
                    f'<small>{["abhi", "2 min pehle", "8 min pehle"][j]} · example</small></div></div>')
            self.add(f'tl.fromTo("#{sid}n{j}",{{opacity:0,y:-150,scale:.9}},{{opacity:1,y:0,scale:1,duration:.42,ease:"back.out(1.6)"}},{t(at)})')
            self.s('ding', at + .05, .5)
        self.shell(sid, a, b, p['c'], self.big(sid, s['big'], 270, s.get('size', 128), a, b) + out + self.lineup(sid, a), 'side')

    def sc_handle(self, sid, s, a, b, p):
        rows = (s.get('rows') or [['💳', 'Payment'], ['📦', 'Shipping'], ['🎧', 'Support']])[:3]
        out, d = '', b - a
        for j, (e, tx) in enumerate(rows):
            at = a + .15 + j * min(.7, d * .22)
            out += (f'<div class="row" id="{sid}r{j}" style="top:{610 + j * 206}px">{self.img(e, "")}{esc(tx)}<em id="{sid}m{j}" style="background:{p["hi"]}">Koolex</em></div>')
            self.add(f'tl.fromTo("#{sid}r{j}",{{opacity:0,x:-300}},{{opacity:1,x:0,duration:.42,ease:"expo.out"}},{t(at)})',
                     f'tl.fromTo("#{sid}m{j}",{{scale:0}},{{scale:1,duration:.32,ease:"back.out(2.6)"}},{t(at + .3)})')
            self.s('tick', at + .3, .8)
        self.shell(sid, a, b, NAVY, self.big(sid, s['big'], 270, s.get('size', 124), a, b, '#fff') + out + self.prod(sid + 'p', p['hero'], 540, 1480, 760, a, b), 'up')

    def sc_you(self, sid, s, a, b, p):
        e = self.img(s.get('e', '🎬'), 'pr', 'left:220px;top:660px;width:640px').replace('<img ', f'<img id="{sid}e" ', 1)
        self.shell(sid, a, b, p['b'], self.big(sid, s['big'], 290, s.get('size', 144), a, b) + e + self.lineup(sid, a), 'side')
        self.add(f'tl.fromTo("#{sid}e",{{opacity:0,scale:.3,rotation:-30}},{{opacity:1,scale:1,rotation:-6,duration:.55,ease:"back.out(1.8)"}},{t(a + .2)})',
                 f'tl.to("#{sid}e",{{rotation:8,y:-26,duration:.8,ease:"sine.inOut",yoyo:true,repeat:{max(1, int((b - a) / .8))}}},{t(a + .75)})')

    def sc_cta(self, sid, s, a, b, p):
        steps = s.get('steps') or ['Comment STORE', 'Hum DM karenge', 'Aapka store ready']
        out = (f'<div class="cb" id="{sid}x" style="top:600px"><b></b><span id="{sid}t"></span><em id="{sid}o">Post</em></div>')
        for j, x in enumerate(steps[:3]):
            at = a + 1.5 + j * .5
            out += f'<div class="stp" id="{sid}s{j}" style="top:{830 + j * 124}px;color:#fff"><b style="background:{p["hi"]};color:#fff">{j + 1}</b>{esc(x)}</div>'
            self.add(f'tl.fromTo("#{sid}s{j}",{{opacity:0,x:-140}},{{opacity:1,x:0,duration:.42,ease:"expo.out"}},{t(at)})')
            self.s('pop', at, .5)
        self.shell(sid, a, b, NAVY, self.big(sid, s['big'], 270, s.get('size', 132), a, min(b, a + 1.6), '#fff') + out
                   + self.prod(sid + 'p', p['hero'], 540, 1480, 760, a, b), 'wipe')
        self.add(f'tl.fromTo("#{sid}x",{{opacity:0,y:120}},{{opacity:1,y:0,duration:.45,ease:"back.out(1.4)"}},{t(a + .25)})',
                 f'type("#{sid}t","STORE",{t(a + .7)},.1)',
                 f'tl.fromTo("#{sid}o",{{scale:1}},{{scale:1.16,duration:.18,yoyo:true,repeat:5,ease:"power2.out"}},{t(a + 1.25)})')
        for j in range(5):
            self.s('tick', a + .7 + j * .1, .7)
        self.s('ding', a + 1.3, .6)

    def build(self):
        self.vids = []
        sc = self.spec['scenes']
        st = [0.0] + [max(0, self.tab[s['lines'][0]]['start'] - .1) for s in sc[1:]]
        en = st[1:] + [self.total]
        for k, s in enumerate(sc):
            getattr(self, 'sc_' + s['type'])(f'f{k}', s, st[k], en[k], self.pal)
        self.captions()
        return self

    def html(self):
        css = open(os.path.join(HERE, 'founder.css')).read()
        h = super().html().replace(open(os.path.join(HERE, 'premium.css')).read(), css)
        fit = ('document.querySelectorAll(".big").forEach(e=>{const L=[...e.querySelectorAll(".ln")];if(!L.length)return;let f=parseFloat(e.style.fontSize);'
               'const mx=e.clientWidth;while(f>50&&L.some(l=>l.scrollWidth>mx)){f-=3;e.style.fontSize=f+"px"}});')
        h = h.replace('window.__timelines = window.__timelines || {};', fit + '\nwindow.__timelines = window.__timelines || {};')
        return h.replace('<div class="grain"></div><div class="vig"></div>', '')


def prepare(reel, pdir):
    premium.prepare(reel, pdir)
    shutil.copy(os.path.join(premium.ROOT, 'assets/fonts/caveat-latin-700-normal.woff2'), pdir + '/assets/fonts/')


def make(tab, wav, work, name, seed, spec):
    reel = Founder(tab, spec, seed, name).build()
    pdir = os.path.join(work, 'hf')
    shutil.rmtree(pdir, ignore_errors=True)
    os.makedirs(pdir)
    prepare(reel, pdir)
    mixwav, silent, out = (os.path.join(work, x) for x in ('mix.wav', 'video.mp4', name + '.mp4'))
    premium.mix(reel, wav, mixwav)
    r = subprocess.run(['npx', '--yes', f'hyperframes@{premium.HFV}', 'render', '-o', silent, '--fps', '30'], cwd=pdir, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(silent):
        raise RuntimeError('founder render failed: ' + (r.stdout + r.stderr)[-1500:])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', mixwav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '19', '-pix_fmt', 'yuv420p', '-af', 'volume=-1.5dB', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out], check=True)
    return out, reel
