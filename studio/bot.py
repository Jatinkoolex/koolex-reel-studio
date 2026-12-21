"""Telegram bot, run by GitHub Actions every few minutes.

  python studio/bot.py check   -> prints "work=1" if there are new messages (no heavy installs needed)
  python studio/bot.py run     -> makes the reels and sends them back

  python studio/bot.py listen  -> stays on for hours, answers within seconds (used by GitHub Actions)

You send the bot:  the audio file (name it B12.mp3). The script is optional (caption or next message);
without it the words are taken from the voice. A short caption like "crazy style" sets the style.
Optional lines in the script:  theme: keynote | infographic | phone | chalk
"""
import subprocess, json, os, re, sys, time, traceback, urllib.parse, urllib.request, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATE = os.path.join(ROOT, 'state', 'bot.json')
TOKEN = os.environ.get('TG_TOKEN', '').strip()
API = 'https://api.telegram.org/bot%s/' % TOKEN
THEMES = ['keynote', 'infographic', 'phone', 'chalk']

HELP = ("👋 Koolex Reel Studio\n\n"
        "Send the voice file (e.g. B12.mp3). That's all.\n"
        "No voice? Send only the script (first line can be the name, e.g. B14) and I'll make the voiceover too.\n\n"
        "Story reels: send  stories  to see the scripts,  story  to make the next one.\n\n"
        "Optional: paste the script as the caption for exact spelling,\n"
        "or a short note like  crazy style  /  phone theme.\n\n"
        "The reel comes back here in about 10–15 minutes.")


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        return {'offset': 0, 'owner': None, 'pending': None, 'n': 0, 'week': ''}


def save_state(s):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(s, open(STATE, 'w'), indent=1)


def call(method, **params):
    data = urllib.parse.urlencode({k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in params.items()}).encode()
    with urllib.request.urlopen(API + method, data=data, timeout=60) as r:
        return json.loads(r.read())


def send(chat, text):
    try:
        call('sendMessage', chat_id=chat, text=text)
    except Exception as e:
        print('send failed', e)


def updates(offset, wait=0):
    return call('getUpdates', offset=offset, timeout=wait, allowed_updates=['message']).get('result', [])


def audio_of(m):
    for k in ('audio', 'voice', 'document', 'video'):
        if k in m:
            f = m[k]
            name = f.get('file_name') or ('voice_%d.ogg' % m['message_id'])
            if k == 'document' and not re.search(r'\.(mp3|wav|m4a|ogg|aac|flac|opus|mp4)$', name, re.I):
                return None
            return {'file_id': f['file_id'], 'name': name}
    return None


def is_script(t):
    return t and (len(t.strip().splitlines()) >= 3 or len(t) > 120)


WAIT = 75   # seconds to wait for a script after an audio sent without one


def plan(state, wait=0):
    """Read new messages, return list of jobs (audio + optional script/style)."""
    ups = updates(state['offset'], wait)
    jobs = []
    for u in ups:
        state['offset'] = u['update_id'] + 1
        m = u.get('message') or {}
        chat = m.get('chat', {}).get('id')
        if not chat:
            continue
        if state.get('owner') is None:
            state['owner'] = chat               # the first person to message the bot owns it
            send(chat, HELP)
        if chat != state['owner']:
            send(chat, 'This is a private bot.')
            continue
        text = (m.get('text') or m.get('caption') or '').strip()
        a = audio_of(m)
        if a:
            if state.get('pending'):            # an older audio still waiting: make it now
                jobs.append(dict(state['pending'], script=''))
            if is_script(text):
                jobs.append({'chat': chat, 'audio': a, 'script': text, 'style': ''})
                state['pending'] = None
            elif state.get('script_wait'):
                sw = state.pop('script_wait')
                jobs.append({'chat': chat, 'audio': a, 'script': sw['text'] if isinstance(sw, dict) else sw, 'style': text})
                state['pending'] = None
            else:
                state['pending'] = {'audio': a, 'chat': chat, 'style': text, 'since': time.time()}
                send(chat, '✅ %s mil gaya. Reel ban raha hai — script bhejna optional hai.' % a['name'])
            continue
        if text.startswith('/start') or text.lower() in ('help', '/help'):
            send(chat, HELP)
            continue
        if re.match(r'^/?(story|stories|kahani)\b', text, re.I):
            story_cmd(state, chat, text)
            continue
        if is_script(text):
            if state.get('pending'):
                p = state.pop('pending'); state['pending'] = None
                jobs.append(dict(p, script=text))
            else:
                state['script_wait'] = {'text': text, 'chat': chat, 'since': time.time()}
                send(chat, '✅ Script mil gayi. Audio bhejna optional hai — 1 min mein audio nahi aaya to main khud Sarvam (Aditya, 1.3x) se voiceover bana dunga.')
            continue
        if state.get('pending') and text:       # a short note after the audio = style
            state['pending']['style'] = (state['pending'].get('style', '') + ' ' + text).strip()
            send(chat, '👍 Style noted: ' + text)
            continue
        send(chat, HELP)
    # script sent without audio: after a short wait, make the voiceover with Sarvam
    sw = state.get('script_wait')
    if isinstance(sw, dict) and time.time() - sw.get('since', 0) > WAIT:
        state.pop('script_wait')
        jobs.append({'chat': sw['chat'], 'audio': None, 'script': sw['text'], 'style': ''})
    # audio sent without a script: after a short wait, make it from the voice alone
    p = state.get('pending')
    if p and time.time() - p.get('since', 0) > WAIT:
        jobs.append(dict(p, script=''))
        state['pending'] = None
    return jobs


