"""Auto-director: turns a timed script into a reel spec (scenes + animations) with no AI.

Every Koolex Creators script follows the same story, so each line is tagged with
its part of the story (hook, store, discount, handled-by-Koolex, CTA ...) by keywords.
Lines are grouped into scenes and each scene is built from tested layouts of the
chosen theme. Variety comes from the theme, layout variants, colours and products.
"""
import json, math, random, re

THEMES = ['keynote', 'infographic', 'phone', 'chalk']
MUSIC = {'keynote': ('cine', 76), 'infographic': ('explainer', 104), 'phone': ('lofi', 82), 'chalk': ('uke', 112)}

# ---------------------------------------------------------------- story parts
RULES = [  # (part, keywords, min position 0..1, max position)
    ('cta', ['comment', 's-t-o-r-e', 'likhiye', 'likho', 'dm kar', 'personally', 'details', 'detail'], .45, 1),
    ('require', ['public'], .35, 1),
    ('invite', ['invite', 'chuninda', 'limited'], .35, 1),
    ('imagine', ['imagine', 'sochiye', 'socho', 'suniye', 'lekin ek minute', 'guess what'], 0, .6),
    ('followers', ['followers kam', 'follower count', 'followers kitne', 'koi problem', 'farak nahi', 'koi baat nahi',
                   'creativity', 'numbers nahi', 'kam hain'], .25, 1),
    ('content', ['content'], .2, 1),
    ('handle', ['payment', 'shipping', 'support', 'sambhal', 'packing', 'delivery', 'website', 'stock', 'manage'], .15, 1),
    ('free', [' free', 'zero', 'rupaya', 'rupees', 'rupye', '₹0', 'investment', 'paisa nahi', 'paise'], 0, 1),
    ('discount', ['discount', 'decide', 'hissa', 'split'], .1, 1),
    ('earn', ['har sale', 'earning', 'kamai', 'kamaai', 'kamaaya', 'shopping', 'khareed'], 0, .85),
    ('store', ['online store', 'apna store', 'khud ka', 'naam se', 'store'], 0, .8),
]
KEYWORDS = ['store', 'sale', 'sales', 'orders', 'order', 'earning', 'followers', 'brand', 'business', 'views', 'free',
            'zero', 'content', 'creativity', 'discount', 'pehchaan', 'reel', 'audience', 'customers', 'imagine', 'invite']
ICONS = [  # (keywords, emoji, label)  first match per keyword group, in spoken order
    (['views', 'व्यूज'], '👀', 'Views'), (['likes', 'लाइक'], '❤️', 'Likes'), (['followers', 'फॉलोअर'], '👥', 'Followers'),
    (['content', 'कंटेंट'], '🎬', 'Content'), (['reel', 'रील'], '🎬', 'Reel'), (['brand', 'ब्रांड'], '🏢', 'Brand'),
    (['earning', 'kamai', 'kamaai', 'kamaaya', 'कमाई', 'कमा'], '💰', 'Earning'), (['orders', 'order'], '🛍️', 'Orders'),
    (['sale', 'sales', 'सेल'], '🛍️', 'Sales'), (['shopping', 'khareed', 'खरीद'], '🛒', 'Shopping'),
    (['store', 'स्टोर'], '🏪', 'Your store'), (['free', 'zero', '₹0', 'फ्री'], '🆓', '₹0'), (['business', 'बिज़नेस'], '💼', 'Business'),
    (['creativity', 'क्रिएटिविटी'], '🎨', 'Creativity'), (['discount', 'डिस्काउंट'], '🎁', 'Discount'),
    (['audience', 'ऑडियंस'], '👥', 'Audience'), (['customers', 'customer'], '🤝', 'Customers'), (['trust'], '🤝', 'Trust'),
    (['pehchaan', 'पहचान'], '✨', 'Pehchaan'), (['paise', 'paisa', 'rupaya', 'investment'], '💸', 'Paisa'),
    (['instagram', 'इंस्टाग्राम'], '📸', 'Instagram'), (['warehouse', 'godown', 'वेयरहाउस'], '🏭', 'Warehouse'),
    (['website', 'वेबसाइट'], '🌐', 'Website'), (['mehnat', 'मेहनत'], '😓', 'Mehnat'), (['lakh', 'rupaye', 'रुपये', 'लाख'], '💰', 'Paisa'),
    (['idea', 'आइडिया'], '💡', 'Idea'), (['gift', 'tohfa'], '🎁', 'Gift'), (['team', 'टीम'], '🤝', 'Team'), (['phone', 'mobile'], '📱', 'Phone'),
    (['sapna', 'dream', 'सपना'], '🌟', 'Dream'), (['link', 'लिंक'], '🔗', 'Link'), (['koolhug', 'कूलहग'], '🧸', 'Koolhug'), (['viral'], '🚀', 'Viral'), (['imagine', 'sochiye', 'सोचिए'], '💭', 'Imagine'),
]


