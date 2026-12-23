"""Tests the stairs and the indoor routes like a person would use them. No pictures, about a minute.
Run: blender -b --factory-startup --python-exit-code 1 -P check.py"""
import os, sys, math, time
HERE=os.path.dirname(os.path.abspath(__file__)); os.environ["HOUSE_WEB"]="1"; sys.argv=["x","--","/tmp"]
src=open(os.path.join(HERE,"house.py")).read().split("# ================= cameras")[0]; __file__=os.path.join(HERE,"house.py"); exec(compile(src,"house.py","exec"))
from mathutils.bvhtree import BVHTree
SOFT=("plant ","rug","fig","cascade"); bpy.context.view_layer.update(); V,F,N=[],[],[]
for o in sc.collection.all_objects:
    if o.type!='MESH' or o.name.startswith(SOFT) or o.name in MOVES: continue
    M=o.matrix_world; b=len(V); V+=[M@v.co for v in o.data.vertices]
    for p in o.data.polygons: F.append([b+i for i in p.vertices]); N.append(o.name)
T=BVHTree.FromPolygons(V,F); UP,DN=Vector((0,0,1)),Vector((0,0,-1)); bad=0; FT=3.28084
def fail(*a):
    global bad; bad+=1; print("FAIL",*a)
# 1. every flight: even steps, comfortable proportions, headroom over each nosing and landing
for k,(za,zb,n) in enumerate(FLIGHTS):
    rise=(zb-za)/n; run=rise/SLOPE; low=(99,0)
    for i in range(n+4):
        y=SY+run*i-.03 if i<n else LANDS[k]+.25*(i-n+1); z=za+rise*min(i+1,n)
        for x in (SX0+.12,(SX0+SX1)/2,SX1-.12):
            h=T.ray_cast(Vector((x,y,z+.02)),UP,6); H=h[3]+.02 if h[0] else 9; low=min(low,(H,round(y,2),N[h[2]] if h[0] else "sky"))
            g=T.ray_cast(Vector((x,y+.04,z+.3)),DN,.5)
            if g[0] is None or abs(g[0].z-z)>.025: fail("flight",k,"no tread where expected",round(x,2),round(y,2),round(z,2),g[0])
    w=SX1-SX0-.1; print(f"FLIGHT {k}: {n} risers of {rise/.0254:.2f} in, treads {run/.0254:.2f} in, clear width {w/.0254:.0f} in, lowest headroom {low[0]*FT:.2f} ft at y={low[1]} under {low[2]}")
    if low[0]<2.032: fail("flight",k,"headroom",low)
    if not(.10<=rise<=.1969 and run>=.254 and w>=.914): fail("flight",k,"proportions")
# 2. walk indoors only, from the basement to every room, 5 cm at a time, 6 ft 6 of clear height, 16 in body
C=.05; IN=lambda x,y,z: (z<-1 and -3<x<12 and -12<y<7) or (-1<=z<2.9 and -5.2<x<7 and -3.7<y<7.8) or (2.9<=z<6.4 and -9.3<x<12.2 and 0<y<10.4) or (z>=6.4 and -4.5<x<10.6 and -1.2<y<8) or (z>=6.4 and -2.6<x<-.4 and 7.7<y<10)
ring=[Vector((math.cos(a*math.pi/4),math.sin(a*math.pi/4),0)) for a in range(8)]
def stand(x,y,z):
    h=T.ray_cast(Vector((x,y,z+.30)),DN,.62)
    if h[0] is None or abs(h[1].z)<.55: return None
    f=h[0].z
    if T.ray_cast(Vector((x,y,f+.3)),UP,1.68)[0] is not None: return None
    for q in (.55,1.1,1.6):
        if any(T.ray_cast(Vector((x,y,f+q)),d,.20)[0] is not None for d in ring): return None
    return f
st=(-.2,-6.4); z=stand(*st,G); assert z is not None,"start is blocked"; seen={(round(st[0]/C),round(st[1]/C),round(z*2)):z}; todo=[(round(st[0]/C),round(st[1]/C),z)]; par={}
q_=0
while q_<len(todo):
    i,j,z=todo[q_]; q_+=1
    for a,b in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
        if any(abs(seen.get((a,b,round(z*2)+q),99)-z)<.4 for q in (-1,0,1)) or not IN(a*C,b*C,z): continue
        f=stand(a*C,b*C,z)
        if f is None or abs(f-z)>.23: continue
        seen[(a,b,round(f*2))]=f; todo.append((a,b,f))
print("indoor spots",len(seen))
for n,x,y,z in (("Bunk nook",-.6,-3.2,G),("Small bath",3.5,-2.4,G),("Garage",5.0,-8.3,G),("Mudroom",4.6,-1.5,.03),("Workshop",-.2,-2.8,.03),("Kitchen",-1.5,6.3,z2),("Living",-6,3.6,z2),("Pantry",3.3,9.2,z2),("Family bath",5.6,7.2,z2),("Toilet room",7.2,9.1,z2),("Family shower",5.8,9.4,z2),("Laundry",9.0,8.0,z2),("Lounge",10.6,7.4,z2),("Kid 1",5.0,3.5,z2),("Kid 2",9.1,3.5,z2),("Bedroom",4.6,.6,z3),("Dressing",4.0,4.4,z3),("Bath",7.6,3.6,z3),("Study",-2.0,4.4,z3),("Wine cellar",4.0,.4,G),("Toilet room upstairs",6.8,7.2,z3),("Hidden room",-1.4,8.9,z3)):
    d=min((math.hypot(a*C-x,b*C-y) for (a,b,_),f in seen.items() if abs(f-z)<.3),default=99); print("ROUTE",n,"ok" if d<.45 else "NOT REACHED",round(d,2)); d<.45 or fail("route",n)
sys.exit(f"{bad} problems") if bad else print("ALL GOOD")
