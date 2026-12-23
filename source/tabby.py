"""The cat of the house, modelled from his photographs: a sturdy brown tabby with a warm orange belly."""
from sculpt import *

HEAD = np.array([.206,0,.292])
J = dict(pelvis=(-.135,0,.205), loin=(-.050,0,.212), chest=(.040,0,.205), neck1=(.115,0,.212), neck2=(.150,0,.244), head=(.184,0,.276), jaw=(.206,0,.268), nose=(.262,0,.278),
  F1=(.108,.036,.168), F2=(.080,.040,.130), F3=(.090,.038,.043), F4=(.094,.038,.016), F5=(.124,.038,.008),
  H1=(-.135,.030,.190), H2=(-.088,.045,.128), H3=(-.176,.040,.068), H4=(-.168,.040,.016), H5=(-.136,.040,.008),
  T0=(-.186,0,.224), T1=(-.232,0,.214), T2=(-.280,0,.202), T3=(-.328,0,.198), T4=(-.374,0,.205), T5=(-.416,0,.222), T6=(-.452,0,.246), ear=(.200,.026,.316))
VIEWS = {"body":{"side":((0,-1.5,.20),(-.08,0,.19),52),"photo":((.62,-.85,.55),(-.06,0,.17),48),"front":((1.3,-.15,.34),(.05,0,.20),62),"back":((-1.05,-.8,.6),(-.08,0,.17),52)},
  "head":{"h1":((.62,-.20,.36),(.21,0,.290),92),"h2":((.22,-.46,.30),(.21,0,.290),92),"h3":((.68,0,.32),(.21,0,.290),92),"h4":((.42,-.28,.56),(.21,0,.290),92)}}

def _H(x,y,z): return HEAD+np.array([x,y,z])
MOUTH = [(ell(_H(.0310,0,-.0284),(.0250,.0150,.0012),rot(0,-.10)),.0008)]
EYE = (_H(.0312,.0188,.0052),.0098,(.965,.255,.06))
FINE,COUNT = .001,(8000,)

def ear_patch(n=17, m=13):
    """an upright ear, cupped like a scoop that opens forwards and a little outwards"""
    P = np.zeros((n,m,3)); ax = np.array([.05,.40,.92]); ax /= np.linalg.norm(ax); o = np.array([.86,.50,-.10]); o -= ax*(o@ax); o /= np.linalg.norm(o); w = np.cross(ax,o); base = HEAD+np.array([-.010,.0225,.0215])
    for i in range(n):
        t = i/(n-1); r = .0232*(1-t**1.75)**.80*(1+.04*math.sin(t*3.1)); half = 1.75-.55*t
        for j in range(m):
            a = (j/(m-1)*2-1)*half; P[i,j] = base+ax*(.0560*t)+w*(r*math.sin(a)*1.06)-o*(r*math.cos(a)*(.95-.25*t)-.010*(1-t))+o*(.004*t*t)
    return P

def body(h=.0015):
    c = Clay((-.49,0,-.008),(.285,.115,.365),h)
    c.put(trunk([(-.198,.226,.188,.014),(-.178,.243,.166,.035),(-.142,.253,.140,.051),(-.100,.256,.119,.060),(-.050,.252,.103,.065),(0,.248,.100,.066),(.050,.247,.110,.059),(.095,.247,.130,.046),(.126,.239,.148,.036),(.146,.215,.172,.018)]),.005)
    c.put(ell((.088,.036,.192),(.026,.017,.046),rot(0,-.30,.16)),.02).put(ell((.100,.036,.162),(.024,.017,.032),rot(0,.35)),.02).put(ell((.066,.040,.142),(.022,.014,.026),rot(0,-.5)),.018).put(ell((.128,.012,.172),(.024,.026,.036),rot(0,.2)),.02)
    c.put(ell((-.132,.032,.178),(.045,.026,.047),rot(0,.25)),.022).put(ell((-.114,.041,.145),(.036,.019,.038),rot(0,.6)),.02)
    c.put(rc((.105,0,.205),(.176,0,.268),.0440,.0350),.022).put(ell((.150,0,.215),(.030,.034,.036),rot(0,.8)),.02)
    c.put(limb([(.108,.036,.168,.022),(.079,.040,.132,.0205),(.081,.040,.106,.0175),(.087,.038,.062,.0132),(.090,.038,.043,.0135),(.094,.038,.019,.0130)]),.018); paw(c,(.104,.038))
    c.put(limb([(-.135,.032,.185,.036),(-.089,.045,.130,.026),(-.101,.044,.110,.0225),(-.143,.041,.086,.0140),(-.175,.040,.068,.0108),(-.177,.040,.050,.0106),(-.168,.040,.018,.0118)]),.020); c.put(ell((-.181,.040,.070),(.006,.006,.008)),.007); paw(c,(-.155,.040))
    c.put(limb([(*J[f"T{i}"],r) for i,r in enumerate((.0145,.0125,.0118,.0112,.0106,.0098,.0060))]),.012)
    head(c); return c

