import json, urllib.request, urllib.parse, time, pathlib, subprocess
root=pathlib.Path("app/src/main/assets")
root.mkdir(parents=True,exist_ok=True)
animals={"dog":"domestic dog","cat":"domestic cat","cow":"domestic cow","horse":"domestic horse","sheep":"domestic sheep","elephant":"African elephant","lion":"lion animal","fish":"goldfish","dolphin":"bottlenose dolphin","rabbit":"domestic rabbit","chicken":"domestic chicken","duck":"mallard duck","goat":"domestic goat","bear":"brown bear","monkey":"macaque monkey","giraffe":"giraffe"}
def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"MinikKasifler/1.0 (https://github.com/savasgngr/MinikKasifler)"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,timeout=60) as response: return response.read()
        except Exception:
            if attempt==2: raise
            time.sleep(3*(attempt+1))
credits=[]
for key,query in animals.items():
    params=urllib.parse.urlencode({"q":query,"license":"cc0,pdm","category":"photograph","page_size":20,"mature":"false"})
    results=json.loads(fetch("https://api.openverse.org/v1/images/?"+params))["results"]
    for item in results:
        if item.get("license") not in ("cc0","pdm"): continue
        try:
            raw=fetch(item["url"])
            pathlib.Path("/tmp/animal-photo").write_bytes(raw)
            subprocess.run(["ffmpeg","-loglevel","error","-y","-i","/tmp/animal-photo","-vf","scale=640:640:force_original_aspect_ratio=decrease","-frames:v","1",str(root/("photo_"+key+".jpg"))],check=True)
            credits.append({k:item.get(k) for k in ("title","creator","license","license_url","foreign_landing_url","url")}|{"asset":key})
            break
        except Exception as e: print(key,str(e))
    else: raise RuntimeError("No usable public-domain photo for "+key)
    time.sleep(1)
(root/"animal_photo_credits.json").write_text(json.dumps(credits,ensure_ascii=False,indent=2))
