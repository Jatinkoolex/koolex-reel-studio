"""Koolex reel from an existing voice track: scenes timed to the real audio, voice added as one untouched track."""
import sys, os, json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT+'/engine')
import make_reel as M, audio
D=os.environ['RDIR']          # patched runtime (custom components); assets still from SKILL
TAB=json.load(open(D+'/timing_table.json')); VOICE=D+'/voice.wav'; AEND=TAB[-1]['end']
def build_timing(spec,out,voice_on):
    sc=spec['scenes']; starts=[]
    for i,s in enumerate(sc):
        a=s['segs'][0]-1
        starts.append(0.0 if i==0 else round((TAB[a-1]['end']+TAB[a]['start'])/2,3))
    res=[]
    for i,s in enumerate(sc):
        a,b=s['segs'][0]-1,s['segs'][1]-1; st=starts[i]; vo0=TAB[a]['start']
        end=starts[i+1] if i+1<len(sc) else AEND+s.get('hold',3.0)
        ph=[{'t':TAB[k]['text'],'start':round(TAB[k]['start']-vo0,3),'end':round(TAB[k]['end']-vo0,3),'wav':None,'fx':None} for k in range(a,b+1)]
        d=dict(s); d.update({'start':st,'lead':round(vo0-st,3),'dur':round(end-st,3),'vo0':vo0,'phrases':ph})
        d['items']=M.resolve(s.get('items',[]),ph,ph[-1]['end']); res.append(d)
    return res, round(res[-1]['start']+res[-1]['dur'],3), True
M.build_timing=build_timing
_r=audio.Mix.render
MUSV=float(os.environ.get('MUSV','0.5'))
def render(self,out,gate=None):
    self.voice(VOICE,0.0); self.mus*=MUSV; return _r(self,out,gate)
audio.Mix.render=render
BPM=float(os.environ.get('BPM','104'))
_m=audio.Mix.music
audio.Mix.music=lambda self,style='tense_bright',drop=None,bpm=104:_m(self,style,drop,BPM)

import numpy as np
def chip_music(self,drop=None,bpm=140):
    SR=audio.SR;beat=60/bpm;bar=4*beat;T=self.T;R=np.random.default_rng(3)
    minor=[[57,60,64],[53,57,60],[55,59,62],[52,55,59]];major=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]]
    if drop is None: drop=T*.3
    def sq(f,d,duty=.5):
        n=int(d*SR);t=np.arange(n)/SR;w=np.where((t*f)%1<duty,1.,-1.);return audio.lp(w,5000)
    def tri(f,d):
        n=int(d*SR);t=np.arange(n)/SR;return 2*np.abs(2*((t*f)%1)-1)-1
    b=0
    while b*bar<T+bar:
        t0=b*bar;hi=t0>=drop-bar*.25;ch=(major if hi else minor)[b%4]
        for k in range(8):
            n=ch[[0,1,2,1,0,2,1,2][k]]+12+(12 if hi and k%4==3 else 0);d=beat/2*.9
            self.add(self.mus,sq(audio.mtf(n),d,.25)*np.exp(-np.arange(int(d*SR))/SR*5),t0+k*beat/2,.05 if hi else .035)
        for k in range(8 if hi else 4):
            d=beat/(2 if hi else 1)*.85;self.add(self.mus,tri(audio.mtf(ch[0]-24),d)*np.minimum(1,(d-np.arange(int(d*SR))/SR)/.02),t0+k*d/.85,.16)
        for k in range(4):
            n=int(.25*SR);t=np.arange(n)/SR;f=50+110*np.exp(-t*30)
            if hi or k%2==0: self.add(self.mus,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*12),t0+k*beat,.42)
            if k%2==1 and hi:
                n2=int(.15*SR);self.add(self.mus,audio.hp(R.normal(0,1,n2),2000)*np.exp(-np.arange(n2)/SR*30),t0+k*beat,.1)
        for k in range(16 if hi else 8):
            n=int(.03*SR);self.add(self.mus,audio.hp(R.normal(0,1,n),8000)*np.exp(-np.arange(n)/SR*140),t0+k*bar/(16 if hi else 8),.05)
        b+=1
    if drop>1.6:
        n=int(1.6*SR);t=np.arange(n)/SR;self.add(self.mus,sq(220*2**(t*3),1.6,.5)[:n]*(t/1.6)**2*.6,drop-1.6,.05)
    e=int(T*SR);fe=int(2.0*SR);self.mus[e-fe:e]*=np.linspace(1,0,fe)**1.4;self.mus[e:]=0
