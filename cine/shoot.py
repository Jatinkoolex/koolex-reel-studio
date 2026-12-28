"""Paint frames of a cine film. preview: python shoot.py spec.json tab.json out.jpg   (contact sheet)
render: python shoot.py spec.json tab.json out.mp4 [part parts]   (silent video, 30 fps)"""
import base64, functools, http.server, json, os, subprocess, sys, threading, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


def est(spec):
    t, tab = .2, []
    for l in spec['lines']:
        d = max(.9, len(l['cap']) / 15.5); tab.append(dict(start=round(t, 3), end=round(t + d, 3), text=l['cap'])); t += d + .38
    return tab


def page(pw):
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); threading.Thread(target=s.serve_forever, daemon=True).start()
    exe = next((p for p in ('/usr/bin/google-chrome', '/usr/bin/google-chrome-stable') if os.path.exists(p)), None)
    b = pw.chromium.launch(executable_path=exe, args=['--no-sandbox', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    p = b.new_page(); p.set_default_timeout(600000); p.on('pageerror', lambda e: print('PAGE', e, flush=True)); p.on('console', lambda m: m.type == 'error' and print('LOG', m.text[:300], flush=True))
    p.goto(f'http://127.0.0.1:{s.server_address[1]}/cine/index.html'); p.wait_for_function('window.ok'); return p


BEAT = [time.time()]


def watchdog(limit=75):
    """The browser sometimes freezes on a cloud machine. No new frame for `limit` seconds: start this part again (at most 5 times)."""
    def look():
        while time.time() - BEAT[0] < limit: time.sleep(3)
        n = int(os.environ.get('SHOOT_TRY', '0')); print('FROZEN, starting again', n + 1, flush=True); subprocess.run(['pkill', '-9', '-P', str(os.getpid())])
        if n >= 5: os._exit(1)
        os.environ['SHOOT_TRY'] = str(n + 1); os.execv(sys.executable, [sys.executable, '-u'] + sys.argv)
    threading.Thread(target=look, daemon=True).start()


def shot(p, t, q=.93):
    BEAT[0] = time.time()
    return base64.b64decode(p.evaluate('([t,q])=>frame(t,q)', [t, q]).split(',', 1)[1])


def main():
    watchdog(); spec = json.load(open(sys.argv[1])); tab = est(spec) if sys.argv[2] == '-' else json.load(open(sys.argv[2])); out = sys.argv[3]
    with sync_playwright() as pw:
        p = page(pw); info = p.evaluate('([s,t,f])=>start(s,t,f)', [spec, tab, out.endswith('.jpg')]); json.dump(info, open(out + '.json', 'w'))
        if out.endswith('.jpg'):
            ts = [0.0] + [x for a, b in info['keys'] for x in (a + .42 * (b - a), a + .85 * (b - a))]
            if len(sys.argv) > 4: ts = [float(x) for x in sys.argv[4].split(',')]
            t0 = time.time(); d = out + '_f'; os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]
            for i, t in enumerate(ts): open(f'{d}/{i:03d}.jpg', 'wb').write(shot(p, t))
            print(len(ts), 'frames', round((time.time() - t0) / len(ts), 2), 's each', 'total', info['total']); c = min(9, len(ts))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '1', '-i', d + '/%03d.jpg', '-vf', f'scale=270:-1,tile={c}x{-(-len(ts) // c)}', '-frames:v', '1', out], check=True); return
        part, parts = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 1); n = round(info['total'] * 30); a, b = n * part // parts, n * (part + 1) // parts
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-vf', 'scale=in_range=full:out_range=tv,format=yuv420p', '-color_range', 'tv', '-r', '30', out], stdin=subprocess.PIPE)
        for f in range(a, b):
            ff.stdin.write(shot(p, f / 30, .95))
            if f % 60 == 0: print(f - a, '/', b - a, flush=True)
        ff.stdin.close(); BEAT[0] = time.time() + 300; assert ff.wait() == 0


main()
