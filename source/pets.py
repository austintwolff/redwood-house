"""Things that belong to Queso the dog and Nemo the cat, and the small still lifes on the tables. Sizes here match walk/animals.js."""
import os
from details import *
from details import _uv
import random as _r
HOSTF = fabric("host chair tweed",(.40,.335,.290),(.265,.215,.185),420,.9,.10); FLEECE = fabric("white fleece",(.80,.77,.70),(.60,.565,.50),62,1.1,.10); SISAL = fabric("sisal",(.56,.44,.28),(.36,.27,.16),150,.9,0)
CREAMG = plain("cream glaze",(.74,.665,.53),.2,0,.6); THREAD = plain("pulled thread",(.60,.53,.47),.95); BEDF = fabric("dog bed canvas",(.30,.245,.175),(.20,.160,.110),300,.6,.18); BEDIN = fabric("dog bed fleece",(.62,.545,.43),(.44,.37,.28),70,1.0,.15); COFFEE = plain("coffee",(.045,.020,.009),.08); NUT = plain("walnut shell",(.34,.20,.10),.7); PINKT = plain("chewed rubber",(.50,.13,.09),.55)
def ringloop(a, b, n=36, e=.55): return [(a*math.copysign(abs(math.cos(q))**e,math.cos(q)),b*math.copysign(abs(math.sin(q))**e,math.sin(q))) for q in [2*math.pi*i/n for i in range(n)]]
def dogbed(x, y, z, ang):                                # a deep cushion in a padded wall that dips at the front so he can step in; front = +v
    p = Part("dog bed",x,y,z,ang); A,B = .42,.55; n = 48; path = ringloop(A,B,n); rb = _r.Random(4); rings = []
    p.soft(-A+.02,A-.02,-B+.02,B-.02,.0,.075,BEDF,.38,n=40,k=6); p.soft(-A+.09,A-.09,-B+.09,B-.09,.035,.108,BEDIN,.42,n=44,k=9)
    for i,(u,v) in enumerate(path):
        t = path[(i+1)%n]; q = path[i-1]; du,dv = t[0]-q[0],t[1]-q[1]; l = math.hypot(du,dv); o = (dv/l,-du/l); front = max(0,v/B)**6*max(0,1-abs(u/A)**2.2); h = .105*(1-.62*front)+.004*math.sin(i*1.9); w = .088+.004*math.sin(i*2.7); rings += [(u+o[0]*w*math.cos(a),v+o[1]*w*math.cos(a),.022+h+h*math.sin(a)*(1.0 if a < math.pi else 1.15)*(1+.035*math.sin(i*1.1+a*3))) for a in [2*math.pi*j/14 for j in range(14)]]
    p.add([(a,b,max(.004,c)) for a,b,c in rings],[(i*14+j,((i+1)%n)*14+j,((i+1)%n)*14+(j+1)%14,i*14+(j+1)%14) for i in range(n) for j in range(14)],BEDF,True)
    p.pipe([(a,b,.010) for a,b in ringloop(A+.040,B+.040,n)+[ringloop(A+.040,B+.040,n)[0]]],.007,LEATHER,n=6)
    b0,b1,c0 = -.105,.105,B+.0935; decal4(p,"tagq",(b1,c0,.028),(b0,c0,.028),(b0,c0-.006,.083),(b1,c0-.006,.083)); p.done(0)
def petbowl(p, u, v, m, inside, r=.115, h=.068):
    p.lathe(u,v,.008,[(0,.002),(r*1.12,0),(r*1.10,.010),(r*.96,h-.006),(r*.94,h),(r*.88,h-.002),(r*.80,.014),(0,.012)],m,40)
    if inside == "water": p.lathe(u,v,.008,[(0,h*.70),(r*.865,h*.70)],POOLISH,40)
    else:
        rb = _r.Random(9)
        for i in range(70): a = i*2.39996; d = r*.74*math.sqrt(i/70); q = .010; w,k = u+d*math.cos(a),v+d*math.sin(a); e = .034+rb.uniform(0,.012)+.010*(1-d/r); p.soft(w-q,w+q,k-q,k+q,e,e+.013,(TEAK,NUT,LEATHER)[i%3],.9,(rb.uniform(-30,30),k,e),6,3)
