"""Product lab (runs on GitHub, where AI model downloads work).
For every photo in assets/img: 4x sharp upscale, depth map (for 2.5D camera moves), and a 3D model (GLB) for spins.
Outputs: assets/hd/<name>.png, assets/depth/<name>.png, assets/3d/<name>.glb
Models: Real-ESRGAN x4plus (BSD-3), Depth Anything V2 Small (Apache-2.0), TripoSR (MIT).
"""
import os, sys, glob, subprocess, urllib.request
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = sorted(glob.glob(os.path.join(ROOT, 'assets/img/*.png')))
step = sys.argv[1] if len(sys.argv) > 1 else 'all'
for d in ('hd', 'depth', '3d'):
    os.makedirs(os.path.join(ROOT, 'assets', d), exist_ok=True)


def flat(im, bg=(255, 255, 255)):
    im = im.convert('RGBA'); b = Image.new('RGBA', im.size, bg + (255,)); b.alpha_composite(im); return b.convert('RGB')


if step in ('all', 'hd'):
    import torch, spandrel
    w = '/tmp/RealESRGAN_x4plus.pth'
    if not os.path.exists(w):
        urllib.request.urlretrieve('https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth', w)
    m = spandrel.ModelLoader().load_from_file(w).eval()
    for p in IMG:
        im = Image.open(p).convert('RGBA'); a = im.split()[-1]
        x = torch.from_numpy(np.asarray(flat(im), np.float32) / 255).permute(2, 0, 1)[None]
        with torch.no_grad():
            y = m(x)[0].clamp(0, 1).permute(1, 2, 0).numpy()
        out = Image.fromarray((y * 255).round().astype(np.uint8)).convert('RGBA')
        out.putalpha(a.resize(out.size, Image.LANCZOS))
        out.save(os.path.join(ROOT, 'assets/hd', os.path.basename(p)))
        print('hd', p, out.size)

if step in ('all', 'depth'):
    from transformers import pipeline
    pipe = pipeline('depth-estimation', model='depth-anything/Depth-Anything-V2-Small-hf')
    for p in IMG:
        src = os.path.join(ROOT, 'assets/hd', os.path.basename(p))
        im = Image.open(src if os.path.exists(src) else p)
        d = pipe(flat(im))['depth'].resize(im.size)
        d.save(os.path.join(ROOT, 'assets/depth', os.path.basename(p)))
        print('depth', p)

if step in ('all', '3d'):
    tsr = '/tmp/TripoSR'
    if not os.path.exists(tsr):
        subprocess.run(['git', 'clone', '-q', '--depth', '1', 'https://github.com/VAST-AI-Research/TripoSR', tsr], check=True)
    for p in IMG:
        name = os.path.splitext(os.path.basename(p))[0]
        out = f'/tmp/tsr_{name}'
        r = subprocess.run([sys.executable, 'run.py', p, '--output-dir', out, '--device', 'cpu', '--model-save-format', 'glb',
                            '--mc-resolution', '256', '--bake-texture', '--texture-resolution', '1024'], cwd=tsr)
        g = glob.glob(out + '/**/*.glb', recursive=True)
        if g:
            os.replace(g[0], os.path.join(ROOT, 'assets/3d', name + '.glb'))
            print('3d', name, 'ok')
        else:
            print('3d', name, 'FAILED', r.returncode)
