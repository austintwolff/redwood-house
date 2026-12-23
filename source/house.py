"""Version 8: a Marin hillside, a wine cellar, a two-sided study fire, a working wood shop, a hidden nook, and small one-of-a-kind things in every room. One stacked stair through every floor, shared bathroom, bunk nook, dressing room, far fewer shelves. Second pass: treehouse, sauna, star window, net lounge, spring wall. Metres. Front faces -Y (downhill).
Run: blender -b --factory-startup -P house.py -- OUTDIR [draft] [view-prefix ...]"""
import bpy, bmesh, sys, os, math, random, time
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *; from nature import *; from details import *; import rooms
args = sys.argv[sys.argv.index("--")+1:]; OUT = os.path.abspath(args[0]); DRAFT = "draft" in args; ONLY = [a for a in args[1:] if a != "draft"]
WEB = bool(os.environ.get('HOUSE_WEB'))          # the walkthrough leaves the doors open
random.seed(7); G, z2, z3 = -3.4, 3.2, 6.8; c2, top = z3-.3, z3+2.5

# ================= hill =================
shore=[(-12.0,-2.6),(-11.8,-.4),(-12.5,1.5),(-14.3,2.5),(-15.4,4.1),(-15.2,5.8),(-16.4,7.3),(-18.4,7.5),(-19.9,5.6),(-20.5,2.6),(-20.4,-.4),(-20.0,-2.6)]
pool=curve(shore,False); wz=3.1; PEDGE=pool+[(-20.0,-2.98),(-12.0,-2.98)]
def pool_in(x, y):                                       # distance to the shore, negative on dry land
    c=False; m=99; n=len(PEDGE)
    for i in range(n):
        (a,b),(p,q)=PEDGE[i],PEDGE[(i+1)%n]; t=max(0,min(1,((x-a)*(p-a)+(y-b)*(q-b))/((p-a)**2+(q-b)**2+1e-9))); m=min(m,math.hypot(a+t*(p-a)-x,b+t*(q-b)-y))
        if (b>y)!=(q>y) and x<(p-a)*(y-b)/(q-b)+a: c=not c
    return m if c else -m
def pool_depth(x, y): e=pool_in(x,y); w=max(0,e); return .14+min(1.75,.42*w+.20*w*w)+.05*noise.noise(Vector((x*1.3,y*1.3,0)))
def natural(x, y):
    h = .7*(y+2) if y > -2 else (0 if y > -4 else .5*(y+4))
    return h + .5*math.sin(x*.13+y*.05)*min(1, max(0, (abs(x)-24)/15))
def d(x, y, x0, x1, y0, y1): return math.hypot(max(x0-x,0,x-x1), max(y0-y,0,y-y1))
def road(x): t = max(0,x-12); return -8.5-.004*t*t, G-.002*t*t        # centreline y, height
stepz = lambda x: G+(17.7-x)*3.4/(.28*19)                                # height of the garden steps at x
def ground(x, y):
    h = natural(x, y)
    if y > -2.5: h = min(h, 3.0+1.25*d(x,y,-20.5,-9.3,-2.5,7))        # hillside eases down to the pool instead of a wall
    if x > 8: h = min(h, 2.8+1.25*d(x,y,9,14.4,-4,6.4))                   # and to the right-side deck
    drop = 0 if y >= -2.5 else (1.4 if x < -15 else 2.9)
    if x < -11: h = max(h, 3.0-drop-(1.0 if y > -4.5 else .62)*d(x,y,-20.5,-11.5,-2.5,7))    # earth holding the pool
    if y < 0: h = max(h, -.04-.80*d(x,y,-13.5,-3,-8.6,-3))
    if x < 12: h = max(h, -1.5-.9*d(x,y,5.6,9,-12,-4)) if y < -4 else h  # planted bank hides the garage
    if 4.3 < x < 15 and y < -11.5: h = max(h, (-1.5 if x < 8.6 else max(G-.16,-1.5-.52*(x-8.6)))-.9*max(0,5.6-x)-.60*max(0,-12.5-y))      # and carries on round the corner, down to meet the drive
    if x >= 12: 
        ry, rz = road(x); e = max(0, abs(y-ry)-3.25); up_ = min(h, rz-.10+(.78 if y > ry else .5)*e); h = max(up_, rz-.10-.10*min(e,1.2)-.58*max(0,e-1.2))
    if 11.9 < x < 18.1 and -5.75 < y < -1: h = max(h, stepz(min(17.7,max(12.3,x)))-.30-.55*max(0,y+3.7)) if y > -5.45 else h     # earth under and behind the garden steps
    if 2.5 <= x and y > 6: h = min(h, 6.6+1.25*d(x,y,2.5,12.2,8,10.5))     # sunken light garden over the back rooms
    if -5.5 <= x <= 14.6 and -4 <= y <= 0: h = min(h, -.06)
    if 7 <= x <= 14.6 and -4.2 <= y <= 0: h = -.06
    if -5.5 <= x <= 7 and -4 <= y <= 2.4: h = min(h, -.06)
    if (-9.5 <= x <= 12 and 0 <= y <= 8.3) or (2.1 <= x <= 12.3 and 8 <= y <= 10.85): h = min(h, 2.8)
    if -3 <= x <= 12.3 and -12 <= y <= -3.5: h = min(h, G-.1)
    if (-3 <= x <= 1 and -4 <= y <= -1.5) or (1 < x <= 5.3 and -4 <= y <= -1) or (1.1 <= x <= 3 and -4 <= y <= 2) or (2.8 <= x <= 7.1 and -1.6 <= y <= 2.1): h = min(h, G-.1)    # bunk nook, small bath, stair corridor, wine cellar
    if 1.1 <= x <= 4.4 and 2 <= y <= 8: h = min(h, G-.1 if x <= 3 and y <= 7 else -.3)   # stair hall, dug in under the house
    if -21 < x < -11.5 and -2.9 < y < 7.8 and pool_in(x,y) > .15: h = min(h, wz-pool_depth(x,y)-.30)
    if -20.4 < x < -15.4 and -4.7 < y <= -2.9: h = min(h, 1.18) if y > -4.35 else max(h, 1.62)          # two splash pools where the falls land
    if -15.2 < x < -12.0 and -4.6 < y <= -2.9: h = min(h, -.32)
    if -3.4 < x < .3 and 8.3 < y < 12.5: h = max(h, 9.0-.75*d(x,y,-2.9,-.1,8,10.4)) if not (-2.8 <= x <= -.2 and y <= 10.2) else z3-.25   # a grassy hump hides the little room behind the study
    if y < -11.9 and x < 5: h = max(h, G-.12-.62*d(x,y,-3.6,4.1,-15.2,-12))         # patio outside the hobby room
    if -4 <= x <= 4.5 and -15 <= y <= -11.9: h = G-.12
    return h
def clear_(x, y): return -62 < y < -5 and abs(x+3) < 21+(-y-5)*.52
def meadowness(x, y):                                    # open grass in front, shade and needles under the trees
    if y > 6: return 0
    e = min((-y-3.2)/3.0, (21+(-y-5)*.52-abs(x+3))/5.0) if y < -3.2 else 0; e = max(e, 1-abs(x-19)/9-max(0,abs(y+1)-5)/4 if x > 11 else 0); return max(0,min(1,e+.55*noise.noise(Vector((x*.13,y*.13,2)))))