def paw(c, at):
    x,y = at; c.put(ell((x+.001,y,.0150),(.0195,.0168,.0125)),.008)
    for dy,dx,r in ((-.0122,.0100,.0068),(-.0045,.0170,.0074),(.0045,.0170,.0074),(.0122,.0100,.0068)): c.put(rc((x+dx-.013,y+dy*.86,.0140),(x+dx+.0015,y+dy*1.05,.0080),r,r*.92),.0032)
    for dy,dx,r in ((-.0118,.0095,.0042),(-.0044,.0165,.0046),(.0044,.0165,.0046),(.0118,.0095,.0042)): c.put(ell((x+dx-.001,y+dy*1.05,.0034),(r*1.2,r*.95,.0036)),.0016)
    c.put(ell((x-.0035,y,.0045),(.0098,.0112,.0050)),.003)

def head(c):
    H = lambda x,y,z: HEAD+np.array([x,y,z])
    c.put(ell(H(-.006,0,.002),(.0400,.0395,.0335)),.016).put(ell(H(.010,.014,.012),(.024,.020,.016)),.012)         # skull and forehead
    c.put(ell(H(.004,.0230,-.0150),(.0270,.0190,.0215),rot(-.15)),.014)                                    # round cheeks
    c.put(ell(H(.0245,.0190,.0140),(.0110,.0100,.0050),rot(-.45,.10)),.007)                                # brows
    c.put(rc(H(.0230,0,.0040),H(.0440,0,-.0105),.0135,.0082),.012)                                         # nose bridge
    c.put(ell(H(.0400,.0088,-.0210),(.0135,.0112,.0100),rot(-.20,-.05)),.0055).put(ell(H(.0350,0,-.0315),(.0130,.0125,.0100),rot(0,.1)),.0075).put(ell(H(.0250,.0165,-.0200),(.0170,.0120,.0125),rot(-.35)),.009)  # whisker pads, chin, corners of the mouth
    c.cut(ell(H(.0358,.0205,.0052),(.0086,.0082,.0072),rot(-.55,0,-.25)),.0042)                                    # eye sockets
    # a closed mouth that can open: a thin gap inside
    for m,k in MOUTH: c.cut(m,k)
    c.cut(ell(H(.0530,0,-.0222),(.0060,.0010,.0065)),.0012)
    return c

def FLESH(J):
    """the core line of each part of the body and how thick it is, used to decide which skin follows which bone"""
    f = dict(pelvis=((-.178,0,.200),(-.092,0,.188),.062), loin=((-.075,0,.184),(.010,0,.178),.064), chest=((.026,0,.180),(.108,0,.188),.066), neck1=((.122,0,.215),(.146,0,.236),.048), neck2=((.153,0,.248),(.172,0,.266),.045), head=((.190,0,.288),(.240,0,.280),.042))
    for i in range(6): f[f"T{i}"] = (J[f"T{i}"],J[f"T{i+1}"],.020)
    for s,c in ((1,"L"),(-1,"R")):
        for L in "FH":
            p = [np.array(J[f"{L}{c}{i}"]) for i in range(1,6)]
            for i,r in enumerate((.029,.022,.0165,.0175) if L == "F" else (.041,.026,.0165,.0175)): f[f"{L}{c}{i+1}"] = (p[i],p[i+1],r)
    return f

# ---------- his coat, from the photographs
def jaw(q):
    from beasts import st
    return st(-.0007,.0007,(-.0284-.10*(q[:,0]-.031))-q[:,2])*st(.002,.020,q[:,0])*st(-.062,-.050,q[:,2])

def mouth(p): return MOUTH[0][0][0](p[:,0],np.abs(p[:,1]),p[:,2])

