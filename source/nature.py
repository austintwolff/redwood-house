"""What grows in Marin: coast redwoods, live oak, madrone, bay laurel, sword fern, bunch grass, lupine, poppies. Everything is generated.
Each plant is built once from bent cards (small flat pieces with leaves drawn on them) and planted many times. Blender uses the cards for shadows; the walkthrough draws the leaves."""
import kit; from kit import *
WEBP = {}                                                # plant mesh -> the arrays the walkthrough needs
CELL_ = {"redwood":(0,0,2,1),"frond":(2,0,2,1),"oak":(0,1,1,1),"laurel":(1,1,1,1),"maple":(2,1,1,1),"small":(3,1,1,1),"gold":(0,2,1,1),"green":(1,2,1,1),"reed":(2,2,1,1),"sorrel":(3,2,1,1),"lupine":(0,3,1,1),"poppy":(1,3,1,1),"ceanothus":(2,3,1,1),"iris":(3,3,1,1)}   # column, row, width, height on a 4 x 4 sheet
V3 = Vector
class Plant:
    def __init__(s, name, mat, bark=None): s.name,s.mat,s.bark = name,mat,bark or BARK; s.p,s.n,s.c,s.u,s.q = [],[],[],[],[]; s.bv,s.bf,s.lv,s.lf = [],[],[],[]
    def quad(s, pts, uv, cell, nor, col, keep=.62):       # pts, uv, nor: four each (or one normal)
        k = len(s.p); x,y,w,h = CELL_[cell]; e = .012; nor = nor if isinstance(nor,list) else [nor]*4
        for p_,(a,b),n_ in zip(pts,uv,nor): s.p.append(tuple(p_)); s.n.append(tuple(n_)); s.c.append(col if not isinstance(col,list) else col[len(s.p)-1-k]); s.u.append(((x+e+(w-2*e)*a)/4,(y+e+(h-2*e)*b)/4))
        s.q.append((k,k+1,k+2,k+3)); m = sum((V3(p_) for p_ in pts),V3())/4; b = len(s.lv); s.lv += [tuple(m+(V3(p_)-m)*keep) for p_ in pts]; s.lf.append((b,b+1,b+2,b+3))
    def card(s, c, up, side, cell, nor, col, keep=.62):   # up and side are half sizes
        c,up,side = V3(c),V3(up),V3(side); s.quad([c-up-side,c-up+side,c+up+side,c+up-side],[(0,1),(1,1),(1,0),(0,0)],cell,nor,col,keep)
    def strip(s, pts, side, widths, cell, nors, cols, keep=.5):   # a bent ribbon along pts; the picture's left edge is the root
        n = len(pts)-1
        for i in range(n): a,b = V3(pts[i]),V3(pts[i+1]); sa,sb = V3(side)*widths[i],V3(side)*widths[i+1]; s.quad([a-sa,b-sb,b+sb,a+sa],[(i/n,1),((i+1)/n,1),((i+1)/n,0),(i/n,0)],cell,[nors[i],nors[i+1],nors[i+1],nors[i]],[cols[i],cols[i+1],cols[i+1],cols[i]],keep)
    def limb(s, pts, r0, r1, n=8, col=(.22,.13,.08), flare=0):
        k = len(s.p); b = len(s.bv); m = len(pts); a_ = None; P_ = [V3(p) for p in pts]
        for i,p in enumerate(P_):
            d = (P_[min(i+1,m-1)]-P_[max(i-1,0)]).normalized(); a_ = d.orthogonal().normalized() if a_ is None else (a_-d*a_.dot(d)).normalized(); b_ = d.cross(a_); t = i/(m-1); r = r0+(r1-r0)*t**.8+flare*r0*math.exp(-t*m*1.4)
            for j in range(n): q = 2*math.pi*j/n; o = a_*math.cos(q)+b_*math.sin(q); w = r*(1+.09*math.sin(q*3+i)+.05*math.sin(q*5-i*2)); s.p.append(tuple(p+o*w)); s.n.append(tuple(o)); s.c.append(col); s.u.append((-1.,-1.)); s.bv.append(tuple(p+o*w))
        for i in range(m-1):
            for j in range(n): f = (i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j); s.q.append(tuple(k+v for v in f)); s.bf.append(tuple(b+v for v in f))
    def done(s, trunk=0, keep_out=0, reach=0, sway=.012, lo=None):
        v = s.bv+s.lv; f = s.bf+[tuple(len(s.bv)+i for i in q) for q in s.lf]; me = proto(s.name,v,f,[s.bark,s.mat],[0]*len(s.bf)+[1]*len(s.lf)); WEBP[me] = dict(p=s.p,n=s.n,c=s.c,u=s.u,q=s.q,trunk=trunk,reach=reach,sway=sway,h=max(q[2] for q in s.p),lo=lo); return me
