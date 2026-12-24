"""Synthesize the few SFX (stock SFX sites were blocked), duck the music under the voice, master to -14 LUFS."""
import numpy as np,subprocess,wave,json,re,pathlib
R=pathlib.Path(__file__).resolve().parents[2];SR=48000;rng=np.random.default_rng(7);TOT=178.86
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
t=T(.9);S['shovel_hit']=fin(verb(np.exp(-t*28)*np.sin(2*np.pi*(95*t+12*np.exp(-t*30)))*1.0+bp(N(.9),200,2600)*np.exp(-t*40)*.8+modes(.9,[1180,2130,3320,4710],[.16,.12,.07,.04],[.35,.25,.16,.08]),.7,.18))
def coin(d=.7):
    f=rng.uniform(3300,5200);return modes(d,[f,f*1.51,f*2.03,f*2.61],[.18,.12,.08,.05],[1,.7,.4,.2])
c=np.zeros(int(1.9*SR))
for k in range(20):
    p=int((rng.beta(1.5,2.6)*1.15)*SR);q=coin()*rng.uniform(.25,1);c[p:p+len(q)]+=q[:len(c)-p]
S['coins']=fin(verb(bp(c,1500,11000),1.0,.22,9000))
t=T(1.8);S['shock']=fin(verb(np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*9))))*np.exp(-t*3.2)+bp(N(1.8),60,420)*np.exp(-t*9)*1.2,1.5,.3,1800))
g=np.zeros(int(1.0*SR))
for p,a in((0,1),(.27,.75)):
    q=modes(.45,[190,410,730,1240,2050],[.07,.05,.035,.022,.012],[1,.8,.55,.35,.2])+bp(N(.45),500,4500)*np.exp(-T(.45)*160)*1.0;i=int(p*SR);g[i:i+len(q)]+=a*q
S['gavel']=fin(verb(g,1.1,.28,3500))
t=T(1.75);x=N(1.75);out=np.zeros_like(x)
for lo,hi,a,b in((200,700,0,.6),(500,1800,.35,.85),(1200,5000,.65,1)):
    u=t/1.75;out+=bp(x,lo,hi)*np.clip((u-a)/(b-a),0,1)**1.6
S['riser']=fin(out*(t/1.75)**1.3+.3*np.sin(2*np.pi*(110*t+45*t**2))*(t/1.75)**2)
d=modes(1.5,[88,143,231,367,612,955,1490],[.35,.3,.28,.24,.18,.12,.07],[1,.9,.8,.6,.45,.3,.18])+bp(N(1.5),120,2500)*np.exp(-T(1.5)*30)*1.2
l=modes(.4,[1650,2480,3710],[.05,.04,.03],[.6,.4,.25]);i=int(.26*SR);d[i:i+len(l)]+=l
S['cell_door']=fin(verb(d,1.8,.35,3000))
n=np.zeros(int(.8*SR))
for p,f in((0,987.8),(.11,1318.5)):
    q=modes(.6,[f,2*f,3*f],[.17,.08,.04],[1,.22,.07]);i=int(p*SR);n[i:i+len(q)]+=q
S['notification']=fin(n)
t=T(.62);u=t/.62;S['whoosh']=fin((bp(N(.62),250,1100)*(1-u)+bp(N(.62),700,3200)*u)*np.sin(np.pi*u**.8)**2)
for k,v in S.items():wr(R/f'assets/sfx/{k}.wav',v)
W=json.load(open(R/'output/timeline.json'))['words']
def at(i):return W[i]['s']
# word index -> (sfx, peak offset s, dB below voice RMS peak level)
CUE=[('shovel_hit',at(8),0,-9),('coins',at(17),0,-11),('shock',at(29),0,-9),('whoosh',22.95-.15,0,-13),('whoosh',56.95-.15,0,-13),
('gavel',at(157),0,-10),('riser',at(159)-1.75,0,-14),('shock',at(159),0,-11),('cell_door',at(223),0,-10),('whoosh',118.65-.15,0,-13),('notification',at(377)+.25,0,-10)]
v=rd(R/'output/voice.wav');L=int(TOT*SR);v=np.pad(v,(0,max(0,L-len(v))))[:L]
h=int(.05*SR);env=np.sqrt(np.convolve(v**2,np.ones(h)/h,'same'));vl=20*np.log10(np.percentile(env,90));print('voice p90 RMS dB',round(vl,1))
fx=np.zeros(L)
for k,t0,_,db in CUE:
    s=S[k];e=np.sqrt(np.convolve(s**2,np.ones(h)/h,'same')).max();q=s*10**((vl+db)/20)/e;q=np.clip(q,-.5,.5);i=max(0,int(t0*SR));q=q[:L-i];fx[i:i+len(q)]+=q;print(k,round(t0,2))
m=rd(R/'assets/music/stay_the_course.mp3',2)[:L];mr=np.sqrt((m**2).mean());vr=np.sqrt((v[env>10**(-45/20)]**2).mean())
m*=vr*10**(-21/20)/mr   # base -21 dB in gaps; ducking adds up to -4 dB => about -25 under speech
act=(env>10**(-38/20)).astype(float);step=480;a=act[::step];g=np.zeros(len(a));y=0
for i,xv in enumerate(a):y+= (xv-y)*(.25 if xv>y else .025);g[i]=y
duck=10**(-4*np.interp(np.arange(L),np.arange(len(g))*step,g)/20)
tt=np.arange(L)/SR;z=np.interp(tt,[0,1,152.6,154.0,158.3,160.2,TOT-2,TOT],[0,1,1,.12,.12,1,1,0])
m*=(duck*z)[:,None]
mix=v[:,None]+fx[:,None]+m;print('music under voice dB',round(20*np.log10(np.sqrt((m[act>0]**2).mean())/vr),1))
O=R/'output';wr(O/'_pre.wav',mix/max(1,abs(mix).max()/.98))
def meas(p,x=''):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-af',f'{x}loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr;return json.loads(e[e.rindex('{'):e.rindex('}')+1])
pre='acompressor=threshold=-14dB:ratio=2:attack=5:release=80:makeup=1.6,alimiter=limit=0.7:level=0:attack=3:release=60,'
q=meas(O/'_pre.wav',pre)
subprocess.run(['ffmpeg','-y','-v','error','-i',str(O/'_pre.wav'),'-af',f"{pre}loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true",'-ar','48000','-c:a','pcm_s16le',str(O/'mix.wav')],check=True)
(O/'_pre.wav').unlink();r=meas(O/'mix.wav');print('final',r['input_i'],'LUFS TP',r['input_tp'],q)