def chips(raw, maxn=3):
    found = []
    for j, l in enumerate(raw):
        low = l.lower()
        hits = []
        for kws, e, lab in ICONS:
            pos = min([low.find(k) for k in kws if low.find(k) >= 0] or [-1])
            if pos >= 0 and lab not in [f[1] for f in found]:
                hits.append((pos, e, lab))
        for pos, e, lab in sorted(hits):
            if len(found) < maxn and lab not in [f[1] for f in found]:
                found.append((e, lab, j))
    return found

FILLER = r'^(aur|toh|to|lekin|matlab|yaani|kyunki|bas|ab|haan|darasal|so)\b[\s,…]*'


def tag_lines(lines):
    n = len(lines)
    tags, prev = [], 'story'
    global MATCHED
    MATCHED = []
    for i, l in enumerate(lines):
        pos = i / max(1, n - 1)
        low = ' ' + l.lower() + ' '
        tag = None
        for part, kws, lo, hi in RULES:
            hits = sum(k in low for k in kws)
            if part == 'handle' and hits < 2 and 'sambhal' not in low and 'manage' not in low:
                continue
            if lo <= pos <= hi and hits:
                tag = part
                break
        if tag == 'store' and re.search(r'\bSTORE\b', l) and pos > .45:
            tag = 'cta'
        MATCHED.append(bool(tag))
        tags.append(tag or prev)
        if tag:
            prev = tag
    # after the CTA: everything else is the ending
    if 'cta' in tags:
        last = max(i for i, t in enumerate(tags) if t == 'cta')
        first = tags.index('cta')
        for i in range(first, last + 1):
            if tags[i] not in ('cta', 'require'):
                tags[i] = 'cta'
        for i in range(last + 1, n):
            if not (tags[i] == 'require' and MATCHED[i]):
                tags[i] = 'outro'
    return tags


def make_scenes(tab):
    lines = [t['text'] for t in tab]
    tags = tag_lines(lines)
    # hook = everything spoken in the first ~4.5 s (at least one line)
    for i, t in enumerate(tab):
        if i == 0 or (t['start'] < 4.5 and i < 4 and tags[i] not in ('cta',)):
            tags[i] = 'hook'
    h = max(i for i, t in enumerate(tags) if t == 'hook')
    for i in range(h + 1, len(tags)):
        if MATCHED[i] or tags[i] in ('cta', 'outro'):
            break
        tags[i] = 'story'
    once = {'imagine', 'store', 'discount', 'handle', 'free', 'require', 'invite', 'earn', 'content', 'followers'}
    seen, prevtag = set(), None
    for i, tg in enumerate(tags):
        if tg in once:
            if tg in seen and tg != prevtag:
                tags[i] = 'story'
            seen.add(tg)
        prevtag = tg
    groups = []
    for i, tg in enumerate(tags):
        if groups and groups[-1]['beat'] == tg:
            groups[-1]['idx'].append(i)
        else:
            groups.append({'beat': tg, 'idx': [i]})

    def dur(g):
        return tab[g['idx'][-1]]['end'] - tab[g['idx'][0]]['start']
    # merge tiny scenes into the previous one
    out, carry = [], []
    for g in groups:
        if carry:
            g = {'beat': g['beat'], 'idx': carry + g['idx']}
            carry = []
        if dur(g) < 1.6 and g['beat'] in ('imagine', 'story') and g is not groups[-1]:
            carry = g['idx']          # short lead-in line: joins the next scene
            continue
        if out and dur(g) < 1.6 and g['beat'] not in ('cta', 'hook', 'outro') and out[-1]['beat'] not in ('cta', 'hook'):
            out[-1]['idx'] += g['idx']
        else:
            out.append(g)
    if carry:
        out[-1]['idx'] += carry
    # split long scenes (not the CTA)
    final = []
    for g in out:
        lim = 14 if g['beat'] == 'cta' else 9.5
        if dur(g) > lim and len(g['idx']) > 1:
            h = len(g['idx']) // 2
            final.append({'beat': g['beat'], 'idx': g['idx'][:h]})
            final.append({'beat': g['beat'] + ('_b' if g['beat'] in ('story', 'outro', 'hook') else ''), 'idx': g['idx'][h:]})
        else:
            final.append(g)
    return final, lines


# ---------------------------------------------------------------- text helpers
def short(t, maxc=44):
    t = re.sub(r'^["“”\'…\s]+|["“”\'\s]+$', '', t).strip()
    t2 = re.sub(FILLER, '', t, flags=re.I).strip()
    if len(t2) > 8:
        t = t2[0].upper() + t2[1:]
    if len(t) <= maxc:
        return t
    for sep in [',', '…', '?', ' — ', ' - ']:
        p = t.split(sep)[0]
        if 12 <= len(p) <= maxc:
            return p.strip() + ('?' if sep == '?' else '…')
    w, o = t.split(), ''
    for x in w:
        if len(o) + len(x) + 1 > maxc:
            break
        o = (o + ' ' + x).strip()
    return o + '…'


