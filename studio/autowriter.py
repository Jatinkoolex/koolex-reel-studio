"""Automatic script writer for Koolex Creators (Version B) reels.
Uses Google Gemini (free key, secret GEMINI_API_KEY) to write a brand-new Pop-engine script each time,
then checks it against every brand rule and lays it out automatically.

python studio/autowriter.py            -> writes creators/Cnn_<slug>.json, prints its path
State (numbering + past concepts so nothing repeats): state/auto_reels.json
"""
import glob, json, os, random, re, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import autolayout

STATE = os.path.join(ROOT, 'state', 'auto_reels.json')
MODELS = os.environ.get('GEMINI_MODELS', 'gemini-2.5-pro,gemini-2.5-flash,gemini-2.0-flash').split(',')
VOICES = ['aditya', 'ishita', 'kabir', 'simran', 'priya', 'rohan']
MUSIC = [['funk', 108], ['lofi', 84], ['synth', 100], ['uke', 110], ['cine', 80], ['chip', 140]]
BGS = ['yellow', 'pink', 'purple', 'lime', 'blue', 'cream', 'orange', 'mint', 'dark', 'red', 'stage', 'gold', 'night', 'chalk', 'white']
KINDS = {'title', 'tag', 'stk', 'emoji', 'board', 'prod', 'checks', 'slider', 'stamp', 'comment', 'steps', 'profile', 'notif',
         'counter', 'confetti', 'quiz', 'chat', 'compare', 'strike', 'ticker', 'poll', 'letterbox', 'scratch'}
PRODUCTS = ['pink', 'grey', 'purple', 'blue']