_m2=audio.Mix.music
audio.Mix.music=lambda self,style='tense_bright',drop=None,bpm=104: chip_music(self,drop,BPM) if style=='chip' else _m2(self,style,drop,bpm)

def funk_music(self,drop=None,bpm=112):
    SR=audio.SR;beat=60/bpm;bar=4*beat;T=self.T;R=np.random.default_rng(5)
    pre=[[50,53,57,60],[46,50,53,57],[48,52,55,58],[45,48,52,55]];post=[[53,57,60,64],[50,53,57,60],[46,50,53,57],[48,52,55,59]]
    if drop is None: drop=T*.3
    def saw(f,d):
        n=int(d*SR);t=np.arange(n)/SR;return audio.lp(2*((t*f)%1)-1,2600)*np.exp(-t*9)
    b=0
    while b*bar<T+bar:
        t0=b*bar;hi=t0>=drop-bar*.25;ch=(post if hi else pre)[b%4]
        for k in [0.5,1.5,2.75,3.5] if hi else [1.5,3.5]:
            self.add(self.mus,sum(saw(audio.mtf(m+12),.22) for m in ch),t0+k*beat,.03)
        bl=[(0,0),(0.75,12),(1.5,0),(2,7),(2.5,12),(3.25,0),(3.5,10)] if hi else [(0,0),(2,0),(3.5,7)]
        for st,iv in bl:
            d=beat*.45;n=int(d*SR);t=np.arange(n)/SR;f=audio.mtf(ch[0]-12+iv)
            self.add(self.mus,np.tanh(3*np.sin(2*np.pi*f*t))*np.exp(-t*7),t0+st*beat,.17)
        for k in range(4):
            n=int(.3*SR);t=np.arange(n)/SR;f=48+100*np.exp(-t*30)
            if k in (0,2) or (hi and k==3): self.add(self.mus,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*10),t0+k*beat+(0.5*beat if k==3 else 0),.45)
            if k in (1,3) and hi:
                n2=int(.18*SR);cl_=audio.hp(audio.lp(R.normal(0,1,n2),3500),900)*np.exp(-np.arange(n2)/SR*22)
                for dd in (0,.012,.024): self.add(self.mus,cl_,t0+k*beat+dd,.09)
        for k in range(16 if hi else 8):
            n=int(.035*SR);self.add(self.mus,audio.hp(R.normal(0,1,n),7500)*np.exp(-np.arange(n)/SR*120),t0+k*bar/(16 if hi else 8),.07 if k%2 else .045)
        b+=1
    if drop>1.6:
        n=int(1.6*SR);t=np.arange(n)/SR;self.add(self.mus,audio.lp(audio.hp(R.normal(0,1,n),1500)*(t/1.6)**2.5,7000),drop-1.6,.14)
    e=int(T*SR);fe=int(2.0*SR);self.mus[e-fe:e]*=np.linspace(1,0,fe)**1.4;self.mus[e:]=0
_m3=audio.Mix.music
audio.Mix.music=lambda self,style='tense_bright',drop=None,bpm=104: funk_music(self,drop,BPM) if style=='funk' else _m3(self,style,drop,bpm)