dry = lambda x, y: noise.noise(Vector((x*.075,y*.075,8)))+.55*noise.noise(Vector((x*.27,y*.27,3)))-(.45 if -16 < x < -3 and y > -10 else 0)      # where the grass has gone gold; greener by the stream
S, X0, X1, Y0, Y1 = .375, -75, 75, -80, 70
nx, ny = int((X1-X0)/S)+1, int((Y1-Y0)/S)+1
hill = mesh("hill", [(X0+i*S, Y0+j*S, ground(X0+i*S, Y0+j*S)) for j in range(ny) for i in range(nx)],
     [(j*nx+i, j*nx+i+1, (j+1)*nx+i+1, (j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)], GROUND)
hill.data.polygons.foreach_set("use_smooth", [True]*len(hill.data.polygons)); ZONES=[c for v in hill.data.vertices for c in (meadowness(v.co.x,v.co.y),.5+.5*max(-1,min(1,dry(v.co.x,v.co.y)*1.4)),0)]

def rocks_along(pts, zf, step, r, side=0):
    acc = 0
    for (a,b) in zip(pts, pts[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1]); acc+=L
        if acc>=step:
            acc=0; nxv,nyv=-(b[1]-a[1])/(L or 1),(b[0]-a[0])/(L or 1)
            x,y=b[0]+nxv*side,b[1]+nyv*side; q=r*random.uniform(.6,1.3); put(random.choice(ROCKS),x,y,zf(x,y)-q*.15,q,random.uniform(.6,.95))

# ================= natural pool, stream, pond =================
flat("pool water", PEDGE, wz, LAKE)
bn=.25; bx,by=[-20.75+bn*i for i in range(38)],[-3.0+bn*j for j in range(44)]; bv=[(x,y,wz-pool_depth(x,y)) for y in by for x in bx]; bf=[(j*38+i,j*38+i+1,(j+1)*38+i+1,(j+1)*38+i) for j in range(43) for i in range(37) if max(pool_in(bx[i+a],by[j+b]) for a in (0,1) for b in (0,1))>-.02]
bed_=mesh("pool bed",bv,bf,BED); bed_.data.color_attributes.new("murk",'FLOAT_COLOR','POINT'); bed_.data.color_attributes["murk"].data.foreach_set("color",[c for p in bv for c in (*murk(wz-p[2]),1)]); bed_.data.polygons.foreach_set("use_smooth",[True]*len(bf))
box("pool weir", -20.6,-11.9,-3.0,-2.6, -.6,wz-.03, STONE)
for a,b in ((-19.5,-19.1),(-18.6,-17.6),(-17.1,-16.8),(-16.3,-15.7)): cascade(a,b,-3.0,1.44,wz)
for a,b,k in ((-14.4,-13.9,0),(-13.75,-13.0,.05),(-12.9,-12.5,.02)): cascade(a,b,-3.0-k,.05,wz+.01)
flat("upper splash pool",curve([(-20.2,-3.02),(-15.5,-3.02),(-15.45,-3.7),(-16.6,-4.25),(-18.4,-4.15),(-19.9,-4.3)],True,4),1.45,POOL); flat("lower splash pool",curve([(-15.1,-3.02),(-12.05,-3.02),(-12.0,-3.7),(-12.7,-4.45),(-14.2,-4.35),(-15.0,-3.9)],True,4),.05,POOL)
box("weir pier",-12.05,-11.55,-3.45,-2.55,-.8,wz+.10,STONE); box("weir end",-21.0,-20.45,-3.25,-2.3,-.2,wz+.10,STONE); box("weir coping",-20.6,-12.0,-3.04,-2.58,wz-.035,wz-.022,PAVE)
for x,y,q,z in ((-20.7,-3.9,1.05,1.5),(-19.2,-4.75,.75,1.3),(-17.9,-4.65,.55,1.35),(-16.6,-4.75,.85,1.1),(-15.4,-4.4,.8,.7),(-15.35,-3.3,.5,1.2),(-14.3,-4.85,.6,-.1),(-12.9,-4.95,.75,-.1),(-11.7,-4.2,.7,.0),(-13.3,-3.45,.32,-.02),(-18.1,-3.5,.34,1.38),(-16.9,-3.55,.26,1.40),(-14.6,-3.4,.28,-.02)): put(ROCKS[int(q*10+x)%7],x,y,z,q,.8)
east=[p for p in pool if p[1]<=5.9 and p[0]>-15.8]
flat("pool terrace", [(-9.3,-4.4),(-9.3,7.4),(-15.0,7.2)]+east[::-1]+[(-11.8,-4.4)], z2, PAVE, .35)
box("terrace earth", -11.6,-9.3,-3.0,6.8, .2,2.86, STONE)
def ribbon(name, pts, w, zf, m, steps=False):
    c=curve(pts,False,14 if steps else 8); v=[]; k=7 if steps else 2; zs=[zf(x,y) for x,y in c]
    if steps:                                                          # level pools joined by short falls, never climbing
        for i in range(1,len(zs)): zs[i]=min(zs[i],zs[i-1])
        q=[zs[(i//5)*5+(4 if (i//5)*5+4<len(zs) else len(zs)-1-(i//5)*5)]+.10 for i in range(len(zs))]; zs=[max(zs[i]-.02,q[i]*(.75 if i%5 else .5)+zs[i]*(.25 if i%5 else .5)) for i in range(len(zs))]
    for i,(x,y) in enumerate(c):
        a,b=c[max(i-1,0)],c[min(i+1,len(c)-1)]; L=math.hypot(b[0]-a[0],b[1]-a[1]); px,py=-(b[1]-a[1])/L,(b[0]-a[0])/L; q=w*(1+.28*math.sin(i*(.5 if steps else .9))+(.22*noise.noise(Vector((i*.6,1,0))) if steps else 0))/2
        for j in range(k): e=2*j/(k-1)-1; v.append((x+px*q*e,y+py*q*e,zs[i]+(.05*noise.noise(Vector((x*5+j,y*5,j*.7)))-.05*abs(e) if steps else 0)))
    o=mesh(name,v,[(k*i+j,k*i+j+1,k*(i+1)+j+1,k*(i+1)+j) for i in range(len(c)-1) for j in range(k-1)],m); steps and o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons)); return c
g=lambda x,y: ground(x,y)
hillstream=ribbon("hillside cascade",[(-20.5,15.5),(-18.6,13),(-19.0,10.8),(-17.6,9),(-17.6,7.2)],.9,lambda x,y:max(wz,ground(x,y)+.16) if y>7.6 else wz+.02,STREAMW,True)
for sd in (.75,-.75): rocks_along(hillstream,g,.8,.55,sd)
stream=ribbon("stream",[(-13.5,-3.0),(-13.2,-4.8),(-10.6,-6.6),(-7.4,-6.2),(-5,-7.6),(-2.2,-8.2)],1.25,lambda x,y:.045,POOL)
for sd in (.95,-.95): rocks_along(stream[4:],lambda x,y: ground(x,y) if x<-3.5 else .02,.75,.36,sd)
pond=curve([(-2.6,-8.4),(-1.8,-6.9),(.4,-6.6),(2.3,-7.2),(3.0,-8.7),(1.9,-10.3),(-.2,-10.9),(-2.0,-10.0)])
flat("garden pond",pond,.05,POOL); rocks_along(pond+pond[:1],lambda x,y:.02,.8,.33)
for x,y in ((-.9,-8.9),(-.3,-9.6),(1.4,-8.1),(1.8,-8.8)): cyl("lily pad",x,y,.055,.062,.20,LILY)
rocks_along(pool[36:],lambda x,y:3.0,.95,.55)                          # wild edge, hill side
for i in range(110):
    x,y=random.choice(pool[34:]); put(random.choice(REEDS),x+random.uniform(-.5,.5),y+random.uniform(-.5,.5),2.98,random.uniform(.6,1))
for i in range(24): x=random.uniform(-19.8,-16.8); put(REEDS[i%3],x,5.9+random.uniform(-.5,1.0),3.0,random.uniform(.5,.9))
for x,y in ((-18.4,4.6),(-17.7,5.1),(-18.9,3.9),(-18.0,4.0)): cyl("lily pad",x,y,wz+.005,wz+.013,.23,LILY)

# ================= garage, hobby room and the garden on top =================
HX=3.75                                                                # wall between hobby room and garage
box("garage floor",HX,12,-12,-3.9,G-.1,G,DRIVE); box("hobby floor",-3,HX,-12,-3.9,G-.1,G,FLOOR); box("garage roof",-3,12.3,-12,-3.8,-.5,-.02,PLASTER); box("hobby ceiling",-3,HX,-12,-4,-.55,-.5,SOFFIT); box("garden gravel",-3,12.3,-12,-3.8,-.02,.02,GRAVEL)
box("garage front",HX+.15,12.4,-12.4,-12,-5,.35,STONE); box("lintel over hobby windows",-3.4,HX+.15,-12.4,-12,-.75,.35,STONE); box("garage front lining",HX+.1,12,-12.02,-11.70,G,-.5,STONE); box("garage left",-3.4,-3,-12.4,-3.9,-5,-.1,STONE)
box("garage back",-3,-2.35,-4,-3.8,G,-.5,WOOD); box("garage back",.95,1.6,-4,-3.8,G,-.5,WOOD); box("nook head",-2.35,.95,-4,-3.8,-.95,-.5,WOOD); [box("nook frame",a,b,-4.03,-3.77,G,-.91,WALNUT) for a,b in ((-2.39,-2.33),(.93,.99))]; box("nook frame",-2.39,.99,-4.03,-3.77,-.97,-.91,WALNUT); box("garage back B",2.9,12,-4,-3.8,G,-.5,PLASTER); box("hobby partition",HX-.1,HX+.1,-12,-5.3,G,-.5,WOOD); box("hobby partition",HX-.1,HX+.1,-4.4,-3.9,G,-.5,WOOD); box("door to garage",*((HX+.12,HX+1.0,-4.40,-4.32) if WEB else (HX-.04,HX+.04,-5.3,-4.4)),G+.01,-1.2,TEAK); box("over door",HX-.1,HX+.1,-5.3,-4.4,-1.2,-.5,WOOD)
box("garage side A",12,12.4,-12,-11.2,-5,.35,STONE); box("garage side B",12,12.4,-5.4,-3.8,-5,-.02,STONE); box("garage lintel",12,12.4,-11.2,-5.4,-.8,.35,STONE); box("garage door",12.12,12.22,-11.26,-5.34,G-.02,-.74,WOOD); [box("garage door seal",12.05,12.13,a,b,G,-.76,ROOF) for a,b in ((-11.30,-11.14),(-5.46,-5.30))]
gx("hobby windows",-3,-.75,-12.2,G,-.75,2,{0:"left"}); gx("hobby windows R",.35,HX,-12.2,G,-.75,3,{0:"left",2:"right"}); box("patio door head",-.75,.35,-12.28,-12.12,-.85,-.75,TEAK); p=Part("patio door",.30,-12.28,G,-90); [p.box(a,b,-.022,.022,c,e,TEAK) for a,b,c,e in ((.02,.12,.02,2.52),(.93,1.03,.02,2.52),(.12,.93,.02,.22),(.12,.93,2.42,2.52))]; p.add([(.12,0,.22),(.93,0,.22),(.93,0,2.42),(.12,0,2.42)],[(0,1,2,3)],GLASS); p.done(.004)   # door stands open to the patio
box("patio",-3.7,4.2,-15.1,-12.4,G-.4,G-.02,PAVE); box("patio wall R",3.9,4.3,-15.1,-12.4,G-1.4,-1.9,STONE); box("patio wall L",-3.9,-3.5,-15.1,-12.4,G-.6,-2.6,STONE); box("patio curb",-3.9,4.3,-15.35,-15.05,-6.5,G+.40,STONE)
for i in range(34): (lambda x_,y_: put(random.choice(GRASS+SHRUB[1:]+[POP,FERNS[1]]),x_,y_,ground(x_,y_)-.03,rnd(.6,1.05)))(4.6+7.4*random.random(),-12.75+rnd(-.25,.2))
for i in range(13): put(random.choice(FERNS+GRASS),-3.4+.6*i,-15.65+rnd(-.2,.1),G-.25,rnd(.6,1.0))
[outdoor_chair(x,-13.7,G,q) for x,q in ((-1.5,170),(1.2,190))]; table(-.15,-13.9,G,0,.6,.6,.4,TEAK,True); pot(3.35,-12.95,G,1.4); pot(-3.0,-12.95,G,1.3)
for i in range(26): x=-3.1+rnd(0,6.7); put(random.choice(FERNS+GRASS),x,-11.75+rnd(-.1,.15),.02,rnd(.45,.8))
# hobby room: tv end on the left, dj booth against the hill, guitars on the right wall
rug(-2.0,1.35,-10.6,-6.7,G,JUTE,(RUST,CHAR,OCHRE,CHAR),15); sofa(.95,-8.65,G,W_,2.9,NAVY,(OCHRE,RUST,CREAM,RUST),1.05); table(-.65,-8.65,G,90,1.2,.65,.36); eames(-1.65,-10.85,G,20,False)
tv(-2.98,-8.65,G+1.55,E_,2.15); p=Part("media console",-3.0,-8.65,G,E_); p.box(-1.5,1.5,0,.45,.16,.56,WALNUT); p.box(-1.46,1.46,.45,.452,.20,.52,BLACK); q=-1.46
while q<1.44: p.box(q,q+.03,.45,.468,.18,.54,WALNUT); q+=.05
p.box(-.4,.4,.1,.36,.56,.68,STEEL); p.box(-.38,.38,.36,.363,.58,.66,BLACK); p.disc(.27,.363,.62,.03,.02,BRASS); p.done(.004); [standspeaker(-2.72,y,G,E_,1.18,.34) for y in (-10.55,-6.75)]
djbooth(2.3,-10.95,G,N_); standspeaker(.95,-11.35,G,N_+12,1.35,.42); standspeaker(3.40,-11.75,G,N_-12,1.35,.42)     # the decks are this floor's one record player
# bunk nook, opening off the hobby room, and one small bathroom off the stair corridor
box("nook floor",-3,1.4,-3.9,-1.6,G-.1,G,FLOOR); box("basement ceiling",-3.1,5.2,-3.8,2.0,-.55,-.5,SOFFIT); box("nook left",-3.15,-3,-3.9,-1.6,G,-.5,WOOD); box("nook back",-3.15,1.4,-1.68,-1.55,G,-.5,WOOD)
bunks(-.8,-1.68,G,S_,4.36); rug(-2.1,.7,-3.65,-2.8,G,JUTE,(RUST,OCHRE),3); [curtain(-3.72,a,b,G+.03,-.97,NAVY) for a,b in ((-2.3,-1.85),(.45,.9))]
box("stair corridor floor",1.4,2.95,-3.9,2.0,G-.1,G,FLOOR); box("stair tunnel floor",1.4,3.0,2.0,6.75,G-.1,G,FLOOR); box("long stone wall",1.4,1.6,-3.8,7.8,G-.1,-.05,STONE); box("long stone wall",1.4,1.6,1.75,7.8,-.05,2.9,STONE)
wy(2.95,-3.9,2.0,G,-.5,(-2.0,.45)); cellar(3.012,6.5,-1.05,1.75,G,(-.03,.93)); box("tunnel wall",2.89,3.01,2.0,6.75,G,-.2,PLASTER); box("tunnel end",1.4,3.01,6.6,6.75,G,-.2,PLASTER); [glow(2.3,y,-.8,9,.1) for y in (-3.0,.4)]; glow(2.25,5.6,G+1.0,7,.12); [pendant(2.3,y,-.5,.35,.12) for y in (-3.0,.4)]
wx(2.95,5.1,-1.38,G,-.5); wx(2.95,5.1,-3.74,G,-.5); box("bath right wall",5.0,5.12,-3.8,-1.3,G,-.5,STONE); box("small bath floor",3.0,5.0,-3.7,-1.42,G-.05,G+.015,PAVE)
toilet(3.42,-3.36,G,N_); vanity(3.98,-1.68,G,S_,.8,1,.45); box("shower glass",4.12,4.16,-3.68,-2.95,G,G+2.1,GLASS); box("shower curb",4.10,4.18,-3.68,-2.2,G,G+.06,PAVE); p=Part("shower head",4.6,-3.68,G,N_); p.tube((0,0,2.1),(0,.30,2.1),.012,BRASS); p.cyl(0,.30,2.05,2.09,.11,BRASS); p.box(-.35,.35,0,.10,1.1,1.13,TEAK); p.done(.003); tiles(4.6,-3.68,G+.02,N_,.80,2.75,"sea"); glow(3.7,-2.6,-.85,9,.12); pendant(3.7,-2.7,-.5,.2,.1)
[axe(HX-.105,-5.98-.60*i,G+1.02,W_,k) for i,k in enumerate(("lespaul","strat","evh","acoustic"))]; tweed(HX-.35,-6.3,G,W_); amp(HX-.33,-7.35,G,W_,.55,.46); stool(2.75,-7.2,G,.6); keys(HX-.32,-9.6,G,W_); stool(2.8,-9.6,G,.5); recordwall(HX-.1,-9.6,G+1.35,W_,3,2)
pot(-2.6,-11.5,G,1.5); floorlamp(1.75,-6.75,G,200); pot(-2.55,-4.55,G,1.4); [pendant(x,-5.8,-.55,.55,.15) for x in (-1.7,-.4)]; pendant(-.6,-8.65,-.55,.45,.24,SHADE); pendant(2.6,-7.6,-.55,.5,.15)
auto(8.35,-9.95,G,CAR2,'coupe',0,'plateB'); auto(8.35,-6.95,G,CARS_,'coupe',0,'plateA'); auto(21.5,road(21.5)[0]-.1,road(21.5)[1]+.004,CARG,'wagon',0,'plateB',(TOMATO,BUTTER))
xs=[12.4+.6*i for i in range(104)]; SEC=[(-3.0,0),(3.0,0),(3.0,-.4),(-3.0,-.4)]
def runner(name,sec,m,x_from=12.4,step=1,gap=0):              # a solid strip that follows the drive; sec = outline (across, height)
    q=[x for x in xs if x>=x_from-1e-6]; v=[(x,road(x)[0]+o,road(x)[1]+z) for x in q for o,z in sec]; n=len(sec); return mesh(name,v,[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(q)-1) for j in range(n)]+[tuple(range(n))[::-1],tuple(range((len(q)-1)*n,len(q)*n))],m)
runner("driveway",SEC,DRIVE); runner("drive curb",[(-3.28,.10),(-3.0,.10),(-3.0,-.3),(-3.28,-1.1)],STONE); runner("drive curb",[(3.0,.10),(3.28,.10),(3.28,-.5),(3.0,-.3)],STONE,18.4); runner("drive centre",[(-.75,.004),(.75,.004),(.75,-.02),(-.75,-.02)],GRAVEL,13.0)
for k in range(17): x=13.0+3.6*k; y,z=road(x); box("drive joint",x-.06,x+.06,y-3,y+3,z-.02,z+.006,PAVE)
for i in range(19): a=17.7-.28*i; t_=G+3.4*(i+1)/19+.02; box("garden step",a-.30,a,-5.40,-3.95,t_-.55,t_-.035,STONE); box("garden step tread",a-.31,a+.02,-5.42,-3.95,t_-.045,t_,PAVE)
for i in range(10): a=17.75-.55*i; t_=stepz(a-.55)+.30; box("step cheek",a-.56,a,-5.66,-5.40,G-.6,t_,STONE); box("step cheek cap",a-.57,a+.01,-5.69,-5.37,t_,t_+.05,PAVE)
p=Part("step rail",0,0); q=[(17.6,-4.05,stepz(17.6)+.98),(12.5,-4.05,stepz(12.5)+.98),(12.0,-4.05,stepz(12.3)+.98)]; p.pipe(curve(q,False,6),.019,ROOF); [p.tube((x,-4.05,stepz(x)-.1),(x,-4.05,stepz(x)+.98),.012,ROOF) for x in (17.4,16.1,14.8,13.5,12.4)]; p.done(0)
box("under deck gravel",7.0,14.5,-4.1,-.05,-.08,-.01,GRAVEL); box("under deck edge",14.3,14.55,-4.15,0,-.5,.06,STONE)
for i in range(8): x=11.4-.92*i; flat("stepping stone",curve([(x+.42*math.cos(q)*rnd(.85,1.1),-5.15+.12*math.sin(i*2)+.36*math.sin(q)*rnd(.85,1.1)) for q in [j*1.047 for j in range(6)]],True,4),.07,PAVE,.06)
box("entry landing",3.6,6.2,-5.7,-3.8,.02,.12,PAVE); box("garden bench",7.4,9.6,-8.4,-7.95,.40,.47,TEAK); [box("bench leg",x,x+.12,-8.35,-8.0,.0,.40,PAVE) for x in (7.7,9.2)]
put(MAP[0],-1.6,-5.9,0,.95); put(MAP[1],3.9,-10.4,0,1.0); put(OAKS[0],8.9,-10.0,0,.85); put(MAP[2],10.9,-7.2,0,.72)
for x,y,r in ((4.6,-8.3,.7),(5.4,-8.9,.45),(10.8,-10.7,.7),(-2.2,-11.3,.6),(7.0,-10.9,.5)): put(random.choice(ROCKS),x,y,-.05,r,.75)
for i in range(190):
    x,y=rnd(-2.8,12),rnd(-11.8,-6)
    if ((x-.2)/3.1)**2+((y+8.7)/2.4)**2<1 or (7<x<10 and -8.8<y<-7.2): continue
    put(random.choice(GRASS*2+FERNS+SHRUB[:1]+[POP]),x,y,.02,rnd(.4,.85))

[surfboard(x,-4.02,G+.03,S_,l,c,q) for x,l,c,q in ((10.0,2.62,CREAMP,RUST),(10.75,2.45,SAGEF,CREAMP),(11.45,2.2,OCHRE,CREAMP))]; bike(6.2,-4.03,G,S_,SPINES[1]); bike(7.95,-4.03,G,S_,SPINES[0])
# ================= level 1: entry / mudroom + workshop =================
L1,L2,L3=(-5.2,7,-3.8,2),(-9.3,12.2,0,8),(-4.5,10.6,0,8); DF=-4.4
x0,x1,y0,y1=L1; h=2.9
box("L1 floor",x0,x1,y0,y1,-.05,.03,PAVE); box("stair hall floor",1.6,4.0,2.0,3.1,-.2,.03,PAVE); box("stair hall floor",2.82,4.0,3.1,6.574,-.2,.03,PAVE); box("stair hall floor",1.6,4.0,6.574,7.8,-.2,.03,PAVE)
box("L1 back",x0,1.6,y1-.25,y1,0,h,STONE); box("L1 back",4.0,x1,y1-.25,y1,0,h,STONE); box("stair hall right",4.0,4.15,1.75,7.8,-.2,h,WOOD); box("stair hall back",1.4,4.15,7.65,7.8,-.2,h,STONE); box("L1 left",x0,x0+.3,y0,y1,0,h,STONE); box("L1 right",x1-.3,x1,y0,y1,0,h,STONE)
gx("workshop windows",-4.7,.9,y0+.2,.9,h,5,{1:"left",3:"right"}); box("workshop sill",x0,.9,y0,y0+.35,0,.9,STONE); box("L1 pier",.9,2.9,y0,y0+.4,0,h,STONE)
gx("entry glass",2.9,4.1,y0+.2,0,h,2,{0:"left"}); (box("front door",5.58,5.70,y0+.2,y0+1.75,.035,h,WOOD) if WEB else (box("front door",4.1,5.7,y0+.12,y0+.24,0,h,WOOD),box("door pull",5.4,5.46,y0-.02,y0+.05,.6,2.1,ROOF))); gx("entry glass R",5.7,6.7,y0+.2,0,h,1); 
wy(1.5,-3.4,1.75,0,h,(-1.3,))
# one stair, three flights, straight above each other at one angle. Each starts at y=1.7; you walk back along the gallery to the next
SX0,SX1,SY=1.70,2.80,1.70; FLIGHTS=((G,.03,19),(.03,z2,18),(z2,z3,20)); LANDS=[flight(SX0,SX1,SY,a,b,n,(1,1)) for a,b,n in FLIGHTS]; print("STAIR lands at",[round(q,2) for q in LANDS])
rail("stair guard",2.84,2.87,3.1,6.55,.03); box("under stair",1.62,2.88,3.02,3.08,.03,.88,WALNUT); rail("stair guard",2.84,2.87,2.7,6.17,z2,False); rail("stair guard",1.63,1.66,2.7,6.17,z2,False); box("under stair",1.63,2.87,2.62,2.68,z2,z2+.60,WALNUT); rail("stair guard",1.63,1.66,3.32,6.81,z3)
slats(3.89,2.52,z2,W_,4.84,c2-z2); slats(2.82,5.5,z3,W_,4.5,top-z3); [glow(3.3,y,c2-.25,9,.12) for y in (1.2,4.2)]; [glow(3.4,y,2.45,10,.12) for y in (3.2,6.6)]; [pendant(3.4,y,2.9,.35,.12) for y in (3.2,6.6)]; [random.sample(ARTC,4) for _ in range(3)]; photo(4.0,4.45,1.60,1.35,.90,W_,"photo-aspen-road"); springwall(3.02,3.94,7.65,.03)
box("base wall left",-11.8,x0,-3.4,-3.0,-1,h,STONE); box("deck pier",13.6,14.1,-4.1,-2.9,-.2,h,STONE); box("patio back wall",x1,14.4,-.05,.3,-.2,h,STONE)


box("coat wall",6.55,6.68,-3.3,1.6,.03,2.5,WOOD); p=Part("mudroom bench",6.55,-.85,.03,W_); p.box(-2.3,2.3,0,.45,.42,.47,WALNUT); [p.box(-2.3+.92*i-.015,-2.3+.92*i+.015,0,.43,0,.42,WALNUT) for i in range(6)]; p.box(-2.3,2.3,0,.32,1.95,1.99,WALNUT); [p.soft(-2.2+1.52*i,-.8+1.52*i,.02,.43,.46,.54,SAGEF,.2) for i in range(3)]
for i in range(9):
    u=-2.05+.51*i; p.tube((u,.0,1.72),(u,.09,1.74),.011,BRASS)
    if i in (0,1,3,4,6,8): jacket(6.54,-.85+u,1.72,W_,(LEATHER,NAVY,OCHRE,CHAR,SAGEF,RUST)[(i*5)%6])
for i in range(10): u=-2.1+.44*i; c=(LEATHER,BLACK,CHAR)[i%3]; [p.soft(u+q-.045,u+q+.045,.08,.36,.01,.11,c,.6) for q in (-.055,.055)]; i%3==0 and [p.soft(u+q-.045,u+q+.045,.08,.19,.05,.32,c,.6) for q in (-.055,.055)]
p.done(.004); [cyl("basket",6.39,y,2.02,2.24,.12,JUTE,.145) for y in (-2.4,-2.05,-.9,.2,.55)]
chest(5.15,1.74,.03,S_,1.7,.72,.40,2); [random.sample(ARTC,4) for _ in range(1)]; painting(5.15,1.75,1.78,1.50,.868,S_,"rosalie",6); lamp(5.75,1.52,.77,.45,.13); rug(3.4,5.7,-3.0,.1,.03,JUTE,(RUST,CHAR,OCHRE)); pot(1.95,-3.05,.03,1.1); pendant(4.4,-1.4,2.9,.55); pendant(2.6,-.2,2.9,.55)
p=Part("workbench",-1.75,1.74,.03,S_); p.box(-3.0,3.0,.0,.66,.82,.90,OAKW); [p.box(-3+1.2*i-.03,-3+1.2*i+.03,.03,.6,0,.82,WALNUT) for i in range(6)]; [p.box(-2.95+1.2*i,-1.87+1.2*i,.58,.62,.60-.2*j,.78-.2*j,WALNUT) for i in (0,2,4) for j in range(3)]; p.box(-3,3,0,.03,1.05,2.6,OAKW)
p.box(1.2,1.5,.40,.72,.90,1.02,STEEL); p.box(1.3,1.4,.3,.75,1.0,1.06,STEEL); p.done(.003)
p=Part("lumber rack",-4.88,-2.6,.03,E_); [p.box(-1.1+.17*i,-1.1+.17*i+rnd(.08,.15),.05,.09+rnd(0,.05),0,rnd(1.7,2.5),(TEAK,OAKW,WALNUT)[i%3],(4,.05,0)) for i in range(7)]; p.done(.003); stool(-.35,-.75,.03,.62); pendant(-2.6,-1.3,2.9,.6,.2,ROOF); pendant(-1.3,-1.3,2.9,.6,.2,ROOF)

# ================= level 2: living, kitchen, kids =================
x0,x1,y0,y1=L2
box("L2 floor A",x0,1.68,y0,y1,2.9,z2,FLOOR); box("L2 floor B",2.82,x1,y0,y1,2.9,z2,FLOOR); box("L2 floor C",1.68,2.82,y0,2.7,2.9,z2,FLOOR); box("L2 floor D",1.68,2.82,6.19,y1,2.9,z2,FLOOR)
NX0,NX1,NY0,NY1=10.2,13.0,-4.05,-1.75; [box("deck front",a,b,c,d_,2.9,z2-.01,DECK) for a,b,c,d_ in ((x0,NX0,DF,0),(NX1,14.4,DF,0),(NX0,NX1,DF,NY0),(NX0,NX1,NY1,0))]; netlounge(NX0,NX1,NY0,NY1,z2-.02); box("deck right",x1,14.4,0,6.4,2.9,z2-.01,DECK)
rail("deck rail front",-11.8,14.4,DF,DF+.05,z2); rail("deck rail right",14.35,14.4,DF,-2.66,z2); rail("deck rail right",14.35,14.4,-1.54,6.4,z2); ropebridge(14.4,18.4,-2.1,z2); rail("deck rail left",-11.8,-11.75,DF,-3.0,z2)
YB=10.5
box("L2 floor back",2.5,x1,8,YB,2.9,z2,FLOOR); box("L2 back",x0,2.5,y1-.3,y1,z2,c2,STONE); box("L2 back return",2.2,2.5,8,YB,2.9,c2,STONE); box("L2 back hill",2.2,x1,YB-.25,YB,2.9,c2,STONE)
box("roof under hot tub deck",10.6,x1,0,6.8,c2,z3-.25,SOFFIT); box("roof behind hot tub deck",10.6,x1,6.8,8,c2,z3-.03,ROOF)
box("back roof A",2.2,x1,8,9.05,c2,z3-.05,FERN); box("back roof B",2.2,x1,10.0,YB,c2,z3-.05,FERN); a=2.2
for u,v in ((2.75,3.65),(4.9,6.7),(8.0,9.0),(9.9,11.7)): box("back roof",a,u,9.05,10.0,c2,z3-.05,FERN); box("skylight",u,v,9.05,10.0,z3+.02,z3+.06,GLASS); box("skylight curb",u-.06,v+.06,9.0,9.05,c2,z3+.06,WALNUT); box("skylight curb",u-.06,v+.06,10.0,10.05,c2,z3+.06,WALNUT); a=v
box("back roof",a,x1,9.05,10.0,c2,z3-.05,FERN); a=2.5
box("back ceiling",2.5,12,8,9.05,c2-.03,c2,SOFFIT); box("back ceiling",2.5,12,10.0,YB-.25,c2-.03,c2,SOFFIT)
for u,v in ((2.75,3.65),(4.9,6.7),(8.0,9.0),(9.9,11.7)): box("back ceiling",a,u,9.05,10.0,c2-.03,c2,SOFFIT); box("light shaft",u-.03,u,9.05,10.0,c2-.03,z3,WHITE); box("light shaft",v,v+.03,9.05,10.0,c2-.03,z3,WHITE); box("light shaft",u,v,9.05,9.08,c2-.03,z3,WHITE); box("light shaft",u,v,9.97,10.0,c2-.03,z3,WHITE); a=v
box("back ceiling",a,12,9.05,10.0,c2-.03,c2,SOFFIT); gx("living front",x0,-5.2,.05,z2,c2,3,{0:"left",2:"right"}); gx("dining front",-3.8,4.0,.05,z2,c2,6,{1:"left",2:"right",5:"left"}); gx("kids windows A",4.0,8.1,.05,z2,c2,3,{0:"left",2:"right"}); gx("kids windows B",8.1,x1,.05,z2,c2,3,{0:"left",2:"right"})
gy("living side A",x0+.05,0,1.3,z2,c2,1,{}); gy("living side B",x0+.05,6.0,7.7,z2,c2,1); box("slider track",x0,x0+.12,1.3,6.0,c2-.12,c2,WALNUT)
gy("kids side window",x1-.05,0,2.2,z2,c2,2,{1:"left"}); box("L2 right wall",x1-.2,x1,2.2,5.05,z2,c2,WOOD); gy("hall slider",x1-.05,5.05,5.45,z2,z2+2.5,1); box("slider post",x1-.12,x1+.02,6.2,6.25,z2,z2+2.5,TEAK); box("hall slider head",x1-.2,x1,5.05,6.25,z2+2.5,c2,WOOD); box("L2 right wall B",x1-.2,x1,6.25,YB,z2,c2,WOOD)
FY0,FY1,FH=.12,1.12,.72                                                    # one fireplace open to both the living and dining rooms, another in the study
for a,b,y0_,y1_,u,v in ((-5.2,-3.8,-1.9,1.3,-.2,z2+.32),(-5.2,-3.8,-1.9,FY0,z2+.32,z2+.32+FH),(-5.2,-3.8,FY1,1.3,z2+.32,z2+.32+FH),(-5.2,-3.8,-1.9,1.3,z2+.32+FH,z3+.32),(-5.2,-3.8,-1.9,FY0,z3+.32,z3+.32+FH),(-5.2,-3.8,FY1,1.3,z3+.32,z3+.32+FH),(-5.2,-3.8,-1.9,1.3,z3+.32+FH,z3+4.3)): box("chimney",a,b,y0_,y1_,u,v,STONE)
box("chimney cap",-5.35,-3.65,-2.05,1.45,z3+4.3,z3+4.42,ROOF)
wy(3.95,.1,4.95,z2,c2); wy(8.1,.1,4.95,z2,c2); wx(3.95,12,4.95,z2,c2,(4.65,8.8))
wx(3.95,9.45,6.3,z2,c2,(4.7,8.72)); wy(3.95,6.3,10.25,z2,c2); wy(8.0,6.3,10.25,z2,c2); wy(9.45,6.3,10.25,z2,c2); wx(2.5,3.95,8.0,z2,c2,(3.2,))
for k,x in enumerate((4.0,8.15)):                                      # two matching rooms, about 13 x 16 ft
    box("kid closet",x+1.35,x+3.95,4.3,4.89,z2,z2+2.5,WALNUT); [box("closet door gap",x+1.35+.65*j,x+1.37+.65*j,4.28,4.3,z2+.05,z2+2.45,ROOF) for j in (1,2,3)]
    c,th,wd=((NAVY,OCHRE,CREAM),(SAGEF,RUST,CREAM))[k]; bed(x+2.5,3.1,z2,S_,1.45,2.0,c,th); rug(x+1.2,x+3.8,.75,2.6,z2,JUTE,(c,th))
    p=Part("kid desk",x+.07,2.05,z2,E_); p.box(-.95,.95,0,.62,.71,.75,OAKW); [p.tube((a,b,.71),(a*1.04,b,0),.018,WALNUT,.012) for a in (-.88,.88) for b in (.06,.56)]; [p.box(-.95,.95,0,.24,q,q+.025,OAKW) for q in (1.35,)]; [p.cyl(q,.12,1.375,1.375+rnd(.08,.18),.05,random.choice([clay2,clay3,plainc]),.035,n=16) for q in (-.7,-.5,.1,.62)]; p.box(-.25,.2,.2,.5,.75,.765,BLACK); p.box(-.25,.2,.17,.185,.76,1.05,SCREEN,(12,.18,.76)); p.done(.003)
    chair(x+1.0,2.05,z2,W_,c,OAKW); [curtain(.17,x+a,x+b,z2+.04 if a<1 else z2+.5,c2-.12,LINEN) for a,b in ((.12,.42),(3.62,3.90))]; p=Part("kid window seat",x+2.5,.36,z2); p.box(-1.3,1.3,-.24,.26,.36,.40,WALNUT); [p.box(-1.3+.65*i-.012,-1.3+.65*i+.012,-.24,.26,0,.36,WALNUT) for i in range(5)]; [(p.box(-1.28+.65*i,-.67+.65*i,.24,.258,.02,.345,OAKW),p.box(-1.05+.65*i,-.90+.65*i,.258,.27,.27,.282,BRASS)) for i in range(4)]; p.soft(-1.28,1.28,-.24,.26,.40,.49,c,.18); p.soft(-1.2,-.8,-.1,.06,.47,.85,th,.45); p.done(.003)
    chest(x+3.98-(.12 if k else 0),1.55 if k==0 else 3.1,z2,W_,1.15,.72,.42,3); framed(x+3.98-(.12 if k else 0),1.55 if k==0 else 3.1,z2+1.62,W_,*((1.2,.6,'stars') if k==0 else (.75,.75,'butterflies'))); art(x+2.5,4.27,z2+2.0,S_,.5,.0+.6) if False else None; lamp(x+.35,1.25,z2+.75,.42,.12); pendant(x+2.5,2.2,c2,.55,.2,SHADE)
box("kids bath floor",4.02,7.94,6.37,10.24,z2,z2+.015,PAVE)
box("powder floor",2.52,3.88,8.07,10.24,z2,z2+.015,PAVE)

arc=[(-12.9+r*math.cos(t),5.0+r*math.sin(t)) for r,ts in ((1.45,range(0,9)),(1.95,range(8,-1,-1))) for t in [math.radians(-10+20*q) for q in ts]]; flat("curved bench",arc,z2+.45,WALNUT,.45)


drew=random.getstate(); [rnd(0,1) for _ in range(249)]; after=random.getstate(); random.seed(41)
firebox(-5.2,-3.8,FY0,FY1,z2+.32,z2+.32+FH); firebed(-4.5,.62,z2+.335,.80,.62,.60,90,light=30); firebox(-5.2,-3.8,FY0,FY1,z3+.32,z3+.32+FH); firebed(-4.5,.62,z3+.335,.80,.62,.56,90,light=24)
painting(-5.2,.65,z2+1.96,.96,.575,W_,"lander"); painting(-3.8,.65,z2+2.10,.80,.9875,E_,"redwoods"); painting(-3.8,.65,z3+1.93,.88,.645,E_,"cathedral"); random.setstate(after)
[box("mantel",a,b,.0,1.28,z,z+.09,WALNUT) for a,b,z in ((-3.8,-3.52,z3+1.25),(-5.48,-5.2,z2+1.3),(-3.8,-3.52,z2+1.3))]
# living: a full wall of books and records with the listening station in the middle
library(-6.72,7.7,z2,S_,4.1,2.95,.38,2); rug(-8.8,-5.65,1.0,4.9,z2,CREAM,(CHAR,RUST,CHAR),12); sofa(-7.1,4.75,z2,S_,2.7,CREAM,(RUST,NAVY,OCHRE)); table(-7.1,3.0,z2,0,1.25,.68,.36); eames(-8.2,1.35,z2,N_-18,False); eames(-7.05,1.05,z2,N_+6,False); standspeaker(-9.0,7.2,z2,S_-25,1.12); standspeaker(-4.36,7.3,z2,S_+20,1.12); pot(-8.80,6.45,z2,1.35,FIG_[1]); artlamp(-5.5,5.45,z2,0,.25,True)
p=Part("coffee table things",-7.1,3.0,z2+.36); [p.cyl(a,b,0,.085,.038,c,.042,n=16) for a,b,c in ((.02,.20,clay3),(.12,-.2,plainc))]; p.box(-.50,-.28,.12,.27,0,.018,PAPER); [p.box(-.35+.02*i,-.05+.015*i,-.12,.1,.03*i,.03*i+.028,SPINES[i+1]) for i in range(3)]; p.soft(.18,.38,-.1,.1,0,.12,clay2,.9); p.done(.002)
put(ROCKS[3],-5.80,.55,z2-.06,.74,.72,.6); put(ROCKS[1],-5.35,1.45,z2-.02,.34,.6)          # the hill comes up through the floor to be the hearthstone
throwover(-7.1,4.75,z2,S_,-.85,OCHRE); woodstack(-5.02,1.62,z2,E_,.0+.55,.5) if False else None
# dining + kitchen
rug(-3.0,.8,.95,3.1,z2,JUTE); table(-1.1,2.02,z2,0,2.9,1.0); [chair(-2.2+.74*i,y,z2,q,(CREAM,SAGEF)[i%2]) for i in range(4) for y,q in ((1.28,N_),(2.76,S_))]; [pendant(-2.0+.9*i,2.02,c2,.95,.17) for i in range(3)]; p=Part("table things",-1.1,2.0,z2+.74); p.soft(-.2,.2,-.2,.2,0,.13,clay3,.8); [p.soft(a-.045,a+.045,b-.045,b+.045,.07,.16,(OCHRE,RUST)[i%2],1) for i,(a,b) in enumerate(((-.07,0),(.05,.05),(.03,-.08)))]; p.done(.002)
p=Part("island",-1.6,4.95,z2); [p.box(u,v,-.32,.55,.0,q,WALNUT) for u,v,q in ((-1.75,.27,.89),(.27,1.0,.64),(1.0,1.02,.89),(1.62,1.75,.89))]; p.box(.27,1.0,.50,.55,.64,.89,WALNUT); p.box(.27,1.0,-.32,-.12,.64,.89,WALNUT); p.box(1.02,1.62,-.32,.50,0,.89,WALNUT)
[p.box(u,v,a,b,.89,.94,QUARTZ) for u,v,a,b in ((-1.85,.30,-.70,.65),(.97,1.85,-.70,.65),(.30,.97,-.70,-.06),(.30,.97,.38,.65))]; [p.box(u,v,a,b,c,e,BSTEEL) for u,v,a,b,c,e in ((.285,.985,-.075,.395,.660,.672),(.285,.300,-.075,.395,.672,.895),(.97,.985,-.075,.395,.672,.895),(.30,.97,-.075,-.06,.672,.895),(.30,.97,.38,.395,.672,.895))]; p.cyl(.63,.16,.672,.676,.045,BLACK,n=20)
q=curve([(.63,.47,.94),(.63,.47,1.22),(.63,.42,1.36),(.63,.30,1.40),(.63,.20,1.34),(.63,.185,1.24)],False,6); p.pipe(q,.0125,BRASS,n=14); p.cyl(.63,.47,.94,.965,.026,BRASS,n=20); p.tube((.66,.47,1.0),(.73,.47,1.03),.007,BRASS); p.cyl(.63,.185,1.21,1.25,.017,BRASS,n=14); p.lathe(.84,.50,.94,[(0,0),(.030,0),(.033,.01),(.033,.13),(.012,.15),(.010,.18),(0,.18)],clay2); p.tube((.84,.50,1.12),(.84,.45,1.125),.004,BRASS)
[p.box(-1.75+.5*i-.003,-1.75+.5*i+.003,.55,.553,.08,.86,BLACK) for i in range(1,5)]; [p.box(-1.60+.5*i,-1.40+.5*i,.555,.572,.79,.803,BRASS) for i in range(4)]; p.box(.27,1.0,.55,.553,.62,.626,BLACK); p.box(.53,.74,.555,.572,.56,.573,BRASS)
p.box(1.02,1.62,.50,.560,.10,.88,BSTEEL); p.box(1.02,1.62,.560,.562,.80,.803,BLACK); p.tube((1.09,.605,.755),(1.55,.605,.755),.0115,BSTEEL,n=14); [p.tube((q,.56,.755),(q,.605,.755),.008,BSTEEL) for q in (1.14,1.50)]; p.box(1.02,1.62,.42,.53,0,.10,BLACK); [p.box(1.10+.03*i,1.115+.03*i,.560,.5625,.835,.845,BLACK) for i in range(5)]     # dishwasher
bowls(p,-1.0,-.08,.94,.21,1,clay3); [p.soft(-1.09+.085*i,-1.005+.085*i,-.14+.06*(i%2),-.055+.06*(i%2),.985,1.07,(OCHRE,SAGEF,RUST)[i],1) for i in range(3)]; p.done(.004)

herbs(-3.25,4.45,z2+.94,3); p=Part("bread board",-.65,4.75,z2+.94,15); p.box(-.22,.22,-.14,.14,0,.022,OAKW); p.soft(-.20,.0,-.058,.058,.018,.115,CRUST,.62); [p.box(.02+.028*i,.036+.028*i,-.055,.055,.02,.108-.012*i,CRUST,(-14*i,0,.02)) for i in range(3)]; [p.box(-.17+.045*i,-.162+.045*i,-.035,.035,.113,.1165,PAPER) for i in range(4)]; p.box(.13,.15,-.1,.12,.022,.03,STEEL); p.done(.003); 
cyl("vase",-2.0,2.02,z2+.74,z2+1.0,.055,clay2,.04); put(MAP[1],-2.0,2.02,z2+.92,.24)
[stool(-2.95+.9*i,4.0,z2,.66) for i in range(4)]; [pendant(-2.45+1.7*i,4.85,c2,1.0,.2) for i in range(2)]
for _ in (0,1):
    for _ in (0,1):
        pass
    [(rnd(0,1),rnd(0,1),random.choice([0,1,2,3])) for i in range(8)]; [(rnd(0,1),rnd(0,1),random.choice([0,1,2,3,4]),rnd(0,1)) for i in range(5)]
after=random.getstate(); random.seed(45); KX=-2.22
p=Part("kitchen run",KX,7.7,z2,S_); PC=[WHITE,clay3,plainc,clay2]
for sg,wine in ((-1,0),(1,1)):                           # drawers either side of the range, wine fridge at the living-room end
    a,b=sorted((sg*.605,sg*1.78)); c=1.19 if wine else b; p.box(a,c,0,.60,.10,.88,WALNUT); p.box(a,b,.04,.54,0,.10,BLACK); p.box(a,b+(.02 if wine else 0),0,.65,.88,.93,QUARTZ); n=1 if wine else 2; w=(c-a)/n
    for i in range(n):
        for u,v in ((.115,.36),(.37,.615),(.625,.87)): p.box(a+w*i+.004,a+w*(i+1)-.004,.60,.622,u,v,WALNUT); p.tube((a+w*(i+.5)-.11,.650,v-.05),(a+w*(i+.5)+.11,.650,v-.05),.006,BRASS,n=10); [p.tube((a+w*(i+.5)+q,.62,v-.05),(a+w*(i+.5)+q,.65,v-.05),.0045,BRASS) for q in (-.09,.09)]
u,v=1.20,1.78; p.box(u,u+.02,0,.60,.10,.88,BLACK); p.box(v-.02,v,0,.60,.10,.88,WALNUT); p.box(u,v,0,.03,.10,.88,ENAMEL); p.box(u,v,.03,.60,.10,.13,ENAMEL); p.box(u,v,.03,.60,.85,.88,ENAMEL); [(p.box(u+.02,v-.02,.06,.56,z-.045,z-.037,OAKW),[p.tube((u+.075+.088*i,.10,z),(u+.075+.088*i,.38,z),.034,GREENG,n=12) or p.tube((u+.075+.088*i,.38,z),(u+.075+.088*i,.46,z),.032,GREENG,.012,n=12) or p.tube((u+.075+.088*i,.46,z),(u+.075+.088*i,.52,z),.013,random.choice([RUSTP,BRASS,BLACK]),n=10) for i in range(6)]) for z in (.215,.345,.475,.605,.735)]
[p.box(a,b,.60,.625,c,d,BSTEEL) for a,b,c,d in ((u,u+.035,.105,.875),(v-.035,v,.105,.875),(u,v,.105,.14),(u,v,.84,.875))]; p.add([(u+.03,.61,.14),(v-.03,.61,.14),(v-.03,.61,.84),(u+.03,.61,.84)],[(0,3,2,1)],GLASS); p.tube((u+.017,.665,.30),(u+.017,.665,.70),.010,BSTEEL,n=12); [p.tube((u+.017,.62,q),(u+.017,.665,q),.007,BSTEEL) for q in (.33,.67)]; p.box(u+.06,v-.06,.04,.05,.82,.83,BULB); glow(*p.w((u+v)/2,.30,.80),1.2,.03)
rangecooker(p); burnerflame(p,-.14,.46); kettle(p,-.14,.46,.945); cooking(p,-.44,.20,.945); pan(p,.16,.20,.945,.10,.13,BSTEEL); p.lathe(-.44,.46,.945,[(0,0),(.105,0),(.128,.035),(.132,.035),(.110,-.002),(0,-.002)],IRON); p.tube((-.44,.585,.972),(-.44,.76,.985),.010,IRON,n=8)
p.box(.30,.52,.705,.716,.30,.715,LINEN); p.box(.30,.52,.716,.718,.36,.38,RUST); p.box(.30,.52,.716,.718,.40,.405,RUST); p.box(.30,.52,.668,.679,.42,.715,LINEN); p.box(.30,.52,.668,.716,.712,.722,LINEN)       # towel over the oven handle
# hood: hammered brass, flared, with lights and filters underneath
[p.add([(-a,0,c),(a,0,c),(a,d_,c),(-a,d_,c),(-b,0,e),(b,0,e),(b,f,e),(-b,f,e)],HEX,BRASS) for a,d_,c,b,f,e in ((.64,.56,1.78,.64,.56,1.85),(.63,.55,1.85,.46,.42,1.98),(.46,.42,1.98,.31,.32,2.14),(.31,.32,2.14,.23,.27,2.34),(.23,.27,2.34,.21,.26,3.28))]; p.box(-.645,.645,0,.566,1.795,1.812,BLACK); p.box(-.60,.60,.03,.52,1.772,1.78,BSTEEL); [p.box(-.58+.04*i,-.565+.04*i,.06,.48,1.768,1.772,BLACK) for i in range(30)]; [p.cyl(q,.44,1.764,1.772,.035,BULB,n=20) or glow(*p.w(q,.42,1.70),3,.04) for q in (-.35,.35)]
for sg in (-1,1):
    c=sg*1.23
    for q in (1.45,1.88): p.box(c-.55,c+.55,0,.27,q,q+.035,WALNUT)
    p.box(c-.50,c+.50,.02,.035,1.438,1.45,BULB); [glow(*p.w(c+q,.16,1.36),1.1,.05) for q in (-.35,0,.35)]
    plates(p,c-.40,.135,1.485,.115,6,(WHITE,clay3)[sg>0]); bowls(p,c-.14,.135,1.485,.085,4,(clay3,WHITE)[sg>0]); [mug(p,c+.06+.115*i,.12+.03*(i%2),1.485,PC[(i+sg)%4],a=1.2+i) for i in range(4)]
    vase(p,c-.42,.135,1.915,.26,.085,(plainc,clay2)[sg>0],0); vase(p,c-.22,.13,1.915,.15,.075,clay3,1); bowls(p,c+.02,.135,1.915,.11,2,(clay2,plainc)[sg>0]); vase(p,c+.26,.135,1.915,.21,.060,(WHITE,OCHREG)[sg>0],2)
    q=c+.36
    for i in range(5): t=rnd(.022,.038); p.box(q,q+t-.001,.05,.05+rnd(.15,.19),1.915,1.915+rnd(.19,.27),random.choice(SPINES)); q+=t
espresso(p,-1.50,.30,.93); toaster(p,-1.02,.24,.93); crock(p,-.72,.16,.93,clay3); knives(p,.76,.15,.93); mixer(p,1.02,.30,.93,CAR); speaker(p,1.60,.36,.93,.30,.19,.2)
[p.box(a,b,.03+e,.05+e,.93,.93+h,m,(-9,.05,.93)) for a,b,e,h,m in ((-1.24,-.90,0,.42,OAKW),)]; vase(p,.86,.42,.93,.11,.035,OILG,1); vase(p,.76,.40,.93,.20,.032,OILG,0); p.done(.003)
# double wall ovens in a walnut tower
p=Part("oven tower",-.075,7.7,z2,S_); h=.363; [p.box(a,b,0,.66,0,2.5,WALNUT) for a,b in ((-h,-h+.022),(h-.022,h))]; p.box(-h,h,0,.02,0,2.5,WALNUT); p.box(-h+.022,h-.022,.02,.60,0,.10,BLACK); [p.box(-h+.022,h-.022,.02,.645,a,b,WALNUT) for a,b in ((.10,.36),(1.86,1.88),(2.48,2.5),(1.88,2.48))]
[(p.box(-h+.026,h-.026,.645,.668,a,b,WALNUT),p.tube((-.14,.698,c),(.14,.698,c),.0065,BRASS,n=10),[p.tube((q,.668,c),(q,.698,c),.0045,BRASS) for q in (-.115,.115)]) for a,b,c in ((.105,.375,.32),(1.885,2.475,1.94))]
a=h-.024; ovendoor(p,-a,a,.40,1.00,.668,"roast"); p.box(-a,a,.60,.668,1.005,1.085,BLACK); digits(p,.055,.669,1.03,.034); [knob(p,q,.668,1.045,.018) for q in (-.24,.24)]; ovendoor(p,-a,a,1.105,1.62,.668); p.box(-a,a,.60,.668,1.625,1.705,BLACK); digits(p,.055,.669,1.65,.034); [knob(p,q,.668,1.665,.018) for q in (-.24,.24)]; p.box(-a,a,.60,.668,1.71,1.855,BSTEEL); [p.box(-a+.05,a-.05,.668,.670,1.74+.02*i,1.748+.02*i,BLACK) for i in range(5)]; p.done(.0025)
# built-in fridge with french doors and a freezer drawer, and a pull-out pantry beside it
p=Part("fridge + pantry",.905,7.7,z2,S_); p.box(-.617,.617,0,.60,0,2.5,WALNUT); p.box(-.617,.617,.60,.61,.0,.09,BLACK); a,b=-.595,.325; [p.box(u,v,.60,.690,c,d,BSTEEL) for u,v,c,d in ((a,-.137,.80,2.10),(-.131,b,.80,2.10),(a,b,.10,.792))]; p.box(a,b,.60,.68,2.105,2.24,BSTEEL); [p.box(a+.03,b-.03,.68,.682,2.125+.02*i,2.133+.02*i,BLACK) for i in range(5)]
for q in (-.185,-.085): p.tube((q,.752,1.0),(q,.752,1.90),.0135,BSTEEL,n=14); [p.tube((q,.69,z),(q,.752,z),.009,BSTEEL) for z in (1.06,1.84)]
p.tube((a+.12,.752,.72),(b-.12,.752,.72),.0135,BSTEEL,n=14); [p.tube((q,.69,.72),(q,.752,.72),.009,BSTEEL) for q in (a+.18,b-.18)]; [p.box(u,v,.60,.655,c,d,WALNUT) for u,v,c,d in ((.335,.612,.10,2.24),(a-.018,.612,2.25,2.49))]; p.tube((.37,.69,.9),(.37,.69,1.6),.0075,BRASS,n=10); [p.tube((.37,.655,q),(.37,.69,q),.005,BRASS) for q in (.94,1.56)]
p.done(.003); random.setstate(after)
# hall, baths, laundry, lounge
library(6.72,6.24,z2,S_,2.3,1.42,0,None,.26); [art(6.72+q,6.24,z2+2.05,S_,.5,.6) for q in (-.75,0,.75)]; [random.sample(ARTC,4) for _ in range(1)]; photo(10.75,4.89+.12,z2+1.6,1.2,.80,N_,"photo-granite-meadow",OAKW)     # the kids' shelf, between their bathroom and the laundry
# one shared bathroom: double sinks by the door, tub and shower under the skylight, toilet behind its own door
tub(4.55,9.2,z2,90,1.76,.84); p=Part("tub filler",4.55,9.2,z2); p.tube((.5,.55,0),(.5,.55,.92),.016,BRASS); p.tube((.5,.55,.92),(.2,.55,.88),.013,BRASS); p.done(0); vanity(7.63,7.45,z2,W_,1.95,2); pot(4.36,7.75,z2,.9)
wy(6.6,8.62,10.25,z2,c2); wx(6.54,8.0,8.62,z2,c2,(7.3,)); toilet(7.3,9.88,z2,S_); box("shower stone",5.4,6.54,10.12,10.25,z2,c2,STONE); box("shower glass",5.4,5.44,8.95,10.12,z2,z2+2.15,GLASS); box("shower glass",6.12,6.54,8.95,8.99,z2,z2+2.15,GLASS); box("shower curb",5.4,6.54,8.93,9.01,z2+.01,z2+.05,PAVE)
p=Part("shower head",5.98,10.12,z2,S_); p.tube((0,0,2.15),(0,.38,2.15),.012,BRASS); p.cyl(0,.38,2.10,2.14,.13,BRASS); p.box(-.5,.5,0,.12,1.1,1.13,TEAK); p.done(.003); tiles(7.94,7.45,z2+.85,W_,2.05,1.35,"sage"); rug(5.0,6.3,7.5,8.2,z2+.012,LINEN); stool(5.25,8.55,z2,.42); glow(6.0,7.6,z2+2.7,12,.2)
p=Part("towel pegs",4.01,7.0,z2,E_); p.box(-.5,.5,0,.025,1.55,1.63,TEAK); [(p.disc(-.36+.24*i,.02,1.59,.014,.07,BRASS,n=10),p.soft(-.45+.24*i,-.27+.24*i,.03,.09,.75,1.58,(LINEN,OCHRE,SAGEF,RUST)[i],.3)) for i in range(4)]; p.done(0)
jars(2.56,9.1,z2,E_,1.9); jars(3.35,10.24,z2,S_,.95)                      # walk-in pantry beside the kitchen, where the second toilet used to be
p=Part("laundry",8.07,8.8,z2,E_); p.box(-1.35,1.35,0,.65,.88,.92,QUARTZ); [(p.box(a,a+.62,0,.62,0,.87,WHITE),p.disc(a+.31,.62,.45,.2,.02,STEEL),p.disc(a+.31,.64,.45,.16,.01,SCREEN)) for a in (-.7,.02)]; p.box(-1.35,-.72,0,.62,0,.87,WALNUT); p.box(.68,1.35,0,.62,0,.87,WALNUT); p.box(-1.35,1.35,0,.32,1.6,2.4,WALNUT); p.done(.005)
rug(9.95,11.9,6.6,9.2,z2,JUTE,(OCHRE,NAVY)); sofa(10.95,9.75,z2,S_,1.95,SAGEF,(RUST,OCHRE),.9); chest(9.52,8.3,z2,E_,1.7,.5,.42,1,0); [random.sample(ARTC,4) for _ in range(3)]; photo(9.52,8.3,z2+1.86,1.35,.90,E_,"photo-alpine-lake",OAKW)
p=Part("beanbag",11.5,8.55,z2); p.soft(-.36,.36,-.36,.36,0,.5,OCHRE,.85); p.done(0); table(10.75,8.35,z2,0,.75,.75,.38,None,True)
# decks
[outdoor_chair(x,y,z2,q) for x,y,q in ((-10.7,-3.4,160),(-7.5,-2.3,170),(-6.1,-2.3,190),(7.2,-2.5,170),(8.7,-2.5,190),(13.4,3.6,-90))]; table(-6.8,-3.5,z2,0,.6,.6,.4,TEAK,True); table(7.95,-3.5,z2,0,.6,.6,.4,TEAK,True); table(-.4,-2.85,z2,0,2.8,.95,.74,TEAK); [chair(-1.4+.68*i,y,z2,q,LINEN,TEAK) for i in range(4) for y,q in ((-3.55,N_),(-2.15,S_))]; [pot(x,y,z2,1.5) for x,y in ((-3.4,-.45),(3.95,-.5),(14.0,-4.0),(12.6,5.9),(-9.0,-.5))]
[(rnd(0,1),rnd(0,1),rnd(0,1),rnd(0,1)) for _ in range(26)]; after=random.getstate(); random.seed(43); p=Part("fire pit",-12.9,5.0,z2)
for j in range(3):                                       # ring of split stone, laid like the walls
    for i in range(16):
        a=(i+.5*(j%2))*math.pi/8; b=a+math.pi/8-.018; r=.70+rnd(-.012,.012); p.add([(q*math.cos(t),q*math.sin(t),z) for z in (.135*j,.135*j+.128) for q,t in ((.53,a),(r,a),(r,b),(.53,b))],HEX,STONE)
[p.add([(q*math.cos(t),q*math.sin(t),z) for z in (.405,.455) for q,t in ((.50,a),(.745,a),(.745,(a+b)/2),(.745,b),(.50,b),(.50,(a+b)/2))],[(5,4,3,2,1,0),(6,7,8,9,10,11)]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],PAVE) for a,b in [(i*math.pi/5,(i+1)*math.pi/5-.012) for i in range(10)]]
p.cyl(0,0,.0,.34,.535,RUBBER,n=40); p.done(.006); firebed(-12.9,5.0,z2+.34,.80,.80,.85,0,"pit",34); random.setstate(after)
p=Part("outdoor kitchen",-9.4,6.75,z2,W_); p.box(-.55,.55,0,.62,0,.88,STONE); p.box(-.58,.58,-.02,.66,.88,.93,PAVE); p.box(.04,.53,.08,.58,.93,1.09,BSTEEL); p.soft(.045,.525,.10,.565,.98,1.33,BSTEEL,.42,n=26,k=10); p.box(.05,.52,.09,.575,1.085,1.095,BLACK); [knob(p,q,.58,1.01,.020) for q in (.12,.22,.32,.42)]; p.tube((.10,.635,1.17),(.47,.635,1.17),.011,BSTEEL,n=12); [p.tube((q,.55,1.17),(q,.635,1.17),.007,BSTEEL,n=8) for q in (.14,.43)]; p.disc(.285,.568,1.245,.026,.008,BLACK,n=20); p.soft(-.55,.0,.04,.60,.72,1.42,clay3,.92,n=28,k=16); p.disc(-.275,.575,1.03,.15,.035,BLACK); [p.box(-.275+.185*math.cos(t)-.035,-.275+.185*math.cos(t)+.035,.55,.645,1.02+.185*math.sin(t)-.035,1.02+.185*math.sin(t)+.035,PAVE) for t in [math.pi*i/8 for i in range(9)]]; p.tube((-.275,.25,1.36),(-.275,.25,1.85),.055,BLACK,n=12); p.done(.004); glow(-10.4,7.0,z2+1.1,4,.06); after=random.getstate(); random.seed(44); firebed(-9.4-.60,6.75-.275,z2+.945,.26,.14,.20,90,"oven",0); random.setstate(after); [lounger(x,3.0,z2,S_) for x in (-11.2,-10.25)]
for (a,b) in ((-15.05,6.75),(-11.55,-4.25)): p=Part("light pole",a,b,z2); p.tube((0,0,-.3),(0,0,2.75),.035,TEAK,n=10); p.done(0)
festoon((-9.35,7.6,z2+2.95),(-15.05,6.75,z2+2.7),.45,11); festoon((-9.35,1.2,z2+2.95),(-15.05,6.75,z2+2.7),.6,14); festoon((-9.35,.1,z2+2.95),(-11.55,-4.25,z2+2.7),.35,9); woodstack(-9.95,5.75,z2,W_,.9,.75) if False else woodstack(-11.2,7.05,z2,S_,1.3,.8)
# ================= quiet garden outside the study (living room roof) =================
box("garden soffit",-11,-4.5,-1.6,8,c2,c2+.05,SOFFIT); box("garden roof edge",-11,-4.5,-1.6,8,c2+.05,z3-.02,ROOF); box("study garden gravel",-10.8,-4.5,-1.4,8,z3-.02,z3+.02,GRAVEL)
flat("garden boards",curve([(-4.5,2.0),(-4.5,5.2),(-6.2,5.0),(-7.4,4.2),(-9.0,3.6),(-9.9,1.8),(-9.4,-.2),(-7.6,-.6),(-6.0,.4)]),z3+.06,DECK,.05)
rail("study rail front",-10.85,-5.2,-1.45,-1.4,z3); rail("study rail left",-10.85,-10.8,-1.45,8,z3)
arc=[(-7.6+r*math.cos(t),1.4+r*math.sin(t)) for r,ts in ((1.5,range(0,11)),(1.98,range(10,-1,-1))) for t in [math.radians(40+12*q) for q in ts]]; flat("curved study bench",arc,z3+.48,WALNUT,.14); [box("bench foot",x-.15,x+.15,y-.15,y+.15,z3,z3+.34,BOULDER) for x,y in ((-6.4,2.65),(-7.8,3.1),(-9.1,2.2))]
cyl("water bowl",-8.1,-.95,z3,z3+.36,.26,clay2,.40); cyl("bowl water",-8.1,-.95,z3+.34,z3+.365,.36,POOL)
put(MAP[1],-9.3,5.6,z3,.9); put(MAP[0],-10.0,.0,z3,.62); put(MAP[0],-6.0,6.7,z3,.7)
for x,y,r in ((-8.2,5.9,.5),(-10.2,3.6,.4),(-5.4,-1.0,.3)): put(random.choice(ROCKS),x,y,z3-.05,r,.8)
for i in range(120):
    x=random.uniform(-10.7,-4.8); y=random.uniform(5.4,7.9) if i<42 else random.uniform(-1.3,7); x=x if i<42 else -10.5+random.uniform(-.15,.2); put(random.choice(FERNS+GRASS),x,y,z3,random.uniform(.35,.7))

