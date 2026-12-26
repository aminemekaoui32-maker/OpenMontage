"""Synthesize the few SFX (stock SFX sites were blocked), duck the music under the voice, master to -14 LUFS."""
import numpy as np,subprocess,wave,json,re,pathlib
R=pathlib.Path(__file__).resolve().parents[2];SR=48000;rng=np.random.default_rng(7);TOT=json.load(open(R/'output/timeline.json'))['duration']+1
def rd(p,ch=1):
    b=subprocess.run(['ffmpeg','-v','error','-i',str(p),'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True,check=True).stdout
    a=np.frombuffer(b,'f4').astype('f8');return a if ch==1 else a.reshape(-1,2)
def wr(p,a):
    w=wave.open(str(p),'wb');w.setparams((a.shape[1] if a.ndim>1 else 1,2,SR,0,'NONE',''));w.writeframes((np.clip(a,-1,1)*32767).astype('<i2').tobytes());w.close()
T=lambda d:np.arange(int(d*SR))/SR
def bp(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X*=1/(1+(lo/np.maximum(f,1))**4)*1/(1+(f/hi)**4);return np.fft.irfft(X,len(x))
N=lambda d:rng.standard_normal(int(d*SR))
def modes(d,fs,ds,am):t=T(d);return sum(a*np.sin(2*np.pi*f*t+rng.uniform(0,6))*np.exp(-t/k) for f,k,a in zip(fs,ds,am))
def verb(x,d=1.2,wet=.25,hi=5000):
    ir=bp(N(d),150,hi)*np.exp(-T(d)*5/d);ir/=np.sqrt((ir**2).sum());n=len(x)+len(ir);return np.pad(x,(0,len(ir)))+wet*np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n)
def fin(x,peak=.9):
    x=x.copy();x-=x.mean();f=int(.003*SR);x[:f]*=np.linspace(0,1,f);g=int(.05*SR);x[-g:]*=np.linspace(1,0,g);return x/abs(x).max()*peak
S={}
# hook: two clean monitor beeps, then the machine powers down
x=np.zeros(int(1.9*SR))
for p in(0,.24):
    t=T(.13);q=(np.sin(2*np.pi*988*t)+.22*np.sin(2*np.pi*1976*t))*np.minimum(1,t/.004)*np.minimum(1,(.13-t)/.012);i=int(p*SR);x[i:i+len(q)]+=.55*q
t=T(1.35);f=62+330*np.exp(-t*2.6);ph=2*np.pi*np.cumsum(f)/SR
q=(np.sin(ph)+.35*np.sin(2*ph)+.15*np.sin(3*ph))*np.minimum(1,t/.02)*np.exp(-t*1.9)+bp(N(1.35),150,1800)*np.exp(-t*3.2)*.5;i=int(.46*SR);x[i:i+len(q)]+=q
S['machine_off']=fin(verb(x,.9,.16,4000))
t=T(.22);S['pop']=fin(verb(np.sin(2*np.pi*np.cumsum(420+520*np.exp(-t*55))/SR)*np.exp(-t*30),.35,.1))
S['tick']=fin(verb(modes(.16,[2350,3720,5480],[.012,.009,.006],[1,.6,.35])+bp(N(.16),1200,7000)*np.exp(-T(.16)*420)*.7+modes(.16,[640],[.02],[.35]),.4,.12))
t=T(1.8);S['shock']=fin(verb(np.sin(2*np.pi*(50*t+9*(1-np.exp(-t*9))))*np.exp(-t*3.2)+bp(N(1.8),60,420)*np.exp(-t*9)*1.0,1.5,.3,1800))
n=np.zeros(int(.8*SR))
for p,f in((0,987.8),(.11,1318.5)):
    q=modes(.6,[f,2*f,3*f],[.17,.08,.04],[1,.22,.07]);i=int(p*SR);n[i:i+len(q)]+=q
S['notification']=fin(n)
t=T(.62);u=t/.62;S['whoosh']=fin((bp(N(.62),250,1100)*(1-u)+bp(N(.62),700,3200)*u)*np.sin(np.pi*u**.8)**2)
for k,v in S.items():wr(R/f'assets/sfx/{k}.wav',v)
import sys;sys.path.insert(0,str(R/'sante'));from shots import P
W=json.load(open(R/'output/timeline.json'))['words']
def at(i):return W[i]['s']
# word index -> (sfx, peak offset s, dB below voice RMS peak level)
CUE=[('machine_off',.02,0,-9),('pop',at(24),0,-10),('whoosh',P(14)-.15,0,-14),('whoosh',P(44)-.15,0,-14),('tick',at(332),0,-10),('tick',at(340),0,-10),('tick',at(346),0,-10),('tick',at(350),0,-10),
('shock',at(412),0,-9),('whoosh',P(126)-.15,0,-14),('notification',at(561)+.25,0,-10)]
K0,K1=P(21),P(35)
assert not any(K0<=c[1]<=K1 for c in CUE),'no effects in the King / council section'
v=rd(R/'output/voice.wav');L=int(TOT*SR);v=np.pad(v,(0,max(0,L-len(v))))[:L]
h=int(.05*SR);env=np.sqrt(np.convolve(v**2,np.ones(h)/h,'same'));vl=20*np.log10(np.percentile(env,90));print('voice p90 RMS dB',round(vl,1))
fx=np.zeros(L)
for k,t0,_,db in CUE:
    s=S[k];e=np.sqrt(np.convolve(s**2,np.ones(h)/h,'same')).max();q=s*10**((vl+db)/20)/e;q=np.clip(q,-.5,.5);i=max(0,int(t0*SR));q=q[:L-i];fx[i:i+len(q)]+=q;print(k,round(t0,2))
m=rd(R/'assets/music/immersed.mp3',2)
if len(m)<L:  # seamless loop: equal-power crossfade, skipping the track's own fade-out
    x=4*SR;a=m[:-10*SR];k=np.linspace(0,1,x)[:,None];m=np.concatenate([a[:-x],a[-x:]*np.sqrt(1-k)+m[:x]*np.sqrt(k),m[x:]])
m=m[:L];mr=np.sqrt((m**2).mean());vr=np.sqrt((v[env>10**(-45/20)]**2).mean())
m*=vr*10**(-21/20)/mr   # base -21 dB in gaps; ducking adds up to -4 dB => about -25 under speech
act=(env>10**(-38/20)).astype(float);step=480;a=act[::step];g=np.zeros(len(a));y=0
for i,xv in enumerate(a):y+= (xv-y)*(.25 if xv>y else .025);g[i]=y
duck=10**(-4*np.interp(np.arange(L),np.arange(len(g))*step,g)/20)
tt=np.arange(L)/SR;z=np.interp(tt,[0,1,K0-1,K0+.5,K1-.5,K1+1,TOT-2,TOT],[0,1,1,.7,.7,1,1,0])
m*=(duck*z)[:,None]
NOMUSIC='nomusic' in sys.argv;OUT='mix_nomusic.wav' if NOMUSIC else 'mix.wav'   # 'nomusic': voice + SFX only
if NOMUSIC: m*=0
mix=v[:,None]+fx[:,None]+m
if not NOMUSIC: print('music under voice dB',round(20*np.log10(np.sqrt((m[act>0]**2).mean())/vr),1))
O=R/'output';wr(O/'_pre.wav',mix/max(1,abs(mix).max()/.98))
def meas(p,x=''):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-af',f'{x}loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;return json.loads(e[e.rindex('{'):e.rindex('}')+1])
pre='acompressor=threshold=-14dB:ratio=2:attack=5:release=80:makeup=1.6,alimiter=limit=0.7:level=0:attack=3:release=60,'
q=meas(O/'_pre.wav',pre)
subprocess.run(['ffmpeg','-y','-v','error','-i',str(O/'_pre.wav'),'-af',f"{pre}loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true",'-ar','48000','-c:a','pcm_s16le',str(O/OUT)],check=True)
(O/'_pre.wav').unlink();r=meas(O/OUT);print('final',r['input_i'],'LUFS TP',r['input_tp'],q)
