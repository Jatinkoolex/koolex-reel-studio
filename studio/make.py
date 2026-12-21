"""One command: audio + script -> finished reel.

  python studio/make.py --audio B12.mp3 --script B12.txt [--theme keynote] [--name B12] [--preview]
"""
import argparse, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import align, director


def ffmpeg():
    f = shutil.which('ffmpeg')
    if f:
        return f
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def options(text):
    """Optional lines in the script: theme: keynote / name: B12 / music: soft"""
    o = {}
    for l in text.splitlines():
        m = re.match(r'\s*(theme|name|title|seed)\s*:\s*(.+)', l, re.I)
        if m:
            o[m.group(1).lower()] = m.group(2).strip()
    return o


# ---------------------------------------------------------------- fixes for real-world scripts
HINDI = re.compile(r'[\u0900-\u097F]')
THEME_WORDS = r'(keynote|infographic|phone|chalk)'


def _clean_script(text):
    lines = []
    for raw in text.replace('\r', '').split('\n'):
        l = raw.strip().strip('-•*').strip()
        l = re.sub(r'^(script|स्क्रिप्ट)\s*[:：-]\s*', '', l, flags=re.I)
        if not l or re.match(r'^(theme|music|name|title|seed)\s*[:：]', l, re.I):
            continue
        if re.fullmatch(r'(theme\s*[:：]?\s*)?' + THEME_WORDS + r'(\s*theme)?\.?', l, re.I):
            continue
        l = re.sub(r'^\(?\d+[\).:]\s*', '', l)
        l = re.sub(r'^\[[^\]]*\]\s*', '', l)
        lines.append(l)
    return lines


align.clean_script = _clean_script

for part, extra in [('imagine', ['सोचिए', 'सोचो', 'इमेजिन']), ('free', ['फ्री', 'मुफ्त', 'ज़ीरो', 'जीरो', 'एक भी रुपया']),
                    ('handle', ['संभाल', 'सँभाल']), ('earn', ['कमाई', 'अर्निंग', 'हर सेल']),
                    ('followers', ['फॉलोअर्स कम', 'कोई बात नहीं', 'फर्क नहीं', 'कोई प्रॉब्लम']),
                    ('cta', ['लिखिए', 'कमेंट', 'डीएम']), ('discount', ['डिस्काउंट', 'डिसाइड']),
                    ('invite', ['इनवाइट', 'चुनिंदा']), ('store', ['स्टोर']), ('content', ['कंटेंट'])]:
    for r in director.RULES:
        if r[0] == part:
            r[1].extend(extra)


def _hindi_font():
    """GitHub's computer has no Hindi font: install it once if the script has Hindi letters."""
    try:
        if 'Devanagari' in subprocess.run(['fc-list'], capture_output=True, text=True).stdout:
            return
        subprocess.run('sudo apt-get install -y -qq fonts-noto-core >/dev/null 2>&1 || apt-get install -y -qq fonts-noto-core >/dev/null 2>&1', shell=True)
    except Exception as e:
        print('font install skipped', e)


_options = options


def options(text):
    o = _options(text)
    m = re.search(r'(?:theme\s*[:：]?\s*)?\b' + THEME_WORDS + r'\b\s*theme|theme\s*[:：]?\s*' + THEME_WORDS, text, re.I)
    if m and 'theme' not in o:
        o['theme'] = (m.group(1) or m.group(2)).lower()
    return o


CRAZY = re.compile(r'cra+z+y|hype|wild|pagal|energetic|mast|bindaas|insane|fast', re.I)


def crazy(spec, tab):
    """Crazy style: hype music, hard flash-cuts, a shake + pop on every line, confetti on the big moments."""
    spec['music'], spec['bpm'] = 'chip', 140
    for i, sc in enumerate(spec['scenes']):
        a, b = sc['segs'][0] - 1, sc['segs'][1] - 1
        v0 = tab[a]['start']
        hits = [round(tab[k]['start'] - v0, 3) for k in range(a, b + 1)]
        sc.update(flash=True, cut=i % 2 == 1, shake=22)
        words = ' '.join(tab[k]['text'] for k in range(a, b + 1)).lower()
        big = i == len(spec['scenes']) - 1 or re.search(r'earn|kamai|कमाई|earning', words)
        sc['items'].append({'type': 'fx', 'shakes': hits, 'flashes': hits[1:],
                            'confetti': [hits[0] + 0.3] if big else [],
                            'sfx': [['pop', h, .8] for h in hits[1:]]})
    return spec


