import json, urllib.request, urllib.parse, urllib.error, time, pathlib, subprocess
root=pathlib.Path("app/src/main/assets")
root.mkdir(parents=True,exist_ok=True)
animals={"dog":"domestic dog","cat":"domestic cat","cow":"domestic cow","horse":"domestic horse","sheep":"domestic sheep","elephant":"African elephant","lion":"lion animal","fish":"goldfish","dolphin":"bottlenose dolphin","rabbit":"domestic rabbit","chicken":"domestic chicken","duck":"mallard duck","goat":"domestic goat","bear":"brown bear","monkey":"macaque monkey","giraffe":"giraffe"}
def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":"MinikKasifler/1.0 (https://github.com/savasgngr/MinikKasifler)"})
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req,timeout=15) as response: return response.read()
        except Exception as e:
            if attempt==1: raise
            retry=e.headers.get('Retry-After','') if isinstance(e,urllib.error.HTTPError) else ''
            time.sleep(min(10,int(retry) if retry.isdigit() else 3))
credits=[]
for key,query in animals.items():
    print("Fetching",key,flush=True)
    params=urllib.parse.urlencode({"q":query,"license":"cc0,pdm","category":"photograph","page_size":20,"mature":"false"})
    try:
        results=json.loads(fetch("https://api.openverse.org/v1/images/?"+params))["results"]
    except Exception as e:
        print("Openverse unavailable:",e,flush=True)
        args=urllib.parse.urlencode({"action":"query","generator":"search","gsrsearch":query+" filetype:bitmap","gsrnamespace":6,"gsrlimit":30,"prop":"imageinfo","iiprop":"url|extmetadata","iiurlwidth":640,"format":"json"})
        pages=json.loads(fetch("https://commons.wikimedia.org/w/api.php?"+args)).get("query",{}).get("pages",{}).values()
        results=[]
        for page in pages:
            info=page.get("imageinfo",[{}])[0]; meta=info.get("extmetadata",{}); lic=meta.get("LicenseShortName",{}).get("value","").lower()
            if lic not in ("cc0","public domain","cc0 1.0"): continue
            results.append({"url":info.get("thumburl",info.get("url")),"license":"cc0" if "cc0" in lic else "pdm","title":page.get("title"),"creator":meta.get("Artist",{}).get("value"),"license_url":meta.get("LicenseUrl",{}).get("value"),"foreign_landing_url":info.get("descriptionurl")})
    for item in results[:5]:
        if item.get("license") not in ("cc0","pdm"): continue
        try:
            raw=fetch(item["url"])
            pathlib.Path("/tmp/animal-photo").write_bytes(raw)
            subprocess.run(["ffmpeg","-loglevel","error","-y","-i","/tmp/animal-photo","-vf","scale=640:640:force_original_aspect_ratio=decrease","-frames:v","1",str(root/("photo_"+key+".jpg"))],check=True,timeout=20)
            credits.append({k:item.get(k) for k in ("title","creator","license","license_url","foreign_landing_url","url")}|{"asset":key})
            break
        except Exception as e: print(key,str(e),flush=True)
    else: raise RuntimeError("No usable public-domain photo for "+key)
    time.sleep(1)
(root/"animal_photo_credits.json").write_text(json.dumps(credits,ensure_ascii=False,indent=2))
