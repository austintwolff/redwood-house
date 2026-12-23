"""The valley outside the windows: real terrain, a couple of hundred thousand trees, haze and clouds, rendered once as a 360 picture.
Run: blender -b --factory-startup --python-exit-code 1 -P valley.py -- OUTFILE [test]      (test = quick ordinary picture instead of the 360)"""
import bpy, sys, os, math, random, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
args = sys.argv[sys.argv.index("--")+1:]; OUT = os.path.abspath(args[0]); TEST = "test" in args; DUSK = "dusk" in args
random.seed(11); rs = np.random.default_rng(11); EYE = np.array((0,-2,5.5))

# ---------------- smooth random fields (numpy, so whole landscapes take seconds)
GRID = rs.random((512,512))
def vn(x, y):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x-xi, y-yi; u, v = u*u*u*(u*(u*6-15)+10), v*v*v*(v*(v*6-15)+10); g = lambda i,j: GRID[(xi+i)%512,(yi+j)%512]
    return (g(0,0)*(1-u)+g(1,0)*u)*(1-v)+(g(0,1)*(1-u)+g(1,1)*u)*v
def fbm(x, y, o=5): return sum(vn(x*2.03**i+17.3*i, y*2.03**i+5.1*i)*.5**(i+1) for i in range(o))/(1-.5**o)*2-1
def ridged(x, y, o=5): return sum(np.maximum(0,1-np.sqrt((2*vn(x*2.07**i+31.7*i, y*2.07**i+9.2*i)-1)**2+.03))**1.5*.42**(i+1) for i in range(o))/.72
RIDGES = [(900,10,300,1),(1700,62,420,2),(2900,120,680,3),(4700,205,1000,4),(11800,420,2400,6)]       # distance, crest height, half width
def height(x, y):
    f = -y; near = np.where(f > 0, -.5*f, np.minimum(.62*-f, 150+.10*-f)); near = np.maximum(near, -165+.02*np.abs(x)) + 22*fbm(x/210+3, y/210, 4)*np.clip((np.hypot(x,y)-60)/200,0,1)
    h = np.where(f < 420, near, -165+14*fbm(x/260, y/260, 3))
    for d_, top_, w, s in RIDGES:
        cen = d_+w*.75*fbm(x/(w*4.2)+s*7.7, x*0+s, 3); crest = top_*(1+.62*fbm(x/(w*2.6)+s*3.1, x*0+s*2.7, 4))+165
        t = np.abs(f-cen)/w; prof = np.clip(1-t, 0, 1)**.92; spur = ridged(x/(w*.85)+s, y/(w*1.25), 5)
        h = np.maximum(h, -165+crest*prof*(.66+.50*spur))
    # Mount Tamalpais on the skyline: a long shoulder, a saddle, and the pointed east peak, a little right of centre
    u = (x+1700)/1000; crest = 690*np.exp(-np.abs((u-.35)/(.95+.25*np.sign(.35-u)))**1.55)+250*np.exp(-((u+1.35)/.85)**2)+300*np.exp(-((u+2.9)/1.25)**2)+215*np.exp(-((u+5.2)/2.0)**2)+170*np.exp(-((u-2.7)/1.5)**2)+110*np.exp(-((u-5.4)/2.2)**2)
    t = np.abs(f-7300-180*fbm(x/900+4, x*0+9, 3))/(1700+1.3*crest); h = np.maximum(h, -165+(crest*1.12+165)*np.clip(1-t,0,1)**1.05*(.84+.22*ridged(x/760+2, y/1500, 5)))
    return h
def meadow(x, y): return fbm(x/330+2.2, y/210+7.6, 4)+.42*fbm(x/70, y/55, 4)-.05+.46*np.clip((-y-700)/900,0,1)*np.clip((height(x,y)+90)/110,0,1)-.30*np.clip((-y-5600)/900,0,1)      # open golden hillsides above the fog, dark forest in the gullies