POOLISH = plain("water in a bowl",(.33,.36,.34),.03,0,1)
def dogbowls(x, y, z, ang):
    p = Part("rug dog bowls",x,y,z,ang); p.soft(-.33,.33,-.19,.19,.0,.009,CHAR,.16,n=24,k=3); petbowl(p,-.155,0,CREAMG,"water"); petbowl(p,.155,0,ROBIN,"food"); f = _uv("queso"); R_ = .1245; n = 10; pts = []; uv = []
    for i in range(n+1): a = math.pi/2+(.62-1.24*i/n); pts += [(-.155+R_*1.012*math.cos(a),R_*1.012*math.sin(a),.020),(-.155+R_*.925*math.cos(a),R_*.925*math.sin(a),.066)]
    skin(p,pts,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],DECAL,True,[[f(1-i/n,0),f(1-i/n,1),f(1-(i+1)/n,1),f(1-(i+1)/n,0)] for i in range(n)])
    q = [(rx,ry) for rx,ry in ((-.285,.21),(-.02,.235),(.03,-.215))]; [p.lathe(a,b,.0005,[(0,.0016),(.010+.004*i,.0012),(.013+.004*i,0)],POOLISH,14) for i,(a,b) in enumerate(q)]; p.done(0)
def hostchair(x, y, z, ang, seed):                       # upholstered dining chair; front = +v. The outside of the back has met the cat
    rb = _r.Random(seed); p = Part("host chair",x,y,z,ang)
    [p.tube((sg*.205,.31,.36),(sg*.225,.345,0),.021,WALNUT,.012,12) for sg in (-1,1)]; [p.tube((sg*.205,-.125,.36),(sg*.215,-.215,0),.021,WALNUT,.012,12) for sg in (-1,1)]; p.box(-.225,.225,-.13,.335,.335,.372,WALNUT)
    p.soft(-.262,.262,-.115,.375,.365,.505,HOSTF,.26,None,44,10,HOSTF); hs = []
    A,H0,H1 = .262,.33,.850; n = 40; prof = []                                                   # the back: a slab with a rounded top, padded both sides
    for j in range(17):
        t = j/16; h = H0+(H1-H0)*t; w = A*(1-.035*t)*(1 if t < .90 else max(.02,1-((t-.90)/.10)**2.4*.16)); d = .043*(1 if t < .93 else math.sqrt(max(.0,1-((t-.93)/.07)**2))); c = -.142-.0*t; prof.append((h,w,d,c))
    for h,w,d,c in prof: hs += [(u*w,c+v*max(d,.002)*(1+.10*math.cos(u*1.5)),h) for u,v in ringloop(1,1,n,.34)]
    p.add(hs,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(16) for i in range(n)]+[tuple(16*n+i for i in range(n))[::-1],tuple(range(n))],HOSTF,True)
    for sg in (-1,1): p.pipe([(u*A*.945,-.142+sg*.0365,h) for u,h in [(-1,.36),(-1,.55),(-.985,.74),(-.955,.805),(-.90,.836),(-.70,.846),(0,.848),(.70,.846),(.90,.836),(.955,.805),(.985,.74),(1,.55),(1,.36)]],.0048,HOSTF,n=6)
    for i in range(34):                                  # pulled loops and loose ends where the claws catch
        u = rb.choice((-1,1))*(.06+.16*rb.random()) if i%3 else rb.uniform(-.2,.2); h = .838-abs(rb.gauss(0,.055)); l = rb.uniform(.006,.020); v = -.1885; a = rb.uniform(-1,1)
        if i%2: p.pipe([(u-l*.5,v,h),(u-l*.45+a*.003,v-l*.55,h+l*.3),(u+a*.004,v-l*.85,h-l*.1),(u+l*.45,v-l*.5,h-l*.5),(u+l*.5,v,h-l*.55)],.0009,THREAD,n=4)
        else: p.pipe([(u,v,h),(u+a*.004,v-.006,h-.006),(u+a*.008,v-.007,h-.016-l),(u+a*.013,v-.004,h-.030-l*2)],.0009,THREAD,.0005,n=4)
    p.done(0)