def mark(t, style='=='):
    """Highlight one key word."""
    for k in KEYWORDS:
        m = re.search(r'\b(' + k + r')\b', t, re.I)
        if m:
            w = m.group(1)
            return t[:m.start()] + (('==' + w + '==') if style == '==' else ('[' + w + ']')) + t[m.end():]
    return t


def est_h(text, size, width=900):
    rows = 0
    for part in str(text).split('\n'):
        rows += max(1, math.ceil(len(re.sub(r'==|\[|\]', '', part)) * size * .6 / width))
    return rows * size * 1.14


def fit(t, size, maxrows=2, width=900):
    while size > 44 and est_h(t, size, width) > maxrows * size * 1.14:
        size -= 4
    return size


def wrap2(t, w=24):
    if len(t) <= w:
        return t
    words, a = t.split(), ''
    for x in words:
        if len(a) + len(x) + 1 > len(t) / 2 and a:
            break
        a = (a + ' ' + x).strip()
    return a + '\n' + t[len(a):].strip()


def P(i):
    return 'p%d' % (i + 1)


# ---------------------------------------------------------------- themes
class Theme:
    name = 'base'
    hl = '=='

    def __init__(self, rng):
        self.rng = rng
        self.imgs = ['purple', 'pink', 'blue', 'grey']
        rng.shuffle(self.imgs)
        self.k = 0

    def img(self):
        self.k += 1
        return self.imgs[self.k % 4]

    def pick(self, *opts):
        return self.rng.choice(opts)


class Keynote(Theme):
    name = 'keynote'

    def bg(self, beat, i):
        if beat in ('imagine', 'discount', 'handle', 'require', 'cta', 'store'):
            return 'k_white'
        if beat in ('hook', 'earn', 'free', 'content', 'invite'):
            return 'k_black'
        return 'k_black' if i % 2 else 'k_white'

    def text(self, y, lines, dark, align='center'):
        L = [dict(t=t, at=at, size=s, grey=g) for t, at, s, g in lines]
        return {'type': 'kword', 'y': y, 'lines': L, 'dark': dark, 'align': align}, sum(est_h(t, s, 920) + 14 for t, _, s, _ in lines)

    def prod(self, y, w, at, dark, spin=False):
        return {'type': 'hero', 'y': y, 'img': self.img(), 'w': w, 'at': at, 'dark': dark, 'spin': spin}, w * 1.05

    def widget(self, beat, y, ctx):
        n, ln, dark = ctx['n'], ctx['lines'], ctx['dark']
        if beat == 'store':
            return [{'type': 'flipcard', 'y': y, 'at': -0.1, 'flip_at': 'p1+1.4', 'h': 720, 'imgs': [self.imgs[0], self.imgs[1]]}], 740
        if beat == 'discount':
            return [slider(y, n)], 560
        if beat == 'free':
            return [{'type': 'bignum', 'y': y, 'text': '₹0', 'size': 360, 'at': 0.5}], 400
        if beat in ('handle',):
            it = handle_items(ctx['raw'])
            items = [{'icon': ic, 'text': tx, 'at': round(0.3 + j * .5, 2)} for j, (ic, tx) in enumerate(it)] + [{'icon': '✅', 'text': '==Handled.==', 'at': round(0.3 + len(it) * .5, 2)}]
            rows = math.ceil(len(items) / 2)
            return [{'type': 'specs', 'y': y, 'cols': 2, 'th': 200, 'items': items}], rows * 230
        if beat in ('followers', 'require'):
            items = [{'icon': '👥', 'text': 'Any follower\ncount', 'at': 0.2}, {'icon': '📸' if beat == 'require' else '🎨', 'text': 'Public\nInstagram' if beat == 'require' else '==Creativity==\nmatters', 'at': P(n - 1) if n > 1 else 1.2}]
            return [{'type': 'specs', 'y': y, 'cols': 2, 'th': 250, 'size': 44, 'items': items}], 280
        return [], 0

    def cta(self, ctx):
        st, steps = cta_times(ctx)
        return [{'type': 'kcta', 'y': 300, 'title': 'Comment ==STORE== 👇', 'word': 'STORE', 'char_dur': st['cd'], 'at': st['at'],
                 'step_ats': steps, 'free': 'Invite-only · Any follower count',
                 'steps': ['Comment ==STORE==', 'Team DMs you personally', 'Poori details milengi']}]