def story_list():
    import glob
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'stories', '[0-9]*.json'))):
        try:
            d = json.load(open(f))
            out.append((d['id'], d['title'], os.path.relpath(f, ROOT)))
        except Exception:
            pass
    return out


def story_cmd(state, chat, text):
    """story = next new story reel, story 2 / story S002 = that one, story all = every new one, stories = list"""
    made = state.setdefault('stories_made', [])
    lst = story_list()
    arg = (text.split(None, 1) + [''])[1].strip().lower()
    if text.lower().lstrip('/').startswith('stories') and not arg:
        send(chat, '📚 Story scripts:\n' + '\n'.join('%s %s — %s' % ('✅' if i in made else '🆕', i, t) for i, t, _ in lst) +
             '\n\nSend  story  for the next one,  story S002  for a specific one,  story all  for every new one.')
        return
    if arg == 'all':
        pick = [x for x in lst if x[0] not in made]
    elif arg:
        num = re.sub(r'\D', '', arg)
        pick = [x for x in lst if x[0].lower() == arg or (num and int(x[0][1:]) == int(num))]
    else:
        pick = [x for x in lst if x[0] not in made][:1]
    if not pick:
        send(chat, 'Koi nayi story script nahi mili. Send  stories  to see the list.')
        return
    import urllib.request as ur
    body = json.dumps({'ref': 'main', 'inputs': {'story': ' '.join(p for _, _, p in pick), 'send': 'yes'}}).encode()
    req = ur.Request('https://api.github.com/repos/%s/actions/workflows/story.yml/dispatches' % os.environ.get('GITHUB_REPOSITORY', 'Jatinkoolex/koolex-reel-studio'),
                     data=body, method='POST', headers={'Authorization': 'Bearer ' + os.environ.get('GH_TOKEN', ''),
                                                        'Accept': 'application/vnd.github+json'})
    try:
        ur.urlopen(req, timeout=30)
        made += [i for i, _, _ in pick if i not in made]
        send(chat, '🎬 Story reel ban rahi hai: ' + ', '.join('%s (%s)' % (i, t) for i, t, _ in pick) +
             '\nAbout 20–30 min. Video yahin aayega.')
    except Exception as e:
        send(chat, 'Story start nahi hui: %s' % e)


def download(file_id, dst):
    fp = call('getFile', file_id=file_id)['result']['file_path']
    urllib.request.urlretrieve('https://api.telegram.org/file/bot%s/%s' % (TOKEN, fp), dst)