# ================= the treehouse, across a rope bridge from the main deck =================
TX,TY=treehouse(18.4,-4.0,z2,ground); put(KINDS[2],TX,TY,ground(TX,TY)-.2,1.0); fallenlog(17.0,1.6,ground(17,1.6)-.1,24,3.6,.33)
# ================= level 3: study, bedroom, bath =================
x0,x1,y0,y1=L3; BAY=(-.05,5.85,-1.2); rz=lambda y: top+.95*(8-y)/9.2                # roof lifts toward the view
box("L3 floor A",x0,1.68,y0,y1,c2,z3,FLOOR); box("L3 floor B",2.82,x1,y0,y1,c2,z3,FLOOR); box("L3 floor C",1.68,2.82,y0,3.3,c2,z3,FLOOR); box("L3 floor D",1.68,2.82,6.83,y1,c2,z3,FLOOR); box("bay floor",BAY[0],BAY[1],BAY[2],0,c2,z3,FLOOR); box("bay soffit",BAY[0],BAY[1],BAY[2],0,c2-.03,c2,SOFFIT)
[box("L3 back",a,b,y1-.2,y1,c,top,WOOD) for a,b,c in ((x0,-1.42,z3),(-.47,x1,z3),(-1.42,-.47,z3+2.05))]
gx("study windows",-3.8,-.05,.05,z3,rz(0)-.25,3,{0:"left",2:"right"}); gx("bedroom windows",.1,5.7,BAY[2]+.06,z3,rz(BAY[2])-.25,3,{0:"left",2:"right"}); gx("bath windows",5.85,x1,.05,z3,rz(0)-.25,4,{0:"left",3:"right"})
def wedge(x,ya,yb,m,z=None): z=z3 if z is None else z; mesh("side wall",[(x-.06,ya,z),(x+.06,ya,z),(x+.06,yb,z),(x-.06,yb,z),(x-.06,ya,rz(ya)-.25),(x+.06,ya,rz(ya)-.25),(x+.06,yb,rz(yb)-.25),(x-.06,yb,rz(yb)-.25)],HEX,m)
wedge(BAY[0],BAY[2],0,WOOD); wedge(BAY[1],BAY[2],0,WOOD)
wedge(x1-.06,0,.3,WOOD); wedge(x1-.06,.3,2.0,GLASS); wedge(x1-.06,2.0,3.4,GLASS,z3+2.2); wedge(x1-.06,3.4,y1,WOOD); [box("bath frame",x1-.14,x1+.02,y-.05,y+.05,z3,rz(y)-.25,WALNUT) for y in (.3,2.0,3.4)]
wy(0,0,y1,z3,top,(4.4,)); wy(5.85,0,y1,z3,top,(1.2,6.15)); wx(0,5.85,3.24,z3,top,(.84,5.2),WOOD); wy(2.88,3.24,y1,z3,top)
# dressing room: between the bedroom and the bath, with its own skylight
wardrobe(2.95,5.52,z3,E_,4.3,2.42,.56,["long","fold","double","fold","long"]); wardrobe(5.78,4.95,z3,W_,1.2,2.42,.52,["double"]); chest(4.65,7.79,z3,S_,1.9,.86,.46,4,0); p=Part("dressing mirror",4.65,7.79,z3,S_); p.box(-.62,.62,0,.03,1.02,2.1,WALNUT); p.box(-.59,.59,.03,.033,1.05,2.07,MIRROR); p.done(0); lamp(5.35,7.55,z3+.885,.42,.12)
p=Part("dressing bench",4.4,5.55,z3); p.box(-.21,.21,-.6,.6,.30,.35,WALNUT); p.soft(-.21,.21,-.6,.6,.34,.46,LEATHER,.2); [p.tube((a,b,.3),(a*1.1,b*1.03,0),.016,WALNUT,.011) for a in (-.16,.16) for b in (-.52,.52)]; p.done(.003); rug(3.75,5.05,4.3,6.9,z3,CREAM,(CHAR,RUST),9); glow(4.4,5.5,z3+2.3,20,.25)
[random.sample(ARTC,4) for _ in range(1)]; painting(.07,6.2,z3+1.6,.95,.684,E_,"sunrise",8); pot(.42,7.4,z3,1.2); glow(.8,5.4,z3+2.3,12,.2)
box("bath stone floor",5.92,10.38,.1,7.78,z3,z3+.015,PAVE)
box("shower stone",8.2,10.3,7.5,7.78,z3,top,STONE); box("shower glass",8.2,8.24,5.6,7.5,z3,z3+2.2,GLASS); box("shower glass",8.24,9.5,5.6,5.64,z3,z3+2.2,GLASS)
box("hot tub deck",x1,16,0,6.8,z3-.25,z3-.01,DECK); rail("tub rail front",x1,16,0,.05,z3); rail("tub rail side",15.95,16,0,6.8,z3); box("privacy screen",x1,16,6.7,6.8,z3,z3+1.9,WOOD)
for y in (.5,5.0): box("deck post",14.9,15.15,y,y+.25,ground(15,y)-.5,z3-.25,WALNUT); box("post footing",14.75,15.3,y-.15,y+.4,ground(15,y)-1,ground(15,y)+.5,BOULDER)
cyl("hot tub",13.55,1.75,z3-.01,z3+.7,1.25,WOOD,n=40); cyl("hot tub water",13.55,1.75,z3+.65,z3+.72,1.12,TUBW); box("deck bench",11.0,13.3,6.1,6.6,z3,z3+.45,WALNUT); sauna(13.7,15.9,4.25,6.66,z3)
cyl("plunge barrel",11.55,.85,z3-.01,z3+.95,.52,WOOD,.56,n=30); cyl("plunge water",11.55,.85,z3+.90,z3+.965,.48,TUBW); [cyl("barrel hoop",11.55,.85,z3+q,z3+q+.04,.545,ROOF,.548) for q in (.18,.72)]; pot(11.1,5.7,z3,1.1); [glow(x,.35,z3+.25,3,.05) for x in (11.0,15.6)]; [glow(x,y,2.2,7,.08) for x,y in ((-13.2,-1.2),(-16.6,-1.6),(-17.4,2.4),(-14.4,.9))]