def perch(x, y, z, h=.535):                              # Nemo's window seat: two pale wooden arms and a fleece sling, against the glass at -y
    p = Part("cat perch",x,y,z,S_); A,B = .33,.175                                               # v runs toward the glass
    for sg in (-1,1): p.box(sg*A-.016,sg*A+.016,-B,B+.05,h-.055,h-.008,OAKW); p.tube((sg*A,B+.03,h-.05),(sg*A,B+.045,h-.40),.012,OAKW,n=10); p.tube((sg*A,-B*.55,h-.05),(sg*A,B+.045,h-.40),.010,OAKW,n=10); p.box(sg*A-.022,sg*A+.022,B+.035,B+.058,h-.47,h+.05,OAKW); [p.disc(sg*A,-B-.004,h-.031,.006,.004,BRASS)]
    [p.tube((-A,v,h-.03),(A,v,h-.03),.011,OAKW,n=10) for v in (-B+.03,B-.01)]
    n,m = 22,14; dip = lambda a,b: -.030*(1-a*a)*(1-b*b)+.004*noise.noise(Vector((a*4+9,b*3,1))); top_ = [(a*(A-.024),b*B-(0 if b > -.99 else .010),h+dip(a,b)) for b in [-1+2*j/m for j in range(m+1)] for a in [-1+2*i/n for i in range(n+1)]]; k = (n+1)*(m+1)
    p.add(top_+[(a,b,c-.022) for a,b,c in top_],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(m) for i in range(n)]+[(k+j*(n+1)+i,k+(j+1)*(n+1)+i,k+(j+1)*(n+1)+i+1,k+j*(n+1)+i+1) for j in range(m) for i in range(n)]+[(i,k+i,k+i+1,i+1) for i in range(n)]+[(m*(n+1)+i,m*(n+1)+i+1,k+m*(n+1)+i+1,k+m*(n+1)+i) for i in range(n)],FLEECE,True)
    e = -B-.012; flap = [(a*(A-.028),e-.006*math.sin(t*3.1)-.002*math.sin(a*9),h-.004-.105*t+.010*math.sin(a*7)*t) for t in (0,.25,.5,.75,1) for a in [-1+2*i/n for i in range(n+1)]]; p.add(flap+[(a,b+.010,c) for a,b,c in flap],[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(4) for i in range(n)]+[(5*(n+1)+j*(n+1)+i,5*(n+1)+j*(n+1)+i+1,5*(n+1)+(j+1)*(n+1)+i+1,5*(n+1)+(j+1)*(n+1)+i) for j in range(4) for i in range(n)],FLEECE,True)
    w = e-.0125; decal4(p,"nemo",(-.075,w,h-.082),(.075,w,h-.082),(.075,w,h-.022),(-.075,w,h-.022)); p.done(0)
def scratchpost(x, y, z):                                # bought with high hopes
    p = Part("scratching post",x,y,z,20); p.box(-.20,.20,-.20,.20,0,.035,OAKW); [p.soft(-.19,.19,-.19,.19,.03,.045,FLEECE,.12,n=20,k=3)]; rows = 44; p.lathe(0,0,.04,[(0,0)]+[(.052+.0045*abs(math.sin(math.pi*i/2)),.62*i/(rows*2)) for i in range(rows*2+1)]+[(0,.62)],SISAL,24); p.lathe(0,0,.66,[(0,0),(.085,0),(.092,.012),(.088,.026),(0,.030)],OAKW,28); p.pipe([(.0,.0,.655),(.082,.02,.655),(.095,.024,.60),(.094,.024,.44)],.0018,JUTE,n=5); p.soft(.066,.122,-.004,.052,.385,.441,TOMATO,1,n=16,k=6); decal(p,"nemo",-.05,.05,.2005,.006,.032) if False else None; p.done(0)
def toys(x, y, z):
    p = Part("toy basket",x,y,z); rb = _r.Random(12); R_,H = .165,.20; w = 28
    for j in range(9): h = H*j/8; q = R_*(.84+.16*(j/8)**.7); p.pipe([((q+.006*(1 if (i+j)%2 else -1))*math.cos(2*math.pi*i/w),(q+.006*(1 if (i+j)%2 else -1))*math.sin(2*math.pi*i/w),.012+h) for i in range(w+1)],.0115,JUTE,n=6)
    p.lathe(0,0,0,[(0,.004),(R_*.80,.004),(R_*.80,.03),(0,.03)],JUTE); p.soft(-.12,.12,-.12,.12,.05,.15,RUST,.9)
    ball_ = lambda a,b,c,r,m: p.soft(a-r,a+r,b-r,b+r,c-r,c+r,m,1,n=20,k=7); ball_(-.06,.05,.19,.052,TOMATO); ball_(.075,.045,.185,.040,ROBIN); ball_(.0,-.075,.19,.046,BUTTER); knot(p,(.05,-.03,.235),(-.08,-.09,.255),.013); p.done(0)
