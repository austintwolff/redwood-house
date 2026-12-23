"""Turns the two sculpts into animals the page can move: a light mesh, a skeleton, a painted coat and the hard parts.
blender -b --factory-startup -P beasts.py -- OUTFOLDER [queso|tabby]     (about half a minute each)"""
import bpy, bmesh, sys, os, json, importlib; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from sculpt import *; from mathutils import Vector

def noise(p, f, seed=0):
    """soft lumps between 0 and 1"""
    q = p*f+seed*17.31; i = np.floor(q).astype(np.int64); u = q-i; u = u*u*(3-2*u); r = 0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1):
                h = ((i[:,0]+a)*374761393+(i[:,1]+b)*668265263+(i[:,2]+c)*2147483647+seed*1274126177)&0xffffffff; h = ((h^(h>>13))*1274126177)&0xffffffff; h = (h^(h>>16))/4294967295.
                r = r+h*(u[:,0] if a else 1-u[:,0])*(u[:,1] if b else 1-u[:,1])*(u[:,2] if c else 1-u[:,2])
    return r
def fbm(p, f, seed=0): return .55*noise(p,f,seed)+.29*noise(p,f*2.1,seed+3)+.16*noise(p,f*4.3,seed+7)
def st(a, b, x): t = np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rgb(*c): return np.array(c,float)/255
def mix(a, b, k): k = np.asarray(k)[...,None] if np.ndim(k) else k; return a*(1-k)+b*k
def ball(p, c, r, soft=.5): return 1-st(r*(1-soft),r*(1+soft*.4),np.linalg.norm(p-np.array(c),axis=1))

BONES = [("pelvis","pelvis","loin"),("loin","loin","chest"),("chest","chest","neck1"),("neck1","neck1","neck2"),("neck2","neck2","head"),("head","head","nose"),("jaw","jaw",None),("earL","earL",None),("earR","earR",None),("tag","tag",None)]+[(f"T{i}",f"T{i}",f"T{i+1}") for i in range(6)]+[(f"{a}{s}{i}",f"{a}{s}{i}",f"{a}{s}{i+1}") for a in "FH" for s in "LR" for i in (1,2,3,4)]
ID = {b[0]:i for i,b in enumerate(BONES)}
def joints(J):
    r = {}
    for k,v in J.items():
        v = np.array(v,float)
        if k[0] in "FH" and k[1:].isdigit(): r[k[0]+"L"+k[1:]] = v; r[k[0]+"R"+k[1:]] = v*[1,-1,1]
        elif k == "tag": r[k] = v
        elif k == "ear": r["earL"] = v; r["earR"] = v*[1,-1,1]
        else: r[k] = v
    r.setdefault("tag",r["neck2"]); return r

