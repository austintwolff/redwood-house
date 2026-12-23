"""Version 8 makers: cars, real guitars, a wood shop, a wine cellar, mid-century pieces and small surprises. Angles and directions as in kit.py (u runs right to left as you look at a piece)."""
import kit, os; from kit import *
from atlas import CELLS
# ------------------------------------------------------------------ little drawings: one sheet of artwork, many small places it is used
def _art(name, glow=0):
    t = NT(name); uv = t.n("UVMap"); uv.uv_map = "art"; im = t.n("TexImage"); im.image = bpy.data.images.load(os.path.join(PICS,"details.jpg"),check_existing=True); t.l(uv.outputs[0],im.inputs["Vector"]); t.l(im.outputs[0],t.b.inputs["Base Color"]); t.set(Roughness=.55)
    if glow: t.l(im.outputs[0],t.b.inputs["Emission Color"]); t.set(Emission_Strength=glow)
    return done(t,(.42,.33,.24))
DECAL = _art("artwork"); DECALG = _art("lit artwork",1.6); GLOWS = {}
def neon(c, k=3): m = plain("neon",c,.5,0,0,k); GLOWS[m] = k; return m
def _uv(cell, sub=None):
    x,y,w,h = CELLS[cell]; e = .012
    if sub: i,j,nx,ny = sub; w,h = w/nx,h/ny; x,y = x+i*w,y+j*h
    return lambda a,b: ((x+e+(w-2*e)*a)/16,1-(y+e+(h-2*e)*(1-b))/16)
def skin(p, pts, faces, ms, smooth=True, uvs=None):          # one surface, a material for every face
    b = len(p.v); p.v += [p.w(*q) for q in pts]
    for i,f in enumerate(faces):
        m = ms[i] if isinstance(ms,list) else ms
        if m not in p.mats: p.mats.append(m)
        if uvs: p.uv = getattr(p,"uv",{}); p.uv[len(p.f)] = uvs[i]
        p.f.append(tuple(b+k for k in f)); p.mi.append(p.mats.index(m)); p.sm.append(smooth)
def decal4(p, cell, bl, br, tr, tl, sub=None, m=None): f = _uv(cell,sub); skin(p,[bl,br,tr,tl],[(0,1,2,3)],m or DECAL,False,[[f(0,0),f(1,0),f(1,1),f(0,1)]])
def decal(p, cell, u0, u1, v, z0, z1, sub=None, m=None): decal4(p,cell,(u1,v,z0),(u0,v,z0),(u0,v,z1),(u1,v,z1),sub,m)      # upright, facing the viewer
def decaltop(p, cell, u0, u1, v0, v1, z, sub=None, m=None): decal4(p,cell,(u1,v1,z),(u0,v1,z),(u0,v0,z),(u1,v0,z),sub,m)     # lying flat, read from the front
def decalpoly(p, cell, pts, v, m=None):                      # an outline (u,z) filled with a drawing
    a,b = [min(q[i] for q in pts) for i in (0,1)],[max(q[i] for q in pts) for i in (0,1)]; f = _uv(cell); area = sum(pts[i-1][0]*pts[i][1]-pts[i][0]*pts[i-1][1] for i in range(len(pts))); q = pts if area < 0 else pts[::-1]
    skin(p,[(u,v,z) for u,z in q],[tuple(range(len(q)))],m or DECAL,False,[[f((b[0]-u)/(b[0]-a[0]),(z-a[1])/(b[1]-a[1])) for u,z in q]])
def _done(s, bev=.005):
    o = _old(s,bev)
    if getattr(s,"uv",None):
        l = o.data.uv_layers.new(name="art")
        for i,q in s.uv.items(): [setattr(l.data[k],"uv",c) for k,c in zip(o.data.polygons[i].loop_indices,q)]
    return o
_old = Part.done; Part.done = _done
class Mover:                                                 # everything made inside moves together in the walkthrough
    def __init__(s, key): s.key = key
    def __enter__(s): s.n = set(sc.collection.objects); return s
    def __exit__(s,*a):
        for o in [o for o in sc.collection.objects if o not in s.n and o.type == 'MESH']: o.name = f"move_{s.key}_{len(MOVES)}"; MOVES[o.name] = s.key
MOVES = {}
def loft(p, rings, m, smooth=True):                          # closed outlines joined end to end, capped
    n,k = len(rings[0]),len(rings); pts = [q for r in rings for q in r]; fs = [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]; ms = [m(i,j) if callable(m) else m for i in range(k-1) for j in range(n)]; c = m(0,0) if callable(m) else m
    skin(p,pts+rings[0]+rings[-1],fs+[tuple(range(k*n,k*n+n))[::-1],tuple(range(k*n+n,k*n+2*n))],ms+[c,c],smooth); p.sm[-1] = p.sm[-2] = False
def hub(p, u, v, z, prof, m, n=28, sg=1):                    # turned shape on a level axle; prof = [(radius, outward), ...]
    k = len(prof); pts = [(u+max(r,.0005)*math.cos(2*math.pi*i/n),v+sg*o,z+max(r,.0005)*math.sin(2*math.pi*i/n)) for r,o in prof for i in range(n)]; p.add(pts,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],m,True)
def lerp(t, tab):                                            # smooth curve through a table of (x, y)
    if t <= tab[0][0]: return tab[0][1]
    for (a,b),(c,d_) in zip(tab,tab[1:]):
        if t <= c: q = (t-a)/(c-a); q = q*q*(3-2*q); return b+(d_-b)*q
    return tab[-1][1]
CHROME = plain("chrome",(.70,.70,.69),.08,1); BAKE = plain("oxblood bakelite",(.20,.022,.014),.2,0,.6); IVORY = plain("ivory",(.80,.72,.55),.35); LENS = plain("headlamp glass",(.86,.86,.80),.1,0,.6); REDL = plain("red lens",(.42,.012,.008),.12,0,.6); CGLASS = plain("car window",(.014,.020,.021),.04,0,1); CORK = plain("cork",(.42,.26,.13),.9); FELTG = plain("green felt",(.03,.12,.055),.95); COPPERP = kit.COPPER
SEAFOAM = plain("seafoam enamel",(.24,.42,.34),.25,0,.6); TOMATO = plain("tomato enamel",(.48,.045,.022),.22,0,.6); BUTTER = plain("butter enamel",(.72,.50,.16),.28,0,.5); ROBIN = plain("robin egg enamel",(.12,.30,.34),.24,0,.6); CARS_ = plain("car silver blue",(.20,.30,.345),.2,.4,1); CARG = plain("car forest green",(.022,.075,.045),.2,.3,1); MAHOG = plain("mahogany stain",(.13,.028,.012),.3,0,.5); SPRUCE = plain("spruce top",(.62,.40,.18),.35,0,.4); MAPLEW = plain("maple neck",(.62,.40,.19),.35,0,.4); ROSEW = plain("rosewood",(.045,.020,.012),.55)
t = NT("warm brick"); rand,fac = brick(t,"sz",.215,.068,.0055); nz = t.noise(t.pos(),9,6); t.set(Base_Color=t.mix(t.ramp(t.math("ADD",t.math("MULTIPLY",rand,.7),t.math("MULTIPLY",nz,.35)),[(.15,(.125,.058,.040)),(.45,(.235,.112,.072)),(.7,(.31,.165,.105)),(.95,(.20,.125,.092))]),(.20,.17,.14),fac),Roughness=.95); t.bump(t.math("SUBTRACT",t.math("MULTIPLY",nz,.4),fac),.8,.012); BRICKM = done(t,(.29,.12,.07))
t = NT("vault brick"); rand,fac = brick(t,"xy",.215,.068,.0055); nz = t.noise(t.pos(),9,6); t.set(Base_Color=t.mix(t.ramp(t.math("ADD",t.math("MULTIPLY",rand,.7),t.math("MULTIPLY",nz,.35)),[(.15,(.125,.058,.040)),(.45,(.235,.112,.072)),(.7,(.31,.165,.105)),(.95,(.20,.125,.092))]),(.20,.17,.14),fac),Roughness=.95); t.bump(t.math("SUBTRACT",t.math("MULTIPLY",nz,.4),fac),.8,.012); BRICKV = done(t,(.29,.12,.07))
# ------------------------------------------------------------------ cars
def wheel(p, u, sg, z, r, v):
    hub(p,u,v,z,[(r*.60,-.16),(r*.92,-.165),(r,-.14),(r,-.03),(r*.95,0),(r*.90,.004)],RUBBER,sg=sg); hub(p,u,v,z,[(r*.90,.004),(r*.86,.007),(r*.70,.007),(r*.67,.002)],WHITE,sg=sg); hub(p,u,v,z,[(r*.67,.002),(r*.60,-.012),(r*.50,-.02),(r*.44,.0),(r*.30,.022),(r*.12,.030),(0,.031)],CHROME,sg=sg)
