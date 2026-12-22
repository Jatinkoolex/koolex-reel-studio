"""Koolex Story Engine: story script (JSON) -> cinematic 9:16 story reel with brand end card.

Stages (each cached in the work folder, so a re-run only redoes what changed):
  1. images  - one AI still per scene in a 3D-animated-film look (Pollinations FLUX, fallback SDXL-Turbo on CPU)
  2. depth   - Depth Anything V2 depth map per still (for real-camera 2.5D moves)
  3. voice   - one voice clip per scene (Sarvam if a key is set, else Microsoft neural Hindi voice via edge-tts)
  4. render  - depth-parallax camera moves, crossfades, light/snow/dust, grade, grain, subtitles, real Koolhug
               reveal, handwritten note, brand end card "Choose comfort. Choose Koolex."
  5. sound   - soft emotional piano score (synthesised), ducked under the voice, tasteful SFX

Usage: python stories/engine.py stories/001_pihu.json [workdir] [out.mp4]
"""
import json, math, os, re, subprocess, sys, time, urllib.parse, urllib.request
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W, H, FPS = 1080, 1920, 30
OVER = 1.10                     # source stills are 10% bigger than the frame, room for camera moves
SW, SH = int(W * OVER), int(H * OVER)
FONT = os.path.join(HERE, 'fonts')
NAVY = (14, 27, 77)
GRAD = [(255, 92, 147), (163, 92, 255), (79, 139, 255)]


def log(*a):
    print('[story]', *a, flush=True)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT, name), size)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(1, max(0, x))
    return 1 - (1 - x) ** 3


def spring(x):
    """0->1 with a soft overshoot"""
    x = min(1, max(0, x))
    return 1 - math.exp(-6 * x) * math.cos(9 * x)


# ---------------------------------------------------------------- 1. images
def prompt_of(story, sc):
    """action first (SDXL reads ~77 tokens), then the character, then the look"""
    c = story.get('character_short') or story.get('character', '')
    p = sc['prompt'].replace('{c}', c)
    return f"{p}, {story.get('style_short', story['style'])}"


def gen_pollinations(prompt, seed, out):
    q = urllib.parse.quote(prompt[:900], safe='')
    url = (f'https://image.pollinations.ai/prompt/{q}?width=1088&height=1920&seed={seed}&model=flux'
           f'&nologo=true&private=true&enhance=false&safe=true')
    tok = os.environ.get('POLLINATIONS_TOKEN')
    hdr = {'User-Agent': 'koolex-story/1.0'}
    if tok:
        hdr['Authorization'] = 'Bearer ' + tok
    for attempt in range(6):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=180).read()
            arr = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
            if arr is not None and arr.shape[0] >= 1000:
                cv2.imwrite(out, arr)
                return True
            log('pollinations: bad image', None if arr is None else arr.shape, data[:120])
        except Exception as e:
            log('pollinations try', attempt + 1, e)
        time.sleep(8 + attempt * 10)
    return False


_SD = None


def gen_sdxl(prompt, seed, out, negative=''):
    """DreamShaper XL Lightning on CPU (fp32): 3D-animated-film look, 6 steps, 768x1344.
    Text encoders are freed after encoding so the UNet fits a 16 GB runner without swapping."""
    import gc, torch
    from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler
    torch.set_num_threads(os.cpu_count() or 4)
    t0 = time.time()
    pipe = StableDiffusionXLPipeline.from_pretrained(os.environ.get('SDXL_MODEL', 'Lykon/dreamshaper-xl-lightning'),
                                                     torch_dtype=torch.float32, variant='fp16', use_safetensors=True)
    pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True, algorithm_type='sde-dpmsolver++')
    with torch.no_grad():
        pe, npe, ppe, nppe = pipe.encode_prompt(prompt, do_classifier_free_guidance=True, negative_prompt=negative or None)
    pipe.text_encoder = pipe.text_encoder_2 = None
    gc.collect()
    pipe.enable_attention_slicing()
    log('sdxl loaded', round(time.time() - t0), 's')
    g = torch.Generator().manual_seed(seed)
    steps = int(os.environ.get('SDXL_STEPS', '6'))
    cb = lambda p_, i, t_, kw: (log('step', i + 1, '/', steps, round(time.time() - t0), 's'), kw)[1]
    im = pipe(prompt_embeds=pe, negative_prompt_embeds=npe, pooled_prompt_embeds=ppe, negative_pooled_prompt_embeds=nppe,
              num_inference_steps=steps, guidance_scale=2.0, width=768, height=1344, generator=g,
              callback_on_step_end=cb).images[0]
    im.save(out)
    log('sdxl image', round(time.time() - t0), 's')
    del pipe; gc.collect()
    return True


