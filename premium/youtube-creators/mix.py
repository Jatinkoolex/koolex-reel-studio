import os, sys
os.environ['RDIR'] = '/home/claude/yt/mix'; os.environ['BPM'] = '84'; os.environ['MUSV'] = '0.40'
sys.argv = ['render.py']
sys.path.insert(0, '/home/claude/koolex-reel-studio/studio'); sys.path.insert(0, '/home/claude/koolex-reel-studio/engine')
import importlib.util
spec = importlib.util.spec_from_file_location('rr', '/home/claude/koolex-reel-studio/studio/render.py')
src = open('/home/claude/koolex-reel-studio/studio/render.py').read()
src = src.split("\nif __name__")[0]
cut = src.find('def main')
exec(compile(src if cut < 0 else src[:cut], 'render.py', 'exec'), globals())
import audio
m = audio.Mix(132.3)
m.music('cine', drop=None, bpm=84)
cuts=[5.10,11.92,17.70,25.94,31.96,39.08,49.22,55.10,61.98,70.62,76.74,86.45,92.80,100.12,107.84,113.38,124.02]
H=[(c-.15,'whoosh',.28) for c in cuts]
H+=[(x,'pop',.35) for x in (6.7,9.95,17.75,18.85,19.6,26.76,34.3,35.75,37.6,43.4,45.3,73.5,75.1,88.12,88.8,89.6,93.96,95.54,98.16)]
H+=[(x,'tick',.3) for x in (50.9,51.68,52.32,52.92,53.62,54.28)]
H+=[(0.05,'chime',.5),(23.2,'chime',.35),(46.4,'chime',.4),(73.3,'chime',.5),(87.0,'chime',.4),(121.0,'chime',.35),(128.0,'chime',.5)]
for tt,k,g in H: m.sfx(k,tt,g)
m.render('/home/claude/yt/mix/mix.wav')
print('mixed')
