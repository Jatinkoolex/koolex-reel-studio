"""Writes the "Hi, main Jatin" founder reels with Gemini (engine: founder.py). Called by autowriter.write() for every second reel."""
import json, os, re
import autowriter as aw

ANGLES = [
    'exactly which 3 kinds of creators Jatin wants to work with (choose 3 fresh, specific kinds)',
    'exactly which 3 kinds of people should NOT apply, said with a smile, then who should',
    'Jatin answers the 3 doubts people have before joining (kya karna hoga? shipping kaun karega? store kiska hoga?)',
    'Jatin shows what the creator does and what Koolex does, side by side, in plain words',
    'Jatin explains the program to someone who has never heard of Koolex, as simply as possible',
    'Jatin talks to only one kind of person (homemakers, students, couples, artists, gifting pages... pick one)',
    'Jatin says the 3 kinds of reels he would love to see made with Koolhug (choose 3 fresh ideas)',
]
TYPES = {'hello', 'product', 'inside', 'count', 'who', 'ask', 'store', 'sale', 'handle', 'you', 'cta'}
MUST = {'hello', 'product', 'store', 'sale', 'handle', 'cta'}
RULES = r"""You write ONE Instagram Reel (30-45 seconds) in which Jatin, founder of Koolex, talks straight to the viewer.
He says upfront who he is, what Koolex sells and which people he is looking for. Honest, warm, direct, like talking to one friend. No drama, no skit, no hype.
FACTS (use nothing else; invent nothing about Jatin, his life or any results): Koolex is his brand. Koolhug is a soft plush hug buddy that comes with a hot
water bottle, in pink, blue, lavender and grey. A creator gets an online store with their own name on it that sells Koolhug, chooses the balance between
followers' discount and own earning, and earns on every sale from it. Koolex handles payment, shipping and customer support. Needed: a public Instagram account.
RULES: no rupee amounts, no %, refunds, guarantees, free product, "India ka pehla", real brands, follower counts, scam/fraud talk or "invite-only".
Hinglish. 11-14 lines, one idea per line, each under 80 characters, words people really speak. "say" = Devanagari, "cap" = the same line in Roman Hinglish.
Line 1 = "Hi, main Jatin" plus one strong reason to keep watching (max 9 words). The last line asks to comment STORE (capitals in cap), in fresh words.
SCENES: exactly one per line, in order. Each has "type", "lines": [i] and "big" (2-5 words matching what is said, max 2 rows split by \n, max 16 letters a row,
ONE key word in [brackets]). Types: hello (first; 3 short rows allowed) | product | inside (the bottle) | count {num} (before a list of that many)
| who {n: 1..3, e: [3 emoji]} (a list item) | ask (a question) | store (their named store) | sale (earning) | handle {rows: [[emoji, word] x3]}
| you {e: emoji} (what they do) | cta (last; "steps": 3 strings, max 22 letters each). Must include hello, product, store, sale, handle, cta.
Return ONLY JSON: concept, lines, scenes, caption (Roman Hinglish: hook, one question, 5 hashtags with #koolex, last line asks to comment STORE)."""
BANNED = re.compile(r'₹|rupe|\d ?%|refund|money back|guarant|\bfree\b|scam|fraud|invite|follower count|kam followers|india ka pehla|फ्री|रिफंड|गारंटी|भारत का पहला', re.I)


def check(d):
    bad = []
    L, S = d.get('lines') or [], d.get('scenes') or []
    if not 10 <= len(L) <= 15:
        bad.append('need 11-14 lines')
    if any(not l.get('cap') or not re.search('[\u0900-\u097f]', l.get('say', '')) for l in L):
        bad.append('every line needs say (Devanagari) and cap (Roman)')
    elif L and ('jatin' not in L[0]['cap'].lower() or 'STORE' not in L[-1]['cap']):
        bad.append('line 1 must introduce Jatin and the last line must say STORE')
    m = BANNED.search(json.dumps([L, S, d.get('caption', '')], ensure_ascii=False))
    if m:
        bad.append('banned word or claim: ' + m.group(0))
    if [i for s in S for i in s.get('lines', [])] != list(range(len(L))):
        bad.append('scenes must cover every line once, in order')
    ty = [s.get('type') for s in S]
    if set(ty) - TYPES or not MUST <= set(ty) or ty[:1] != ['hello'] or ty[-1:] != ['cta']:
        bad.append('wrong scene types')
    for s in S:
        rows = str(s.get('big', '')).split('\n')
        if not s.get('big') or len(rows) > (3 if s.get('type') == 'hello' else 2) or max(len(re.sub(r'[\[\]]', '', x)) for x in rows) > 18:
            bad.append('"big" too long: ' + str(s.get('big')))
        if s.get('type') == 'who' and not (isinstance(s.get('e'), list) and len(s['e']) >= 3 and str(s.get('n', '')) in ('1', '2', '3')):
            bad.append('who needs n 1-3 and e with 3 emoji')
        if s.get('type') == 'handle' and any(not isinstance(x, list) or len(x) != 2 for x in s.get('rows', [])):
            bad.append('handle rows must be [emoji, word]')
    return bad


def write(st, num, key):
    past = st.setdefault('founder', [])
    n = len(past)
    ex = json.load(open(os.path.join(aw.ROOT, 'creators', 'J01_hi_main_jatin.json')))
    prompt = (RULES + '\n\nTHIS REEL: ' + ANGLES[n % len(ANGLES)] + '\nEarlier founder reels (use a different hook, wording and CTA):\n- ' +
              '\n- '.join([f"{ex['lines'][0]['cap']} | {ex['lines'][-1]['cap']}"] + [f"{x['hook']} | {x['cta']}" for x in past[-20:]]) +
              '\n\nEXAMPLE (copy the format and clarity, not the words):\n' + json.dumps({k: ex[k] for k in ('concept', 'lines', 'scenes')}, ensure_ascii=False))
    fb = ''
    for _ in range(6):
        d = aw.jcall(prompt + fb, key)
        bad = check(d)
        if not bad:
            break
        print('rejected:', bad, flush=True)
        fb = '\n\nFix these problems: ' + '; '.join(bad) + '\nPrevious script:\n' + json.dumps(d, ensure_ascii=False)[:5000]
    else:
        raise SystemExit('could not get a valid founder script')
    name = f'C{num}-HiMainJatin{n + 2:02d}'
    d.update({'id': f'C{num}', 'name': name, 'engine': 'founder', 'seed': 101 + n, 'end_hold': 3.0, 'gap': .2,
              'music': [['uke', 100], ['synth', 92], ['lofi', 84]][n % 3], 'voice': ex['voice']})
    path = os.path.join(aw.ROOT, 'creators', f'C{num}_himainjatin.json')
    json.dump(d, open(path, 'w'), ensure_ascii=False, indent=1)
    hook, cta = d['lines'][0]['cap'], d['lines'][-1]['cap']
    past.append({'reel': name, 'hook': hook, 'cta': cta})
    st['next'] = num + 1
    st.setdefault('concepts', []).append(d.get('concept', ''))
    json.dump(st, open(aw.STATE, 'w'), ensure_ascii=False, indent=1)
    q = lambda x: '"' + str(x).replace('"', "'") + '"'
    with open(os.path.join(aw.ROOT, 'state', 'reel_log.csv'), 'a', encoding='utf-8') as f:
        f.write(','.join(map(q, [name, 'FOUNDER ' + ANGLES[n % len(ANGLES)], n + 2, 'direct call', hook, cta])) + '\n')
    print(path)
    return path
