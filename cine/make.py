"""Cine reel factory.
  python make.py prep [scripts/X.json]   pick/write a script, audition voices, time every line, dry-run the 3D film -> work/
  python shoot.py work/spec.json work/tab.json work/part_i.mp4 i n      (parallel)
  python make.py finish                  join, score, mix, quality gate -> work/out/<name>.mp4 (only if it passes)"""
import base64, concurrent.futures as cf, glob, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W = os.path.join(ROOT, 'work', 'cine'); sys.path.insert(0, HERE)
STATE = os.path.join(ROOT, 'state', 'cine')
run = lambda *a, **k: subprocess.run([str(x) for x in a], check=True, **k)
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
# voices that won the audition; every film casts from here
CAST = json.load(open(os.path.join(HERE, 'cast.json')))


def state():
    d = [json.load(open(f)) for f in sorted(glob.glob(STATE + '/*.json'))]
    return {'done': [x['name'] for x in d]}


def prep(path=None):
    import align, voice as v
    os.makedirs(W, exist_ok=True); st = state()
    if not path:
        bank = [f for f in sorted(glob.glob(HERE + '/scripts/*.json')) if json.load(open(f))['name'] not in st['done']]
        if bank: path = bank[0]
        else:
            import writer; path = writer.write(st)
    spec = json.load(open(path)); text = ' '.join(l['say'] for l in spec['lines']); assert len(text.split()) <= 122 or not spec.get('ver'), 'script too long: the voice would rush'; base = spec.get('style', '')
    cast = spec.get('cast') or [CAST[(len(st['done']) + i) % len(CAST)] for i in range(3)]; takes = []
    def take(a):
        i, n = a
        try:
            w = v.gemini([(l['say'], l.get('tone') or base) for l in spec['lines']], n, [l['who'] for l in spec['lines']]) if isinstance(n, dict) else v.gemini([(l['say'], (l.get('tone') or base) + ', natural conversational pace') for l in spec['lines']], n[2:]) if n.startswith('g:') else v.sarvam(text, n, pace=spec.get('pace', 1.0), temp=.8)
            f = f'{W}/take{i}.wav'; open(f, 'wb').write(w); j = v.judge(w, text); n = n if isinstance(n, str) else '+'.join(n.values()); print(n, json.dumps(j, ensure_ascii=False)[:300], flush=True); return (j.get('score') or 8.5 if n in ('g:Achird', 'g:Iapetus', 'sunny_hi_reels') or '+' in n else j.get('score') or 0) -    .06 * max(0, dur(f) - 52) - 3 * max(0, len(text.split()) / dur(f) - 2.85), f, n, j
        except Exception as e: print(n, 'failed', str(e)[:300], flush=True)
    for r in range(3):                                            # up to three rounds of takes
        with cf.ThreadPoolExecutor(3) as ex: got = sorted([t for t in ex.map(take, [(i + 10 * r, n) for i, n in enumerate(cast)]) if t], key=lambda t: -t[0])
        for sc, f, n, j in got:                                   # best-sounding first; it must also have read every line
            if sc < 7: continue
            tab, ratio, per, heard = align.align(f, spec['lines']); print(n, round(sc, 2), 'match', ratio, per, '' if ratio > .84 else heard, flush=True)
            if ratio >= .76 and min(per) >= .4: takes.append((sc, f, tab, ratio, per, n, j)); break
        takes.sort(key=lambda t: -t[0])
        if takes and takes[0][0] >= 8.5: break                    # good is not enough while a better take is possible
    if not takes: raise SystemExit('no voice take is good enough, stopping')
    sc, f, tab, ratio, per, n, j = takes[0]; k = min(1.03, max(1.0, tab[-1]['end'] / 50))       # whole take gently tightened, never cut
    lead = max(0, tab[0]['start'] - .12)                         # the hook starts at once: only the silence before the first word goes
    for r in tab: r['start'] = round(max(0, r['start'] - lead), 3); r['end'] = round(r['end'] - lead, 3)
    run('ffmpeg', '-v', 'error', '-y', '-ss', f'{lead:.3f}', '-i', f, '-af', f'atempo={k:.3f}', '-ar', 48000, '-ac', 1, W + '/voice.wav')
    for r in tab: r['start'] = round(r['start'] / k, 3); r['end'] = round(r['end'] / k, 3)
    spec['voice'] = dict(name=n, score=round(sc, 2), match=ratio, judge=j, tempo=round(k, 3)); json.dump(spec, open(W + '/spec.json', 'w'), ensure_ascii=False, indent=1); json.dump(tab, open(W + '/tab.json', 'w'), ensure_ascii=False)
    run(sys.executable, HERE + '/shoot.py', W + '/spec.json', W + '/tab.json', W + '/sheet.jpg')
    print('voice', n, 'length', tab[-1]['end'])


