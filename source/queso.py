"""Queso, modelled from his photograph: a big golden-red mixed breed with folded ears and an open smile."""
from sculpt import *

HEAD = np.array([.452,0,.722])                                   # middle of the skull
J = dict(pelvis=(-.30,0,.485), loin=(-.13,0,.505), chest=(.05,0,.495), neck1=(.245,0,.515), neck2=(.330,0,.605), head=(.405,0,.690), jaw=(.440,0,.688), nose=(.640,0,.690),
  F1=(.225,.082,.405), F2=(.150,.092,.318), F3=(.168,.088,.132), F4=(.182,.088,.040), F5=(.245,.088,.020),
  H1=(-.300,.062,.460), H2=(-.205,.098,.300), H3=(-.392,.086,.160), H4=(-.372,.086,.040), H5=(-.305,.086,.020),
  T0=(-.405,0,.520), T1=(-.485,0,.505), T2=(-.560,0,.478), T3=(-.630,0,.468), T4=(-.695,0,.480), T5=(-.755,0,.512), T6=(-.800,0,.548), ear=(.440,.058,.775))

def _H(x,y,z): return HEAD+np.array([x,y,z])
MOUTH = [(ell(_H(.098,0,-.0680),(.062,.0225,.0135),rot(0,-.36)),.005),(ell(_H(.128,0,-.0740),(.040,.0205,.0170),rot(0,-.42)),.004),(ell(_H(.070,.026,-.0575),(.040,.0125,.0060),rot(-.24,-.38)),.004),(ell(_H(.070,0,-.046),(.052,.0190,.0100),rot(0,-.08)),.006)]
EYE = (_H(.0580,.0338,.0162),.0124,(.93,.36,.03))
FINE,COUNT = .002,(9500,)

def ear_patch(n=17, m=13):
    """the folded ear: out sideways from the top of the skull, then over and down to a soft point"""
    P = np.zeros((n,m,3)); mid = lambda t: (smooth([0,.22,.45,.70,1],[.425,.430,.440,.452,.466],t),smooth([0,.22,.45,.70,1],[.040,.064,.0845,.099,.1085],t),smooth([0,.22,.45,.70,1],[.770,.7845,.7780,.7530,.7220],t))
    for i in range(n):
        t = i/(n-1); c = np.array(mid(t)); e = np.array(mid(min(1,t+.02)))-np.array(mid(max(0,t-.02))); e /= np.linalg.norm(e); w = .0400*(1-t**3.2)**.55*(1-.16*t)+.0008
        side = np.array([.985,-.02-.10*t,-.17+.10*t]); side -= e*(side@e); side /= np.linalg.norm(side); up = np.cross(side,e); up *= np.sign(up@np.array([0,.4,1.]))
        for j in range(m):
            s = j/(m-1)*2-1; P[i,j] = c+side*s*w-up*(.020*(1-t)**1.5*s*s+.005*abs(s)**3)-e*.010*s*s*(1-t)
    return P