# ---------------- haze, valley fog: every material passes through it
def hazed(t, shader):
    cd = t.n("CameraData"); dist = cd.outputs["View Distance"]; g = t.n("NewGeometry"); sp = t.n("SeparateXYZ"); t.l(g.outputs["Position"], sp.inputs[0])
    f = t.math("SUBTRACT", 1, t.math("EXPONENT", t.math("MULTIPLY", dist, -1/4300)))
    mp = t.n("Mapping"); mp.inputs["Scale"].default_value = (.0021,.0032,.004); t.l(g.outputs["Position"], mp.inputs[0]); nz = t.noise(mp.outputs[0], 1, 5, .3)
    lift = t.math("ADD", sp.outputs[2], t.math("MULTIPLY", t.math("SUBTRACT", nz, .5), -190))                  # fog lies in the valley bottoms with a ragged top
    fog = t.n("MapRange", interpolation_type="SMOOTHSTEP"); t.l(lift, fog.inputs[0]); [setattr(fog.inputs[i],"default_value",v) for i,v in ((1,-30),(2,-150),(3,0),(4,.93))]
    far = t.n("MapRange", interpolation_type="SMOOTHSTEP"); t.l(dist, far.inputs[0]); [setattr(far.inputs[i],"default_value",v) for i,v in ((1,380),(2,1100),(3,0),(4,1))]
    fg = t.math("MULTIPLY", fog.outputs[0], far.outputs[0])
    vt = t.n("VectorMath", operation="DOT_PRODUCT"); t.l(g.outputs["Incoming"], vt.inputs[0]); vt.inputs[1].default_value = (.697,.717,0); warm = t.math("POWER", t.math("MAXIMUM", vt.outputs["Value"], 0), 3)     # brighter, warmer toward the sun
    hz = t.mix((.215,.32,.47), (.52,.50,.46), warm); fc = t.mix((.55,.60,.66), (.86,.80,.72), warm)
    e1 = t.n("Emission"); t.l(hz, e1.inputs[0]); e2 = t.n("Emission"); t.l(fc, e2.inputs[0]); m1 = t.n("MixShader"); t.l(f, m1.inputs[0]); t.l(shader, m1.inputs[1]); t.l(e1.outputs[0], m1.inputs[2])
    m2 = t.n("MixShader"); t.l(fg, m2.inputs[0]); t.l(m1.outputs[0], m2.inputs[1]); t.l(e2.outputs[0], m2.inputs[2]); t.l(m2.outputs[0], t.t.nodes["Material Output"].inputs[0])
t = NT("terrain"); at = t.n("Attribute"); at.attribute_name = "meadow"; a = t.noise(t.pos(.02,.02,.02), 1, 7); b_ = t.noise(t.pos(.3,.3,.3), 1, 5)
gold = t.ramp(t.math("ADD",t.math("MULTIPLY",a,.6),t.math("MULTIPLY",b_,.4)), [(.35,(.21,.145,.045)),(.5,(.36,.245,.075)),(.65,(.27,.215,.065))]); dark = t.ramp(b_, [(.3,(.020,.034,.012)),(.7,(.05,.066,.022))])
t.set(Base_Color=t.mix(dark, gold, at.outputs["Fac"]), Roughness=1, Specular_IOR_Level=0); hazed(t, t.b.outputs[0]); LAND = t.m
TREEM = []
for a_,b2 in (((.024,.046,.016),(.064,.098,.034)),((.034,.058,.018),(.090,.120,.038)),((.058,.078,.026),(.135,.150,.055))):
    t = NT("far foliage"); oi = t.n("ObjectInfo"); g = t.n("NewGeometry"); r = t.math("ADD", t.math("MULTIPLY", oi.outputs["Random"], .7), t.math("MULTIPLY", g.outputs["Random Per Island"], .3)); col = t.ramp(r, [(0,a_),(1,b2)])
    t.set(Base_Color=col, Roughness=.9, Specular_IOR_Level=.1); tr = t.n("BsdfTranslucent"); t.l(col, tr.inputs[0]); mx = t.n("MixShader"); mx.inputs[0].default_value = .3; t.l(t.b.outputs[0], mx.inputs[1]); t.l(tr.outputs[0], mx.inputs[2]); hazed(t, mx.outputs[0]); TREEM.append(t.m)

# ---------------- terrain on a fan-shaped grid: fine near the house, coarse far away
NA, NR = 2200, 620; an = np.linspace(0, 2*np.pi, NA, endpoint=False); ra = 40*(15500/40)**np.linspace(0,1,NR); A, R = np.meshgrid(an, ra); X, Y = R*np.cos(A), R*np.sin(A); Z = height(X, Y); assert np.isfinite(Z).all(); M = np.clip((meadow(X,Y)-.20)/.05, 0, 1)*(R > 330)
i, j = np.meshgrid(np.arange(NA), np.arange(NR-1)); i2 = (i+1)%NA; F = np.stack([j*NA+i, j*NA+i2, (j+1)*NA+i2, (j+1)*NA+i], -1).reshape(-1,4)[:, ::-1]
me = bpy.data.meshes.new("valley"); me.vertices.add(NA*NR); me.vertices.foreach_set("co", np.stack([X,Y,Z],-1).astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0,F.size,4,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(F),bool))
at = me.attributes.new("meadow",'FLOAT','POINT'); at.data.foreach_set("value", M.astype(np.float32).ravel()); me.materials.append(LAND); o = bpy.data.objects.new("valley", me); sc.collection.objects.link(o)