def mul(c, k): return tuple(max(0,min(1,q*k)) for q in c)
def mixc(a, b, t): return tuple(x+(y-x)*t for x,y in zip(a,b))

# ------------------------------------------------------------------ coast redwood: straight fluted trunk, ragged narrow crown, boughs that hang
def redwood(h, seed):
    r_ = random.Random(seed); R = r_.uniform; s = Plant("tree redwood",kit.NEEDLE); lo = Plant("lo",kit.NEEDLE); ph = R(0,9); lean = (R(-.012,.012),R(-.012,.012)); base_ = R(.26,.42)
    axis = lambda z: V3((lean[0]*z*z/h+.0035*h*math.sin(z/h*5+ph),lean[1]*z*z/h+.0035*h*math.cos(z/h*4+ph),z))
    n = 28; hs = [-.05,-.012,0,.012,.028,.05,.09,.15,.24,.36,.5,.65,.8,.92,.985]; tv = []
    for z in hs:
        t = max(0,z); r = h*(.0165*(1-t)**.80+.0165*math.exp(-t*40)+.0004); a_ = axis(z*h)
        for i in range(n): a = 2*math.pi*i/n; k = 1+(.10*math.exp(-t*16)+.035)*math.sin(a*6+ph+t*7)+.045*math.sin(a*11-t*14)+.10*math.exp(-t*30)*math.sin(a*3+ph*2); tv.append((a_.x+r*k*math.cos(a),a_.y+r*k*math.sin(a),z*h))
    tf = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(hs)-1) for i in range(n)]; s.bv += tv; s.bf += tf
    def bough(z, a, L, q, dead=False):
        c,q_ = math.cos(a),math.sin(a); o = axis(z)+V3((c,q_,0))*h*.012*(1-q); rise = -.10+.62*q**1.5+R(-.08,.10); droop = (.34+.30*(1-q))*R(.75,1.2); f = lambda t: o+V3((c*L*t,q_*L*t,L*(rise*t-droop*t*t))); side = V3((-q_,c,0)); out = V3((c,q_,.55)).normalized()
        s.limb([f(0),f(.4),f(.8)],.010*L+.010,.004,5,(.16,.085,.055))
        if dead: return
        tone = (.72+.42*q+R(-.10,.14)); hue = R(0,1); ci = mixc((.050,.082,.040),(.070,.094,.038),hue); co_ = mixc((.092,.142,.060),(.132,.168,.066),hue)
        W = min(1.05,.16+L*.24); pts = [f(t) for t in (.10,.42,.74,1.04)]; no = [(out*.55+V3((0,0,.75))).normalized(),(out*.7+V3((0,0,.6))).normalized(),out,(out-V3((0,0,.12))).normalized()]; cs = [mul(ci,tone*.42),mul(ci,tone*.85),mul(co_,tone*.95),mul(co_,tone*1.15)]
        for tl in (.30,-.52): s.strip(pts,(side*math.cos(tl)+V3((0,0,math.sin(tl)))),[W*.85,W,W*.92,W*.5],"redwood",no,cs)
        for i in range(int(L*1.15)):                      # smaller sprays hanging off the bough
            t = R(.30,.95); sg = 1 if i%2 else -1; p = f(t); d = (side*sg*R(.5,.95)+V3((c,q_,0))*R(.3,.8)+V3((0,0,R(-.75,-.18)))).normalized(); l = R(.45,.85)*min(1.5,L*.42); w2 = d.cross(V3((0,0,1))).normalized(); no2 = (out*.6+V3((0,0,.5))+side*sg*.4).normalized(); s.strip([p,p+d*l*.55,p+d*l+V3((0,0,-l*.18))],w2,[l*.30,l*.40,l*.22],"redwood",[no2]*3,[mul(ci,tone*.7),mul(co_,tone*.9),mul(co_,tone*1.12)])
        lo.strip([f(.05),f(.5),f(1.06)],(side*.92+V3((0,0,.40))),[W*1.15,W*1.35,W*.7],"redwood",[no[0],no[1],no[3]],[mul(ci,tone*.5),mul(co_,tone*.8),mul(co_,tone*1.1)])
        if r_.random() < .5: lo.strip([f(.05),f(.55),f(1.0)],(side*.80-V3((0,0,.60))),[W,W*1.2,W*.6],"redwood",[no[0],no[1],no[3]],[mul(ci,tone*.5),mul(co_,tone*.8),mul(co_,tone*1.05)])
    cnt = int(h*10.5); az = R(0,6)
    for b in range(cnt):
        q = (b/cnt)**.88; z = h*(base_+(.992-base_)*q); az += 2.39996+R(-.55,.55); gap = noise.noise(V3((math.cos(az)*1.1+ph,math.sin(az)*1.1,z*.16)))
        if gap < -.24 and q < .93: continue
        prof = (.30+.70*min(1,q/.16))*(1-q)**.66*.098+.010; L = h*prof*R(.50,1.28)*(1+.75*gap); bough(z,az,max(.35,L),q)
    for i in range(int(h*.32)): bough(h*R(.10,base_+.03),R(0,6.28),R(.5,1.7),0,True)              # dead stubs below the crown
    for i in range(7): bough(h*R(base_*.55,base_),R(0,6.28),h*R(.018,.045),.05)                     # a few stray green boughs low down
    for i in range(5):                                    # soft leading shoot
        a = i*1.26; t_ = axis(h*.985); s.strip([t_,t_+V3((.10*math.cos(a),.10*math.sin(a),h*.018)),t_+V3((.22*math.cos(a),.22*math.sin(a),h*.034))],(-math.sin(a)*.6,math.cos(a)*.6,.4),[.22,.26,.05],"redwood",[V3((0,0,1))]*3,[(.12,.17,.06)]*3)
    if r_.random() < .8:                                  # sprouts round the foot, as coast redwoods do
        for i in range(9): a = R(0,6.28); d = h*.030; o = V3((d*math.cos(a),d*math.sin(a),0)); l = R(.6,1.5); s.strip([o,o+V3((.25*math.cos(a)*l,.25*math.sin(a)*l,l*.65)),o+V3((.62*math.cos(a)*l,.62*math.sin(a)*l,l))],(-math.sin(a),math.cos(a),0),[.22*l,.34*l,.12*l],"redwood",[V3((math.cos(a)*.5,math.sin(a)*.5,.8))]*3,[(.09,.13,.05),(.15,.20,.07),(.19,.23,.08)])
    me = s.done(h*.030,0,0,.010); d = WEBP[me]; d["kind"] = "redwood"; d["tv"],d["tf"] = tv,tf; d["lo"] = dict(p=lo.p,n=lo.n,c=lo.c,u=lo.u,q=lo.q); return me

