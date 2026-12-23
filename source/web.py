"""Turns the house into data for the browser walkthrough: works out the light on every surface once, then saves shapes, pictures and a map of where you can walk.
Run: HOUSE_WEB=1 blender -b --factory-startup --python-exit-code 1 -P web.py -- OUTFOLDER light|night|tiles|shapes [quick|phone|patch]      (independent parts; walk, glow0, glow1 and glow2 work out the map and the light on the plants side by side, and shapes picks up what they saved; light and tiles use the graphics chip; patch = redo only the pictures' light)"""
import bpy, sys, os, math, random, time, json, gzip, numpy as np
from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); args = sys.argv[sys.argv.index("--")+1:]; DST = os.path.abspath(args[0]); PHONE = "phone" in args; QUICK = "quick" in args or PHONE; PART = args[1]; PATCH = "patch" in args; NIGHT = PART == "night"; LIT = PART in ("light","night"); HELP = PART in ("walk","glow0","glow1","glow2"); assert LIT or HELP or PART in ("tiles","shapes"); os.makedirs(DST, exist_ok=True); os.environ["HOUSE_WEB"] = "1"; T0 = time.time()
say = lambda *a: print("OK", round(time.time()-T0), "s", *a, flush=True)
src = open(os.path.join(HERE,"house.py")).read().split("# ================= cameras")[0]; __file__ = os.path.join(HERE,"house.py"); exec(compile(src,"house.py","exec")); say("house built")
E = lambda a,dt: np.asarray(a,dtype=dt)
TITLED = set(TITLES.values())
# ---------------- sort everything: plants (shared shapes), see-through or glowing pieces, and solid surfaces
KIND = {GLASS:"glass",POOL:"pool",LAKE:"lake",TUBW:"tub",STREAMW:"stream",FALL:"fall",SHEET:"fall",FIRE:"fire",BULB:"bulb",MIRROR:"mirror",EMBER:"ember",GASF:"gas"}
KIND.update({m:"neon" for m in GLOWS}); PLANTS = ("tree ","plant ","fig","boulder"); TRAINS = {f"train{k}":(5.6+.35*k,1.6,(TRAIN[0]["z"] if TRAIN else 0)) for k in range(4)}      # the train is made at the origin, so it is lit in the middle of the room
objs = [o for o in sc.collection.all_objects if o.type == 'MESH']; plants = [o for o in objs if o.name.startswith(PLANTS)]; solid = [o for o in objs if o not in set(plants) and o is not hill]
V,F3,mats,midx = [],[],[],{}; nv = 0; faces = []                        # faces: (vertex ids, material, smooth, area, normal)
for o in solid:
    me = o.data; b = bmesh.new(); b.from_mesh(me)
    b.normal_update(); lone = [(f,f.normal.copy()) for f in b.faces if all(len(e.link_faces) == 1 for e in f.edges)]
    if len(b.faces) > 1: bmesh.ops.recalc_face_normals(b, faces=b.faces); b.normal_update(); [f.normal_flip() for f,n0 in lone if f.normal.dot(n0) < 0]     # a loose flat disc has no inside, so trust the way it was drawn
    b.faces.ensure_lookup_table(); M = o.matrix_world; art_ = b.loops.layers.uv.get("art")
    if MOVES.get(o.name) in TRAINS: M = Matrix.Translation(TRAINS[MOVES[o.name]])
    if len(b.faces) == 1 and b.faces[0].normal.z < -.5: b.faces[0].normal_flip()
    V += [tuple(M@v.co) for v in b.verts]; b.verts.index_update(); ms = me.materials
    for f in b.faces:
        m = ms[min(f.material_index,len(ms)-1)] or PLASTER
        if m not in midx: midx[m] = len(mats); mats.append(m)
        ar = f.calc_area()
        if ar > 1e-8: faces.append(([v.index+nv for v in f.verts], midx[m], f.smooth, ar, tuple(f.normal), o.name, [tuple(l[art_].uv) for l in f.loops] if art_ and (m in (DECAL,DECALG) or m in TITLED) else None))
    nv += len(b.verts); b.free()
V = E(V,np.float64); say("faces",len(faces),"materials",len(mats))
spec = [f for f in faces if mats[f[1]] in KIND]; stat = [f for f in faces if mats[f[1]] not in KIND]

# ---------------- lay every face out on light sheets
def frame(f):
    if f[2] and len(f[0]) in (3,4): return E([(0,0),(1,0),(1,1),(0,1)][:len(f[0])],float),E((.01,.01),float)      # curved shapes: one light value per corner
    p = V[f[0]]; n = E(f[4],float); e = np.roll(p,-1,0)-p; k = np.argmax((e**2).sum(1)); u = e[k]/np.linalg.norm(e[k]); w = np.cross(n,u); q = np.stack([p@u,p@w],1); lo = q.min(0); sz = np.maximum(q.max(0)-lo,1e-6); return (q-lo)/sz, sz