# ---------------- shady forest filling the gap under the nearest hill edge, so no sky shows below the ground
t = NT("deep shade"); q_ = t.noise(t.pos(.35,.35,.10), 1, 7); e_ = t.n("Emission"); t.l(t.ramp(q_, [(.36,(.006,.008,.005)),(.55,(.020,.026,.012)),(.72,(.050,.052,.022))]), e_.inputs[0]); t.l(e_.outputs[0], t.t.nodes["Material Output"].inputs[0]); SHADEM = t.m
cz = height(76*np.cos(an), 76*np.sin(an)); cv_ = [(76*math.cos(a), 76*math.sin(a), z) for a,z in zip(an,cz)]+[(76*math.cos(a), 76*math.sin(a), -400) for a in an]; mesh("shade", cv_, [(i,(i+1)%NA,NA+(i+1)%NA,NA+i) for i in range(NA)], SHADEM)
# ---------------- trees
def conifer(seed, slim, mat, n=26, dense=1):                       # ragged layered cone, height 1
    r_ = random.Random(seed); v,f = [],[]
    for k in range(n):
        q = k/(n-1); z = .10+.88*q; L = slim*((1-q)**.62*.86+.04)*r_.uniform(.45,1.25)*(1+.35*math.sin(q*17+seed*2.1)*math.sin(q*7+seed))
        m = int((9 if q < .6 else 6)*dense); off = r_.uniform(0,6.28)
        for s in range(m):
            a = off+s*2*math.pi/m+r_.uniform(-.25,.25); l = L*r_.uniform(.35,1.35); w = l*.42/dense; c,s_ = math.cos(a),math.sin(a); b = len(v); z0 = z+r_.uniform(-.012,.012)
            v += [(0,0,z0+.030),(c*l*.62-s_*w,s_*l*.62+c*w,z0-.005),(c*l,s_*l,z0-.030-l*.12),(c*l*.62+s_*w,s_*l*.62-c*w,z0-.005)]; f.append((b,b+1,b+2,b+3))
    b = len(v); v += [(.012*math.cos(q*1.57),.012*math.sin(q*1.57),0) for q in range(4)]+[(0,0,1)]; f += [(b+q,b+(q+1)%4,b+4) for q in range(4)]
    return proto(f"conifer{seed}", v, f, [mat])
def broad(seed, mat, n=260, z=1):                                # rounded oak / tanoak crown, height 1
    r_ = random.Random(seed); v,f = [],[]
    for k in range(n):
        d = Vector((r_.gauss(0,1),r_.gauss(0,1),r_.gauss(0,1))).normalized(); c = Vector((d.x*.52,d.y*.52,.55+d.z*.42))*r_.uniform(.62 if n>300 else .86,1.05)*(1+.16*math.sin(d.x*5+seed)*math.sin(d.y*6+d.z*4)); a = d.orthogonal().normalized(); b_ = d.cross(a); q = r_.uniform(0,6.28); s = r_.uniform(.07,.13)*z; a,b_ = (a*math.cos(q)+b_*math.sin(q))*s,(b_*math.cos(q)-a*math.sin(q))*s; k0 = len(v)
        v += [tuple(c-a),tuple(c+b_+d*.02),tuple(c+a),tuple(c-b_+d*.02)]; f.append((k0,k0+1,k0+2,k0+3))
    return proto(f"crown{seed}", v, f, [mat])
