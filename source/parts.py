"""Small solid pieces the animals share: balls, cones, tubes and bands."""
from sculpt import *
def sphere(c, r, n=20, m=14):
    v = [(math.sin(math.pi*j/m)*math.cos(2*math.pi*i/n),math.sin(math.pi*j/m)*math.sin(2*math.pi*i/n),math.cos(math.pi*j/m)) for j in range(m+1) for i in range(n)]; v = np.array(v); f = []
    for j in range(m):
        for i in range(n): a,b = j*n+i,j*n+(i+1)%n; f += [(a,a+n,b+n),(a,b+n,b)]
    return v*r+np.array(c), np.array(f), v
def tube(pts, rad, n=8, cap=True, flat=None):
    """a round (or flattened) rod through points, with a radius at each"""
    P = np.array(pts,float); v,f = [],[]; up = np.array([0,0,1.])
    for i,p in enumerate(P):
        t = P[min(i+1,len(P)-1)]-P[max(i-1,0)]; t /= np.linalg.norm(t)+1e-12; a = np.cross(up,t); a = np.array([0,1.,0]) if np.linalg.norm(a) < .1 else a/np.linalg.norm(a); b = np.cross(t,a)
        for k in range(n): w = 2*math.pi*k/n; v.append(p+a*rad[i]*math.cos(w)*(flat[i] if flat is not None else 1)+b*rad[i]*math.sin(w))
    for i in range(len(P)-1):
        for k in range(n): a,b = i*n+k,i*n+(k+1)%n; f += [(a,b,b+n),(a,b+n,a+n)]
    if cap: v += [P[0],P[-1]]; m = len(P)*n; f += [(m,(k+1)%n,k) for k in range(n)]+[(m+1,m-n+k,m-n+(k+1)%n) for k in range(n)]
    return np.array(v),np.array(f)
def cone(a, d, l, r, bend=(0,0,0), n=8):
    a = np.array(a,float); d = np.array(d,float); d /= np.linalg.norm(d); t = np.linspace(0,1,5); return tube([a+d*l*s+np.array(bend)*s*s for s in t],[r*(1-s)**.75+r*.04 for s in t],n)
def clay_mesh(put, lo, hi, h, target=900):
    """sculpt something small and hand it back as points and triangles"""
    import bpy
    c = Clay(lo,hi,h); put(c); p,q,d,l = skin(c); me = bpy.data.meshes.new("s"); me.from_pydata(p.tolist(),[],q.tolist()); o = bpy.data.objects.new("s",me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d","DECIMATE"); m.ratio = min(1,target/len(q)); m.use_collapse_triangulate = True; e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.array([x.co for x in e.vertices]); f = np.array([[*t.vertices] for t in e.polygons]); bpy.data.objects.remove(o); return v,f,slope(d,l,h,v,h*1.5)