class Infographic(Theme):
    name = 'infographic'

    def __init__(self, rng):
        super().__init__(rng)
        self.num = 0

    def bg(self, beat, i):
        return 'e_ink' if beat in ('imagine', 'content', 'outro', 'invite') else 'e_paper'

    def kicker(self, beat, dark):
        lab = {'hook': 'CREATORS, LISTEN', 'story': 'THE REALITY', 'story_b': 'THE REALITY', 'imagine': 'NOW IMAGINE',
               'store': 'YOUR STORE', 'earn': 'HOW YOU EARN', 'discount': 'YOUR CONTROL', 'free': 'THE COST',
               'handle': 'WHAT KOOLEX DOES', 'content': 'YOUR ONLY JOB', 'followers': 'FOLLOWERS?', 'require': 'REQUIREMENT',
               'invite': 'LIMITED SPOTS', 'outro': 'REMEMBER', 'outro_b': 'REMEMBER', 'hook_b': 'CREATORS, LISTEN'}.get(beat, 'KOOLEX')
        self.num += 1
        return {'type': 'kicker', 'num': '%02d' % self.num, 'text': lab, 'dark': dark, 'at': -0.2 if beat != 'hook' else -1, 'y': 250}

    def text(self, y, lines, dark, align='left'):
        L = [dict(t=t, at=at, size=s, **({'color': '#a1a1a6' if dark else '#6e6e73'} if g else {})) for t, at, s, g in lines]
        return {'type': 'head', 'y': y, 'lines': L, 'dark': dark, 'align': align}, sum(est_h(t, s, 840) + 6 for t, _, s, _ in lines)

    def prod(self, y, w, at, dark, spin=False):
        cap = self.pick('your store 🏪', 'Koolhug ✨', 'for your followers 💕', 'your content 🎬')
        return {'type': 'figure', 'y': y, 'img': self.img(), 'w': int(w * .8), 'caption': cap, 'at': at, 'rot': self.pick(-3, 3, -2)}, w * .8 * 1.1 + 90

    def widget(self, beat, y, ctx):
        n = ctx['n']
        if beat == 'store':
            return [{'type': 'store', 'y': y, 'name': "Riya's Store", 'at': 0, 'type_at': P(min(1, n - 1)), 'sub': 'For my audience 💕', 'imgs': self.imgs[:2]}], 680
        if beat == 'discount':
            return [slider(y, n)], 560
        if beat == 'earn':
            ats = [0, 0.9, P(n - 1) if n > 1 else 1.8]
            return [{'type': 'numsteps', 'y': y, 'gap': 230, 'items': [{'text': 'Follower buys from ==your store== 🛍️', 'at': ats[0]}, {'text': 'Koolex delivers 🚚', 'at': ats[1]}, {'text': 'You ==earn on every sale== 💰', 'at': ats[2]}]}], 700
        if beat == 'free':
            return [{'type': 'table', 'y': y, 'at': 0, 'title': '🧾 Store banane ka kharcha', 'rows': [{'label': '🏪 Your store', 'val': '₹0', 'at': 0.4}, {'label': '📦 Stock', 'val': '₹0', 'at': 0.9}, {'label': '💻 Website', 'val': '₹0', 'at': 1.4}]}], 420
        if beat == 'handle':
            it = handle_items(ctx['raw'])[:4]
            while len(it) < 4:
                it.append(('📦', 'Stock'))
            return [{'type': 'tiles', 'y': y, 'items': [{'icon': ic, 'text': tx, 'at': round(j * .6, 2)} for j, (ic, tx) in enumerate(it)]}], 600
        if beat in ('followers', 'require'):
            rows = [{'label': '📸 Public Instagram', 'val': '✓', 'at': 0.2}, {'label': '👥 Follower count', 'val': 'Any ✓', 'at': P(n - 1) if n > 1 else 0.9}]
            return [{'type': 'table', 'y': y, 'at': -0.1, 'title': '✅ Bas itna chahiye', 'rows': rows}], 320
        return [], 0

    def cta(self, ctx):
        st, steps = cta_times(ctx)
        return [{'type': 'ctapaper', 'y': 280, 'title': '==Comment== karo 👇', 'word': 'STORE', 'char_dur': st['cd'], 'at': st['at'],
                 'step_ats': steps, 'free': 'Invite-only · Any follower count',
                 'steps': ['Comment ==STORE==', 'Team DMs you personally', 'Saari details milengi']}]