def auto(x, y, z, paint, kind="coupe", ang=0, plate="plateA", boards=()):       # front points to -u
    W = kind == "wagon"; L,w,wf,wb,R0 = (4.72,.90,-1.42,1.36,.345) if W else (4.02,.83,-1.10,1.06,.325); h2 = L/2; p = Part("car",x,y,z,ang)
    HT = [(-h2,.84),(-1.9,.90),(-1.05,1.0),(-.6,1.02),(2.0,1.02),(h2,.98)] if W else [(-h2,.62),(-1.5,.73),(-.75,.84),(.85,.88),(1.5,.78),(h2,.58)]; FT = [(-h2,.84),(-1.5,.95),(-.7,.98),(2.1,.98),(h2,.95)] if W else [(-h2,.70),(-1.32,.83),(-.55,.79),(.35,.775),(1.12,.85),(1.6,.78),(h2,.56)]
    def sec(u):
        s = u/h2; q = 3.4 if s < 0 or not W else 9; k = max(0,1-abs(s)**q)**(1/q); hw = w*(.42+.58*k); mid = .50 if not W else .56; top = mid+(lerp(u,HT)-mid)*k**.55; fen = mid+(lerp(u,FT)-mid)*k**.55; sh = fen-(.10 if not W else .07)*k; bot = .235+.14*(1-k); e = bot+.03
        for c in (wf,wb):
            if abs(u-c) < R0+.055: e = max(e,.33+math.sqrt((R0+.055)**2-(u-c)**2)-.02)
        e = min(e,sh-.03); side = [(.97,e),(1.0,e+(sh-e)*.28),(1.0,e+(sh-e)*.58),(.982,e+(sh-e)*.84),(.915,sh+(fen-sh)*.62)]
        half = [(0,bot),(.68*hw,bot)]+[(a*hw,b) for a,b in side]+[(.78*hw,fen),(.58*hw,fen*.55+top*.45),(.32*hw,top-.006),(0,top)]; return half+[(-a,b) for a,b in half[-2:0:-1]]
    N = 84; us = [h2*math.copysign(abs(q)**.86,q) for q in [-.998+1.996*i/N for i in range(N+1)]]; rings = [[(u,a,b) for a,b in sec(u)] for u in us]; n = len(rings[0])
    def mt(i,j):
        jj = min(j,n-1-j); u = us[i]
        if jj < 2: return RUBBER
        return OAKW if W and -.62 < u < 2.28 and 3 <= jj <= 5 else paint
    loft(p,rings,mt)
    # cabin: outlines stacked from the belt line to the roof, windows between the pillars
    if W: lev = [(.86,.72,1.70,.86),(1.0,.70,1.66,.835),(1.045,.70,1.645,.825),(1.37,.78,1.50,.745),(1.42,.79,1.46,.72),(1.52,.80,1.34,.62),(1.585,.80,.95,.42),(1.60,.80,.3,.15)]; ex = .36; pil = [(-10,10),(24,66),(72,108),(114,150),(160,200)]
    else: lev = [(.70,.18,1.12,.76),(.86,.20,1.04,.70),(.895,.21,1.01,.69),(1.115,.30,.69,.60),(1.155,.31,.63,.575),(1.235,.33,.50,.47),(1.285,.34,.32,.31),(1.30,.34,.10,.10)]; ex = .60; pil = [(-26,26),(38,92),(96,140),(154,206)]
    o = ring_shape(60,ex); win = lambda i,j: i == 2 and any(a <= (math.degrees(math.atan2((o[j][1]+o[(j+1)%60][1]),(o[j][0]+o[(j+1)%60][0]))))%360 <= b or a <= (math.degrees(math.atan2((o[j][1]+o[(j+1)%60][1]),(o[j][0]+o[(j+1)%60][0]))))%360-360 <= b for a,b in pil+[(360-b,360-a) for a,b in pil[1:-1]])
    loft(p,[[(c+a*q[0],b*q[1],h) for q in o] for h,c,a,b in lev],lambda i,j: CGLASS if win(i,j) else (OAKW if W and i in (1,2,3) and 20 < (math.degrees(math.atan2(o[j][1],o[j][0])))%180 < 156 else paint))
    for h_,(c,a,b) in ((lev[2][0],lev[2][1:]),(lev[3][0],lev[3][1:])): p.pipe([(c+(a+.006)*q[0],(b+.006)*q[1],h_) for q in o]+[(c+(a+.006)*o[0][0],(b+.006)*o[0][1],h_)],.0075,CHROME if not W else WALNUT,n=6)
    for c in (wf,wb): [wheel(p,c,sg,.33,.33,sg*(w-.045)) for sg in (-1,1)]; [hub(p,c,sg*(w-.21),.33,[(.0,0),(R0+.05,0)],RUBBER,sg=sg) for sg in (-1,1)]
    fz = .62 if not W else .74; fu = -h2+(.20 if not W else .11); fv = .60 if not W else .66
    for sg in (-1,1):
        p.soft(fu-.075,fu+.10,sg*fv-.10,sg*fv+.10,fz-.10,fz+.10,LENS,.95,n=20,k=6); p.pipe([(fu+.012,sg*fv+.104*math.cos(q*.3142),fz+.104*math.sin(q*.3142)) for q in range(21)],.012,CHROME,n=6); p.soft(h2-(.15 if not W else .06),h2-(.03 if not W else -.02),sg*(.60 if not W else .74)-.045,sg*(.60 if not W else .74)+.045,.56 if not W else .70,.67 if not W else .84,REDL,.8,n=14,k=4); p.soft(fu-.02,fu+.05,sg*fv-.05,sg*fv+.05,fz-.20,fz-.15,LENS if W else BUTTER,.8,n=12,k=3)
        for e_,zb in ((-1,.43),(1,.43)): p.pipe(curve([(e_*(h2-.42),sg*w*1.03,zb),(e_*(h2-.12),sg*w*.90,zb),(e_*(h2+.055),sg*w*.55,zb),(e_*(h2+.10),0,zb)],False,5),.034,CHROME,n=10); p.soft(e_*(h2+.07)-.04,e_*(h2+.07)+.05,sg*.34-.03,sg*.34+.03,.33,.55,CHROME,.6,n=12,k=3)
        for du in ((-.55,.62) if not W else (-.60,.38,1.30)): p.box(du-.004,du+.004,sg*w-.012*sg if sg<0 else w-.012,sg*(w+.002) if sg>0 else -w+.012,.34 if not W else .36,.74 if not W else .93,BLACK) if False else p.tube((du,sg*(w+.001),.36),(du,sg*(w*.985),.74 if not W else .92),.0035,BLACK,n=4)
        for du in ((.50,) if not W else (.26,1.18)): p.tube((du-.07,sg*(w+.012),.70 if not W else .84),(du+.07,sg*(w+.012),.70 if not W else .84),.010,CHROME); p.soft(-.62-.05 if not W else -.88,-.62+.05 if not W else -.78,sg*(w-.02)-.05,sg*(w-.02)+.05,.90 if not W else 1.06,.99 if not W else 1.15,CHROME,.8,n=14,k=4)
        p.tube((-h2*.62,sg*(w+.004),.40),(h2*.62,sg*(w+.004),.40),.009,CHROME,n=6)
        if W: [p.tube((-.60,sg*(w+.006),q),(2.24,sg*(w+.006),q),.017,WALNUT,n=6) for q in (.47,.70,.93)]; [p.tube((q,sg*(w+.006),.47),(q,sg*(w+.006),.93),.017,WALNUT,n=6) for q in (-.60,.38,1.30,2.24)]
    if W: [p.tube((-h2+.02,-.50,q),(-h2+.02,.50,q),.014,CHROME) for q in (.52,.58,.64,.70)]; [p.tube((u_,-.62,1.60),(u_,.62,1.60),.014,CHROME) for u_ in (-.1,1.5)]; [p.tube((u_,sg*.60,1.50),(u_,sg*.60,1.60),.012,CHROME) for u_ in (-.1,1.5) for sg in (-1,1)]
    else: p.pipe([(-h2+.03,-.30+.06*i,.52+.02*math.sin(i*math.pi/10)) for i in range(11)],.012,CHROME); p.tube((-h2*.93,0,.665),(-.80,0,.845),.007,CHROME,n=6); [p.box(1.10+.045*i,1.125+.045*i,-.22,.22,.852-.022*i,.862-.022*i,BLACK) for i in range(5)]
    for i,c in enumerate(boards):
        v0 = -.30+.60*i; o_ = curve([(-1.25,0),(-1.0,.17),(-.2,.27),(.7,.24),(1.2,.10),(1.28,0),(1.2,-.10),(.7,-.24),(-.2,-.27),(-1.0,-.17)],True,4); pts = [(u+.72,v0+b,1.625+.05*(abs(u)/1.25)**3) for u,b in o_]; k = len(pts); p.add(pts+[(a,b,c_+.055) for a,b,c_ in pts],[tuple(range(k))[::-1],tuple(range(k,2*k))]+[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)],c); p.box(-.5,1.95,v0-.012,v0+.012,1.68,1.689,WALNUT)
    decal4(p,plate,(-h2-.045,.16,.44),(-h2-.045,-.16,.44),(-h2-.045,-.16,.60),(-h2-.045,.16,.60)) if W else decal4(p,plate,(-h2-.115,.16,.36),(-h2-.115,-.16,.36),(-h2-.115,-.16,.52),(-h2-.115,.16,.52)); decal4(p,plate,(h2+.14,-.16,.36),(h2+.14,.16,.36),(h2+.14,.16,.52),(h2+.14,-.16,.52)); p.done(0)