RULES = """You write ONE Instagram Reel script (9:16, 40-60 seconds) for the Koolex Creators program (Version B), in the exact JSON format shown.

THE GOAL: as many people as possible comment STORE (then buy Koolhug, make content and earn). The reel must be made to go VIRAL.
THE OFFER (explain it clearly in your own fresh words; the store + earning on every sale + Koolex handling the hard work are a must, the rest when it fits):
- Anyone with a public Instagram account (even someone who has never posted, a student, a homemaker, a meme page, an existing creator) can get their OWN online store with their name on it, selling Koolhug (a soft plush hug companion with a warm hot-water bottle inside).
- They choose the balance between their followers' discount and their own earnings, and earn on every sale from their store.
- Koolex handles payments, shipping and customer support. They only make content.
- Selection: only a limited set of people is taken in. You may say it is invite-only, limited spots, a limited batch, or that the team picks people whose content they like, or leave it out. Don't use the same wording reel after reel.
- CTA (last scene): comment the word STORE on the reel, then the team DMs them. Word the CTA differently every time (a dare, a challenge, a secret code, a reward, FOMO...), but the word STORE must appear in CAPITALS in the last line's cap, and the last scene must have a "comment" item with word "STORE".

HARD RULES:
- Never mention refunds or money back. Never show any rupee amount, ₹ sign, commission %, or guaranteed earnings.
- Never talk about follower counts at all (no "kam followers", "chhote creators", "followers kitne bhi ho"). Never show real brands, apps or people.
- Never invent features: no global/international shipping, no 24/7, no free product, no guaranteed sales. Only the offer above.
- Never call other brands, barter deals or collabs a scam, fraud or exploitation; poke fun lightly, no accusations.
- A character may tell the story as a POV / imagined skit ('POV:', 'socho agar...'), but never present it as a real person's real results. No fake testimonials. Generic sample names for stores are fine ("Riya's Store", "Kavya's Store").
- Hinglish. Each line: "say" = the spoken line in Devanagari Hindi (English words may be written in Devanagari) for the voice engine; "cap" = the same line in Roman Hinglish for subtitles (*word* = pink highlight in on-screen text only, never in cap).
- 10 to 16 lines. Each line under 110 Devanagari characters. Short, punchy, spoken style.
- The FIRST line is a scroll-stopping hook (a question, a bold claim, a relatable pain, a format setup).
- Think like India's No.1 viral reel editor. Ask yourself while writing: would people stop scrolling, watch till the end, share it, tag a friend, and comment STORE? Use real virality levers: a relatable pain, a surprising twist, humour, curiosity gaps, FOMO, a 'tag that friend' moment, desi family/college/office life, trends and formats (POV, parodies, mock news, quizzes, chats, countdowns, challenges, rituals, comparisons, storytimes...).

CLARITY FIRST (Jatin loved these two scripts because everything was super clear):
Model script A: "Influencers, ek sawaal. | Aapki ek reel se brand ne laakhon kamaaye... | Aur badle mein aapko kya mila? | Thank you so much! Reel bahut achhi perform hui. | Product aap rakh lijiye. | Bas? Ek free product? | Ek second ruko... socho. | Logon ne brand dekhkar nahi khareeda tha. | Aap par bharosa karke. | Aur ye baat brands kabhi nahi chahenge ki aapko pata chale... | Ki ye bharosa, ek business hai. Aapka business. | Toh kisi aur ki dukaan kyun chalao? | Koolex ke saath aapko milta hai aapka apna online store, aapke naam se. | Followers ko kitna discount dena hai, aap decide karo. Aapki kamaai kitni hogi, aap decide karo. | Aur har sale par... aap kamaate ho. | Payment, shipping, customer support, sab Koolex sambhaalega. | Aapko bas wahi karna hai... content banana. | (who can join + CTA)"
Model script B: "Aapki wajah se sale hoti hai. | Lekin credit kise milta hai? | Aap ek product recommend karte hain. | Aapke followers aapse poochte hain. | Woh aapki baat par trust karke khareedte hain. | Lekin poora fayda... brand ko. | Ab imagine kijiye, agar wahi followers aapke apne store se khareedein. | Jahan store aapke naam se ho. | Aur apni earning bhi aap khud choose karein. | Har sale... aapke store se... aapki earning. | Payments, shipping aur customer support, sab Koolex sambhalega. | Aap bas apna content banaiye. | Humein aapki creativity dekhni hai. | Bas Instagram account public hona chahiye. | Comment STORE. Hamari team aapko personally DM karegi, poori details ke saath."
Why they work: a relatable story first (the problem the creator feels), a clear turn ("ab imagine kijiye" / "ek second socho"), then the offer explained ONE idea per line in plain everyday Hinglish, each benefit its own beat, then who can join, then a simple CTA. A viewer who never heard of Koolex understands everything.
Copy that clarity and that arc, but NOT those exact lines or their concept: every reel needs its own new idea, hook, story and wording.

SCENES (Pop visual style: bold solid colour backgrounds, black-outlined stickers):
- 8 to 14 scenes (a new visual every 2-4 seconds). Each scene lists the line indexes it covers ("lines": [i, ...]); all lines must be covered exactly once, in order.
- Each scene: "bg" one of %(bgs)s, optional "enter" one of pop|slide|zoom|up, and 3-5 "items" (fill the screen: a title + a UI element + an emoji or the product).
- Item kinds and their fields (do not invent others; y/x positions are set automatically, so leave them out):
  title {text, size 80-150, color?}   tag {text, size 44-80, bg, fg, rot}   stk {text, size 40-70, bg, fg?, rot}
  emoji {e (one emoji), size 200-340}  board {handle e.g. "koolex.in/riya", html: store label div, h 560-700}  prod {c: pink|grey|purple|blue}
  notif {e, text, sub}  checks {title?, rows: [{text, at}]}  slider {left, right, note, move_at}  stamp {text with \\n, bg, rot, w 280-380}
  comment {word: "STORE"}  steps {list: [3 short strings], ats: [3 times]}  chat {name, sub, avatar, msgs: [{t, me?, at}], seen_at?}
  compare {left: {title, rows}, right: {title, rows}, right_at}  strike {text, strike_at}  quiz {q, opts: [2], opt_ats, answer, reveal_at}
  poll {q, opts: [2], pcts: [a, b], vote_at}  counter {from, to, suffix, size}  confetti {}  ticker {text}  letterbox {}  scratch {prize, cover, scratch_at, h}
- Times ("at", "move_at", "strike_at", ...): -1 = visible when the scene starts; a number = seconds after the scene's first line starts;
  "p2" = when the scene's 2nd line starts; "p1+1.5" = 1.5 s after the 1st line starts. Make visuals land on the words they show.
- The first scene's items should use "at": -1 so the cover frame already shows the hook.
- Show the real product (a "prod" item) in at least one scene, usually inside a "board" store scene (board then prod items right after it).
- Keep on-screen text short (2-6 words). On dark/stage/night/chalk/red/purple/blue backgrounds give titles "color": "#fff".
Return ONLY the JSON object with keys: concept, hook, lines, scenes, caption.
caption = Instagram caption in Roman Hinglish: hook line, one comment-bait question, 5 hashtags (always include #koolex), last line ends with the STORE CTA.
"""