def coat(p, n, et, ei):
    from beasts import st,rgb,mix,ball,fbm,noise
    x,y,z = p.T; ay = np.abs(y); q = p-HEAD; qa = q.copy(); qa[:,1] = ay; a = fbm(p,30,1)-.5; b = fbm(p,85,2)-.5; f = noise(p*[1,1,.4],380,3)-.5; up = n[:,2]
    dark,ground,warm,orange,peach,cream = rgb(26,19,14),rgb(84,65,44),rgb(108,74,40),rgb(164,98,46),rgb(204,146,94),rgb(240,222,190); line = lambda d,w: np.exp(-(d/w)**2)
    c = mix(ground,warm,st(-.2,.5,a*2+.2)); belly = st(-.10,-.75,up+a*.5)*st(.16,.08,ay*0+z-.04); c = mix(c,mix(rgb(186,108,46),rgb(214,150,92),st(-.05,.6,b*3)),belly*.95); s = np.zeros(len(p))
    # broken stripes down the sides, leaning back towards the belly
    ph = x*128+(z-.17)*40+9*(fbm(p,16,5)-.5)+4*(fbm(p,40,6)-.5); sd = st(.05,.85,np.sin(ph))*st(-.85,-.25,up)*st(.985,.80,up); s = np.maximum(s,sd*(.34+.62*np.clip(fbm(p,24,8)*1.8-.45,0,1))*st(.13,.09,x)); s = np.maximum(s,belly*st(.52,.60,fbm(p*[1,1.3,1],44,9))*.80)
    # the black line down his back, with a thinner one each side over the shoulders
    top = st(.35,.75,up)*(q[:,0]<-.02); s = np.maximum(s,top*st(.030+.010*st(-.02,-.14,x),.009+.008*st(-.02,-.14,x),ay+.018*a+.006*b)*.96); s = np.maximum(s,top*line(ay-.032+.012*st(.09,.13,x)+.012*a,.0046)*st(.02,.07,x)*.85)
    # two necklaces
    for k,(d,w) in enumerate(((.012,.0048),(.036,.0058))): u = (p-np.array(J["neck2"]))@np.array([.62,0,.78]); s = np.maximum(s,line(u+d+.007*st(0,.03,ay)+.010*a,w)*st(.035,.0,-0*x+np.abs(x-.15)*.6)*st(.004,.018,ay+b*.02)*.92)
    ch = st(.0,.6,n[:,0]-up*.3)*st(.10,.13,x)*st(.032,.012,ay)*(q[:,2]<-.030); c = mix(c,mix(orange,peach,.25),ch*.85)
    # legs: bands all the way round, orange inside, black heels
    fl = (x>.03)&(z<.150)&(x<.16); hl = (x<-.055)&(z<.135)&(x>-.20)&(ay>.012); leg = np.where(fl|hl,st(.150,.120,z),0); c = mix(c,rgb(134,98,60),leg*.75); c = mix(c,orange,leg*st(.1,-.7,n[:,1]*np.sign(y))*.85); bz = np.where(hl,z*1.0+x*.55,z+.15*x); s = np.where(leg>.3,st(.10,.80,np.sin(bz*(185+20*np.sign(y))+9*a)+.5*b)*(.55+.5*st(.4,.6,fbm(p,45,12)))*st(.018,.034,z)*st(.6,-.5,-n[:,1]*np.sign(y)-.1)*.92,s); s = np.maximum(s,hl*st(.3,.8,-n[:,0])*st(.075,.060,z)*st(.0,.02,.075-z)*.95)
    # tail: rings and a black tip
    t = np.clip((-.188-x)/.264,0,1); tl = st(-.186,-.200,x); rg = np.maximum(st(.10,.70,np.sin(t*42+a*3)),st(.0,.6,up)*.85); s = np.where(tl>.5,np.maximum(rg*.92,st(.78,.86,t+a*.1)),s); c = mix(c,rgb(104,78,52),tl)
    # the face
    hd = st(-.045,-.018,q[:,0]+.4*np.minimum(0,q[:,2]+.02)); h = mix(rgb(88,68,46),rgb(122,92,62),st(.0,.04,q[:,0])); h = mix(h,rgb(150,92,54),st(.0085,.0045,ay)*st(.024,.040,q[:,0])); h = mix(h,rgb(96,56,40),st(.0075,.0045,ay)*st(.040,.047,q[:,0])*st(-.012,-.004,q[:,2])*.7); s = s*(1-hd)
    h = mix(h,cream,ball(qa,(.0350,.0105,.0110),.0085,.9)*.85); h = mix(h,rgb(224,196,150),ball(qa,(.0330,.0205,-.0050),.0075,.9)*.85); h = mix(h,rgb(206,152,106),ball(qa,(.0440,.0090,-.0195),.0135,.7)*.95); h = mix(h,rgb(246,228,200),st(-.0250,-.0305,q[:,2])*st(.018,.030,q[:,0])*.95); th = st(-.020,-.034,q[:,2])*st(.028,.008,q[:,0]); h = mix(h,mix(peach,orange,.45),th*.9); c = mix(c,h,hd)
    fr = hd*st(.0135,.0200,q[:,2]); m4 = np.maximum.reduce([line(ay-(.0125+.10*(q[:,0]-.02)),.0019),line(ay-.0062,.0015)*st(.020,.026,q[:,2]),line(y,.0013)*st(.0225,.028,q[:,2])*.8,line(ay-.0215-.25*(q[:,0]-.01),.0022)*st(.018,.024,q[:,2])]); s = np.maximum(s,fr*m4*.93)
    sw = hd*st(.017,.024,ay); cz = q[:,2]; s = np.maximum(s,sw*np.maximum(line(cz-(.0030-.30*(ay-.027))+.10*(q[:,0]-.025),.0021)*st(.034,.024,q[:,0]),np.maximum(line(cz-(-.0125-.10*(ay-.03))-.30*(q[:,0]-.01),.0022)*st(.027,.016,q[:,0]),line(cz+.026-.35*q[:,0],.0024)*st(.018,.004,q[:,0])*.8))*.90)
    for k in range(4): s = np.maximum(s,hd*line(cz-(-.0150-.0036*k)-.10*(ay-.012),.00065)*st(.0085,.0110,ay)*st(.0200,.0160,ay)*st(.030,.036,q[:,0])*.75)
    c = mix(c,dark,np.clip(s+f*.25*(s>.05),0,1)*.94)
    ear = et >= 0; e = mix(rgb(128,84,48),dark,st(.55,.92,et)); e = mix(e,mix(rgb(206,146,110),rgb(188,112,74),st(.35,1,et)),(ei>.5)*1.); c = np.where(ear[:,None],e,c)
    fur = np.ones(len(p)); m = mouth(p); face = np.linalg.norm(q-[.035,0,-.028],axis=1)<.034; lip = face*st(.0018,.0008,m+f*.0003); c = mix(c,rgb(52,32,28),lip); fur *= 1-lip; ins = face*st(.0002,-.0002,m)*st(.044,.036,q[:,0]); c = mix(c,rgb(120,58,60),ins)
    r = np.linalg.norm(qa-(EYE[0]-HEAD),axis=1); rim = st(EYE[1]+.0022,EYE[1]+.0011,r); c = mix(c,rgb(24,17,14),rim); fur *= 1-rim; c = mix(c,rgb(40,26,20),line(ay-.0100+.0*x,.0016)*line(q[:,2]+.0035+.9*(q[:,0]-.040),.0030)*hd*.8)
    ph = line(y,.0007)*st(.045,.049,q[:,0])*st(-.013,-.017,q[:,2])*st(-.031,-.027,q[:,2]); c = mix(c,rgb(74,44,38),ph)
    pad = st(-.50,-.80,up)*st(.0095,.0060,z); c = mix(c,rgb(40,34,33),pad); fur *= 1-pad; fur = np.where(ear&(ei>.5),st(.45,.0,et)*.8,fur); return c*(1+.20*f+.18*b)[:,None],fur