wedge(x0+.06,4.9,y1,WOOD); gy("study garden windows",x0+.05,1.3,3.7,z3,z3+2.62,2,{1:"left"}); wedge(x0+.06,1.3,3.7,WOOD,z3+2.6); wedge(x0+.06,3.7,4.9,WOOD,z3+2.2); [box("garden door frame",x0-.03,x0+.15,y-.05,y+.05,z3,z3+2.24,TEAK) for y in (3.72,4.88)]
XS=[(-3.25,-1.45),(1.1,2.9),(3.6,4.9),(7.6,9.4)]; ya,yb=5.35,6.95; SU,SV,SA,SB=1.25,4.6,.75,2.75                       # roof with four skylights: study, stair, dressing room, shower
def roofpart(nm,X0,X1,Ya,Yb,off,th,m): slope(nm,X0,X1,Ya,Yb,rz(Ya)+off,rz(Yb)+off,th,m)
for nm,off,th,m,e in (("L3 roof",.16,.2,ROOF,0),("L3 soffit",-.04,.05,SOFFIT,.1)):
    roofpart(nm,-6.3+e,12.5-e,-3.9+e,SA,off,th,m); roofpart(nm,-6.3+e,12.5-e,SB,ya,off,th,m); roofpart(nm,-6.3+e,SU,SA,SB,off,th,m); roofpart(nm,SV,12.5-e,SA,SB,off,th,m); roofpart(nm,-6.3+e,12.5-e,yb,9.0-e,off,th,m); a=-6.3+e
    for u,v in XS: roofpart(nm,a,u,ya,yb,off,th,m); a=v
    roofpart(nm,a,12.5-e,ya,yb,off,th,m)
