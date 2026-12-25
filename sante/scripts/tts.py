"""Narration via the repo's own gemini_tts tool. Style goes in speech_metadata, never in the spoken text."""
import sys,time,pathlib,wave
R=pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0,str(R))
STYLE=("Native Moroccan man speaking authentic Moroccan Darija (Moroccan Arabic pronunciation, never Egyptian or Gulf, no English accent). "
"Close-mic explainer talking to a friend about news that affects their health: serious, confident and clear, genuinely caring about the patient, never an official news bulletin. "
"Natural medium pace, clear articulation, short natural pauses. "
"Calm and respectful when speaking about the King; questioning with quiet, measured criticism when speaking about what is missing; warm and practical when advising the viewer.")
L=[p.strip() for p in (R/'sante/script.txt').read_text().split('\n') if p.strip()]
# script line indexes per request
G=[[0,1,2],[3,4],[5,6,7,8],[9,10,11],[12,13,14],[15,16],[17,18,19],[20,21,22,23],[24,25,26,27]]
assert sum(G,[])==list(range(len(L)))
T=[' \n'.join(L[i] for i in g) for g in G]
LOG=R/'sante/tts_requests.log'; DAILY=4   # own hard cap, well under the 10-per-day free tier
def one(i):
    """One billed request per call. No automatic retries: a failed attempt may still count against the quota."""
    from tools.audio.gemini_tts import GeminiTTS
    day=time.strftime('%Y-%m-%d',time.gmtime()); used=sum(l.startswith(day) for l in LOG.read_text().splitlines()) if LOG.exists() else 0
    if used>=DAILY: print(i,f'STOP: {used} requests already sent today (cap {DAILY})'); return
    with LOG.open('a') as h: h.write(f'{day} {time.strftime("%H:%M",time.gmtime())} p{i}\n')
    f=R/f'sante/voice_parts/p{i}.wav'
    r=GeminiTTS().execute(dict(text=T[i],voice_id='en-us-mako',style=STYLE,output_path=str(f)))
    if r.success:
        w=wave.open(str(f)); print(i,'ok',w.getparams()[:3],round(w.getnframes()/w.getframerate(),2),len(T[i].split()),flush=True)
    else: print(i,'err',(r.error or '')[:300],flush=True)
if __name__=='__main__':
    import tools.google_credentials as gc
    # google-genai >= 3 defaults to API v1; gemini-3.8-flash-tts is only served on v1beta.
    _orig=gc.get_genai_client
    gc.get_genai_client=lambda *a,**k:_orig(http_options={'api_version':'v1beta','timeout':240000,'retry_options':{'attempts':1}})
    (R/'sante/voice_parts').mkdir(exist_ok=True)
    assert len(sys.argv)==2,'usage: tts.py <part>  (one request at a time)'
    one(int(sys.argv[1]))