def load_state():
    try:
        return json.load(open(STATE))
    except Exception:
        nums = [int(re.match(r'C(\d+)', os.path.basename(f)).group(1)) for f in glob.glob(os.path.join(ROOT, 'creators', 'C*.json'))]
        return {'next': max(nums or [22]) + 1, 'concepts': [], 'done': []}


def past_concepts(state):
    out = list(state.get('concepts', []))
    for f in sorted(glob.glob(os.path.join(ROOT, 'creators', 'C*.json'))):
        try:
            out.append(json.load(open(f)).get('concept', ''))
        except Exception:
            pass
    return [c for c in out if c][-80:]


def examples():
    pool = ['C36_screen_time.json', 'C37_kahan_se_liya.json', 'C38_month_end.json', 'C39_interview.json',
            'C40_kitty_gang.json', 'C41_excuses.json', 'C42_barter_deal.json']
    picks = random.sample(pool, 3)
    out = []
    for p in picks:
        try:
            d = json.load(open(os.path.join(ROOT, 'creators', p)))
            for sc in d['scenes']:
                for it in sc['items']:
                    for k in ('x', 'y'):
                        it.pop(k, None)
            out.append(json.dumps({k: d[k] for k in ('concept', 'lines', 'scenes', 'caption')}, ensure_ascii=False))
        except Exception:
            pass
    return out


def pick_models(key, want='text'):
    """newest available models, best first: pro, then flash, then flash-lite (no image/tts/embedding ones)"""
    try:
        r = urllib.request.urlopen(f'https://generativelanguage.googleapis.com/v1beta/models?pageSize=200&key={key}', timeout=60)
        ms = [m for m in json.loads(r.read()).get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
    except Exception as e:
        print('model list error', e, flush=True)
        return MODELS
    def score(m):
        n = m['name'].split('/')[-1]
        if not n.startswith('gemini') or re.search(r'image|tts|embed|audio|live|robotics|computer|thinking-exp|nano', n):
            return None
        v = re.search(r'gemini-(\d+(?:\.\d+)?)', n)
        ver = float(v.group(1)) if v else 0
        tier = 3 if '-flash' in n and 'lite' not in n else 1 if 'lite' in n else 2   # free keys get flash, not pro
        stable = 0 if re.search(r'preview|exp', n) else 1
        return (tier, ver, stable, n)
    ranked = sorted((x for x in (score(m) for m in ms) if x), reverse=True)
    names = [x[3] for x in ranked][:8]
    print('models:', names, flush=True)
    return names or MODELS


_MODELS = []


def all_keys():
    ks = [os.environ.get('GEMINI_API_KEY')] + [os.environ.get(f'GEMINI_API_KEY_{i}') for i in range(1, 6)] + [os.environ.get(f'GEMINI_API_KEY{i}') for i in range(1, 6)]
    out = []
    for k in ks:
        if k and k not in out:
            out.append(k)
    return out


_DEAD = set()


def gemini(prompt, key=None):
    last = None
    for key in all_keys():
        if key in _DEAD:
            continue
        txt, last, quota = _gemini_one(prompt, key)
        if txt is not None:
            return txt
        if quota:
            _DEAD.add(key)                 # this key is out of free quota today: use the next one
            print('key out of quota, trying next key', flush=True)
    raise RuntimeError('Gemini failed: ' + str(last))


def _gemini_one(prompt, key):
    last, quota = None, 0
    if not _MODELS:
        _MODELS.extend(pick_models(key))
    print(time.strftime('%H:%M:%S'), 'asking gemini', flush=True)
    for model in _MODELS[:5]:
        url = f'https://generativelanguage.googleapis.com/v1beta/models/{model.strip()}:generateContent?key={key}'
        body = {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}],
                'generationConfig': {'temperature': 1.0, 'responseMimeType': 'application/json', 'maxOutputTokens': 16000}}
        for attempt in range(2):
            try:
                r = urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode(),
                                                                  headers={'Content-Type': 'application/json'}), timeout=150)
                d = json.loads(r.read())
                txt = ''.join(p.get('text', '') for p in d['candidates'][0]['content']['parts'])
                print('model', model, flush=True)
                return txt, None, False
            except urllib.error.HTTPError as e:
                last = f'{model}: {e.code} {e.read()[:300]}'
                print('gemini', last, flush=True)
                if e.code == 503 and attempt == 0:
                    time.sleep(10)
                    continue
                quota += e.code == 429
                break                      # 404 / 429 quota: try the next model
            except Exception as e:
                last = f'{model}: {e}'
                print('gemini', last, flush=True)
                time.sleep(5)
    return None, last, quota >= 2


