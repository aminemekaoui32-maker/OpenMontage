"""p2 = take A (script lines 5-7, where every word of the quote is clear) + take B from line 8 on ("تلت أيام" is clear). Same voice, model, style."""
import wave,numpy as np,pathlib
V=pathlib.Path(__file__).resolve().parents[1]/'voice_parts'
rd=lambda p:np.frombuffer(wave.open(str(V/p)).readframes(-1),np.int16).astype('f4')
def trim(x):
    e=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'));i=np.where(e>120)[0];y=x[max(0,i[0]-1400):i[-1]+3300].copy();f=np.linspace(0,1,290);y[:290]*=f;y[-290:]*=f[::-1];return y
def lev(x):
    e=np.sqrt(np.convolve(x**2,np.ones(1200)/1200,'same'));return np.sqrt((e[e>300]**2).mean())
a=trim(rd('p2_take_a.wav'));b=trim(rd('p2_take_b.wav')[int(24.45*24000):]);b*=lev(a)/lev(b)
w=wave.open(str(V/'p2.wav'),'wb');w.setparams((1,2,24000,0,'NONE',''));w.writeframes(np.clip(np.concatenate([a,np.zeros(int(.36*24000)),b]),-32000,32000).astype(np.int16).tobytes());w.close()