kinds = [conifer(1,.13,TREEM[0]),conifer(2,.15,TREEM[0]),conifer(3,.12,TREEM[1]),conifer(4,.16,TREEM[1]),conifer(5,.14,TREEM[0]),broad(6,TREEM[2]),broad(7,TREEM[1])]+[conifer(11,.125,TREEM[0],90,3.0),conifer(12,.15,TREEM[0],84,3.2),conifer(13,.11,TREEM[1],96,2.8),conifer(14,.16,TREEM[1],86,3.2),conifer(15,.135,TREEM[0],92,3.0),broad(16,TREEM[2],5200,.24),broad(17,TREEM[1],5200,.24)]
col_ = bpy.data.collections.new("treekinds"); [col_.objects.link(bpy.data.objects.new(f"k{i:02d}",m)) for i,m in enumerate(kinds)]
binmax = np.maximum.accumulate((Z-EYE[2])/np.hypot(X-EYE[0],Y-EYE[1]), axis=0)                # highest slope seen so far in each direction
P,Sc,Rt,Id = [],[],[],[]
for r0,r1,gap,hh in ((62,420,7.0,(20,38)),(420,1700,8.5,(20,38)),(1700,3800,13,(22,42)),(3800,7800,24,(30,52)),(7800,14500,48,(45,75))):
    n = int(math.pi*(r1**2-r0**2)/gap**2); r = np.sqrt(rs.uniform(r0**2,r1**2,n)); a = rs.uniform(0,2*np.pi,n); x,y = r*np.cos(a),r*np.sin(a); z = height(x,y); mm = meadow(x,y)
    keep = (mm < .19) | (rs.random(n) < .10*np.clip(1.6-(mm-.19)*4,.15,1.6)) | (r < 330); H = rs.uniform(*hh,n)*(.75+.5*vn(x/90,y/90)); kind = np.where((rs.random(n) < np.where((r < 420)&(y < 0),.62,.20))|(mm > .10), rs.integers(5,7,n), rs.integers(0,5,n)); H = np.where(kind > 4, H*.48, H)
    ia = (a/(2*np.pi)*NA).astype(int)%NA; ir = np.clip((np.log(r/40)/np.log(15500/40)*(NR-1)).astype(int)-1,0,NR-1); keep &= (z+H-EYE[2])/r > binmax[ir,ia]-.004
    if r0 < 100: keep &= ~((y < -20)&(np.abs(x) < 30+(-y)*.55)&(z+H > -9)) & ~((y < -20)&(np.abs(x) < 30+(-y)*.9)&(rs.random(n) < .38))                       # keep the outlook from the house open
    P.append(np.stack([x,y,z-.5],-1)[keep]); Sc.append(H[keep]); Rt.append(rs.uniform(0,6.28,n)[keep]); Id.append((kind+7*(r < 420))[keep])
P,Sc,Rt,Id = map(np.concatenate,(P,Sc,Rt,Id)); print("TREES",len(P),flush=True)
pm = bpy.data.meshes.new("points"); pm.vertices.add(len(P)); pm.vertices.foreach_set("co",P.astype(np.float32).ravel())
for nm,ty,dt in (("s",'FLOAT',Sc.astype(np.float32)),("r",'FLOAT',Rt.astype(np.float32)),("k",'INT',Id.astype(np.int32))): pm.attributes.new(nm,ty,'POINT').data.foreach_set("value",dt)
po = bpy.data.objects.new("forest",pm); sc.collection.objects.link(po); ng = bpy.data.node_groups.new("scatter",'GeometryNodeTree'); ng.interface.new_socket("G",in_out='INPUT',socket_type='NodeSocketGeometry'); ng.interface.new_socket("G",in_out='OUTPUT',socket_type='NodeSocketGeometry')
N = ng.nodes.new; L = ng.links.new; gi,go,ins,ci = N("NodeGroupInput"),N("NodeGroupOutput"),N("GeometryNodeInstanceOnPoints"),N("GeometryNodeCollectionInfo"); ci.inputs[0].default_value = col_; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
def attr(nm,ty): q = N("GeometryNodeInputNamedAttribute"); q.data_type = ty; q.inputs[0].default_value = nm; return q.outputs[0]
cx = N("ShaderNodeCombineXYZ"); L(attr("r",'FLOAT'),cx.inputs[2]); e2r = N("FunctionNodeEulerToRotation"); L(cx.outputs[0],e2r.inputs[0])
L(gi.outputs[0],ins.inputs["Points"]); L(ci.outputs[0],ins.inputs["Instance"]); ins.inputs["Pick Instance"].default_value = True; L(attr("k",'INT'),ins.inputs["Instance Index"]); L(e2r.outputs[0],ins.inputs["Rotation"]); L(attr("s",'FLOAT'),ins.inputs["Scale"]); L(ins.outputs[0],go.inputs[0]); po.modifiers.new("scatter",'NODES').node_group = ng