def check(d):
    """return a list of problems (empty = ok)"""
    bad = []
    L = d.get('lines') or []
    if not 9 <= len(L) <= 17:
        bad.append('need 10-16 lines')
    alltxt = ' '.join(l.get('say', '') + ' ' + l.get('cap', '') for l in L) + ' ' + json.dumps(d.get('scenes', []), ensure_ascii=False)
    caps = ' '.join(l.get('cap', '') for l in L).lower()
    if re.search(r'₹|rupe|rs\.? ?\d|\d+ ?%(?! *$)|refund|money back|paise wapas|पैसे वापस|रिफंड', alltxt, re.I) and not re.search(r'pcts', alltxt):
        bad.append('no money amounts, %, refunds')
    if re.search(r'kam followers|low follow|chhote creator|small creator|follower count|followers? (zaroori|matter|kitne)|कम फॉलोअर्स', alltxt, re.I):
        bad.append('do not mention follower counts')
    for need, pat in (('store', r'store|dukaan'), ('earning', r'earn|kamaa?i|kamao|kamate'),
                      ('Koolex handles shipping/payments/support', r'shipping|payment|delivery|support')):
        if not re.search(pat, caps):
            bad.append('must mention ' + need)
    if not L or 'STORE' not in L[-1].get('cap', '') and 'STORE' not in (L[-2].get('cap', '') if len(L) > 1 else ''):
        bad.append('last line must contain STORE in capitals')
    for l in L:
        if not l.get('say') or not l.get('cap'):
            bad.append('every line needs say and cap')
            break
        if not re.search(r'[\u0900-\u097f]', l['say']):
            bad.append('say must be Devanagari')
            break
    S = d.get('scenes') or []
    cov = [i for sc in S for i in sc.get('lines', [])]
    if cov != list(range(len(L))):
        bad.append('scenes must cover lines 0..n-1 once, in order')
    if not any(it.get('k') == 'comment' for it in (S[-1].get('items', []) if S else [])):
        bad.append('last scene needs a comment item with word STORE')
    if re.search(r'global|international|worldwide|24 ?/ ?7|24x7|guarantee', alltxt, re.I):
        bad.append('do not invent features (global shipping, 24/7, guarantees)')
    if re.search(r'india ka pehla|india.s first|भारत का पहला|इंडिया का पहला', alltxt, re.I):
        bad.append('no unprovable claims (India ka pehla)')
    if not any(it.get('k') == 'prod' for sc in S for it in sc.get('items', [])):
        bad.append('show the real product (prod item) at least once')
    return bad


