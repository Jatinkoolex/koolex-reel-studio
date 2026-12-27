import sys
VLOG = []
"""Script (JSON) -> Sarvam voice line by line -> exact timing table -> premium reel.
Usage: python studio/creator.py creators/C01_x.json"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def main(path):
    s = json.load(open(path))
    name = s['name']
    work = os.path.join(ROOT, 'work', name)
    os.makedirs(work, exist_ok=True)
    v = s.get('voice', {})
    for k_, e_ in (('speaker', 'SARVAM_SPEAKER'), ('pace', 'SARVAM_PACE'), ('pitch', 'SARVAM_PITCH'), ('models', 'SARVAM_MODELS')):
        if k_ in v:
            os.environ[e_] = str(v[k_])
    import tts
    SR = 48000
    gap = float(s.get('gap', 0.28))
    out, tab, t = [], [], 0.25
    out.append(np.zeros(int(SR * .25), np.float32))
    for i, l in enumerate(s['lines']):
        raw = os.path.join(work, 'l%02d.wav' % i)
        if not os.path.exists(raw):
            tts.SPEAKER = l.get('speaker', os.environ.get('SARVAM_SPEAKER', tts.SPEAKER))
            try:
                if os.environ.get('VOICE_ENGINE') == 'edge':
                    raise RuntimeError('using free voice')
                tts.speak(l['say'], raw)
                VLOG.append(f"line {len(VLOG) + 1}: sarvam {tts._state().get('model')} {tts.SPEAKER}")
            except Exception as e:
                # Sarvam out of credit: free Microsoft neural Hindi voice, same gender as the chosen Sarvam voice
                print('voice fallback:', str(e)[:160], flush=True)
                VLOG.append(f"line {len(VLOG) + 1}: FREE VOICE ({str(e)[:200]})")
                os.environ['VOICE_ENGINE'] = 'edge'
                male = tts.SPEAKER in ('aditya', 'kabir', 'rohan', 'abhilash', 'karun', 'hitesh', 'anand', 'rahul', 'amit')
                mp3 = raw[:-4] + '.mp3'
                import time
                for t_ in range(5):
                    r_ = subprocess.run([sys.executable, '-m', 'edge_tts', '--voice', 'hi-IN-MadhurNeural' if male else 'hi-IN-SwaraNeural',
                                         '--rate=+18%', '--text', l['say'], '--write-media', mp3])
                    if r_.returncode == 0 and os.path.exists(mp3) and os.path.getsize(mp3) > 1000:
                        break
                    time.sleep(8 * (t_ + 1))
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ar', '48000', '-ac', '1', raw], check=True)
        clip = os.path.join(work, 'c%02d.wav' % i)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af',
                        'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse',
                        '-ar', str(SR), '-ac', '1', clip], check=True)
        a, _ = sf.read(clip, dtype='float32')
        tab.append({'start': round(t, 3), 'end': round(t + len(a) / SR, 3), 'text': l['cap'], **{k: l[k] for k in ('big', 'lead', 'emoji', 'cta_head', 'cta_steps', 'cta_emoji') if k in l}})
        out.append(a)
        t += len(a) / SR
        g = gap + (0.15 if l['cap'].rstrip().endswith(('?', '.')) else 0)
        out.append(np.zeros(int(SR * g), np.float32))
        t += g
    out.append(np.zeros(int(SR * float(s.get('end_hold', .4))), np.float32))
    voice = np.concatenate(out)
    voice = voice / max(1e-6, np.abs(voice).max()) * 0.89
    wav = os.path.join(work, 'voice.wav')
    sf.write(wav, voice, SR)
    json.dump(tab, open(os.path.join(work, 'timing_table.json'), 'w'), ensure_ascii=False, indent=0)
    print('timing', json.dumps(tab, ensure_ascii=False))
    seed = int(s.get('seed', abs(hash(name)) % 10000))
    if s.get('engine') == 'pop':
        import pop
        src, reel = pop.make(tab, wav, work, name, seed, s)
    elif s.get('engine') == 'founder':
        import founder
        src, reel = founder.make(tab, wav, work, name, seed, s)
    else:
        import premium
        src, reel = premium.make(tab, wav, work, name, seed, s.get('style', ''))
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    dst = os.path.join(ROOT, 'out', name + '.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '7M',
                    '-bufsize', '14M', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', dst], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-b:a', '192k', os.path.join(ROOT, 'out', name + '-voice.mp3')], check=True)
    open(os.path.join(ROOT, 'out', name + '-voice.txt'), 'w').write('\n'.join(VLOG))
    print('music', getattr(reel, 'music', None), 'done', dst)


if __name__ == '__main__':
    main(sys.argv[1])