fr = [frame(f) for f in stat]; SH = 2048 if QUICK else 4096
def dens(f):
    c = V[f[0]].mean(0); outside = c[1] < -4.6 and c[2] > -.6 or c[0] > 12.5 or c[2] > 10 or c[0] < -11.5; return (24 if outside else 62)*(.5 if QUICK else 1)
sizes = [(min(1600,max(2,math.ceil(s[0]*d_))),min(1600,max(2,math.ceil(s[1]*d_)))) for (q,s),d_ in zip(fr,[dens(f) for f in stat])]
order = sorted(range(len(stat)), key=lambda i:(-max(sizes[i][1],1),-sizes[i][0])); small = [i for i in order if sizes[i][0]*sizes[i][1] <= 24]; ss = set(small); big = [i for i in order if i not in ss]
place = {}; sheets = []
def pack(ids, S, tag):
    x = y = row = 0; sheets.append((tag,S))
    for i in ids:
        w_,h_ = sizes[i]
        if x+w_ > S: x = 0; y += row; row = 0
        if y+h_ > S: sheets.append((tag,S)); x = y = row = 0
        place[i] = (len(sheets)-1,x,y); x += w_; row = max(row,h_)
pack(big,SH,"L"); pack(small,2048,"S"); say("light sheets",sheets,"small faces",len(small))
# ---------------- one object per sheet replaces the originals
shaderless = [m for m in mats if m.node_tree and "Principled BSDF" in m.node_tree.nodes]
for m in shaderless:
    i_ = m.node_tree.nodes["Principled BSDF"].inputs["Metallic"]; m["metal"] = i_.default_value; i_.default_value = 0
def build(name, ids, src_):
    me = bpy.data.meshes.new(name); used = sorted({v for i in ids for v in src_[i][0]}); remap = np.full(len(V),-1); remap[used] = np.arange(len(used)); me.from_pydata(V[used].tolist(),[],[[int(remap[v]) for v in src_[i][0]] for i in ids]); [me.materials.append(m) for m in mats]
    me.polygons.foreach_set("material_index",[src_[i][1] for i in ids]); me.polygons.foreach_set("use_smooth",[src_[i][2] for i in ids]); o = bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
bakes = []
for k,(tag,S) in enumerate(sheets if LIT else []):
    ids = [i for i in big+small if place[i][0] == k]
    if PATCH: rest = [i for i in ids if mats[stat[i][1]] not in CANVASES]; build(f"rest{k}",rest,stat); ids = [i for i in ids if mats[stat[i][1]] in CANVASES]
    if not ids: continue
    o = build(f"sheet{k}",ids,stat); uv = o.data.uv_layers.new(name="light"); co_ = np.concatenate([(fr[i][0]*sizes[i]+place[i][1:3])/S for i in ids]); uv.data.foreach_set("uv",co_.astype(np.float32).ravel()); assert len(o.data.loops) == len(co_); bakes.append((o,S,k,ids))
if LIT:
    build("special",range(len(spec)),spec)
    for o in solid: bpy.data.objects.remove(o)
uv = hill.data.uv_layers.new(name="light"); HV = E([v.co[:] for v in hill.data.vertices],np.float64); li = np.zeros(len(hill.data.loops),int); hill.data.loops.foreach_get("vertex_index",li); uv.data.foreach_set("uv",((HV[li][:,:2]-(X0,Y0))/(X1-X0,Y1-Y0)).astype(np.float32).ravel()); hill.data.normals_split_custom_set if False else None
if NIGHT:                                            # dusk sky, sun gone, every lamp turned up
    pano.image = bpy.data.images.load(os.path.join(HERE,"valley-dusk.exr")); sun.energy = .12; sun.color = (1,.50,.30); aim((-.9,-.6,.12)); setsky(-.5,1.0)
    for l_ in LAMPS: l_.energy = l_["day"]*3.6
    SHADE.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3
say("sheets built")
# ---------------- work out the light
sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dv in p.devices: dv.use = dv.type == 'METAL'
sc.cycles.device = 'GPU'; sc.cycles.max_bounces = 7; sc.cycles.transparent_max_bounces = 16; sc.cycles.sample_clamp_indirect = 4; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = False; sc.render.use_persistent_data = True
sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True; sc.render.bake.use_pass_color = False; sc.render.bake.margin = 0; sc.render.bake.use_clear = False
def target(o, img):
    for m in {s.material for s in o.material_slots if s.material}:
        n = m.node_tree.nodes.get("BAKE") or m.node_tree.nodes.new("ShaderNodeTexImage"); n.name = "BAKE"; n.image = img; n.select = True; m.node_tree.nodes.active = n
def bake(o, S, spp, name):
    img = bpy.data.images.new(name,S,S,float_buffer=True,is_data=True); img.pixels.foreach_set(np.full(S*S*4,-1,np.float32)); target(o,img); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.cycles.samples = spp
    bpy.ops.object.bake(type='DIFFUSE'); a = np.empty(S*S*4,np.float32); img.pixels.foreach_get(a); a = a.reshape(S,S,4)[:,:,:3].copy(); bpy.data.images.remove(img); return a
