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


def make(audio, script_text, theme=None, name=None, out=None, preview=False, seed=None, work=None):
    ff = ffmpeg()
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
    if not lines:
        raise SystemExit('No script lines found.')
    tab = align.align(ff, os.path.join(work, 'voice.wav'), lines)
    json.dump(tab, open(os.path.join(work, 'timing_table.json'), 'w'), indent=0, ensure_ascii=False)
    spec = director.build(tab, theme, seed, name)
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
    a.add_argument('--script', required=True)
    a.add_argument('--theme')
    a.add_argument('--name')
    a.add_argument('--seed')
    a.add_argument('--preview', action='store_true')
    x = a.parse_args()
    path, log = make(x.audio, open(x.script, encoding='utf-8').read(), x.theme, x.name, preview=x.preview, seed=x.seed)
    print(path)
