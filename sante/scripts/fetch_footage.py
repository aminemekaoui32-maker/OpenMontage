"""Download chosen Pixabay items (API) -> assets/footage, keep provenance in assets/footage/sources.json."""
import json,os,subprocess,time,urllib.request,pathlib
from concurrent.futures import ThreadPoolExecutor
R=pathlib.Path(__file__).resolve().parents[2];K=os.environ['PIXABAY_API_KEY'];F=R/'assets/footage'
V='172894 174006 197974 197973 15604 43613 21222 172747 397781 143376 144015 144016 197486 49812 5448 57049 26732 86252 86257 47215 7012 266539 133898 49813 142527 40354 87592 87146 3176 202987 148493 206315 260499 159727 206831 137321 149735 26452 238231 6282 13477 131993 262188 88883 11285 1210 5506 1926 33742 174003 38084 198890 144013 1191 68062'.split()
I='2815637 2813914 2813912 2813897 2813899 2813911 2813902 509938 5979689 10562969 2607295 4922358 2093368 7951845 1539191 1853400 7661774 3377670 407402 257336 3498584 3827736 4944421 1338585 1802679 1802680 928653 4135835 111092 1228427 10045176 660670 563427 563428 6497490 3664447 1080563 2510529 4936321 1685611 1594962 428334 2313804 453116 6841384 431943 1614223 3930337 1850170 170128 5014427 5979687 7084997 5380238 1228627 10607200 4166901 428540'.split()
src=json.load(open(F/'sources.json')) if (F/'sources.json').exists() else {}
def g(a):
    k,i=a;key=k+i;p=F/(key+('.mp4' if k=='v' else '.jpg'))
    if key in src and p.exists():return
    try:
        d=json.load(urllib.request.urlopen(urllib.request.Request(f"https://pixabay.com/api/{'videos/' if k=='v' else ''}?key={K}&id={i}",headers={'User-Agent':'video-client/1.0'}),timeout=30))['hits'][0]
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
with ThreadPoolExecutor(2) as ex:list(ex.map(g,[('v',i) for i in V]+[('i',i) for i in I]))
json.dump(src,open(F/'sources.json','w'),ensure_ascii=False,indent=1);print(len(src),'done')
