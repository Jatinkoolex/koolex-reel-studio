"""Auto layout for Pop scenes written by the script writer: stacks every item from top to bottom
inside the Instagram safe zone (y 270-1330), so nothing overlaps or hides under the subtitles."""
import math

TOP, BOTTOM, GAP = 270, 1210, 40   # Pop scales content 1.12x: 1210 lands just above the subtitles
OVERLAY = {'stamp', 'confetti', 'letterbox', 'ticker'}


def tw(text, size):
    """rough text width in px for Poppins heavy"""
    caps = sum(c.isupper() for c in text) > len(text) * .5
    return len(text) * size * (0.7 if caps else 0.6)


def height(it):
    k = it['k']
    s = it.get('size')
    if k == 'title':
        s = s or 92
        lines = max(1, math.ceil(tw(it['text'].upper(), s) / 860)) + it['text'].count('\\n')
        return int(s * 1.05 * lines)
    if k == 'tag':
        return int((s or 64) * 1.45 + 24)
    if k == 'stk':
        return int((s or 50) * 1.5 + 22)
    if k == 'emoji':
        return int(s or 240)
    if k == 'board':
        return int(it.get('h', 600))
    if k == 'prod':
        return int((it.get('w') or 320) * 1.0)
    if k == 'notif':
        return 130
    if k == 'checks':
        return 110 * bool(it.get('title')) + 90 * len(it.get('rows', [])) + 70
    if k == 'slider':
        return 300
    if k == 'comment':
        return 165
    if k == 'steps':
        return 140 * len(it.get('list', []))
    if k == 'chat':
        return 170 + 105 * len(it.get('msgs', []))
    if k == 'compare':
        return 150 + 62 * max(len(it.get('left', {}).get('rows', [])), len(it.get('right', {}).get('rows', [])))
    if k == 'strike':
        return 120
    if k == 'quiz':
        return 330 + 165 * len(it.get('opts', []))
    if k == 'poll':
        return 270 + 130 * len(it.get('opts', []))
    if k == 'counter':
        return int((s or 120) * 1.2)
    if k == 'scratch':
        return int(it.get('h', 480))
    return 0


def shrink(it, f):
    """make an item smaller by factor f (only items that scale cleanly)"""
    if it['k'] in ('title', 'tag', 'stk', 'counter'):
        it.setdefault('size', {'title': 92, 'tag': 64, 'stk': 50, 'counter': 120}[it['k']])
        it['size'] = min(160, max(36, int(it['size'] * f)))
    elif it['k'] == 'emoji':
        it['size'] = min(380, max(140, int((it.get('size') or 240) * f)))
    elif it['k'] == 'board':
        it['h'] = max(420, int(it.get('h', 600) * f))
    elif it['k'] == 'prod':
        it['w'] = min(520, max(220, int((it.get('w') or 320) * f)))
    elif it['k'] == 'scratch':
        it['h'] = max(360, int(it.get('h', 480) * f))


def layout_scene(sc):
    global BOTTOM
    BOTTOM = 1100 if any(x.get('k') == 'ticker' for x in sc['items']) else 1210
    items = [it for it in sc['items'] if it.get('k')]
    flow = []
    i = 0
    while i < len(items):
        it = items[i]
        if it['k'] in OVERLAY:
            i += 1
            continue
        if it['k'] == 'board':           # products right after a board sit inside it
            group = [it]
            while i + 1 < len(items) and items[i + 1]['k'] == 'prod' and len(group) < 3:
                group.append(items[i + 1])
                i += 1
            flow.append(group)
        elif it['k'] == 'stk' and flow and flow[-1][0]['k'] == 'stk' and len(flow[-1]) < 2 and \
                sum(tw(x['text'], x.get('size', 50)) + 80 for x in flow[-1] + [it]) < 880:
            flow[-1].append(it)            # two short stickers share a row
        else:
            flow.append([it])
        i += 1

    def total():
        return sum(max(height(x) for x in g) if g[0]['k'] != 'board' else height(g[0]) for g in flow) + GAP * (len(flow) - 1)

    for _ in range(8):
        if total() <= BOTTOM - TOP:
            break
        for g in flow:
            for x in g:
                shrink(x, .88)
    if total() > BOTTOM - TOP:          # still too tall: drop decorative emojis from the bottom up
        for g in reversed(flow):
            if g[0]['k'] == 'emoji' and total() > BOTTOM - TOP:
                flow.remove(g)
        sc['items'] = [x for x in sc['items'] if x['k'] in OVERLAY or any(x is y for g in flow for y in g)]

    for _ in range(4):                  # sparse scene: make things bigger so the screen feels full
        if total() > (BOTTOM - TOP) * .62:
            break
        for g in flow:
            for x in g:
                if x['k'] in ('title', 'emoji', 'prod', 'counter'):
                    shrink(x, 1.12)
    if total() > BOTTOM - TOP:
        for g in flow:
            for x in g:
                shrink(x, .9)
    y = TOP + max(0, (BOTTOM - TOP - total()) // 2)
    for g in flow:
        head = g[0]
        if head['k'] == 'board':
            head['y'] = y
            n = len(g) - 1
            for j, p in enumerate(g[1:]):
                p['w'] = int(min(p.get('w') or 330, head['h'] - 250, head['h'] * .55, 300 if n > 1 else 400))
                p['x'] = 540 if n == 1 else (380 if j == 0 else 700)
                p['y'] = y + 215
            y += height(head) + GAP
            continue
        if head['k'] == 'stk':
            widths = [tw(x['text'], x.get('size', 50)) + 50 for x in g]
            x0 = 540 - (sum(widths) + 30 * (len(g) - 1)) / 2
            for x, w in zip(g, widths):
                x['x'] = int(max(100, x0))
                x['y'] = y
                x.setdefault('rot', -3 if len(g) == 1 else 3)
                x0 += w + 30
            y += max(height(x) for x in g) + GAP
            continue
        head['y'] = y
        if head['k'] in ('emoji', 'prod'):
            head['x'] = 540
        y += height(head) + GAP

    for it in sc['items']:              # overlays
        if it['k'] == 'stamp':
            it.setdefault('w', 300)
            it['w'] = min(it['w'], 320)
            it['x'] = 380 if it.get('x', 700) < 540 else 700
            it['y'] = min(max(TOP, it.get('y', 900)), BOTTOM - it['w'])
        elif it['k'] == 'confetti':
            it['y'] = 800
        elif it['k'] == 'ticker':
            it['y'] = 1110
    return sc


def layout(spec):
    for sc in spec['scenes']:
        layout_scene(sc)
    return spec