def clean(d):
    """drop anything the engine can't draw, fill defaults"""
    for sc in d['scenes']:
        if sc.get('bg') not in BGS:
            sc['bg'] = random.choice(BGS[:9])
        if sc.get('enter') not in (None, 'pop', 'slide', 'zoom', 'up'):
            sc.pop('enter')
        items = []
        for it in sc.get('items', []):
            k = it.get('k')
            if k not in KINDS:
                continue
            need = {'title': 'text', 'tag': 'text', 'stk': 'text', 'emoji': 'e', 'stamp': 'text', 'strike': 'text', 'notif': 'text',
                    'quiz': 'q', 'poll': 'q', 'chat': 'msgs', 'compare': 'left', 'checks': 'rows', 'steps': 'list', 'counter': 'to',
                    'scratch': 'prize', 'ticker': 'text'}.get(k)
            if need and not it.get(need):
                continue
            if k == 'prod' and it.get('c') not in PRODUCTS:
                it['c'] = random.choice(PRODUCTS)
            if k == 'comment':
                it['word'] = 'STORE'
            if k == 'board':
                nm = re.sub(r"'s.*$", '', re.sub(r'<[^>]+>', ' ', it.get('html', '')).strip()).split()
                nm = [w for w in nm if re.search(r'[A-Za-z]', w)]      # an emoji is not a name
                nm = (nm[-1] if nm else 'Your')[:9]
                fs = 60 if len(nm) <= 6 else 50
                it['html'] = (f"<div style='margin:26px auto 0;width:580px;text-align:center;font-weight:900;font-size:{fs}px;background:#ff5c93;"
                              f"color:#fff;border:6px solid #111;border-radius:22px;padding:10px'>{'Aapka' if nm == 'Your' else nm + chr(39) + 's'} Store 🛍️</div>")
            if False:
                it['html'] = ("<div style='margin:26px auto 0;width:560px;text-align:center;font-weight:900;font-size:58px;background:#ff5c93;"
                              "color:#fff;border:6px solid #111;border-radius:22px;padding:10px'>Your Store 🛍️</div>")
            if k == 'poll' and len(it.get('pcts', [])) != len(it.get('opts', [])):
                it['pcts'] = [88, 12][:len(it['opts'])]
            if k == 'steps' and it.get('ats') and len(it['ats']) != len(it['list']):
                it.pop('ats')
            if k == 'quiz' and it.get('opt_ats') and len(it['opt_ats']) != len(it['opts']):
                it.pop('opt_ats')
            if k == 'counter':
                try:
                    it['to'] = int(it['to']); it['from'] = int(it.get('from', 0))
                except Exception:
                    continue
            items.append(it)
        sc['items'] = items
    for sc in d['scenes']:
        its = sc['items']
        for i, it in enumerate(its):              # a store board always shows the real product inside
            if it['k'] == 'board' and not (i + 1 < len(its) and its[i + 1]['k'] == 'prod'):
                its.insert(i + 1, {'k': 'prod', 'c': random.choice(PRODUCTS), 'at': it.get('at', -1)})
                break
        for it in its:                            # the main picture is there from the start: no empty screens
            if it['k'] in ('title', 'tag', 'emoji', 'board', 'prod') and isinstance(it.get('at'), (int, float)) and it['at'] > .4:
                it['at'] = .2
    for l in d['lines']:
        l['cap'] = l['cap'].replace('*', '').replace('_', ' ').strip()
    for sc in d['scenes']:
        for it in sc['items']:
            if it['k'] == 'stamp' and len(it.get('text', '').replace('\\n', '')) > 16:
                it.update(k='tag', text=it['text'].replace('\\n', ' '), size=54, bg=it.get('bg', '#ffd43b'), fg='#111')
    # first scene: everything visible on the cover frame
    for it in d['scenes'][0]['items']:
        if it['k'] in ('title', 'tag', 'emoji', 'stk'):
            it['at'] = -1
    return d