for u,v in XS: roofpart("roof skylight",u-.05,v+.05,ya-.05,yb+.05,.24,.03,GLASS); [slope("skylight curb",a,b,c,e_,rz(c)+.22,rz(e_)+.22,.36,WALNUT) for a,b,c,e_ in ((u-.06,u,ya-.06,yb+.06),(v,v+.06,ya-.06,yb+.06),(u,v,ya-.06,ya),(u,v,yb,yb+.06))]
roofpart("star window",SU-.05,SV+.05,SA-.05,SB+.05,.24,.03,GLASS); [slope("skylight curb",a,b,c,e_,rz(c)+.22,rz(e_)+.22,.36,WALNUT) for a,b,c,e_ in ((SU-.06,SU,SA-.06,SB+.06),(SV,SV+.06,SA-.06,SB+.06),(SU,SV,SA-.06,SA),(SU,SV,SB,SB+.06))]
for i in range(9): x=-5.6+2.17*i; slope("roof beam",x-.09,x+.09,-4.2,8.3,rz(-4.2)-.08,rz(8.3)-.08,.24,BEAM)
# bedroom: the bed faces the three windows, books run under the window seat
rug(.6,5.3,-.45,2.6,z3,CREAM,(RUST,CHAR,CHAR),10); bed(2.9,1.96,z3,S_,2.0,2.1,LINEN,RUST,True)
p=Part("window seat library",2.9,-1.08,z3); p.box(-2.75,2.75,0,.02,0,.40,WALNUT); p.box(-2.75,2.75,0,.44,.40,.44,WALNUT); [p.box(-2.75+.55*i-.012,-2.75+.55*i+.012,0,.42,0,.40,WALNUT) for i in range(11)]; [(p.box(-2.73+.55*i,-2.22+.55*i,.42,.436,.02,.385,OAKW),p.box(-2.55+.55*i,-2.40+.55*i,.436,.448,.31,.322,BRASS)) for i in range(10)]; p.soft(-2.72,2.72,0,.44,.44,.54,CREAM,.16); p.soft(-2.6,-2.15,.0,.16,.52,.92,OCHRE,.45); p.soft(2.15,2.6,.0,.16,.52,.92,NAVY,.45); p.done(.003)
for x in (1.45,4.35): p=Part("nightstand",x,2.92,z3); p.box(-.26,.26,-.2,.24,.28,.50,WALNUT); [p.tube((a,b,.28),(a*1.08,b,0),.016,WALNUT,.011) for a in (-.21,.21) for b in (-.15,.18)]; p.box(-.24,-.02,-.12,.05,.50,.53,SPINES[1]); p.box(-.23,-.04,-.11,.04,.53,.555,SPINES[2]); p.done(.004); artlamp(x+.06,2.97,z3+.50,.46,.16)
chest(.07,1.35,z3,E_,1.9,.78,.45,3); [random.sample(ARTC,4) for _ in range(1)]; painting(.07,1.35,z3+1.62,1.12,.768,E_,"tahoe",5); pot(5.42,.42,z3,1.05,FIG_[0]); [curtain(-.98,a,b,z3+.56,z3+2.75,LINEN,'y') if False else curtain(-.98,a,b,z3+.56,z3+2.75,LINEN) for a,b in ((.02,.42),(5.38,5.78))]; glow(2.9,1.5,z3+2.3,16,.4)
# study + library
[random.sample(ARTC,4) for _ in range(1)]; photo(-.07,6.1,z3+1.6,1.5,1.0,W_,"photo-tunnel-view",light=7); pot(-.40,5.12,z3,.85)
library(-2.825,7.78,z3,S_,2.75,2.45,.5,1); rug(-3.75,-.55,1.6,6.6,z3,JUTE,(RUST,NAVY,CHAR),14); eames(-3.4,5.75,z3,-50,True); floorlamp(-3.95,6.45,z3,-60); woodstack(-3.72,1.72,z3,E_,.6,.55)
p=Part("desk",-2.15,2.35,z3,S_); p.box(-1.05,1.05,-.42,.42,.71,.76,WALNUT); p.box(-1.0,-.52,-.38,.38,.36,.71,WALNUT); [p.box(-.99,-.53,-.392,-.38,.38+.165*j,.53+.165*j,TEAK) for j in range(2)]; [p.tube((sg*.92,q*.34,.71 if sg>0 else .36),(sg*.99,q*.39,0),.022,WALNUT,.013) for sg in (-1,1) for q in (-1,1)]
p.box(.42,.72,-.2,.18,.76,.768,PAPER); p.box(.5,.72,.22,.38,.76,.80,SPINES[0]); p.box(.51,.71,.23,.37,.80,.835,SPINES[2]); p.cyl(-.42,-.05,.76,.85,.038,clay3); speaker(p,.92,.30,.76,.26,.16,.17); p.done(.004); lamp(-1.35,2.1,z3+.76,.44,.12) if False else artlamp(-2.92,2.22,z3+.76,.46,.17); chair(-2.15,3.08,z3,S_,LEATHER)
# the wall beside the desk: two tall bookcases, a low one between them, and the painting above it
keep=random.getstate(); random.seed(21); [library(-.07,y,z3,W_,1.0,2.42,0,None,.30) for y in (.74,3.26)]; library(-.07,2.0,z3,W_,1.49,.82,0,None,.30)
painting(-.07,2.0,z3+1.60,1.14,.758,W_,"yosemite")
p=Part("low shelf things",-.07,2.0,z3+.82,W_); [p.box(.30+.012*i,.58-.014*i,.06+.01*i,.25,.030*i,.030*i+.028,SPINES[(1,4,2)[i]]) for i in range(3)]; p.soft(-.60,-.46,.08,.22,0,.17,clay3,.85); p.soft(-.42,-.33,.11,.20,0,.09,plainc,.8); p.cyl(.44,.15,.088,.10,.035,BRASS); p.soft(.395,.485,.105,.195,.10,.19,BRASS,1); p.done(.002); random.setstate(keep)
# bath
tub(8.1,1.25,z3,0,1.9,.92,.62); p=Part("tub filler",8.1,1.25,z3); p.tube((0,.62,0),(0,.62,.95),.016,BRASS); p.tube((0,.62,.95),(0,.35,.92),.013,BRASS); p.box(-.55,-.25,-.5,.5,.63,.655,TEAK); p.box(-.5,-.33,-.1,.12,.655,.68,SPINES[0]); p.done(.004)
vanity(6.2,4.1,z3,E_,2.9,2); wx(5.91,8.2,6.78,z3,top,(6.62,)); box("wall",8.13,8.2,6.72,7.8,z3,top,PLASTER); toilet(7.80,7.30,z3,W_); pot(10.0,3.55,z3,1.1); pot(6.3,.55,z3,1.3); stool(9.45,1.5,z3,.42); p=Part("shower head",9.3,7.5,z3,S_); p.tube((0,.0,2.15),(0,.42,2.15),.012,BRASS); p.cyl(0,.42,2.10,2.14,.14,BRASS); p.box(-.9,.9,0,.36,.40,.46,TEAK); p.done(.003); rug(7.2,9.0,1.95,2.75,z3+.012,LINEN)
p=Part("towel ladder",10.38,5.25,z3,W_); [p.tube((a,.40,0),(a,.04,1.9),.018,TEAK) for a in (-.25,.25)]; [p.tube((-.25,.40-.36*q/1.9,q),(.25,.40-.36*q/1.9,q),.013,TEAK) for q in (.4,.8,1.2,1.6)]; p.box(-.2,.2,.13,.17,.72,1.22,LINEN); p.done(.002)
# ================= landscape =================
def busy(x,y): return (-3.3<x<.3 and 7.4<y<10.35) or (17.9<x<23.1 and -4.6<y<.9) or (1.8<x<12.8 and 7.5<y<11.2) or (-21<x<16.2 and -4.6<y<8.3) or ((-4.6<x<4.7 and -15.8<y<-3) or (4.6<x<13 and -12.6<y<-3)) or (x>12 and abs(y-road(x)[0])<3.6) or (12<x<18.5 and -5.8<y<-3.4)
for i in range(46):                                                    # boulders settle the slope where the wall used to be
    x,y=random.uniform(-22.5,-9.6),random.uniform(7.4,12.5)
    if min(math.hypot(x-a,y-b) for a,b in hillstream)<.8: continue
    r=random.uniform(.35,1.15); put(random.choice(ROCKS),x,y,ground(x,y)-r*.25,r,random.uniform(.6,.95))