def synth_music(self,drop=None,bpm=100):
    SR=audio.SR;beat=60/bpm;bar=4*beat;T=self.T;R=np.random.default_rng(9)
    pre=[[57,60,64],[53,57,60],[55,59,62],[52,55,59]];post=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]
    if drop is None: drop=T*.3
    tb=np.arange(int(bar*SR))/SR
    def sawv(f,t): return 2*((t*f)%1)-1
    b=0
    while b*bar<T+bar:
        t0=b*bar;hi=t0>=drop-bar*.25;ch=(post if hi else pre)[b%4]
        pad=sum(sawv(audio.mtf(m),tb)+sawv(audio.mtf(m)*1.006,tb) for m in ch)
        pad=audio.lp(audio.lp(pad,900 if not hi else 1500),1800)*np.minimum(1,tb/.4)*np.minimum(1,(bar-tb)/.3)
        self.add(self.mus,pad,t0,.03)
        for k in range(16 if hi else 8):
            m=[ch[0],ch[1],ch[2],ch[1]+12][k%4]+12;d=bar/(16 if hi else 8);n=int(d*.9*SR);t=np.arange(n)/SR
            self.add(self.mus,(np.sign(np.sin(2*np.pi*audio.mtf(m)*t))*.5+np.sin(2*np.pi*audio.mtf(m)*t))*np.exp(-t*8),t0+k*d,.03)
        for k in range(8):
            d=beat/2;n=int(d*.9*SR);t=np.arange(n)/SR;f=audio.mtf(ch[0]-24+(12 if k%2 else 0))
            if hi or k%2==0: self.add(self.mus,audio.lp(sawv(f,t),700)*np.exp(-t*5),t0+k*d,.2)
        for k in range(4):
            n=int(.32*SR);t=np.arange(n)/SR;f=45+110*np.exp(-t*28)
            if hi or k==0: self.add(self.mus,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9),t0+k*beat,.45)
            if k in (1,3) and (hi or k==3):
                n2=int(.55*SR);sn=audio.lp(audio.hp(R.normal(0,1,n2),700),6000)*np.exp(-np.arange(n2)/SR*7)*(np.arange(n2)<int(.32*SR))
                self.add(self.mus,sn,t0+k*beat,.12)
        b+=1
    if drop>1.6:
        n=int(1.6*SR);t=np.arange(n)/SR;self.add(self.mus,audio.lp(audio.hp(R.normal(0,1,n),1500)*(t/1.6)**2.5,7000),drop-1.6,.15)
    e=int(T*SR);fe=int(2.0*SR);self.mus[e-fe:e]*=np.linspace(1,0,fe)**1.4;self.mus[e:]=0
_m4=audio.Mix.music
audio.Mix.music=lambda self,style='tense_bright',drop=None,bpm=104: synth_music(self,drop,BPM) if style=='synth' else _m4(self,style,drop,bpm)

def explainer_music(self,drop=None,bpm=104):
    SR=audio.SR;beat=60/bpm;bar=4*beat;T=self.T;R=np.random.default_rng(11)
    prog=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]]
    if drop is None: drop=T*.3
    def mar(f,d):
        n=int(d*SR);t=np.arange(n)/SR;return (np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*30))*np.exp(-t*6)
    mel=[0,2,1,2,0,1,2,1]
    b=0
    while b*bar<T+bar:
        t0=b*bar;hi=t0>=drop-bar*.25;ch=prog[b%4]
        for k in range(8):
            m=ch[mel[k]]+12+(12 if hi and k in (3,7) else 0)
            if hi or k%2==0: self.add(self.mus,mar(audio.mtf(m),beat*.9),t0+k*beat/2+(0.04 if k%2 else 0),.07)
        for k in (0,2.5) if hi else (0,):
            self.add(self.mus,mar(audio.mtf(ch[0]-12),beat*1.5)*1.3,t0+k*beat,.16)
        for k in range(4):
            n=int(.25*SR);t=np.arange(n)/SR;f=55+90*np.exp(-t*30)
            if hi and k in (0,2): self.add(self.mus,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*12),t0+k*beat,.35)
            if hi and k in (1,3):
                n2=int(.12*SR);c=audio.hp(audio.lp(R.normal(0,1,n2),4000),1200)*np.exp(-np.arange(n2)/SR*30)
                for dd in (0,.01,.02): self.add(self.mus,c,t0+k*beat+dd,.06)
        for k in range(8):
            n=int(.06*SR);sh=audio.hp(R.normal(0,1,n),6000)*np.sin(np.linspace(0,np.pi,n))
            self.add(self.mus,sh,t0+k*beat/2,.045 if k%2 else .025)
        b+=1
    e=int(T*SR);fe=int(2.0*SR);self.mus[e-fe:e]*=np.linspace(1,0,fe)**1.4;self.mus[e:]=0