def stage_images(story, wd, only=None):
    os.makedirs(os.path.join(wd, 'img'), exist_ok=True)
    seed = int(story.get('seed', 4242))
    for i, sc in enumerate(story['scenes']):
        if only is not None and i != only:
            continue
        out = os.path.join(wd, 'img', f'{i:02d}.png')
        if os.path.exists(out):
            continue
        p = prompt_of(story, sc)
        log('image', i, p)
        ok = bool(os.environ.get('POLLINATIONS_TOKEN')) and gen_pollinations(p, seed, out)
        if not ok:
            try:
                gen_sdxl(p, seed + i * 7, out, ', '.join(x for x in (story.get('negative', ''), sc.get('negative', '')) if x))
            except ImportError:
                # render runner without the painter: borrow the nearest painted still so the film still finishes
                have = sorted(f for f in os.listdir(os.path.join(wd, 'img')) if f.endswith('.png'))
                if not have:
                    raise
                near = min(have, key=lambda f: abs(int(f[:2]) - i))
                import shutil
                shutil.copy(os.path.join(wd, 'img', near), out)
                story['scenes'][i]['move'] = {'push': 'pull', 'pull': 'push'}.get(sc.get('move'), 'orbit')
                log('missing still', i, '-> reusing', near)


# ---------------------------------------------------------------- 2. depth
def stage_depth(story, wd):
    os.makedirs(os.path.join(wd, 'depth'), exist_ok=True)
    todo = [i for i in range(len(story['scenes'])) if not os.path.exists(os.path.join(wd, 'depth', f'{i:02d}.png'))]
    if not todo:
        return
    try:
        from transformers import pipeline
        pipe = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf')
    except Exception as e:
        log('depth model unavailable, using flat depth:', e)
        pipe = None
    for i in todo:
        im = Image.open(os.path.join(wd, 'img', f'{i:02d}.png')).convert('RGB')
        if pipe:
            d = np.array(pipe(im)['depth'].resize(im.size), np.float32)
        else:
            d = np.tile(np.linspace(80, 200, im.size[1], dtype=np.float32)[:, None], (1, im.size[0]))
        d = (d - d.min()) / (np.ptp(d) or 1) * 255
        cv2.imwrite(os.path.join(wd, 'depth', f'{i:02d}.png'), d.astype(np.uint8))
        log('depth', i)


# ---------------------------------------------------------------- 3. voice
def wav_dur(p):
    import soundfile as sf
    i = sf.info(p)
    return i.frames / i.samplerate


def to_wav(src, dst, tempo=1.0):
    af = ['silenceremove=start_periods=1:start_threshold=-45dB', 'areverse',
          'silenceremove=start_periods=1:start_threshold=-45dB', 'areverse']
    if abs(tempo - 1) > 0.01:
        af.append(f'atempo={tempo}')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', ','.join(af), '-ar', '48000', '-ac', '1', dst], check=True)


def speak_sarvam(text, out, v):
    os.environ['SARVAM_MODELS'] = v.get('sarvam_model', 'bulbul:v3')
    os.environ['SARVAM_SPEAKER'] = v.get('sarvam_speaker', 'aditya')
    os.environ['SARVAM_PACE'] = str(v.get('sarvam_pace', 1.0))
    os.environ['SARVAM_PITCH'] = str(v.get('sarvam_pitch', 0.0))
    sys.path.insert(0, os.path.join(ROOT, 'studio'))
    import importlib, tts
    importlib.reload(tts)
    tts.speak(text, out, v.get('lang', 'hi-IN'))


def speak_edge(text, out, v):
    mp3 = out + '.mp3'
    subprocess.run([sys.executable, '-m', 'edge_tts', '--voice', v.get('edge', 'hi-IN-SwaraNeural'),
                    f"--rate={v.get('edge_rate', '-4%')}", f"--pitch={v.get('edge_pitch', '+0Hz')}",
                    '--text', text, '--write-media', mp3], check=True, capture_output=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, out], check=True)


def stage_voice(story, wd):
    os.makedirs(os.path.join(wd, 'vo'), exist_ok=True)
    v = story.get('voice', {})
    engine = None
    for i, sc in enumerate(story['scenes']):
        out = os.path.join(wd, 'vo', f'{i:02d}.wav')
        if os.path.exists(out) or not sc.get('say'):
            continue
        raw = out + '.raw.wav'
        txt = sc['say']
        v = {**story.get('voice', {}), **sc.get('voice', {})}
        order = ([engine] if engine else []) + [e for e in ('sarvam', 'edge') if e != engine]
        for e in order:
            try:
                (speak_sarvam if e == 'sarvam' else speak_edge)(txt, raw, v)
                engine = e
                break
            except Exception as ex:
                log('voice', e, 'failed:', str(ex)[:200])
        else:
            raise RuntimeError('no voice engine worked')
        to_wav(raw, out, v.get('tempo', 1.0))
        log('voice', i, engine, round(wav_dur(out), 2))
    json.dump({'engine': engine}, open(os.path.join(wd, 'vo', 'engine.json'), 'w'))


# ---------------------------------------------------------------- timeline
LEAD, TAIL, XF, END = 0.25, 0.55, 0.5, 4.2


def timeline(story, wd):
    t, scenes = 0.0, []
    for i, sc in enumerate(story['scenes']):
        if not sc.get('say'):
            d = float(sc.get('dur', 4))
            scenes.append({'i': i, 'start': t, 'end': t + d, 'vstart': t + .5, 'vend': t + d - .4, 'silent': True, **sc})
            t += d
            continue
        vd = wav_dur(os.path.join(wd, 'vo', f'{i:02d}.wav'))
        lead = 0.15 if i == 0 else LEAD
        tail = TAIL + float(sc.get('hold', 0))
        d = lead + vd + tail
        scenes.append({'i': i, 'start': t, 'end': t + d, 'vstart': t + lead, 'vend': t + lead + vd, **sc})
        t += d
    return scenes, t, t + float(story.get('end', {}).get('dur', END))