def slug(s):
    w = re.findall(r'[A-Za-z]+', s.title())
    return ''.join(w[:3]) or 'Reel'


AUDIENCES = [
    'people who have never posted a reel but dream of earning from their phone',
    'college students who want their own pocket money',
    'homemakers who want an income of their own',
    'creators who keep doing free collabs and barter deals',
    'meme pages and fan pages',
    'girls who love cute, cosy, aesthetic things',
    'office workers looking for a side hustle',
    'small-town creators who think big opportunities are only for metro cities',
    'friends who always send each other reels (tag-a-friend energy)',
    'people who love gifting and shopping',
    'aspiring creators who think they need fancy cameras and editing skills',
    'existing creators who feel their content earns money for everyone except them',
]


def jcall(prompt, key):
    for _ in range(3):
        txt = gemini(prompt, key)
        try:
            d = json.loads(re.sub(r'^```(json)?|```$', '', txt.strip()))
            return d[0] if isinstance(d, list) else d
        except Exception:
            prompt += '\n\nReturn only valid JSON.'
    raise RuntimeError('no JSON')


def new_family(st, key):
    """brainstorm many concepts for the next audience, keep the most viral one"""
    fams = st.setdefault('families', [])
    aud = AUDIENCES[len(fams) % len(AUDIENCES)]
    past = [f['title'] + ': ' + f['idea'] for f in fams][-60:] + past_concepts(st)[-30:]
    d = jcall(f"""You are the creative head of India's most viral reel studio. Brand: Koolex. Offer: anyone with a public Instagram
account can get their own online store with their name on it, selling Koolhug (a soft plush hug companion with a warm hot-water
bottle inside); they choose their followers' discount vs their own earning and earn on every sale; Koolex handles payments,
shipping and support; a limited set of people is selected. Goal: millions of views and thousands of people commenting STORE.
Target audience for this concept: {aud}.
Brainstorm 12 wildly different reel concepts (storyline + format + emotional/funny angle) that could hit 10 million views with this
audience. Be aggressive and original: desi life, family, college, office, relationships, trends, parodies, POVs, twists, games,
challenges, confessions, experiments... Never about follower counts, no money amounts, no fake testimonials, no real brands or people.
Score each 1-10 for: stops the scroll, watched till the end, shared/tagged, makes people comment STORE.
Avoid anything close to these past concepts:\n- """ + '\n- '.join(past) + """
Return JSON {"concepts": [{"title": "...", "audience": "...", "idea": "2-3 sentences", "why_viral": "...", "score": 0-10}]}""", key)
    best = max(d['concepts'], key=lambda c: float(c.get('score', 0)))
    fam = {'id': f"F{len(fams) + 1:03d}", 'title': best['title'], 'audience': best.get('audience', aud), 'idea': best['idea'],
           'why_viral': best.get('why_viral', ''), 'want': random.choice([3, 3, 4]), 'variants': []}
    fams.append(fam)
    print('new concept family:', fam['id'], fam['title'], flush=True)
    return fam


def critic(d, key):
    """second opinion: score the script, return (ok, feedback)"""
    try:
        r = jcall("""Be a harsh viral-reel critic for Indian Instagram. Rate this reel script 1-10 on: hook (first 2 seconds stop the scroll),
watch (people watch till the end), share (people share or tag friends), clarity (a stranger fully understands the offer),
cta (people will actually comment STORE). Give the single most important fix.
Return JSON {"hook":n,"watch":n,"share":n,"clarity":n,"cta":n,"fix":"..."}.
Script lines: """ + ' | '.join(l['cap'] for l in d['lines']), key)
        scores = [float(r.get(k, 10)) for k in ('hook', 'watch', 'share', 'clarity', 'cta')]
        print('critic:', r, flush=True)
        return min(scores) >= 7.5, r.get('fix', ''), r
    except Exception as e:
        print('critic error', e, flush=True)
        return True, '', {}


