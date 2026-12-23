"""Packs everything into one web page you can double-click. Run: python3 walk/build.py DATAFOLDER THREEFOLDER OUTFILE"""
import sys, os, base64, subprocess, tempfile, shutil
data, three, out = sys.argv[1:4]; missing = [f for f in ("house.json","house.bin.gz","light-0.jpg","night-0.jpg") if not os.path.exists(os.path.join(data,f))]; assert not missing, f"not ready to pack, still missing {missing}"; here = os.path.dirname(os.path.abspath(__file__)); rd = lambda *p: open(os.path.join(*p),encoding="utf8").read(); parts = []
for f in sorted(os.listdir(data)):
    if f == "valley.jpg": continue
    if f.endswith((".jpg",".png",".gz")): parts.append(f'<script type="text/plain" id="a-{f}">{base64.b64encode(open(os.path.join(data,f),"rb").read()).decode()}</script>')
    elif f == "house.json": parts.append(f'<script type="text/plain" id="a-{f}">{rd(data,f)}</script>')
for f in sorted(os.listdir(os.path.join(here,"beasts"))): parts.append(f'<script type="text/plain" id="a-{f}">{base64.b64encode(open(os.path.join(here,"beasts",f),"rb").read()).decode()}</script>')   # the cat and the dog
for v in ("valley.jpg","valley-dusk.jpg"): parts.append(f'<script type="text/plain" id="a-{v}">{base64.b64encode(open(os.path.join(here,v),"rb").read()).decode()}</script>')   # the view, a smaller copy of valley-360.exr
parts.append(f'<script type="text/plain" id="a-details.jpg">{base64.b64encode(open(os.path.join(here,"..","pictures","details.jpg"),"rb").read()).decode()}</script>'); names = [f[:-4] for f in sorted(os.listdir(os.path.join(here,"..","pictures"))) if f.endswith(".jpg") and f != "details.jpg"]; tmp = tempfile.mkdtemp()
for n in names:                                          # paintings and photographs, sized for the wall
    f = os.path.join(tmp,n+".jpg"); subprocess.run(["sips","-Z","1500","-s","format","jpeg","-s","formatOptions","84",os.path.join(here,"..","pictures",n+".jpg"),"--out",f],check=True,capture_output=True); parts.append(f'<script type="text/plain" id="a-pic-{n}.jpg">{base64.b64encode(open(f,"rb").read()).decode()}</script>')
shutil.rmtree(tmp)
for i,f in (("three-core","three.core.min.js"),("three","three.module.min.js")):
    js = rd(three,f); assert "</script" not in js.lower(); parts.append(f'<script type="text/plain" id="{i}">{js}</script>')
page = rd(here,"page.html").replace("<!--ASSETS-->","\n".join(parts)).replace("/*APP*/",__import__("re").sub(r"/\*([A-Z]+)\*/",lambda m: rd(here,m[1].lower()+".js"),rd(here,"app.js"))); open(out,"w",encoding="utf8").write(page); print("OK", out, round(os.path.getsize(out)/1e6,1), "MB")