class Phone(Theme):
    name = 'phone'

    def bg(self, beat, i):
        if beat in ('hook', 'outro', 'outro_b'):
            return 'u_dark'
        return 'u_cream' if beat in ('store', 'content', 'imagine') else 'u_light'

    def text(self, y, lines, dark, align='left'):
        L = [dict(t=t, at=at, size=s, **({'color': '#8e8e93'} if g else {})) for t, at, s, g in lines]
        return {'type': 'head', 'y': y, 'lines': L, 'dark': dark, 'align': align}, sum(est_h(t, s, 840) + 6 for t, _, s, _ in lines)

    def prod(self, y, w, at, dark, spin=False):
        return {'type': 'product', 'y': y, 'img': self.img(), 'w': int(w * .8), 'at': at}, w * .8 * 1.1 + 40

    def widget(self, beat, y, ctx):
        n = ctx['n']
        if beat == 'store':
            return [{'type': 'store', 'y': y, 'name': "Riya's Store", 'at': 0, 'type_at': P(min(1, n - 1)), 'sub': 'Picked by me 💕', 'imgs': self.imgs[:2]}], 680
        if beat == 'discount':
            return [slider(y, n)], 560
        if beat == 'earn':
            ats = [0, P(1) if n > 1 else 0.8, P(n - 1) + '+0.3' if n > 1 else 1.6]
            return [{'type': 'ioslist', 'y': y, 'title': 'FROM YOUR PROFILE', 'rows': [
                {'icon': '🔗', 'color': '#007aff', 'text': "Link in bio: Riya's Store", 'at': ats[0], 'tap_at': 0.8},
                {'icon': '🛒', 'color': '#ff9500', 'text': 'Shopping on your store', 'at': ats[1]},
                {'icon': '💰', 'color': '#34c759', 'text': 'Earning on every sale', 'val': '✓', 'at': ats[2]}]}], 430
        if beat == 'free':
            return [{'type': 'ioslist', 'y': y, 'title': 'STORE SETUP', 'rows': [
                {'icon': '🏪', 'color': '#ff2d55', 'text': 'Your own store', 'val': '₹0', 'at': 0.3},
                {'icon': '💻', 'color': '#5856d6', 'text': 'Website', 'val': '₹0', 'at': 0.8},
                {'icon': '📦', 'color': '#ff9500', 'text': 'Stock', 'val': '₹0', 'at': 1.3}]}], 430
        if beat == 'handle':
            it = handle_items(ctx['raw'])[:4]
            cols = ['#34c759', '#ff9500', '#007aff', '#5856d6']
            rows = [{'icon': ic, 'color': cols[j % 4], 'text': tx, 'at': round(j * .35, 2), 'on_at': round(.4 + j * .6, 2)} for j, (ic, tx) in enumerate(it)]
            return [{'type': 'toggles', 'y': y, 'title': 'HANDLED BY KOOLEX', 'at': -0.1, 'rows': rows, 'footer': 'Sab Koolex sambhalega ✓', 'footer_at': P(n - 1)}], 110 + 130 * len(rows)
        if beat in ('followers', 'require'):
            rows = [{'icon': '📸', 'color': '#ff2d55', 'text': 'Public Instagram', 'sub': "That's the only must", 'at': 0, 'on_at': 0.6},
                    {'icon': '👥', 'color': '#5856d6', 'text': 'Any follower count', 'sub': 'We judge content', 'at': 0.4, 'on_at': P(n - 1) + '+0.2' if n > 1 else 1.4}]
            return [{'type': 'toggles', 'y': y, 'title': 'REQUIREMENTS', 'at': -0.1, 'rows': rows}], 380
        if beat == 'content':
            return [{'type': 'notesapp', 'y': y, 'title': 'My job 📝', 'text': '✔ Content banana\n✔ Apne tareeke se\n✔ Bas itna hi 😌', 'at': -0.1, 'type_at': 0.1, 'char_dur': 0.04, 'h': 420}], 560
        if beat == 'invite':
            return [{'type': 'invite', 'y': y, 'at': 0.2, 'seal_at': 1.1}], 470
        return [], 0

    def cta(self, ctx):
        st, steps = cta_times(ctx)
        return [{'type': 'igcta', 'y': 260, 'word': 'STORE', 'char_dur': st['cd'], 'at': st['at'], 'dm_at': steps[1],
                 'dm': 'Hi! 👋 Saari details yahan hain…', 'steps': ['Comment STORE', 'Team DMs you personally', 'Saari details milengi'], 'step_ats': steps}]