for x,y,r in ((-21.6,-3.6,1.2),(-19.4,-4.1,.9),(-17.4,-4.0,.7),(-15.6,-3.9,1.0),(-11.4,-4.2,.7),(-22.4,1,.9),(15.6,-3.0,.8),(15.0,8.6,1.2),(17,4,1.0),(18.6,-4.6,.8),(-15.5,-9.5,1.2),(-9,-10.8,.9)): put(random.choice(ROCKS),x,y,ground(x,y)-r*.2,r,.8)
logs_=((-24.5,11.5,18,6.5,.42),(-7.5,13.8,-12,5.2,.34),(6.5,16.5,8,7,.45),(-13.6,-7.6,-28,3.4,.27),(-22.8,-6.0,35,4.2,.3)); wet=lambda x,y: min(math.hypot(x-a,y-b) for a,b in hillstream)<.6 or min(math.hypot(x-a,y-b) for a,b in stream)<.75
def grow(lib,x,y,s_,dz=-.03): put(random.choice(lib),x,y,ground(x,y)+dz,s_)
def patch(x,y,k): return noise.noise(Vector((x*.21+k*9,y*.21,k)))
y=-46                                                     # meadow grass, laid like turf: close near the house, coarser far down the hill
while y<8:
    st_=.80 if y>-26 else 1.25; x=-34
    while x<36:
        u,v=x+rnd(-.4,.4)*st_,y+rnd(-.4,.4)*st_; m_=meadowness(u,v); x+=st_
        if busy(u,v) or wet(u,v) or m_<.30+rnd(-.15,.15): continue
        g_=dry(u,v)+rnd(-.12,.12); grow(MEADOW[:3] if g_>.10 else MEADOW[3:] if g_<-.10 else MEADOW,u,v,rnd(.8,1.2)*(1 if st_<1 else 1.5))
    y+=st_
