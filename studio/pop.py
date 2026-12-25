"""Pop style: bold solid colours, black-outlined stickers, hard shadows, slapped labels (the B6 look).
Every reel describes its own scenes, so no two reels look the same.

spec['scenes'] = [{"lines": [0, 1], "bg": "yellow", "enter": "pop", "items": [ {k: ...}, ... ]}, ...]
item times ("at", "move_at", ...): -1 = visible at scene start, 1.2 = seconds after the scene's first line starts,
"p2" = when line 2 of this scene starts, "p2+0.3".
Text markup: *word* = hot pink, _word_ = purple.
"""
import os, re, json, math, shutil, subprocess, random
import premium
from premium import t, esc

HERE = os.path.dirname(os.path.abspath(__file__))


def mark(s):
    s = esc(s)
    s = re.sub(r'\*(.+?)\*', r'<span style="color:#ff2e63">\1</span>', s)
    s = re.sub(r'_(.+?)_', r'<span style="color:#7b3cff">\1</span>', s)
    return s.replace('\\n', '<br>')


class PopReel(premium.Reel):
    def __init__(self, tab, spec, seed, name):
        super().__init__(tab, seed, name, spec.get('style', ''))
        self.spec = spec
        self.music = tuple(spec.get('music', self.music))
        self.total = round(self.dur + float(spec.get('end_extra', 2.4)), 3)

    # ------------------------------------------------ timing
    def when(self, *args, **kw):
        """never schedule anything later than 0.6 s before its scene ends, so every element is seen"""
        v = self._when(*args, **kw)
        b = getattr(self, '_b', None)
        try:
            return min(v, b - .6) if b is not None and v < 90 else v
        except TypeError:
            return v

    def _when(self, v, lines, a):
        if v is None:
            return a + .1
        if isinstance(v, (int, float)):
            return a if v < 0 else self.tab[lines[0]]['start'] + v
        m = re.match(r'p(\d+)([+-][\d.]+)?$', str(v))
        if m:
            k = min(len(lines), int(m.group(1))) - 1
            return self.tab[lines[k]]['start'] + float(m.group(2) or 0)
        m = re.match(r'pe(\d+)([+-][\d.]+)?$', str(v))
        if m:
            k = min(len(lines), int(m.group(1))) - 1
            return self.tab[lines[k]]['end'] + float(m.group(2) or 0)
        return a + .1

    # ------------------------------------------------ scene shell
    def pscene(self, sid, a, b, inner, bg, enter):
        self._b = None
        self.n += 1
        self.h.append(f'<div id="{sid}" class="clip scene" data-start="{a:.3f}" data-duration="{min(self.total, b + .6) - a:.3f}" data-track-index="1" style="z-index:{10 * self.n}">'
                      f'<div class="pbg {bg}"></div>{self.wm(bg)}<div class="cam" id="{sid}c"><div class="fit">{inner}</div></div><div class="flash" id="{sid}f"></div></div>')
        if a > 0:
            if enter == 'slide':
                self.add(f'tl.fromTo("#{sid}",{{x:1080}},{{x:0,duration:.38,ease:"expo.out"}},{t(a)})')

            elif enter == 'up':
                self.add(f'tl.fromTo("#{sid}",{{y:1920}},{{y:0,duration:.4,ease:"expo.out"}},{t(a)})')
            elif enter in ('zoom', 'spin', 'drop'):   # zoom-fade over the previous scene (never shows black)
                self.add(f'tl.fromTo("#{sid}",{{scale:1.35,opacity:0}},{{scale:1,opacity:1,duration:.38,ease:"power3.out"}},{t(a)})')
            else:  # pop: punch-in with a white flash
                self.add(f'tl.fromTo("#{sid}c",{{scale:1.18}},{{scale:1,duration:.32,ease:"back.out(2)"}},{t(a)})',
                         f'tl.fromTo("#{sid}f",{{opacity:.85}},{{opacity:0,duration:.28,immediateRender:false}},{t(a)})')
            self.s('whoosh', a - .04, .5)
        self.add(f'tl.fromTo("#{sid}c",{{y:0}},{{y:-18,duration:{max(.5, b - a):.2f},ease:"sine.inOut"}},{t(a)})')
        return f'#{sid}c'

    def wm(self, bg):
        """decorative lower band (under the Instagram caption area): a big soft product photo, so no frame looks half empty"""
        self._wm = getattr(self, '_wm', -1) + 1
        c = ['pink', 'blue', 'purple', 'grey'][self._wm % 4]
        side = 'right:-140px' if self._wm % 2 else 'left:-140px'
        rot = 12 if self._wm % 2 else -12
        return (f'<img src="{self.P(c)}" style="position:absolute;{side};top:1440px;width:640px;opacity:.22;'
                f'transform:rotate({rot}deg);filter:saturate(.9)">')

    def slap(self, sel, at, rot=0, snd='pop'):
        self.add(f'tl.fromTo("{sel}",{{opacity:0,scale:2.1,rotation:{rot - 14}}},{{opacity:1,scale:1,rotation:{rot},duration:.32,ease:"back.out(2.2)"}},{t(at)})')
        if snd:
            self.s(snd, at + .05, .6)

    # ------------------------------------------------ items
    def item(self, sid, i, it, lines, a, b, cam):
        self._b = b
        k = it['k']
        iid = f'{sid}i{i}'
        at = self.when(it.get('at'), lines, a)
        y = it.get('y', 600)
        rot = it.get('rot', 0)
        if k == 'title':
            # highlight colours apply per word; '\\n' starts a new line (both used to break the HTML)
            raw = it['text'].replace('\\n', ' \n ')
            for m_ in re.findall(r'[*_](.+?)[*_]', raw):
                raw = raw.replace(m_, m_.replace(' ', '\u00a0'))
            words = [w for w in raw.split(' ') if w]
            spans, j = '', 0
            for w in words:
                if w == '\n':
                    spans += '<br>'
                    continue
                spans += f'<span class="w" id="{iid}w{j}" style="display:inline-block">{mark(w)}</span> '
                j += 1
            words = list(range(j))
            if a == 0 and it.get('at') == -1:      # cover frame: the hook title is already complete at t=0
                return (f'<div class="it ttl" style="top:{y}px;font-size:{it.get("size", 92)}px;padding:0 70px;color:{it.get("color", "#111")}">{spans}</div>', [], [])
            return (f'<div class="it ttl" style="top:{y}px;font-size:{it.get("size", 92)}px;padding:0 70px;color:{it.get("color", "#111")}">{spans}</div>',
                    [f'tl.fromTo("#{iid}w{j}",{{opacity:0,y:50,scale:.6}},{{opacity:1,y:0,scale:1,duration:.3,ease:"back.out(2)"}},{t(at + j * it.get("stagger", .07))})'
                     for j in range(len(words))], [('pop', at, .5)])
        if k == 'tag':
            html = (f'<div class="it" style="top:{y}px"><span class="tag" id="{iid}" style="font-size:{it.get("size", 70)}px;background:{it.get("bg", "#ff5c93")};'
                    f'color:{it.get("fg", "#fff")};transform:rotate({rot}deg)">{mark(it["text"])}</span></div>')
            self.slap(f'#{iid}', at, rot)
            return html, [], []
        if k == 'stk':
            html = (f'<div class="stk" id="{iid}" style="left:{it.get("x", 300)}px;top:{y}px;font-size:{it.get("size", 40)}px;background:{it.get("bg", "#fff")};'
                    f'color:{it.get("fg", "#111")};transform:rotate({rot}deg)">{mark(it["text"])}</div>')
            self.slap(f'#{iid}', at, rot)
            return html, [], []
        if k == 'emoji':
            sz = it.get('size', 160)
            x = it.get('x', 540) - sz / 2
            html = self.img(it['e'], 'face', f'left:{x}px;top:{y}px;width:{sz}px').replace('<img ', f'<img id="{iid}" ', 1)
            js = [f'tl.fromTo("#{iid}",{{opacity:0,scale:.2}},{{opacity:1,scale:1,duration:.4,ease:"back.out(2.4)"}},{t(at)})']
            if it.get('bob', True):
                js.append(f'tl.fromTo("#{iid}",{{y:0,rotation:-6}},{{y:-22,rotation:6,duration:.7,ease:"sine.inOut",yoyo:true,repeat:{max(1, int((b - at) / .7))}}},{t(at + .4)})')
            return html, js, [('pop', at, .5)]
        if k == 'board':
            h = it.get('h', 420)
            html = (f'<div class="board" id="{iid}" style="top:{y}px;height:{h}px;transform:rotate({rot}deg)"><div class="hd">{esc(it.get("handle", "@your.page"))}</div>'
                    f'<div class="bd">{it.get("html") or mark(it.get("text", ""))}</div></div>')
            return html, [f'tl.fromTo("#{iid}",{{opacity:0,y:300,rotation:{rot + 8}}},{{opacity:1,y:0,rotation:{rot},duration:.5,ease:"back.out(1.5)"}},{t(at)})'], [('swish', at, .5)]
        if k == 'prod':
            w = it.get('w', 460)
            html = f'<img class="prod" id="{iid}" src="{self.P(it.get("c", "pink"))}" style="left:{it.get("x", 540) - w / 2}px;top:{y}px;width:{w}px">'
            js = [f'tl.fromTo("#{iid}",{{opacity:0,y:-500,rotation:-10}},{{opacity:1,y:0,rotation:0,duration:.7,ease:"bounce.out"}},{t(at)})']
            if it.get('spin'):
                js.append(f'tl.to("#{iid}",{{rotationY:360,duration:1.2,ease:"power2.inOut"}},{t(at + .8)})')
            return html, js, [('pop', at + .45, .6)]
        if k == 'checks':
            rows = ''.join(f'<div class="row" id="{iid}r{j}"><span>{mark(r["text"])}</span><span class="ok">✓</span></div>' for j, r in enumerate(it['rows']))
            title = f'<div style="font-weight:900;font-size:52px;margin-bottom:10px">{mark(it["title"])}</div>' if it.get('title') else ''
            html = f'<div class="card" id="{iid}" style="top:{y}px;transform:rotate({rot}deg)">{title}{rows}</div>'
            js = [f'tl.fromTo("#{iid}",{{opacity:0,y:260}},{{opacity:1,y:0,duration:.45,ease:"back.out(1.6)"}},{t(at)})']
            snd = [('swish', at, .4)]
            for j, r in enumerate(it['rows']):
                rt = self.when(r.get('at'), lines, a) if r.get('at') is not None else at + .5 + j * .45
                js.append(f'tl.fromTo("#{iid}r{j}",{{opacity:0,x:-80}},{{opacity:1,x:0,duration:.3,ease:"back.out(2)"}},{t(rt)})')
                js.append(f'tl.fromTo("#{iid}r{j} .ok",{{scale:0}},{{scale:1,duration:.3,ease:"back.out(3)"}},{t(rt + .15)})')
                snd.append(('tick', rt + .15, .7))
            return html, js, snd
        if k == 'slider':
            mv = self.when(it.get('move_at', 'p1+0.8'), lines, a)
            html = (f'<div class="card" id="{iid}" style="top:{y}px"><div class="lbls"><span>{mark(it.get("left", "🎁 Discount"))}</span>'
                    f'<span>{mark(it.get("right", "💰 Earning"))}</span></div><div class="sl"><div class="kn" id="{iid}k"></div></div>'
                    f'<div style="text-align:center;font-weight:800;font-size:36px">{mark(it.get("note", "Balance = _aapka call_ ✓"))}</div></div>')
            js = [f'tl.fromTo("#{iid}",{{opacity:0,scale:.6}},{{opacity:1,scale:1,duration:.4,ease:"back.out(1.8)"}},{t(at)})',
                  f'tl.fromTo("#{iid}k",{{left:"8%"}},{{left:"78%",duration:.9,ease:"power2.inOut"}},{t(mv)})',
                  f'tl.to("#{iid}k",{{left:"46%",duration:.8,ease:"back.out(1.6)"}},{t(mv + 1.0)})']
            return html, js, [('swish', mv, .5), ('pop', mv + 1.0, .5)]
        if k == 'stamp':
            w = it.get('w', 380)
            html = (f'<div class="stamp" id="{iid}" style="left:{it.get("x", 700) - w / 2}px;top:{y}px;width:{w}px;height:{w}px;font-size:{int(w * .16)}px;'
                    f'background:{it.get("bg", "#ff2e63")};transform:rotate({rot}deg)">{mark(it["text"])}</div>')
            self.add(f'tl.fromTo("#{iid}",{{opacity:0,scale:3,rotation:{rot - 30}}},{{opacity:1,scale:1,rotation:{rot},duration:.22,ease:"power4.in"}},{t(at)})')
            self.shake(cam, at + .22, 24)
            return html, [], [('thump', at + .2, .8)]
        if k == 'comment':
            word = it.get('word', 'STORE')
            html = (f'<div class="cbox" id="{iid}" style="top:{y}px"><div class="av"></div><div class="tx"><span id="{iid}t"></span><em>|</em></div>'
                    f'<div class="po" id="{iid}p">Post</div></div>')
            js = [f'tl.fromTo("#{iid}",{{opacity:0,y:80,scale:.9}},{{opacity:1,y:0,scale:1,duration:.4,ease:"back.out(1.6)"}},{t(at)})',
                  f'type("#{iid}t","{word}",{t(at + .45)},.09)',
                  f'tl.fromTo("#{iid}p",{{scale:1}},{{scale:1.18,duration:.15,yoyo:true,repeat:3,ease:"power2.out"}},{t(at + .5 + len(word) * .09)})']
            snd = [('tick', at + .45 + c * .09, .7) for c in range(len(word))] + [('ding', at + .55 + len(word) * .09, .6)]
            return html, js, snd
        if k == 'steps':
            gap = it.get('gap', 140)
            out, js, snd = '', [], []
            for j, s in enumerate(it['list']):
                st = self.when(it['ats'][j], lines, a) if it.get('ats') else at + .6 + j * .8
                out += f'<div class="step" id="{iid}s{j}" style="top:{y + j * gap}px"><b>{j + 1}</b><span>{mark(s)}</span></div>'
                js.append(f'tl.fromTo("#{iid}s{j}",{{opacity:0,x:-200,rotation:-4}},{{opacity:1,x:0,rotation:0,duration:.4,ease:"back.out(1.8)"}},{t(st)})')
                snd.append(('pop', st, .6))
            return out, js, snd
        if k == 'profile':
            st = it.get('stats', ['248', '3.2K', '410'])
            html = (f'<div class="prof" id="{iid}" style="top:{y}px;transform:rotate({rot}deg)"><div class="top"><div class="av">{it.get("avatar", "🙋‍♀️")}</div>'
                    f'<div class="st"><div>{st[0]}<small>posts</small></div><div>{st[1]}<small>followers</small></div><div>{st[2]}<small>following</small></div></div></div>'
                    f'<div class="bio"><b>{esc(it.get("name", "Riya"))}</b><br>{mark(it.get("bio", "Lifestyle · cozy reels ✨"))}</div>'
                    f'<div class="btns"><div style="background:#4f8bff;color:#fff">Follow</div><div>Message</div></div></div>')
            return html, [f'tl.fromTo("#{iid}",{{opacity:0,y:300,rotation:6}},{{opacity:1,y:0,rotation:{rot},duration:.5,ease:"back.out(1.5)"}},{t(at)})'], [('swish', at, .5)]
        if k == 'notif':
            html = (f'<div class="notif" id="{iid}" style="top:{y}px"><div class="ic">{it.get("e", "🛍️")}</div><div class="nt">{mark(it["text"])}'
                    f'<small>{mark(it.get("sub", "now"))}</small></div></div>')
            return html, [f'tl.fromTo("#{iid}",{{opacity:0,y:-160,scale:.9}},{{opacity:1,y:0,scale:1,duration:.4,ease:"back.out(1.8)"}},{t(at)})'], [('ding', at + .1, .55)]
        if k == 'counter':
            html = (f'<div class="it ttl" style="top:{y}px;font-size:{it.get("size", 170)}px;color:{it.get("color", "#111")}">'
                    f'{esc(it.get("prefix", ""))}<span id="{iid}">{it.get("from", 0)}</span>{esc(it.get("suffix", ""))}</div>')
            return html, [f'tl.fromTo("#{iid}",{{innerText:{it.get("from", 0)}}},{{innerText:{it["to"]},snap:"innerText",duration:{it.get("dur", 1.4)},ease:"power2.out"}},{t(at)})'], [('rise', at, .5)]
        if k == 'confetti':
            R = random.Random(i * 7 + len(sid))
            cols = ['#ff2e63', '#ffd43b', '#4f8bff', '#2ecc71', '#a35cff', '#111']
            out, js = '', []
            for j in range(46):
                c = R.choice(cols)
                out += f'<div id="{iid}c{j}" style="position:absolute;left:530px;top:{it.get("y", 800)}px;width:22px;height:{R.choice([12, 22, 30])}px;background:{c};border:3px solid #111;opacity:0"></div>'
                js.append(f'tl.fromTo("#{iid}c{j}",{{opacity:1,x:0,y:0,rotation:0}},{{x:{R.uniform(-520, 520):.0f},y:{R.uniform(-650, 450):.0f},rotation:{R.uniform(-540, 540):.0f},'
                          f'opacity:0,duration:{R.uniform(1.1, 1.8):.2f},ease:"power3.out",immediateRender:false}},{t(at)})')
            return out, js, [('chime', at, .6)]
        if k == 'quiz':
            gap = it.get('gap', 150)
            q = f'<div class="qbox" id="{iid}q" style="top:{y}px">{mark(it["q"])}</div>'
            oy = y + it.get('qh', 260)
            js = [f'tl.fromTo("#{iid}q",{{opacity:0,scaleX:.2}},{{opacity:1,scaleX:1,duration:.4,ease:"expo.out"}},{t(at)})']
            snd = [('rise', at, .5)]
            opts = ''
            for j, o in enumerate(it['opts']):
                oa = self.when(it['opt_ats'][j], lines, a) if it.get('opt_ats') else at + .6 + j * .5
                opts += f'<div class="qopt" id="{iid}o{j}" style="top:{oy + j * gap}px"><b>{"ABCD"[j]}:</b><span>{mark(o)}</span><span class="mk" id="{iid}m{j}"></span></div>'
                js.append(f'tl.fromTo("#{iid}o{j}",{{opacity:0,x:{300 if j % 2 else -300}}},{{opacity:1,x:0,duration:.4,ease:"back.out(1.6)"}},{t(oa)})')
                snd.append(('pop', oa, .5))
            if it.get('answer') is not None:
                ra = self.when(it.get('reveal_at', 'p2'), lines, a)
                c = it['answer']
                for j in range(len(it['opts'])):
                    if j == c:
                        js += [f'tl.set("#{iid}o{j}",{{background:"#2ecc71",borderColor:"#ffffff"}},{t(ra)})',
                               f'tl.fromTo("#{iid}o{j}",{{scale:1}},{{scale:1.07,duration:.18,yoyo:true,repeat:1,ease:"power2.out",immediateRender:false}},{t(ra)})',
                               f'tl.set("#{iid}m{j}",{{textContent:"✅",opacity:1}},{t(ra)})']
                    else:
                        js += [f'tl.set("#{iid}o{j}",{{background:"#ff2e63"}},{t(ra - .7)})', f'tl.set("#{iid}o{j}",{{background:"#1c1550"}},{t(ra - .5)})',
                               f'tl.set("#{iid}o{j}",{{background:"#ff2e63"}},{t(ra - .3)})',
                               f'tl.set("#{iid}m{j}",{{textContent:"❌",opacity:1}},{t(ra - .1)})',
                               f'tl.to("#{iid}o{j}",{{opacity:.45,duration:.3}},{t(ra)})']
                snd += [('scratch', ra - .7, .45), ('chime', ra, .7)]
            return q + opts, js, snd
        if k == 'chat':
            msgs = it['msgs']
            body, js, snd = '', [], []
            for j, m in enumerate(msgs):
                ma = self.when(m.get('at'), lines, a) if m.get('at') is not None else at + .5 + j * .9
                cls = 'r' if m.get('me') else 'l'
                body += f'<div class="bub {cls}" id="{iid}b{j}">{mark(m["t"])}</div>'
                js.append(f'tl.fromTo("#{iid}b{j}",{{opacity:0,y:30,scale:.8}},{{opacity:1,y:0,scale:1,duration:.3,ease:"back.out(2)"}},{t(ma)})')
                snd.append(('pop', ma, .5))
            if it.get('seen_at') is not None:
                sa = self.when(it['seen_at'], lines, a)
                body += f'<div class="seen" id="{iid}sn">Seen ✓✓</div>'
                js.append(f'tl.fromTo("#{iid}sn",{{opacity:0}},{{opacity:1,duration:.2}},{t(sa)})')
                snd.append(('tick', sa, .6))
            html = (f'<div class="chat" id="{iid}" style="top:{y}px"><div class="ch"><div class="av">{it.get("avatar", "🏢")}</div><div><b>{esc(it.get("name", "brand.official"))}</b>'
                    f'<small>{esc(it.get("sub", "Active now"))}</small></div></div><div class="cb">{body}</div></div>')
            js.insert(0, f'tl.fromTo("#{iid}",{{opacity:0,y:300}},{{opacity:1,y:0,duration:.45,ease:"back.out(1.5)"}},{t(at)})')
            return html, js, snd
        if k == 'compare':
            L, Rr = it['left'], it['right']
            def col(c, side, color, bg):
                rows = ''.join(f'<div class="ci" id="{iid}{side}{j}">{mark(x)}</div>' for j, x in enumerate(c['rows']))
                return f'<div class="col" id="{iid}{side}"><h3 style="background:{bg};color:{color}">{mark(c["title"])}</h3>{rows}</div>'
            html = f'<div class="cmp" style="top:{y}px">{col(L, "l", "#fff", "#e63946")}{col(Rr, "r", "#111", "#2ecc71")}</div>'
            ra = self.when(it.get('right_at', 'p2'), lines, a)
            js = [f'tl.fromTo("#{iid}l",{{opacity:0,x:-400}},{{opacity:1,x:0,duration:.45,ease:"back.out(1.5)"}},{t(at)})',
                  f'tl.fromTo("#{iid}r",{{opacity:0,x:400}},{{opacity:1,x:0,duration:.45,ease:"back.out(1.5)"}},{t(ra)})']
            snd = [('swish', at, .5), ('swish', ra, .5)]
            for j in range(len(L['rows'])):
                js.append(f'tl.fromTo("#{iid}l{j}",{{opacity:0}},{{opacity:1,duration:.25}},{t(at + .4 + j * .35)})')
            for j in range(len(Rr['rows'])):
                js.append(f'tl.fromTo("#{iid}r{j}",{{opacity:0,x:40}},{{opacity:1,x:0,duration:.25}},{t(ra + .4 + j * .4)})')
                snd.append(('tick', ra + .4 + j * .4, .6))
            if it.get('dim_left_at') is not None:
                js.append(f'tl.to("#{iid}l",{{opacity:.4,scale:.94,duration:.3}},{t(self.when(it["dim_left_at"], lines, a))})')
            return html, js, snd
        if k == 'strike':
            sa = self.when(it.get('strike_at', 'p1+1.2'), lines, a)
            html = f'<div class="strk" style="top:{y}px"><span id="{iid}">{mark(it["text"])}<i id="{iid}x"></i></span></div>'
            js = [f'tl.fromTo("#{iid}",{{opacity:0,scale:1.6,rotation:-6}},{{opacity:1,scale:1,rotation:{rot},duration:.3,ease:"back.out(2)"}},{t(at)})',
                  f'tl.fromTo("#{iid}x",{{width:"0%"}},{{width:"106%",duration:.28,ease:"power3.out",immediateRender:true}},{t(sa)})']
            if it.get('fall_at') is not None:
                js.append(f'tl.to("#{iid}",{{y:900,rotation:25,opacity:0,duration:.6,ease:"power2.in"}},{t(self.when(it["fall_at"], lines, a))})')
            return html, js, [('pop', at, .5), ('scratch', sa, .45)]
        if k == 'ticker':
            txt = (' ' + esc(it['text']) + ' •') * 6
            html = f'<div class="tick" style="top:{y}px;background:{it.get("bg", "#ffd43b")};transform:rotate({rot}deg)"><div id="{iid}">{txt}</div></div>'
            return html, [f'tl.fromTo("#{iid}",{{x:0}},{{x:-1400,duration:{max(1, b - a):.2f},ease:"none"}},{t(a)})'], []
        if k == 'scratch':
            sa = self.when(it.get('scratch_at', 'p1+1'), lines, a)
            html = (f'<div class="card" id="{iid}" style="top:{y}px;height:{it.get("h", 520)}px;display:flex;align-items:center;justify-content:center;text-align:center;'
                    f'font-weight:900;font-size:{it.get("size", 76)}px;line-height:1.1;background:{it.get("bg", "#fff")};transform:rotate({rot}deg)">'
                    f'<div>{mark(it["prize"])}</div><div id="{iid}c" style="position:absolute;inset:0;border-radius:22px;background:repeating-linear-gradient(45deg,#b9b9c9 0 22px,#a6a6b8 22px 44px);'
                    f'display:flex;align-items:center;justify-content:center;font-size:56px;color:#555">{esc(it.get("cover", "SCRATCH HERE 🪙"))}</div></div>')
            js = [f'tl.fromTo("#{iid}",{{opacity:0,scale:.5,rotation:{rot - 10}}},{{opacity:1,scale:1,rotation:{rot},duration:.45,ease:"back.out(1.8)"}},{t(at)})',
                  f'tl.fromTo("#{iid}c",{{clipPath:"inset(0% 0% 0% 0%)"}},{{clipPath:"inset(0% 0% 0% 100%)",duration:.9,ease:"power2.inOut"}},{t(sa)})']
            return html, js, [('swish', sa, .7), ('chime', sa + .8, .7)]
        if k == 'poll':
            va = self.when(it.get('vote_at', 'p1+1.2'), lines, a)
            opts = ''.join(f'<div class="popt"><div class="fill" id="{iid}f{j}"></div><span>{mark(o)}</span><b id="{iid}p{j}">0%</b></div>'
                           for j, o in enumerate(it['opts']))
            html = f'<div class="poll" id="{iid}" style="top:{y}px;transform:rotate({rot}deg)"><h4>{mark(it["q"])}</h4>{opts}</div>'
            js = [f'tl.fromTo("#{iid}",{{opacity:0,scale:.4,rotation:{rot - 12}}},{{opacity:1,scale:1,rotation:{rot},duration:.4,ease:"back.out(2)"}},{t(at)})']
            for j, pc in enumerate(it['pcts']):
                js += [f'tl.fromTo("#{iid}f{j}",{{width:"0%"}},{{width:"{pc}%",duration:1.0,ease:"power2.out"}},{t(va)})',
                       f'tl.fromTo("#{iid}p{j}",{{innerText:0}},{{innerText:{pc},snap:"innerText",duration:1.0,ease:"power2.out"}},{t(va)})']
                js.append(f'tl.set("#{iid}p{j}",{{textContent:"{pc}%"}},{t(va + 1.01)})')
            return html, js, [('pop', at, .5), ('rise', va, .5), ('ding', va + 1.0, .5)]
        if k == 'letterbox':
            return (f'<div class="lbox" style="top:0"></div><div class="lbox" style="top:1770px"></div>', [], [])
        raise ValueError('unknown pop item: ' + k)

    # ------------------------------------------------ build
    def build(self):
        self.vids = []
        sc = self.spec['scenes']
        starts = [0.0] + [max(0, self.tab[s['lines'][0]]['start'] - .12) for s in sc[1:]]
        ends = starts[1:] + [self.total]
        for k, s in enumerate(sc):
            a, b = starts[k], ends[k]
            sid = f'p{k}'
            enter = s.get('enter', ['pop', 'slide', 'zoom', 'up', 'pop', 'slide'][k % 6])
            parts, js_all, sfx = [], [], []
            for i, it in enumerate(s['items']):
                html, js, snd = self.item(sid, i, it, s['lines'], a, b, f'#{sid}c')
                parts.append(html)
                js_all += js
                sfx += snd
            self.pscene(sid, a, b, ''.join(parts), s.get('bg', 'yellow'), enter)
            self.add(*js_all)
            for kind, at, g in sfx:
                self.s(kind, at, g)
        self.captions()
        return self

    def html(self):
        css = open(os.path.join(HERE, 'pop.css')).read()
        return super().html().replace(open(os.path.join(HERE, 'premium.css')).read(), css).replace('<div class="vig"></div>', '')


def make(tab, wav, work, name, seed, spec):
    reel = PopReel(tab, spec, seed, name).build()
    pdir = os.path.join(work, 'hf')
    shutil.rmtree(pdir, ignore_errors=True)
    os.makedirs(pdir)
    premium.prepare(reel, pdir)
    mixwav = os.path.join(work, 'mix.wav')
    premium.mix(reel, wav, mixwav)
    silent = os.path.join(work, 'video.mp4')
    r = subprocess.run(['npx', '--yes', f'hyperframes@{premium.HFV}', 'render', '-o', silent, '--fps', '30'], cwd=pdir, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(silent):
        raise RuntimeError('pop render failed: ' + (r.stdout + r.stderr)[-1500:])
    out = os.path.join(work, name + '.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', mixwav, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out], check=True)
    return out, reel
