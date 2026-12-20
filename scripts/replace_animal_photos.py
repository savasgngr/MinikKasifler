import pathlib,json,hashlib,urllib.parse,subprocess
root=pathlib.Path("app/src/main/assets")
files={"dog":("Photo of a standing dog.jpg","ContaDeletada2906","cc0"),"cat":("Animals 001.JPG","Albertyanks - Albert Jankowski","pdm"),"cow":("Lone Cattle.jpg","Sue Sheen","cc0"),"horse":("Domestic horse (Essenpas, Bemmel).jpg","Industrees","cc0"),"sheep":("Sheep (publi domain).JPG","MAKY.OREL","cc0"),"lion":("African Lion - 52673410231.jpg","Mathias Appel","cc0"),"rabbit":("Bunny Photo.jpg","Miscellaneous contributor","cc0"),"chicken":("White hen 2025.jpg","Nat1620","cc0"),"goat":("Pet Goat.jpg","Shed","cc0")}
credits=json.loads((root/"animal_photo_credits.json").read_text())
for key,(name,author,license) in files.items():
    name=name.replace(" ","_")
    h=hashlib.md5(name.encode()).hexdigest()
    url="https://upload.wikimedia.org/wikipedia/commons/"+h[0]+"/"+h[:2]+"/"+urllib.parse.quote(name)
    print(key,url,flush=True)
    subprocess.run(["curl","-fL","--retry","2","--max-time","45","-A","MinikKasifler/4.0 (https://github.com/savasgngr/MinikKasifler)","-o","/tmp/animal-source",url],check=True,timeout=150)
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i","/tmp/animal-source","-vf","scale=640:640:force_original_aspect_ratio=decrease","-frames:v","1",str(root/("photo_"+key+".jpg"))],check=True,timeout=30)
    credits=[x for x in credits if x["asset"]!=key]
    credits.append(dict(asset=key,title=name,creator=author,license=license,license_url="https://creativecommons.org/publicdomain/"+("zero/1.0/" if license=="cc0" else "mark/1.0/"),foreign_landing_url="https://commons.wikimedia.org/wiki/File:"+urllib.parse.quote(name),url=url))
(root/"animal_photo_credits.json").write_text(json.dumps(credits,ensure_ascii=False,indent=2))
(root/"photo_revision_2.txt").write_text("Fixed source selection; visual review still required.\n")
