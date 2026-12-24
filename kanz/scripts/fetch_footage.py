"""Download chosen Pixabay items (API) -> assets/footage, keep provenance in assets/footage/sources.json."""
import json,os,subprocess,time,urllib.request,pathlib
from concurrent.futures import ThreadPoolExecutor
R=pathlib.Path(__file__).resolve().parents[2];K=os.environ['PIXABAY_API_KEY'];F=R/'assets/footage'
V='155596 6580 40372 175735 13498 198896 115108 27325 133264 121982 246672 254922 198886 174006 198901 130446 33241 33242 172894 46284 162047 38137 231089 172893 144573 175213 202743 45711 130878 198890 153991 89527'.split()
I='1593916 58905 4744216 1916565 2158468 4127597 429639 4786028 7044042 2934199 1198378 587141 1037717 2349647 3108069 2842668 1541152 4285473 2746487'.split()
src=json.load(open(F/'sources.json')) if (F/'sources.json').exists() else {}
def g(a):
    k,i=a;key=k+i;p=F/(key+('.mp4' if k=='v' else '.jpg'))
    if key in src and p.exists():return
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://pixabay.com/api/{'videos/' if k=='v' else ''}?key={K}&id={i}",headers={'User-Agent':'kanz-video-client/1.0'}),timeout=30))['hits'][0]
        if k=='v':
            c=[v for v in d['videos'].values() if v.get('url')];big=[v for v in c if v['width']>=1920] or [max(c,key=lambda v:v['width'])];u=min(big,key=lambda v:v['width'])['url']
        else:u=d['largeImageURL']
        for t in range(5):
            c=subprocess.run(['curl','-sL','-m','90','-o',str(p),'-w','%{http_code}',u],capture_output=True,text=True).stdout
            if c=='200':break
            time.sleep(5*(t+1))
        assert c=='200',c
        src[key]=dict(file=p.name,site='Pixabay',page=d['pageURL'],author=d['user'],license='Pixabay Content License',tags=d['tags']);print(key,d['pageURL'],p.stat().st_size//1024,'KB',flush=True)
    except Exception as e:print('FAIL',key,repr(e)[:150],flush=True)
with ThreadPoolExecutor(4) as ex:list(ex.map(g,[('v',i) for i in V]+[('i',i) for i in I]))
json.dump(src,open(F/'sources.json','w'),ensure_ascii=False,indent=1);print(len(src),'done')