def body(h=.003):
    c = Clay((-.87,0,-.012),(.70,.26,.86),h)
    c.put(trunk([(-.445,.500,.452,.030),(-.41,.535,.420,.062),(-.35,.562,.392,.092),(-.29,.576,.372,.103),(-.22,.578,.355,.104),(-.15,.574,.330,.108),(-.07,.572,.298,.117),(.01,.576,.275,.125),(.09,.584,.263,.127),(.16,.594,.266,.123),(.23,.592,.288,.112),(.29,.568,.325,.092),(.335,.530,.372,.064),(.362,.485,.418,.030)]),.01)
    # shoulder blades, chest and the big muscles
    c.put(ell((.165,.080,.480),(.058,.042,.105),rot(0,-.32,.16)),.05).put(ell((.190,.092,.385),(.055,.040,.070),rot(0,.35)),.045).put(ell((.120,.096,.355),(.048,.034,.060),rot(0,-.5)),.045)
    c.put(ell((.312,.024,.430),(.052,.056,.080),rot(0,.2)),.05).put(ell((.270,.016,.335),(.060,.052,.050)),.05)
    c.put(ell((-.290,.072,.430),(.102,.056,.112),rot(0,.25)),.05).put(ell((-.262,.086,.350),(.076,.040,.088),rot(0,.55)),.045).put(ell((-.355,.066,.405),(.055,.040,.090),rot(0,-.12)),.04)
    # neck, thick with a ruff
    c.put(rc((.235,0,.500),(.372,0,.655),.108,.080),.05).put(rc((.300,0,.470),(.395,0,.640),.088,.066),.05).put(ell((.345,.045,.600),(.060,.040,.075),rot(0,.8)),.05)
    # front leg
    c.put(limb([(.222,.084,.405,.050),(.150,.092,.325,.047),(.153,.091,.262,.039),(.163,.089,.170,.0285),(.168,.088,.132,.0285),(.175,.088,.088,.0250),(.186,.088,.044,.0265)]),.045)
    c.put(ell((.134,.092,.322),(.018,.016,.024)),.02).put(ell((.151,.089,.140),(.010,.011,.012)),.012)          # elbow, wrist pad
    paw(c,(.198,.088))
    # back leg
    c.put(limb([(-.300,.068,.455,.072),(-.213,.095,.318,.056),(-.238,.093,.280,.049),(-.322,.088,.212,.0315),(-.385,.086,.166,.0240),(-.389,.086,.130,.0235),(-.377,.086,.080,.0225),(-.367,.086,.044,.0245)]),.045)
    c.put(ell((-.402,.086,.172),(.012,.012,.017)),.016).put(rc((-.350,.087,.240),(-.401,.086,.180),.013,.0080),.022)     # hock and its tendon
    paw(c,(-.350,.086))
    # tail
    c.put(limb([(*J[f"T{i}"],r) for i,r in enumerate((.034,.030,.0275,.026,.0245,.021,.013))]),.03)
    head(c); return c

def paw(c, at):
    x,y = at; c.put(ell((x+.002,y,.032),(.040,.0335,.0265)),.018)
    for dy,dx,r in ((-.0262,.024,.0140),(-.0095,.040,.0158),(.0095,.040,.0158),(.0262,.024,.0140)): c.put(rc((x+dx-.028,y+dy*.86,.031),(x+dx+.006,y+dy*1.05,.0165),r,r*.90),.007)
    for dy,dx,r in ((-.0258,.024,.0092),(-.0095,.040,.0104),(.0095,.040,.0104),(.0258,.024,.0092)): c.put(ell((x+dx-.002,y+dy*1.05,.0085),(r*1.25,r*.95,.0080)),.004)
    c.put(ell((x-.004,y,.0110),(.021,.023,.0105)),.006)

def head(c):
    H = lambda x,y,z: HEAD+np.array([x,y,z])
    c.put(ell(H(-.010,0,.004),(.078,.076,.060)),.04).put(ell(H(.030,.028,.022),(.040,.036,.030)),.030)              # skull, broad forehead
    c.put(ell(H(-.045,.024,.012),(.042,.044,.042)),.03).put(ell(H(.002,.050,-.026),(.056,.034,.046),rot(-.12)),.030)   # back of the head, cheeks
    c.put(ell(H(.054,.026,.034),(.022,.017,.011),rot(-.35,.05)),.018)                                       # brows
    c.put(ell(H(.044,.050,-.004),(.026,.013,.013),rot(-.55,.05)),.018)                                     # cheekbones
    c.put(rc(H(.050,0,-.012),H(.112,0,-.022),.0420,.0330),.034).put(ell(H(.128,0,-.0235),(.040,.0325,.0235)),.016)      # muzzle, broad and squared off
    c.put(rc(H(.062,0,.012),H(.152,0,-.0045),.0170,.0145),.016)                                             # the straight bridge of the nose
    c.put(limb([H(.052,.034,-.040).tolist()+[.0165],H(.085,.028,-.0385).tolist()+[.0175],H(.120,.0215,-.0375).tolist()+[.0165],H(.146,.0125,-.0360).tolist()+[.0130]]),.014)     # upper lips
    c.cut(ell(H(.0655,.0345,.0170),(.0135,.0118,.0105),rot(-.42)),.010)                                      # eye sockets
    # the open mouth: the lower jaw hangs a little, with room above it for a tongue
    c.put(limb([H(.012,.034,-.050).tolist()+[.0200],H(.060,.0275,-.0690).tolist()+[.0150],H(.100,.0195,-.0865).tolist()+[.0128],H(.1235,.0075,-.0960).tolist()+[.0118]]),.016).put(rc(H(.030,0,-.072),H(.121,0,-.0985),.0200,.0112),.018)
    for m,k in MOUTH: c.cut(m,k)
    return c

