import subprocess,time,json,glob,sys,os,urllib.request,concurrent.futures as cf
S=sys.argv[1];O=sys.argv[2]
ids="v147074 v209665 v122389 v257093 v2805 v5629 v15597 v149735 p3902916 v9854 v1085 p10618136 p265278 p1850292 v133264 v197486 v76395 v262464 v81172 v8281 v136086 v122893 p3977589 v95 v19258 p4703807 p2625767 v159727 v8253 p9197914 v262188 v107696 p7476508 v64161 p2471293 p8523747 v137535 v81173 p6895424 p4060594 v28379 v11286 v257092 p2001912 v262898 p5834893 p3526366 v197974 v27803 v180728 v208719 v11288 v257090 p2807439 v49883 v205216 p4934622 v202987 v9517 p4276208 v137321".split()
db={}
for f in glob.glob(S+"/px/*.json"):
    k=os.path.basename(f)[0]
    for x in json.load(open(f)): db[k+str(x['id'])]=x
def g(i):
    x=db[i]
    if i[0]=='v':
        v=x['videos'];c=[v[k] for k in('large','medium','small') if v[k]['url'] and v[k]['size']<90e6];c=c[0];u,ext=c['url'],'mp4';d=(c['width'],c['height'])
    else: u,ext=x.get('largeImageURL'),'jpg';d=('L',)
    p=f"{O}/{i}.{ext}"
    if not os.path.exists(p):
        for a in range(9):
            try:
                subprocess.run(["curl","-sfL","-m","90","-A","Mozilla/5.0","-o",p,u],check=True);break
            except Exception as e: print(i,str(e)[:60],flush=True); time.sleep(min(30,4*(a+1)))
        else: print("FAILED",i); return i,d,0,x['pageURL'],x['user'],x['tags']
        time.sleep(1.5)
    return i,d,os.path.getsize(p)//1000,x['pageURL'],x['user'],x['tags']
R=[]
with cf.ThreadPoolExecutor(2) as ex:
    for r in ex.map(g,ids): R.append(r);print(*r[:3],end=' | ')
json.dump([dict(id=r[0],page=r[3],user=r[4],tags=r[5]) for r in R],open(S+"/credits.json","w"),ensure_ascii=False)
