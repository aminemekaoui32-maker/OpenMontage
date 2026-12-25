"""Narration via the repo's own gemini_tts tool. Style goes in speech_metadata, never in the spoken text."""
import sys,time,random,pathlib,wave
from concurrent.futures import ThreadPoolExecutor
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
def one(i):
    from tools.audio.gemini_tts import GeminiTTS
    f=R/f'sante/voice_parts/p{i}.wav'
    for a in range(9):
        r=GeminiTTS().execute(dict(text=T[i],voice_id='en-us-mako',style=STYLE,output_path=str(f)))
        if r.success:
            w=wave.open(str(f)); print(i,'ok',w.getparams()[:3],round(w.getnframes()/w.getframerate(),2),len(T[i].split()),flush=True); return
        print(i,'err',(r.error or '')[:300],flush=True); time.sleep(min(120,8*2**a)+random.random()*3)
if __name__=='__main__':
    import tools.google_credentials as gc
    # google-genai >= 3 defaults to API v1; gemini-3.8-flash-tts is only served on v1beta.
    _orig=gc.get_genai_client
    gc.get_genai_client=lambda *a,**k:_orig(http_options={'api_version':'v1beta','timeout':180000})
    (R/'sante/voice_parts').mkdir(exist_ok=True)
    ids=[int(a) for a in sys.argv[1:]] or [i for i in range(len(T)) if not (R/f'sante/voice_parts/p{i}.wav').exists()]
    with ThreadPoolExecutor(2) as ex: list(ex.map(one,ids))