def FLESH(J):
    """the core line of each part of the body and how thick it is, used to decide which skin follows which bone"""
    f = dict(pelvis=((-.40,0,.480),(-.20,0,.455),.125), loin=((-.17,0,.450),(.0,0,.440),.125), chest=((.03,0,.440),(.215,0,.440),.150), neck1=((.262,0,.515),(.318,0,.575),.115), neck2=((.335,0,.605),(.375,0,.650),.105), head=((.420,0,.705),(.600,0,.690),.090))
    for i in range(6): f[f"T{i}"] = (J[f"T{i}"],J[f"T{i+1}"],.045)
    for s,c in ((1,"L"),(-1,"R")):
        for L in "FH":
            p = [np.array(J[f"{L}{c}{i}"]) for i in range(1,6)]
            for i,r in enumerate((.062,.046,.034,.036) if L == "F" else (.092,.052,.034,.036)): f[f"{L}{c}{i+1}"] = (p[i],p[i+1],r)
    return f

# ---------- his coat, from the photograph
def jaw(q):
    from beasts import st
    return st(-.005,.006,(-.036-.25*q[:,0])-q[:,2])*st(-.006,.040,q[:,0])*st(-.150,-.120,q[:,2])

def mouth(p): return np.min([m[0](p[:,0],np.abs(p[:,1]),p[:,2]) for m,_ in MOUTH],0)