def fill(a, it=6):                                  # grow colour into the unlit corners of odd-shaped faces
    for _ in range(it):
        hole = a[:,:,0] < 0
        if not hole.any(): break
        s = np.zeros_like(a); c = np.zeros(a.shape[:2],np.float32); good = np.where(hole[...,None],0,a); g = (~hole).astype(np.float32)
        for ax,sh in ((0,1),(0,-1),(1,1),(1,-1)): s += np.roll(good,sh,ax); c += np.roll(g,sh,ax)
        k = hole&(c > 0); a[k] = (s[k]/c[k][:,None])
    return np.maximum(a,0)
def save(a, name, q=95, srgb=False, fmt='JPEG'):
    h_,w_ = a.shape[:2]; im = bpy.data.images.new("o",w_,h_,is_data=True); px = np.ones((h_,w_,4),np.float32); px[:,:,:3] = np.clip(a,0,1); im.pixels.foreach_set(px.ravel()); im.file_format = fmt; im.filepath_raw = os.path.join(DST,name); im.save(quality=q) if fmt == 'JPEG' else im.save(); bpy.data.images.remove(im)
def smooth_corners(a, ids):                          # neighbours on a curved surface share the light at their common corner
    tot,cnt = {},{}; at_ = []
    for i in ids:
        f = stat[i]
        if not (f[2] and len(f[0]) in (3,4)): continue
        _,x,y = place[i]
        for v,(cx,cy) in zip(f[0],((0,0),(1,0),(1,1),(0,1))): q = a[y+cy,x+cx]; tot[v] = tot.get(v,0)+q; cnt[v] = cnt.get(v,0)+1; at_.append((y+cy,x+cx,v))
    val = {v:tot[v]/cnt[v] for v in tot}
    for _ in range(2):                               # and calm what grain is left, along the surface only
        s_,c_ = {},{}
        for i in ids:
            f = stat[i]
            if not (f[2] and len(f[0]) in (3,4)): continue
            q = f[0]; vals = [val[v] for v in q]
            for j,v in enumerate(q): s_[v] = s_.get(v,0)+vals[j-1]+vals[(j+1)%len(q)]; c_[v] = c_.get(v,0)+2
        val = {v:val[v]*.5+s_[v]/c_[v]*.5 for v in val}
    for y,x,v in at_: a[y,x] = val[v]
def clean(a, ids):                                  # remove grain without blurring across edges, shadows or neighbouring pieces
    own = np.zeros(a.shape[:2],np.int32)
    for i in ids: _,x,y = place[i]; w_,h_ = sizes[i]; own[y:y+h_,x:x+w_] = i+1
    top_ = int(max((place[i][2]+sizes[i][1] for i in ids),default=1)); a_,own = a[:top_],own[:top_]; K = {-2:.0625,-1:.25,0:.375,1:.25,2:.0625}; cube = np.cbrt
    for step,sig in ((1,.30),(2,.16),(4,.09),(1,.09)):
        g = cube(a_); lum = g.mean(2); s1,c1 = lum*.0,lum*0
        for dy in (-1,0,1):
            for dx in (-1,0,1): m = np.roll(own,(dy,dx),(0,1)) == own; s1 += np.roll(lum,(dy,dx),(0,1))*m; c1 += m
        ref = s1/c1; tot = np.zeros_like(a_); wt = np.zeros_like(lum)
        for dy,ky in K.items():
            for dx,kx in K.items():
                sh = (dy*step,dx*step); w_ = ky*kx*(np.roll(own,sh,(0,1)) == own)*np.exp(-((np.roll(ref,sh,(0,1))-ref)/sig)**2); wt += w_; tot += np.roll(a_,sh,(0,1))*w_[...,None]
        a_ = tot/wt[...,None]
    a[:top_] = a_; return a
ENC = lambda a: np.cbrt(np.clip(a,0,4)/4)           # cube root keeps detail in the dark corners
if LIT and not PATCH: hl = fill(bake(hill,1024 if QUICK else 2048,64 if PHONE else 24 if QUICK else 96,"hill")); save(ENC(hl),("night" if NIGHT else "light")+"-hill.jpg",85 if NIGHT else 92); say("hill light", float(hl.mean()))
if PATCH:
    for o,S,k,ids in bakes:
        a = clean(fill(bake(o,S,512,"patch")),ids); nm_ = f"{'night' if NIGHT else 'light'}-{k}.{'png' if sheets[k][0]=='S' else 'jpg'}"; im = bpy.data.images.load(os.path.join(DST,nm_)); im.colorspace_settings.name = 'Non-Color'; b_ = np.empty(S*S*4,np.float32); im.pixels.foreach_get(b_); b_ = b_.reshape(S,S,4)[:,:,:3].copy(); bpy.data.images.remove(im)
        for i in ids: _,x,y = place[i]; w_,h_ = sizes[i]; q = a[y:y+h_,x:x+w_]; say("patched",nm_,(x,y,w_,h_),"was",round(float(b_[y:y+h_,x:x+w_].mean()),3),"light now",round(float(q.mean()),3)); b_[y:y+h_,x:x+w_] = ENC(q)
        save(b_,nm_,94,fmt='PNG' if sheets[k][0]=="S" else 'JPEG')
    sys.exit(0)
