# Records several takes of the film's narration, scores them, keeps all.
import os,sys,json,concurrent.futures as cf
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0]=[R+'/cine',R+'/studio']
import voice
d=os.path.dirname(os.path.abspath(__file__)); L=json.load(open(d+'/script.json')); out=d+'/takes'; os.makedirs(out,exist_ok=True)
T=' '.join(l['t'] for l in L['lines']); base=L['style']
def go(j):
    n,v,k=j
    try:
        w=voice.gemini([(l['t'],l.get('s') or base) for l in L['lines']],v) if k=='g' else voice.sarvam(T,v)
        open(f'{out}/{n}.wav','wb').write(w); r=voice.judge(w,T); return n,r
    except Exception as e: return n,{'error':str(e)[:300]}
res={}
for j in [(f'{v}{i}',v,'g') for i in L.get('n',[1,2]) for v in L['voices']]+[(v+'1',v,'s') for v in L.get('sarvam',[])]:
    n,r=go(j); res[n]=r; print(n,json.dumps(r,ensure_ascii=False),flush=True)
json.dump(res,open(out+'/scores.json','w'),ensure_ascii=False,indent=1)
