import os,sys,json,urllib.parse,urllib.request,concurrent.futures as cf
K=os.environ['PIXABAY_API_KEY']
def g(a):
    kind,q=a
    b="https://pixabay.com/api/"+("videos/" if kind=='v' else "")
    u=b+"?"+urllib.parse.urlencode(dict(key=K,q=q,per_page=12,safesearch="true"))
    try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=30))
    except Exception as e: return a,str(e).replace(K,'X')
    return a,d['hits']
Q=[l.split(':') for l in sys.argv[2:]]
import pathlib; O=pathlib.Path(sys.argv[1]); O.mkdir(exist_ok=True)
with cf.ThreadPoolExecutor(5) as ex:
    for (k,q),h in ex.map(g,Q):
        if isinstance(h,str): print(k,q,"ERR",h);continue
        json.dump(h,open(O/f"{k}_{q.replace(' ','_')}.json","w"))
        print(k,q,len(h),[ (x['id'],x.get('duration'),(x['videos']['large'] or x['videos']['medium'])['width'] if k=='v' else x['imageWidth'],(x['videos']['large'] or x['videos']['medium'])['height'] if k=='v' else x['imageHeight'],x['tags'][:40]) for x in h[:8]])
