import json,re,subprocess,time,xml.etree.ElementTree as ET
from pathlib import Path
names=["Hayvanlar Alemi","Renkler","Sayılar","Şekiller","Meyve ve sebzeler","Taşıtlar","Yapbozlar","Müzik","Hafıza","Günlük yaşam","Çizim","Boyama"]
def adb(*args): return subprocess.check_output(["adb",*args],text=True)
def bounds(node):
    return tuple(map(int,re.findall(r"\d+",node.attrib["bounds"])))
def dump(name="test"):
    adb("shell","uiautomator","dump","/sdcard/check.xml")
    adb("pull","/sdcard/check.xml",name+".xml")
    return ET.parse(name+".xml").getroot()
def find(root,**attrs):
    return [n for n in root.iter("node") if all(n.get(k)==v for k,v in attrs.items())]
def tap(n):
    l,t,r,b=bounds(n);adb("shell","input","tap",str((l+r)//2),str((t+b)//2));time.sleep(1.5)
def home_check(root):
    cards=[]
    for title in names:
        ns=find(root,**{"content-desc":title,"clickable":"true"})
        assert len(ns)==1,"Expected one native card: "+title
        cards.append(bounds(ns[0]))
    l,t,r,b=bounds(next(root.iter("node")))
    for i,(x,y,X,Y) in enumerate(cards):
        assert l<=x<X<=r and t<=y<Y<=b,"Card clipped"
        for x2,y2,X2,Y2 in cards[:i]:
            assert min(X,X2)<=max(x,x2) or min(Y,Y2)<=max(y,y2),"Cards overlap"
    assert all(cards[i][0]<cards[i+1][0] for i in range(5))
    assert all(cards[i][0]<cards[i+1][0] for i in range(6,11))
    assert max(c[3] for c in cards[:6])<=min(c[1] for c in cards[6:])
    switches=find(root,text="Otomatik ilerleme",clickable="true")
    assert len(switches)==1
    return switches[0]
def get_home(root): 
    home_check(root)
    return root
# Complete the actual first-run dialog explicitly. Back merely cancels it,
# leaves nameAsked false, and causes it to reappear when returning home.
initial=dump("onboarding")
skip=[n for n in initial.iter("node") if (n.get("text") or "").casefold()=="atla" and n.get("clickable")=="true"]
if skip:
    assert len(skip)==1
    tap(skip[0])
root=dump("home")
get_home(root)
with open("home-preview.png","wb") as f: subprocess.run(["adb","exec-out","screencap","-p"],stdout=f,check=True)
results={"compact_cards":12,"onboarding_choice_completed":bool(skip)}
def record():
    Path("native-home-test.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
record()
for category in names[:2]:
    root=get_home(dump())
    tap(find(root,**{"content-desc":category,"clickable":"true"})[0])
    levels=dump()
    assert find(levels,text="Seviye 1"),"Level menu failed"
    if category=="Renkler":
        adb("logcat","-c")
        tap(find(levels,text="Seviye 1")[0]);time.sleep(4)
        log=adb("logcat","-d","-s","MinikVoice:I","*:S")
        assert "Bundled recording started" in log,"Bundled voice playback did not start"
        game=dump()
        back=find(game,text="‹ Ana sayfa")
    else: back=find(levels,text="‹ Ana sayfa")
    assert back,"Home button missing"
    tap(back[0]);get_home(dump())
    results[category+"_navigation"]=True
    print("Navigation test passed:",category,flush=True);record()
results["color_bundled_voice_started"]=True
root=get_home(dump());sw=home_check(root);original=sw.get("checked")
tap(sw);changed=home_check(dump()).get("checked");assert changed!=original
adb("shell","am","force-stop","com.savasgngr.minikkasifler")
adb("shell","am","start","-n","com.savasgngr.minikkasifler/.MainActivity");time.sleep(3)
root=get_home(dump());assert home_check(root).get("checked")==changed
tap(home_check(root));assert home_check(dump()).get("checked")==original
results["auto_persistence"]=True
record()
try:
    adb("shell","wm","size","720x1280");time.sleep(3)
    adb("shell","am","force-stop","com.savasgngr.minikkasifler")
    adb("shell","am","start","-n","com.savasgngr.minikkasifler/.MainActivity");time.sleep(4)
    get_home(dump("wide-home"))
    with open("wide-home-preview.png","wb") as f: subprocess.run(["adb","exec-out","screencap","-p"],stdout=f,check=True)
    results["wide_cards"]=12
    record()
finally:
    adb("shell","wm","size","reset")
Path("native-home-test.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("Native home assertions passed:",json.dumps(results,ensure_ascii=False))