for o,S,k,ids in bakes:
    a = bake(o,S,((96 if NIGHT else 160) if PHONE else 24 if QUICK else 112 if NIGHT else 208)*(1 if (QUICK and not PHONE) or sheets[k][0] == "L" else 3),f"b{k}"); say("sheet",k,"mean",float(a[a>=0].mean()),"empty",float((a[:,:,0]<0).mean())); a = fill(a); a = clean(a,ids) if sheets[k][0] == 'L' else a; smooth_corners(a,ids); say('cleaned'); nm_ = "night" if NIGHT else "light"; save(ENC(a),f"{nm_}-{k}.png" if sheets[k][0]=="S" else f"{nm_}-{k}.jpg",84 if NIGHT else 93,fmt='PNG' if sheets[k][0]=="S" else 'JPEG')
# ---------------- colour tiles for each patterned material, seen flat (H) and upright (V)
TILE = {STONE:4,PAVE:4,WOOD:4,DECK:4,FLOOR:4,SOFFIT:4,GROUND:14,DRIVE:6,GARF:4,GRAVEL:2,BRICKM:2.15,BRICKV:2.15}; tiles = {}; patterned = [m for m in mats+[GROUND,BOULDER,BARK] if m in shaderless+[GROUND,BOULDER,BARK] and m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].is_linked and m not in CANVASES and m not in (DECAL,DECALG)]
if PART == "tiles": [bpy.data.objects.remove(o) for o in list(sc.collection.all_objects)]
sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = False; sc.render.bake.use_pass_color = True
for m in dict.fromkeys(patterned):
    T = TILE.get(m,2.0 if m in (WALNUT,TEAK,OAKW,BEAM,QUARTZ,BOULDER,BARK) else 1.0); R_ = 2048 if T >= 4 else 1024 if T == 2 else 512; key = f"m{len(tiles)}"; tiles[m] = (key,T)
    if PART != "tiles": continue
    for s,q in (("H",[(0,0,0),(T,0,0),(T,T,0),(0,T,0)]),("V",[(0,0,0),(T,0,0),(T,0,T),(0,0,T)])):
        o = mesh("tile",q,[(0,1,2,3)],m); o.data.attributes.new("grain",'FLOAT_VECTOR','FACE').data.foreach_set("vector",[1,0,0]); uv = o.data.uv_layers.new(name="light"); uv.data.foreach_set("uv",[0,0,1,0,1,1,0,1]); a = np.maximum(bake(o,R_,6,"t"),0); save(np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055),f"{key}{s}.jpg",86); bpy.data.objects.remove(o)
say("colour tiles",len(tiles))
if PART != "shapes" and not HELP: sys.exit(0)
# ---------------- write the shapes
blob = bytearray(); meta = {"meshes":[],"plants":[],"tiles":{k:T for k,T in tiles.values()},"sheets":[t for t,_ in sheets],"pics":list(CANVASES.values()),"fires":FIRES_AT,"only":{}}
def put_(a): 
    while len(blob)%4: blob.append(0)
    at_ = len(blob); blob.extend(a.tobytes()); return [at_,int(a.size)]
def tri(f): p = V[f[0]]; n = len(f[0]); return [(0,i,i+1) for i in range(1,n-1)] if n < 5 else [tuple(t) for t in __import__("mathutils").geometry.tessellate_polygon([[Vector(q) for q in p]])]
VN = np.zeros_like(V)
for f in faces:
    if f[2]: VN[f[0]] += E(f[4],float)*f[3]
VN /= np.maximum(np.linalg.norm(VN,axis=1,keepdims=True),1e-9)
POLE = {}                                            # the tip of a cushion, where many slivers meet: too small to hold its own light
for f in stat:
    if f[2] and len(f[0]) == 3:
        for v in f[0]: POLE[v] = POLE.get(v,0)+1
