"""When the hand-written bank is empty: Gemini writes a new film for the 3D engine. Hard checks + a harsh critic; weak scripts never get filmed."""
import glob, json, os, re, sys
import voice as v
HERE = os.path.dirname(os.path.abspath(__file__))
ACT = {'shop': 'open crowd leave sign flip', 'phone': 'reel likes dm order store heart comment', 'parcel': 'open close', 'road': 'drive reverse', 'bubbles': 'one many', 'trio': 'show', 'hero': 'drop', 'store': 'type', 'studio': 'rec lights talk happy sad likes', 'scale': 'weigh thanks balance', 'cake': 'slice take give', 'pitch': 'hit cheer score', 'door': 'knock open plate', 'two': 'a b shock', 'hand': 'wave down1 down2 down3 down4 thumb'}
CAM = {'shop': 'front wide sign low side', 'phone': 'front close wide left low', 'parcel': 'front close top left', 'road': 'front track top', 'bubbles': 'front close wide low', 'trio': 'front left close', 'hero': 'front left close', 'store': 'front low', 'studio': 'front close left low', 'scale': 'front left right low', 'cake': 'front close left low', 'pitch': 'front board low close', 'door': 'front plate left low', 'two': 'front a b wide', 'hand': 'front close left low'}
RULES = """You write 35-45 second animated Instagram reels for Koolex Creators in Hinglish. Koolex builds a creator an online store in the creator's own name that sells Koolhug
(a soft plush hug buddy with a hot water bottle). The creator earns on every sale. Koolex handles payment, delivery and customer support. Needed: a public Instagram account.
VOICE: respectful "aap", warm, like a thoughtful friend. Never bossy, never salesy, no "mujhe creators chahiye". One strong metaphor or story idea carries the WHOLE film
(like: "you already run a shop, but the board has someone else's name"). The viewer must feel something true about their own life before Koolex is named (after 55% of the film).
RULES: no rupee amounts, %, refunds, guarantees, "free", follower counts, invite-only, scam talk, real brands except Instagram, invented results or testimonials. 9-13 short lines.
Line 1: a curiosity hook under 9 words. Last line invites to comment STORE (STORE in capitals in cap).
"say" = Devanagari (English words in Devanagari too, commas and ... where a person would breathe), "cap" = same words in Roman, "tone" = 2-6 English words directing that line.
SHOTS: one per line in order. set + do(actions) + cam:
"""


def check(d):
    bad, L, S = [], d.get('lines') or [], d.get('shots') or []
    if not 9 <= len(L) <= 13: bad.append('9-13 lines')
    if any(not l.get('cap') or not re.search('[\u0900-\u097f]', l.get('say', '')) or len(l['cap']) > 95 for l in L): bad.append('each line needs say (Devanagari), cap (Roman, under 95 letters), tone')
    if L and 'STORE' not in L[-1].get('cap', ''): bad.append('last line must say STORE')
    m = re.search(r'₹|rupe|\d ?%|refund|guarant|\bfree\b|invite|follower|scam|फ्री|रिफंड|गारंटी|फॉलोअर|crore|lakh', json.dumps([L, S], ensure_ascii=False), re.I)
    if m: bad.append('banned: ' + m.group(0))
    if [i for s in S for i in s.get('lines', [])] != list(range(len(L))): bad.append('shots must cover every line once in order')
    for s in S:
        if s.get('set') not in ACT: bad.append(f"unknown set {s.get('set')}"); continue
        for a in s.get('do') or []:
            if str(a).split('@')[0] not in ACT[s['set']].split(): bad.append(f"{s['set']} cannot do {a}")
        if s.get('cam') not in CAM[s['set']].split(): bad.append(f"{s['set']} has no cam {s.get('cam')}")
    if S and (S[-1].get('set') != 'store' or not any(s.get('set') == 'trio' for s in S) or len({s.get('set') for s in S}) < 4): bad.append('end on set store (do type), include trio, use 4+ sets')
    if S and S[0].get('set') in ('trio', 'store', 'hero'): bad.append('open on a story set')
    return bad


def write(st):
    bank = [json.load(open(f)) for f in sorted(glob.glob(HERE + '/scripts/*.json'))]; n = max(int(re.sub(r'\D', '', b['id']) or 0) for b in bank) + 1; key = v.aw.all_keys()[0]; ex = [b for b in bank if not b.get('ai')][:3]
    menu = '\n'.join(f'- {k}: do {ACT[k]} | cam {CAM[k]}' for k in ACT) + '\nshop also takes sign, sign2 (max 18 letters; flip turns sign into sign2) and o:{"open":1} to start open; crowd must come before leave. phone dm takes msgs:[{t,me,at}] (max 16 letters a row, \\n for a new row), store takes name, order takes count and clock, reel takes color. pitch and door take sign and sign2 (score / plate flips it). two takes text (bubble, max 16 letters) with do a or b = who speaks. bubbles takes text and texts[] (max 17 letters). parcel takes label, color. action@seconds delays an action. id makes a second copy of a set.'
    fb = ''
    for _ in range(8):
        d = v.aw.jcall(RULES + menu + '\n\nUSED IDEAS (yours must be clearly different):\n- ' + '\n- '.join(' '.join(l['cap'] for l in b['lines'][:4]) for b in bank) + '\n\nEXAMPLES of the quality and format:\n' + '\n'.join(json.dumps({k: b[k] for k in ('style', 'lines', 'shots', 'caption')}, ensure_ascii=False) for b in ex) + '\n\nThink of 10 ideas, silently pick the one people would send to a creator friend. Return JSON {title (2 words), theme (night|peach|mint|lilac|dusk), mood (night|warm|play|bright), style, lines, shots, caption}.' + fb, key)
        bad = check(d)
        if not bad:
            c = v.aw.jcall('You are the harshest reel critic in India. Rate 1-10: hook, idea (fresh, true), emotion, respect (never bossy), clarity, natural (sounds spoken, not written). JSON {"hook":n,"idea":n,"emotion":n,"respect":n,"clarity":n,"natural":n,"fix":"..."}\n' + '\n'.join(l['cap'] for l in d['lines']), key); print('critic', c, flush=True)
            if min(float(c.get(k, 0)) for k in ('hook', 'idea', 'emotion', 'respect', 'clarity', 'natural')) >= 7: break
            bad = ['critic: ' + str(c.get('fix'))]
        print('again:', bad, flush=True); fb = '\n\nYour last try needs: ' + '; '.join(bad) + '\n' + json.dumps(d, ensure_ascii=False)[:5000]
    else: raise SystemExit('no script reached the bar today')
    d.update(id=f'P{n:02d}', name=f"P{n:02d}-" + '-'.join(re.findall('[A-Za-z]+', d.get('title', 'Reel'))[:3]), hold=2.6, ai=1); p = f"{HERE}/scripts/{d['name']}.json"; json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1); return p