def knot(p, a, b, r):                                    # a cotton tug rope with a knot and a frayed tassel at each end
    a,b = Vector(a),Vector(b); d = b-a; s = d.cross(Vector((0,0,1))).normalized(); up = s.cross(d).normalized(); L = d.length; rb = _r.Random(int(L*999))
    for k in range(3): p.pipe([tuple(a+d*t+s*(r*.62*math.cos(t*L*95+k*2.094)+L*.10*math.sin(t*3.14))+up*r*.62*math.sin(t*L*95+k*2.094)) for t in [i/40 for i in range(41)]],r*.62,(IVORY,NAVY,TOMATO)[k],n=7)
    for e,sg in ((a,-1),(b,1)):
        q = r*1.9; p.soft(e.x-q,e.x+q,e.y-q,e.y+q,e.z-q*.9,e.z+q*.9,IVORY,1,n=16,k=6)
        for i in range(12): o = s*rb.uniform(-1,1)+up*rb.uniform(-.6,.4); g = d.normalized()*sg; p.pipe([tuple(e+g*q*.6),tuple(e+g*(q+r*1.6)+o*r*.9),tuple(e+g*(q+r*3.4)+o*r*2.0-Vector((0,0,min(.6*r,e.z*.5))))],r*.17,(IVORY,NAVY,TOMATO)[i%3],n=4)
def loose(x, y, z):                                      # what he has left lying about
    p = Part("rug loose toys",x,y,z,35); knot(p,(-.15,0,.022),(.15,.05,.022),.0145)
    q = lambda u,v,a: (.52+u*math.cos(a)-v*math.sin(a),-.42+u*math.sin(a)+v*math.cos(a)); n = 24; out = [((.055+.006*math.cos(2*t))*0+(.050*math.cos(t) if abs(math.cos(t)) < .5 else 0),0) for t in ()]
    bone = Part("rug chew bone",x+.62,y-.18,z,-28); bone.pipe([(-.055,0,.018),(-.02,0,.0165),(.02,0,.0165),(.055,0,.018)],.0125,IVORY,n=12); [bone.soft(sg*.066-.019,sg*.066+.019,v-.019,v+.019,.001,.037,IVORY,1,n=16,k=6) for sg in (-1,1) for v in (-.015,.015)]; bone.done(0); p.done(0)
    s = Part("rug slipper",x-.30,y+.62,z,-140); m = 20; prof = [(0,.034),(.06,.040),(.13,.036),(.20,.043),(.26,.040),(.285,.020)]; s.add([(b*1.0*sg,a,h) for h in (0,.014) for a,b in prof for sg in (-1,1)],[(2*i+12*k,2*i+1+12*k,2*i+3+12*k,2*i+2+12*k) for i in range(5) for k in (0,1)]+[(2*i+e,2*i+2+e,2*i+14+e,2*i+12+e) for i in range(5) for e in (0,1)]+[(0,1,13,12),(10,11,23,22)],LEATHER,False)
    cap = []; J = 9
    for a,b,h in ((.120,.037,.050),(.155,.040,.056),(.20,.044,.052),(.245,.042,.042),(.278,.028,.028),(.290,.010,.014)): cap += [(b*math.cos(math.pi*j/(J-1)),a,.012+h*math.sin(math.pi*j/(J-1))) for j in range(J)]
    s.add(cap+[(u*.90,v,max(.012,w-.004)) for u,v,w in cap],[(i*J+j,i*J+j+1,(i+1)*J+j+1,(i+1)*J+j) for i in range(5) for j in range(J-1)]+[(54+i*J+j,54+(i+1)*J+j,54+(i+1)*J+j+1,54+i*J+j+1) for i in range(5) for j in range(J-1)],LEATHER,True); s.soft(-.030,.030,.02,.25,.012,.020,FLEECE,.4,n=20,k=3); [s.pipe([(sg*.03+.004*i,.13-.01*i,.055),(sg*.03+.008*i,.112-.012*i,.062),(sg*.03+.010*i,.100-.010*i,.052)],.0011,THREAD,n=4) for sg in (-1,1) for i in range(3)]; s.done(0)