def emit(name, fs, light=None, **extra):
    pos,nor,col,luv,idx,art = [],[],[],[],[],[]; b = 0
    for f,l in fs:
        q = V[f[0]]; k = len(q); pos.append(q); nn = VN[f[0]] if f[2] else np.tile(f[4],(k,1)); nor.append(nn); m = mats[f[1]]; c = m.diffuse_color[:3] if m not in tiles else (1,1,1); col.append(E([[1-u for u in murk(wz-z_)] for z_ in q[:,2]],float) if m is BED else np.tile(c,(k,1)))
        if l is not None:
            g_,s_ = fr[l][0],E(sizes[l],float); _,x,y = place[l]; S = sheets[place[l][0]][1]; g_ = g_*(s_-1)+.5; tip = [j for j in range(k) if k == 3 and f[2] and POLE[f[0][j]] > 7]
            if len(tip) == 1: g_[tip[0]] = np.delete(g_,tip[0],0).mean(0)        # so it borrows the light from the ring around it
            luv.append((g_+(x,y))/S)
        if extra.get("art"): art.append(E(f[6],float))
        fn = E(f[4],float)
        for t in tri(f):
            a_,b_,c_ = q[list(t)]; t = t if np.dot(np.cross(b_-a_,c_-a_),fn) > 0 else t[::-1]; idx += [b+t[0],b+t[1],b+t[2]]
        b += k
    pos = np.concatenate(pos).astype(np.float32); d_ = dict(name=name,pos=put_(pos),nor=put_((np.concatenate(nor)*127).round().astype(np.int8)),col=put_((np.sqrt(np.clip(np.concatenate(col),0,1))*255).round().astype(np.uint8)),idx=put_(E(idx,np.uint32)),**extra)
    if luv: d_["luv"] = put_((np.concatenate(luv)*65535).round().astype(np.uint16))
    if art: d_["auv"] = put_((np.clip(np.concatenate(art),0,1)*65535).round().astype(np.uint16))
    meta["meshes"].append(d_)
groups = {}
GLOSS = {**{m:8 for m in CANVASES},GILT:.8,GILTD:.8,BSTEEL:.8,COPPER:.8,GREENG:.7,OILG:.7,ENAMEL:.4,plainc:.5,clay2:.3,OCHREG:.5,LEATHER:.25,SHADE:9,FLOOR:.4,GARF:.45,CREAMG:.6,POOLISH:1,COFFEE:.8,APPLE:.5,QUARTZ:.7,PAVE:.12,SCREEN:1,BLACK:.5,STEEL:.8,BRASS:.8,CAR:1,CAR2:1,WALNUT:.25,WHITE:.6,VINYL:.8,OAKW:.25,TEAK:.2,ROOF:.3,DECK:.1,CHROME:.8,BAKE:.7,IVORY:.3,CGLASS:.8,CARG:1,CARS_:1,SEAFOAM:.6,TOMATO:.6,BUTTER:.6,ROBIN:.6,MAHOG:.5,SPRUCE:.4,MAPLEW:.3,ROSEW:.4,REDL:.6,LENS:.6,BARK:7,SOUP:.5}
SOLIDWOOD = tuple(SOLIDWOOD)+tuple(m for m in (MAHOG,SPRUCE,MAPLEW,ROSEW) if m in tiles); meta["only"] = {tiles[m][0]:v for m,v in ((BRICKM,"V"),(BRICKV,"H"),(BARK,"V")) if m in tiles}; ART = {DECAL:1,DECALG:2,**{m:3 for m in TITLED}}; SWAY = lambda f: f[5].startswith("curtain")
def upright(f):                                      # does the grain run across the picture's own direction?
    q = V[f[0]]; e = np.roll(q,-1,0)-q; d_ = np.abs(e[np.argmax((e**2).sum(1))]); return bool(d_[1] > d_[0] if abs(f[4][2]) > .6 else d_[2] > max(d_[0],d_[1]))
for i,f in enumerate([] if HELP else stat): m = mats[f[1]]; groups.setdefault((tiles[m][0] if m in tiles else "", place[i][0], GLOSS.get(m,0), m in SOLIDWOOD and upright(f), list(CANVASES).index(m) if m in CANVASES else -1, not f[2], ART.get(m,0), MOVES.get(f[5],""),SWAY(f)),[]).append((f,i))
for (t_,sh,gl,up_,pc_,fl_,ar_,mv_,sw_),fs in groups.items(): emit("solid",fs,tile=t_,sheet=sh,gloss=gl,turn=up_ or gl == 7,pic=pc_,flat=fl_,art=ar_,move=mv_,sway=sw_)
sg = {}
for f in ([] if HELP else spec): sg.setdefault((KIND[mats[f[1]]],MOVES.get(f[5],"")),[]).append((f,None))
for (k,mv_),fs in sg.items():
    if k != "fire": emit(k,fs,move=mv_)                       # the page draws its own flames