# ---------------- sky with thin high cloud and a few soft puffs
w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type=='BACKGROUND'); new = lambda k,**a: (lambda n:[setattr(n,q,v) for q,v in a.items()] and n or n)(nt.nodes.new("ShaderNode"+k)); lk = nt.links.new
sky = new("TexSky"); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; sky.aerosol_density = .7; sky.sun_elevation = math.radians(34); sky.sun_rotation = math.radians(224)
def mth(op,a,b=0):
    n = new("Math",operation=op); [lk(v,n.inputs[i]) if hasattr(v,"links") else setattr(n.inputs[i],"default_value",v) for i,v in enumerate((a,b))]; return n.outputs[0]
tc = new("TexCoord"); sp = new("SeparateXYZ"); lk(tc.outputs["Generated"],sp.inputs[0]); up = mth("MAXIMUM",sp.outputs[2],0); den = mth("ADD",up,.10); cv = new("CombineXYZ"); lk(mth("DIVIDE",sp.outputs[0],den),cv.inputs[0]); lk(mth("DIVIDE",sp.outputs[1],den),cv.inputs[1])
def nz(scale,detail,dist,rough,stretch=(1,1,1),rot=0):
    mp = new("Mapping"); mp.inputs["Scale"].default_value = stretch; mp.inputs["Rotation"].default_value = (0,0,rot); lk(cv.outputs[0],mp.inputs[0]); x = new("TexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail; x.inputs["Distortion"].default_value = dist; x.inputs["Roughness"].default_value = rough; lk(mp.outputs[0],x.inputs["Vector"]); return x.outputs[0]
def rng(v,a,b,c=0,d_=1): n = new("MapRange",interpolation_type="SMOOTHSTEP"); lk(v,n.inputs[0]); [setattr(n.inputs[i+1],"default_value",q) for i,q in enumerate((a,b,c,d_))]; return n.outputs[0]
cirrus = mth("MULTIPLY", rng(nz(.55,11,.9,.60,(.55,1.7,1),.5),.43,.70), .80); puffs = mth("MULTIPLY", rng(nz(.85,12,.25,.56),.50,.64), .95); cover = mth("MULTIPLY", mth("MAXIMUM",cirrus,puffs), rng(up,.015,.12))
shade = rng(nz(.85,12,.25,.56),.56,.80,1.0,.74); cc = new("CombineColor"); [lk(mth("MULTIPLY",shade,q),cc.inputs[i]) for i,q in enumerate((5.6,5.7,5.9))]
mx = new("Mix",data_type="RGBA"); lk(cover,mx.inputs[0]); lk(sky.outputs[0],mx.inputs[6]); lk(cc.outputs[0],mx.inputs[7]); lk(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value = .27
sun = bpy.data.lights.new("sun",'SUN'); sun.energy = 4.6; sun.angle = .012; sun.color = (1,.87,.70); so = bpy.data.objects.new("sun",sun); sc.collection.objects.link(so); so.rotation_euler = (-Vector((-.68,-.70,.66))).to_track_quat('-Z','Y').to_euler()

if DUSK:                                             # same place just after sunset
    sun.energy = .22; sun.color = (1,.5,.3); so.rotation_euler = (-Vector((-.9,-.6,.12))).to_track_quat('-Z','Y').to_euler(); sky.sun_elevation = math.radians(-.5); bg.inputs[1].default_value = 1.6
    for i,q in enumerate((.60,.40,.38)): cc.inputs[i].links[0].from_node.inputs[1].default_value = q*.55
    for m in [LAND,SHADEM]+TREEM:
        for n in m.node_tree.nodes:
            if n.type == 'EMISSION': n.inputs[1].default_value = .16
# ---------------- camera
c = bpy.data.cameras.new("eye"); c.clip_start = 70; c.clip_end = 30000; co = bpy.data.objects.new("eye",c); sc.collection.objects.link(co); sc.camera = co; co.location = EYE
if TEST: c.lens = 17; co.rotation_euler = (math.radians(90),0,math.radians(180)); sc.render.resolution_x,sc.render.resolution_y = 1600,900
else: c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; co.rotation_euler = (math.radians(90),0,0); sc.render.resolution_x,sc.render.resolution_y = ((4096,2048) if DUSK else (8192,4096))
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48 if TEST else 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for dv in p.devices: dv.use = dv.type == 'METAL'
sc.cycles.device = 'GPU'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .35; sc.render.filepath = OUT
if not TEST: sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.image_settings.exr_codec = 'DWAA'
bpy.ops.render.render(write_still=True); print("OK valley",flush=True)