def leash(x, y, z, ang):                                 # by the front door, on its own hook
    p = Part("dog lead",x,y,z,ang)
    for k,(o,dp) in enumerate(((.0,.62),(.016,.50))): p.pipe(curve([(-.010+o,.10,.012),(-.055+o,.085,-.16),(-.050+o,.075,-dp*.72),(.0+o,.075,-dp),(.050+o,.08,-dp*.72),(.045+o,.088,-.16),(.012+o,.10,.012)],False,5),.0062,LEATHER,n=6)
    p.pipe(curve([(.030,.10,-.01),(.075,.10,-.20),(.070,.095,-.40),(.074,.095,-.52)],False,4),.0062,LEATHER,n=6); p.lathe(.074,.095,-.585,[(0,0),(.009,.004),(.009,.050),(.005,.066),(0,.068)],BRASS,12); p.pipe([(.074+.013*math.cos(a),.095,-.600+.017*math.sin(a)) for a in [math.pi*2*i/12 for i in range(13)]],.0026,BRASS,n=6); p.done(0)
def cupof(p, u, v, z, m, ang=0, full=True):
    p.lathe(u,v,z,[(0,.002),(.030,0),(.037,.006),(.0405,.030),(.0405,.084),(.0390,.088),(.0368,.084),(.0360,.020),(0,.012)],m,30); c,s = math.cos(ang),math.sin(ang); p.pipe([(u+c*d,v+s*d,z+h) for d,h in ((.038,.072),(.052,.074),(.064,.062),(.066,.046),(.060,.030),(.049,.022),(.037,.024))],.0055,m,n=8)
    if full: p.lathe(u,v,z,[(0,.070),(.0366,.070)],COFFEE,30)
def specs(p, u, v, z, ang):                              # reading glasses, folded open
    c,s = math.cos(ang),math.sin(ang); q = lambda a,b,h: (u+a*c-b*s,v+a*s+b*c,z+h)
    for sg in (-1,1): p.pipe([q(sg*.033+.026*math.cos(a),0,.022+.020*math.sin(a)) for a in [2*math.pi*i/20 for i in range(21)]],.0021,BAKE,n=6); p.pipe([q(sg*.059,0,.030),q(sg*.064,.02,.030),q(sg*.062,.10,.012),q(sg*.058,.125,.004)],.0019,BAKE,n=6)
    p.pipe([q(-.008,0,.028),q(0,-.002,.032),q(.008,0,.028)],.0019,BAKE,n=6)
def coffeetable(x, y, z):                                # Sunday morning
    p = Part("coffee table things",x,y,z); p.cyl(.03,.20,0,.005,.049,CORK); cupof(p,.03,.20,.005,SEAFOAM,.8)
    for i,(w,h,t,k,a) in enumerate(((.215,.285,.030,1,8),(.19,.25,.024,8,-5),(.165,.225,.021,4,14))): bookflat(p,-.35,-.02,(0,.030,.054)[i],w,h,t,SPINES[k],a)
    specs(p,-.35,-.05,.075,.5); p.lathe(.30,-.04,0,[(0,.002),(.045,0),(.060,.012),(.110,.040),(.135,.062),(.131,.066),(.104,.046),(.055,.022),(0,.018)],clay3,40); rb = _r.Random(3)
    for i in range(9): a = i*2.4; d = .052*math.sqrt(i/9)*1.35; r = .0165+.002*rb.random(); u,v = .30+d*math.cos(a),-.04+d*math.sin(a); h = .030+.10*d+(.026 if i < 3 else 0); p.soft(u-r,u+r,v-r*.88,v+r*.88,h,h+r*1.75,NUT,1,(rb.uniform(-40,40),v,h+r),12,5)
    p.pipe([(.335,-.115,.071),(.355,-.10,.073),(.40,-.02,.070),(.42,.02,.067)],.004,BSTEEL,n=6); p.pipe([(.350,-.128,.071),(.368,-.11,.073),(.408,-.028,.070),(.425,.012,.067)],.004,BSTEEL,n=6)
    n = 9; pg = []                                       # a magazine left open, its pages lifting a little
    for i in range(n): t = -1+2*i/(n-1); pg += [(-.05+.0+t*.205,.115+t*.02,.003+.013*math.exp(-(t*3.4)**2)*0+.011*abs(t)**.5*(1-abs(t))*2.2+.002),(-.05-.02+t*.205,.115+.265+t*.02,.003+.011*abs(t)**.5*(1-abs(t))*2.2+.002)]
    pg = [(a-.20,b-.02,c) for a,b,c in pg]; f = _uv("news"); skin(p,pg,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)],DECAL,True,[[f(1-i/(n-1),1),f(1-(i+1)/(n-1),1),f(1-(i+1)/(n-1),0),f(1-i/(n-1),0)] for i in range(n-1)]); p.done(0)