meta["hill"] = dict(x0=X0,x1=X1,y0=Y0,y1=Y1,nx=nx,ny=ny,h=put_(HV[:,2].astype(np.float32)),tile=tiles[GROUND][0],zone=put_((np.clip(E(ZONES,np.float64),0,1)*255).round().astype(np.uint8))); meta.update(pets=True,sheet5=1,pivot={**{k:[round(q,4) for q in v] for k,v in PIVOT.items()},**{k:[*v,0] for k,v in TRAINS.items()}},clocks=CLOCKS,train=TRAIN,juke=JUKE,lava=LAVA,candles=CANDLES,bubble=BUBBLE,tank=TANK,curios=rooms.CURIOS); say("shapes",len(blob)//1000000,"MB",len(meta["meshes"]),"groups")
# ---------------- plants: lighter versions plus where each one stands and how much light reaches it
deps = bpy.context.evaluated_depsgraph_get(); SUN = Vector(DAY).normalized(); rr = random.Random(5); hero = {}
for o in plants: hero.setdefault(o.data,[]).append(o)
if PART in ("shapes","glow0","glow1","glow2") and not all(os.path.exists(os.path.join(DST,f"glow{k}.npy")) for k in range(3)):      # what casts shade: the house, the hill, and a light version of every tree
    sv = V.tolist(); sf = [[f[0][i] for i in t] for f in faces if mats[f[1]] not in KIND for t in ([tuple(range(len(f[0])))] if len(f[0]) < 5 else tri(f))]; HOUSEB = BVHTree.FromPolygons(sv,sf); hb = len(sv); sv = sv+HV.tolist(); sf = sf+[[hb+i for i in p_.vertices] for p_ in hill.data.polygons]; tv2,tf2 = [],[]
    for o in plants:
        if not o.name.startswith("tree "): continue
        d = WEBP[o.data]; q = d.get("far") or d["lo"] or d; P_ = E(q["p"]+(d["tv"] if "tv" in d else []),float)*(o.scale.x,o.scale.x,o.scale.z); c_,s_ = math.cos(o.rotation_euler.z),math.sin(o.rotation_euler.z); k = len(tv2); n_ = len(q["p"]); tv2 += np.stack([P_[:,0]*c_-P_[:,1]*s_+o.location.x,P_[:,0]*s_+P_[:,1]*c_+o.location.y,P_[:,2]+o.location.z],1).tolist(); tf2 += [[k+i for i in g] for g in q["q"]]+[[k+n_+i for i in g] for g in d.get("tf",[])]
    TREESB = BVHTree.FromPolygons(tv2,tf2); GROUNDB = BVHTree.FromPolygons(sv,sf); say("shade ready",len(sf),len(tf2))
def lit(o):
    w_h = WEBP[o.data]["h"] if o.data in WEBP else .7; top_ = (w_h*(.40 if o.name.startswith("tree redwood") else .75))*o.scale.z; s = a = 0
    for k in range(6):
        q = Vector((o.location.x+rr.uniform(-.5,.5)*o.scale.x,o.location.y+rr.uniform(-.5,.5)*o.scale.x,o.location.z+top_*rr.uniform(.8,1.3)))
        for v,w_ in ((SUN,0),(Vector((rr.gauss(0,.6),rr.gauss(0,.6),1)).normalized(),1)):
            free = GROUNDB.ray_cast(q+v*.3,v)[0] is None
            if free:                                     # crowns are not solid: some light comes through every one
                p_ = q+v*(3 if o.name.startswith("tree ") else .3); hits = 0
                while hits < 3:
                    h_ = TREESB.ray_cast(p_,v)
                    if h_[0] is None: break
                    hits += 1; p_ = h_[0]+v*.6
                free = .62**hits
            a += w_*free/6; s += (1-w_)*free/6
    b_ = 0; q = Vector((o.location.x,o.location.y,o.location.z+top_*.8))                # warm lamplight reaching this plant in the evening
    for lp_ in LAMP_AT:
        v = lp_[0]-q; d_ = v.length
        if d_ < 9: b_ += lp_[1]*3.6/(12.566*max(.25,d_*d_))*(1 if HOUSEB.ray_cast(q,v.normalized(),max(.01,d_-.25))[0] is None else .12)
    if HOUSEB.ray_cast(q+Vector((0,0,.4)),Vector((0,0,1)),4)[0]: a = max(a,.34)      # indoors: light comes from all around
    return s+2*round(min(1.2,b_)*60),a
LAMP_AT = [(o.location.copy(),o.data["day"]) for o in sc.collection.all_objects if o.type == "LIGHT" and "day" in o.data]
def cards_(d):                                       # corners packed small: position, facing, colour, place on the leaf sheet
    p_,n_,c_,u_ = (E(d[k],np.float32) for k in "pncu"); q_ = E([q if len(q) == 4 else (*q,q[-1]) for q in d["q"]],np.uint32); R_ = float(np.abs(p_).max()); solid_ = u_[:,0] < -.5; uv = np.where(solid_[:,None],0,np.clip(u_,0,1)*.9); uv[:,0] = np.where(u_[:,0] < -2,.95,np.where(solid_,1,uv[:,0]))
    return dict(R=R_,pos=put_((p_/R_*32767).round().astype(np.int16)),nor=put_((n_/np.maximum(np.linalg.norm(n_,axis=1,keepdims=True),1e-6)*127).round().astype(np.int8)),col=put_((np.sqrt(np.clip(c_,0,1))*255).round().astype(np.uint8)),uv=put_((uv*65535).round().astype(np.uint16)),idx=put_(q_[:,[0,1,2,0,2,3]].ravel()))
def thin(d, step, grow):                             # the same tree for far away: fewer, bigger leaves and only the thicker branches
    p_ = E(d["p"],float); out = dict(p=[],n=[],c=[],u=[],q=[]); n_ = 0
    for q in d["q"]:
        q = list(q); pts = p_[q]; bark_ = d["u"][q[0]][0] < -.5
        if bark_:
            if np.linalg.norm(pts[1]-pts[0]) < .035: continue
        else:
            n_ += 1
            if n_%step: continue
            pts = pts.mean(0)+(pts-pts.mean(0))*grow
        k = len(out["p"]); out["p"] += pts.tolist(); out["n"] += [d["n"][i] for i in q]; out["c"] += [d["c"][i] for i in q]; out["u"] += [d["u"][i] for i in q]; out["q"].append(tuple(range(k,k+len(q))))
    return out
if PART != "walk":
    every = [o for os_ in hero.values() for o in os_]; saved = [os.path.join(DST,f"glow{k}.npy") for k in range(3)]; k_ = int(PART[-1]) if HELP else 0
    if HELP: np.save(saved[k_],E([lit(o) for o in every[k_::3]],float)); say("light on plants",len(every[k_::3])); sys.exit(0)
    if all(map(os.path.exists,saved)): glow_ = np.zeros((len(every),2)); [glow_.__setitem__(slice(k,None,3),np.load(f)) for k,f in enumerate(saved)]
    else: glow_ = E([lit(o) for o in every],float)
    glow_ = dict(zip(every,glow_.tolist()))
for me,os_ in ({} if HELP else hero).items():
    nm = me.name.split(".")[0]; inst = [(*o.location,o.rotation_euler.z,o.scale.x,o.scale.z,*glow_[o]) for o in os_]
    if me in WEBP:
        d = WEBP[me]; far = d["lo"] or (thin(d,4,1.75) if nm.startswith("tree ") else None); out = dict(hi=cards_(d),lo=cards_(far) if far else None,far=cards_(d["far"]) if d.get("far") else None,sway=d["sway"],reach=d["reach"],height=d["h"])
        if "tv" in d: q_ = E(d["tf"],np.uint32); out.update(trunk=put_(E(d["tv"],np.float32)),tidx=put_(q_[:,[0,1,2,0,2,3]].ravel()))
    else:
        vs = E([v.co[:] for v in me.vertices],np.float32); b = bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=4 if PHONE else 5,radius=1); kd = BVHTree.FromPolygons(vs.tolist(),[p_.vertices[:] for p_ in me.polygons]); pp = []
        for v in b.verts: hit = kd.ray_cast(v.co*6+Vector((0,0,.1)),-v.co); pp.append(tuple(hit[0]) if hit[0] else tuple(v.co*.7))
        out = dict(pos=put_(E(pp,np.float32)),idx=put_(E([tuple(v.index for v in f.verts) for f in b.faces],np.uint32).ravel()),height=float(vs[:,2].max())); b.free()
    meta["plants"].append(dict(kind=nm,inst=put_(E(inst,np.float32)),**out))