def send_video(chat, path):
    b = uuid.uuid4().hex
    with open(path, 'rb') as f:
        vid = f.read()
    parts = []
    for k, v in (('chat_id', str(chat)), ('supports_streaming', 'true')):
        parts.append(('--%s\r\nContent-Disposition: form-data; name="%s"\r\n\r\n%s\r\n' % (b, k, v)).encode())
    parts.append(('--%s\r\nContent-Disposition: form-data; name="video"; filename="%s"\r\nContent-Type: video/mp4\r\n\r\n' % (b, os.path.basename(path))).encode() + vid + b'\r\n')
    body = b''.join(parts) + ('--%s--\r\n' % b).encode()
    req = urllib.request.Request(API + 'sendVideo', data=body, headers={'Content-Type': 'multipart/form-data; boundary=' + b})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def send_audio(chat, path, name):
    try:
        mp3 = path[:-4] + '.mp3'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-b:a', '160k', mp3], check=True)
        b = '----kx%d' % int(time.time())
        data = open(mp3, 'rb').read()
        parts = [('--%s\r\nContent-Disposition: form-data; name="chat_id"\r\n\r\n%s\r\n' % (b, chat)).encode(),
                 ('--%s\r\nContent-Disposition: form-data; name="audio"; filename="%s.mp3"\r\nContent-Type: audio/mpeg\r\n\r\n' % (b, name)).encode() + data + b'\r\n']
        req = urllib.request.Request(API + 'sendAudio', data=b''.join(parts) + ('--%s--\r\n' % b).encode(), headers={'Content-Type': 'multipart/form-data; boundary=' + b})
        urllib.request.urlopen(req, timeout=120).read()
    except Exception as e:
        print('send_audio failed', e)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'run'
    if not TOKEN:
        print('TG_TOKEN missing'); return
    state = load_state()
    if mode == 'check':
        try:
            n = len(updates(state['offset']))
        except Exception as e:
            print('check failed', e); n = 0
        wk = time.strftime('%G-%V')
        if state.get('week') != wk:          # weekly heartbeat keeps the schedule alive
            state['week'] = wk; save_state(state)
        has = n > 0 or bool(state.get('pending'))
        print('work=%d' % (1 if has else 0))
        if os.environ.get('GITHUB_OUTPUT'):
            open(os.environ['GITHUB_OUTPUT'], 'a').write('work=%d\n' % (1 if has else 0))
        return
    if mode == 'listen':
        listen(state)
        return
    jobs = plan(state)
    save_state(state)
    work(state, jobs)


def work(state, jobs):
    sys.path.insert(0, HERE)
    import make
    for j in jobs:
        chat = j['chat']
        script = j.get('script') or ''
        if j.get('audio'):
            name = re.sub(r'\.[A-Za-z0-9]+$', '', j['audio']['name'])
        else:
            m1 = re.match(r'\s*([A-Za-z]{0,3}\d{1,4})\s*\n', script)      # first line like "B14" = the reel's name
            name = m1.group(1) if m1 else 'Voice%d' % (state.get('n', 0) + 1)
            if m1:
                script = script[m1.end():]
        try:
            style = j.get('style', '') or ''
            opt = make.options(script + '\n' + style)
            theme = opt.get('theme')
            if not theme:
                theme = THEMES[state.get('n', 0) % len(THEMES)]
            crazy = bool(make.CRAZY.search(style))
            send(chat, '⏳ %s ban raha hai (%s%s)… ~10–15 min' % (name, theme, ', crazy' if crazy else ''))
            os.makedirs(os.path.join(ROOT, 'inbox'), exist_ok=True)
            if j.get('audio'):
                ext = os.path.splitext(j['audio']['name'])[1] or '.mp3'
                src = os.path.join(ROOT, 'inbox', name + ext)
                download(j['audio']['file_id'], src)
            else:                                    # no audio: Sarvam voiceover from the script
                import tts
                src = os.path.join(ROOT, 'inbox', name + '.wav')
                say = ' '.join(make.align.clean_script(script))
                tts.speak(say, src)
                send_audio(chat, src, name)
            out, log = make.make(src, script, theme=theme, name=name, style=style)
            send_video(chat, out)
            state['n'] = state.get('n', 0) + 1
            save_state(state)
        except Exception as e:
            traceback.print_exc()
            if not j.get('retried'):                 # try once more on the next start (after a fix)
                state.setdefault('failed', []).append(dict(j, retried=True)); save_state(state)
            send(chat, '❌ %s nahi ban paya: %s' % (name, str(e)[-600:]))
        push_state()


def push_state():
    os.system('cd "%s" && git add state && (git diff --cached --quiet || (git commit -qm "bot state" && git pull -q --rebase && git push -q))' % ROOT)


def listen(state, hours=float(os.environ.get('LISTEN_HOURS', '5.6'))):
    """Stay on and answer within seconds. GitHub starts the next listener when this one ends."""
    end = time.time() + hours * 3600
    old = state.pop('failed', [])
    if old:
        save_state(state)
        work(state, old)
    while time.time() < end:
        try:
            jobs = plan(state, wait=0 if state.get('pending') else 40)
        except Exception as e:
            print('poll failed', e); time.sleep(10); continue
        save_state(state)
        if jobs:
            work(state, jobs)
        elif state.get('pending'):
            time.sleep(5)
    push_state()


if __name__ == '__main__':
    main()
