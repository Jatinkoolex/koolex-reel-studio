#!/usr/bin/env python3
"""Koolex reel maker: spec.json -> 1080x1920 MP4 with voiceover, music and sound effects.

  python make_reel.py spec.json --out OUTDIR --preview     # fast: contact sheet + safe-zone check, no video
  python make_reel.py spec.json --out OUTDIR               # full render
Options: --no-voice (skip TTS, captions on), --scenes 3,4 (re-render only those scenes, then re-join)
"""
import os, sys, json, re, glob, shutil, hashlib, subprocess, argparse, threading, time, functools, http.server, socketserver

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
FPS = 30


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=isinstance(cmd, str), **kw)


def pip(*pk):
    sh([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', *pk], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ---------------------------------------------------------------- environment
def get_ffmpeg():
    f = shutil.which('ffmpeg')
    if f: return f
    try:
        import imageio_ffmpeg
    except Exception:
        pip('imageio-ffmpeg'); import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def get_browser():
    """Returns a chromium executable path (or None to let Playwright use its own)."""
    try:
        import playwright  # noqa
    except Exception:
        pip('playwright')
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        try:
            ex = p.chromium.executable_path
            if ex and os.path.exists(ex): return ex
        except Exception:
            pass
    for c in ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', shutil.which('chromium') or '', shutil.which('google-chrome') or '']:
        if c and os.path.exists(c): return c
    for c in glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium*/chrome-linux*/chrome')) + glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium_headless_shell*/chrome-*/headless_shell')):
        return c
    print('installing browser (playwright) ...', flush=True)
    sh([sys.executable, '-m', 'playwright', 'install', 'chromium'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sh([sys.executable, '-m', 'playwright', 'install-deps', 'chromium'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for c in glob.glob(os.path.expanduser('~/.cache/ms-playwright/chromium*/chrome-linux*/chrome')):
        return c
    print('installing browser (npm @sparticuz/chromium) ...', flush=True)
    d = os.path.expanduser('~/.cache/koolex/npm'); os.makedirs(d, exist_ok=True)
    sh(f'cd {d} && npm init -y >/dev/null 2>&1; npm install --silent @sparticuz/chromium >/dev/null 2>&1')
    r = sh(f"cd {d} && node -e \"const c=require('@sparticuz/chromium');(c.default||c).executablePath().then(p=>console.log(p))\"", capture_output=True, text=True)
    p = (r.stdout or '').strip().splitlines()[-1:] or ['']
    if p[0] and os.path.exists(p[0]): return p[0]
    raise SystemExit('No browser available. Run: python -m playwright install chromium')


def emoji_css():
    """Color emoji font: system font if present, else npm @fontsource/noto-color-emoji."""
    try:
        out = sh(['fc-list'], capture_output=True, text=True).stdout
        if 'Color Emoji' in out or 'NotoColorEmoji' in out: return ''
    except Exception:
        pass
    d = os.path.expanduser('~/.cache/koolex/npm'); os.makedirs(d, exist_ok=True)
    pk = os.path.join(d, 'node_modules/@fontsource/noto-color-emoji')
    if not os.path.exists(pk):
        sh(f'cd {d} && npm init -y >/dev/null 2>&1; npm install --silent @fontsource/noto-color-emoji >/dev/null 2>&1')
    css = os.path.join(pk, 'index.css')
    if os.path.exists(css):
        return open(css).read().replace('./files/', '/npmemoji/files/').replace("'Noto Color Emoji'", 'EMOJI')
    print('warning: no color emoji font; emojis may show as boxes')
    return ''


# ---------------------------------------------------------------- timing
def parse_at(v, ph, vo_end):
    if v is None or isinstance(v, (int, float)): return v
    s = str(v).replace(' ', '')
    m = re.match(r'^(pe|p|end|start)(\d*)([+-][\d.]+)?$', s)
    if not m:
        try: return float(s)
        except Exception: raise SystemExit(f'bad time "{v}" (use a number, p2, p2+0.3, pe1, end, end-0.5)')
    kind, n, off = m.group(1), m.group(2), float(m.group(3) or 0)
    if kind == 'end': base = vo_end
    elif kind == 'start': base = 0
    else:
        i = int(n or 1) - 1
        if i >= len(ph): raise SystemExit(f'"{v}": scene has only {len(ph)} voice phrases')
        base = ph[i]['start'] if kind == 'p' else ph[i]['end']
    return round(base + off, 3)


TIME_KEYS = re.compile(r'^(at|.*_at|show|step_ats|typing)$')


def resolve(o, ph, vo_end, key=''):
    if isinstance(o, dict): return {k: resolve(v, ph, vo_end, k) for k, v in o.items()}
    if isinstance(o, list):
        if TIME_KEYS.match(key): return [parse_at(x, ph, vo_end) for x in o]
        return [resolve(x, ph, vo_end, key if key in ('step_ats',) else '') for x in o]
    if TIME_KEYS.match(key): return parse_at(o, ph, vo_end)
    return o


def build_timing(spec, out, voice_on):
    import tts
    vdir = os.path.join(out, 'vo'); os.makedirs(vdir, exist_ok=True)
    t = 0.0; scenes = []; any_voice = False
    for i, s in enumerate(spec['scenes']):
        lead = s.get('lead', 0.1 if i == 0 else 0.15)
        phrases = []; pt = 0.0
        for j, p in enumerate(s.get('vo', [])):
            if isinstance(p, str): p = {'t': p}
            voice = p.get('voice', spec.get('voice', 'af_heart')); speed = p.get('speed', spec.get('speed', 1.05))
            key = hashlib.md5(f"{p['t']}|{voice}|{speed}".encode()).hexdigest()[:12]
            wav = os.path.join(vdir, key + '.wav'); dur = None
            if voice_on:
                if os.path.exists(wav):
                    import soundfile as sf
                    info = sf.info(wav); dur = info.frames / info.samplerate
                else:
                    dur = tts.say(p['t'], wav, voice, speed)
            if dur is None:
                dur = max(.8, len(p['t'].split()) / 2.9 + .15); wav = None
            else:
                any_voice = True
            phrases.append({'t': p['t'], 'start': round(pt, 3), 'end': round(pt + dur, 3), 'wav': wav, 'fx': p.get('fx')})
            pt += dur + p.get('pause', 0.25)
        vo_end = phrases[-1]['end'] if phrases else 0
        last = i == len(spec['scenes']) - 1
        hold = s.get('hold', 3.0 if last else 0.45)
        dur = round(max(lead + vo_end + hold, s.get('min_dur', 0)), 3)
        sc = dict(s); sc.update({'start': round(t, 3), 'lead': lead, 'dur': dur, 'vo0': round(t + lead, 3), 'phrases': phrases})
        sc['items'] = resolve(s.get('items', []), phrases, vo_end)
        scenes.append(sc); t += dur
    return scenes, round(t, 3), any_voice


# ---------------------------------------------------------------- html
def build_html(spec, scenes, out, captions):
    b = os.path.join(out, 'build'); os.makedirs(b, exist_ok=True)
    import copy
    pub = {'captions': captions, 'scenes': [{k: copy.deepcopy(v) for k, v in s.items() if k != 'vo'} for s in scenes]}
    for s in pub['scenes']:
        for p in s['phrases']: p.pop('wav', None)
    css = open(os.path.join(HERE, 'style.css')).read().replace('FONTS/', '/fonts/')
    js = open(os.path.join(HERE, 'runtime.js')).read().replace('__SPEC__', json.dumps(pub)).replace("'IMGS/", "'/imgs/")
    html = f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{emoji_css()}\n{css}</style></head><body><div id="stage"><canvas id="fx" width="1080" height="1920"></canvas><div id="flash"></div><div id="subs"></div></div><script>{js}</script></body></html>'
    open(os.path.join(b, 'index.html'), 'w').write(html)
    return b


class Server:
    def __init__(self, build):
        roots = {'/fonts/': os.path.join(SKILL, 'assets/fonts'), '/imgs/': os.path.join(SKILL, 'assets/img'),
                 '/npmemoji/': os.path.expanduser('~/.cache/koolex/npm/node_modules/@fontsource/noto-color-emoji'), '/': build}
        class H(http.server.SimpleHTTPRequestHandler):
            def translate_path(self, path):
                path = path.split('?')[0]
                for pre, d in roots.items():
                    if path.startswith(pre): return os.path.join(d, path[len(pre):])
            def log_message(self, *a): pass
        socketserver.TCPServer.allow_reuse_address = True
        self.httpd = socketserver.TCPServer(('127.0.0.1', 0), H)
        self.port = self.httpd.server_address[1]
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()


def open_page(p, exe, port):
    args = ['--force-color-profile=srgb', '--no-sandbox', '--disable-gpu', '--font-render-hinting=none']
    if exe and exe.startswith('/tmp/chromium'): args += ['--single-process', '--no-zygote']
    b = p.chromium.launch(executable_path=exe, args=args)
    pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if 'UNKNOWN' in m.text else None)
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.evaluate('window.ready')
    return b, pg, errs



def lint(spec, scenes, total, pg):
    """Quality checks that catch the usual weak-reel mistakes. Returns a list of warnings."""
    W = []
    if total < 33: W.append(f'reel is only {total:.0f}s: aim for 35-55s (add a pain scene or the identity scene)')
    if total > 60: W.append(f'reel is {total:.0f}s: too long, cut to 35-55s')
    if len(scenes) < 8: W.append(f'only {len(scenes)} scenes: Jatin\'s reels use 8-10 (hook, 2-3 pain, turn, Koolex way x2, identity, CTA)')
    allvo = ' '.join(p['t'] for s in scenes for p in s['phrases']).lower()
    alltext = json.dumps(spec, ensure_ascii=False).lower()
    for bad in ['refund', 'money back', 'money-back', '₹150', '150 rupees', 'rs 150', 'rs. 150']:
        if bad in alltext: W.append(f'FORBIDDEN: "{bad}" appears: never mention refunds or the per-sale amount')
    first = json.dumps(spec['scenes'][0], ensure_ascii=False).lower()
    if not any(w in first for w in ['creator', 'influencer', 'pov']): W.append('scene 1 does not name the audience (creators / influencers / POV) on screen')
    if not any(it.get('type') == 'cta' for it in spec['scenes'][-1].get('items', [])): W.append('last scene must be the standard cta scene')
    if not any(k in allvo for k in ['right reel', 'your sign', "if you're a creator", 'if you are a creator']): W.append('missing the identity line before the CTA ("If you\'re a creator who…, you\'ve stopped at the right reel / this is your sign")')
    if 'real customer' not in allvo and 'try' not in allvo: W.append('the Koolex way is missing: say "try it first, like a real customer"')
    if 'every' not in allvo or 'sale' not in allvo: W.append('say that creators earn on every sale their content brings')
    c0 = pg.evaluate(f"coverage({scenes[0]['start'] + 0.05})")
    if c0['cov'] < .35: W.append(f'frame 1 (the hook) is {int(c0["cov"] * 100)}% filled: show the hook text AND the main visual from frame 0 (at:-1)')
    for i, s in enumerate(scenes):
        c = pg.evaluate(f"coverage({s['start'] + s['dur'] * .9})")
        if c['cov'] < .33 and not (s.get('bg') in ('navy', 'dark') and c['n'] >= 1 and i > 0 and len(s.get('items', [])) <= 2 and s.get('flash')):
            W.append(f'scene {i + 1} looks empty ({int(c["cov"] * 100)}% of the screen used): add a visual (product, emoji, counter, cards) or spread items down to y≈1300')
    return W

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('spec'); ap.add_argument('--out', default='reel_out'); ap.add_argument('--preview', action='store_true')
    ap.add_argument('--no-voice', action='store_true'); ap.add_argument('--scenes', default='')
    a = ap.parse_args()
    spec = json.load(open(a.spec)); out = os.path.abspath(a.out); os.makedirs(out, exist_ok=True)
    t0 = time.time()
    scenes, total, voice = build_timing(spec, out, not a.no_voice)
    captions = spec.get('captions', not voice)
    print(f'timing: {len(scenes)} scenes, {total:.1f}s, voice {"ON" if voice else "OFF (captions on)"}', flush=True)
    json.dump({'total': total, 'scenes': [{'n': i + 1, 'start': s['start'], 'dur': s['dur'], 'vo0': s['vo0'], 'phrases': [{k: p[k] for k in ('t', 'start', 'end')} for p in s['phrases']]} for i, s in enumerate(scenes)]}, open(os.path.join(out, 'timing.json'), 'w'), indent=1)
    build = build_html(spec, scenes, out, captions)
    srv = Server(build); exe = get_browser()
    from playwright.sync_api import sync_playwright
    if a.preview:
        with sync_playwright() as p:
            b, pg, errs = open_page(p, exe, srv.port)
            warn = pg.evaluate('safeCheck()')
            qual = lint(spec, scenes, total, pg)
            shots = []
            for i, s in enumerate(scenes):
                for f in (0.35, 0.7, 0.97):
                    tt = s['start'] + s['dur'] * f
                    pg.evaluate(f'render({tt})'); path = os.path.join(out, f'prev_{i + 1:02d}_{int(f * 100)}.jpg')
                    pg.screenshot(path=path, type='jpeg', quality=80); shots.append(path)
            b.close()
        from PIL import Image, ImageDraw
        W, H = 270, 480; cols = 6; rows = (len(shots) + cols - 1) // cols
        sheet = Image.new('RGB', (W * cols, H * rows), 'white'); d = ImageDraw.Draw(sheet)
        for k, pth in enumerate(shots):
            im = Image.open(pth).resize((W, H)); x, y = (k % cols) * W, (k // cols) * H
            sheet.paste(im, (x, y)); d.rectangle([x, y, x + W, y + int(H * 220 / 1920)], outline='red'); d.rectangle([x, y + int(H * 1500 / 1920), x + W, y + H], outline='red')
            d.text((x + 6, y + 6), f'S{k // 3 + 1}', fill='red')
            os.remove(pth)
        sheet.save(os.path.join(out, 'preview.jpg'), quality=85)
        print('PREVIEW:', os.path.join(out, 'preview.jpg'), '(3 frames per scene; red boxes = Instagram UI areas)')
        for e in errs: print('PAGE ERROR:', e)
        print('SAFE-ZONE WARNINGS:' if warn else 'safe zones: OK'); [print('  -', w) for w in warn]
        print('QUALITY WARNINGS (fix these):' if qual else 'quality checks: OK'); [print('  -', w) for w in qual]
        return
    ff = get_ffmpeg(); parts = os.path.join(out, 'parts'); os.makedirs(parts, exist_ok=True)
    only = {int(x) for x in a.scenes.split(',') if x.strip()}
    with sync_playwright() as p:
        b, pg, errs = open_page(p, exe, srv.port)
        events = pg.evaluate('getEvents()')
        for i, s in enumerate(scenes):
            if only and (i + 1) not in only and os.path.exists(os.path.join(parts, f's{i + 1:02d}.mp4')): continue
            f0 = round(s['start'] * FPS); f1 = round((s['start'] + s['dur']) * FPS); tmp = os.path.join(parts, f's{i + 1:02d}.tmp.mp4')
            enc = subprocess.Popen([ff, '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
            for f in range(f0, f1):
                pg.evaluate(f'render({f / FPS})'); enc.stdin.write(pg.screenshot(type='jpeg', quality=92))
            enc.stdin.close(); enc.wait()
            if enc.returncode == 0: os.replace(tmp, os.path.join(parts, f's{i + 1:02d}.mp4'))
            print(f'  scene {i + 1}/{len(scenes)} rendered ({f1 - f0} frames, {time.time() - t0:.0f}s so far)', flush=True)
        if 0 < len(scenes):
            pg.evaluate(f"render({scenes[0]['start'] + scenes[0]['dur'] * .9})"); pg.screenshot(path=os.path.join(out, 'cover.jpg'), type='jpeg', quality=90)
        b.close()
    for e in errs: print('PAGE ERROR:', e)
    # audio
    from audio import Mix
    m = Mix(total)
    drop = None
    for i, s in enumerate(scenes):
        if s.get('drop'): drop = s['start']
    m.music(spec.get('music', 'tense_bright'), drop)
    for e in events: m.sfx(e['k'], e['t'], e.get('g', 1))
    gate = []
    for s in scenes:
        for p in s['phrases']:
            if p['wav']: m.voice(p['wav'], s['vo0'] + p['start'], p.get('fx'))
        if s.get('music_low'): gate.append((s['start'], s['start'] + s['dur'], .18))
    wav = os.path.join(out, 'mix.wav'); m.render(wav, gate)
    lst = os.path.join(out, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{os.path.join(parts, f's{i + 1:02d}.mp4')}'\n" for i in range(len(scenes))))
    name = re.sub(r'[^A-Za-z0-9 ._-]', '', spec.get('title', 'Koolex Reel')).strip() or 'Koolex Reel'
    vid = os.path.join(out, 'video_only.mp4'); final = os.path.join(out, name + '.mp4')
    sh([ff, '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', vid], check=True)
    sh([ff, '-y', '-loglevel', 'error', '-i', vid, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', final], check=True)
    if spec.get('caption'): open(os.path.join(out, 'caption.txt'), 'w').write(spec['caption'])
    with open(os.path.join(out, 'voiceover_script.txt'), 'w') as f:
        for i, s in enumerate(scenes):
            for p in s['phrases']: f.write(f"{s['vo0'] + p['start']:6.2f}s  {p['t']}\n")
    print(f'DONE: {final}  ({total:.1f}s, voice {"ON" if voice else "OFF"}, took {time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()
