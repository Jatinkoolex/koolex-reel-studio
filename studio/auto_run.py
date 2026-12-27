"""One automatic reel: write a script with Gemini -> render (Sarvam voice + Pop engine) -> visual check
-> on success leave creators/Cnn_*.json, state/auto_reels.json and out/<name>.mp4. Prints the mp4 path last."""
import base64, glob, json, os, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import autowriter

QA = """These are 8 frames from a vertical Instagram reel (in order, left to right, top to bottom).
Check ONLY for real visual defects: text cut off at the screen edge, text or stickers overlapping each other so they can't be read,
text hidden behind the black subtitle pill, an almost empty or blank frame, broken images or missing-image icons, unreadable text colour on the background.
Reply with JSON {"ok": true/false, "problems": "short list"}. Small style choices are fine: only fail for defects a viewer would notice."""


def sheet(mp4, out):
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4]))
    fs = []
    for i in range(8):
        t = dur * (i + .5) / 8.6
        f = f'/tmp/qa{i}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1', '-vf', 'scale=360:640', f], check=True)
        fs.append(f)
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + sum([['-i', f] for f in fs], []) +
                   ['-filter_complex', 'xstack=inputs=8:layout=0_0|w0_0|w0+w1_0|w0+w1+w2_0|0_h0|w0_h0|w0+w1_h0|w0+w1+w2_h0', out], check=True)
    return out


def visual_ok(mp4):
    keys = [k for k in autowriter.all_keys() if k not in autowriter._DEAD] or autowriter.all_keys()
    founder = 'HiMainJatin' in os.path.basename(mp4)      # fixed, tested layout: fine to deliver if the checker is unavailable
    img = base64.b64encode(open(sheet(mp4, '/tmp/qa.jpg'), 'rb').read()).decode()
    body = {'contents': [{'role': 'user', 'parts': [{'text': QA}, {'inline_data': {'mime_type': 'image/jpeg', 'data': img}}]}],
            'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}
    for key in keys:
        for model in autowriter.pick_models(key, 'vision')[:3]:
            try:
                r = urllib.request.urlopen(urllib.request.Request(
                    f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}',
                    data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=120)
                d = json.loads(json.loads(r.read())['candidates'][0]['content']['parts'][0]['text'])
                print('visual check:', d, flush=True)
                return bool(d.get('ok')), d.get('problems', '')
            except Exception as e:
                print('visual check error', e, flush=True)
    return founder, 'visual check unavailable'


def main():
    last = None
    for attempt in range(3):
        LOG = os.path.join(ROOT, 'state', 'reel_log.csv')
        before = {p: open(p).read() for p in [autowriter.STATE, LOG] if os.path.exists(p)}
        path = autowriter.write()
        name = json.load(open(path))['name']
        r = subprocess.run([sys.executable, os.path.join(HERE, 'creator.py'), path])
        mp4 = os.path.join(ROOT, 'out', name + '.mp4')
        if r.returncode == 0 and os.path.exists(mp4):
            ok, why = visual_ok(mp4)
            if ok:                              # a reel that fails the check is never delivered
                print(mp4)
                open('/tmp/last_mp4', 'w').write(mp4)
                return
            last = why
        # throw this one away and try a new script with the same number
        os.remove(path)
        for p, txt in before.items():
            open(p, 'w').write(txt)
        for p in (autowriter.STATE, LOG):
            if p not in before and os.path.exists(p):
                os.remove(p)
        for f in glob.glob(os.path.join(ROOT, 'out', name + '*')):
            os.remove(f)
        print('retrying, last problem:', last or 'render failed', flush=True)
    raise SystemExit('no reel this time')


if __name__ == '__main__':
    main()