def cap_chunks(text, maxw=7):
    """split a subtitle at natural breaks: sentence ends, commas, colons, quotes; max ~7 words each"""
    bits = [b.strip() for b in re.split(r'(?<=[.?!…,:”"])\s+|\s+(?=[“"])', text) if b.strip()]
    parts, cur = [], []
    for b in bits:
        w = b.split()
        if cur and len(cur) + len(w) > maxw:
            parts.append(' '.join(cur)); cur = []
        while len(w) > maxw:
            parts.append(' '.join(w[:maxw])); w = w[maxw:]
        cur += w
        if re.search(r'[.?!…]["”]?$', b) and len(cur) >= 3:
            parts.append(' '.join(cur)); cur = []
    if cur:
        if parts and len(cur) <= 1:
            parts[-1] += ' ' + ' '.join(cur)
        else:
            parts.append(' '.join(cur))
    return parts


# ---------------------------------------------------------------- sprites (PIL)
def rounded(draw, box, r, fill):
    draw.rounded_rectangle(box, r, fill=fill)


def wrap(text, f, maxw, draw):
    if draw.textlength(text, font=f) > maxw and len(text.split()) > 2:      # balanced two-line split
        ws = text.split()
        best = min(range(1, len(ws)), key=lambda k: max(draw.textlength(' '.join(ws[:k]), font=f), draw.textlength(' '.join(ws[k:]), font=f)))
        a, b = ' '.join(ws[:best]), ' '.join(ws[best:])
        if max(draw.textlength(a, font=f), draw.textlength(b, font=f)) <= maxw:
            return [a, b]
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def caption_sprite(text):
    f = font('Poppins-SemiBold.ttf', 44)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    lines = wrap(text, f, 820, tmp)
    lh = 60
    tw = max(tmp.textlength(l, font=f) for l in lines)
    pw, ph = int(tw + 64), int(lh * len(lines) + 34)
    im = Image.new('RGBA', (pw + 20, ph + 24), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((10, 14, 10 + pw, 14 + ph), 30, fill=(0, 0, 0, 90))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 8, 10 + pw, 8 + ph), 30, fill=NAVY + (232,))
    for k, l in enumerate(lines):
        x = 10 + (pw - d.textlength(l, font=f)) / 2
        d.text((x, 8 + 15 + k * lh), l, font=f, fill=(255, 255, 255, 255))
    return np.array(im)


def grad_text(d_img, xy, text, f):
    """paint text with the brand gradient"""
    x, y = xy
    mask = Image.new('L', d_img.size, 0)
    ImageDraw.Draw(mask).text((x, y), text, font=f, fill=255)
    box = mask.getbbox()
    if not box:
        return
    gw = box[2] - box[0]
    g = np.zeros((d_img.size[1], d_img.size[0], 4), np.uint8)
    xs = np.clip((np.arange(d_img.size[0]) - box[0]) / max(1, gw), 0, 1)
    cols = np.zeros((d_img.size[0], 3))
    for c in range(3):
        cols[:, c] = np.interp(xs, [0, .5, 1], [GRAD[0][c], GRAD[1][c], GRAD[2][c]])
    g[:, :, :3] = cols[None, :, :]
    g[:, :, 3] = np.array(mask)
    d_img.alpha_composite(Image.fromarray(g))


def hook_sprite(text, box=True):
    f = font('Poppins-ExtraBold.ttf', 74)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    lines = wrap(text, f, 880, tmp)
    lh = 96
    im = Image.new('RGBA', (W, lh * len(lines) + 80), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    d = ImageDraw.Draw(im)
    for k, l in enumerate(lines):
        x = (W - d.textlength(l, font=f)) / 2
        ds.text((x, 40 + k * lh + 6), l, font=f, fill=(0, 0, 0, 200))
    scrim = Image.new('RGBA', im.size, (0, 0, 0, 0))
    if box:
        ImageDraw.Draw(scrim).rounded_rectangle((70, 24, W - 70, im.size[1] - 16), 44, fill=(14, 27, 77, 165))
    im = Image.alpha_composite(scrim, sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    for k, l in enumerate(lines):
        x = (W - d.textlength(l, font=f)) / 2
        d.text((x, 40 + k * lh), l, font=f, fill=(255, 255, 255, 255))
    return np.array(im)


def card_sprite(text):
    f = font('Poppins-SemiBold.ttf', 56)
    im = Image.new('RGBA', (W, 140), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    x = (W - d.textlength(text, font=f)) / 2
    d.text((x, 40), text, font=f, fill=(0, 0, 0, 220))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(im).text((x, 36), text, font=f, fill=(255, 246, 232, 255))
    return np.array(im)


def msg_sprite(text, who):
    f = font('Poppins-SemiBold.ttf', 42)
    fs = font('Poppins-Bold.ttf', 30)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    lines = wrap(text, f, 700, tmp)
    w = int(max(tmp.textlength(l, font=f) for l in lines) + 80)
    h = 58 * len(lines) + 110
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + w, 40 + h), 40, fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, 30 + w, 30 + h), 40, fill=(255, 255, 255, 245))
    d.text((70, 52), who, font=fs, fill=(214, 60, 110, 255))
    for k, l in enumerate(lines):
        d.text((70, 100 + k * 58), l, font=f, fill=NAVY + (255,))
    return np.array(im)