def write(n=None):
    key = (all_keys() or [None])[0]
    if not key:
        raise SystemExit('Add GEMINI_API_KEY in the repo secrets.')
    st = load_state()
    num = int(n or st['next'])
    if num % 2:                            # every second reel: Jatin talks straight to the viewer
        import founder_writer
        return founder_writer.write(st, num, key)
    fams = st.setdefault('families', [])
    fam = fams[-1] if fams and len(fams[-1]['variants']) < fams[-1].get('want', 3) else new_family(st, key)
    k = len(fam['variants']) + 1
    ex = examples()
    brief = (f"\n\nCONCEPT FAMILY {fam['id']}: {fam['title']}\nAudience: {fam['audience']}\nIdea: {fam['idea']}\nWhy it can go viral: {fam['why_viral']}\n"
             f"This is variant {k} of {fam.get('want', 3)} of this concept. Speak directly to this audience.")
    if fam['variants']:
        brief += ("\nEarlier variants of this concept (DO NOT repeat their hook, storyline, wording, format details, selection line or CTA; "
                  "keep only the core idea and try a clearly different way of telling it):\n- " +
                  '\n- '.join(f"hook: {v['hook']} | cta: {v['cta']} | story: {v['story']}" for v in fam['variants']))
    prompt = (RULES.replace('%(bgs)s', '|'.join(BGS)) + brief +
              '\n\nEXAMPLES of the exact JSON format (copy the format, NOT the ideas):\n' + '\n\n'.join(ex) +
              f'\n\nNow write reel number C{num}.')
    fb, best = '', None
    for attempt in range(5):
        try:
            d = jcall(prompt + fb, key)
        except Exception as e:
            fb = ''
            continue
        probs = check(d)
        if probs:
            print('rejected:', probs, flush=True)
            fb = '\n\nYour last script broke these rules, fix them: ' + '; '.join(probs) + '\nPrevious script:\n' + json.dumps(d, ensure_ascii=False)[:6000]
            continue
        ok, fix, sc = critic(d, key)
        best = d
        if not ok and attempt < 2:
            fb = ('\n\nA viral-reel critic scored your last script ' + json.dumps(sc) + '. Make it much stronger. Most important fix: ' + fix +
                  '\nPrevious script:\n' + json.dumps(d, ensure_ascii=False)[:6000])
            continue
        break
    if not best:
        raise SystemExit('could not get a valid script')
    d = autolayout.layout(clean(best))
    name = f'C{num}-' + slug(d.get('concept', fam['title']))
    d.update({'id': f'C{num}', 'name': name, 'engine': 'pop', 'seed': num * 101, 'end_hold': 2.6, 'family': fam['id'], 'variant': k,
              'music': MUSIC[num % len(MUSIC)],
              'voice': {'speaker': VOICES[num % len(VOICES)], 'pace': 1.2, 'pitch': 0, 'models': 'bulbul:v3'}})
    path = os.path.join(ROOT, 'creators', f'C{num}_{name.split("-", 1)[1].lower()}.json')
    json.dump(d, open(path, 'w'), ensure_ascii=False, indent=1)
    fam['variants'].append({'reel': name, 'hook': d['lines'][0]['cap'], 'cta': d['lines'][-1]['cap'],
                            'story': d.get('concept', '')[:200]})
    st['next'] = num + 1
    st.setdefault('concepts', []).append(d.get('concept', ''))
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, 'w'), ensure_ascii=False, indent=1)
    log = os.path.join(ROOT, 'state', 'reel_log.csv')
    new = not os.path.exists(log)
    with open(log, 'a', encoding='utf-8') as f:
        if new:
            f.write('reel,concept_family,variant,audience,hook,cta\n')
        q = lambda x: '"' + str(x).replace('"', "'") + '"'
        f.write(','.join(map(q, [name, fam['id'] + ' ' + fam['title'], k, fam['audience'], d['lines'][0]['cap'], d['lines'][-1]['cap']])) + '\n')
    print(path)
    return path


if __name__ == '__main__':
    write(sys.argv[1] if len(sys.argv) > 1 else None)