# ------------------------------------------------------------------ branching trees: limbs that fork and wander, leaves in clumps at the ends
def broadleaf(name, mat, seed, h, spread, r0, cell, tint, size, per=9, stems=1, first=.28, up=.45, bark=(.25,.22,.19), depth=4, wob=.35, lichen=0, squash=.62):
    r_ = random.Random(seed); R = r_.uniform; s = Plant("tree "+name,mat); tips = []
    def grow(p, d, L, r, k):
        n = 4; pts = [p]; q = V3(p); d = V3(d)
        for i in range(n): d = (d+V3((R(-wob,wob),R(-wob,wob),R(-wob*.5,wob*.5)+.05*(k > 0)))).normalized(); q = q+d*L/n; pts.append(q.copy())
        r1 = r*(.62 if k < depth else .3); s.limb(pts,r,r1,12 if k == 0 else 8 if k < 3 else 5,mul(bark,R(.85,1.15)),.55 if k == 0 else 0)
        if k >= 2: tips.extend((pts[i],k) for i in ((2,4) if k < depth else (1,2,3,4)))
        if k == depth: return
        m = 3 if k < 2 else 2+(r_.random() < .55); a0 = R(0,6.28)
        for i in range(m): a = a0+i*2*math.pi/m+R(-.5,.5); o = V3((math.cos(a),math.sin(a),0)); w = R(.55,1.0)*(1.15 if k == 0 else .85); e = (d*(up if k == 0 else .8)+o*w+V3((0,0,R(-.05,.30)))).normalized(); grow(q if i < 2 or k > 2 else pts[3],e,L*R(.62,.86)*(spread if k == 0 else 1),r1*R(.72,.95),k+1)
    for i in range(stems): a = i*2*math.pi/max(1,stems)+R(-.3,.3); t = .30 if stems > 1 else .06; grow(V3((t*.4*math.cos(a),t*.4*math.sin(a),-.25)),(t*math.cos(a),t*math.sin(a),1),h*first*R(.9,1.1),r0*(1 if stems == 1 else R(.6,.85)),0)
    P_ = [t for t,_ in tips]; c = sum(P_,V3())/len(P_); c.z = min(p.z for p in P_)*.5+c.z*.5; ext = V3((max(abs(p.x-c.x) for p in P_),max(abs(p.y-c.y) for p in P_),max(p.z-c.z for p in P_)))+V3((.3,.3,.3))
    for p,k in tips:
        cl = V3((R(-.15,.15),R(-.15,.15),.10))+p
        for i in range(per):
            g = V3((r_.gauss(0,1),r_.gauss(0,1),r_.gauss(0,1)*squash)); g = g.normalized()*R(.25,1)*size*2.6; q = cl+g; rel = V3(((q.x-c.x)/ext.x,(q.y-c.y)/ext.y,(q.z-c.z)/ext.z)); depth_ = min(1.15,rel.length); n = (rel.normalized()*1.0+g.normalized()*.65+V3((0,0,.25))).normalized()
            a = V3((R(-1,1),R(-1,1),R(-.5,.5))); a = (a-n*a.dot(n)*.6).normalized(); b = a.cross(n).normalized(); z_ = size*R(.75,1.25); col = mul(mixc(tint[0],tint[1],r_.random()),(.34+.72*depth_**1.6)*(.86+.24*max(0,g.normalized().z))*R(.85,1.18)); s.card(q,a*z_,b*z_,cell,n,col,.5)
    if lichen:
        for p,k in r_.sample(tips,min(len(tips),lichen)): l = R(.35,.8); a = R(0,3.14); s.card(p-V3((0,0,l)),(0,0,-l),(.16*math.cos(a),.16*math.sin(a),0),"gold",(math.cos(a),math.sin(a),.2),(.42,.46,.36),.3)
    return s.done(r0*1.25,0,0,.010)
