import json,os,sys,urllib.request,urllib.error
full=open('scripts/tsmc/script.txt',encoding='utf-8').read().strip()
t=open(sys.argv[1],encoding='utf-8').read().strip()
body=json.dumps({"text":t+"\n"+full,"voiceId":"57e4df3d-1803-5cfb-9be6-84c9430275ea","format":"wav","version":"latest"}).encode()
req=urllib.request.Request("https://api.arabyvoice.com/api/generate",data=body,method="POST",headers={"Authorization":"Bearer "+os.environ["ARABYVOICE_API_KEY"],"Content-Type":"application/json","User-Agent":"openmontage-tts/1.0"})
try: urllib.request.urlopen(req,timeout=60); print("GENERATED (charged!)")
except urllib.error.HTTPError as e: r=json.loads(e.read()); print(len(t),"chars; estimate ~", r.get("estimatedSeconds",0)-83, r)
