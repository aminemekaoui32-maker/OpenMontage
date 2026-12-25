"""Transcribe each narration part with Gemini and diff against the script."""
import sys,os,pathlib,base64,json,re,urllib.request,time,difflib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from tts import T,R
MODELS=os.environ.get('ASR','gemini-3.5-transcribe,gemini-flash-lite-latest').split(',')
def norm(s):
    s=re.sub('[ًٌٍَُِّْـ]','',s);s=re.sub('[أإآ]','ا',s).replace('ى','ي').replace('ة','ه')
    return re.sub(r'[^\w\s]',' ',s).split()
def go(i):
    b=base64.b64encode((R/f'sante/voice_parts/p{i}.wav').read_bytes()).decode()
    body={"contents":[{"parts":[{"inline_data":{"mime_type":"audio/wav","data":b}},{"text":"Transcribe this Moroccan Darija audio verbatim in Arabic script. Write exactly every word heard, including any repeated, extra or mispronounced words. Output only the transcript."}]}],"generationConfig":{"temperature":0}}
    for m in MODELS*2:
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent',json.dumps(body).encode(),{'x-goog-api-key':os.environ['GOOGLE_API_KEY'],'Content-Type':'application/json'}),timeout=45))
            return m,r['candidates'][0]['content']['parts'][-1]['text']
        except Exception as e: err=str(e); time.sleep(3)
    return 'fail',err
ids=[int(a) for a in sys.argv[1:]] or [i for i in range(len(T)) if (R/f'sante/voice_parts/p{i}.wav').exists()]
with ThreadPoolExecutor(5) as ex: res=list(ex.map(go,ids))
for i,(m,t) in zip(ids,res):
    if m=='fail': print(i,'FAIL',t); continue
    a,b=norm(T[i]),norm(t); print(f'--- p{i} [{m}] script {len(a)} heard {len(b)} ratio {difflib.SequenceMatcher(None,a,b).ratio():.2f}'); print(t)
    for op,x,y,p,q in difflib.SequenceMatcher(None,a,b).get_opcodes():
        if op!='equal': print('   ',op,a[x:y],'->',b[p:q])