def length(P, N, W, ID, et, ei):
    from beasts import st
    x,y,z = P.T; ay = np.abs(y); q = P-HEAD; tail = sum(W[:,ID[f"T{i}"]] for i in range(6)); L = np.full(len(P),.0108); L += .0070*st(-.1,-.8,N[:,2])*st(.17,.13,z); L += .0040*st(.0,.7,N[:,0])*st(.09,.13,x)
    leg = st(.140,.095,z)*(1-tail); L = L*(1-leg)+.0055*leg; L = L*(1-st(.04,.022,z))+.0028*st(.04,.022,z); L = L*(1-tail)+tail*.0100
    hd = st(-.045,-.012,q[:,0]+.4*np.minimum(0,q[:,2]+.02)); hl = .0060+.0045*st(.018,.030,ay)*st(.01,-.01,q[:,2]); f = st(.010,.030,q[:,0]); hl = hl*(1-f)+.0024*f; f = st(.036,.044,q[:,0]); hl = hl*(1-f)+.0016*f; L = L*(1-hd)+hl*hd
    return np.where(et>=0,np.where(ei>.5,.0065,.0030),L)

def parts(add, J, g):
    from parts import sphere,tube,cone,clay_mesh; from beasts import rgb,mix,st; H = lambda x,y,z: HEAD+np.array([x,y,z])
    for s in (1,-1): v,f,n = sphere(EYE[0]*[1,s,1],EYE[1],26,20); add(v,f,rgb(180,190,110),"head",1,n)
    def nose(c): c.put(ell(H(.0490,0,-.0095),(.0052,.0066,.0036)),.002).put(ell(H(.0496,0,-.0132),(.0040,.0030,.0040)),.003).cut(ell(H(.0540,.0040,-.0120),(.0030,.0016,.0012),rot(.6,.3)),.0007).cut(ell(H(.0548,0,-.0150),(.0020,.0003,.0050)),.0006)
    v,f,n = clay_mesh(nose,H(.040,0,-.020),H(.058,.010,-.003),.0004,700); u = v-HEAD; e = st(.0040,.0066,np.abs(u[:,1])+.35*np.abs(u[:,2]+.0095)); add(v,f,mix(rgb(134,74,60),rgb(46,26,22),np.maximum(e*.8,np.exp(-((np.abs(u[:,1])-.0040)/.0014)**2-((u[:,2]+.0120)/.0012)**2)*.95)),"head",3,n)
    iv = rgb(244,238,222)
    for s in (1,-1):
        for x,y,z,d,l,r,b in ((.0430,.0066,-.0290,(.10,.10*s,1),.0055,.0010,"jaw"),(.0465,.0072,-.0245,(.02,.06*s,-1),.0085,.0011,"head")): v,f = cone(H(x,y*s,z),d,l*.55 if b == "jaw" else l*.5,r); add(v,f,iv,b,3)
        for a in ((.104,.038,"F"),(-.155,.040,"H")):
            for dy,dx in ((-.0122,.0100),(-.0045,.0170),(.0045,.0170),(.0122,.0100)): v,f = cone((a[0]+dx+.0050,(a[1]+dy*1.05)*s,.0090),(1,0,-.35),.0062,.0009,(0,0,-.0030),6); add(v,f,rgb(226,214,196),f"{a[2]}{'L' if s>0 else 'R'}4",3)
    t = np.linspace(0,1,9); n = 8; v,f = [],[]
    for i,s in enumerate(t):
        w = .0072*(1-max(0,(s-.6)/.4)**2)**.5+.0004; m = H(.012+.027*s,0,-.0322-.0024*s)
        for sd in (1,-1):
            for k in range(n+1): u = k/n*2-1; v.append(m+np.array([0,u*w,sd*.0009*(1-u*u)**.5-.0006*math.exp(-(u/.2)**2)*(sd>0)]))
    m = n+1
    for i in range(len(t)-1):
        for sd in (0,1):
            for k in range(n): a = (2*i+sd)*m+k; b = a+2*m; q = [(a,b,b+1),(a,b+1,a+1)]; f += q if sd == 0 else [x[::-1] for x in q]
    add(v,f,rgb(214,120,122),"jaw",4)

def whiskers():
    r = np.random.default_rng(7); L = []
    for s in (1,-1):
        for i in range(12): row,k = i//4,i%4; b = HEAD+np.array([.0455-.0030*k,(.0100+.0028*k)*s,-.0155-.0036*row]); d = np.array([.12-.10*k,1.*s,.16-.20*row+.10*(r.random()-.5)]); d /= np.linalg.norm(d); l = .046+.026*r.random()+.004*k; L.append([b+d*l*t+np.array([-.22,0,-.16-.10*r.random()])*l*t*t for t in (0,.33,.67,1)])
        for i in range(4): b = HEAD+np.array([.030,(.0155+.0016*i)*s,.0185]); d = np.array([.42,(.55+.14*i)*s,.9]); d /= np.linalg.norm(d); L.append([b+d*.032*t+np.array([-.2,0,-.12])*.032*t*t for t in (0,.33,.67,1)])
    return np.array(L)