QA = """These frames (in order) are from one animated Instagram reel. You are a strict art director. Reply JSON
{"score": 1-10 overall polish, "defects": ["only real visible defects: important text cut off by the screen edge, text unreadable, blank or broken frame, objects clipping badly"]}
People, phones or props that run out of frame are deliberate framing, not defects."""


def vision(sheet):
    import voice as v
    img = base64.b64encode(open(sheet, 'rb').read()).decode()
    import time; end = time.time() + 300
    for m in ('gemini-3.8-flash', 'gemini-3.7-flash', 'gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-2.5-flash', 'gemini-3-flash-preview'):
        for k in v.aw.all_keys():
            if time.time() > end: return None
            try:
                d = v.post(f'{v.GB}{m}:generateContent?key={k}', {'contents': [{'parts': [{'text': QA}, {'inline_data': {'mime_type': 'image/jpeg', 'data': img}}]}], 'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}, timeout=75)
                return json.loads(d['candidates'][0]['content']['parts'][0]['text'])
            except Exception as e:
                x = v.err(e)[:120]; print('vision', m, x)
                if '503' in x or 'timed out' in x: break
    return None


def washed(video, parts):
    """A cloud piece can come back with squeezed colours (white 235 instead of 255, C249). Subtitles are pure white, so look for it in every piece."""
    import numpy as np
    w, h = 540, 960; raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', video, '-vf', f'fps=3,scale={w}:{h}:flags=neighbor', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3); white = [float(np.percentile(x[150:790].min(2), 99.9)) for x in f]
    top = [round(max(p)) if len(p) else 255 for p in np.array_split(white, parts)]; print('white level per piece', top)
    return [i for i, x in enumerate(top) if 222 < x < 244]


def finish():
    import score
    spec, tab = json.load(open(W + '/spec.json')), json.load(open(W + '/tab.json')); parts = sorted(glob.glob(W + '/part_*.mp4'), key=lambda f: int(re.findall(r'_(\d+)\.', f)[-1])); info = json.load(open(parts[0] + '.json')); T = info['total']
    open(W + '/l.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts)); run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', 0, '-i', W + '/l.txt', '-c', 'copy', W + '/video.mp4')
    assert abs(dur(W + '/video.mp4') - T) < .2, ('missing frames', dur(W + '/video.mp4'), T)
    score.mix(W + '/voice.wav', info['sfx'], T, spec.get('mood', 'warm'), W + '/mix.wav', seed=len(spec['name'])); os.makedirs(W + '/out', exist_ok=True); out = f"{W}/out/{spec['name']}.mp4"
    run('ffmpeg', '-v', 'error', '-y', '-i', W + '/video.mp4', '-i', W + '/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', 19, '-maxrate', '12M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-ar', 48000, '-movflags', '+faststart', '-shortest', out)
    run('ffmpeg', '-v', 'error', '-y', '-i', out, '-vf', f'fps=18/{T},scale=300:-1,tile=6x3', '-frames:v', 1, W + '/final.jpg')
    q = vision(W + '/final.jpg'); print('quality', q); ai = spec.get('ai'); bad = q and (q.get('score', 10) < (8 if ai else 6.5) or len(q.get('defects') or []) > (0 if ai else 3))
    log = subprocess.run(['ffmpeg', '-hide_banner', '-i', out, '-vf', 'scale=270:-1,blackdetect=d=0.01:pic_th=0.35:pix_th=0.05', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
    flash = [x for x in re.findall(r'black_start:([\d.]+) black_end:[\d.]+ black_duration:([\d.]+)', log) if float(x[1]) < .5]   # short black flashes = a broken frame, never wanted
    if flash: print('BLACK FLASH at', flash); q = dict(score=0, defects=['black flash at ' + ', '.join(x[0] for x in flash)]); bad = True
    pale = washed(out, len(parts))
    if pale: print('WASHED OUT pieces', pale, '- rerun only those render jobs'); q = dict(score=0, defects=[f'washed out pieces {pale}']); bad = True
    os.makedirs(STATE, exist_ok=True); json.dump(dict(name=spec['name'], voice=spec['voice']['name'], voice_score=spec['voice']['score'], note=spec['voice']['judge'].get('note'), match=spec['voice']['match'], look=q, seconds=round(T, 1), delivered=not (bad or (ai and not q))), open(f"{STATE}/{spec['name']}.json", 'w'), ensure_ascii=False, indent=1)
    if bad or (ai and not q): os.rename(out, out + '.rejected'); print('REJECTED by the quality gate')
    else: open(W + '/ok.txt', 'w').write(out); print('OK', out, round(dur(out), 1))


if __name__ == '__main__':
    prep(*(a for a in sys.argv[2:] if a)) if sys.argv[1] == 'prep' else finish()