def make(audio, script_text, theme=None, name=None, out=None, preview=False, seed=None, work=None, style=''):
    ff = ffmpeg()
    script_text = script_text or ''
    opt = options(script_text)
    if HINDI.search(script_text):
        _hindi_font()
    name = name or opt.get('name') or opt.get('title') or os.path.splitext(os.path.basename(audio))[0]
    name = re.sub(r'[^A-Za-z0-9 ._-]', '', name).strip() or 'Reel'
    theme = (theme or opt.get('theme') or 'keynote').lower()
    if theme not in director.THEMES:
        theme = 'keynote'
    seed = int(seed or opt.get('seed') or abs(hash(name)) % 10000)
    work = work or os.path.join(ROOT, 'work', name)
    os.makedirs(work, exist_ok=True)
    out = out or os.path.join(ROOT, 'out')
    os.makedirs(out, exist_ok=True)
    subprocess.run([ff, '-v', 'error', '-y', '-i', audio, '-ar', '48000', '-ac', '1', os.path.join(work, 'voice.wav')], check=True)
    lines = align.clean_script(script_text)
    if len(lines) >= 2:
        tab = align.align(ff, os.path.join(work, 'voice.wav'), lines)
    else:                                   # no script: write down the words from the voice itself
        import transcribe
        wav = os.path.join(work, 'voice.wav')
        import soundfile
        info = soundfile.info(wav)
        tab = transcribe.transcribe(wav, info.frames / info.samplerate)
        if any(HINDI.search(t['text']) for t in tab):
            _hindi_font()
    json.dump(tab, open(os.path.join(work, 'timing_table.json'), 'w'), indent=0, ensure_ascii=False)
    if not preview and os.environ.get('PREMIUM', '1') == '1':      # premium engine first, classic engine as backup
        try:
            import premium
            src, reel = premium.make(tab, os.path.join(work, 'voice.wav'), work, name, seed, style)
            dst = os.path.join(out, name + '.mp4')
            if os.path.getsize(src) > 45e6:
                subprocess.run([ff, '-v', 'error', '-y', '-i', src, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '25', '-pix_fmt', 'yuv420p',
                                '-c:a', 'copy', '-movflags', '+faststart', dst], check=True)
            else:
                shutil.copy(src, dst)
            return dst, 'premium engine, music %s' % (reel.music,)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print('premium engine failed, using classic engine:', e)
    spec = director.build(tab, theme, seed, name)
    if CRAZY.search(style or ''):
        spec = crazy(spec, tab)
    json.dump(spec, open(os.path.join(work, 'reel.json'), 'w'), indent=1, ensure_ascii=False)
    env = dict(os.environ, RDIR=work, BPM=str(spec.get('bpm', 100)))
    cmd = [sys.executable, os.path.join(HERE, 'render.py'), os.path.join(work, 'reel.json'), '--out', os.path.join(work, 'out')]
    if preview:
        cmd.append('--preview')
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    log = r.stdout + r.stderr
    open(os.path.join(work, 'render.log'), 'w').write(log)
    if preview:
        return os.path.join(work, 'out', 'preview.jpg'), log
    src = os.path.join(work, 'out', name + '.mp4')
    if r.returncode != 0 or not os.path.exists(src):
        raise RuntimeError('Render failed:\n' + log[-2500:])
    dst = os.path.join(out, name + '.mp4')
    if os.path.getsize(src) > 45e6:   # Telegram limit is 50 MB
        subprocess.run([ff, '-v', 'error', '-y', '-i', src, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p',
                        '-c:a', 'copy', '-movflags', '+faststart', dst], check=True)
    else:
        shutil.copy(src, dst)
    return dst, log


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--audio', required=True)
    a.add_argument('--script')
    a.add_argument('--style', default='')
    a.add_argument('--theme')
    a.add_argument('--name')
    a.add_argument('--seed')
    a.add_argument('--preview', action='store_true')
    x = a.parse_args()
    path, log = make(x.audio, open(x.script, encoding='utf-8').read() if x.script else '', x.theme, x.name, preview=x.preview, seed=x.seed, style=x.style)
    print(path)