class Chalk(Theme):
    name = 'chalk'
    hl = '[]'

    def bg(self, beat, i):
        return 'c_slate' if beat in ('story_b', 'followers', 'require', 'earn') else 'c_board'

    def text(self, y, lines, dark, align='center'):
        L = []
        for t, at, s, g in lines:
            d = dict(t=t.replace('==', ''), at=at, size=s)
            if g:
                d.update(hand=True, c='y')
            L.append(d)
        return {'type': 'chalk', 'y': y, 'lines': L}, sum(est_h(t, s, 860) + 10 for t, _, s, _ in lines)

    def prod(self, y, w, at, dark, spin=False):
        return {'type': 'figure', 'y': y, 'img': self.img(), 'w': int(w * .8), 'caption': self.pick('your store 🏪', 'Koolhug ✨', 'win-win ✨'), 'at': at, 'rot': self.pick(-3, 3)}, w * .8 * 1.1 + 90

    def widget(self, beat, y, ctx):
        n = ctx['n']
        if beat == 'store':
            return [{'type': 'store', 'y': y, 'name': "Riya's Store", 'at': 0.1, 'type_at': P(min(1, n - 1)), 'sub': 'Picked by me 💕', 'imgs': self.imgs[:2]}], 680
        if beat == 'discount':
            return [slider(y, n)], 560
        if beat == 'earn':
            return [{'type': 'emo', 'e': '🛍️', 'x': 260, 'y': y, 'at': 0, 'label': 'follower buys', 'size': 130},
                    {'type': 'doodle', 'kind': 'arrow', 'pts': [380, y + 70, 680, y + 70], 'at': 0.6, 'bend': -30},
                    {'type': 'emo', 'e': '💰', 'x': 820, 'y': y, 'at': P(n - 1) if n > 1 else 1.0, 'label': 'you earn', 'size': 130}], 260
        if beat == 'free':
            return [{'type': 'chalk', 'y': y, 'lines': [{'t': '₹0', 'at': 0.4, 'size': 240, 'c': 'g'}]}], 300
        if beat == 'handle':
            it = handle_items(ctx['raw'])[:4]
            return [{'type': 'clist', 'y': y, 'title': 'Koolex sambhalega:', 'rows': [{'text': ic + ' ' + tx, 'at': round(j * .5, 2), 'ck': round(.6 + j * .5, 2)} for j, (ic, tx) in enumerate(it)]}], 90 + 120 * len(it)
        if beat in ('followers', 'require'):
            return [{'type': 'clist', 'y': y, 'title': 'Bas itna chahiye:', 'rows': [{'text': '📸 Public Instagram', 'at': 0, 'ck': 0.7}, {'text': '👥 Any follower count', 'at': 0.5, 'ck': P(n - 1) if n > 1 else 1.2}]}], 330
        if beat == 'invite':
            return [{'type': 'emo', 'e': '✉️', 'x': 540, 'y': y, 'at': 0.5, 'label': 'invite-only', 'size': 200}], 320
        if beat == 'content':
            return [{'type': 'emo', 'e': '🎥', 'x': 540, 'y': y, 'at': 0.4, 'label': 'apne andaaz mein', 'size': 180}], 300
        return [], 0

    def cta(self, ctx):
        st, steps = cta_times(ctx)
        return [{'type': 'chalkcta', 'y': 290, 'title': 'Comments mein likho 👇', 'word': 'STORE', 'char_dur': max(.3, st['cd']), 'at': st['at'],
                 'step_ats': steps, 'free': 'Invite-only ✨', 'steps': ['Comment STORE', 'Team DMs you personally', 'Saari details milengi']}]


# ---------------------------------------------------------------- shared pieces
def slider(y, n):
    mv = [{'at': 0, 'pos': .5}, {'at': .6, 'pos': .73}]
    if n > 1:
        mv += [{'at': P(n - 1), 'pos': .33}, {'at': P(n - 1) + '+0.8', 'pos': .55}]
    else:
        mv += [{'at': 1.6, 'pos': .33}, {'at': 2.4, 'pos': .55}]
    return {'type': 'slider', 'y': y, 'at': -0.1, 'label': 'You set the *split* ✓', 'moves': mv}


def handle_items(raw):
    low = ' '.join(raw).lower()
    m = [('website', '🌐', 'Website'), ('stock', '📦', 'Stock'), ('packing', '🎁', 'Packing'), ('payment', '💳', 'Payments'),
         ('shipping', '🚚', 'Shipping'), ('delivery', '🚚', 'Delivery'), ('support', '🎧', 'Customer support')]
    out = [(ic, tx) for k, ic, tx in m if k in low]
    seen, res = set(), []
    for ic, tx in out:
        if tx not in seen:
            seen.add(tx)
            res.append((ic, tx))
    return res or [('💳', 'Payments'), ('🚚', 'Shipping'), ('🎧', 'Customer support')]