def coat(p, n, et, ei):
    from beasts import st,rgb,mix,ball,fbm,noise
    x,y,z = p.T; ay = np.abs(y); q = p-HEAD; qa = q*[1,0,1]; qa[:,1] = ay; a = fbm(p,13,1)-.5; b = fbm(p,38,2)-.5; f = noise(p*[1,1,.35],150,3)-.5
    cream,white,gold,tan,brown,deep,rust,orange = rgb(222,192,140),rgb(240,228,202),rgb(204,156,90),rgb(182,132,72),rgb(150,96,46),rgb(100,60,28),rgb(170,102,46),rgb(194,120,48)
    v = (z-.285)/.295+a*.20                                      # how far up the side
    c = mix(cream,gold,st(-.02,.16,v)); c = mix(c,brown,st(.12,.40,v)); mid = np.exp(-((v-.60)/.24)**2)*st(-.36,-.22,x+a*.1)*st(.20,.10,x); c = mix(c,deep,mid*(.86+.5*b)); c = mix(c,rgb(84,46,20),mid*st(.05,.30,fbm(p*[1.6,1,.5],30,9)-.5)*.6); c = mix(c,rust,st(.78,.98,v+b*.15)*.95)
    # shoulders and neck are brighter, with the dark folds where the coat parts
    sh = st(.10,.20,x+a*.05); c = mix(c,mix(gold,orange,st(.35,.75,v)),sh*st(.05,.4,v)*.92)
    for x0,w,k in ((.158,.018,.24),(.214,.022,.36),(.268,.015,.22)): c = mix(c,rgb(118,66,28),np.exp(-((x-x0-.16*(.52-z)-.09*a)/w)**2)*st(.37,.47,z)*st(.68,.58,z)*st(.03,.07,ay)*k*np.clip(.55+2.2*b,0,1))
    front = st(-.05,.55,n[:,0]*.8-n[:,2]*.35+a*.4)*st(.17,.28,x)*st(.74,.66,z-.0*x); c = mix(c,cream,front*.92); c = mix(c,white,front*st(.25,.8,n[:,0])*st(.055,.02,ay+b*.05)*.5)
    # legs
    fl = st(.36,.29,z)*st(.02,.09,x); c = mix(c,mix(rgb(190,146,92),rgb(204,166,114),st(.28,.10,z)),fl); c = mix(c,cream,fl*st(.02,-.6,n[:,1]*np.sign(y)-a*.5)*.8)
    hl = st(-.12,-.20,x)*st(.40,.30,z); c = mix(c,mix(rgb(178,130,76),rgb(150,102,56),st(.30,.20,z)),hl); c = mix(c,rgb(192,152,102),st(-.15,-.25,x)*st(.17,.12,z)); c = mix(c,white,st(.05,.7,-n[:,0]+a*.6)*st(-.22,-.30,x)*st(.15,.22,z)*st(.50,.42,z)*.92); c = mix(c,cream,hl*st(.0,-.6,n[:,1]*np.sign(y)-a*.5)*.75)
    c = mix(c,white,st(.075,.040,z+b*.05)*.92)
    # tail: pale underneath, rust at the tip
    t = st(-.415,-.44,x); c = mix(c,mix(rgb(216,184,136),rgb(206,152,96),st(-.35,.45,n[:,2]+a)),t); c = mix(c,rgb(160,92,42),t*st(-.690,-.755,x+a*.04))
    # the head
    hd = st(-.115,-.045,q[:,0]+.35*np.minimum(0,q[:,2]+.03)+a*.02); h = mix(rgb(212,160,92),rgb(228,190,130),st(-.03,.04,q[:,0])); h = mix(h,rgb(200,142,74),st(.030,.060,ay)*st(-.015,.03,q[:,2])*.85); h = mix(h,rgb(184,126,68),np.exp(-(y/.0050)**2)*st(-.03,.0,q[:,0])*st(.080,.055,q[:,0])*st(.01,.03,q[:,2])*.8)
    h = mix(h,white,ball(qa,(.056,.0270,.0400),.021,.9)*.92); h = mix(h,rgb(240,234,216),ball(qa,(.020,.062,-.018),.040,.8)*.90); h = mix(h,white,st(-.005,-.030,q[:,2]+.10*q[:,0])*st(.030,.075,q[:,0])*.92)
    h = mix(h,rgb(222,182,122),st(.018,.006,ay)*st(.06,.09,q[:,0])*st(-.02,-.004,q[:,2])*.9); h = mix(h,rgb(196,146,90),ball(qa,(.058,.034,.0135),.0260,.5)*.60); h = mix(h,rgb(226,204,158),st(-.062,-.085,q[:,2])*.9); c = mix(c,h,hd)
    # ears: orange outside with a darker edge, bare and dark inside
    ear = et >= 0; e = mix(rgb(214,158,90),rgb(178,112,54),st(.35,1,et+a*.5)); e = mix(e,rgb(150,92,66),(ei>.5)*.85); c = np.where(ear[:,None],e,c)
    # skin: lips, mouth, pads, rims of the eyes
    fur = np.ones(len(p)); m = mouth(p); face = (np.linalg.norm(q-[.08,0,-.05],axis=1)<.10); lip = face*st(.0052,.0030,m+f*.0012); c = mix(c,rgb(40,30,30),lip); fur *= 1-lip; ins = face*st(.0010,.0,m)*st(.0,.004,ay*0+.004); c = mix(c,mix(rgb(112,50,52),rgb(70,30,32),st(.09,.05,q[:,0])),ins)
    r = np.linalg.norm(qa-(EYE[0]-HEAD),axis=1); rim = st(EYE[1]+.0060,EYE[1]+.0030,r+.0012*f+.0012*(qa[:,2]-.0162>.004)); c = mix(c,rgb(34,22,17),rim); c = mix(c,rgb(70,42,24),np.exp(-((qa[:,1]-.0200+.25*(qa[:,0]-.066))/.0042)**2-((qa[:,2]-.0118)/.0036)**2)*st(.05,.06,qa[:,0])*.85); fur *= 1-rim; ns = st(.0215,.0185,np.linalg.norm((qa-[.160,0,-.0065])*[1,.92,1.05],axis=1)); c = mix(c,rgb(52,42,41),ns); fur *= 1-ns
    ph = np.exp(-(y/.0016)**2)*st(.140,.150,q[:,0])*st(-.050,-.040,q[:,2])*st(-.012,-.018,q[:,2]); c = mix(c,rgb(62,48,46),ph*.9)
    pad = st(-.55,-.85,n[:,2])*st(.022,.012,z); c = mix(c,rgb(62,52,50),pad); fur *= 1-pad
    fur = np.where(ear&(ei>.5),.45,fur); return c*(1+.16*f+.22*b)[:,None],fur