_m5=audio.Mix.music
audio.Mix.music=lambda self,style='tense_bright',drop=None,bpm=104: explainer_music(self,drop,BPM) if style=='explainer' else _m5(self,style,drop,bpm)

def lofi_music(self,drop=None,bpm=82):
    SR=audio.SR;beat=60/bpm;bar=4*beat;T=self.T;R=np.random.default_rng(13)
    prog=[[62,65,69,72],[60,64,67,71],[57,60,64,67],[59,62,65,69]]
    if drop is None: drop=T*.25
    tb=np.arange(int(bar*SR))/SR
    def ep(f,t): return (np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*2*f*t)*np.exp(-t*3))*np.exp(-t*1.1)*(1+.08*np.sin(2*np.pi*4.5*t))
    b=0
    while b*bar<T+bar:
        t0=b*bar;hi=t0>=drop-bar*.25;ch=prog[b%4]
        for j,m in enumerate(ch): self.add(self.mus,audio.lp(ep(audio.mtf(m-12),tb),2500),t0+j*.02,.05)
        if hi:
            for st,m in ((0,ch[0]-24),(2.5,ch[0]-24),(3.25,ch[2]-24)):
                n=int(beat*SR);t=np.arange(n)/SR;self.add(self.mus,np.sin(2*np.pi*audio.mtf(m)*t)*np.exp(-t*2.5),t0+st*beat,.22)
            for k in (0,2.5):
                n=int(.3*SR);t=np.arange(n)/SR;f=50+70*np.exp(-t*25);self.add(self.mus,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9),t0+k*beat,.4)
            for k in (1,3):
                n=int(.2*SR);self.add(self.mus,audio.lp(audio.hp(R.normal(0,1,n),1200),3000)*np.exp(-np.arange(n)/SR*18),t0+k*beat,.12)
            for k in range(8):
                n=int(.04*SR);sw=(beat/2)*(.1 if k%2 else 0);self.add(self.mus,audio.hp(R.normal(0,1,n),7000)*np.exp(-np.arange(n)/SR*90),t0+k*beat/2+sw,.04)
        b+=1
    n=int(T*SR);crk=np.zeros(n);idx=R.integers(0,n,int(T*18));crk[idx]=R.normal(0,1,len(idx))
    self.mus[:n]+=audio.lp(crk,4000)*.05+audio.lp(R.normal(0,1,n),1200)*.006
    e=int(T*SR);fe=int(2.0*SR);self.mus[e-fe:e]*=np.linspace(1,0,fe)**1.4;self.mus[e:]=0
_m6=audio.Mix.music
audio.Mix.music=lambda self,style='tense_bright',drop=None,bpm=104: lofi_music(self,drop,BPM) if style=='lofi' else _m6(self,style,drop,bpm)