for i in range(5200):
    x,y=rnd(-36,34),rnd(-32,30); m_=meadowness(x,y)
    if busy(x,y) or wet(x,y): continue
    if m_>.4:                                              # drifts of flowers, not a sprinkling
        if patch(x,y,1)>.30 and random.random()<.75: grow([LUPINE],x,y,rnd(.8,1.25))
        elif patch(x,y,2)>.32 and random.random()<.8: grow([POP],x,y,rnd(.8,1.3))
        elif patch(x,y,3)>.42 and y>-16: grow([IRIS],x,y,rnd(.8,1.2))
        elif random.random()<.05: grow(GRASS,x,y,rnd(.6,1.1))
        elif patch(x,y,4)>.40 and random.random()<.10: grow([COYOTE,CEAN,SAGEB],x,y,rnd(.6,1.15))
    elif patch(x,y,5)>-.18 and random.random()<(.75 if -26<x<24 and y<17 else .4): grow(FERNS,x,y,rnd(.6,1.25))
    elif random.random()<.07: grow([TOYON,MANZB,CEAN,COYOTE],x,y,rnd(.6,1.1))
    elif random.random()<.25: grow(LOWGRASS,x,y,rnd(.7,1.2))
for i in range(2600):
    x,y=rnd(-27,25),rnd(7,24) if random.random()<.62 else rnd(-17,24)
    if busy(x,y) or wet(x,y) or meadowness(x,y)>.35 or noise.noise(Vector((x*.16,y*.16,4)))<-.12: continue
    grow(SORREL,x,y,rnd(.8,1.5),-.01)
for x,y,a,l,r in logs_: fallenlog(x,y,ground(x,y)-.12,a,l,r); [grow(FERNS,x+math.cos(math.radians(a))*q+rnd(-.3,.3),y+math.sin(math.radians(a))*q+rnd(-.6,.6),rnd(.5,.9)) for q in (-l*.4,-l*.1,l*.25,l*.45)]
# planting that softens every place where a wall meets the ground: (from, to, how many, which)
for (xa,ya),(xb,yb),n,lib in (((-11.4,-3.75),(-5.4,-3.75),22,FERNS+[IRIS]),((4.9,-12.75),(12.3,-12.75),20,[SAGEB,CEAN,POP,LUPINE]+GRASS+MEADOW),((5.4,-13.7),(13.2,-13.9),22,[POP,LUPINE,COYOTE]+GRASS+MEADOW),((12.8,-12.4),(17.5,-12.2),14,MEADOW+GRASS+[POP]),((12.3,-3.5),(17.8,-3.4),18,FERNS+LOWGRASS+[IRIS]),((14.8,-3.8),(14.9,-.2),10,FERNS),((18.3,-5.1),(29,-5.4),26,MEADOW+[LUPINE,POP,IRIS]+GRASS),((18.0,-12.6),(30,-13.2),30,MEADOW+GRASS+[LUPINE,COYOTE]),((-20.9,-4.6),(-12.2,-5.3),26,FERNS+REEDS+[IRIS]),((-21.3,-2.2),(-21.6,3.5),14,FERNS+REEDS),((-4.1,-15.75),(4.4,-15.75),20,GRASS+MEADOW+[POP,LUPINE]),((-4.15,-12.4),(-4.2,-15.2),7,FERNS+GRASS),((4.6,-12.9),(4.6,-15.2),7,GRASS+[SAGEB]),((-3.75,-12.3),(-3.7,-4.6),14,FERNS+[IRIS]+LOWGRASS),((12.5,6.6),(12.8,.4),10,FERNS),((12.6,10.4),(2.4,11.2),14,FERNS+SORREL),((2.0,8.6),(2.0,10.6),5,FERNS),((-4.3,8.5),(-9.2,8.6),10,FERNS),((-3.2,10.9),(.2,10.9),8,FERNS+SORREL),((-3.4,8.4),(-3.4,10.4),4,FERNS)):
    for i in range(n): t_=(i+rnd(.1,.9))/n; x,y=xa+(xb-xa)*t_+rnd(-.15,.15),ya+(yb-ya)*t_+rnd(-.2,.2); wet(x,y) or grow(lib,x,y,rnd(.55,1.0))
for x,y,r in ((12.9,-12.7,.7),(13.6,-13.3,.45),(9.6,-13.6,.75),(8.9,-16.4,.6),(5.6,-16.6,.5),(18.3,-5.7,.55),(18.0,-4.3,.6),(14.9,-.8,.5),(-5.0,-4.3,.4),(-4.4,-14.6,.6),(4.9,-15.5,.55),(-11.2,-4.9,.45),(17.6,-12.7,.5)): put(random.choice(ROCKS),x,y,ground(x,y)-r*.25,r,.8)
for lib,x,y,s_ in ((OAKS[1],-25.5,-9,1.05),(OAKS[0],-9.5,-13.5,.72),(MAP[1],-16.2,-7.4,1.0),(OAKS[1],27.5,-1.5,.95),(MAP[0],-11.2,10.2,.95),(MADRONE[0],16.3,-17.5,.72),(MADRONE[1],-23,-17.5,.85),(MADRONE[0],-27.5,1.5,.9),(OAKS[0],-31,-22,1.1),(OAKS[1],31,-19,1.1),(LAURELS[0],25.5,5.5,.8),(LAURELS[1],-30,7,.85),(OAKS[0],36,-30,1.2),(LAURELS[0],-35,-12,1.0),(MADRONE[1],33,-10,1.0),(OAKS[0],-14,-31,.8),(OAKS[1],22,-37,1.0)): put(lib,x,y,ground(x,y)-.05,s_)
spots=[(TX,TY)]
def tree(x,y,s=None,force=False):
    if not force:
        if -27<x<22 and -48<y<15: return
        if x>8 and abs(y-road(max(x,12))[0])<5.5: return
        if -50<y<-12 and abs(x+3)<24+(-y-12)*.45: return
        if x<0 and -42<y<8 and x>-42: return
        if 0<x<38 and -32<y<4: return
        if any((x-a)**2+(y-b)**2<(17 if noise.noise(Vector((x*.05,y*.05,1)))<.1 else 7) for a,b in spots): return
    spots.append((x,y)); put(random.choice(KINDS),x,y,ground(x,y)-.1,s or random.uniform(.72,1.12))
for x,y,s in ((-13.5,15.5,1),(1.5,12.5,1.05),(8.5,14,.9),(18.5,10.5,.95),(-25,9.5,.9)): tree(x,y,s,True)     # a few redwoods close to the house
for _ in range(1000): tree(random.uniform(-66,66),random.uniform(-78,62))

rooms.furnish(ground,stepz,road,rz)
set_grain(sc.collection.all_objects)
# ================= light =================
sun=bpy.data.lights.new("sun",'SUN'); sun.energy=5.2; sun.angle=.012; sun.color=(1,.87,.70); so=bpy.data.objects.new("sun",sun); sc.collection.objects.link(so)
def aim(v): so.rotation_euler=(-Vector(v)).to_track_quat('-Z','Y').to_euler()
DAY=(-.68,-.70,.66); aim(DAY); w=bpy.data.worlds.new("sky"); sc.world=w; w.use_nodes=True; nt=w.node_tree
bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); sky=nt.nodes.new("ShaderNodeTexSky"); sky.sky_type='MULTIPLE_SCATTERING'; sky.sun_disc=False; sky.aerosol_density=1.6
def setsky(el,strength): sky.sun_elevation=math.radians(el); sky.sun_rotation=math.radians(224); bg.inputs[1].default_value=strength
nt.links.new(sky.outputs[0],bg.inputs[0]); setsky(30,.30)
pano=nt.nodes.new("ShaderNodeTexEnvironment"); pano.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"valley-360.exr")); pano.interpolation='Cubic'; pm=nt.nodes.new("ShaderNodeMapping"); pm.inputs['Rotation'].default_value=(0,0,-math.pi/2); nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs['Generated'],pm.inputs[0]); nt.links.new(pm.outputs[0],pano.inputs[0])
bg2=nt.nodes.new("ShaderNodeBackground"); nt.links.new(pano.outputs[0],bg2.inputs[0]); lp=nt.nodes.new("ShaderNodeLightPath"); swap=nt.nodes.new("ShaderNodeMixShader"); wo=next(n for n in nt.nodes if n.type=='OUTPUT_WORLD')
nt.links.new(lp.outputs["Is Diffuse Ray"],swap.inputs[0]); nt.links.new(bg2.outputs[0],swap.inputs[1]); nt.links.new(bg.outputs[0],swap.inputs[2]); nt.links.new(swap.outputs[0],wo.inputs[0])
def outlook(k,tint=(1,1,1)): bg2.inputs[1].default_value=k; nt.links.new(pano.outputs[0],bg2.inputs[0])
outlook(1)
for x,y,z,e in ((-7,3.5,5.9,14),(-1.2,5.5,5.9,14),(8,5.6,5.9,14),(5.7,8.0,5.9,14),(10.8,7.6,5.9,14),(3.2,9.0,5.9,8),(-2.2,5.2,8.9,16),(8,3.2,8.9,14),(8.6,6.6,8.6,8),(2.0,7.3,8.9,8),(-1,-5.0,-1.2,14),(1.8,-10,-1.1,10),(8,-8,-1,30)): glow(x,y,z,e,.3)
LAMPS=LIGHTS