def length(P, N, W, ID, et, ei):
    from beasts import st
    x,y,z = P.T; ay = np.abs(y); q = P-HEAD; w = lambda *n: sum(W[:,ID[i]] for i in n); tail = w(*[f"T{i}" for i in range(6)]); L = np.full(len(P),.0190)
    L += .010*st(.14,.24,x)*st(.36,.44,z); L += .012*st(.0,.7,N[:,0])*st(.20,.28,x)*st(.34,.40,z)*st(.68,.60,z); L += .013*st(.1,.8,-N[:,0])*st(-.24,-.32,x)*st(.20,.26,z)*(1-tail)
    leg = st(.34,.24,z)*(1-tail); L = L*(1-leg)+.0095*leg; L += .006*leg*st(.1,.8,-N[:,0])*st(.05,.12,z); L = L*(1-st(.10,.05,z))+.0048*st(.10,.05,z); L = L*(1-tail)+tail*(.030+.010*st(.1,-.7,N[:,2]))*(1-.55*st(-.69,-.79,x))
    hd = st(-.105,-.035,q[:,0]+.35*np.minimum(0,q[:,2]+.03)); hl = .0100+.0075*st(.0,.05,ay)*st(.02,-.03,q[:,2])*st(.05,.0,q[:,0]); hl = hl*(1-st(.01,.06,q[:,0]))+.0042*st(.01,.06,q[:,0]); hl = hl*(1-st(.08,.12,q[:,0]))+.0026*st(.08,.12,q[:,0]); L = L*(1-hd)+hl*hd
    c = np.array(COLLAR[0]); ax = np.array(COLLAR[1]); near = np.abs((P-c)@ax)*1.; L *= 1-.86*st(.034,.013,near)*(np.linalg.norm(P-c,axis=1)<.16)
    return np.where(et>=0,np.where(ei>.5,.0030,.0062),L)

