"""Same request as the repo's GeminiTTS tool, but pinned to v1beta (the SDK default v1 returns 404 for this model)."""
import sys,time,base64; sys.path.insert(0,'/home/user/OpenMontage')
from tools.audio.gemini_tts import GeminiTTS
from tools.google_credentials import get_genai_client
def synth(text,style,out,voice="Mako",model="gemini-3.8-flash-tts",tries=8):
    req=GeminiTTS().build_request({"text":text,"style":style,"voice_id":voice,"model_id":model})
    client=get_genai_client(http_options={"api_version":"v1beta","timeout":180000})
    d=8
    for i in range(tries):
        try:
            r=client.interactions.create(**req)
            a=getattr(r,"output_audio",None)
            if not (a and getattr(a,"data",None)):
                a=next(p for s in (r.steps or []) if getattr(s,"type","")=="model_output" for p in (s.content or []) if getattr(p,"type","")=="audio")
            data=base64.b64decode(a.data) if isinstance(a.data,str) else a.data
            open(out,"wb").write(data); return getattr(a,"mime_type",None)
        except Exception as e:
            m=str(e); print("  retry",i,m[:400],flush=True)
            if any(c in m for c in("400","401","403","404","not_found")) and "429" not in m: raise
            time.sleep(d); d=min(d*2,120)
    raise RuntimeError("tts failed")
if __name__=="__main__":
    for v in sys.argv[2:]:
        try: print(v,synth("نبداو من اللول. الماء اللي كيوصل للروبيني ديالك ما جاش غير هكاك. كيجي من سد، ولا من بير، ولا من عين، وفشي مدن ولا كيجي حتى من البحر.","Native Moroccan Darija speaker from Casablanca, confident warm friend giving advice, lively conversational pace",f"{sys.argv[1]}/t_{v}.wav",v))
        except Exception as e: print(v,"FAIL",str(e)[:300])