say("plants",sum(len(v) for v in hero.values()))
# ---------------- where you can walk: flood outward from the front path, 10 cm at a time
CELL = .1; WX0,WX1,WY0,WY1 = -21.0,31.0,-17.0,11.0; WET = {"pool","lake","tub","stream"}; tv_,tf,tk = V.tolist(),[],[]
for f in faces:
    kd_ = KIND.get(mats[f[1]],"s")
    if kd_ in ("fall","fire","bulb","gas") or f[5].startswith(("rug","net")) or f[5] in MOVES or mats[f[1]] in (DECAL,DECALG): continue
    for t in tri(f): tf.append([f[0][i] for i in t]); tk.append(kd_)
for x0_,x1_,y0_,y1_,z_ in rooms.BLOCKS: k_b = len(tv_); tv_ += [[a,b,c] for c in (z_-.05,z_+1.1) for a,b in ((x0_,y0_),(x1_,y0_),(x1_,y1_),(x0_,y1_))]; tf += [[k_b+i for i in t] for q in HEX for t in ((q[0],q[1],q[2]),(q[0],q[2],q[3]))]; tk += ["s"]*12
base = len(tv_); tv_ += HV.tolist()
for p_ in hill.data.polygons: q = p_.vertices; tf += [[base+q[0],base+q[1],base+q[2]],[base+q[0],base+q[2],base+q[3]]]; tk += ["s","s"]
trees_ = [(o.location.x,o.location.y,o.location.z,WEBP[o.data]["trunk"]*o.scale.x) for o in plants if o.data in WEBP and WEBP[o.data]["trunk"]]+[(o.location.x,o.location.y,o.location.z,.75*o.scale.x) for o in plants if o.name.startswith("boulder") and o.scale.x > .45]
bvh = BVHTree.FromPolygons(tv_,tf); DN,UP = Vector((0,0,-1)),Vector((0,0,1)); ring_ = [Vector((math.cos(a),math.sin(a),0)) for a in np.linspace(0,2*np.pi,8,endpoint=False)]; memo = {}
def floors(i,j,z):                                   # floor under this spot reachable from height z, or None
    x,y = WX0+(i+.5)*CELL, WY0+(j+.5)*CELL; hit = bvh.ray_cast(Vector((x,y,z+.46)),DN,1.1)
    if hit[0] is None or tk[hit[2]] in WET or hit[1] is None or abs(hit[1].z) < .55: return None
    f_ = hit[0].z
    if any((x-a)**2+(y-b)**2 < (r+.2)**2 and c_-2 < f_ < c_+6 for a,b,c_,r in trees_): return None
    if bvh.ray_cast(Vector((x,y,f_+.3)),UP,1.68)[0] is not None: return None
    for hh in (.55,1.1,1.6):
        o_ = Vector((x,y,f_+hh))
        if any(bvh.ray_cast(o_,d_,.21)[0] is not None for d_ in ring_): return None
    return f_