def fruitbowl(x, y, z):
    p = Part("table things",x,y,z); p.lathe(0,0,0,[(0,.003),(.070,0),(.074,.010),(.066,.020),(.130,.045),(.185,.092),(.196,.128),(.190,.130),(.176,.094),(.120,.056),(0,.040)],clay3,48); rb = _r.Random(8)
    for i,(a,d,h,r,m) in enumerate(((.3,.085,.060,.040,OCHRE),(1.7,.090,.062,.042,ORANGE),(3.0,.085,.060,.040,APPLE),(4.3,.090,.060,.041,ORANGE),(5.4,.088,.062,.039,APPLE),(.9,.020,.108,.041,ORANGE),(3.6,.040,.112,.039,APPLE))):
        u,v = d*math.cos(a),d*math.sin(a); r_ = r; p.lathe(u,v,h,[(0,.010 if m is APPLE else .003),(r_*.35,.001),(r_*.75,r_*.28),(r_,r_*.90),(r_*.90,r_*1.48),(r_*.50,r_*1.84),(r_*.16,r_*(1.74 if m is APPLE else 1.90)),(0,r_*(1.60 if m is APPLE else 1.88))],m,22)
        if m is APPLE: p.tube((u,v,h+r_*1.60),(u+.006,v+.003,h+r_*2.08),.0015,BARKB,n=5)
    p.done(0)
ORANGE = plain("orange peel",(.74,.27,.025),.45); APPLE = plain("apple skin",(.40,.035,.025),.25,0,.4); BARKB = plain("stem",(.10,.06,.03),.9)
def animals(where):                                      # Queso and Nemo standing still, for the Blender file. In the walkthrough they move
    import json, numpy as np; here = os.path.join(os.path.dirname(os.path.abspath(__file__)),"walk","beasts")
    for n,(x,y,z,ang) in where.items():
        j = json.load(open(os.path.join(here,n+".json"))); b = open(os.path.join(here,n+".bin"),"rb").read(); g = lambda k,t: np.frombuffer(b,t,j[k][1],j[k][0])
        for part,p_,i_ in (("coat","pos","idx"),("details","hpos","hidx")):
            v = g(p_,np.float32).reshape(-1,3); f = g(i_,np.uint16).reshape(-1,3).astype(int); me = bpy.data.meshes.new(f"{n} {part}"); me.from_pydata(v.tolist(),[],f.tolist()); me.polygons.foreach_set("use_smooth",[True]*len(f)); m = bpy.data.materials.new(f"{n} {part}"); m.use_nodes = True; N = m.node_tree.nodes; sh = N["Principled BSDF"]; sh.inputs["Roughness"].default_value = .85 if part == "coat" else .3
            if part == "coat":
                uv = g("uv",np.uint16).reshape(-1,2)/65535; l = me.uv_layers.new(name="UVMap"); l.data.foreach_set("uv",(uv[f.ravel()]*[1,-1]+[0,1]).astype(np.float32).ravel()); im = N.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(os.path.join(here,n+".jpg")); im.image.pack(); m.node_tree.links.new(im.outputs[0],sh.inputs["Base Color"])
            else:
                c = g("hcol",np.uint8).reshape(-1,4)/255; a = me.color_attributes.new("tint","FLOAT_COLOR","POINT"); a.data.foreach_set("color",np.concatenate([c[:,:3],np.ones((len(c),1))],1).astype(np.float32).ravel()); t = N.new("ShaderNodeVertexColor"); t.layer_name = "tint"; m.node_tree.links.new(t.outputs[0],sh.inputs["Base Color"])
            me.materials.append(m); o = bpy.data.objects.new(f"{n} {part}",me); o.location = (x,y,z); o.rotation_euler = (0,0,math.radians(ang)); bpy.context.scene.collection.objects.link(o)