def film_end(story, wd, last):
    """end card for films: the last frame, darkened and soft, with one quiet line and a small brand mark"""
    src = cv2.imread(os.path.join(wd, 'img', '%02d.png' % last))
    src = cv2.resize(src, (W, H), interpolation=cv2.INTER_AREA)
    bg = cv2.GaussianBlur(src, (0, 0), 18)
    bg = cv2.addWeighted(bg, .38, np.full_like(bg, (20, 12, 10)), .62, 0)
    e = story['end']
    f1 = font('Poppins-Bold.ttf', 78)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    lines = e.get('lines', ['Some hugs', 'say everything.'])
    l1 = Image.new('RGBA', (W, 110 * len(lines) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(l1)
    for k, l in enumerate(lines):
        d.text(((W - d.textlength(l, font=f1)) / 2, 20 + k * 110), l, font=f1, fill=(255, 246, 236, 255))
    f2 = font('Poppins-SemiBold.ttf', 46)
    b = e.get('brand', 'Choose comfort. Choose Koolex.')
    l2 = Image.new('RGBA', (W, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(l2)
    d.text(((W - d.textlength(b, font=f2)) / 2, 20), b, font=f2, fill=(255, 238, 244, 255))
    return bg, np.array(l1), np.array(l2), None


def note_sprite(text, sign):
    f = font('Caveat.ttf', 64)
    fs = font('Caveat.ttf', 56)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    lines = wrap(text, f, 560, tmp)
    w, h = 660, 70 * len(lines) + 170
    im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 40, 30 + w, 40 + h), 18, fill=(40, 20, 0, 110))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((30, 30, 30 + w, 30 + h), 18, fill=(255, 249, 236, 255))
    for k in range(len(lines) + 1):                        # notebook lines
        y = 30 + 60 + k * 70 + 58
        d.line((60, y, w, y), fill=(225, 205, 190, 255), width=2)
    for k, l in enumerate(lines):
        d.text((70, 30 + 52 + k * 70), l, font=f, fill=(40, 52, 110, 255))
    d.text((w - 30 - d.textlength(sign, font=fs), 30 + 52 + len(lines) * 70 + 10), sign, font=fs, fill=(214, 60, 110, 255))
    im = im.rotate(4, resample=Image.BICUBIC, expand=True)
    return np.array(im)


def product_sprite(name, width):
    im = Image.open(os.path.join(ROOT, 'assets', 'hd', name + '.png')).convert('RGBA')
    im = im.crop(im.getbbox())
    r = width / im.width
    im = im.resize((width, int(im.height * r)), Image.LANCZOS)
    pad = 60
    out = Image.new('RGBA', (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    a = im.split()[3]
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    shadow = Image.new('RGBA', im.size, (30, 10, 40, 120))
    sh.paste(shadow, (pad, pad + 26), a)
    out = Image.alpha_composite(out, sh.filter(ImageFilter.GaussianBlur(22)))
    out.alpha_composite(im, (pad, pad))
    return np.array(out)


def end_card(story):
    """static end-card layers: background, slogan lines, handle"""
    bg = np.zeros((H, W, 3), np.float32)
    top, bot = np.array([255, 232, 240]), np.array([236, 228, 255])
    y = np.linspace(0, 1, H)[:, None]
    bg[:] = (top * (1 - y) + bot * y)[:, None, :][:, :, ::-1].reshape(H, 1, 3)  # BGR
    yy, xx = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - 820) / 560) ** 2))[:, :, None]
    bg = bg * (1 - .25 * glow) + np.array([255, 255, 255]) * .25 * glow
    bg = np.clip(bg, 0, 255).astype(np.uint8)

    f1 = font('Poppins-ExtraBold.ttf', 92)
    l1 = Image.new('RGBA', (W, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(l1)
    t1 = 'Choose comfort.'
    d.text(((W - d.textlength(t1, font=f1)) / 2, 8), t1, font=f1, fill=NAVY + (255,))
    l2 = Image.new('RGBA', (W, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(l2)
    a, b = 'Choose ', 'Koolex.'
    x0 = (W - d.textlength(a + b, font=f1)) / 2
    d.text((x0, 8), a, font=f1, fill=NAVY + (255,))
    grad_text(l2, (x0 + d.textlength(a, font=f1), 8), b, f1)
    f3 = font('Poppins-SemiBold.ttf', 44)
    l3 = Image.new('RGBA', (W, 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(l3)
    h = story['end'].get('handle', '@koolex.shop')
    tw = d.textlength(h, font=f3)
    d.rounded_rectangle(((W - tw) / 2 - 34, 8, (W + tw) / 2 + 34, 82), 37, fill=(255, 255, 255, 235))
    d.text(((W - tw) / 2, 18), h, font=f3, fill=NAVY + (255,))
    return bg, np.array(l1), np.array(l2), np.array(l3)


# ---------------------------------------------------------------- compositing helpers
def blend(frame, spr, cx, cy, alpha=1.0, scale=1.0):
    """alpha-blend RGBA sprite (RGB order) centred at cx,cy onto BGR frame"""
    if alpha <= 0.003:
        return
    if abs(scale - 1) > 0.002:
        spr = cv2.resize(spr, (max(1, int(spr.shape[1] * scale)), max(1, int(spr.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = spr.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    s = spr[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    a = s[:, :, 3:4].astype(np.float32) * (alpha / 255.0)
    roi = frame[fy0:fy1, fx0:fx1].astype(np.float32)
    frame[fy0:fy1, fx0:fx1] = (roi * (1 - a) + s[:, :, 2::-1].astype(np.float32) * a).astype(np.uint8)


def grade(img, mood):
    """filmic grade + vignette, applied once per still"""
    f = img.astype(np.float32) / 255
    f = f * f * (3 - 2 * f) * .35 + f * .65                       # gentle S-curve
    if mood == 'cold':
        f = f * np.array([1.06, 1.0, .93])                          # BGR: cooler
    elif mood == 'warm':
        f = f * np.array([.92, 1.0, 1.07])
    lum = f.mean(2, keepdims=True)
    f = lum + (f - lum) * 1.06
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    r = np.sqrt(((xx - img.shape[1] / 2) / (img.shape[1] * .62)) ** 2 + ((yy - img.shape[0] / 2) / (img.shape[0] * .62)) ** 2)
    f = f * (1 - .38 * np.clip(r - .45, 0, 1) ** 1.6)[:, :, None]
    return np.clip(f * 255, 0, 255).astype(np.uint8)


def free_spot(img):
    """where the product can pop without covering a face: below faces, else above, else beside"""
    im = cv2.imread(img)
    if im is None:
        return W / 2, 1000
    h, w = im.shape[:2]
    sc = H / h
    fw = int(w * sc)
    g = cv2.cvtColor(cv2.resize(im, (fw, H)), cv2.COLOR_BGR2GRAY)
    det = cv2.CascadeClassifier(os.path.join(HERE, 'face.xml'))
    faces = list(det.detectMultiScale(g, 1.1, 5, minSize=(120, 120)))
    prof = cv2.CascadeClassifier(os.path.join(HERE, 'profile.xml'))
    faces += list(prof.detectMultiScale(g, 1.1, 4, minSize=(110, 110)))
    flip = cv2.flip(g, 1)
    faces += [(fw - x - w_, y, w_, h_) for x, y, w_, h_ in prof.detectMultiScale(flip, 1.1, 4, minSize=(110, 110))]
    off = (fw - W) / 2
    faces = [(x - off, y, fw_, fh) for x, y, fw_, fh in faces]
    if len(faces) == 0:
        return W / 2, 1000
    bot = max(y + fh for x, y, fw_, fh in faces)
    top = min(y for x, y, fw_, fh in faces)
    if bot + 290 <= 1180:
        return W / 2, max(900, bot + 290)
    if top - 290 >= 430:
        return W / 2, top - 290
    fx = np.mean([x + fw_ / 2 for x, y, fw_, fh in faces])
    return (300 if fx > W / 2 else 780), 1150


class Shot:
    """one scene still with a depth-driven camera move"""

    def __init__(self, img, depth, move, mood):
        src = cv2.imread(img)
        h, w = src.shape[:2]
        tw = SW; th = int(h * SW / w)
        if th < SH:
            th = SH; tw = int(w * SH / h)
        src = cv2.resize(src, (tw, th), interpolation=cv2.INTER_LANCZOS4)
        y0, x0 = (th - SH) // 2, (tw - SW) // 2
        src = src[y0:y0 + SH, x0:x0 + SW]
        k = np.array([[0, -.5, 0], [-.5, 3, -.5], [0, -.5, 0]], np.float32)      # light sharpen
        src = cv2.addWeighted(src, .65, cv2.filter2D(src, -1, k), .35, 0)
        self.src = grade(src, mood)
        d = cv2.imread(depth, cv2.IMREAD_GRAYSCALE)
        d = cv2.resize(d, (tw, th))[y0:y0 + SH, x0:x0 + SW]
        d = cv2.GaussianBlur(d, (0, 0), 9)
        # depth at the frame grid, half resolution (maps are upscaled)
        self.hw, self.hh = W // 2, H // 2
        dd = cv2.resize(d, (self.hw, self.hh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        self.d = dd
        gy, gx = np.mgrid[0:self.hh, 0:self.hw].astype(np.float32)
        self.u = (gx * 2 - W / 2 + 1) * OVER
        self.v = (gy * 2 - H / 2 + 1) * OVER
        self.move = move

    def frame(self, p):
        e = ease(p)
        m = self.move
        if m == 'push':
            z, a, ox, oy = 1.0 + .07 * e, .05 * e, 0, -10 * e
        elif m == 'pull':
            z, a, ox, oy = 1.08 - .07 * e, .05 * (1 - e), 0, 8 * e
        elif m == 'orbit':
            s = math.sin((e - .5) * math.pi)
            z, a, ox, oy = 1.045, .02, 46 * s, 0
        elif m == 'rise':
            z, a, ox, oy = 1.04 + .03 * e, .03, 0, 40 - 80 * e
        else:  # drift
            z, a, ox, oy = 1.03 + .03 * e, .02, 24 * (e - .5), 0
        zz = z * (1 + a * self.d)
        dx = ox * (self.d - .45)
        mx = SW / 2 + self.u / zz + dx
        my = SH / 2 + (self.v + oy) / zz
        mx = cv2.resize(mx, (W, H), interpolation=cv2.INTER_LINEAR)
        my = cv2.resize(my, (W, H), interpolation=cv2.INTER_LINEAR)
        return cv2.remap(self.src, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


class Particles:
    def __init__(self, kind, n, seed):
        r = np.random.default_rng(seed)
        self.kind = kind
        self.x, self.y = r.uniform(0, W, n), r.uniform(0, H, n)
        self.z = r.uniform(.3, 1, n)
        self.ph = r.uniform(0, 6.28, n)

    def draw(self, frame, t, amt=1.0):
        if amt <= 0:
            return
        lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        if self.kind == 'snow':
            y = (self.y + t * 90 * self.z) % H
            x = (self.x + 30 * np.sin(t * .8 + self.ph) * self.z) % W
            for xi, yi, zi in zip(x, y, self.z):
                c = int(150 + 100 * zi)
                cv2.circle(lay, (int(xi / 2), int(yi / 2)), max(1, int(zi * 3.2)), (c, c, c), -1, cv2.LINE_AA)
            lay = cv2.GaussianBlur(lay, (0, 0), 1.1)
        else:  # warm dust / bokeh motes
            y = (self.y - t * 18 * self.z) % H
            x = (self.x + 20 * np.sin(t * .5 + self.ph)) % W
            for xi, yi, zi, ph in zip(x, y, self.z, self.ph):
                tw = .5 + .5 * math.sin(t * 2 + ph)
                cv2.circle(lay, (int(xi / 2), int(yi / 2)), max(1, int(zi * 2.6)), (int(120 * tw), int(190 * tw), int(255 * tw)), -1, cv2.LINE_AA)
            lay = cv2.GaussianBlur(lay, (0, 0), 1.6)
        lay = cv2.resize(lay, (W, H), interpolation=cv2.INTER_LINEAR)
        cv2.addWeighted(frame, 1, lay, .75 * amt, 0, dst=frame)


# ---------------------------------------------------------------- 4. render
def render(story, wd, scenes, vt, total, silent):
    shots = {}

    def shot(i):
        if i not in shots:
            sc = story['scenes'][i]
            shots[i] = Shot(os.path.join(wd, 'img', f'{i:02d}.png'), os.path.join(wd, 'depth', f'{i:02d}.png'),
                            sc.get('move', 'push'), sc.get('mood', 'neutral'))
            for k in [k for k in shots if k < i - 1]:
                del shots[k]
        return shots[i]

    parts = {}
    caps = []
    cards, msgs = [], []
    for s in scenes:
        if s.get('card'):
            cards.append((s['start'] + .15, s['start'] + 2.8, card_sprite(s['card'])))
        if s.get('msg'):
            msgs.append((s['vstart'] - .2, s['end'] + XF / 2, msg_sprite(s['msg'], s.get('msg_from', ''))))
        if not s.get('cap'):
            for kind in ('snow', 'dust'):
                if s.get('fx') == kind:
                    parts[s['i']] = Particles(kind, 140 if kind == 'snow' else 70, 7 + s['i'])
            continue
        chunks = cap_chunks(s['cap'])
        L = sum(len(c) for c in chunks)
        t = s['vstart'] - .08
        span = s['vend'] - s['vstart'] + .25
        for c in chunks:
            d = span * len(c) / L
            caps.append((t, t + d, caption_sprite(c)))
            t += d
        for kind in ('snow', 'dust'):
            if s.get('fx') == kind:
                parts[s['i']] = Particles(kind, 140 if kind == 'snow' else 70, 7 + s['i'])
    hook = hook_sprite(story['scenes'][0].get('hook') or story['title'], story.get('hook_box', True))
    rev = next((s for s in scenes if s.get('reveal')), None)
    prod = product_sprite(rev['reveal'], 540) if rev else None
    spot = free_spot(os.path.join(wd, 'img', '%02d.png' % rev['i'])) if rev else (W / 2, 1000)
    note = note_sprite(rev['note'], rev.get('sign', '— Maa')) if rev and rev.get('note') else None
    film = story['end'].get('style') == 'film'
    if film:
        ebg, l1, l2, l3 = film_end(story, wd, len(scenes) - 1)
        eprod = None
    else:
        ebg, l1, l2, l3 = end_card(story)
        eprod = product_sprite(story['end'].get('product', 'pink'), 640)
    grain = [cv2.randn(np.zeros((H // 2, W // 2), np.uint8), 128, 22) for _ in range(6)]
    grain = [cv2.cvtColor(cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST), cv2.COLOR_GRAY2BGR) for g in grain]

    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '6M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', silent],
                          stdin=subprocess.PIPE)
    N = int(round(total * FPS))
    for n in range(N):
        t = n / FPS
        # ---- story picture with crossfades
        if t < vt + XF / 2:
            k = max(i for i, s in enumerate(scenes) if s['start'] <= t or i == 0)
            s = scenes[k]
            p = (t - s['start'] + XF / 2) / (s['end'] - s['start'] + XF)
            frame = shot(k).frame(p)
            if k in parts:
                parts[k].draw(frame, t, 1.0)
            # crossfade into next scene near the end
            if k + 1 < len(scenes) and t > s['end'] - XF / 2:
                s2 = scenes[k + 1]
                q = (t - (s['end'] - XF / 2)) / XF
                f2 = shot(k + 1).frame((t - s2['start'] + XF / 2) / (s2['end'] - s2['start'] + XF))
                if (k + 1) in parts:
                    parts[k + 1].draw(f2, t, 1.0)
                frame = cv2.addWeighted(frame, 1 - ease(q), f2, ease(q), 0)
            # crossfade out of the previous scene (first half of the fade lives here)
            elif k > 0 and t < s['start'] + XF / 2:
                s0 = scenes[k - 1]
                q = (t - (s['start'] - XF / 2)) / XF
                f0 = shot(k - 1).frame((t - s0['start'] + XF / 2) / (s0['end'] - s0['start'] + XF))
                frame = cv2.addWeighted(f0, 1 - ease(q), frame, ease(q), 0)
            # ---- real Koolhug reveal + mom's note
            if rev and rev['start'] <= t < rev['end'] + XF / 2:
                pt = t - rev['vstart']
                a = min(1, max(0, (rev['end'] + XF / 2 - t) / (XF * .8)))
                if pt > -.1:
                    sp = spring(pt / .9)
                    cx, cy0 = spot
                    cy = cy0 + 500 - 500 * sp + 10 * math.sin(t * 2.2)
                    glow = np.zeros((H // 4, W // 4, 3), np.uint8)
                    cv2.circle(glow, (int(cx / 4), int(cy / 4)), 80, (120, 200, 255), -1, cv2.LINE_AA)
                    glow = cv2.resize(cv2.GaussianBlur(glow, (0, 0), 28), (W, H))
                    cv2.addWeighted(frame, 1, glow, .55 * min(1, pt / .6) * a, 0, dst=frame)
                    nt = rev['vstart'] + (rev['vend'] - rev['vstart']) * rev.get('note_at', .5)
                    sc_ = .62 + .38 * min(1, sp)
                    if note is not None and t > nt:
                        m_ = ease((t - nt) / .6)
                        sc_ *= 1 - .38 * m_
                        cy += (1230 - cy0) * m_
                        cx += ((280 if spot[0] >= W / 2 else 800) - cx) * m_
                    blend(frame, prod, cx, cy, min(1, pt / .35) * a, sc_)
                    if note is not None and t > nt:
                        q = ease_out((t - nt) / .55)
                        blend(frame, note, W / 2 + 40, min(1060, max(560, cy0)) + 140 * (1 - q), q * a, .9 + .08 * q)
        else:
            frame = None
        # ---- end card
        if t >= vt - XF / 2:
            et = t - (vt - XF / 2)
            ef = ebg.copy()
            if film:
                q = ease((et - .5) / 1.4)
                blend(ef, l1, W / 2, 880 + 20 * (1 - q), q)
                q = ease((et - 2.4) / 1.2)
                blend(ef, l2, W / 2, 1180, q)
            else:
                sp = spring((et - .15) / 1.0)
                blend(ef, eprod, W / 2, 760 + 120 * (1 - min(1, sp)) + 12 * math.sin(et * 2), min(1, et / .4), .8 + .2 * min(1.05, sp))
                for k_, (lay, y) in enumerate(((l1, 1290), (l2, 1405))):
                    q = ease_out((et - .45 - k_ * .28) / .5)
                    blend(ef, lay, W / 2, y + 40 * (1 - q), q)
                q = ease_out((et - 1.2) / .5)
                blend(ef, l3, W / 2, 1540, q)
            if frame is None:
                frame = ef
            else:
                q = ease(et / XF)
                frame = cv2.addWeighted(frame, 1 - q, ef, q, 0)
        # ---- hook title (visible at t=0 so it is also the cover)
        if t < 3.6:
            a = 1 if t < 3.0 else 1 - (t - 3.0) / .6
            blend(frame, hook, W / 2, 360 - 6 * t, a)
        # ---- chapter cards and phone message
        for a0, a1, spr in cards:
            if a0 <= t < a1:
                blend(frame, spr, W / 2, 400, min(1, (t - a0) / .5, (a1 - t) / .5))
        for a0, a1, spr in msgs:
            if a0 <= t < a1:
                q = ease_out((t - a0) / .5)
                blend(frame, spr, W / 2, 1250 + 60 * (1 - q), min(q, (a1 - t) / .4))
        # ---- subtitles
        if t < vt:
            for a0, a1, spr in caps:
                if a0 <= t < a1:
                    q = ease_out((t - a0) / .18)
                    blend(frame, spr, W / 2, 1420 + 14 * (1 - q), min(1, q * 1.4) * min(1, (a1 - t) / .1), .96 + .04 * q)
        # ---- film grain
        cv2.addWeighted(frame, 1, grain[n % 6], .07, -.07 * 128, dst=frame)
        ff.stdin.write(frame.tobytes())
        if n % 150 == 0:
            log(f'frame {n}/{N}')
    ff.stdin.close()
    ff.wait()


# ---------------------------------------------------------------- 5. sound
def score(m, total, vt, rev_t, A, bpm=66):
    SR = A.SR
    beat = 60 / bpm; bar = 4 * beat
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]      # Am F C G
    tb = np.arange(int(bar * SR)) / SR
    R = np.random.default_rng(3)

    def pno(f, d):
        n = int(d * SR); t = np.arange(n) / SR
        x = np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) * np.exp(-t * 2.5) + .15 * np.sin(6 * np.pi * f * t) * np.exp(-t * 5)
        return A.lp(x * np.exp(-t * 1.3) * np.minimum(1, t / .008), 3500)

    b = 0
    while b * bar < total + bar:
        t0 = b * bar
        ch = prog[b % 4]
        hi = rev_t is not None and t0 >= rev_t - bar * .5
        pad = sum(np.sin(2 * np.pi * A.mtf(x - 12) * tb) + .5 * np.sin(2 * np.pi * A.mtf(x - 12) * 1.003 * tb) +
                  (.35 * np.sin(2 * np.pi * A.mtf(x) * 1.001 * tb) if hi else 0) for x in ch)
        pad = A.lp(pad, 900 if not hi else 1600) * np.minimum(1, tb / 1.5) * np.minimum(1, (bar - tb) / 1.0)
        m.add(m.mus, pad, t0, .03 if not hi else .045)
        arp = [ch[0] + 12, ch[2] + 12, ch[1] + 24, ch[2] + 12, ch[0] + 24, ch[2] + 12, ch[1] + 24, ch[2] + 12]
        steps = 8 if hi else 4
        for k in range(steps):
            vel = .055 if k % 2 == 0 else .04
            m.add(m.mus, pno(A.mtf(arp[(k * (8 // steps)) % 8]), bar / steps * 3), t0 + k * bar / steps + R.uniform(0, .015), vel)
        m.add(m.mus, pno(A.mtf(ch[0] - 12), bar * 1.2), t0, .1)
        b += 1
    # final resolve chord under the end card
    for i_, x in enumerate([57, 64, 69, 72, 76]):
        m.add(m.mus, pno(A.mtf(x), 4.5), vt + .2 + i_ * .07, .07)
    e = int(total * SR); fe = int(1.4 * SR)
    m.mus[e - fe:e] *= np.linspace(1, 0, fe) ** 1.5
    m.mus[e:] = 0


def stage_sound(story, wd, scenes, vt, total, out):
    sys.path.insert(0, os.path.join(ROOT, 'engine'))
    import audio as A
    m = A.Mix(total)
    rev = next((s for s in scenes if s.get('reveal')), None)
    score(m, total, vt, rev['vstart'] if rev else story.get('swell_at'), A, story.get('bpm', 66))
    sfx = story.get('sfx', True)
    for s in scenes:
        if s.get('say'):
            m.voice(os.path.join(wd, 'vo', f"{s['i']:02d}.wav"), s['vstart'])
        if s['i'] > 0 and sfx:
            m.sfx('swish', s['start'], .55)
    if rev:
        m.sfx('rise', rev['vstart'] - .25, .7)
        m.sfx('chime', rev['vstart'] + .15, .8)
        if rev.get('note'):
            m.sfx('swish', rev['vstart'] + (rev['vend'] - rev['vstart']) * rev.get('note_at', .5), .5)
    if sfx:
        m.sfx('whoosh', vt - .1, .6)
        m.sfx('ding', vt + .5, .55)
    m.render(out)


# ---------------------------------------------------------------- main
def contact_sheet(mp4, scenes, vt, out):
    ts = [.3] + [(s['vstart'] + s['vend']) / 2 for s in scenes] + [vt + 2.5]
    ims = []
    for t in ts:
        p = out + f'.{t:.2f}.jpg'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', mp4, '-frames:v', '1', '-vf', 'scale=270:480', p], check=True)
        ims.append(cv2.imread(p)); os.remove(p)
    cols = 5
    rows = (len(ims) + cols - 1) // cols
    sheet = np.full((rows * 490, cols * 280, 3), 30, np.uint8)
    for k, im in enumerate(ims):
        r, c = divmod(k, cols)
        sheet[r * 490 + 5:r * 490 + 485, c * 280 + 5:c * 280 + 275] = im
    cv2.imwrite(out, sheet)


def make(story_path, wd=None, out=None):
    global XF
    story = json.load(open(story_path))
    XF = float(story.get('xf', XF))
    sid = story['id']
    wd = wd or os.path.join(ROOT, 'work', 'story-' + sid)
    os.makedirs(wd, exist_ok=True)
    out = out or os.path.join(ROOT, 'out', sid + '.mp4')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    stage_images(story, wd)
    stage_depth(story, wd)
    stage_voice(story, wd)
    scenes, vt, total = timeline(story, wd)
    log('timeline', [(round(s['start'], 2), round(s['end'], 2)) for s in scenes], 'story end', round(vt, 2), 'total', round(total, 2))
    silent, mix = os.path.join(wd, 'video.mp4'), os.path.join(wd, 'mix.wav')
    render(story, wd, scenes, vt, total, silent)
    stage_sound(story, wd, scenes, vt, total, mix)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-shortest', out], check=True)
    contact_sheet(out, scenes, vt, os.path.splitext(out)[0] + '_sheet.jpg')
    log('done', out, round(total, 2), 's')
    return out


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'plan':                  # python engine.py plan <story.json>... -> matrix of (story, scene)
        print(json.dumps([{'story': f, 'scene': i} for f in a[1:] for i in range(len(json.load(open(f))['scenes']))]))
    elif a[0] == 'still':               # python engine.py still <scene index> <story.json> <workdir>
        st = json.load(open(a[2]))
        if int(a[1]) < len(st['scenes']):
            stage_images(st, a[3], int(a[1]))
    else:
        make(a[0], a[1] if len(a) > 1 else None, a[2] if len(a) > 2 else None)