def cta_times(ctx):
    """Type STORE while the voice says it; show the 3 steps on the following lines."""
    raw, tab0 = ctx['raw'], ctx['tab']
    k = None
    for j, l in enumerate(raw):
        if re.search(r'S\s*-\s*T\s*-\s*O|\bSTORE\b', l):
            k = j
            break
    if k is None:
        for j, l in enumerate(raw):
            if 'store' in l.lower():
                k = j
                break
    if k is None:
        k = 0
    d = tab0[k]['end'] - tab0[k]['start']
    spelled = bool(re.search(r'S\s*-\s*T', raw[k]))
    cd = round(min(.42, max(.12, d * .8 / 5)), 2) if spelled else .12
    at = P(k) if spelled else P(k) + '+0.3'
    after = list(range(k + 1, len(raw)))
    tend = '%s+%.1f' % (P(k), 5 * cd + .6)
    if len(after) >= 2:
        steps = [tend, P(after[0]), P(after[-1]) + '+0.3']
    elif len(after) == 1:
        steps = [tend, P(after[0]), P(after[0]) + '+1.2']
    else:
        steps = [tend, '%s+%.1f' % (P(k), 5 * cd + 1.6), '%s+%.1f' % (P(k), 5 * cd + 2.6)]
    return {'cd': cd, 'at': at}, steps


BANK = {
    'imagine': [('Ab ==imagine== kijiye ✨', 'Agar aapka ==apna store== ho…'), ('==Sochiye== zara… 💭', 'Aapka ==apna store== 🏪')],
    'store': [('Aapka ==apna store== 🏪', 'Aapke naam se ✨'), ('Profile → ==Store==', 'Aapke naam se ✨')],
    'earn': [('Followers shop karein 🛍️', 'Har sale = ==earning== 💰'), ('Har ==sale== par 💰', 'aapki earning ✓')],
    'discount': [('Discount aap ==decide== karo', 'Earning bhi aapki marzi ✓'), ('Discount + earning', '==Aap decide karo== ✓')],
    'free': [('Store banwane ka kharcha?', 'Bilkul ==free== ✨'), ('Setup cost?', '==Zero.== Bilkul free ✨')],
    'handle': [('Baaki sab? ==Koolex== ✓', 'Sab Koolex sambhalega'), ('Boring kaam? ==Koolex== ✓', 'Aap bas relax 😌')],
    'content': [('Aapka kaam:', 'Bas ==content== 🎬'), ('Your only job:', '==Content== banao 🎬')],
    'followers': [('Followers ==kam?== 🤔', 'Koi problem nahi ✓'), ('Followers kam?', '==Creativity== matters 🎨')],
    'require': [('Who can join? 🙌', 'Bas ==public== account ✓'), ('Bas ek shart:', '==Public== Instagram ✓')],
    'invite': [('==Invite-only== 💌', 'Sirf chuninda creators'), ('Sirf ==chuninda== creators', 'Invite-only 💌')],
}


