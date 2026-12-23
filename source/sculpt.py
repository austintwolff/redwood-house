"""Clay for living things: soft shapes blended together on a fine grid, then turned into a skin.
Everything is in metres. Animals face +x with their feet on z = 0 and are the same on both sides (y)."""
import numpy as np, math

def rot(yaw=0, pitch=0, roll=0):
    """columns are the shape's own x, y, z; pitch up is positive"""
    cy,sy,cp,sp,cr,sr = math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch),math.cos(roll),math.sin(roll)
    return np.array([[cy,-sy,0],[sy,cy,0],[0,0,1]]) @ np.array([[cp,0,-sp],[0,1,0],[sp,0,cp]]) @ np.array([[1,0,0],[0,cr,-sr],[0,sr,cr]])

class Clay:
    def __init__(s, lo, hi, h, half=True):
        s.h, s.half = h, half; lo = np.array(lo,float); hi = np.array(hi,float)
        if half: lo[1] = -6*h
        s.lo = lo; s.n = np.ceil((hi-lo)/h).astype(int)+1; s.ax = [np.float32(lo[i]+h*np.arange(s.n[i])) for i in range(3)]
        s.d = np.full(s.n, 1.0, np.float32)
    def _cut(s, lo, hi, m):
        sl = []
        for i in range(3):
            a = int(np.floor((lo[i]-m-s.lo[i])/s.h)); b = int(np.ceil((hi[i]+m-s.lo[i])/s.h))+1; sl.append(slice(max(0,a),max(0,min(s.n[i],b))))
        return tuple(sl)
    def _xyz(s, sl):
        y = s.ax[1][sl[1]]; y = np.abs(y) if s.half else y
        return s.ax[0][sl[0]][:,None,None], y[None,:,None], s.ax[2][sl[2]][None,None,:]
    def put(s, shape, k=.02, mode="add"):
        f, lo, hi = shape
        if s.half and mode == "add" and lo[1] < .02: lo = (lo[0],-1,lo[2])
        sl = s._cut(lo,hi,k+.022)
        if any(a.stop <= a.start for a in sl): return s
        n = f(*s._xyz(sl)).astype(np.float32); o = s.d[sl]
        if mode == "add": h = np.maximum(k-np.abs(o-n),0)/k; s.d[sl] = np.minimum(o,n)-h*h*k*.25
        else: n = -n; h = np.maximum(k-np.abs(o-n),0)/k; s.d[sl] = np.maximum(o,n)+h*h*k*.25
        return s
    def cut(s, shape, k=.004): return s.put(shape,k,"cut")
    def full(s):
        """both halves"""
        if not s.half: return s.d, s.lo
        z = 6; r = s.d[:,z:,:]; return np.concatenate([r[:,:0:-1,:],r],1), np.array([s.lo[0],-(r.shape[1]-1)*s.h,s.lo[2]])

def rc(a, b, ra, rb, sy=1.):
    a = np.array(a,float); b = np.array(b,float); ba = b-a; L = ba@ba; r = max(ra,rb)
    def f(x,y,z):
        px,py,pz = x-a[0],y-a[1],z-a[2]; h = np.clip((px*ba[0]+py*ba[1]+pz*ba[2])/L,0,1); return np.sqrt((px-ba[0]*h)**2+((py-ba[1]*h)*sy)**2+(pz-ba[2]*h)**2)-(ra+(rb-ra)*h)
    return f, np.minimum(a,b)-r, np.maximum(a,b)+r

def ell(c, r, R=None):
    c = np.array(c,float); r = np.array(r,float); R = np.eye(3) if R is None else R; e = np.sqrt(((R*r)**2).sum(1))
    def f(x,y,z):
        p = [x-c[0],y-c[1],z-c[2]]; q = [(R[0,i]*p[0]+R[1,i]*p[1]+R[2,i]*p[2])/r[i] for i in range(3)]
        k0 = np.sqrt(q[0]**2+q[1]**2+q[2]**2)+1e-6; k1 = np.sqrt((q[0]/r[0])**2+(q[1]/r[1])**2+(q[2]/r[2])**2)+1e-6; return k0*(k0-1)/k1
    return f, c-e, c+e