def uke_music(self,drop=None,bpm=112):
    SR=audio.SR;beat=60/bpm;bar=4*beat;T=self.T;R=np.random.default_rng(17)
    prog=[[60,64,67,72],[55,59,62,67],[57,60,64,69],[53,57,60,65]]
    if drop is None: drop=T*.3
    def ks(f,d):
        n=int(d*SR);P=max(2,int(SR/f));buf=R.uniform(-1,1,P);out=np.zeros(n)
        for i in range(n):
            out[i]=buf[i%P];buf[i%P]=.5*(buf[i%P]+buf[(i+1)%P])*.996
        return out
    cache={}
    def pl(m,d):
        k=(m,round(d,3))
        if k not in cache: cache[k]=ks(audio.mtf(m),d)
        return cache[k]
    pat=[(0,1),(1,-1),(1.5,1),(2.5,-1),(3,1),(3.5,-1)]
    b=0
    while b*bar<T+bar:
        t0=b*bar;hi=t0>=drop-bar*.25;ch=prog[b%4]
        for st,dr in (pat if hi else pat[::2]):
            ns=ch if dr>0 else ch[::-1]
            for j,m in enumerate(ns): self.add(self.mus,pl(m,beat*1.2),t0+st*beat+j*.012,.05 if dr>0 else .035)
        if hi:
            for st in (0,2):
                self.add(self.mus,pl(ch[0]-24,beat*1.5),t0+st*beat,.18)
            for k in (1,3):
                n2=int(.12*SR);c=audio.hp(audio.lp(R.normal(0,1,n2),4500),1100)*np.exp(-np.arange(n2)/SR*28)
                for dd in (0,.011,.022): self.add(self.mus,c,t0+k*beat+dd,.07)
            for k in range(4):
                n=int(.22*SR);t=np.arange(n)/SR;f=60+80*np.exp(-t*30)
                if k in (0,2): self.add(self.mus,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*12),t0+k*beat,.3)
        for k in range(8):
            n=int(.05*SR);self.add(self.mus,audio.hp(R.normal(0,1,n),6500)*np.sin(np.linspace(0,np.pi,n)),t0+k*beat/2,.04 if k%2 else .02)
        b+=1
    e=int(T*SR);fe=int(2.0*SR);self.mus[e-fe:e]*=np.linspace(1,0,fe)**1.4;self.mus[e:]=0
_m7=audio.Mix.music
audio.Mix.music=lambda self,style='tense_bright',drop=None,bpm=104: uke_music(self,drop,BPM) if style=='uke' else _m7(self,style,drop,bpm)

def cine_music(self,drop=None,bpm=76):
    SR=audio.SR;beat=60/bpm;bar=4*beat;T=self.T;R=np.random.default_rng(19)
    prog=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]
    if drop is None: drop=T*.12
    tb=np.arange(int(bar*SR))/SR
    def pno(f,d):
        n=int(d*SR);t=np.arange(n)/SR;return (np.sin(2*np.pi*f*t)+.45*np.sin(2*np.pi*2*f*t)*np.exp(-t*2)+.2*np.sin(2*np.pi*3*f*t)*np.exp(-t*4))*np.exp(-t*1.6)*np.minimum(1,t/.005)
    b=0
    while b*bar<T+bar:
        t0=b*bar;hi=t0>=drop-bar*.25;ch=prog[b%4]
        pad=sum(np.sign(np.sin(2*np.pi*audio.mtf(m-12)*tb))*.3+np.sin(2*np.pi*audio.mtf(m-12)*1.004*tb) for m in ch)
        pad=audio.lp(audio.lp(pad,700),900)*np.minimum(1,tb/1.2)*np.minimum(1,(bar-tb)/.8)
        self.add(self.mus,pad,t0,.035)
        arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+24] if hi else [ch[0]+12,ch[2]+12]
        stp=bar/(8 if hi else 4)
        for k in range(8 if hi else 4): self.add(self.mus,pno(audio.mtf(arp[k%len(arp)]),stp*2.5),t0+k*stp,.06)
        self.add(self.mus,pno(audio.mtf(ch[0]-12),bar),t0,.12)
        if hi:
            for k in range(4):
                n=int(.35*SR);t=np.arange(n)/SR;f=42+60*np.exp(-t*25)
                self.add(self.mus,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7),t0+k*beat,.22 if k%2==0 else .12)
        b+=1
    if drop>1.0:
        n=int(2.0*SR);t=np.arange(n)/SR
        self.add(self.mus,audio.lp(R.normal(0,1,n),2500)*(t/2.0)**2.5,drop-2.0,.15)
        n=int(2.5*SR);t=np.arange(n)/SR;self.add(self.mus,np.sin(2*np.pi*np.cumsum(38+40*np.exp(-t*6))/SR)*np.exp(-t*1.5),drop,.5)
    e=int(T*SR);fe=int(2.0*SR);self.mus[e-fe:e]*=np.linspace(1,0,fe)**1.4;self.mus[e:]=0
_m8=audio.Mix.music
audio.Mix.music=lambda self,style='tense_bright',drop=None,bpm=104: cine_music(self,drop,BPM) if style=='cine' else _m8(self,style,drop,bpm)
if __name__=='__main__': M.main()
