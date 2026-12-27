"""python audition.py scripts/X.json outdir voice1 voice2 ...   ("g:Achird" = Google, others = Sarvam v4). Saves every take + report.json"""
import concurrent.futures as cf, json, os, subprocess, sys
import voice as v
spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
text = ' '.join(l['say'] for l in spec['lines']); base = spec.get('style', 'warm, relaxed, talking to a friend')
def one(n):
    try:
        w = v.gemini([(l['say'], l.get('tone') or base) for l in spec['lines']], n[2:]) if n.startswith('g:') else v.sarvam(text, n, pace=spec.get('pace', 1.0), temp=.8)
        f = os.path.join(out, n.replace(':', '_')); open(f + '.wav', 'wb').write(w)
        d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f + '.wav']))
        r = {'voice': n, 'file': f + '.wav', 'dur': round(d, 1), **v.judge(w, text)}
    except Exception as e:
        r = {'voice': n, 'score': None, 'error': str(e)[:300]}
    print(json.dumps(r, ensure_ascii=False), flush=True); return r
with cf.ThreadPoolExecutor(3) as ex:
    rep = list(ex.map(one, sys.argv[3:]))
json.dump(rep, open(os.path.join(out, 'report.json'), 'w'), ensure_ascii=False, indent=1)