meta["mirrors"] = []
for f in spec:
    if KIND[mats[f[1]]] != "mirror" or f[3] < .15: continue
    c_,n_ = Vector(V[f[0]].mean(0)),Vector(f[4]); h_ = bvh.ray_cast(c_+n_*.004,n_); d_ = h_[3] if h_[0] else 9
    if d_ > .4: meta["mirrors"].append([*c_,round(n_.x),round(n_.y),round(min(d_,9),2)])
print("MIRRORS",[[round(q,2) for q in m] for m in meta["mirrors"]])
start = (int((4.9-WX0)/CELL),int((-5.0-WY0)/CELL)); z0_ = floors(*start,.12); assert z0_ is not None,"start blocked"; NXW,NYW = int((WX1-WX0)/CELL),int((WY1-WY0)/CELL); seen = {(start[0],start[1],round(z0_*4)):z0_}; todo = [(start[0],start[1],z0_)]; qh = 0
WALK = os.path.join(DST,"walk.npy")
if os.path.exists(WALK) and not HELP: seen = {(int(a),int(b),int(c)):z for a,b,c,z in np.load(WALK)}; todo = []
while qh < len(todo):
    i,j,z = todo[qh]; qh += 1
    for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
        a,b = i+di,j+dj
        if not (0 <= a < NXW and 0 <= b < NYW): continue
        near = [seen.get((a,b,round(z*4)+q)) for q in (-2,-1,0,1,2)]
        if any(v is not None and abs(v-z) < .45 for v in near): continue
        f_ = floors(a,b,z)
        if f_ is None or f_-z > .42 or z-f_ > .6: continue
        k = (a,b,round(f_*4))
        if k not in seen: seen[k] = f_; todo.append((a,b,f_))
if HELP: np.save(WALK,E([(*k,z) for k,z in seen.items()],float)); say("walkable cells",len(seen)); sys.exit(0)
cells = sorted(seen.items()); wk = np.zeros((len(cells),3),np.float32)
for n_,((a,b,_),z) in enumerate(cells): wk[n_] = (a,b,z)
meta["walk"] = dict(cell=CELL,x0=WX0,y0=WY0,nx=NXW,ny=NYW,data=put_(wk)); say("walkable cells",len(cells))
ROOMS = {"Front door":(4.9,-5.0,.12),"Mudroom":(5.4,-1.0,.03),"Workshop":(-3.5,-2.8,.03),"Hobby room":(.2,-7.6,G),"Garage":(5.3,-5.0,G),"Bunk nook":(.2,-5.6,G),"Basement bath":(3.5,-2.1,G),"Stair hall":(3.4,-.2,.03),"Living room":(-6.0,4.0,z2),"Kitchen":(.9,5.9,z2),"Pool terrace":(-12.0,3.2,z2),"Front deck":(1,-1.2,z2),"Kid's room 1":(4.7,3.4,z2),"Kid's room 2":(8.9,3.4,z2),"Kids' lounge":(10.7,7.4,z2),"Family bathroom":(4.75,6.75,z2),"Wine cellar":(3.9,.42,G),"Hidden room":(-1.4,8.9,z3),"Treehouse":(20.35,-2.0,z2),"Net lounge":(11.6,-1.2,z2),"Bedroom":(4.6,.8,z3),"Dressing room":(4.95,3.75,z3),"Study":(-2.2,4.3,z3),"Sauna":(15.3,4.85,z3),"Quiet garden":(-7.4,2.0,z3),"Bathroom":(8.0,3.6,z3),"Hot tub deck":(12.0,4.9,z3)}; meta["rooms"] = {}
for n_,(x,y,z) in ROOMS.items():
    c = [(math.hypot(WX0+(a+.5)*CELL-x,WY0+(b+.5)*CELL-y),a,b,q) for (a,b,_),q in cells if abs(q-z) < .4]; best = min(c) if c else (99,0,0,0); print("ROOM",n_,"reached" if best[0] < .8 else "NOT REACHED",round(best[0],2)); meta["rooms"][n_] = [WX0+(best[1]+.5)*CELL,WY0+(best[2]+.5)*CELL,best[3]] if best[0] < .8 else None
open(os.path.join(DST,"house.bin.gz"),"wb").write(gzip.compress(bytes(blob),6)); json.dump(meta,open(os.path.join(DST,"house.json"),"w")); say("saved",len(blob)//1000000,"MB raw")