COLLAR = ((.322,0,.580),(.800,0,.600))
def parts(add, J, g):
    from parts import sphere,tube,cone,clay_mesh; from beasts import rgb,mix,st; H = lambda x,y,z: HEAD+np.array([x,y,z]); C,A = np.array(COLLAR[0]),np.array(COLLAR[1]); A = A/np.linalg.norm(A)
    for s in (1,-1): v,f,n = sphere(EYE[0]*[1,s,1],EYE[1],24,18); add(v,f,rgb(60,36,22),"head",1,n)
    def nose(c):
        c.put(ell(H(.1570,0,-.0055),(.0125,.0150,.0128)),.004).put(ell(H(.1545,.0108,-.0082),(.0120,.0086,.0092)),.007).put(ell(H(.150,0,-.004),(.012,.015,.012)),.006)
        c.cut(ell(H(.1700,.0084,-.0078),(.0070,.0040,.0045),rot(.55)),.0022).cut(ell(H(.1650,.0160,-.0112),(.0090,.0040,.0018),rot(.9)),.0016).cut(ell(H(.1735,0,-.0170),(.0060,.0008,.0100)),.0018)
    v,f,n = clay_mesh(nose,H(.13,0,-.03),H(.182,.03,.02),.0008,1700); w = np.minimum(np.linalg.norm((np.abs(v-HEAD)*[1,1,1]-[.1690,.0088,.0078])*[.7,1,1],axis=1),1); u = v-HEAD; dark = np.exp(-((np.abs(u[:,1])-.0086)/.0040)**2-((u[:,2]+.0082)/.0042)**2)*st(.158,.164,u[:,0]); add(v,f,mix(mix(rgb(58,46,46),rgb(92,74,70),st(-.004,.008,u[:,2])),rgb(6,4,4),dark),"head",3,n)
    iv = rgb(238,228,204)
    for s in (1,-1):
        for x,y,z,d,l,r,b in ((.1085,.0148,-.0815,(.10,.12*s,1),.0165,.0036,"jaw"),(.1300,.0165,-.0440,(.02,.10*s,-1),.0150,.0036,"head")): v,f = cone(H(x,y*s,z),d,l,r); add(v,f,iv,b,3)
        for i in range(3): v,f = cone(H(.1170,(.0016+.0032*i)*s,-.0870),(.15,0,1),.0068-.0006*i,.0017); add(v,f,iv,"jaw",3); v,f = cone(H(.1420,(.0018+.0036*i)*s,-.0440),(.05,0,-1),.0062,.0019); add(v,f,iv,"head",3)
        for i in range(4): v,f = cone(H(.092-.012*i,(.0200+.0022*i)*s,-.0790+.0052*i),(0,0,1),.0080,.0052); add(v,f,iv,"jaw",3)
        for a in ((.198,.088,"F"),(-.350,.086,"H")):
            for dy,dx,r in ((-.0262,.024,.0140),(-.0095,.040,.0158),(.0095,.040,.0158),(.0262,.024,.0140)): v,f = cone((a[0]+dx+.0145,(a[1]+dy*1.05)*s,.0170),(1,.0,-.55),.0135,.0036,(0,0,-.004)); add(v,f,rgb(58,48,44),f"{a[2]}{'L' if s>0 else 'R'}4",3)
    # tongue
    t = np.linspace(0,1,12); mid = [H(.040+.099*s,0,-.0590-.0180*s+.0030*math.sin(s*3.1)-.0120*max(0,s-.72)/.28) for s in t]; n = 12; v = []; f = []
    for i,s in enumerate(t):
        w = .0205*(1-.10*s)*(1-max(0,(s-.72)/.28)**2.2)**.5+.0008
        for sd in (1,-1):
            for k in range(n+1): u = k/n*2-1; v.append(mid[i]+np.array([0,u*w,sd*.0032*(1-u*u)**.5-.0026*math.exp(-(u/.16)**2)*(sd>0)+.0030*u*u]))
    m = n+1
    for i in range(len(t)-1):
        for sd in (0,1):
            for k in range(n): a = (2*i+sd)*m+k; b = a+2*m; q = [(a,b,b+1),(a,b+1,a+1)]; f += q if sd == 0 else [x[::-1] for x in q]
    v = np.array(v); add(v,f,mix(rgb(206,104,108),rgb(158,66,74),np.exp(-(v[:,1]/.004)**2)*.6),"jaw",4)
    # collar, fitted to his neck
    s1 = np.cross([0,1.,0],A); s2 = np.array([0,1.,0]); R = []; nn = 56
    for i in range(nn):
        a = 2*math.pi*i/nn; dr = s1*math.cos(a)+s2*math.sin(a); r = np.linspace(.03,.17,141); val = sample(g["d"],g["lo"],g["h"],C+dr*r[:,None]); R.append(r[np.argmax(val>0)])
    R = np.array(R); R = (R+np.roll(R,1)+np.roll(R,-1)+np.roll(R,2)+np.roll(R,-2))/5+.0100; v,f = [],[]
    for i in range(nn):
        a = 2*math.pi*i/nn; dr = s1*math.cos(a)+s2*math.sin(a)
        for w,o in ((-.0105,0),(-.0105,.0026),(.0105,.0026),(.0105,0)): v.append(C+dr*(R[i]+o)+A*w)
        for k in range(4): b = i*4+k; c = i*4+(k+1)%4; e = 4*nn; f += [(b,(b+4)%e,(c+4)%e),(b,(c+4)%e,c)]
    add(v,f,rgb(34,35,40),"neck2",5)
    i = int(np.argmin([(s1*math.cos(2*math.pi*k/nn))[2] for k in range(nn)])); a = 2*math.pi*i/nn; dr = s1*math.cos(a)+s2*math.sin(a); at = C+dr*(R[i]+.004); J["tag"] = at
    metal = rgb(196,186,168); ring = lambda c,r,w,u1,u2,n=22: tube([c+u1*r*math.cos(2*math.pi*k/n)+u2*r*math.sin(2*math.pi*k/n) for k in range(n+1)],[w]*(n+1),7,False)
    side = np.array([0,1.,0]); dn = np.array([.30,0,-.954]); fw = np.cross(side,dn); fw *= np.sign(fw[0]); v,f = ring(at+dr*.002,.0068,.0014,A,dr); add(v,f,metal,"neck2",6); c1 = at+dn*.0125; v,f = ring(c1,.0105,.0011,side,dn); add(v,f,metal,"tag",6)
    # the bone-shaped tag that says his name
    c2 = c1+dn*.0225; pr = []; 
    for k in range(48):
        th = 2*math.pi*k/48; X,Y = math.cos(th),math.sin(th); w,hh = .0205,.0090; px,py = w*np.sign(X)*min(1,abs(X)*1.15),hh*np.sign(Y)*min(1,abs(Y)*1.5); lob = max(0,abs(X)-.55)/.45; pr.append((px+np.sign(X)*.0025*lob*(1-abs(Y))**0*abs(Y)*1.2,py*(1+.42*st(.52,.80,abs(X)))*(1-.36*math.exp(-(Y/.22)**2)*st(.8,.95,abs(X)))))
    v = []; uv = []
    for o in (.0009,-.0009):
        v.append(c2+fw*o); uv.append((.5,.5))
        for px,py in pr: v.append(c2+side*px-dn*py+fw*o); uv.append((.5+(px if o > 0 else -px)/.050,.5+py/.030))
    m = 49; f = [(0,1+k,1+(k+1)%48) for k in range(48)]+[(m,m+1+(k+1)%48,m+1+k) for k in range(48)]+[t for k in range(48) for t in ((1+k,m+1+k,m+1+(k+1)%48),(1+k,m+1+(k+1)%48,1+(k+1)%48))]
    va = np.array(v); no = np.concatenate([np.tile(fw,(m,1)),np.tile(-fw,(m,1))]); add(va,f,metal,"tag",7,no,uv)

def whiskers():
    r = np.random.default_rng(4); L = []
    for s in (1,-1):
        for i in range(9): b = HEAD+np.array([.120+.022*r.random(),(.0290+.003*r.random())*s,-.030-.014*r.random()]); d = np.array([-.25-.3*r.random(),1.*s,-.25+.4*r.random()]); d /= np.linalg.norm(d); l = .026+.016*r.random(); L.append([b+d*l*t+np.array([-.25,0,-.30])*l*t*t for t in (0,.35,.7,1)])
    return np.array(L)