# ================= cameras =================
views={ # name: (camera, target, lens)
 "01-front":((-8,-41,6.5),(-.5,0,3.0),28), "02-front-left":((-33,-23,10.5),(-4.5,0,3.0),31), "03-natural-pool":((-20.6,-7.5,6.6),(-12.5,5.5,4.0),21),
 "04-garden-entry":((-4.8,-17.5,3.6),(3.2,-4,2.4),24), "05-garage-side":((31,-22,4.5),(8,-3,2.2),30), "06-study-garden":((-4.9,4.75,8.35),(-9.2,.6,7.3),17),
 "07-bedroom":((3.0,3.05,8.05),(2.85,-3,7.75),15), "08-study":((-.75,6.9,8.55),(-3.4,.4,7.75),17), "40-study-shelves":((-3.45,4.35,8.4),(-.1,1.75,7.85),17), "41-painting":((-1.75,2.0,8.4),(-.07,2.0,8.27),26), "09-living":((1.0,6.4,5.0),(-8,1.2,4.2),17),
 "10-bath":((7.15,5.35,8.45),(9.0,.4,7.6),16), "11-mudroom":((3.05,-3.2,1.75),(6.0,1.4,1.1),15), "12-workshop":((1.2,-3.1,1.8),(-4,1.2,1.1),16), "22-stairs-from-entry":((4.7,-2.9,1.65),(2.2,3.6,1.75),19), "23-stairs-main-floor":((-.9,.75,4.75),(2.7,5.2,4.55),18), "24-dressing-room":((5.0,3.42,8.45),(3.75,7.2,7.75),15), "25-family-bath":((4.25,6.55,4.85),(6.5,9.4,4.0),14), "26-bunk-nook":((.5,-7.6,-1.8),(-.9,-2.0,-2.35),19), "27-basement-bath":((3.10,-1.55,-1.7),(4.3,-3.5,-2.5),13), "28-stair-hall":((3.45,7.2,1.65),(2.35,1.0,1.1),17), "30-kids-shelf":((4.75,5.15,4.75),(7.0,6.25,4.05),16), "29-stairs-top":((.65,7.35,8.45),(2.5,3.6,6.4),16), "13-dusk":((-33,-23,10.5),(-4.5,0,3.0),31), "14-from-above":((-6,-26,42),(-3,-1,1),30),
 "31-treehouse":((27.5,-14.5,3.6),(19.3,-2.2,3.7),30), "32-treehouse-inside":((19.55,-1.25,4.85),(21.2,-3.3,4.15),14), "33-sauna-hot-tub":((10.95,2.0,8.45),(15.1,4.2,7.55),16), "34-star-window":((2.9,2.45,7.85),(2.9,-.9,9.3),13), "35-net-lounge":((9.0,-.7,5.0),(12.2,-3.6,3.1),20), "36-evening-pool":((-20.6,-7.5,6.6),(-12.5,5.5,4.0),21), "37-spring-wall":((3.2,3.6,1.7),(3.42,7.5,1.05),24), "38-evening-treehouse":((27.5,-14.5,3.6),(19.3,-2.2,3.7),30), "39-evening-living":((1.0,6.4,5.0),(-8,1.2,4.2),17),
 "15-kid-bedroom":((5.25,4.2,4.85),(6.9,.2,4.1),16), "16-kids-lounge":((11.8,6.45,4.75),(10.1,10,4.1),16),
 "17-hobby-room":((2.7,-4.5,-1.7),(-1.0,-10.2,-2.5),16), "18-hobby-music":((-2.6,-7.0,-1.7),(3.2,-9.6,-2.4),17), "19-living-records":((-8.7,.5,4.85),(-5.7,7.7,4.45),18), "20-hobby-from-outside":((-10.5,-25,-2.6),(0,-9,-.6),30), "21-dj-corner":((1.0,-7.0,-1.7),(2.3,-11.2,-2.35),19),
 "42-wine-cellar":((3.25,.42,-1.75),(6.4,.35,-2.25),17), "43-hidden-nook":((-.75,8.15,8.35),(-2.2,9.7,7.6),13), "44-toilet-room":((6.55,5.3,8.4),(7.4,7.6,7.6),18), "45-fire-from-garden":((-8.3,3.0,8.35),(-5.4,.5,7.5),19), "46-garage":((5.2,-4.6,-1.75),(8.6,-9.6,-2.7),17), "47-woodie":((16.6,-13.6,-1.9),(21.6,-8.8,-2.7),30), "48-guitars":((1.0,-7.0,-2.0),(3.7,-7.0,-2.0),19), "49-workshop-door":((1.15,-1.35,1.65),(-4.5,.4,1.35),15), "50-kid-one":((4.4,.9,4.85),(7.0,3.6,4.9),15), "51-lounge":((11.9,6.5,4.75),(9.6,9.2,4.0),17), "52-secret-door":((-3.6,4.4,8.4),(-1.2,7.7,7.9),20)}
for n,(loc,tgt,lens) in views.items():
    c=bpy.data.cameras.new(n); c.lens=lens; c.clip_start=.05; c.clip_end=1500; o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sc.camera=bpy.data.objects["01-front"]
sc.render.engine='CYCLES'; sc.cycles.samples=20 if DRAFT else 128; sc.cycles.use_adaptive_sampling=True; sc.cycles.adaptive_threshold=.015; sc.cycles.use_denoising=True; sc.cycles.max_bounces=9; sc.cycles.transparent_max_bounces=24
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for dv in p.devices: dv.use=dv.type=='METAL'
sc.cycles.device='GPU'; sc.render.resolution_x,sc.render.resolution_y=(800,450) if DRAFT else (1920,1080); sc.render.use_persistent_data=True
sc.view_settings.look='AgX - Medium High Contrast'
sq=lambda r:(r[1]-r[0])*(r[3]-r[2])*10.7639
A=[sq(L1)+sq((1.6,4.0,2.0,7.65)),sq(L2)+10*2.5*10.7639,sq(L3)+5.9*1.2*10.7639]; print("AREA sqft L1-L3",[round(a) for a in A],"total",round(sum(A)),"basement rooms",round((6.65*8+4.4*2.1+1.35*5.8+2.05*2.3)*10.7639),"garage",round(8.2*8*10.7639),"redwoods",len(spots))
want=lambda n: not ONLY or any(n.startswith(q) for q in ONLY)
if want("01") or "blend" in ONLY: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"redwood-house-v8.blend"))
def shoot(n):
    t=time.time(); sc.camera=bpy.data.objects[n]; sc.render.filepath=os.path.join(OUT,n+".png"); bpy.ops.render.render(write_still=True); print("OK",n,round(time.time()-t,1),"s",flush=True)
INSIDE=("07","08","09","10","11","12","15","16","17","18","19","21","22","23","24","25","26","27","28","29","30","32","34","37","39","40","41","42","43","44","46","48","49","50","51","52"); EXPO={"42":2.0,"43":2.0,"44":1.8,"46":1.9,"48":1.9,"49":2.0,"50":1.6,"51":2.2,"52":1.8,"40":1.75,"41":1.5,"32":1.5,"34":1.2,"37":2.4,"39":.9,"30":2.2,"22":2.4,"23":1.7,"24":2.1,"25":2.1,"26":2.0,"27":2.2,"28":2.4,"29":1.9,"07":1.45,"08":1.8,"09":1.6,"10":1.8,"11":2.8,"12":2.3,"15":1.2,"16":2.4,"17":1.9,"18":1.8,"19":1.35,"21":1.9}
for n in views:
    if not want(n): continue
    dusk=n[:2] in ("13","20","36","38","39"); inside=n[:2] in INSIDE
    sc.view_settings.look='AgX - Base Contrast' if inside else 'AgX - Medium High Contrast'; sc.view_settings.exposure=EXPO.get(n[:2],1.1) if inside else (1.05 if dusk else .5)
    for l in LAMPS: l.energy=l["day"]*(3.6 if dusk else 1)
    outlook(.62 if inside else 1)                        # the eye sees less glare through a window than a camera does
    if dusk: pano.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"valley-dusk.exr")); sun.energy=.25; sun.color=(1,.50,.30); aim((-.9,-.6,.12)); setsky(-.5,1.6)
    shoot(n)
    if dusk: pano.image=bpy.data.images["valley-360.exr"]; sun.energy=5.2; sun.color=(1,.87,.70); aim(DAY); setsky(30,.30)

# ================= cutaway: slice the house open beside the stair and look at it square on =================
if want("S1"):
    t=time.time(); ys=[-20+.25*i for i in range(161)]; pr=[(2.79,y,min(ground(2.5,y),ground(3.0,y))) for y in ys]; earth=mesh("cut earth",[(x,y,-9) for x,y,_ in pr]+pr,[(i,i+1,len(pr)+i+1,len(pr)+i) for i in range(len(pr)-1)],GROUND)
    c=bpy.data.cameras.new("cut"); c.type='ORTHO'; c.ortho_scale=25; c.clip_start=40; c.clip_end=400; o=bpy.data.objects.new("cut",c); sc.collection.objects.link(o); o.location=(2.812+40,-1.6,3.0); o.rotation_euler=(math.radians(90),0,math.radians(90)); sc.camera=o
    nt.links.remove(wo.inputs[0].links[0]); nt.links.new(bg.outputs[0],wo.inputs[0]); k0=list(bg.inputs[0].links)[0]; frm=k0.from_socket; nt.links.remove(k0); bg.inputs[0].default_value=(.93,.95,1,1); bg.inputs[1].default_value=.9; ex=sc.view_settings.exposure; sc.view_settings.exposure=1.15; sc.view_settings.look='AgX - Base Contrast'; so.hide_render=True
    for l in LAMPS: l.energy=l["day"]*3.2
    sl=[q for q in sc.collection.objects if q.name.startswith("slat wall")]; [setattr(q,"hide_render",True) for q in sl]
    sc.render.filepath=os.path.join(OUT,"S1-stair-cutaway.png"); bpy.ops.render.render(write_still=True); print("OK S1-stair-cutaway",round(time.time()-t,1),"s",flush=True); bpy.data.objects.remove(earth); [setattr(q,"hide_render",False) for q in sl]; so.hide_render=False; nt.links.new(frm,bg.inputs[0]); sc.view_settings.exposure=ex; sc.view_settings.look='AgX - Medium High Contrast'
# ================= labelled floor plans: slice the model at each floor, top down =================
plans=[("P3-top-floor",z3+1.5,"TOP FLOOR",[("STUDY + LIBRARY",-2.4,4.35),("BEDROOM",3,.35),("BATH",8.9,4.2),("HOT TUB",13.5,1.7),("SAUNA",14.8,5.5),("QUIET GARDEN",-8,-.35),("DRESSING",4.4,5.9),("STAIR",2.25,5.0)]),
 ("P2-main-floor",z2+1.5,"MAIN FLOOR",[("LIVING",-7.0,3.7),("DINING",-1.1,3.15),("KITCHEN",-1.1,6.3),("KID 1",6.5,1.3),("KID 2",10.65,1.3),("HALL",6.6,5.6),("BATH",5.9,8.0),("LAUNDRY",8.75,7.3),("LOUNGE",10.8,6.8),("PANTRY",3.2,8.5),("STAIR",2.25,4.0),("NATURAL POOL",-16.5,.6),("WRAPAROUND DECK",2.8,-1.5),("FIRE PIT",-12.9,3.4),("NET",11.6,-2.9),("TREEHOUSE",20.8,-2.2)]),
 ("P1-entry-floor",1.5,"ENTRY FLOOR",[("WORKSHOP",-2,.5),("MUDROOM",4.5,-1.6),("SPRING",3.45,6.9),("GARDEN",7.6,-9.4),("POND",.2,-8.6),("STREAM",-7.5,-7.4)]),
 ("P0-hobby-garage",G+2.0,"HOBBY ROOM + GARAGE",[("GARAGE",7.9,-8.3),("STAIR",2.25,4.2),("BUNKS",-.8,-2.2),("BATH",4.1,-2.4),("CELLAR",4.9,.4),("DJ",2.3,-11.4),("TV",-1.6,-10.2),("GUITARS",2.45,-8.3),("PATIO",.2,-13.0),("DRIVEWAY",16.5,-8.4)])]
if any(want(p[0]) for p in plans):
    sc.render.use_persistent_data=False; so.hide_render=True; [nt.links.remove(k) for k in list(bg.inputs[0].links)]; nt.links.new(bg.outputs[0],wo.inputs[0]); bg.inputs[0].default_value=(1,.97,.93,1); bg.inputs[1].default_value=1.0; sc.view_settings.exposure=.1; sc.render.resolution_x,sc.render.resolution_y=1500,1000
    for l in LAMPS: l.energy=0
    c=bpy.data.cameras.new("plan"); c.type='ORTHO'; c.ortho_scale=39; c.clip_end=300; po=bpy.data.objects.new("plan",c); sc.collection.objects.link(po); po.location=(-2.5,-1.2,100); sc.camera=po
    for n,cut,title,labs in plans:
        for o in list(sc.collection.objects):
            if o.type!='MESH': continue
            if o.name.startswith(("redwood","person","ridge")): o.hide_render=True; continue
            if o.data.users>1 or o.scale.x!=1: o.hide_render=o.hide_render or o.location.z>cut or (o.name.startswith(("japanese","coast")) and False); continue
            zs=[v.co.z for v in o.data.vertices]
            if min(zs)>=cut-.02: o.hide_render=True
            elif max(zs)>cut:
                if o.name.startswith(("stair","bunks","wardrobe")):         # cut cleanly, so treads stay readable
                    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if min(v.co.z for v in f.verts)>cut-.03],context='FACES'); b.to_mesh(o.data); b.free()
                for v in o.data.vertices: v.co.z=min(v.co.z,cut)
                o.data.update()
        if not want(n): continue
        P0=n[:2]=='P0'; c.ortho_scale=30 if P0 else 39; po.location=(5.5,-7.2,100) if P0 else (-2.5,-1.2,100)
        made=[]
        for t,x,y,s in [(a,b,e,.5) for a,b,e in labs]+[(title,-8.7 if P0 else -21.2,-16.4 if P0 else -13.4,1.0 if P0 else 1.1)]:
            cu=bpy.data.curves.new("t",'FONT'); cu.body=t; cu.size=s; cu.align_x='LEFT' if s>.9 else 'CENTER'; cu.align_y='CENTER'; cu.materials.append(TEXT); o=bpy.data.objects.new("t",cu); sc.collection.objects.link(o); o.location=(x,y,cut+6.1); made.append(o)
            wd=len(t)*s*.36+.15; o2=box("plate",x-(.2 if s>.9 else wd),x+(wd*2 if s>.9 else wd),y-s*.62,y+s*.62,cut+5.9,cut+6.0,PAPER); made.append(o2)
        t0=time.time(); sc.render.filepath=os.path.join(OUT,n+".png"); bpy.ops.render.render(write_still=True); print("OK",n,round(time.time()-t0,1),"s",flush=True)
        for o in made: bpy.data.objects.remove(o)