# ------------------------------------------------------------------ low plants
def dome(name, mat, seed, r, h, n, cell, tint, size, flower=None, bark=(.20,.14,.10)):
    r_ = random.Random(seed); R = r_.uniform; s = Plant("plant "+name,mat); lumps = [(R(-.45,.45)*r,R(-.45,.45)*r,R(.45,.8)*h,R(.38,.60)*r) for _ in range(6)]
    for i in range(6): a = R(0,6.28); s.limb([(0,0,-.1),(.2*r*math.cos(a),.2*r*math.sin(a),h*.35),(.6*r*math.cos(a),.6*r*math.sin(a),h*.7)],.022*r+.008,.006,5,bark)
    for i in range(n):
        x,y,z,q = r_.choice(lumps); g = V3((r_.gauss(0,1),r_.gauss(0,1),r_.gauss(.25,1))).normalized(); k = R(.72,1.05); p = V3((x,y,z))+V3((g.x*q,g.y*q,g.z*q*.85))*k; p.z = max(size*.4,p.z); nn = (g+V3((p.x,p.y,p.z-h*.2))*.8+V3((0,0,.35))).normalized(); a = V3((R(-1,1),R(-1,1),R(-.5,.5))); a = (a-nn*a.dot(nn)*.7).normalized(); b = a.cross(nn).normalized(); z_ = size*R(.75,1.25); fl = flower and g.z > -.1 and r_.random() < flower[1]
        s.card(p,a*z_,b*z_,flower[0] if fl else cell,nn,mul((1,1,1),R(.8,1)) if fl else mul(mixc(tint[0],tint[1],r_.random()),(.45+.55*min(1,p.z/h))*(.55+.45*k)*R(.85,1.15)),.55)
    return s.done(0,0,34,.012)