# ---------------------------------------------------------------- build
def build(tab, theme='keynote', seed=1, title='Reel'):
    rng = random.Random(seed)
    T = {'keynote': Keynote, 'infographic': Infographic, 'phone': Phone, 'chalk': Chalk}[theme](rng)
    groups, lines = make_scenes(tab)
    scenes = []
    hl = T.hl
    used = set()
    for si, g in enumerate(groups):
        beat = g['beat']
        base = beat.replace('_b', '')
        if base in used and base not in ('story', 'outro', 'hook', 'cta'):
            base = 'story'
        used.add(base)
        raw = [lines[i] for i in g['idx']]
        n = len(raw)
        bg = T.bg(beat, si)
        dark = bg in ('k_black', 'e_ink', 'u_dark')
        ctx = {'n': n, 'lines': raw, 'raw': raw, 'dark': dark, 'tab': [tab[i] for i in g['idx']]}
        items, y = [], 270
        first = si == 0
        last = si == len(groups) - 1
        sc = {'segs': [g['idx'][0] + 1, g['idx'][-1] + 1], 'bg': bg, 'items': items}
        if base == 'imagine':
            sc.update(flash=True, drop=True)
        if T.name == 'infographic' and base != 'cta':
            items.append(T.kicker(beat, dark))
            y = 320
        if base == 'cta':
            sc['bg'] = {'keynote': 'k_white', 'infographic': 'e_paper', 'phone': 'u_light', 'chalk': 'c_board'}[T.name]
            items += T.cta(ctx)
            if last:
                sc['hold'] = 3.0
            scenes.append(sc)
            continue
        if T.name == 'phone' and base in ('hook', 'outro'):
            items.append(lock(rng, ctx, first, base))
            tl = [('Creators 👀', -1, 50, False)] if first else []
            if tl:
                items.append({'type': 'sticker', 'y': 1160 if first else 1080, 'text': '\n'.join(t.replace('==', '') for t, *_ in tl), 'bg': '#0e1b4d', 'fg': '#fff', 'size': 46, 'at': -1, 'rot': 0, 'wobble': False})
            if base == 'outro':
                items.append({'type': 'pill', 'y': 1240, 'style': 'yellow', 'size': 48, 'text': '💬 Comment STORE', 'at': P(n - 1) + '+0.8', 'pulse': True})
                sc['hold'] = 3.0 if last else 0
            scenes.append(sc)
            continue
        # headline lines
        if base in BANK and base not in ('hook', 'story', 'outro'):
            a, b = rng.choice(BANK[base])
            if hl == '[]':
                a, b = a.replace('==', ''), b.replace('==', '')
            tl = [(a, 0, fit(a, 88), False)]
        else:
            ch = chips(raw)
            tag = 'Creators 👀' if first else None
            if tag:
                blk, h = T.text(y, [(tag, -1, 60, False)], dark)
                items.append(blk)
                y += h + 50
            else:
                y += 40
            style = 'chalk' if T.name == 'chalk' else ('glass' if dark else 'card')
            col = '#f4f1e8' if T.name == 'chalk' else ('#ffffff' if dark else '#0e1b4d')
            pos = {1: [(540, 0)], 2: [(300, 0), (780, 0)], 3: [(300, 0), (780, 0), (540, 330)]}
            for c, (e, lab, j) in enumerate(ch):
                x, dy = pos[len(ch)][c]
                at = -1 if (first and c == 0) else (P(j) + '+0.2' if j or c else 0)
                items.append({'type': 'chip', 'x': x, 'y': int(y + dy), 'e': e, 'label': lab, 'at': at, 'style': style, 'color': col})
            if len(ch) >= 2:
                items.append({'type': 'arrowr', 'x': 540, 'y': int(y + 90), 't': '→', 'at': ch[1][2] and P(ch[1][2]) or 0.6, 'color': '#a35cff' if not dark else '#cfe1ff'})
            y += (300 if len(ch) <= 2 else 630) if ch else 0
            room = 1330 - y
            if room > 260 and base not in ('discount',):
                w = int(min(460, room / 1.15))
                if w >= 220:
                    pi, ph = T.prod(int(y), w, -1 if first else 0.4, dark, spin=False)
                    items.append(pi)
            if last:
                items.append({'type': 'pill', 'y': 1250, 'style': 'yellow', 'size': 48, 'text': '💬 Comment STORE', 'at': P(n - 1) + '+0.8', 'pulse': True})
                sc['hold'] = 3.0
            scenes.append(sc)
            continue
        blk, h = T.text(y, tl, dark)
        items.append(blk)
        y += h + 40
        w_items, wh = T.widget(base, int(y), ctx)
        if w_items:
            items += w_items
            y += wh + 30
        room = 1330 - y
        if room > 260 and base not in ('discount',):
            w = int(min(460, room / 1.15))
            if w >= 220:
                pi, ph = T.prod(int(y), w, -1 if first else (0.4 if not w_items else P(n - 1)), dark, spin=base == 'earn')
                items.append(pi)
                y += ph
        if last:
            items.append({'type': 'pill', 'y': 1250, 'style': 'yellow', 'size': 48, 'text': '💬 Comment STORE', 'at': P(n - 1) + '+0.8', 'pulse': True})
        if last:
            sc['hold'] = 3.0
        scenes.append(sc)
    mus, bpm = MUSIC[T.name]
    return {'title': title, 'music': mus, 'bpm': bpm, 'captions': True, 'scenes': scenes}


def lock(rng, ctx, first, base):
    notes = []
    if first:
        notes = [{'y': 600, 'icon': '🎬', 'color': '#ff2d55', 'app': 'Reels', 'text': '✅ Your reel is live', 'at': -1, 'time': '11:42 PM'},
                 {'y': 745, 'icon': '🛍️', 'app': "Riya's Store", 'text': 'New order! 🎉', 'at': (P(ctx['n'] - 1) + '+1.0') if ctx['n'] > 1 else 1.6, 'time': '6:58 AM'},
                 {'y': 890, 'icon': '🛍️', 'app': "Riya's Store", 'text': 'New order! 🎉', 'at': (P(ctx['n'] - 1) + '+1.5') if ctx['n'] > 1 else 2.1, 'time': '7:12 AM'}]
        return {'type': 'lock', 'morning_at': P(ctx['n'] - 1) if ctx['n'] > 1 else 0.8, 't0': 23 * 60 + 42, 't1': 7 * 60 + 30, 'notes': notes}
    notes = [{'y': 600, 'icon': '🛍️', 'app': "Riya's Store", 'text': 'New order! 🎉', 'at': -0.2, 'time': 'now'},
             {'y': 745, 'icon': '🛍️', 'app': "Riya's Store", 'text': 'New order! 🎉', 'at': 0.8, 'time': 'now'}]
    return {'type': 'lock', 'morning_at': -9, 't0': 7 * 60 + 30, 't1': 7 * 60 + 30, 'notes': notes}


if __name__ == '__main__':
    import sys
    tab = json.load(open(sys.argv[1]))
    print(json.dumps(build(tab, sys.argv[2] if len(sys.argv) > 2 else 'keynote'), indent=1, ensure_ascii=False))
