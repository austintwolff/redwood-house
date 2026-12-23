"""Looks in every direction from inside every room and lists places where the hillside shows in front of a wall or floor. About a minute.
Run: blender -b --factory-startup --python-exit-code 1 -P pokes.py"""
import os, sys, math
HERE=os.path.dirname(os.path.abspath(__file__)); os.environ["HOUSE_WEB"]="1"; sys.argv=["x","--","/tmp"]
src=open(os.path.join(HERE,"house.py")).read().split("# ================= cameras")[0]; __file__=os.path.join(HERE,"house.py"); exec(compile(src,"house.py","exec"))
from mathutils.bvhtree import BVHTree
bpy.context.view_layer.update(); V,F,N=[],[],[]
for o in sc.collection.all_objects:
    if o.type!='MESH' or o.name.startswith(("plant ","tree ","boulder")) or o is hill: continue
    M=o.matrix_world; b=len(V); V+=[M@v.co for v in o.data.vertices]
    for p in o.data.polygons: F.append([b+i for i in p.vertices]); N.append(o.name)
T=BVHTree.FromPolygons(V,F); H=BVHTree.FromPolygons([v.co.copy() for v in hill.data.vertices],[list(p.vertices) for p in hill.data.polygons]); found={}
rooms_=[(-2.8,11.8,-11.3,-4.2,-3.4),(-2.8,4.8,-3.8,-1.7,-3.4),(1.6,2.9,-1,6.5,-3.4),(3.2,6.4,-.9,1.6,-3.4),(-4.8,6.6,-3.4,1.4,.03),(1.8,3.8,1.8,7.4,.03),(-9.2,11.8,.2,7.6,3.2),(2.7,11.8,8,10.2,3.2),(-4.3,10.4,-1,7.8,6.8),(-2.5,-.5,8.2,9.9,6.8)]; dirs=[]
for i in range(700): z=1-2*(i+.5)/700; r=math.sqrt(1-z*z); a=i*2.39996; dirs.append(Vector((r*math.cos(a),r*math.sin(a),z)))
n=0
for x0,x1,y0,y1,z in rooms_:
    x=x0
    while x<=x1:
        y=y0
        while y<=y1:
            o=Vector((x,y,z+1.5)); y+=.7
            if H.ray_cast(o,Vector((0,0,1)),40)[0]: found.setdefault(("BURIED",round(x),round(y),round(z)),[0,""]); continue
            for d in dirs:
                h=H.ray_cast(o,d,16)
                if not h[0]: continue
                t=T.ray_cast(o,d,16); n+=1
                if t[0] is None or t[3]<h[3]: continue
                if not(-9.3<h[0].x<11.95 and -11.9<h[0].y<10.4): continue      # garden seen through a window
                if t[3]-h[3]<.22: k=(round(h[0].x*1.0),round(h[0].y*1.0),round(h[0].z*1.0)); f=found.setdefault(k,[0,N[t[2]]+' at '+str(tuple(round(v,2) for v in h[0]))+' seen from '+str(tuple(round(v,1) for v in o))]); f[0]+=1
        x+=.7
print("rays that met earth",n)
found={k:v for k,v in found.items() if v[0]>3 or k[0]=="BURIED"}
for k,(c,nm) in sorted(found.items(),key=lambda q:-q[1][0])[:40]: print("POKE",k,c,"in front of",nm)
found={k:v for k,v in found.items() if v[0]>3 or k[0]=="BURIED"}
print("ALL CLEAR" if not found else f"{len(found)} places"); sys.exit(1 if found else 0)
