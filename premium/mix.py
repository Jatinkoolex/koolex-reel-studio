import os, sys
os.environ['RDIR'] = '/home/claude/b13/mix'; os.environ['BPM'] = '120'; os.environ['MUSV'] = '0.45'
sys.argv = ['render.py']
sys.path.insert(0, '/home/claude/koolex-reel-studio/studio'); sys.path.insert(0, '/home/claude/koolex-reel-studio/engine')
import importlib.util
spec = importlib.util.spec_from_file_location('rr', '/home/claude/koolex-reel-studio/studio/render.py')
src = open('/home/claude/koolex-reel-studio/studio/render.py').read()
src = src.split("\nif __name__")[0]
cut = src.find('def main')
exec(compile(src if cut < 0 else src[:cut], 'render.py', 'exec'), globals())
import audio
m = audio.Mix(30.6)
m.music('synth', drop=5.36, bpm=120)
H = [(1.70,'whoosh',.9)] + [(x,'thump',.55) for x in (1.88,2.6,3.44,4.24)] + [(5.12,'impact',1),(5.36,'impact',1),(5.08,'scratch',.5),
 (6.1,'whoosh',.8),(7.54,'pop',1),(8.44,'pop',1),(9.7,'chime',.9),(10.95,'rise',1),(11.36,'whoosh',.7),(11.86,'pop',1)]
H += [(12.0+i*.075,'tick',.8) for i in range(12)] + [(13.0,'pop',.8),(13.2,'pop',.8),(13.4,'pop',.8),(13.9,'swish',.8),(14.9,'impact',1),(14.95,'chime',1),
 (15.52,'whoosh',.8)] + [(x,'ding',.7) for x in (16.62,17.14,17.84,18.30)] + [(18.76,'impact',.8),(18.8,'chime',1),(19.6,'whoosh',.6)]
H += [(x,'pop',.9) for x in (19.88,20.18,20.50)] + [(x+.25,'tick',.9) for x in (19.88,20.18,20.50)] + [(20.98,'impact',1),(22.1,'whoosh',.6),(22.6,'pop',.7),(22.86,'pop',.7),(23.1,'chime',1),(24.44,'whoosh',.8),(24.85,'pop',.8)]
H += [(25.30+i*.07,'tick',.9) for i in range(5)] + [(25.66,'ding',.6),(25.92,'pop',1)] + [(x,'pop',.8) for x in (25.56,26.54,27.54)] + [(28.3,'chime',1)]
for tt,k,g in H: m.sfx(k,tt,g)
m.voice('/home/claude/b13/mix/voice.wav', 0.0)
m.render('/home/claude/b13/mix/mix.wav')
print('mixed')