# ------------------------------------------------------------------ guitars, drawn to scale (metres). Outlines are as you face them: +x is your right, the high-string side
LPO = [(0,0),(.09,.007),(.148,.055),(.164,.118),(.148,.182),(.113,.236),(.099,.278),(.107,.318),(.122,.352),(.119,.383),(.094,.391),(.064,.370),(.040,.352),(.026,.362),(.024,.425),(-.024,.438),(-.062,.442),(-.106,.424),(-.126,.384),(-.122,.332),(-.103,.284),(-.109,.238),(-.146,.186),(-.164,.120),(-.148,.055),(-.09,.007)]
STO = [(0,.004),(.085,.008),(.146,.050),(.162,.114),(.146,.180),(.114,.226),(.110,.262),(.132,.305),(.149,.348),(.145,.388),(.124,.412),(.098,.408),(.072,.374),(.050,.346),(.029,.336),(-.029,.338),(-.046,.352),(-.066,.394),(-.090,.438),(-.117,.454),(-.142,.434),(-.153,.386),(-.144,.332),(-.118,.276),(-.108,.236),(-.140,.180),(-.162,.112),(-.146,.048),(-.085,.004)]
ACO = [(0,0),(.11,.006),(.178,.055),(.199,.135),(.178,.215),(.140,.265),(.132,.305),(.146,.375),(.142,.440),(.100,.482),(.03,.488),(-.03,.488),(-.100,.482),(-.142,.440),(-.146,.375),(-.132,.305),(-.140,.265),(-.178,.215),(-.199,.135),(-.178,.055),(-.11,.006)]
def axe(x, y, z, ang, kind, flat_=False):
    p = Part("guitar "+kind,x,y,z,ang); f = lambda P: [(-a,b) for a,b in P]; ac = kind == "acoustic"; lp = kind == "lespaul"; O_ = {"lespaul":LPO,"acoustic":ACO}.get(kind,STO); o = f(curve(O_,True,4)); th = .105 if ac else .050 if lp else .044; v0 = .012
    edge = {"lespaul":MAHOG,"acoustic":ROSEW,"strat":ROBIN,"evh":TOMATO,"blank":MAPLEW}[kind]; p.plate(o,v0,v0+th,edge); T = v0+th; br,sl = {"lespaul":(.118,.628),"acoustic":(.150,.645)}.get(kind,(.108,.648)); nut = br+sl
    if lp: decalpoly(p,"lp",o,T+.0012); p.pipe([(a,T+.001,b) for a,b in o+o[:1]],.0028,IVORY,n=6)
    if kind == "evh": decalpoly(p,"evh",o,T+.0012)
    if ac: p.plate(o,T,T+.001,SPRUCE); p.pipe([(a,T,b) for a,b in o+o[:1]],.003,IVORY,n=6); p.disc(0,T+.0012,.325,.052,.0008,BLACK,n=32); [p.pipe([(r*math.cos(q*.2618),T+.002,.325+r*math.sin(q*.2618)) for q in range(25)],.0014,c,n=5) for r,c in ((.055,ROSEW),(.060,IVORY),(.064,ROSEW))]; p.plate(f([(.058,.30),(.10,.29),(.115,.24),(.10,.19),(.075,.20),(.056,.26)]),T+.001,T+.002,BLACK); p.box(-.085,.085,T,T+.009,br-.018,br+.010,ROSEW); p.box(-.038,.038,T+.009,T+.013,br-.002,br+.001,IVORY)
    if kind == "blank": p.box(-.026,.026,T,T+.001,.29,.36,WALNUT); [p.box(-.038,.038,T,T+.001,q,q+.04,WALNUT) for q in (.145,.235)]; p.done(.002); return
    head = ROSEW if (lp or ac) else MAPLEW; neckm = MAHOG if (lp or ac) else MAPLEW; fb = T+(.013 if lp else .010 if ac else .008); end = nut-sl*(1-2**(-(20 if ac else 22)/12)); zb = {"lespaul":.36,"acoustic":.47}.get(kind,.335)
    p.add([(-.027,T-.018,zb),(.027,T-.018,zb),(.0215,fb-.026,nut),(-.0215,fb-.026,nut),(-.027,fb-.005,zb),(.027,fb-.005,zb),(.0215,fb-.005,nut),(-.0215,fb-.005,nut)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],neckm)
    p.add([(-.028,fb-.005,end),(.028,fb-.005,end),(.0215,fb-.005,nut),(-.0215,fb-.005,nut),(-.028,fb,end),(.028,fb,end),(.0215,fb,nut),(-.0215,fb,nut)],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],MAPLEW if kind=="evh" else ROSEW)
    for i in range(1,(20 if ac else 22)+1): q = nut-sl*(1-2**(-i/12)); h_ = .0215+.0065*(nut-q)/(nut-end); p.box(-h_,h_,fb,fb+.0012,q-.0009,q+.0009,CHROME)
    for i in (3,5,7,9,12,15,17,19,21):
        q = nut-sl*(1-(2**(-i/12)+2**(-(i-1)/12))/2); lp and p.plate([(-.013,q-.007),(.013,q-.007),(.011,q+.007),(-.011,q+.007)],fb,fb+.0008,IVORY); lp or [p.disc(a,fb,q,.0032,.0008,BLACK if kind=="evh" else IVORY,n=8) for a in ((-.009,.009) if i==12 else (0,))]
    p.box(-.022,.022,fb,fb+.004,nut,nut+.004,IVORY)
    if lp or ac: H = f([(.022,0),(.030,.025),(.042,.045),(.044,.150),(.036,.176),(.014,.166),(0,.176),(-.014,.166),(-.036,.176),(-.044,.150),(-.042,.045),(-.030,.025),(-.022,0)]); tun = [(sg*.034,.052+.043*i,sg) for sg in (-1,1) for i in range(3)]
    else: H = f([(.0215,0),(.0235,.018),(.036,.030),(.047,.052),(.046,.076),(.034,.088),(.030,.105),(.026,.165),(.010,.190),(-.014,.192),(-.026,.178),(-.0275,.03),(-.0215,0)]); tun = [(-.016-.0006*i,.034+.0255*i,-1) for i in range(6)]
    p.plate([(a,nut+.004+b) for a,b in H],fb-.022,fb-.008,neckm if not (lp or ac) else MAHOG); (lp or ac) and p.plate([(a,nut+.004+b) for a,b in H],fb-.008,fb-.0065,BLACK); lp and p.plate([(-.010,nut+.105),(0,nut+.12),(.010,nut+.105),(0,nut+.09)],fb-.0065,fb-.0058,IVORY)
    for a,b,sg in tun: p.disc(-a,fb-.0065,nut+b,.0042,.012,CHROME,n=10); p.tube((-a-sg*.012,fb-.016,nut+b),(-a-sg*.030,fb-.016,nut+b),.0028,CHROME,n=6); p.soft(-a-sg*.038-.009,-a-sg*.038+.009,fb-.022,fb-.010,nut+b-.0065,nut+b+.0065,IVORY if lp else CHROME,.7,n=8,k=3)
    for i in range(6): a = (-.026+.0104*i); p.tube((-a,T+(.018 if lp else .011),br),(-a*.68,fb+.004,nut+.002),.0006,CHROME,n=3); q = tun[i] if not (lp or ac) else tun[i if i < 3 else 8-i]; p.tube((-a*.68,fb+.003,nut+.004),(-q[0],fb+.001,nut+q[1]),.0006,CHROME,n=3)
    hb = lambda q,c: (p.box(-.045,.045,T,T+.006,q-.024,q+.024,IVORY if lp else BLACK),p.box(-.035,.035,T+.006,T+.013,q-.018,q+.018,c),[p.disc(-.026+.0104*i,T+.013,q+.008,.0024,.0008,CHROME,n=6) for i in range(6)])
    if lp:
        hb(.152,CHROME); hb(.262,CHROME); p.box(-.036,.036,T,T+.017,br-.006,br+.006,CHROME); p.box(-.042,.042,T,T+.012,br-.044,br-.032,CHROME); p.plate(f([(.040,.292),(.075,.300),(.108,.252),(.104,.205),(.082,.150),(.066,.150),(.046,.180)]),T+.012,T+.014,IVORY)
        [(p.disc(-a,T,b,.013,.016,BUTTER,.011,n=16)) for a,b in ((.098,.112),(.126,.150),(.088,.060),(.124,.098))]; p.disc(.082,T,.388,.017,.002,IVORY,n=16); p.tube((.082,T,.388),(.086,T+.018,.392),.003,IVORY)
    if kind == "strat":
        p.plate(f(curve([(.030,.335),(.056,.354),(.080,.390),(.104,.400),(.124,.384),(.128,.346),(.112,.302),(.093,.262),(.096,.225),(.114,.180),(.119,.135),(.104,.102),(.080,.100),(.058,.128),(.035,.150),(-.030,.155),(-.064,.185),(-.080,.235),(-.084,.280),(-.106,.325),(-.116,.372),(-.100,.402),(-.074,.386),(-.046,.352),(-.030,.335)],True,3)),T,T+.0022,WHITE); [p.add([(a*(.035),b_,q+a*tl+dz) for b_ in (T+.002,T+.010) for a,dz in ((-1,-.008),(1,-.008),(1,.008),(-1,.008))],HEX,IVORY) for q,tl in ((.160,.008),(.215,0),(.272,0))]
        [p.disc(-a,T+.002,b,.0115,.013,IVORY,.009,n=14) for a,b in ((.075,.172),(.088,.142),(.096,.112))]; p.box(-.092,-.062,T+.002,T+.0028,.204,.209,BLACK) ; p.tube((-.078,T+.002,.206),(-.084,T+.016,.214),.0024,IVORY)
    if kind == "evh": hb(.150,BLACK); p.plate(f(curve([(.052,.205),(.088,.212),(.112,.165),(.108,.115),(.082,.100),(.058,.125)],True,4)),T+.001,T+.003,BLACK); p.disc(-.085,T+.003,.138,.012,.014,IVORY,n=14); [p.disc(a,T+.0013,b,.012,.001,REDL,n=12) for a,b in ((.115,.07),(.125,.13))]; p.disc(-.03,T+.0013,.40,.0,.001,WHITE,n=4) if False else None
    if kind in ("strat","evh"): p.box(-.040,.040,T,T+.008,br-.020,br+.014,CHROME); [p.box(-.031+.0106*i,-.0225+.0106*i,T+.008,T+.0115,br-.012,br+.006,BSTEEL) for i in range(6)]; p.pipe(curve([(-.036,T+.008,br-.004),(-.050,T+.030,br-.02),(-.078,T+.036,br+.03),(-.095,T+.034,br+.095)],False,5),.0026,CHROME); p.soft(-.100,-.090,T+.029,T+.039,br+.09,br+.115,IVORY,.7,n=8,k=3)
    p.box(-.012,.012,0,v0+.03,nut-.052,nut-.018,WALNUT); [p.tube((sg*.012,.03,nut-.03),(sg*.030,T+.004,nut-.024),.0055,BLACK) for sg in (-1,1)]; p.done(0)
def tweed(x, y, z, ang, w=.62, h=.52): p = Part("tweed amp",x,y,z,ang); p.box(-w/2,w/2,-.13,.12,.02,h,CORK); [decal(p,"amp",a,b,.1212,c,d_) for a,b,c,d_ in ((-w/2,w/2,.02,.06),(-w/2,w/2,h-.05,h),(-w/2,-w/2+.04,.06,h-.05),(w/2-.04,w/2,.06,h-.05))]; p.box(-w/2+.04,w/2-.04,.12,.126,.06,h-.05,LEATHER); decaltop(p,"amp",-w/2,w/2,-.13,.12,h+.001); p.box(-w/2+.05,w/2-.05,-.10,-.02,h+.001,h+.006,CHROME); [p.cyl(-w/2+.10+.07*i,-.06,h+.006,h+.026,.011,BLACK,n=10) for i in range(6)]; p.soft(w/2-.09,w/2-.075,-.068,-.053,h+.006,h+.02,REDL,1,n=8,k=3); p.pipe(curve([(-.12,0,h),(-.1,0,h+.035),(.1,0,h+.035),(.12,0,h)],False,4),.010,LEATHER); p.done(0)
# ------------------------------------------------------------------ mid-century pieces
AMBERN = neon((1,.52,.16),1.5); REDN = neon((1,.10,.04),2.2); BLUEN = neon((.10,.55,.85),1.6); GREENN = neon((.25,.85,.35),1.2); PINKN = neon((1,.28,.30),2.2); WARMN = neon((1,.70,.38),1.1)
def artlamp(x, y, z, h=.52, r=.20, floor_=False):         # leaded art-glass shade on a bronze stem
    p = Part("art glass lamp",x,y,z); H = 1.55 if floor_ else h; p.lathe(0,0,0,[(0,0),(r*.52,0),(r*.52,.012),(r*.30,.03),(.016,.05),(.012,.10),(.020,.14),(.012,.18),(.010,H*.6),(.010,H)],ROOF); n = 24; pr = [(r*1.0,H-r*.62),(r*.86,H-r*.28),(r*.52,H-r*.02),(r*.12,H+r*.10)]; f = _uv("shade"); pts,fs,uv = [],[],[]
    for j in range(3):
        for i in range(n): k = len(pts); a,b = 2*math.pi*i/n,2*math.pi*(i+1)/n; (r0,h0),(r1,h1) = pr[j],pr[j+1]; pts += [(r0*math.cos(a),r0*math.sin(a),h0),(r0*math.cos(b),r0*math.sin(b),h0),(r1*math.cos(b),r1*math.sin(b),h1),(r1*math.cos(a),r1*math.sin(a),h1)]; fs.append((k,k+1,k+2,k+3)); uv.append([f(i/n,j/3),f((i+1)/n,j/3),f((i+1)/n,(j+1)/3),f(i/n,(j+1)/3)])
    skin(p,pts,fs,DECALG,False,uv); p.soft(-.03,.03,-.03,.03,H-r*.50,H-r*.18,BULB,.9,n=10,k=3); p.lathe(0,0,H+r*.10,[(0,0),(r*.13,0),(r*.10,.012),(.010,.02),(.012,.035),(0,.045)],ROOF); p.done(0); glow(x,y,z+H-r*.75,7,.08)
def radio(p, u, v, z, m=BAKE, s=1): p.soft(u-.17*s,u+.17*s,v-.09*s,v+.09*s,z,z+.24*s,m,.42,n=28,k=8); decal(p,"radio",u-.115*s,u+.015*s,v+.0915*s,z+.125*s,z+.19*s,None,DECALG); [p.box(u+.03*s,u+.13*s,v+.088*s,v+.094*s,z+.045*s+.022*i*s,z+.055*s+.022*i*s,IVORY) for i in range(7)]; [hub(p,u+q*s,v+.09*s,z+.065*s,[(.022*s,0),(.022*s,.012*s),(.018*s,.018*s),(0,.018*s)],IVORY,16) for q in (-.095,-.015)]
def sunclock(x, y, z, ang, r=.30, face="clock"):           # starburst wall clock that keeps real time in the walkthrough
    p = Part("starburst clock",x,y,z,ang)
    for i in range(24): a = i*math.pi/12; q = r*(1.0 if i%2 == 0 else .74); c,s = math.cos(a),math.sin(a); w = .011; p.add([(.09*c-w*s,.012,.09*s+w*c),(.09*c+w*s,.012,.09*s-w*c),(q*c,.020,q*s),(.09*c-w*s,.024,.09*s+w*c),(.09*c+w*s,.024,.09*s-w*c)],[(0,1,4,3),(0,2,1),(3,4,2),(0,3,2),(1,2,4)],(WALNUT,BRASS)[i%2])
    hub(p,0,.012,0,[(.115,0),(.122,.006),(.122,.024),(.112,.032),(.106,.028)],BRASS,36); n = 36; decalpoly(p,face,[(.108*math.cos(2*math.pi*i/n),.108*math.sin(2*math.pi*i/n)) for i in range(n)],.030); p.done(0); w = Part("",x,y,z,ang).w(0,.034,0); CLOCKS.append([*w,math.radians(ang)])
    for k,(l,q) in enumerate(((.060,.0055),(.090,.0038),(.094,.0014))):
        with Mover(f"hand{k}_{len(CLOCKS)-1}"): p = Part("hand",x,y,z,ang); p.box(-q,q,.034+.003*k,.036+.003*k,-.018,l,(BLACK,BLACK,TOMATO)[k]); p.done(0)