def swordfern(seed, n=15, L0=.95):
    r_ = random.Random(seed); R = r_.uniform; s = Plant("plant fern",kit.FERNM)
    for i in range(n):
        a = i*2.39996+R(-.25,.25); L = L0*R(.62,1.08); up_ = R(.95,1.55)*(1-.30*i/n); c,q = math.cos(a),math.sin(a); tw = R(-.35,.35); side = (V3((-q,c,0))*math.cos(tw)+V3((0,0,math.sin(tw)))); f = lambda t: V3((c*L*t*.80,q*L*t*.80,.03+L*(up_*t*1.18-.80*up_*t*t-.20*t**3))); ts = (.03,.30,.58,.82,1.0); no = [(V3((c*(.2+.5*t),q*(.2+.5*t),1-.4*t))+side*tw*.5).normalized() for t in ts]; k = R(.80,1.15); cs = [mul((.080,.150,.042) if r_.random() < .9 else (.20,.145,.055),k*(.35+.80*t)) for t in ts]; s.strip([f(t) for t in ts],side,[.115*L*1.3]*5,"frond",no,cs,.45)
    return s.done(0,0,40,.018)
def tuft(name, mat, seed, cell, n, r, h, w, tint, reach=42, splay=.35, stems=None, sway=.030):     # crossed cards of grass or flowers
    r_ = random.Random(seed); R = r_.uniform; s = Plant("plant "+name,mat)
    for i in range(n):
        a = R(0,3.14); d = r*math.sqrt(r_.random()); b = R(0,6.28); o = V3((d*math.cos(b),d*math.sin(b),0)); H = h*R(.65,1.1); t = V3((math.cos(b)*splay*d/max(r,.01),math.sin(b)*splay*d/max(r,.01),1)); sd = V3((math.cos(a),math.sin(a),0))*w*R(.8,1.15); col = mul(mixc(tint[0],tint[1],r_.random()),R(.85,1.15)); lo_,hi_ = mul(col,.50),mul(col,1.08); top_ = o+t*H; no = V3((t.x*.6,t.y*.6,1)).normalized()
        s.quad([o-sd-V3((0,0,.04)),o+sd-V3((0,0,.04)),top_+sd,top_-sd],[(0,1),(1,1),(1,0),(0,0)],stems if stems and i%2 else cell,no,[lo_,lo_,hi_,hi_],.32)
    return s.done(0,0,reach,sway)
def carpet(name, mat, seed, cell, n, r, tint, z=.09):    # flat leaves held just above the ground
    r_ = random.Random(seed); R = r_.uniform; s = Plant("plant "+name,mat)
    for i in range(n): d = r*math.sqrt(r_.random()); b = R(0,6.28); a = R(0,6.28); e = R(.12,.19); s.card((d*math.cos(b),d*math.sin(b),z*R(.5,1.2)),(e*math.cos(a),e*math.sin(a),R(-.05,.05)),(-e*math.sin(a),e*math.cos(a),R(-.05,.05)),cell,(R(-.2,.2),R(-.2,.2),1),mul(mixc(tint[0],tint[1],r_.random()),R(.8,1.15)),.55)
    return s.done(0,0,22,.004)