def build(name, out):
    M = importlib.import_module(name); J = joints(M.J); H = M.HEAD; dog = name == "queso"; k = 1 if dog else .42          # k: how big the animal is next to the dog
    p,q,d,lo = skin(M.body(M.FINE)); h = M.FINE
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    me = bpy.data.meshes.new(name); me.from_pydata(p.tolist(),[],q.tolist()); o = bpy.data.objects.new(name,me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    # fewer points where the shape is plain, more on the face and paws
    r = np.linalg.norm(p-(H+np.array([.05*k,0,-.02*k])),axis=1); face = 1-st(.085*k,.15*k,r); feet = 1-st(.05*k,.09*k,p[:,2]); want = np.clip(face+feet*.45,0,1); g = o.vertex_groups.new(name="keep")
    for w in range(11): ix = np.nonzero(np.round(want*10) == w)[0]; g.add(ix.tolist(),float(1-w/10*.93),"REPLACE") if len(ix) else None
    m = o.modifiers.new("d","DECIMATE"); m.ratio = M.COUNT[0]*2/(len(q)*2); m.vertex_group = "keep"; m.vertex_group_factor = 3.; m.use_collapse_triangulate = True; m.use_symmetry = False; bpy.ops.object.modifier_apply(modifier="d"); o.vertex_groups.clear(); nb = len(me.vertices)
    # ---- every bit of skin follows its nearest bone, then the borders are blurred along the surface so joints bend softly
    P = np.array([v.co for v in me.vertices]); nb = len(P); TW = M.FLESH(J); lab = np.full(nb,-1); best = np.full(nb,1e9)
    for n,(a,b,r) in TW.items():
        a,b = np.array(a,float),np.array(b,float); side = 1 if n[1:2] == "L" else -1 if n[1:2] == "R" and n[0] in "FH" else 0; t = np.clip(((P-a)@(b-a))/max(1e-9,(b-a)@(b-a)),0,1); e = np.linalg.norm(P-a-t[:,None]*(b-a),axis=1)/r
        if side: e = np.where(P[:,1]*side < 0,9e8,e)
        z = e < best; best[z] = e[z]; lab[z] = ID[n]
    W0 = np.zeros((nb,len(BONES))); W0[np.arange(nb),lab] = 1; ed = np.array([[*e.vertices] for e in me.edges]); deg = np.bincount(ed.ravel(),minlength=nb)[:,None]; keep = {}
    A = W0.copy()
    for it in range(1,71):
        B = np.zeros_like(A); np.add.at(B,ed[:,0],A[ed[:,1]]); np.add.at(B,ed[:,1],A[ed[:,0]]); A = A*.45+B/np.maximum(deg,1)*.55
        if it in (9,70): keep[it] = A.copy()
    tr = keep[70][:,:5].sum(1); tr = st(.25,.85,tr)[:,None]; W = keep[9]*(1-tr)+keep[70]*tr; W /= W.sum(1,keepdims=True)
    # the skull is stiff; the lower jaw turns on its own
    q_ = P-H; a = st(-.100*k,-.020*k,q_[:,0]*.86+(q_[:,2])*.50+.012*k); hd = np.zeros(len(BONES)); hd[ID["head"]] = 1; near = np.linalg.norm(q_,axis=1) < .24*k; a = np.where(near,a,0); a[(W[:,ID["head"]]<.02)&(P[:,2]<J["neck2"][2])] = 0; W = W*(1-a[:,None])+hd*a[:,None]; jw = M.jaw(q_); jw = np.where(near,jw,0); W *= (1-jw)[:,None]; W[:,ID["jaw"]] += jw
    # ---- ears, both sides of a thin leaf
    E = M.ear_patch(); n,mm = E.shape[:2]; du = np.gradient(E,axis=0); dv = np.gradient(E,axis=1); en = np.cross(dv,du); en /= np.linalg.norm(en,axis=2,keepdims=True)+1e-9; outd = np.array([0,.3,1.]) if dog else np.array([-.8,-.2,.2]); en *= np.sign((en@outd).mean()); th = (.0048 if dog else .0016)*(1-.45*np.linspace(0,1,n))[:,None,None]
    edge = np.minimum(np.minimum(np.linspace(0,1,mm),np.linspace(1,0,mm))[None,:]*6,1)*np.minimum(np.linspace(1,0,n)[:,None]*8,1); th = th*np.sqrt(np.clip(edge,0,1))[...,None]; A,B = E+en*th*.5,E-en*th*.5; ev = np.concatenate([A.reshape(-1,3),B.reshape(-1,3)]); N = n*mm; ef = []
    s0 = 1 if np.cross(A[0,1]-A[0,0],A[1,0]-A[0,0])@en[0,0] > 0 else -1
    for i in range(n-1):
        for j in range(mm-1): a_ = [i*mm+j,i*mm+j+1,(i+1)*mm+j+1,(i+1)*mm+j][::s0]; ef += [(a_[0],a_[1],a_[2]),(a_[0],a_[2],a_[3])]; b_ = [x+N for x in a_][::-1]; ef += [(b_[0],b_[1],b_[2]),(b_[0],b_[2],b_[3])]
    ef = np.array(ef); en2 = np.concatenate([en.reshape(-1,3),-en.reshape(-1,3)]); et = np.tile(np.repeat(np.linspace(0,1,n),mm),2); inside = np.r_[np.zeros(N),np.ones(N)]
    T = np.array([[*t.vertices] for t in me.polygons]); SN = slope(d,lo,h,P,h*1.5); off = nb; allP,allT,allN,allW = [P],[T],[SN],[W]; earT = [np.zeros(nb)-1]; earI = [np.zeros(nb)]
    for sg,b in ((1,"earL"),(-1,"earR")):
        wv = np.zeros((2*N,len(BONES))); t = st(0,.35,et); wv[:,ID[b]] = t; wv[:,ID["head"]] = 1-t; allP.append(ev*[1,sg,1]); allN.append(en2*[1,sg,1]); allT.append((ef if sg > 0 else ef[:,::-1])+off); allW.append(wv); earT.append(et); earI.append(inside); off += 2*N
    P,T,N_,W,earT,earI = np.concatenate(allP),np.concatenate(allT),np.concatenate(allN),np.concatenate(allW),np.concatenate(earT),np.concatenate(earI)
    # ---- a flat map for the coat picture
    for x in list(bpy.data.objects): bpy.data.objects.remove(x)
    # eye sockets and the inside of the mouth get their own patches, or they'd fold over the face
    cn = P[T].mean(1); qa = cn*1.; qa[:,1] = np.abs(qa[:,1]); hide = (np.linalg.norm(qa-M.EYE[0],axis=1) < M.EYE[1]*1.12)|(M.mouth(cn) < .0002*(1 if dog else .4)); hide &= T.max(1) < nb; used = np.unique(T[hide]); mp = np.full(len(P),-1); mp[used] = len(P)+np.arange(len(used)); T[hide] = mp[T[hide]]; P,N_,W,earT,earI = (np.concatenate([x_,x_[used]]) for x_ in (P,N_,W,earT,earI))
    big = P+(P-H)*np.clip(W[:,ID["head"]]+W[:,ID["jaw"]],0,1)[:,None]*.75       # the face gets a bigger share of the picture
    me = bpy.data.meshes.new("u"); me.from_pydata(big.tolist(),[],T.tolist()); o = bpy.data.objects.new("u",me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=1.25,island_margin=.004,area_weight=.2); bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops)*2); me.uv_layers.active.data.foreach_get("uv",uv); uv = uv.reshape(-1,3,2); T = np.array([[*t.vertices] for t in me.polygons])
    key = {}; vi = np.empty(T.shape,int); src = []
    for t in range(len(T)):
        for c in range(3):
            kx = (T[t,c],round(uv[t,c,0]*8192),round(uv[t,c,1]*8192)); j = key.get(kx)
            if j is None: j = key[kx] = len(src); src.append((T[t,c],uv[t,c,0],uv[t,c,1]))
            vi[t,c] = j
    src = np.array(src); sv = src[:,0].astype(int); UV = src[:,1:]; P,N_,W,earT,earI = P[sv],N_[sv],W[sv],earT[sv],earI[sv]
    # ---- which way the hair lies and how long it is
    dirs = np.zeros((len(BONES),3))
    for i,(n,a,b) in enumerate(BONES):
        e = (J[b]-J[a]) if b else np.array([1,0,0.]); e = e/np.linalg.norm(e); dirs[i] = e if n[0] in "T" or n[1:2] in "LR" and n[0] in "FH" else -e
    dirs[ID["earL"]] = E[-1,mm//2]-E[0,mm//2]; dirs[ID["earR"]] = dirs[ID["earL"]]*[1,-1,1]; dirs[ID["jaw"]] = [-1,0,-.25]; dirs[ID["tag"]] = 0; fl = W@dirs; fl[:,2] -= .35*(W[:,:5].sum(1)); fl[:,1] += np.sign(P[:,1])*W[:,5]*.35; fl -= N_*(fl*N_).sum(1,keepdims=True); fl /= np.linalg.norm(fl,axis=1,keepdims=True)+1e-9; ln = np.clip(M.length(P,N_,W,ID,earT,earI),0,.06)
    # ---- paint: every spot of the picture knows where on the animal it lies
    S = 1536; way = np.zeros((S,S,3)); lon = np.zeros((S,S)); pos = np.zeros((S,S,3)); nor = np.zeros((S,S,3)); ear = np.zeros((S,S,2)); hit = np.zeros((S,S),bool)
    for t in vi:
        a_ = UV[t]*S-.5; x0,y0 = np.floor(a_.min(0)-1).astype(int); x1,y1 = np.ceil(a_.max(0)+1).astype(int); x0,y0 = max(0,x0),max(0,y0); x1,y1 = min(S-1,x1),min(S-1,y1); X,Y = np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); D = (a_[1,0]-a_[0,0])*(a_[2,1]-a_[0,1])-(a_[2,0]-a_[0,0])*(a_[1,1]-a_[0,1])
        if abs(D) < 1e-9: continue
        u = ((X-a_[0,0])*(a_[2,1]-a_[0,1])-(a_[2,0]-a_[0,0])*(Y-a_[0,1]))/D; v = ((a_[1,0]-a_[0,0])*(Y-a_[0,1])-(X-a_[0,0])*(a_[1,1]-a_[0,1]))/D; w = 1-u-v; e = -.02; s_ = (u>=e)&(v>=e)&(w>=e)
        if not s_.any(): continue
        b = np.stack([w[s_],u[s_],v[s_]],1); yy,xx = Y[s_],X[s_]; pos[yy,xx] = b@P[t]; nor[yy,xx] = b@N_[t]; ear[yy,xx,0] = b@earT[t]; ear[yy,xx,1] = b@earI[t]; way[yy,xx] = b@fl[t]; lon[yy,xx] = b@ln[t]; hit[yy,xx] = True
    for _ in range(7):                                             # bleed past the edges so no gaps show
        for ax,sh in ((0,1),(0,-1),(1,1),(1,-1)): z = np.roll(hit,sh,ax)&~hit; [a_.__setitem__(z,np.roll(a_,sh,ax)[z]) for a_ in (pos,nor,ear,way,lon)]; hit |= z
    pp,nn,ee = pos[hit],nor[hit],ear[hit]; nn = nn/(np.linalg.norm(nn,axis=1,keepdims=True)+1e-9); col,fur = M.coat(pp,nn,ee[:,0],ee[:,1]); ww_ = way[hit]; ww_ /= np.linalg.norm(ww_,axis=1,keepdims=True)+1e-9; ll = lon[hit]; k_ = 1 if dog else .72
    def comb(f, reach, seed): v = sum(noise(pp+ww_*reach*q,f,seed) for q in np.linspace(-1,1,9)); v = (v-v.mean())/v.std(); return np.clip(v,-2.2,2.2)          # noise smeared along the hair: strands and locks
    lng = st(.006*k_,.015*k_,ll); hair = lng*(.62*comb(330/k_,.016*k_,61)+.62*comb(135/k_,.024*k_,62))+(1-lng)*(.75*comb(900/k_,.0045*k_,63)+.35*comb(420/k_,.008*k_,64)); on_ = st(.05,.35,fur); col = col*(1+(.085 if dog else .10)*hair*on_)[:,None]*(1+np.array([.0,.004,.010])*(hair*on_)[:,None]); fur = fur*(1+.17*hair*on_)*(.86 if dog else .88)
    im = np.zeros((S,S,4),np.float32); im[...,:3] = .4; im[...,3] = 1; im[hit,:3] = np.clip(col,0,1); fi = np.zeros((S,S,4),np.float32); fi[...,3] = 1; fi[hit,:3] = np.clip(fur,0,1)[:,None]
    for nme,a_,qual in ((name,im,90),(name+"-fur",fi,88)): i = bpy.data.images.new(nme,S,S); i.colorspace_settings.name = "sRGB"; i.pixels.foreach_set(a_.ravel()); i.file_format = "JPEG"; i.filepath_raw = os.path.join(out,nme+".jpg"); i.save(quality=qual)
    top = np.argsort(-W,axis=1)[:,:4]; ww = np.take_along_axis(W,top,1); ww /= ww.sum(1,keepdims=True); wi = np.round(ww*255).astype(int); wi[:,0] += 255-wi.sum(1)
    # ---- hard parts
    hv,hn,hc,hb,hu,hk,hi = [],[],[],[],[],[],[]
    def add(v, f, c, bone, kind=0, n=None, uv=None):
        v = np.array(v,float); f = np.array(f); b0 = sum(len(x) for x in hv)
        if n is None:
            n = np.zeros_like(v); fn = np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); [np.add.at(n,f[:,i],fn) for i in range(3)]; n /= np.linalg.norm(n,axis=1,keepdims=True)+1e-12
        hv.append(v); hn.append(n); c = np.array(c,float); hc.append(np.broadcast_to(c,(len(v),3)).copy()); bi = ID[bone] if isinstance(bone,str) else bone; hb.append(np.full(len(v),bi)); hu.append(np.zeros((len(v),2)) if uv is None else np.array(uv,float)); hk.append(np.full(len(v),kind)); hi.append(f+b0)
    M.parts(add,J,dict(d=d,lo=lo,h=h,P=P,W=W,ID=ID,ln=ln))
    hv,hn,hc,hb,hu,hk,hi = (np.concatenate(x) for x in (hv,hn,hc,hb,hu,hk,hi))
    # ---- write it all in one small file
    blob = b""; meta = dict(name=name,bones=[b[0] for b in BONES],J={a:[round(float(x),5) for x in b] for a,b in J.items()},eye=[*map(float,M.EYE[0]),M.EYE[1],*M.EYE[2]],whiskers=M.whiskers().round(4).tolist(),tris=int(len(vi)))
    def put(n, a):
        nonlocal blob; blob += b"\0"*(-len(blob)%4); meta[n] = [len(blob),int(a.size)]; blob += a.tobytes()
    n8 = lambda a: np.round(np.clip(a,-1,1)*127).astype(np.int8); u8 = lambda a: np.round(np.clip(a,0,1)*255).astype(np.uint8); pad = lambda a: np.concatenate([a,np.zeros((len(a),1),a.dtype)],1)
    put("pos",P.astype(np.float32)); put("nor",pad(n8(N_))); put("flow",np.concatenate([n8(fl),n8(ln[:,None]/.06)],1)); put("uv",np.round(np.clip(UV,0,1)*65535).astype(np.uint16)); put("bi",top.astype(np.uint8)); put("bw",wi.astype(np.uint8)); put("idx",vi.astype(np.uint16)); put("hpos",hv.astype(np.float32)); put("hnor",pad(n8(hn))); put("hcol",np.concatenate([u8(hc),hk[:,None].astype(np.uint8)],1)); put("hbi",hb.astype(np.uint8)); put("huv",hu.astype(np.float32)); put("hidx",hi.astype(np.uint16)); assert len(P) < 65536 and len(hv) < 65536
    open(os.path.join(out,name+".bin"),"wb").write(blob); json.dump(meta,open(os.path.join(out,name+".json"),"w"),separators=(",",":")); print("OK",name,len(P),"points",len(vi),"triangles; hard",len(hv),"; file",len(blob)//1000,"KB")

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--")+1:]; os.makedirs(a[0],exist_ok=True)
    for n in a[1:] or ["queso","tabby"]: build(n,a[0])
