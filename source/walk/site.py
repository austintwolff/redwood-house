"""Lays the walkthrough out as a small website: a full set of files for computers and a lighter set for phones.
Run: python3 walk/site.py FULLDATA PHONEDATA THREEFOLDER OUTFOLDER"""
import sys, os, shutil, subprocess, json
full, phone, three, out = sys.argv[1:5]; missing = [os.path.join(d,f) for d in (full,phone) for f in ("house.json","house.bin.gz","light-0.jpg","night-0.jpg") if not os.path.exists(os.path.join(d,f))]; assert not missing, f"not ready to pack, still missing {missing}"; here = os.path.dirname(os.path.abspath(__file__)); rd = lambda *p: open(os.path.join(*p),encoding="utf8").read()
def shrink(src, dst, side, q): subprocess.run(["sips","-Z",str(side),"-s","format","jpeg","-s","formatOptions",str(q),src,"--out",dst],check=True,capture_output=True)
wide = lambda f: int(subprocess.run(["sips","-g","pixelWidth",f],capture_output=True,text=True).stdout.split()[-1]); size = {}
for kind,data in (("full",full),("phone",phone)):
    d = os.path.join(out,kind); shutil.rmtree(d,ignore_errors=True); os.makedirs(d); ph = kind == "phone"
    for f in sorted(os.listdir(data)):
        if f.startswith(("light-","night-")) or f in ("house.json","house.bin.gz"): shutil.copy(os.path.join(data,f),d)
    for f in sorted(os.listdir(full)):                   # the wood, stone and cloth patterns
        if f[0] == "m" and f.endswith(("H.jpg","V.jpg")): src = os.path.join(full,f); w = wide(src); shrink(src,os.path.join(d,f),max(512,w//2),82) if ph and w > 512 else shutil.copy(src,d)
    for f in sorted(os.listdir(os.path.join(here,"beasts"))): shutil.copy(os.path.join(here,"beasts",f),d)          # the cat and the dog
    for v in ("valley.jpg","valley-dusk.jpg"): shrink(os.path.join(here,v),os.path.join(d,v),4096,82) if ph else shutil.copy(os.path.join(here,v),d)
    for f in sorted(os.listdir(os.path.join(here,"..","pictures"))):
        if f == "details.jpg": shrink(os.path.join(here,"..","pictures",f),os.path.join(d,f),1536,84) if ph else shutil.copy(os.path.join(here,"..","pictures",f),d)
        elif f.endswith(".jpg"): shrink(os.path.join(here,"..","pictures",f),os.path.join(d,"pic-"+f),900 if ph else 1500,82)
    os.path.exists(os.path.join(d,"house.bin.gz")) and os.rename(os.path.join(d,"house.bin.gz"),os.path.join(d,"house.bin")) 
    size[kind] = sum(os.path.getsize(os.path.join(d,f)) for f in os.listdir(d) if not f.startswith("night-") and f != "valley-dusk.jpg")
for f in ("three.core.min.js","three.module.min.js"): shutil.copy(os.path.join(three,f),out)
shutil.copy(os.path.join(here,"icon.png"),out); shutil.copy(os.path.join(here,"cover.jpg"),out); shutil.copy(os.path.join(here,"three-LICENSE.txt"),out)
app = __import__("re").sub(r"/\*([A-Z]+)\*/",lambda m: rd(here,m[1].lower()+".js"),rd(here,"app.js")).replace("THREE_URL","./three.module.min.js"); open(os.path.join(out,"app.js"),"w",encoding="utf8").write(app)
page = rd(here,"page.html").replace("<!--ASSETS-->","").replace('<body class="packed">','<body>')
page = page.replace("<!--HEAD-->",'\n<meta name="description" content="A redwood house on a hillside, to walk through in your browser."><meta property="og:title" content="The Redwood House"><meta property="og:description" content="Walk through it on a computer or a phone."><meta property="og:image" content="cover.jpg"><link rel="icon" href="icon.png"><link rel="apple-touch-icon" href="icon.png"><link rel="manifest" href="app.webmanifest">')
a = page.index('<script type="text/plain" id="app">'); b = page.index("</script></body>")
page = page[:a]+f'<script>window.HOUSE_FILES={json.dumps(size)};window.addEventListener("unhandledrejection",e=>console.error(e.reason))</script>\n<script type="module">import("./app.js").catch(e=>{{console.error(e);document.getElementById("go").textContent="Couldn\'t open the house. Tap to try again.";document.getElementById("go").disabled=false;document.getElementById("go").onclick=()=>location.reload()}});'+page[b:]
open(os.path.join(out,"index.html"),"w",encoding="utf8").write(page); open(os.path.join(out,".nojekyll"),"w").close()
json.dump(dict(name="The Redwood House",short_name="Redwood House",display="fullscreen",background_color="#1d1612",theme_color="#1d1612",start_url="./",icons=[dict(src="icon.png",sizes="512x512",type="image/png")]),open(os.path.join(out,"app.webmanifest"),"w"))
print("OK",{k:round(v/1e6,1) for k,v in size.items()},"MB to open;",round(sum(os.path.getsize(os.path.join(r,f)) for r,_,fs in os.walk(out) for f in fs if ".git" not in r)/1e6,1),"MB in all")
