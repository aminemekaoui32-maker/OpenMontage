"""Narration via the repo's own gemini_tts tool. Style goes in speech_metadata, never in the spoken text."""
import sys,time,random,pathlib,wave
R=pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0,str(R))
from tools.audio.gemini_tts import GeminiTTS
import tools.google_credentials as gc
# google-genai >= 3 defaults to API v1; gemini-3.8-flash-tts is only served on v1beta.
_orig=gc.get_genai_client
gc.get_genai_client=lambda *a,**k:_orig(http_options={'api_version':'v1beta','timeout':180000})
STYLE=("Native Moroccan man speaking authentic Moroccan Darija (Moroccan Arabic pronunciation, never Egyptian or Gulf, no English accent). "
"Close-mic documentary storyteller talking to a friend, never a news bulletin. Suspenseful and natural, medium pace, clear articulation, short dramatic pauses. "
"Quiet, mysterious, as if sharing a secret when telling the story; confident and clear when explaining the law; serious and warning when speaking about scammers and children; warm when addressing the viewer.")
P=[p.strip() for p in (R/'kanz/script.txt').read_text().split('\n\n')]
# paragraph indexes per request
G=[[0],[1,2],[3],[4,5],[6],[7],[8,9]]
T=[' \n'.join(P[i] for i in g) for g in G]
if __name__=='__main__':
    out=R/'kanz/voice_parts'; out.mkdir(exist_ok=True)
    only=[int(a) for a in sys.argv[1:]] or range(len(T))
    for i in only:
        f=out/f'p{i}.wav'
        if f.exists() and len(sys.argv)==1: continue
        for a in range(9):
            r=GeminiTTS().execute(dict(text=T[i],voice_id='en-us-mako',style=STYLE,output_path=str(f)))
            if r.success:
                w=wave.open(str(f)); print(i,'ok',w.getparams()[:3],round(w.getnframes()/w.getframerate(),2),len(T[i].split()),flush=True); break
            print(i,'err',(r.error or '')[:400],flush=True)
            time.sleep(min(120,8*2**a)+random.random()*3)