random.seed(11); ROCKS = [rock(i) for i in range(7)]
MADRONEB = plain("madrone bark",(.42,.13,.05),.5); GREY = plain("oak bark",(.17,.145,.12),.95); LUPM = leafmat("lupine",(.10,.10,.34),(.22,.18,.55),.3); IRISM = leafmat("iris",(.20,.16,.45),(.40,.32,.62),.3); CEANM = leafmat("ceanothus",(.10,.17,.42),(.05,.10,.03),.2)
FERNS = [swordfern(i) for i in range(4)]
GRASS = [tuft("bunch grass",GOLD,20+i,"gold",9,.10,.80,.34,((.50,.41,.20),(.64,.52,.27)),40,.75) for i in range(3)]
REEDS = [tuft("reeds",REED,30+i,"reed",9,.16,1.15,.34,((.16,.21,.07),(.24,.28,.10)),60,.35,None,.02) for i in range(3)]
MEADOW = [tuft("meadow gold",GOLD,40+i,"gold",12,.62,.52,.46,((.42,.36,.17),(.58,.48,.24)),46) for i in range(3)]+[tuft("meadow green",REED,50+i,"green",12,.62,.40,.46,((.17,.23,.07),(.27,.30,.11)),46) for i in range(3)]
LOWGRASS = [tuft("short grass",REED,60+i,"green",9,.5,.20,.34,((.13,.19,.055),(.22,.26,.09)),34) for i in range(3)]
LUPINE = tuft("lupine",LUPM,70,"lupine",9,.42,.56,.26,((.9,.9,.9),(1,1,1)),40,.25); IRIS = tuft("douglas iris",IRISM,71,"iris",8,.26,.44,.26,((.9,.9,.9),(1,1,1)),34,.4)
POP = tuft("poppies",POPPY,72,"poppy",11,.40,.34,.26,((.9,.9,.9),(1,1,1)),40,.35)
SAGEB = dome("coyote brush",SAGE,80,.85,.95,85,"small",((.145,.195,.085),(.22,.27,.12)),.15); COYOTE = dome("coyote brush",SAGE,81,1.05,1.15,105,"small",((.125,.175,.07),(.20,.245,.10)),.16)
MANZB = dome("manzanita",MANZ,82,.95,1.20,95,"small",((.13,.19,.085),(.20,.26,.12)),.15,None,(.30,.085,.045)); TOYON = dome("toyon",MANZ,83,1.05,1.7,120,"laurel",((.10,.17,.05),(.17,.23,.075)),.19)
CEAN = dome("ceanothus",CEANM,84,1.05,1.25,120,"small",((.085,.135,.05),(.13,.18,.07)),.15,("ceanothus",.42)); SHRUB = [SAGEB,MANZB,COYOTE]
SORREL = [carpet("sorrel",SORRELM,90+i,"sorrel",22,.55,((.095,.175,.055),(.150,.240,.080))) for i in range(3)]
MAP = [broadleaf("japanese maple",MAPLE,100+i,3.1,1.25,.085,"maple",((.42,.055,.025),(.60,.13,.035)),.20,7,1,.22,.35,(.20,.15,.12),3,.42,0,.28) for i in range(3)]
OAKS = [broadleaf("live oak",OAK,110+i,h,1.35,r,"oak",((.115,.150,.055),(.180,.205,.080)),.30,8,1,.27,.30,(.23,.205,.175),4,.46,46) for i,(h,r) in enumerate(((5.6,.26),(7.2,.36)))]
MADRONE = [broadleaf("madrone",MANZ,120+i,h,1.05,.17,"laurel",((.13,.20,.06),(.22,.28,.09)),.32,7,1+i%2,.34,.62,(.48,.165,.075),4,.36) for i,h in enumerate((7.5,8.8))]
LAURELS = [broadleaf("bay laurel",OAK,130+i,h,.80,.15,"laurel",((.11,.185,.05),(.185,.255,.075)),.33,8,3,.32,.95,(.21,.18,.15),4,.28) for i,h in enumerate((8.5,10.5))]
KINDS = [redwood(h,200+i) for i,h in enumerate((25,30,35,41,48))]
def figplant(me):                                        # indoor plants made of real leaf shapes
    vs = [v.co.copy() for v in me.vertices]; me.calc_loop_triangles(); nn = [v.normal.copy() for v in me.vertices]; out = dict(p=[],n=[],c=[],u=[],q=[],trunk=0,reach=0,sway=.003,h=max(v.z for v in vs),lo=None); r_ = random.Random(3)
    for p in me.polygons:
        k = len(out["p"]); br = me.materials[p.material_index] in (BARK,GREY); c = (.16,.10,.06) if br else mul((.060,.125,.035),r_.uniform(.75,1.35))
        for i in p.vertices: out["p"].append(tuple(vs[i])); out["n"].append(tuple(nn[i])); out["c"].append(c); out["u"].append((-1.,-1.) if br else (-3.,-3.))
        out["q"].append(tuple(range(k,k+len(p.vertices))))
    WEBP[me] = out
random.seed(23); FIG_ = [fig(q) for q in (2.0,2.3)]; [figplant(m) for m in FIG_]
for k_,v_ in dict(ROCKS=ROCKS,FERNS=FERNS,GRASS=GRASS,REEDS=REEDS,SHRUB=SHRUB,POP=POP,MAP=MAP,OAKS=OAKS,KINDS=KINDS,SORREL=SORREL,FIG_=FIG_).items(): setattr(kit,k_,v_)
print("plants ready", {m.name.split(".")[0]:len(d["q"]) for m,d in WEBP.items()})