def chain(pts, sy=1.):
    """a limb: a run of (x, y, z, radius)"""
    return [rc(a[:3],b[:3],a[3],b[3],sy) for a,b in zip(pts,pts[1:])]

def limb(pts, sy=1., n=4):
    """a limb as one smooth shape: points of (x, y, z, radius) joined by a curve"""
    P = np.array(pts,float); L = np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1))]; t = np.unique(np.concatenate([np.linspace(a,b,n+1) for a,b in zip(L,L[1:])])); Q = np.stack([smooth(L,P[:,i],t) for i in range(4)],1); S = [rc(a[:3],b[:3],a[3],b[3],sy) for a,b in zip(Q,Q[1:])]
    def f(x,y,z):
        d = S[0][0](x,y,z)
        for q in S[1:]: d = np.minimum(d,q[0](x,y,z))
        return d
    return f, np.min([q[1] for q in S],0), np.max([q[2] for q in S],0)

def smooth(xs, ys, x):
    """a curve through the points without overshoot"""
    xs = np.array(xs,float); ys = np.array(ys,float); d = np.diff(ys)/np.diff(xs); m = np.zeros_like(ys); m[0],m[-1] = d[0],d[-1]
    for i in range(1,len(xs)-1): m[i] = 0 if d[i-1]*d[i] <= 0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    i = np.clip(np.searchsorted(xs,x)-1,0,len(xs)-2); h = xs[i+1]-xs[i]; t = np.clip((x-xs[i])/h,0,1)
    return (2*t**3-3*t**2+1)*ys[i]+(t**3-2*t**2+t)*h*m[i]+(-2*t**3+3*t**2)*ys[i+1]+(t**3-t**2)*h*m[i+1]

def trunk(st, egg=.12):
    """the body: stations of (x, top, bottom, half width), narrower towards the belly"""
    st = sorted(st); X = [s[0] for s in st]; lo = (X[0],-max(s[3] for s in st)*1.1,min(s[2] for s in st)); hi = (X[-1],max(s[3] for s in st)*1.1,max(s[1] for s in st))
    def f(x,y,z):
        xx = x[:,0,0]; T,B,W = (smooth(X,[s[i] for s in st],xx)[:,None,None] for i in (1,2,3)); c,hz = (T+B)/2,np.maximum((T-B)/2,.004); v = (z-c)/hz; W = np.maximum(W,.004)*(1+egg*np.clip(v,-1,1)); u = y/W
        k0 = np.sqrt(u*u+v*v)+1e-6; k1 = np.sqrt((u/W)**2+(v/hz)**2)+1e-6; d = k0*(k0-1)/k1; e = np.maximum(X[0]-x,x-X[-1]); return np.where(e>0,np.sqrt(np.maximum(d,0)**2+e*e),d)
    return f, lo, hi

def skin(clay):
    """the surface as points and quads"""
    import openvdb as vdb
    d,lo = clay.full(); g = vdb.FloatGrid(1.0); g.copyFromArray(np.clip(d,-3*clay.h,3*clay.h)/clay.h+0.0); p,q = g.convertToQuads(0.0); return p*clay.h+lo, q[:,::-1].astype(int), d, lo

def sample(d, lo, h, p):
    u = np.clip((p-lo)/h,0,np.array(d.shape)-1.001); i = u.astype(int); f = u-i; r = 0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): r = r+d[i[:,0]+a,i[:,1]+b,i[:,2]+c]*(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
    return r

def slope(d, lo, h, p, e=None):
    e = e or h*1.2; n = np.stack([sample(d,lo,h,p+np.eye(3)[i]*e)-sample(d,lo,h,p-np.eye(3)[i]*e) for i in range(3)],1); return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