CLOCKS = []
def tallclock(x, y, z, ang):                                # long-case clock with a brass pendulum
    p = Part("tall clock",x,y,z,ang); [p.box(a,b,c,d_,e,f_,WALNUT) for a,b,c,d_,e,f_ in ((-.22,.22,0,.25,0,.36),(-.17,.17,0,.03,.36,1.52),(-.17,-.13,0,.21,.36,1.52),(.13,.17,0,.21,.36,1.52),(-.21,.21,0,.24,1.52,2.02),(-.24,.24,0,.27,2.02,2.06),(-.23,.23,0,.26,.36,.39),(-.23,.23,0,.26,1.49,1.52),(-.19,.19,0,.25,2.06,2.10))]; [p.box(-.12+.04*i,-.11+.04*i,.246,.254,.05,.31,OAKW) for i in range(7)]
    n = 36; hub(p,0,.24,1.77,[(.165,0),(.172,.008),(.160,.014)],BRASS,36); decalpoly(p,"clock",[(.160*math.cos(2*math.pi*i/n),1.77+.160*math.sin(2*math.pi*i/n)) for i in range(n)],.2445); p.add([(-.13,.205,.39),(.13,.205,.39),(.13,.205,1.49),(-.13,.205,1.49)],[(0,3,2,1)],GLASS); [(p.tube((a,.11,.95-.12*i),(a,.11,1.45),.003,BRASS,n=4),p.cyl(a,.11,.76-.12*i,.95-.12*i,.021,BRASS,n=14)) for i,a in enumerate((-.07,.07))]; p.done(.002); w = Part("",x,y,z,ang).w(0,.255,1.77); CLOCKS.append([*w,math.radians(ang)])
    for k,(l,q) in enumerate(((.085,.007),(.130,.0048),(.135,.0016))):
        with Mover(f"hand{k}_{len(CLOCKS)-1}"): p = Part("hand",x,y,z+1.77,ang); p.box(-q,q,.250+.003*k,.252+.003*k,-.025,l,BLACK); p.done(0)
    with Mover("pendulum"): p = Part("pendulum",x,y,z,ang); p.box(-.006,.006,.12,.126,.62,1.46,BRASS); hub(p,0,.118,.60,[(0,-.012),(.055,-.008),(.066,0),(.055,.010),(0,.014)],BRASS,28); p.done(0)
    PIVOT["pendulum"] = [*Part("",x,y,z,ang).w(0,.12,1.46),math.radians(ang)]
PIVOT = {}
def typewriter(p, u, v, z, m=SEAFOAM):
    p.soft(u-.17,u+.17,v-.17,v+.16,z,z+.075,m,.3,n=24,k=5); p.soft(u-.15,u+.15,v-.16,v-.02,z+.05,z+.135,m,.34,n=24,k=5); p.tube((u-.21,v-.12,z+.145),(u+.21,v-.12,z+.145),.021,BLACK,n=14); [hub(p,u+q,v-.12,z+.145,[(.0,0)],CHROME) if False else p.tube((u+q-.008,v-.12,z+.145),(u+q+.008,v-.12,z+.145),.026,CHROME,n=14) for q in (-.215,.215)]
    [p.cyl(u-.115+.0255*i+.010*(j%2),v+.035+.030*j,z+.082-.011*j,z+.092-.011*j,.0095,IVORY,n=10) for j in range(4) for i in range(10)]; p.box(u-.07,u+.07,v+.148,v+.160,z+.030,z+.040,IVORY); decal4(p,"type",(u+.085,v-.098,z+.155),(u-.085,v-.098,z+.155),(u-.085,v-.150,z+.335),(u+.085,v-.150,z+.335)); p.add([(u+.085,v-.099,z+.155),(u-.085,v-.099,z+.155),(u-.085,v-.151,z+.335),(u+.085,v-.151,z+.335)],[(0,3,2,1)],PAPER)
def globe(x, y, z, r=.17, stand=.60):                       # turns slowly by itself
    p = Part("globe stand",x,y,z); [p.tube((.17*math.cos(a),.17*math.sin(a),0),(.05*math.cos(a),.05*math.sin(a),stand-.06),.014,WALNUT,.018) for a in (0,2.09,4.19)]; p.cyl(0,0,stand-.08,stand-.05,.07,WALNUT); c = stand+r+.02; p.pipe([((r+.022)*math.sin(q),0,c-(r+.022)*math.cos(q)) for q in [math.pi*i/20 for i in range(21)]],.008,BRASS); p.tube((0,0,stand-.05),(0,0,c-r-.015),.012,BRASS); p.done(0)
    key = f"globe{sum(k.startswith('globe') for k in PIVOT)}"
    with Mover(key):
        p = Part("globe",x,y,z); f = _uv("globe"); n,m_ = 28,14; pts,fs,uv = [],[],[]
        for j in range(m_):
            for i in range(n): k = len(pts); A,B_,C_,D_ = [(r*math.sin(math.pi*b/m_)*math.cos(2*math.pi*a/n),r*math.sin(math.pi*b/m_)*math.sin(2*math.pi*a/n),c-r*math.cos(math.pi*b/m_)) for a,b in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]; pts += [A,B_,C_,D_]; fs.append((k,k+1,k+2,k+3)); uv.append([f(i/n,j/m_),f((i+1)/n,j/m_),f((i+1)/n,(j+1)/m_),f(i/n,(j+1)/m_)])
        skin(p,pts,fs,DECAL,False,uv); p.done(0)
    PIVOT[key] = [x,y,z+c,0]
def shipbottle(p, u, v, z):
    pr = [(0,0),(.050,.004),(.056,.02),(.056,.17),(.040,.205),(.016,.225),(.015,.275),(.019,.28)]; n = 20; pts = [(u-.13+q,v+r*math.cos(2*math.pi*i/n),z+.075+r*math.sin(2*math.pi*i/n)) for r,q in [(max(a,.0005),b) for a,b in pr] for i in range(n)]; p.add(pts,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)],GLASS,True); p.cyl(0,0,0,.001,.0005,CORK) ; p.tube((u+.14,v,z+.075),(u+.175,v,z+.075),.013,CORK)
    [p.box(u+a-.008,u+a+.008,v-.045,v+.045,z,z+.03,WALNUT) for a in (-.08,.05)]; p.soft(u-.10,u+.03,v-.035,v+.035,z+.026,z+.055,ROBIN,.6,n=14,k=3); p.soft(u-.075,u+.02,v-.013,v+.013,z+.050,z+.075,WALNUT,.6,n=12,k=3); [p.tube((u+a,v,z+.07),(u+a,v,z+.122),.0012,WALNUT,n=4) for a in (-.05,-.02,.005)]; [p.add([(u+a,v+.002,z+.078),(u+a+.020,v+.010,z+.082),(u+a+.002,v+.002,z+.118)],[(0,1,2)],WHITE) for a in (-.05,-.02,.005)]
def fairydoor(x, y, z, ang, s=1, m=TOMATO, light=True):
    p = Part("tiny door",x,y,z,ang); a = [(.045*s*math.cos(q),.085*s+.045*s*math.sin(q)) for q in [math.pi*i/10 for i in range(11)]]; o = [(.045*s,0)]+a+[(-.045*s,0)]; b = [(u*1.28,(w_ if w_<.085*s else .085*s+(w_-.085*s)*1.28)) for u,w_ in o]; p.plate(b,0,.010*s,OAKW); p.plate(o,.010*s,.016*s,m); [p.box(-.030*s+.020*s*i,-.0285*s+.020*s*i,.016*s,.0168*s,.004*s,.105*s,BLACK) for i in range(4)]; p.soft(.022*s,.032*s,.016*s,.026*s,.05*s,.06*s,BRASS,1,n=8,k=3); p.box(-.06*s,.06*s,0,.045*s,-.01*s,0,PAVE)
    if light: p.disc(0,.0162*s,.092*s,.014*s,.001,WARMN,n=12)
    p.done(0)
def framed(x, y, z, ang, w, h, cell, m=None, sub=None, mat_=.03):
    m = m or WALNUT; p = Part("framed print",x,y,z,ang); p.box(-w/2-mat_,w/2+mat_,0,.012,-h/2-mat_,h/2+mat_,MATTE if mat_ else BLACK); decal(p,cell,-w/2,w/2,.0135,-h/2,h/2,sub); W,H = w/2+mat_,h/2+mat_; t_ = .022; [p.box(a,b,0,.028,c,d_,m) for a,b,c,d_ in ((-W-t_,W+t_,H,H+t_),(-W-t_,W+t_,-H-t_,-H),(-W-t_,-W,-H,H),(W,W+t_,-H,H))]; p.done(.001)
def jukebox(x, y, z, ang):
    p = Part("jukebox",x,y,z,ang); arch = lambda w,h,k=14: [(w,0)]+[(w*math.cos(q),h-w+w*math.sin(q)) for q in [math.pi*i/k for i in range(k+1)]]+[(-w,0)]; p.plate(arch(.42,1.50),0,.50,WALNUT); p.plate([(a,b+.02) for a,b in arch(.38,1.44)],.50,.52,BRASS); p.plate([(a,b+.05) for a,b in arch(.24,1.26)],.52,.53,BLACK)
    for r_,m in ((.345,AMBERN),(.300,REDN),(.262,GREENN)): p.pipe([(r_,.54,.08)]+[(r_*math.cos(q),.54,1.06+r_*math.sin(q)) for q in [math.pi*i/20 for i in range(21)]]+[(-r_,.54,.08)],.017,m,n=8)
    decal(p,"titles",-.20,.20,.534,.62,.82,None,DECALG); [p.box(-.19+.042*i,-.158+.042*i,.53,.548,.555,.585,IVORY) for i in range(10)]; hub(p,0,.531,1.09,[(0,0),(.15,0),(.15,.006),(.05,.007)],VINYL,32); hub(p,0,.538,1.09,[(0,0),(.05,0),(.048,.003),(0,.003)],TOMATO,20); [p.box(-.20+.05*i,-.17+.05*i,.53,.545,.10,.50,BRASS) for i in range(9)]; p.box(-.44,.44,-.0,.54,0,.05,BLACK); p.done(.002); w = Part("",x,y,z,ang).w(0,.75,.9); glow(*w,6,.15); JUKE.append([x,y,z,math.radians(ang)])
JUKE = []; LAVA = []
def lavalamp(p, u, v, z, c): p.lathe(u,v,z,[(0,0),(.055,0),(.032,.09),(.045,.13),(.045,.135),(0,.135)],BRASS); p.lathe(u,v,z+.13,[(.044,0),(.048,.03),(.028,.20),(.024,.21)],GLASS,n=20); p.lathe(u,v,z+.335,[(.026,0),(.018,.045),(0,.05)],BRASS); LAVA.append([*p.w(u,v,z+.14),c])
def neonsign(x, y, z, ang, pts_list, m, r=.009): p = Part("neon sign",x,y,z,ang); [p.pipe([(-a,.045,b) for a,b in pts],r,m,n=8) for pts in pts_list]; p.done(0)
def cushion(p, u, v, z, s, m, m2=None): p.soft(u-s/2,u+s/2,v-s/2,v+s/2,z,z+s*.32,m,.45,welt=m2)
def candle(p, u, v, z, h=.12, r=.02): p.lathe(u,v,z,[(0,0),(r*1.9,0),(r*2.0,.008),(r*1.1,.012),(r,.013),(r,h),(r*.7,h-.004),(0,h-.006)],IVORY,n=14); CANDLES.append([*p.w(u,v,z+h+.012)])
CANDLES = []; BUBBLE = []; DRIFT = []
def bottle(p, a, d, m, r=.037, l=.30, cap=None):           # lying or standing wine bottle from base point a along d
    a = Vector(a); d = Vector(d).normalized(); P_ = lambda q: tuple(a+d*q); p.tube(P_(0),P_(l*.62),r,m,n=10); p.tube(P_(l*.62),P_(l*.76),r,m,r*.36,n=10); p.tube(P_(l*.76),P_(l*.93),r*.36,m,n=8); p.tube(P_(l*.93),P_(l),r*.42,cap or RUSTP,n=8)
