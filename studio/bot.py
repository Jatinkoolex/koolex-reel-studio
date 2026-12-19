"""Telegram bot, run by GitHub Actions every few minutes.

  python studio/bot.py check   -> prints "work=1" if there are new messages (no heavy installs needed)
  python studio/bot.py run     -> makes the reels and sends them back

You send the bot:  the audio file (name it B12.mp3) + the script (as the caption, or as the next message).
Optional lines in the script:  theme: keynote | infographic | phone | chalk
"""
import json, os, re, sys, time, traceback, urllib.parse, urllib.request, uuid

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
STATE = os.path.join(ROOT, 'state', 'bot.json')
TOKEN = os.environ.get('TG_TOKEN', '').strip()
API = 'https://api.telegram.org/bot%s/' % TOKEN
THEMES = ['keynote', 'infographic', 'phone', 'chalk']

HELP = ("👋 Koolex Reel Studio\n\n"
        "1) Send the voice file (e.g. B12.mp3)\n"
        "2) Send the script (paste it as the caption or as the next message)\n\n"
        "The reel comes back here in about 10–20 minutes.\n"
        "Optional: add a line  theme: keynote / infographic / phone / chalk")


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


def updates(offset):
    return call('getUpdates', offset=offset, timeout=0, allowed_updates=['message']).get('result', [])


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


def plan(state):
    """Read new messages, return list of jobs (audio + script) and messages to answer."""
    ups = updates(state['offset'])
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
            if is_script(m.get('caption', '')):
                jobs.append({'chat': chat, 'audio': a, 'script': m['caption']})
            else:
                state['pending'] = {'audio': a, 'chat': chat}
                if not text:
                    send(chat, '✅ Audio mil gaya. Ab script bhejiye (paste karke).')
            continue
        if text.startswith('/start') or text.lower() in ('help', '/help'):
            send(chat, HELP)
            continue
        if is_script(text):
            if state.get('pending'):
                jobs.append({'chat': chat, 'audio': state['pending']['audio'], 'script': text})
                state['pending'] = None
            else:
                state['script_wait'] = text
                send(chat, '✅ Script mil gayi. Ab audio file bhejiye.')
            continue
        send(chat, HELP)
    # audio that arrived after its script
    if state.get('pending') and state.get('script_wait'):
        jobs.append({'chat': state['pending']['chat'], 'audio': state['pending']['audio'], 'script': state.pop('script_wait')})
        state['pending'] = None
    return jobs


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
        has = n > 0 or bool(state.get('pending') and state.get('script_wait'))
        print('work=%d' % (1 if has else 0))
        if os.environ.get('GITHUB_OUTPUT'):
            open(os.environ['GITHUB_OUTPUT'], 'a').write('work=%d\n' % (1 if has else 0))
        return
    jobs = plan(state)
    save_state(state)
    sys.path.insert(0, HERE)
    import make
    for j in jobs:
        chat = j['chat']
        name = re.sub(r'\.[A-Za-z0-9]+$', '', j['audio']['name'])
        try:
            opt = make.options(j['script'])
            theme = opt.get('theme')
            if not theme:
                theme = THEMES[state.get('n', 0) % len(THEMES)]
            send(chat, '⏳ %s ban raha hai (%s)… 10–20 min' % (name, theme))
            os.makedirs(os.path.join(ROOT, 'inbox'), exist_ok=True)
            ext = os.path.splitext(j['audio']['name'])[1] or '.mp3'
            src = os.path.join(ROOT, 'inbox', name + ext)
            download(j['audio']['file_id'], src)
            out, log = make.make(src, j['script'], theme=theme, name=name)
            send_video(chat, out)
            state['n'] = state.get('n', 0) + 1
            save_state(state)
        except Exception as e:
            traceback.print_exc()
            send(chat, '❌ %s nahi ban paya: %s' % (name, str(e)[-600:]))


if __name__ == '__main__':
    main()