# ------------------------------------------------------------------ wine cellar: brick vault, racks down both sides, tasting table by candlelight
def cellar(x0, x1, y0, y1, G, door=None):
    cy,hw,sp,cr = (y0+y1)/2,(y1-y0)/2,G+1.55,1.12; box("cellar floor",x0-.1,x1,y0-.1,y1+.1,G-.1,G,BRICKV); n = 18; A = [math.pi*i/n for i in range(n+1)]; pr = [(cy+hw*math.cos(a),sp+cr*math.sin(a)) for a in A]
    for i in range(n): (a,b),(c,d_) = pr[i],pr[i+1]; k = abs(c-a) > 1.25*abs(d_-b); ou = lambda y,z: (cy+(y-cy)*1.012,sp+(z-sp)*1.012); q = [(a,b),(c,d_),ou(c,d_),ou(a,b)]; mesh("cellar vault",[(x0,*g) for g in q]+[(x1,*g) for g in q],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],BRICKV if k else BRICKM)
    box("cellar wall",x0,x1,y0-.14,y0,G,sp,BRICKM); box("cellar wall",x0,x1,y1,y1+.14,G,sp,BRICKM); lun = [(cy+hw,sp)]+pr[1:-1]+[(cy-hw,sp)]; mesh("cellar end",[(x1,a,b) for a,b in [(y1,G)]+lun+[(y0,G)]],[tuple(range(len(lun)+2))[::-1]],BRICKM); gap = [(door[0],sp),(door[0],G+2.17),(door[1],G+2.17),(door[1],sp)] if door else []; mesh("cellar end",[(x0+.012,a,b) for a,b in lun+gap],[tuple(range(len(lun+gap)))],BRICKM); [box("cellar front",x0,x0+.02,a,b,G,sp,BRICKM) for a,b in ((y0,door[0]),(door[1],y1))] if door else None
    box("cellar shell",x0,x1+.15,y0-.2,y1+.2,sp+cr+.02,sp+cr+.08,PLASTER); box("cellar shell",x1+.01,x1+.15,y0-.2,y1+.2,G,sp+cr+.02,PLASTER)
    for u in (x0+.05,(x0+x1)/2,x1-.25):                      # ribs
        for i in range(n): (a,b),(c,d_) = pr[i],pr[i+1]; q = lambda y,z,k: (cy+(y-cy)*k,sp+(z-sp)*k); f = [q(a,b,1),q(c,d_,1),q(c,d_,.93),q(a,b,.93)]; mesh("cellar rib",[(u,*g) for g in f]+[(u+.20,*g) for g in f],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],BRICKM)
        [box("cellar pier",u,u+.20,a,b,G,sp,BRICKM) for a,b in ((y0,y0+.10),(y1-.10,y1))]
    WB = [GREENG,GREENG,plain("wine bottle",(.030,.012,.010),.12,0,.6),plain("old green glass",(.05,.075,.03),.14,0,.6)]; CP = [RUSTP,BRASS,BLACK,IVORY,TOMATO]; r_ = random.Random(8)
    for sg,yw,skip in ((1,y0,None),(-1,y1,None)):             # sg = which way the necks point into the room
        for a,b in ((x0+.30,(x0+x1)/2-.04),((x0+x1)/2+.24,x1-.30)):
            p = Part("wine rack",0,0,G); n_ = int((b-a)/.115); w = (b-a)/n_; D = .36; va,vb = (yw,yw+D) if sg > 0 else (yw-D,yw); far = sg > 0 and a > (x0+x1)/2
            if far:                                            # one bay is a wall somebody never quite finished
                for j in range(17):
                    for i in range(8):
                        if j > 11 and i > 13-j+r_.choice((0,1)): continue
                        o = .055*(j%2); p.box(a+i*(b-a)/8+o,a+(i+1)*(b-a)/8-.008+o if i < 7 else b,yw+.20,yw+.30,.0+.071*j,.063+.071*j,(BRICKM))
                p.box(a+.05,a+.34,yw+.36,yw+.60,0,.025,OAKW); p.soft(a+.10,a+.28,yw+.40,yw+.56,.02,.07,GRAVEL,.8); p.add([(a+.40,yw+.40,.012),(a+.50,yw+.46,.012),(a+.38,yw+.52,.012)],[(0,1,2)],STEEL); p.tube((a+.43,yw+.46,.02),(a+.52,yw+.56,.05),.011,TEAK); p.done(0); continue
            [p.box(a+w*i-.007,a+w*i+.007,va,vb,0,1.46,WALNUT) for i in range(0,n_+1,3)]; rows = 11; dz = 1.40/rows; [p.box(a,b,q0,q0+.018,.03+dz*j,.048+dz*j,WALNUT) for j in range(rows+1) for q0 in (va+.02,vb-.04)]; p.box(a-.02,b+.02,va,vb+.01*sg if sg>0 else vb,1.46,1.49,OAKW)
            for j in range(rows):
                for i in range(n_):
                    if r_.random() < .16: continue
                    u = a+w*(i+.5); zz = .048+dz*j+.038; s_ = r_.uniform(-.015,.02); bottle(p,(u,(yw+.02+s_) if sg > 0 else (yw-.02-s_),zz),(0,sg,0),r_.choice(WB),.036,.335,r_.choice(CP))
            p.done(0); p = Part("cellar shelf things",(a+b)/2,yw,G+1.49,N_ if sg > 0 else S_); [bottle(p,(q,.16,0),(0,0,1),r_.choice(WB),.038,.31,r_.choice(CP)) or decal4(p,"wine",(q+.030,.2005,.05),(q-.030,.2005,.05),(q-.030,.2005,.13),(q+.030,.2005,.13),(i%2,(i//2)%2,2,2)) for i,q in enumerate((-.42,-.28,.30,.44))]; candle(p,0,.18,0,.16,.022); p.done(0)
    # the far end: barrels under the chalkboard
    p = Part("barrels",x1-.02,cy,G,W_)
    for u,z in ((-.52,.36),(.52,.36),(0,1.02)):
        R0,R1,L_ = .27,.335,.42; pf = [(R0,.0),(R0+.028,.07),(R1,.21),(R0+.028,.35),(R0,.42)]; hub(p,u,.02,z,pf,TEAK,32); [hub(p,u,.02,z,[(R0+q0,h),(R0+q0+.005,h+.004),(R0+q0+.005,h+.036),(R0+q0,h+.04)],ROOF,32) for q0,h in ((.012,.03),(.030,.085),(.030,.30),(.012,.355))]; hub(p,u,.02,z,[(0,.40),(R0-.012,.40),(R0-.006,.422),(R0,.42)],OAKW,32); p.tube((u,.42,z-.15),(u,.50,z-.15),.012,BRASS); p.box(u-.025,u+.025,.475,.487,z-.142,z-.118,BRASS); decal(p,"wine",u-.09,u+.09,.4235,z-.04,z+.12,((0,0,2,2),(1,0,2,2),(1,1,2,2))[0 if u<0 else 1 if u>0 else 2])
    [p.box(a,b,.06,.40,0,.10,WALNUT) for a,b in ((-.86,-.60),(-.14,.14),(.60,.86))]; p.done(0); framed(x1-.012,cy,G+1.98,W_,.86,.62,"chalk",OAKW,None,0)
    tx,ty = x0+2.45,cy; p = Part("tasting table",tx,ty,G); p.lathe(0,0,0,[(0,0),(.20,0),(.21,.03),(.06,.10),(.05,.40),(.07,.70),(.30,.76),(.33,.76),(.34,.78),(.33,.80),(0,.80)],WALNUT); wineglass(p,.12,.10,.80); wineglass(p,-.10,.13,.80); p.lathe(.0,-.14,.80,[(0,0),(.075,0),(.085,.03),(.03,.11),(.016,.17),(.022,.22)],GLASS); p.lathe(0,-.14,.802,[(0,0),(.072,0),(.080,.028),(.045,.075),(0,.075)],plain("red wine",(.10,.004,.010),.08,0,.8)); p.box(-.26,-.10,-.10,.04,.80,.815,OAKW); p.add([(-.24,-.08,.815),(-.13,-.06,.815),(-.18,.02,.815),(-.24,-.08,.86),(-.13,-.06,.86),(-.18,.02,.86)],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],BUTTER); [p.soft(.17+.022*(i%3),.192+.022*(i%3),-.06+.022*(i//3),-.038+.022*(i//3),.80,.822,GREENG if i%2 else MAHOG,1,n=8,k=3) for i in range(9)]; candle(p,.02,.0,.80,.20,.018); p.box(.16,.24,.16,.18,.80,.812,CORK); p.done(0); [stool(tx+a,ty+b,G,.52) for a,b in ((.62,.28),(.62,-.30))]
    glow(tx,ty,G+1.95,24,.10); glow(x1-.75,cy,G+1.62,12,.10); glow(x0+.8,cy,G+1.95,16,.10); p = Part("wagon wheel lamp",tx,ty,sp+cr); p.pipe([(.42*math.cos(q*.2618),.42*math.sin(q*.2618),-.62) for q in range(25)],.022,WALNUT); [p.tube((0,0,-.62),(.42*math.cos(q),.42*math.sin(q),-.62),.012,WALNUT) for q in [math.pi*i/3 for i in range(6)]]; [p.tube((0,0,0),(.30*math.cos(q),.30*math.sin(q),-.60),.004,ROOF,n=5) for q in (0,2.09,4.19)]; [candle(p,.42*math.cos(q),.42*math.sin(q),-.60,.10,.016) for q in [math.pi*i/3+.5 for i in range(6)]]; p.done(0)
# ------------------------------------------------------------------ the shop
def shaving(p, u, v, z, s, r_): a = r_.uniform(0,6.28); k = r_.uniform(1.2,2.4); w = s*r_.uniform(.5,.9); pts = [(u+math.cos(a)*s*.55*q*math.cos(q*k*6.28)*.6,v+math.sin(a)*s*.55*q*math.cos(q*k*6.28)*.6,z+s*.42+s*.40*q*math.sin(q*k*6.28)) for q in [i/14 for i in range(3,15)]]; n = len(pts); b = (-math.sin(a)*w,math.cos(a)*w); p.add(pts+[(x+b[0],y+b[1],zz) for x,y,zz in pts],[(i,i+1,n+i+1,n+i) for i in range(n-1)],r_.choice([OAKW,SPRUCE,TEAK]),True)
def plane_(p, u, v, z, l=.24, ang=0): c,s = math.cos(ang),math.sin(ang); q = Part("",u,v,z,math.degrees(ang)); A = lambda a,b,h: q.w(a,b,h); w = .032; p.add([A(*k) for k in ((-l/2,-w,0),(l/2,-w,0),(l/2,w,0),(-l/2,w,0),(-l/2,-w,.035),(l/2,-w,.035),(l/2,w,.035),(-l/2,w,.035))],HEX,IRON); p.soft(*[v_ for pr in ((u-.02+c*l*.30,u+.02+c*l*.30),(v-.02+s*l*.30,v+.02+s*l*.30),(z+.03,z+.085)) for v_ in pr],TEAK,.9,n=12,k=4); p.tube(A(-l*.30,0,.03),A(-l*.36,0,.13),.016,TEAK,.013); p.add([A(-.02,-w*.8,.03),A(-.02,w*.8,.03),A(-.07,w*.8,.12),A(-.07,-w*.8,.12)],[(0,1,2,3)],STEEL)
def workbench(x, y, z, ang):                                # joiner's bench: thick top, leg vise, tail vise, tool tray
    p = Part("joiner's bench",x,y,z,ang); [p.box(-1.05,1.05,-.34+.17*i,-.175+.17*i,.78,.88,(OAKW,TEAK,OAKW,OAKW)[i]) for i in range(4)]; [p.box(a-.065,a+.065,b-.06,b+.06,0,.78,OAKW) for a in (-.78,.78) for b in (-.26,.26)]; [p.box(-.72,.72,b-.03,b+.03,.16,.26,OAKW) for b in (-.26,.26)]; [p.box(-.70+.20*i,-.52+.20*i,-.24,.24,.26,.28,TEAK) for i in range(7)]
    p.box(-.86,-.68,.345,.41,.04,.88,WALNUT); p.tube((-.77,.41,.60),(-.77,.50,.60),.030,OAKW); p.tube((-.93,.485,.60),(-.61,.485,.60),.012,OAKW); p.box(1.05,1.13,-.32,.32,.76,.88,WALNUT); p.tube((1.13,0,.82),(1.24,0,.82),.026,OAKW); p.tube((1.225,-.14,.82),(1.225,.14,.82),.011,OAKW); [p.cyl(-.55+.18*i,.22,.880,.8812,.0095,BLACK,n=10) for i in range(8)]; [p.box(.30+q,.318+q,.212,.230,.88,.925,WALNUT) for q in (0,.45)]
    q = Part("",x,y,z,ang); r_ = random.Random(4); plane_(p,-.40,-.02,.88,.26,.4); plane_(p,.02,.24,.88,.18,-.2); [p.box(.62+.05*i,.632+.05*i,-.24,.0,.88,.892,TEAK) or p.box(.622+.05*i,.630+.05*i,.0,.11,.883,.886,STEEL) for i in range(6)]; [shaving(p,r_.uniform(-.9,.5),r_.uniform(-.3,.3),.88,r_.uniform(.03,.06),r_) for _ in range(16)]; [shaving(p,r_.uniform(-1.3,.9),r_.uniform(.36,.85)*r_.choice((-1,1)),.0,r_.uniform(.03,.07),r_) for _ in range(34)]; [plane_(p,-.45+.32*i,0,.28,.30,1.5) for i in range(3)]; mug(p,.90,-.22,.88,SEAFOAM); p.done(.003)
def lathe_(x, y, z, ang): 
    p = Part("wood lathe",x,y,z,ang); [p.box(a-.03,a+.03,-.16,.16,0,.80,CARG) for a in (-.55,.55)]; [p.box(-.66,.66,b-.022,b+.022,.80,.86,IRON) for b in (-.05,.05)]; p.soft(.34,.66,-.12,.12,.84,1.18,CARG,.35); p.soft(-.62,-.46,-.08,.08,.84,1.12,CARG,.4); p.tube((.34,0,1.03),(.28,0,1.03),.03,STEEL); p.tube((-.46,0,1.03),(-.40,0,1.03),.012,STEEL,.004); p.box(-.22,.20,.10,.13,.99,1.0,STEEL); p.tube((0,.115,.86),(0,.115,.99),.016,STEEL); r_ = random.Random(6); [shaving(p,r_.uniform(-.7,.7),r_.uniform(.0,.55),.0,r_.uniform(.03,.07),r_) for _ in range(26)]; p.done(.003)
    with Mover("spindle"): p = Part("spindle",x,y,z,ang); pr = [(.0,-.40),(.012,-.40),(.034,-.37),(.022,-.33),(.040,-.27),(.018,-.22),(.026,-.10),(.030,.04),(.018,.13),(.042,.18),(.024,.22),(.038,.26),(.038,.28),(0,.28)]; n = 16; p.add([(b,max(a,.0005)*math.cos(2*math.pi*i/n),1.03+max(a,.0005)*math.sin(2*math.pi*i/n)) for a,b in pr for i in range(n)],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)],TEAK,True); p.done(0)
    PIVOT["spindle"] = [x,y,z+1.03,math.radians(ang)]
def bandsaw(x, y, z, ang): p = Part("bandsaw",x,y,z,ang); p.box(-.20,.20,-.22,.20,0,.82,CARG); p.box(-.30,.26,-.24,.26,.88,.915,IRON); p.box(.15,.24,-.10,.10,.80,1.72,CARG); [hub(p,-.02,.06,q,[(.0,-.14),(.24,-.14),(.255,-.12),(.255,.0),(.24,.02),(.10,.03),(0,.03)],CARG,30) for q in (.56,1.55)]; p.box(-.232,-.226,-.03,-.01,.60,1.55,STEEL); p.box(-.26,-.20,-.05,.02,1.12,1.34,IRON); hub(p,-.02,.09,1.55,[(0,0),(.05,0),(.05,.004),(0,.004)],BRASS,20); p.done(.006)
def drillpress(x, y, z, ang): p = Part("drill press",x,y,z,ang); p.box(-.20,.20,-.26,.22,0,.05,IRON); p.tube((0,-.14,.05),(0,-.14,1.72),.036,STEEL,n=16); p.box(-.17,.17,-.13,.21,.90,.93,IRON); p.soft(-.13,.13,-.22,.24,1.34,1.66,ROBIN,.32); p.soft(-.11,.11,-.24,.22,1.62,1.76,ROBIN,.4); p.tube((0,.10,1.12),(0,.10,1.36),.020,STEEL); p.tube((0,.10,1.00),(0,.10,1.12),.005,STEEL); [p.tube((.13,.04,1.45),(.13+.0*i,.04+.17*math.cos(a),1.45+.17*math.sin(a)),.007,CHROME) or p.soft(.115,.145,.04+.18*math.cos(a)-.017,.04+.18*math.cos(a)+.017,1.45+.18*math.sin(a)-.017,1.45+.18*math.sin(a)+.017,BLACK,1,n=10,k=3) for i,a in enumerate((.6,2.7,4.8))]; p.done(.004)
def canoe(x, y, z, ang, L=4.3):                             # strip-built hull hanging from the ceiling
    p = Part("cedar canoe",x,y,z,ang); us = [-1+2*i/40 for i in range(41)]; n = 15; hull = []; inn = []
    for t_ in us:
        b = .39*max(0,1-abs(t_)**2.3)**.8+.004; k = .30+.14*abs(t_)**3; row = [(L/2*(t_*(1-.012*(1-abs(math.cos(math.pi*i/(n-1)))))),b*math.copysign(abs(math.cos(math.pi*i/(n-1)))**.75,math.cos(math.pi*i/(n-1))),k-(k+.0)*abs(math.sin(math.pi*i/(n-1)))**.8*(1-.55*abs(t_)**6)) for i in range(n)]; hull.append(row); inn.append([(u,v*.965,w_+.010) for u,v,w_ in row])
    pts = [q for r in hull for q in r]; o = len(pts); pts += [q for r in inn for q in r]; fs,ms = [],[]
    for i in range(40):
        for j in range(n-1): a = i*n+j; fs += [(a,a+n,a+n+1,a+1),(o+a,o+a+1,o+a+n+1,o+a+n)]; ms += [(TEAK,OAKW,TEAK,WALNUT)[min(j,n-2-j)%4]]*2
    for i in range(40):
        for j in (0,n-1): a = i*n+j; fs.append((a,o+a,o+a+n,a+n)); ms.append(WALNUT)
    skin(p,pts,fs,ms); [p.pipe([(r[j][0],r[j][1]*1.02,r[j][2]+.008) for r in hull],.013,WALNUT,n=8) for j in (0,n-1)]; [p.box(u-.018,u+.018,-w_,w_,.292,.310,OAKW) for u,w_ in ((-.9,.30),(0,.38),(.9,.30))]; [p.box(u-.12,u+.12,-.27,.27,.26,.275,JUTE) for u in (-1.25,1.25)]; [p.pipe(curve([(u,-.36,.62),(u,-.37,.2),(u,0,-.02),(u,.37,.2),(u,.36,.62)],False,6),.007,ROPE,n=6) for u in (-1.05,1.05)]; p.pipe([(-.7,.12,.33),(.75,.05,.33)],.014,OAKW); p.soft(.72,1.18,-.03,.13,.32,.345,OAKW,.6); p.done(0)
def printer3d(x, y, z, ang):                                # small 3D printer at work on a model of the house's bear
    p = Part("3d printer",x,y,z,ang); [p.box(a-.012,a+.012,b-.012,b+.012,0,.46,BLACK) for a in (-.21,.21) for b in (-.20,.20)]; [p.box(-.22,.22,b-.012,b+.012,q,q+.024,BLACK) for b in (-.20,.20) for q in (.436,)]; [p.box(a-.012,a+.012,-.20,.20,.436,.46,BLACK) for a in (-.21,.21)]; p.box(-.235,.235,-.22,.22,0,.055,BLACK); p.box(-.14,.14,-.14,.14,.075,.082,STEEL); p.box(-.13,.13,-.13,.13,.082,.085,kit.PAPER if False else BLACK); p.box(.05,.17,.2205,.2225,.012,.044,BLUEN); hub(p,.0,-.235,.40,[(.02,-.05),(.085,-.05),(.085,-.045),(.05,-.044),(.05,-.006),(.085,-.005),(.085,0),(.02,0)],TOMATO,24); [p.tube((a,.20,.46),(a,-.20,.46),.004,STEEL,n=6) for a in (-.17,.17)]; p.done(.002); glow(*Part("",x,y,z,ang).w(0,.05,.40),1.6,.03)
    with Mover("print"):
        p = Part("print",x,y,z+.085,ang); p.box(-.062,.062,-.040,.040,0,.022,BUTTER); p.box(-.046,.060,-.036,.036,.022,.046,BUTTER); p.box(-.070,.070,-.046,.046,.046,.050,BUTTER); p.box(-.040,.046,-.032,.032,.050,.078,BUTTER); p.box(-.056,-.040,-.012,.014,0,.112,BUTTER); p.add([(-.060,-.046,.078),(.064,-.046,.078),(.064,.050,.088),(-.060,.050,.088),(-.060,-.046,.083),(.064,-.046,.083),(.064,.050,.093),(-.060,.050,.093)],HEX,BUTTER); p.done(0)
    with Mover("gantry"): p = Part("gantry",x,y,z,ang); p.box(-.21,.21,-.012,.012,.118,.138,STEEL); [p.box(a-.02,a+.02,-.025,.025,.108,.150,BLACK) for a in (-.20,.20)]; p.done(0)
    with Mover("nozzle"): p = Part("nozzle",x,y,z,ang); p.box(-.028,.028,-.032,.034,.106,.160,BLACK); p.cyl(0,0,.088,.106,.0025,BRASS,.010,n=10); p.box(-.006,.006,.034,.036,.120,.130,BLUEN); p.done(0)
    PIVOT["print"] = [x,y,z+.085,math.radians(ang)]; PIVOT["gantry"] = PIVOT["nozzle"] = [x,y,z,math.radians(ang)]
def toolwall(p, w, z0, z1, r_):                              # everything has its own hook
    H = lambda: r_.choice([TEAK,TOMATO,WALNUT,BUTTER]); u = -w/2+.14
    for i in range(5): l = .34-.03*i; p.plate([(u-.012,z1-.10),(u+.055,z1-.10),(u+.018,z1-.10-l),(u-.006,z1-.10-l)],.035,.038,STEEL); p.plate(curve([(u-.03,z1-.13),(u+.07,z1-.13),(u+.075,z1-.05),(u+.02,z1-.02),(u-.035,z1-.05)],True,3),.030,.050,TEAK); u += .135            # saws
    u += .02
    for i in range(6): p.tube((u,.05,z1-.42),(u,.05,z1-.14),.0135,TEAK,.011); p.soft(u-.052,u+.052,.034,.066,z1-.155,z1-.105,IRON if i%2 else STEEL,.5,n=12,k=3); u += .12            # hammers and mallets
    for i in range(9): h_ = H(); p.tube((u,.05,z1-.10),(u,.05,z1-.21),.0125,h_,.010); p.box(u-.007-.0009*i,u+.007+.0009*i,.047,.052,z1-.36,z1-.21,STEEL); u += .058             # chisels, small to large
    u += .05
    for i in range(6): h_ = H(); p.tube((u,.05,z1-.10),(u,.05,z1-.20),.015,h_,.011); p.tube((u,.05,z1-.20),(u,.05,z1-.34),.0035,STEEL); u += .065
    u = -w/2+.12
    for i in range(7): p.tube((u,.06,z0+.05),(u,.06,z0+.05+.52),.008,STEEL,n=6); p.box(u-.02,u+.07,.045,.075,z0+.52,z0+.545,IRON); p.box(u-.02,u+.07,.045,.075,z0+.14,z0+.165,IRON); p.tube((u+.055,.06,z0+.02),(u+.055,.06,z0+.14),.011,TOMATO if i%2 else TEAK); u += .105            # clamps
    p.add([(u+.05,.04,z0+.10),(u+.33,.04,z0+.10),(u+.05,.04,z0+.42),(u+.05,.046,z0+.10),(u+.33,.046,z0+.10),(u+.05,.046,z0+.42)],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],STEEL); u += .42; p.pipe([(u+.09*math.cos(q*.35),.05,z0+.28+.13*math.sin(q*.35)) for q in range(19)],.010,JUTE); u += .20
    for i in range(3): hub(p,u+.05,.05,z0+.30+.02*i,[(.0,0),(.045+.012*i,0),(.045+.012*i,.006),(.03,.008),(0,.008)],(BUTTER,TOMATO,STEEL)[i],20); u += .14
def tins(p, u0, u1, v, z, r_, cols): 
    u = u0
    while u < u1-.06: r = r_.uniform(.038,.055); h_ = r_.uniform(.09,.14); c = r_.choice(cols); p.cyl(u+r,v,z,z+h_,r,STEEL,n=16); p.cyl(u+r,v,z+.015,z+h_-.015,r+.0015,c,n=16); r_.random() < .35 and p.soft(u+r-.03,u+r+.02,v+r-.03,v+r+.004,z+h_-.05,z+h_+.004,c,.8,n=8,k=3); u += 2*r+r_.uniform(.008,.03)
def screwjars(p, u0, u1, v, z): n = int((u1-u0)/.095); [(p.cyl(u0+.095*i+.04,v,z-.02,z,.034,BRASS,n=14),p.lathe(u0+.095*i+.04,v,z-.115,[(0,0),(.034,0),(.036,.01),(.036,.085),(.032,.097)],GLASS,n=14),p.cyl(u0+.095*i+.04,v,z-.113,z-.113+.03+.05*((i*37)%10)/10,.031,(BRASS,STEEL,IRON,COPPERP)[i%4],n=12)) for i in range(n)]
# ------------------------------------------------------------------ children's things
def robot(p, u, v, z, m=ROBIN): p.box(u-.045,u+.045,v-.03,v+.03,z+.06,z+.155,m); p.box(u-.032,u+.032,v-.025,v+.025,z+.165,z+.225,m); [p.box(u+a-.016,u+a+.016,v-.025,v+.035,z,z+.06,TOMATO) for a in (-.026,.026)]; [p.tube((u+a,v,z+.14),(u+a*1.25,v+.02,z+.075),.010,CHROME) for a in (-.055,.055)]; [p.disc(u+a,v+.025,z+.198,.008,.003,AMBERN,n=10) for a in (-.014,.014)]; p.box(u-.018,u+.018,v+.025,v+.027,z+.174,z+.182,BLACK); p.tube((u,v,z+.225),(u,v,z+.262),.002,CHROME); p.soft(u-.007,u+.007,v-.007,v+.007,z+.258,z+.272,TOMATO,1,n=8,k=3); hub(p,u,v+.03,z+.11,[(0,0),(.022,0),(.022,.003),(0,.003)],BUTTER,14)
def rocket(p, u, v, z, s=1): p.lathe(u,v,z+.05*s,[(0,0),(.028*s,0),(.048*s,.08*s),(.046*s,.20*s),(.026*s,.30*s),(0,.36*s)],WHITE,n=20); p.lathe(u,v,z+.05*s,[(.0265*s,.301*s),(.012*s,.345*s),(0,.372*s)],TOMATO,n=16); [p.add([(u+.03*s*math.cos(a),v+.03*s*math.sin(a),z+.12*s),(u+.085*s*math.cos(a),v+.085*s*math.sin(a),z),(u+.075*s*math.cos(a),v+.075*s*math.sin(a),z+.06*s),(u+.045*s*math.cos(a),v+.045*s*math.sin(a),z+.19*s)],[(0,1,2,3)],TOMATO) for a in (0,2.09,4.19)]; p.disc(u,v+.044*s,z+.235*s,.014*s,.004*s,BLUEN,n=14)
def bear(p, u, v, z, s, m, m2=IVORY): q = lambda a,b,c,r,mm: p.soft(u+(a-r)*s,u+(a+r)*s,v+(b-r)*s,v+(b+r)*s,z+(c-r)*s,z+(c+r)*s,mm,1,n=14,k=5); q(0,0,.16,.15,m); q(0,.02,.38,.115,m); [q(a,.0,.475,.042,m) for a in (-.085,.085)]; [q(a,.12,.05,.062,m) for a in (-.10,.10)]; [q(a,.08,.22,.052,m) for a in (-.15,.15)]; q(0,.115,.35,.048,m2); q(0,.158,.365,.014,BLACK); [q(a,.118,.405,.011,BLACK) for a in (-.042,.042)]
def dollhouse(x, y, z, ang, s=1): p = Part("dollhouse",x,y,z,ang); p.box(-.48*s,.48*s,-.16*s,.16*s,0,.46*s,WALNUT); decal(p,"doll",-.48*s,.48*s,.162*s,0,.48*s,None,DECALG); p.box(-.52*s,.52*s,-.18*s,.22*s,.46*s,.485*s,ROOF); p.box(-.54*s,.54*s,-.18*s,.26*s,-.02*s,0,GREENN if False else FELTG); [p.tube((a*s,.22*s,0),(a*s,.22*s,.10*s),.005,BARK if False else TEAK) or p.cyl(a*s,.22*s,.06*s,.22*s,.045*s,FELTG,.002,n=9) for a in (-.45,-.33,.40,.49)]; p.done(0)
def trainset(x0, x1, y0, y1, z, hang):                        # a railway round the top of the room
    r = .42; pt = []
    for cx,cy,a0 in ((x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)): pt += [(cx+r*math.cos(math.radians(a0+q)),cy+r*math.sin(math.radians(a0+q))) for q in range(0,91,10)]
    pt.append(pt[0]); n = len(pt); nr = [(lambda a,b: ((b[1]-a[1])/math.hypot(b[0]-a[0],b[1]-a[1]),-(b[0]-a[0])/math.hypot(b[0]-a[0],b[1]-a[1])))(pt[(i-1)%(n-1)] if i else pt[-2],pt[(i+1)%(n-1)] if i < n-1 else pt[1]) for i in range(n)]; p = Part("toy railway",0,0,z)
    for i in range(n-1): (a,b),(c,d_),(e,f),(g,h) = pt[i],pt[i+1],nr[i],nr[i+1]; q = [(a-e*.065,b-f*.065),(c-g*.065,d_-h*.065),(c+g*.065,d_+h*.065),(a+e*.065,b+f*.065)]; p.add([(*k,-.014) for k in q]+[(*k,0) for k in q],HEX,OAKW)
    for sg in (-1,1): p.pipe([(a+e*.022*sg,b+f*.022*sg,.006) for (a,b),(e,f) in zip(pt,nr)],.0025,CHROME,n=5)
    L = [0]; [L.append(L[-1]+math.dist(pt[i],pt[i+1])) for i in range(n-1)]; N = int(L[-1]/.05)
    for k in range(N):
        s_ = L[-1]*k/N; i = max(j for j in range(n) if L[j] <= s_); u = (s_-L[i])/(L[i+1]-L[i]); a,b = [pt[i][q]+(pt[i+1][q]-pt[i][q])*u for q in (0,1)]; e,f = [nr[i][q]+(nr[i+1][q]-nr[i][q])*u for q in (0,1)]; w = .007; p.add([(a+e*.034*g-f*w*h,b+f*.034*g+e*w*h,zz) for zz in (0,.004) for g,h in ((-1,-1),(1,-1),(1,1),(-1,1))],HEX,WALNUT)
    [p.tube((a,b,0),(a,b,hang),.0035,BRASS,n=5) for a,b in ((x0+.5,y0),(x1-.5,y0),(x0+.5,y1),(x1-.5,y1),(x0,(y0+y1)/2),(x1,(y0+y1)/2),((x0+x1)/2,y0),((x0+x1)/2,y1))]; p.done(0); TRAIN.append(dict(pts=[[round(a,3),round(b,3)] for a,b in pt],z=z+.009)); X,Y = x0+.9,y0
    for k in range(4):
        with Mover(f"train{k}"):
            p = Part("train",0,0,0); c = (TOMATO,BUTTER,ROBIN,CARG)[k]
            if k == 0: p.tube((.0,0,.040),(.085,0,.040),.021,BLACK,n=14); p.box(-.055,.0,-.024,.024,.020,.078,c); p.box(-.060,.006,-.028,.028,.078,.083,BLACK); p.box(-.055,.095,-.022,.022,.010,.020,c); p.cyl(.068,0,.058,.086,.006,BLACK,.010,n=10); p.cyl(.035,0,.058,.070,.007,BRASS,n=10); p.disc(.0865,-.0,.040,.0,.001,BRASS,n=4); p.soft(.083,.092,-.008,.008,.048,.064,AMBERN,1,n=8,k=3)
            else: p.box(-.050,.050,-.022,.022,.012,.052 if k < 3 else .060,c); k < 3 and [p.box(-.040+.03*i,-.020+.03*i,sg*.022-.001,sg*.022+.001,.030,.044,IVORY) for i in range(3) for sg in (-1,1)]; p.box(-.054,.054,-.025,.025,.052 if k < 3 else .060,.056 if k < 3 else .064,(BLACK,BLACK,BLACK,TOMATO)[k])
            for a in (-.035,.035): [p.tube((a,sg*.018,.010),(a,sg*.024,.010),.010,IRON,n=12) for sg in (-1,1)]
            p.done(0)
TRAIN = []
def fishtank(x, y, z, ang, w=1.05, d=.36, h=.50):             # the fish themselves are alive in the walkthrough
    p = Part("aquarium",x,y,z,ang); [p.box(a,b,c,e,0,.03,WALNUT) for a,b,c,e in ((-w/2,w/2,-d/2,d/2),)]; p.box(-w/2,w/2,-d/2,d/2,h,h+.05,WALNUT); [p.box(a-.008,a+.008,b-.008,b+.008,.03,h,BRASS) for a in (-w/2+.008,w/2-.008) for b in (-d/2+.008,d/2-.008)]; p.box(-w/2+.01,w/2-.01,-d/2+.01,d/2-.01,.03,.075,GRAVEL); p.box(-w/2+.01,w/2-.01,-d/2+.004,-d/2+.010,.03,h,NAVY); r_ = random.Random(3)
    [p.soft(a-r,a+r,b-r*.8,b+r*.8,.05,.05+r*1.5,BOULDER,.8,n=12,k=4) for a,b,r in ((-.34,-.05,.07),(-.24,.03,.045),(.30,-.06,.06))]; p.box(.10,.20,-.09,-.01,.07,.19,BRICKM); [p.box(.10+.04*i,.12+.04*i,-.09,-.01,.19,.205,BRICKM) for i in range(3)]; p.plate([(.13,.07),(.17,.07),(.17,.12),(.15,.135),(.13,.12)],-.0095,-.0085,BLACK)
    for i in range(26): a,b = r_.uniform(-w/2+.05,w/2-.05),r_.uniform(-d/2+.03,.02); H = r_.uniform(.12,.34); c = r_.choice([GREENG,FELTG,plain("water weed",(.06,.17,.05),.6)]) if i < 1 else (FELTG,LILY)[i%2]; p.add([(a-.008,b,.07),(a+.008,b,.07),(a+.014,b+.01,.07+H*.6),(a+r_.uniform(-.03,.03),b+.02,.07+H),(a-.004,b+.01,.07+H*.6)],[(0,1,2,3,4)],c)
    [p.add(q,[(0,3,2,1)],GLASS) for q in ([(-w/2,d/2,.03),(w/2,d/2,.03),(w/2,d/2,h),(-w/2,d/2,h)],[(w/2,-d/2,.03),(w/2,d/2,.03),(w/2,d/2,h),(w/2,-d/2,h)],[(-w/2,-d/2,.03),(-w/2,d/2,.03),(-w/2,d/2,h),(-w/2,-d/2,h)])]; p.box(-w/2+.03,w/2-.03,-.05,.05,h-.006,h,BULB); p.done(0); glow(*Part("",x,y,z,ang).w(0,.0,h-.08),3,.05); TANK.append([x,y,z+.075,math.radians(ang),w,d,h-.10])
TANK = []
def deskset(p, u, v, z): p.lathe(u,v,z,[(0,0),(.035,0),(.030,.05),(.026,.05),(.026,.01),(0,.01)],BAKE); [p.tube((u,v,z+.02),(u+.03*math.cos(a),v+.03*math.sin(a),z+.13),.0035,c,n=6) for a,c in ((0,BUTTER),(2,TOMATO),(4,BLACK))]
def gnome(x, y, z, s=1): p = Part("garden gnome",x,y,z,20); p.lathe(0,0,0,[(0,0),(.06*s,0),(.075*s,.05*s),(.055*s,.13*s),(0,.14*s)],ROBIN); p.soft(-.045*s,.045*s,-.045*s,.045*s,.11*s,.20*s,plain("clay face",(.60,.32,.20),.7),1,n=14,k=4); p.lathe(0,0,.165*s,[(.056*s,0),(.045*s,.03*s),(.02*s,.12*s),(0,.17*s)],TOMATO); p.soft(-.042*s,.042*s,.0,.06*s,.07*s,.155*s,WHITE,.9,n=12,k=4); p.soft(-.011*s,.011*s,.035*s,.06*s,.145*s,.168*s,plain("nose",(.62,.28,.18),.7),1,n=8,k=3); p.done(0)
def lantern(x, y, z, s=1): p = Part("stone lantern",x,y,z); p.lathe(0,0,0,[(0,0),(.20*s,0),(.20*s,.06*s),(.09*s,.10*s),(.075*s,.45*s),(.18*s,.50*s),(.19*s,.56*s),(0,.56*s)],BOULDER,n=8); [p.box((a-.02)*s,(a+.02)*s,(b-.02)*s,(b+.02)*s,.56*s,.76*s,BOULDER) for a in (-.11,.11) for b in (-.11,.11)]; p.soft(-.06*s,.06*s,-.06*s,.06*s,.58*s,.74*s,WARMN,.8,n=10,k=3); p.lathe(0,0,.76*s,[(0,0),(.28*s,0),(.27*s,.04*s),(.10*s,.14*s),(.04*s,.16*s),(.045*s,.22*s),(0,.26*s)],BOULDER,n=8); p.done(0); glow(x,y,z+.66*s,2.2,.05)

# ------------------------------------------------------------------ dinner
SOUP = plain("tomato soup",(.46,.085,.018),.18,0,.7); EGGW = plain("egg white",(.82,.80,.72),.35); YOLK = plain("egg yolk",(.85,.36,.02),.2,0,.6); PANCAKE = plain("pancake",(.55,.29,.09),.8)
def cooking(p, u, v, z):                                     # soup at a simmer, eggs in the iron skillet, pancakes on the griddle
    pan(p,u,v,z,.13,.12,None,False); p.lathe(u,v,z+.082,[(0,0),(.123,0),(.124,.003)],SOUP,n=30); [p.soft(u+a-.012,u+a+.012,v+b-.010,v+b+.010,z+.082,z+.089,FELTG,.6,n=8,k=3) for a,b in ((.03,.05),(-.05,.01),(.01,-.06),(.07,-.02),(-.03,-.05))]; p.pipe(curve([(u+.02,v+.02,z+.05),(u+.08,v+.09,z+.16),(u+.13,v+.17,z+.26)],False,5),.0065,OAKW,n=8); BUBBLE.append([*p.w(u,v,z+.086),.11]); burnerflame(p,u,v); burnerflame(p,-.44,.46)
    for a,b in ((-.485,.435),(-.40,.49)): p.soft(a-.045,a+.045,b-.040,b+.042,.944,.953,EGGW,.8,n=16,k=3); p.soft(a-.017,a+.017,b-.017,b+.017,.950,.966,YOLK,1,n=12,k=4)
    BUBBLE.append([*p.w(-.44,.46,.955),-.09])
    for a,b in ((.41,.22),(.50,.33),(.41,.44)): p.lathe(a,b,.937,[(0,0),(.047,0),(.050,.005),(.047,.010),(0,.011)],PANCAKE,n=20)
    p.box(.40,.42,.21,.23,.948,.956,BUTTER)
def slab(p, pts, z0, z1, m):                                 # outline (u,v) lying flat
    n = len(pts); a = sum(pts[i-1][0]*pts[i][1]-pts[i][0]*pts[i-1][1] for i in range(n)); q = pts if a > 0 else pts[::-1]; p.add([(u,v,z) for z in (z0,z1) for u,v in q],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
def duck(p, u, v, z, s=1): p.soft(u-.055*s,u+.05*s,v-.038*s,v+.038*s,z,z+.055*s,BUTTER,.9,n=14,k=5); p.soft(u-.075*s,u-.020*s,v-.026*s,v+.026*s,z+.042*s,z+.094*s,BUTTER,1,n=12,k=4); p.soft(u-.098*s,u-.066*s,v-.015*s,v+.015*s,z+.058*s,z+.070*s,YOLK,.8,n=10,k=3); [p.soft(u-.066*s,u-.056*s,v+q*s-.004*s,v+q*s+.004*s,z+.073*s,z+.083*s,BLACK,1,n=6,k=3) for q in (-.021,.021)]
def rockingchair(x, y, z, ang, m=None):
    m = m or OAKW; p = Part("rocking chair",x,y,z,ang)
    for sg in (-1,1): p.pipe(curve([(sg*.25,-.48,.075),(sg*.25,-.25,.022),(sg*.25,.02,.012),(sg*.25,.28,.030),(sg*.25,.44,.070)],False,5),.017,m,n=8); [p.tube((sg*.25,a,.03),(sg*.24,b,.42),.017,m) for a,b in ((-.24,-.20),(.24,.20))]; p.tube((sg*.24,-.20,.40),(sg*.22,-.36,1.12),.018,m,.014); p.tube((sg*.24,.20,.42),(sg*.27,.20,.64),.014,m); p.box(sg*.27-.035,sg*.27+.035,-.25,.24,.64,.665,m)
    p.box(-.25,.25,-.21,.23,.40,.43,m); [p.tube((-.16+.08*i,-.21,.42),(-.15+.075*i,-.345,1.02),.008,m) for i in range(5)]; p.box(-.24,.24,-.375,-.345,1.0,1.13,m); p.done(.003)
def telescope(x, y, z, ang, tilt=.18): p = Part("brass telescope",x,y,z,ang); [p.tube((0,0,1.18),(.34*math.cos(a),.34*math.sin(a),0),.016,WALNUT,.012) for a in (.5,2.6,4.7)]; p.cyl(0,0,1.16,1.24,.030,BRASS); q = lambda t_: (0,t_,1.27+t_*tilt); p.tube(q(-.36),q(-.10),.022,BRASS,n=16); p.tube(q(-.10),q(.28),.032,LEATHER,n=16); p.tube(q(.28),q(.52),.038,BRASS,n=16); p.tube(q(.52),q(.56),.046,BRASS,n=16); p.tube(q(-.42),q(-.36),.028,BLACK,n=14); p.done(0)
def chessgame(p, u, v, z, s=.42):                            # Morphy's Opera Game, one move after the end
    c = s/9.0; decaltop(p,"board",u-s/2,u+s/2,v-s/2,v+s/2,z+.013); p.box(u-s/2,u+s/2,v-s/2,v+s/2,z,z+.012,WALNUT); W_c,B_c = IVORY,ROSEW; prof = dict(p=[(.30,0),(.30,.08),(.13,.18),(.10,.42),(.19,.46),(.10,.50),(.18,.60),(.16,.72),(0,.80)],r=[(.36,0),(.36,.12),(.22,.22),(.20,.72),(.29,.78),(.29,1.0),(.16,1.0),(.16,.90),(0,.90)],n=[(.35,0),(.35,.12),(.20,.22),(.24,.45),(.20,.70),(.10,1.0),(0,1.08)],b=[(.34,0),(.34,.12),(.18,.24),(.12,.75),(.21,.80),(.14,.90),(.18,1.05),(.06,1.28),(0,1.32)],q=[(.37,0),(.37,.12),(.20,.26),(.13,1.0),(.25,1.08),(.17,1.18),(.28,1.48),(.10,1.50),(.06,1.60),(0,1.62)],k=[(.38,0),(.38,.12),(.21,.26),(.15,1.1),(.27,1.18),(.18,1.28),(.26,1.55),(.05,1.58),(.05,1.80),(0,1.80)])
    for side,men in ((0,"kc1 rd8 bg5 pa2 pb2 pc2 pf2 pg2 ph2 pe4"),(1,"ke8 nb8 bf8 rh8 qe6 pa7 pe5 pf7 pg7 ph7")):
        for q in men.split(): a,b = "abcdefgh".index(q[1])-3.5,int(q[2])-4.5; p.lathe(u-a*c,v-b*c,z+.013,[(r*c,h*c*1.15) for r,h in prof[q[0]]],(W_c,B_c)[side],n=12)
def mobile(x, y, z, s=1):                                    # balanced leaves of painted steel, turning in the draught
    with Mover("mobile"):
        p = Part("mobile",x,y,z); lv = [(ROOF,.0,.0)]
        def leaf(a,b,h,r,m,t_): q = curve([(-r,0),(-r*.3,r*.52),(r*.8,r*.30),(r,0),(r*.5,-r*.42),(-r*.5,-r*.40)],True,4); pts = [(a+i*math.cos(t_)-j*math.sin(t_),b+i*math.sin(t_)+j*math.cos(t_),h+.12*i) for i,j in q]; n = len(pts); p.add(pts+[(i,j,k+.004) for i,j,k in pts],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m)
        def arm(a,b,h,l0,l1,t_): e = lambda l: (a+l*math.cos(t_),b+l*math.sin(t_)); q0,q1 = e(-l0),e(l1); p.pipe(curve([(*q0,h-.06*s),(a,b,h),(*q1,h-.09*s)],False,6),.0032,BLACK,n=5); return q0,q1
        p.tube((0,0,0),(0,0,-.35*s),.0022,BLACK,n=4); a,b = arm(0,0,-.35*s,.34*s,.62*s,.3); leaf(*b,-.45*s,.17*s,TOMATO,.3); p.tube((*a,-.41*s),(*a,-.56*s),.002,BLACK,n=4); c,d_ = arm(*a,-.56*s,.26*s,.40*s,1.7); leaf(*d_,-.66*s,.13*s,BUTTER,1.7); p.tube((*c,-.62*s),(*c,-.78*s),.002,BLACK,n=4); e_,f = arm(*c,-.78*s,.20*s,.28*s,.7); leaf(*f,-.88*s,.10*s,ROBIN,.7); leaf(*e_,-.85*s,.075*s,BLACK,2.5); p.done(0)
    PIVOT["mobile"] = [x,y,z,0]
