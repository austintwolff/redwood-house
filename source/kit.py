"""Toolkit: materials, shape helpers, plants, furniture and music gear. Everything is generated, nothing downloaded."""
import bpy, bmesh, math, random
from mathutils import Vector, noise
sc = bpy.context.scene
rnd = random.uniform
# ------------------------------------------------------------------ materials
class NT:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes["Principled BSDF"]; s.co = None
    def n(s, kind, **k):
        x = s.t.nodes.new("ShaderNode"+kind)
        for a,v in k.items(): setattr(x, a, v)
        return x
    def l(s, a, b): s.t.links.new(a, b)
    def pos(s, sx=1, sy=1, sz=1):
        if not s.co: s.co = s.n("TexCoord")
        mp = s.n("Mapping"); mp.inputs["Scale"].default_value = (sx,sy,sz); s.l(s.co.outputs["Object"], mp.inputs["Vector"]); return mp.outputs[0]
    def noise(s, vec, scale=1, detail=5, dist=0):
        x = s.n("TexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail; x.inputs["Distortion"].default_value = dist; s.l(vec, x.inputs["Vector"]); return x.outputs[0]
    def ramp(s, f, stops):
        x = s.n("ValToRGB"); e = x.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q,(p,c) in zip(e, stops): q.position = p; q.color = (*c,1) if len(c) == 3 else c
        s.l(f, x.inputs[0]); return x.outputs[0]
    def mix(s, a, b, f, mode="MIX"):
        x = s.n("Mix", data_type="RGBA", blend_type=mode)
        for sock,v in ((x.inputs[0],f),(x.inputs[6],a),(x.inputs[7],b)):
            if isinstance(v,(int,float)): sock.default_value = v
            elif isinstance(v,tuple): sock.default_value = (*v,1)
            else: s.l(v, sock)
        return x.outputs[2]
    def math(s, op, a, b=0):
        x = s.n("Math", operation=op)
        for sock,v in ((x.inputs[0],a),(x.inputs[1],b)):
            if isinstance(v,(int,float)): sock.default_value = v
            else: s.l(v, sock)
        return x.outputs[0]
    def bump(s, h, strength=.3, dist=.01):
        x = s.n("Bump"); x.inputs["Strength"].default_value = strength; x.inputs["Distance"].default_value = dist; s.l(h, x.inputs["Height"]); s.l(x.outputs[0], s.b.inputs["Normal"])
    def set(s, **k):
        for a,v in k.items():
            i = s.b.inputs[a.replace("_"," ")]
            if hasattr(v,"links"): s.l(v, i)
            else: i.default_value = (*v,1) if isinstance(v,tuple) else v
def done(t, c): t.m.diffuse_color = (*c,1); return t.m
def plain(name, c, rough=.6, metal=0, coat=0, emit=0):
    t = NT(name); t.set(Base_Color=c, Roughness=rough, Metallic=metal, Coat_Weight=coat)
    if emit: t.set(Emission_Color=c, Emission_Strength=emit)
    return done(t,c)
def brick(t, axes, bw, bh, gap, warp=0):
    if not t.co: t.co = t.n("TexCoord")
    src = t.co.outputs["Object"]
    if warp:
        nz = t.n("TexNoise"); nz.inputs["Scale"].default_value = 5; t.l(src, nz.inputs["Vector"]); v = t.n("VectorMath", operation="MULTIPLY_ADD"); t.l(nz.outputs["Color"], v.inputs[0]); v.inputs[1].default_value = (warp,)*3; t.l(src, v.inputs[2]); src = v.outputs[0]
    sp = t.n("SeparateXYZ"); t.l(src, sp.inputs[0]); d = {"x":sp.outputs[0],"y":sp.outputs[1],"z":sp.outputs[2],"s":t.math("ADD", sp.outputs[0], sp.outputs[1])}
    cb = t.n("CombineXYZ"); t.l(d[axes[0]], cb.inputs[0]); t.l(d[axes[1]], cb.inputs[1])
    b = t.n("TexBrick"); t.l(cb.outputs[0], b.inputs["Vector"]); b.offset = .37
    if warp > .03: b.squash = .55; b.squash_frequency = 3; b.offset_frequency = 2
    for k,v in (("Scale",1),("Brick Width",bw),("Row Height",bh),("Mortar Size",gap),("Mortar Smooth",.3)): b.inputs[k].default_value = v
    b.inputs["Color1"].default_value = (0,0,0,1); b.inputs["Color2"].default_value = (1,1,1,1); b.inputs["Mortar"].default_value = (.5,.5,.5,1)
    return b.outputs["Color"], b.outputs["Fac"]
def planks(name, dark, mid, light, axes, length, width, gap, rough=.45, coat=0):
    t = NT(name); rand, fac = brick(t, axes, length, width, gap); a = "z" if axes[0]=="z" else axes[0]; k = "xyz".index(a)
    def along(f, l): q = [f]*3; q[k] = l; return t.pos(*q)
    shift = t.n("VectorMath", operation="ADD"); t.l(along(13,.55), shift.inputs[0]); cs = t.n("CombineXYZ"); [t.l(t.math("MULTIPLY", rand, v), cs.inputs[i]) for i,v in enumerate((37,53,71))]; t.l(cs.outputs[0], shift.inputs[1])      # no two boards share a pattern
    fig = t.noise(shift.outputs[0], 1, 4, 1.6); fib = t.noise(along(150,2.2), 1, 4, .2); pore = t.noise(along(330,7), 1, 2)
    f = t.math("ADD", t.math("ADD", t.math("MULTIPLY", fig, .62), t.math("MULTIPLY", fib, .30)), t.math("MULTIPLY", rand, .22)); col = t.ramp(f, [(.36,dark),(.56,mid),(.78,light)])
    col = t.mix(col, t.ramp(pore,[(.30,(.62,.56,.52)),(.46,(1,1,1))]), .8, "MULTIPLY"); col = t.mix(col, tuple(v*.16 for v in dark), fac)
    t.set(Base_Color=col, Coat_Weight=coat, Coat_Roughness=.35, Specular_IOR_Level=.35, Roughness=t.ramp(fib,[(.3,(min(1,rough+.10),)*3),(.7,(rough-.05,)*3)]))
    t.bump(t.math("SUBTRACT", t.math("ADD", t.math("MULTIPLY", fib, .22), t.math("ADD", t.math("MULTIPLY", pore, .12), t.math("MULTIPLY", rand, .18))), fac), .5, .005); return done(t, mid)
def solidwood(name, dark, mid, light, rough=.42, coat=.06, along="x"):
    t = NT(name); at = t.n("Attribute"); at.attribute_name = "grain"; t.co = t.n("TexCoord"); P_ = t.co.outputs["Object"]; dt = t.n("VectorMath", operation="DOT_PRODUCT"); t.l(P_, dt.inputs[0]); t.l(at.outputs["Vector"], dt.inputs[1])
    def grain(across, l, det, dist):                 # "grain" is the direction of the longest edge, see set_grain()
        a = t.n("VectorMath", operation="SCALE"); t.l(P_, a.inputs[0]); a.inputs["Scale"].default_value = across; b = t.n("VectorMath", operation="SCALE"); t.l(at.outputs["Vector"], b.inputs[0]); t.l(t.math("MULTIPLY", dt.outputs["Value"], l-across), b.inputs["Scale"]); c = t.n("VectorMath", operation="ADD"); t.l(a.outputs[0], c.inputs[0]); t.l(b.outputs[0], c.inputs[1]); return t.noise(c.outputs[0], 1, det, dist)
    fig,fib,pore = grain(9,.7,4,1.8),grain(120,2.4,4,.2),grain(300,8,2,0); f = t.math("ADD", t.math("MULTIPLY", fig, .66), t.math("MULTIPLY", fib, .36))
    t.set(Base_Color=t.mix(t.ramp(f, [(.36,dark),(.52,mid),(.70,light)]), t.ramp(pore,[(.30,(.5,.45,.42)),(.47,(1,1,1))]), .75, "MULTIPLY"), Roughness=t.ramp(fib,[(.3,(rough+.08,)*3),(.7,(rough-.05,)*3)]), Coat_Weight=coat, Coat_Roughness=.35, Specular_IOR_Level=.4); t.bump(t.math("ADD",t.math("MULTIPLY",fib,.6),t.math("MULTIPLY",pore,.5)),.16,.002); return done(t,mid)
def fabric(name, c, c2=None, scale=260, bumpy=.35, crease=.22):
    t = NT(name); w = t.noise(t.pos(), scale, 2); big = t.noise(t.pos(), 5, 3); c2 = c2 or tuple(v*.72 for v in c)
    cr = t.n('TexNoise', noise_type='RIDGED_MULTIFRACTAL'); cr.inputs['Scale'].default_value = 3.1; cr.inputs['Detail'].default_value = 3; cr.inputs['Distortion'].default_value = .7; t.l(t.pos(1,1.7,1.2), cr.inputs['Vector'])
    t.set(Base_Color=t.mix(t.ramp(w,[(.35,c2),(.65,c)]), tuple(min(1,v*1.12) for v in c), t.math('MULTIPLY',big,.35)), Roughness=.95, Sheen_Weight=.25); b1 = t.n('Bump'); b1.inputs['Strength'].default_value = crease; b1.inputs['Distance'].default_value = .02; t.l(cr.outputs[0], b1.inputs['Height']); b2 = t.n('Bump'); b2.inputs['Strength'].default_value = bumpy; b2.inputs['Distance'].default_value = .002; t.l(w, b2.inputs['Height']); t.l(b1.outputs[0], b2.inputs['Normal']); t.l(b2.outputs[0], t.b.inputs['Normal']); return done(t,c)
def leafmat(name, a, b, trans=.35):
    t = NT(name); oi = t.n("ObjectInfo"); nz = t.noise(t.pos(), 2.2, 3); f = t.math("ADD", t.math("MULTIPLY", nz, .7), t.math("MULTIPLY", oi.outputs["Random"], .35)); col = t.ramp(f, [(.3,a),(.75,b)]); t.set(Base_Color=col, Roughness=.75, Specular_IOR_Level=.25)
    tr = t.n("BsdfTranslucent"); t.l(t.mix(col, (1,1,.5), .15), tr.inputs[0]); mx = t.n("MixShader"); mx.inputs[0].default_value = trans; out = t.t.nodes["Material Output"]; t.l(t.b.outputs[0], mx.inputs[1]); t.l(tr.outputs[0], mx.inputs[2]); t.l(mx.outputs[0], out.inputs[0]); return done(t,a)

def ledge(t, bw, bh, gap, seed, wob):                    # brick pattern whose courses change height and whose edges are chipped, not wavy
    if not t.co: t.co = t.n("TexCoord")
    sp = t.n("SeparateXYZ"); t.l(t.co.outputs["Object"], sp.inputs[0]); u = t.math("ADD", t.math("ADD", sp.outputs[0], sp.outputs[1]), seed); z = sp.outputs[2]
    chip = t.math("SUBTRACT", t.noise(t.pos(), 19, 5), .5); chip2 = t.math("SUBTRACT", t.noise(t.pos(1,1,1), 13, 4), .5)
    z2_ = t.math("ADD", t.math("ADD", z, t.math("MULTIPLY", t.math("SINE", t.math("MULTIPLY", z, 13.7)), .021)), t.math("ADD", t.math("MULTIPLY", t.math("SINE", t.math("MULTIPLY", z, 31.3)), .010), t.math("MULTIPLY", chip, wob)))
    cb = t.n("CombineXYZ"); t.l(t.math("ADD", u, t.math("MULTIPLY", chip2, wob*1.5)), cb.inputs[0]); t.l(z2_, cb.inputs[1]); b = t.n("TexBrick"); t.l(cb.outputs[0], b.inputs["Vector"]); b.offset = .41; b.squash = .62; b.squash_frequency = 3; b.offset_frequency = 2
    for k,v in (("Scale",1),("Brick Width",bw),("Row Height",bh),("Mortar Size",gap),("Mortar Smooth",.55)): b.inputs[k].default_value = v
    b.inputs["Color1"].default_value = (0,0,0,1); b.inputs["Color2"].default_value = (1,1,1,1); b.inputs["Mortar"].default_value = (.5,.5,.5,1); return b.outputs["Color"], b.outputs["Fac"]
t = NT("ledgestone"); rand, fac = ledge(t, .52, .086, .0045, 0, .013); big = t.noise(t.pos(), .8, 4); fine = t.noise(t.pos(), 21, 9); vein = t.noise(t.pos(2.5,2.5,16), 2.2, 6, .6)
tone = t.math("ADD", t.math("MULTIPLY",rand,.66), t.math("ADD", t.math("MULTIPLY",big,.18), t.math("MULTIPLY",vein,.20))); col = t.ramp(tone, [(.16,(.17,.135,.10)),(.32,(.30,.235,.165)),(.48,(.40,.335,.25)),(.62,(.30,.275,.24)),(.78,(.47,.395,.29)),(.92,(.38,.29,.195))])
col = t.mix(col, t.ramp(fine,[(.28,(.50,.47,.44)),(.62,(1,1,1))]), .7, "MULTIPLY"); t.set(Base_Color=t.mix(col,(.045,.037,.030),fac), Roughness=.92, Specular_IOR_Level=.25)
t.bump(t.math("SUBTRACT", t.math("ADD", t.math("ADD", t.math("MULTIPLY",fine,.40), t.math("MULTIPLY",vein,.35)), t.math("MULTIPLY",rand,.9)), t.math("MULTIPLY",fac,1.5)), 1, .030); STONE = done(t,(.33,.27,.21))
t = NT("stone paving"); rand, fac = brick(t, "xy", 1.25, .78, .008, .02); fine = t.noise(t.pos(), 7, 9); col = t.ramp(t.math("ADD", t.math("MULTIPLY",rand,.4), t.math("MULTIPLY",fine,.6)), [(.25,(.21,.18,.15)),(.5,(.35,.31,.26)),(.75,(.47,.42,.35))])
t.set(Base_Color=t.mix(col,(.07,.06,.05),fac), Roughness=.7); t.bump(t.math("SUBTRACT",t.math("MULTIPLY",fine,.3),fac), .5, .008); PAVE = done(t,(.40,.35,.29))
WOOD = planks("cedar siding", (.15,.055,.02), (.33,.14,.055), (.50,.25,.11), "zs", 3.4, .14, .003, .62); DECK = planks("deck boards", (.20,.105,.052), (.36,.205,.105), (.48,.30,.17), "xy", 3.8, .14, .005, .6)
FLOOR = planks("oak floor", (.27,.145,.065), (.43,.255,.125), (.56,.36,.195), "xy", 2.6, .19, .0014, .44, .05); SOFFIT = planks("cedar ceiling", (.23,.115,.052), (.41,.23,.115), (.56,.35,.19), "yx", 3.6, .13, .003, .66)
WALNUT = solidwood("walnut", (.045,.018,.008), (.13,.055,.024), (.23,.11,.052)); BEAM = solidwood("beams", (.075,.033,.015), (.17,.080,.037), (.27,.14,.068), .55, 0, "y"); TEAK = solidwood("teak", (.20,.085,.03), (.34,.16,.065), (.46,.25,.11)); OAKW = solidwood("light oak", (.34,.20,.10), (.50,.33,.18), (.62,.45,.27))
ROOF = plain("dark bronze", (.028,.024,.021), .42, .6); STEEL = plain("steel", (.55,.55,.55), .28, 1); BRASS = plain("brass", (.62,.40,.14), .26, 1); BLACK = plain("black", (.012,.012,.013), .38); RUBBER = plain("matte black", (.018,.018,.018), .85); LEATHER = fabric("leather", (.23,.085,.03), (.15,.05,.018), 60, .12); LEATHER.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .42
t = NT("plaster"); nz = t.noise(t.pos(), 28, 6); t.set(Base_Color=(.77,.735,.67), Roughness=.92); t.bump(nz,.08,.004); PLASTER = done(t,(.77,.73,.67))
WHITE = plain("porcelain", (.84,.83,.80), .16, 0, .4); t = NT("quartz"); nz = t.noise(t.pos(), 1.6, 9, 2.2); t.set(Base_Color=t.ramp(nz,[(.42,(.80,.775,.73)),(.5,(.50,.46,.41)),(.54,(.82,.80,.76))]), Roughness=.18); QUARTZ = done(t,(.8,.78,.74))
CREAM = fabric("cream boucle", (.74,.67,.56), (.56,.49,.39), 95, .7); SAGEF = fabric("sage linen", (.24,.28,.19)); RUST = fabric("rust wool", (.42,.135,.045)); OCHRE = fabric("ochre wool", (.55,.32,.07)); NAVY = fabric("deep teal", (.03,.10,.115)); LINEN = fabric("white linen", (.80,.77,.71), (.70,.67,.61), 300, .15); CHAR = fabric("charcoal", (.055,.052,.05)); JUTE = fabric("jute rug", (.50,.385,.25), (.34,.25,.155), 70, .9)
SOFT = CREAM
def glassmat(name, tint=(.965,.985,.975), rough=0):
    t = NT(name); g = t.n("NewGeometry"); fr = t.n("Fresnel"); t.l(t.math("ADD", t.math("MULTIPLY", g.outputs["Backfacing"], .6667-1.5), 1.5), fr.inputs[0])
    tr = t.n("BsdfTransparent"); tr.inputs[0].default_value = (*tint,1); gl = t.n("BsdfAnisotropic"); gl.inputs["Roughness"].default_value = rough; mx = t.n("MixShader"); t.l(fr.outputs[0], mx.inputs[0]); t.l(tr.outputs[0], mx.inputs[1]); t.l(gl.outputs[0], mx.inputs[2]); t.l(mx.outputs[0], t.t.nodes["Material Output"].inputs[0]); t.m.diffuse_color = (.6,.75,.78,.25); return t.m
GLASS = glassmat("glass"); MIRROR = plain("mirror", (.86,.87,.86), .02, 1); SCREEN = plain("tv screen", (.006,.007,.009), .07, 0, .5)
def water(name, c, ripple, scale):
    t = NT(name); a = t.noise(t.pos(), scale, 3, .4); b_ = t.noise(t.pos(), scale*4.2, 2); t.set(Base_Color=c, Roughness=.015, IOR=1.33, Specular_IOR_Level=.62); t.bump(t.math("ADD",a,t.math("MULTIPLY",b_,.35)), ripple, .05); return done(t,c)
t = NT("clear pool water"); a = t.noise(t.pos(), 1.7, 3, .5); b_ = t.noise(t.pos(), 8, 2); bp = t.n("Bump"); bp.inputs["Strength"].default_value = .16; bp.inputs["Distance"].default_value = .05; t.l(t.math("ADD",a,t.math("MULTIPLY",b_,.22)), bp.inputs["Height"])
fr = t.n("Fresnel"); fr.inputs[0].default_value = 1.33; t.l(bp.outputs[0], fr.inputs["Normal"]); gl = t.n("BsdfAnisotropic"); gl.inputs["Roughness"].default_value = .01; t.l(bp.outputs[0], gl.inputs["Normal"]); rf = t.n("BsdfRefraction"); rf.inputs["IOR"].default_value = 1.0; rf.inputs["Color"].default_value = (.80,.93,.90,1); tr = t.n("BsdfTransparent"); tr.inputs[0].default_value = (.90,.97,.95,1)
mx = t.n("MixShader"); t.l(fr.outputs[0], mx.inputs[0]); t.l(tr.outputs[0], mx.inputs[1]); t.l(gl.outputs[0], mx.inputs[2]); t.l(mx.outputs[0], t.t.nodes["Material Output"].inputs[0]); t.t.nodes.remove(rf); t.m.diffuse_color = (.02,.07,.06,1); LAKE = t.m
t = NT("pool pebbles"); vo = t.n("TexVoronoi"); vo.inputs["Scale"].default_value = 15; t.l(t.pos(), vo.inputs["Vector"]); sep = t.n("SeparateColor"); t.l(vo.outputs["Color"], sep.inputs[0]); a = t.noise(t.pos(), 1.1, 5); ed = t.ramp(vo.outputs["Distance"],[(.25,(1,1,1)),(.72,(.35,.33,.30))])
col = t.mix(t.ramp(t.math("ADD",t.math("MULTIPLY",sep.outputs[0],.65),t.math("MULTIPLY",a,.4)),[(.2,(.16,.145,.11)),(.5,(.33,.29,.215)),(.8,(.52,.47,.37))]), ed, 1, "MULTIPLY"); at = t.n("Attribute"); at.attribute_name = "murk"; t.set(Base_Color=t.mix(col, t.mix((1,1,1), at.outputs["Color"], 1, "SUBTRACT"), 1, "MULTIPLY"), Roughness=.8); t.bump(t.math("SUBTRACT",1,vo.outputs["Distance"]),.6,.05); BED = done(t,(.33,.29,.21))
murk = lambda d: tuple(1-math.exp(-max(0,d)*k)*(.80 if d > 0 else 1) for k in (1.05,.26,.36))      # light lost on the way down and back: red first, so deep water goes green
POOL = water("natural pool water", (.010,.036,.027), .10, 2.4); TUBW = water("tub water", (.055,.155,.15), .10, 6)
def falling(name, alpha):
    t = NT(name); st = t.noise(t.pos(34,34,1.1), 1, 5, .3); br = t.noise(t.pos(6,6,.5), 1, 3, .4); dr = t.noise(t.pos(70,70,14), 1, 3); f = t.math("ADD", t.math("ADD", t.math("MULTIPLY",st,.55), t.math("MULTIPLY",br,.35)), t.math("MULTIPLY",dr,.16))
    t.set(Base_Color=(.80,.88,.90), Roughness=.12, Specular_IOR_Level=.8, Alpha=t.ramp(f,[(.45,(0,)*3),(.53,(alpha*.30,)*3),(.64,(alpha,)*3)])); t.bump(f,.6,.03); return done(t,(.8,.9,.93))
FALL = falling("cascade", .95); SHEET = falling("water sheet", .55)
t = NT("hillside water"); a = t.noise(t.pos(2.2,2.2,2.2), 1.5, 5, 1.6); t.set(Base_Color=t.ramp(a,[(.36,(.035,.065,.06)),(.52,(.30,.38,.38)),(.66,(.80,.86,.87))]), Roughness=.12); t.bump(a,.7,.06); STREAMW = done(t,(.5,.6,.6))
t = NT("gravel"); vo = t.n("TexVoronoi"); vo.inputs["Scale"].default_value = 26; t.l(t.pos(), vo.inputs["Vector"]); sep = t.n("SeparateColor"); t.l(vo.outputs["Color"], sep.inputs[0]); t.set(Base_Color=t.ramp(sep.outputs[0],[(0,(.23,.19,.145)),(.5,(.40,.345,.27)),(1,(.60,.545,.45))]), Roughness=.92); t.bump(t.math("SUBTRACT",1,vo.outputs["Distance"]), .8, .03); GRAVEL = done(t,(.42,.35,.26))
t = NT("concrete drive"); nz = t.noise(t.pos(), 1.3, 9); t.set(Base_Color=t.ramp(nz,[(.3,(.20,.185,.165)),(.7,(.33,.31,.275))]), Roughness=.85); t.bump(t.noise(t.pos(),60,4),.25,.004); DRIVE = done(t,(.3,.27,.24))
t = NT("forest floor"); a = t.noise(t.pos(), .16, 6); b_ = t.noise(t.pos(), 2.1, 8, .8); c_ = t.noise(t.pos(), 40, 4); n1 = t.noise(t.pos(90,7,20), 1, 3, 1.2); n2 = t.noise(t.pos(8,80,20), 1, 3, 1.2); lit = t.math("MAXIMUM", n1, n2)
col = t.ramp(t.math("ADD",t.math("MULTIPLY",a,.5),t.math("MULTIPLY",b_,.5)), [(.32,(.042,.026,.015)),(.45,(.092,.052,.027)),(.55,(.13,.080,.042)),(.63,(.095,.085,.036)),(.72,(.052,.080,.022))]); col = t.mix(col, t.ramp(c_,[(.35,(.42,.40,.38)),(.65,(1,1,1))]), .8, "MULTIPLY")
t.set(Base_Color=t.mix(col, (.27,.155,.075), t.ramp(lit,[(.60,(0,0,0)),(.72,(.75,.75,.75))])), Roughness=.97, Specular_IOR_Level=.2); t.bump(t.math("ADD",t.math("ADD",b_,t.math("MULTIPLY",c_,.4)),t.math("MULTIPLY",lit,.35)), .9, .07); GROUND = done(t,(.16,.095,.045))
t = NT("boulder"); a = t.noise(t.pos(), 1.7, 9, .5); f_ = t.noise(t.pos(), 11, 9); g = t.n("NewGeometry"); sp = t.n("SeparateXYZ"); t.l(g.outputs["Normal"], sp.inputs[0]); col = t.ramp(t.math("ADD",t.math("MULTIPLY",a,.6),t.math("MULTIPLY",f_,.4)), [(.3,(.055,.048,.040)),(.5,(.135,.120,.100)),(.7,(.235,.212,.178))]); moss = t.ramp(t.math("ADD",t.math("MULTIPLY",sp.outputs[2],.5),t.math("MULTIPLY",a,.62)), [(.62,(0,0,0)),(.80,(.85,.85,.85))]); t.set(Base_Color=t.mix(col,(.045,.075,.018),moss), Roughness=.93); t.bump(t.math("ADD",a,t.math("MULTIPLY",f_,.6)), .8, .05); BOULDER = done(t,(.30,.27,.23))
t = NT("redwood bark"); a = t.noise(t.pos(9,9,.55), 1, 8, .7); t.set(Base_Color=t.ramp(a,[(.32,(.035,.014,.008)),(.52,(.145,.062,.032)),(.72,(.255,.125,.07))]), Roughness=.97); t.bump(a,1,.12); BARK = done(t,(.19,.08,.04))
NEEDLE = leafmat("redwood foliage", (.024,.052,.015), (.066,.112,.028), .3); FERNM = leafmat("fern", (.03,.085,.014), (.085,.165,.03)); SAGE = leafmat("sage", (.16,.20,.125), (.30,.34,.22), .2); MANZ = leafmat("manzanita", (.045,.085,.025), (.12,.16,.05), .2); GOLD = leafmat("golden grass", (.36,.25,.085), (.60,.46,.20)); REED = leafmat("reeds", (.075,.100,.030), (.165,.185,.070)); MAPLE = leafmat("maple leaves", (.29,.035,.012), (.56,.15,.03), .45); OAK = leafmat("oak leaves", (.035,.060,.014), (.095,.125,.034), .25); POPPY = leafmat("poppies", (.85,.24,.008), (.98,.42,.02), .4); LILY = leafmat("lily pads", (.045,.10,.02), (.09,.17,.04), .1); MOSSR = leafmat("sedum", (.05,.09,.02), (.13,.16,.05), .1)
t = NT("garage concrete"); a = t.noise(t.pos(), .9, 6, .5); f_ = t.noise(t.pos(), 9, 8); t.set(Base_Color=t.ramp(t.math("ADD",t.math("MULTIPLY",a,.65),t.math("MULTIPLY",f_,.35)),[(.34,(.215,.200,.180)),(.50,(.285,.270,.245)),(.68,(.350,.332,.302))]), Roughness=.35); GARF = done(t,(.28,.265,.24))
FERN = MOSSR; CAR = plain("car paint", (.025,.055,.075), .22, .5, 1); CAR2 = plain("car paint cream", (.55,.50,.40), .25, .1, 1)
t = NT("flame"); lw = t.noise(t.pos(), 7, 2); em = t.ramp(lw,[(.35,(1,.16,.012)),(.6,(1,.48,.08))]); t.set(Base_Color=(0,0,0), Emission_Color=em, Emission_Strength=9); FIRE = done(t,(1,.4,.08)); BULB = plain("warm bulb", (1,.72,.42), .5, 0, 0, 7); SHADE = fabric("lamp shade", (.82,.74,.60)); SHADE.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1,.68,.36,1); SHADE.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .7
PAGES = plain("book pages",(.66,.58,.44),.9); SPINES = [plain("spine",c,.6) for c in ((.33,.05,.03),(.05,.11,.15),(.45,.30,.09),(.08,.13,.06),(.62,.55,.43),(.03,.03,.035),(.42,.16,.05),(.17,.07,.10),(.30,.34,.33),(.72,.68,.60))]; BOOKS = SPINES
VINYL = plain("vinyl record", (.008,.008,.009), .2, 0, .5); TEXT = plain("label", (.01,.01,.01), 1); FIG = PLASTER; RUG = JUTE

# ------------------------------------------------------------------ simple shapes in world space
def mesh(name, v, f, m):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def bevel(o, w=.008, seg=2):
    b = o.modifiers.new("bevel", 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(50); return o
HEX = [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(name, x0, x1, y0, y1, z0, z1, m):
    o = mesh(name, [(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))], HEX, m)
    if m in (WALNUT,TEAK,OAKW,QUARTZ,WHITE) and min(x1-x0,y1-y0,z1-z0) > .03: bevel(o,.006)
    return o
def slope(name, x0, x1, y0, y1, za, zb, th, m):
    q = [(x0,y0,za),(x1,y0,za),(x1,y1,zb),(x0,y1,zb)]; return mesh(name, [(x,y,z-th) for x,y,z in q]+q, HEX, m)
def cyl(name, x, y, z0, z1, r0, m, r1=None, n=32):
    r1 = r0 if r1 is None else r1; a = [2*math.pi*i/n for i in range(n)]
    o = mesh(name, [(x+r0*math.cos(q), y+r0*math.sin(q), z0) for q in a]+[(x+r1*math.cos(q), y+r1*math.sin(q), z1) for q in a], [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1], tuple(range(n,2*n))], m); return bevel(o,.01)
def rail(name, x0, x1, y0, y1, z, cap=True):
    box(name, x0,x1,y0,y1,z+.04,z+.98,GLASS); cap and box(name+" cap", x0-.02,x1+.02,y0-.02,y1+.02,z+.98,z+1.04,TEAK); box(name+" shoe", x0-.015,x1+.015,y0-.015,y1+.015,z,z+.07,ROOF)
def wx(x0, x1, y, z0, z1, doors=(), m=None):
    m = m or PLASTER; a = x0
    for d in sorted(doors): box("wall", a,d-.48,y-.06,y+.06,z0,z1,m); box("wall head", d-.48,d+.48,y-.06,y+.06,z0+2.15,z1,m); [box("door frame",q-.04,q+.04,y-.08,y+.08,z0,z0+2.17,WALNUT) for q in (d-.46,d+.46)]; box("door frame",d-.5,d+.5,y-.08,y+.08,z0+2.11,z0+2.19,WALNUT); a = d+.48
    box("wall", a,x1,y-.06,y+.06,z0,z1,m)
def wy(x, y0, y1, z0, z1, doors=(), m=None):
    m = m or PLASTER; a = y0
    for d in sorted(doors): box("wall", x-.06,x+.06,a,d-.48,z0,z1,m); box("wall head", x-.06,x+.06,d-.48,d+.48,z0+2.15,z1,m); [box("door frame",x-.08,x+.08,q-.04,q+.04,z0,z0+2.17,WALNUT) for q in (d-.46,d+.46)]; box("door frame",x-.08,x+.08,d-.5,d+.5,z0+2.11,z0+2.19,WALNUT); a = d+.48
    box("wall", x-.06,x+.06,a,y1,z0,z1,m)
def stair_y(x0, x1, ya, yb, za, zb, n, m=None):
    for i in range(n): a,b = ya+(yb-ya)*i/n, ya+(yb-ya)*(i+1)/n; z = za+(zb-za)*(i+1)/n; box("stair", x0,x1,min(a,b),max(a,b)+.03,z-.07,z,m or WALNUT)
def curve(p, closed=True, k=8):
    n = len(p); out = []
    for i in range(n if closed else n-1):
        q = [Vector(p[(i+j)%n] if closed else p[min(max(i+j,0),n-1)]) for j in (-1,0,1,2)]
        for s in range(k): u = s/k; out.append(tuple(.5*((2*q[1])+(q[2]-q[0])*u+(2*q[0]-5*q[1]+4*q[2]-q[3])*u*u+(3*q[1]-q[0]-3*q[2]+q[3])*u**3)))
    return out if closed else out+[tuple(p[-1])]
def flat(name, pts, z, m, th=0):
    n = len(pts)
    if not th: return mesh(name, [(x,y,z) for x,y in pts], [tuple(range(n))], m)
    return bevel(mesh(name, [(x,y,z-th) for x,y in pts]+[(x,y,z) for x,y in pts], [tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)], m), .01)

# ------------------------------------------------------------------ Part: many pieces in one object. u = width, v = toward the front, angle turns it
RINGS = {}
def ring_shape(n, e):                                    # rounded-square outline with evenly spaced corners
    if (n,e) not in RINGS:
        P = lambda c: math.copysign(abs(c)**e, c); pt = [(P(math.cos(2*math.pi*i/2400)),P(math.sin(2*math.pi*i/2400))) for i in range(2400)]; d = [0]; ang_ = [math.atan2(pt[(i+1)%2400][1]-pt[i][1],pt[(i+1)%2400][0]-pt[i][0]) for i in range(2400)]
        for i in range(2400): t_ = abs((ang_[i]-ang_[i-1]+math.pi)%(2*math.pi)-math.pi); d.append(d[-1]+math.dist(pt[i],pt[(i+1)%2400])+t_*.55)
        out = []; j = 0
        for i in range(n):
            g = d[-1]*(i+.5)/n
            while d[j+1] < g: j += 1
            out.append(pt[j%2400])
        RINGS[(n,e)] = out
    return RINGS[(n,e)]
def soft_side(e, k):                                     # (radius, height) from the top of a cushion down to its widest line
    f = lambda r: (1-min(1,r)**(2/e))**(e/2); c = .5**(e/2); return [(c*((j+1)/k)**.8,f(c*((j+1)/k)**.8)) for j in range(k)]+[(f(c*(1-(j+1)/max(2,k//2))),c*(1-(j+1)/max(2,k//2))) for j in range(max(2,k//2))]
class Part:
    def __init__(s, name, x, y, z=0, ang=0):
        a = math.radians(ang); s.name, s.o, s.c, s.s = name, (x,y,z), math.cos(a), math.sin(a); s.v, s.f, s.mi, s.sm, s.mats = [],[],[],[],[]
    def w(s, u, v, z): return (s.o[0]+u*s.c-v*s.s, s.o[1]+u*s.s+v*s.c, s.o[2]+z)
    def add(s, pts, faces, m, smooth=False):
        if m not in s.mats: s.mats.append(m)
        b = len(s.v); s.v += [s.w(*p) for p in pts]; s.f += [tuple(b+i for i in q) for q in faces]; s.mi += [s.mats.index(m)]*len(faces); s.sm += [smooth]*len(faces)
    def box(s, u0,u1,v0,v1,z0,z1,m, rot=None):         # rot = (degrees, pivot v, pivot z) leans the piece back
        p = [(u,v,z) for z in (z0,z1) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]; s.add(s.lean(p,rot), HEX, m)
    def lean(s, p, rot):
        if not rot: return p
        a = math.radians(rot[0]); c,q = math.cos(a),math.sin(a); return [(u, rot[1]+(v-rot[1])*c-(z-rot[2])*q, rot[2]+(v-rot[1])*q+(z-rot[2])*c) for u,v,z in p]
    def cyl(s, u,v,z0,z1,r,m,r1=None,n=24):
        r1 = r if r1 is None else r1; a = [2*math.pi*i/n for i in range(n)]; s.add([(u+r*math.cos(q),v+r*math.sin(q),z0) for q in a]+[(u+r1*math.cos(q),v+r1*math.sin(q),z1) for q in a], [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)], m, True); s.add([(u+r*math.cos(q),v+r*math.sin(q),z0) for q in a]+[(u+r1*math.cos(q),v+r1*math.sin(q),z1) for q in a], [tuple(range(n))[::-1],tuple(range(n,2*n))], m)
    def disc(s, u,v,z,r,th,m,r1=None,n=24):             # cylinder pointing at the viewer
        r1 = r if r1 is None else r1; a = [2*math.pi*i/n for i in range(n)]; s.add([(u+r*math.cos(q),v,z+r*math.sin(q)) for q in a]+[(u+r1*math.cos(q),v+th,z+r1*math.sin(q)) for q in a], [(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]+[tuple(range(n)),tuple(range(n,2*n))[::-1]], m)
    def tube(s, p, q, r, m, r1=None, n=8):
        p,q = Vector(p),Vector(q); d = (q-p).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); r1 = r if r1 is None else r1
        s.add([tuple(e+(a*math.cos(2*math.pi*i/n)+b*math.sin(2*math.pi*i/n))*k) for e,k in ((p,r),(q,r1)) for i in range(n)], [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))], m, True)
    def pipe(s, pts, r, m, r1=None, n=10):               # one smooth bent rod through many points
        P = [Vector(p) for p in pts]; r1 = r if r1 is None else r1; k = len(P); a = None; out = []
        for i,p in enumerate(P):
            d = (P[min(i+1,k-1)]-P[max(i-1,0)]).normalized(); a = d.orthogonal().normalized() if a is None else (a-d*a.dot(d)).normalized(); b = d.cross(a); q = r+(r1-r)*i/(k-1); out += [tuple(p+(a*math.cos(2*math.pi*j/n)+b*math.sin(2*math.pi*j/n))*q) for j in range(n)]
        s.add(out,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)],m,True); s.add(out[:n]+out[-n:],[tuple(range(n))[::-1],tuple(range(n,2*n))],m)
    def soft(s, u0,u1,v0,v1,z0,z1,m,e=.32,rot=None,n=None,k=None,welt=None):     # plump cushion; welt = colour of the piping round its middle
        cu,cv,cz = (u0+u1)/2,(v0+v1)/2,(z0+z1)/2; a,b,h = (u1-u0)/2,(v1-v0)/2,(z1-z0)/2; size = 2*max(a,b,h); n = n or (12 if size < .16 else 20 if size < .45 else 36); q = ring_shape(n,e); half = soft_side(e, 3 if size < .16 else 5 if size < .45 else 9); lev = half+[(r,-z) for r,z in half[-2::-1]]; pts = [(cu,cv,cz+h)]; rough = .007 if size > .45 and min(a,b) > .1 else 0
        for r,z in lev:
            for x,y in q:
                p = Vector((cu+a*r*x,cv+b*r*y,cz+h*z))
                if rough: w_ = Vector(s.w(*p)); g = noise.noise(w_*3.1)*.75+noise.noise(w_*9.0)*.3; p.z += rough*g*1.6*abs(z); p.x += rough*g*(1-abs(z)); p.y += rough*g*(1-abs(z))
                pts.append(tuple(p))
        L = len(lev); pts.append((cu,cv,cz-h)); t_ = len(pts)-1
        s.add(s.lean(pts,rot), [(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+j*n+i,1+(j+1)*n+i,1+(j+1)*n+(i+1)%n,1+j*n+(i+1)%n) for j in range(L-1) for i in range(n)]+[(t_-n+i,t_,t_-n+(i+1)%n) for i in range(n)], m, True)
        if welt:
            c = s.lean([(cu+a*1.004*x,cv+b*1.004*y,cz) for x,y in q],rot); [s.tube(c[i],c[(i+1)%n],.0055,welt,n=5) for i in range(n)]
    def lathe(s, u, v, z, prof, m, n=28):                # anything turned on a wheel: bowls, mugs, pots. prof = [(radius, height), ...]
        k = len(prof); s.add([(u+max(r,.0004)*math.cos(2*math.pi*i/n),v+max(r,.0004)*math.sin(2*math.pi*i/n),z+q) for r,q in prof for i in range(n)],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],m,True)
    def plate(s, poly, v0, v1, m):                       # flat outline (u,z) with thickness, facing the viewer
        n = len(poly); s.add([(u,v0,z) for u,z in poly]+[(u,v1,z) for u,z in poly], [tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)], m)
    def done(s, bev=.005):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.v,[],s.f); [me.materials.append(m) for m in s.mats]; me.polygons.foreach_set("material_index",s.mi); me.polygons.foreach_set("use_smooth",s.sm); me.update()
        o = bpy.data.objects.new(s.name, me); sc.collection.objects.link(o)
        if bev: bevel(o,bev)
        return o
S_,N_,E_,W_ = 180,0,-90,90          # which way a piece faces: S_ = toward the view (-Y), N_ = hill, E_ = right, W_ = left

# ------------------------------------------------------------------ opening wood windows
def windows(name, P, Q, z0, z1, n, out, openings=None, sill=True):
    p = Part(name,0,0); P,Q = Vector(P),Vector(Q); L = (Q-P).length; u = (Q-P)/L; o = Vector(out); bay = L/n; tall = z1-z0 > 2.55; zt = z0+2.12 if tall else z1
    def pc(o3,s0,s1,d0,d1,a,b,m,f):                     # piece of a sash, f moves it when open
        p.add([f(s,d,z) for z in (a,b) for s,d in ((s0,d0),(s1,d0),(s1,d1),(s0,d1))], HEX, m)
    W = lambda s,d,z: (P.x+u.x*s+o.x*d, P.y+u.y*s+o.y*d, z)
    for i in range(n+1): pc(0,i*bay-.045,i*bay+.045,-.08,.08,z0,z1,TEAK,W)
    for a,b in [(z0,z0+.07),(z1-.07,z1)]+([(zt-.035,zt+.035)] if tall else []): pc(0,0,L,-.08,.08,a,b,TEAK,W)
    def sash(s0,za,zb,ang,kind):
        w = bay-.10; r = math.radians(ang); c,q = math.cos(r),math.sin(r); s0 += .05; flip = kind == "right"
        if kind == "awning": f = lambda s,d,z: W(s0+s, .02+d*c+(zb-z)*q, zb-(zb-z)*c+d*q)
        elif flip: f = lambda s,d,z: W(s0+w-(w-s)*c-d*q*0, .02+d+(w-s)*q, z)
        else: f = lambda s,d,z: W(s0+s*c, .02+d+s*q, z)
        fr = .06
        for a,b,e,g in ((0,fr,za,zb),(w-fr,w,za,zb),(fr,w-fr,za,za+fr),(fr,w-fr,zb-fr,zb)): pc(0,a,b,-.022,.022,e,g,TEAK,f)
        p.add([f(fr,0,za+fr),f(w-fr,0,za+fr),f(w-fr,0,zb-fr),f(fr,0,zb-fr)],[(0,1,2,3)],GLASS)
        h = w-.03 if not flip else .03
        if kind != "awning": pc(0,h-.012,h+.012,-.07,-.03,za+(zb-za)*.42,za+(zb-za)*.42+.14,BRASS,f)
    for i in range(n):
        k = (openings or {}).get(i); sash(i*bay, z0+.07, zt-(.035 if tall else .07), 28 if k else 0, k or "left")
        if tall: sash(i*bay, zt+.035, z1-.07, 24 if (i%2==0 and openings is not None) else 0, "awning")
    return p.done(.004)
def gx(name,x0,x1,y,z0,z1,n,op=None): return windows(name,(x0,y,0),(x1,y,0),z0,z1,n,(0,-1,0),op)
def gy(name,x,y0,y1,z0,z1,n,op=None): return windows(name,(x,y0,0),(x,y1,0),z0,z1,n,(-1 if x<0 else 1,0,0),op)

# ------------------------------------------------------------------ plants, rocks, trees (shared meshes, placed many times)
def proto(name, v, f, mats, mi=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(v,[],f); [me.materials.append(m) for m in mats]
    if mi: me.polygons.foreach_set("material_index", mi)
    if smooth: me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    me.update(); return me
def put(me, x, y, z, s=1, flatz=1, rot=None):
    o = bpy.data.objects.new(me.name.split(".")[0], me); sc.collection.objects.link(o); o.location = (x,y,z); o.scale = (s,s,s*flatz); o.rotation_euler.z = rnd(0,6.28) if rot is None else rot; return o
def rock(seed):
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=5, radius=1); off = Vector((seed*7.3,seed*3.1,seed*5.7)); st = Vector((rnd(.85,1.25),rnd(.8,1.05),rnd(.62,.78)))
    for q in b.verts:
        d = q.co.normalized(); cell = noise.voronoi(d*1.25+off)[0]; k = .80+.34*(cell[1]-cell[0])+.22*noise.fractal(d*1.4+off,1,2,4)+.045*noise.fractal(d*6+off,1,2,4); q.co = Vector((d.x*st.x,d.y*st.y,d.z*st.z+.12))*k
    me = bpy.data.meshes.new("boulder"); b.to_mesh(me); b.free(); me.materials.append(BOULDER); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); me.update(); return me
def leafq(v, f, c, size, flat_=.5):
    a = rnd(0,6.28); d = Vector((math.cos(a),math.sin(a),rnd(-flat_,flat_))).normalized(); n = Vector((rnd(-1,1)*flat_,rnd(-1,1)*flat_,1)).normalized(); s = d.cross(n).normalized(); c = Vector(c); b = len(v)
    v += [tuple(c-d*size*.6), tuple(c+s*size*.36+d*size*.05), tuple(c+d*size*.7), tuple(c-s*size*.36+d*size*.05)]; f.append((b,b+1,b+2,b+3))
def limb(v, f, pts, r0, r1, n=8):
    k = len(v); m = len(pts)
    for i,p in enumerate(pts):
        p = Vector(p); d = (Vector(pts[min(i+1,m-1)])-Vector(pts[max(i-1,0)])).normalized(); a = d.orthogonal().normalized(); b = d.cross(a); r = r0+(r1-r0)*i/(m-1); v += [tuple(p+(a*math.cos(2*math.pi*j/n)+b*math.sin(2*math.pi*j/n))*r) for j in range(n)]
    f += [(k+i*n+j,k+i*n+(j+1)%n,k+(i+1)*n+(j+1)%n,k+(i+1)*n+j) for i in range(m-1) for j in range(n)]
def leafy(m, name, h, wide, leaves, size, layered):
    v,f = [],[]; fork = Vector((.12,.05,h*.30)); limb(v,f,[(0,0,-.4),(.06,-.03,h*.14),tuple(fork)],h*.032,h*.022); tips = []
    for i in range(7):
        a = i*.9+rnd(-.25,.25); r = wide*rnd(.45,.95); e = Vector((r*math.cos(a),r*math.sin(a),h*rnd(.55,.88))); mid = fork.lerp(e,.5)+Vector((rnd(-.12,.12),rnd(-.12,.12),h*.05)); limb(v,f,[tuple(fork),tuple(mid),tuple(e)],h*.016,h*.004,6)
        for j in range(4): q = mid.lerp(e,rnd(.2,1)); t2 = q+Vector((rnd(-1,1)*wide*.38,rnd(-1,1)*wide*.38,rnd(.0,.16)*h)); limb(v,f,[tuple(q),tuple(t2)],h*.005,h*.0015,5); tips.append(t2)
        tips.append(e)
    nb = len(f)
    for i in range(leaves):
        t_ = random.choice(tips); rr = wide*.34; g = [random.gauss(0,.5) for _ in range(3)]; leafq(v,f,(t_.x+g[0]*rr,t_.y+g[1]*rr,t_.z+g[2]*rr*layered),size*rnd(.7,1.25))
    return proto(name,v,f,[BARK,m],[0]*nb+[1]*(len(f)-nb))
def shrub(m, name, leaves=1500, size=.075):
    v,f = [],[]
    for i in range(7): limb(v,f,[(0,0,-.1),(rnd(-.3,.3),rnd(-.3,.3),.35),(rnd(-.7,.7),rnd(-.7,.7),rnd(.5,.9))],.02,.006,5)
    nb = len(f); blobs = [(rnd(-.55,.55),rnd(-.55,.55),rnd(.3,.65),rnd(.28,.45)) for _ in range(8)]
    for i in range(leaves): x,y,z,r = random.choice(blobs); d = Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*r*rnd(.75,1.05); leafq(v,f,(x+d.x,y+d.y,max(.02,z+d.z*.85)),size*rnd(.7,1.3),.8)
    return proto(name,v,f,[BARK,m],[0]*nb+[1]*(len(f)-nb))
def fern():
    v,f = [],[]
    for i in range(17):
        a = i*2.4+rnd(-.2,.2); L = rnd(.65,1.05); up = rnd(.45,.85); c,s = math.cos(a),math.sin(a); prev = None
        P = lambda q: Vector((c*L*q,s*L*q,up*L*(q*1.7-1.55*q*q)+.02)); side = Vector((-s,c,0))
        for j in range(1,25):
            q = j/25; p,p2 = P(q),P(q+.036); w = .19*L*math.sin(math.pi*min(1,q*.92+.10))**.8
            for sg in (1,-1): b = len(v); tip = p+side*sg*w+(p2-p)*1.2+Vector((0,0,-.24*w)); m_ = p.lerp(tip,.5)+Vector((0,0,.035*w)); v += [tuple(p),tuple(m_-(p2-p)*.42),tuple(tip),tuple(m_+(p2-p)*.55)]; f.append((b,b+1,b+2,b+3))
    return proto("fern",v,f,[FERNM])
def grass(m, name, n=130, h=.85, spread=.42, w=.007, stiff=0):
    v,f = [],[]
    for i in range(n):
        a = rnd(0,6.28); r = spread*rnd(.1,1)*(1-stiff*.7); H = h*rnd(.55,1); c,s = math.cos(a),math.sin(a); bx,by = c*.09*rnd(0,1),s*.09*rnd(0,1); b = len(v); px,py = -s*w,c*w
        for q in (0,.45,.8): x,y,z = bx+c*r*q*q,by+s*r*q*q,H*(q*1.25-.38*q*q*(1-stiff)); v += [(x-px,y-py,z),(x+px,y+py,z)]
        v.append((bx+c*r,by+s*r,H*(.87-.05*(1-stiff)))); f += [(b,b+1,b+3,b+2),(b+2,b+3,b+5,b+4),(b+4,b+5,b+6)]
    return proto(name,v,f,[m])
def poppies():
    v,f = [],[]; g = grass(FERNM,"tmp",60,.26,.25,.006); v = [tuple(q.co) for q in g.vertices]; f = [tuple(p.vertices) for p in g.polygons]; nb = len(f)
    for i in range(16):
        x,y,z = rnd(-.38,.38),rnd(-.38,.38),rnd(.24,.40); limb(v,f,[(x*.6,y*.6,0),(x,y,z)],.003,.003,4)
    nb = len(f)
    for i in range(16):
        x,y,z = v[-1-0][0]*0+rnd(-.38,.38),rnd(-.38,.38),rnd(.26,.40)
        for j in range(4): a = j*1.57+rnd(0,.4); b = len(v); r = .042; v += [(x,y,z),(x+r*math.cos(a-.6),y+r*math.sin(a-.6),z+.032),(x+r*1.25*math.cos(a),y+r*1.25*math.sin(a),z+.036),(x+r*math.cos(a+.6),y+r*math.sin(a+.6),z+.032)]; f.append((b,b+1,b+2,b+3))
    return proto("poppies",v,f,[FERNM,POPPY],[0]*nb+[1]*(len(f)-nb))
def redwood(h):
    v,f = [],[]; n = 26; hs = [-.06,-.01,.01,.03,.06,.12,.2,.32,.45,.6,.75,.88,.985]; ph = rnd(0,6)
    for z in hs:
        r = h*(.0165*(1-max(0,z))**.85+.0135*math.exp(-max(0,z)*34)+.0006)
        for i in range(n): a = 2*math.pi*i/n; k = 1+.07*math.sin(a*7+ph+z*9)+.05*math.sin(a*11-z*14); v.append((r*k*math.cos(a),r*k*math.sin(a),z*h))
    f += [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(hs)-1) for i in range(n)]; nb0 = len(f)
    cnt = int(h*13); wood = 0; az = rnd(0,6)
    brs = []
    for b_ in range(cnt):
        q = (b_/cnt)**.9; z = h*(.27+.715*q); L = h*(.105*(1-q)**.72+.010)*rnd(.62,1.22)*(1-.35*max(0,q-.9)*10); az += 2.39996+rnd(-.3,.3); brs.append((z,L,az,q))
    for z,L,a,q in brs:
        c,s = math.cos(a),math.sin(a); droop = rnd(.18,.42)*(1.1-q*.7); rise = rnd(.02,.16)+q*.25+max(0,q-.88)*14; P = lambda t_: Vector((c*L*t_,s*L*t_,z+L*(rise*t_-droop*t_*t_)))
        limb(v,f,[tuple(P(0)),tuple(P(.5)),tuple(P(1))],.012*L+.012,.006,4)
    nb = len(f)
    for z,L,a,q in brs:
        c,s = math.cos(a),math.sin(a); side = Vector((-s,c,0)); droop = .30*(1.1-q*.7); rise = .09+q*.25; P = lambda t_: Vector((c*L*t_,s*L*t_,z+L*(rise*t_-droop*t_*t_))); m_ = max(9,int(L*9))
        for j in range(m_):
            t_ = .16+.84*j/m_; p = P(t_); d = (P(min(1,t_+.06))-p).normalized(); l = min(1.15,.30+L*.17)*(1.12-t_*.72)*rnd(.6,1.2)
            for sg in (1,-1):
                e = (side*sg*.86+d*rnd(.35,.8)+Vector((0,0,rnd(-.42,.08)))).normalized(); w = d*l*.17+Vector((0,0,rnd(-.05,.05))); k = len(v); v += [tuple(p-w*.6),tuple(p+e*l*.55-w),tuple(p+e*l),tuple(p+e*l*.55+w),tuple(p+w*.6)]; f.append((k,k+1,k+2,k+3,k+4))
    me = proto("redwood",v,f,[BARK,NEEDLE],[0]*nb+[1]*(len(f)-nb)); return me

# ------------------------------------------------------------------ furniture
def rug(x0,x1,y0,y1,z,base,stripe=None,rows=9):
    p = Part("rug",0,0); p.box(x0,x1,y0,y1,z+.004,z+.018,base)
    if stripe:
        H = y1-y0
        for i in range(rows): a = y0+H*(i+.5)/rows; k = .05 if i%3 else .11; p.box(x0+.1,x1-.1,a-k/2,a+k/2,z+.017,z+.021,stripe[i%len(stripe)])
    p.done(.004)
def sofa(x,y,z,ang,w,m,pillows=(),d=.98):
    p = Part("sofa",x,y,z,ang); h = d/2; n = max(2,round((w-.3)/.85)); a = -w/2+.16; q = (w-.32)/n
    p.box(-w/2,w/2,-h,h-.04,.13,.22,WALNUT); [p.tube((u,v,.14),(u*1.02,v*1.05,0),.022,WALNUT,.014) for u in (-w/2+.12,w/2-.12) for v in (-h+.1,h-.15)]
    for sg in (-1,1): p.soft(sg*w/2-.16*(sg>0),sg*w/2+.16*(sg<0),-h,h-.03,.21,.60,m,.25)
    p.soft(-w/2+.05,w/2-.05,-h,-h+.2,.21,.76,m,.2)
    for i in range(n): p.soft(a+q*i+.004,a+q*(i+1)-.004,-h+.17,h+.01,.22,.455,m,.20,welt=m); p.soft(a+q*i+.015,a+q*(i+1)-.015,-h+.14,-h+.39,.43,.85,m,.34,(-11,-h+.2,.42),welt=m)
    for i,c in enumerate(pillows): u = (-w/2+.42) if i%2==0 else (w/2-.42); u += .22*(i//2)*(1 if i%2==0 else -1); p.soft(u-.22,u+.22,-h+.34,-h+.50,.44,.84,c,.45,(-20,-h+.4,.44),n=30,welt=c)
    p.done()
def eames(x,y,z,ang,ottoman=False):
    p = Part("lounge chair",x,y,z,ang); p.soft(-.36,.36,-.30,.34,.33,.47,LEATHER,.3,(9,0,.38)); p.box(-.37,.37,-.31,.33,.29,.335,WALNUT,(9,0,.38))
    for a,b in ((.42,.72),(.74,1.0)): p.soft(-.34,.34,-.40,-.27,a,b,LEATHER,.32,(-20,-.33,.42)); p.box(-.36,.36,-.435,-.405,a,b,WALNUT,(-20,-.33,.42))
    for sg in (-1,1): p.soft(sg*.40-.05,sg*.40+.05,-.28,.16,.52,.60,LEATHER,.4)
    p.tube((0,0,.30),(0,0,.10),.03,BLACK); [p.tube((0,0,.10),(.33*math.cos(q),.33*math.sin(q),.02),.02,STEEL,.013) for q in [i*1.2566 for i in range(5)]]
    if ottoman: p.soft(-.31,.31,.72,1.20,.30,.44,LEATHER,.3); p.box(-.3,.3,.74,1.18,.27,.31,WALNUT); p.tube((0,.96,.28),(0,.96,.09),.028,BLACK); [p.tube((0,.96,.09),(.27*math.cos(q),.96+.27*math.sin(q),.02),.018,STEEL,.012) for q in [i*1.571 for i in range(4)]]
    p.done()
def chair(x,y,z,ang,m=None,wood=None):
    wood = wood or WALNUT; p = Part("chair",x,y,z,ang); p.soft(-.23,.23,-.21,.23,.42,.49,m or CREAM,.25); p.box(-.23,.23,-.21,.22,.405,.435,wood)
    [p.tube((u*.88,.19,.41),(u,.22,0),.019,wood,.012) for u in (-.21,.21)]; [p.tube((u,-.24,0),(u*.95,-.27,.76),.013,wood,.017) for u in (-.21,.21)]
    r = [(.27*math.sin(q),-.09-.21*math.cos(q),.75) for q in [math.radians(-80+20*i) for i in range(9)]]; p.pipe(curve(r,False,3),.019,wood,n=12); p.box(-.05,.05,-.285,-.27,.45,.74,wood); p.done()
def table(x,y,z,ang,w,d,h=.74,m=None,round_=False):
    m = m or WALNUT; p = Part("table",x,y,z,ang)
    if round_: p.cyl(0,0,h-.035,h,w/2,m,n=48); [p.tube((w*.26*math.cos(q),w*.26*math.sin(q),h-.03),(w*.42*math.cos(q),w*.42*math.sin(q),0),.022,m,.013) for q in (.5,2.6,4.7)]
    else: p.box(-w/2,w/2,-d/2,d/2,h-.045,h,m); p.box(-w/2+.15,w/2-.15,-d/2+.12,d/2-.12,h-.10,h-.045,m); [p.tube((sg*(w/2-.22),t_*(d/2-.13),h-.06),(sg*(w/2-.10),t_*(d/2-.06),0),.032,m,.018) for sg in (-1,1) for t_ in (-1,1)]
    p.done()
def stool(x,y,z,h=.66): p = Part("stool",x,y,z); p.cyl(0,0,h-.04,h,.19,WALNUT,.18); p.soft(-.17,.17,-.17,.17,h-.01,h+.05,LEATHER,.6); [p.tube((.12*math.cos(q),.12*math.sin(q),h-.03),(.21*math.cos(q),.21*math.sin(q),0),.015,WALNUT,.011) for q in (.8,2.36,3.93,5.5)]; r=[(.17*math.cos(q*.5236),.17*math.sin(q*.5236),h*.32) for q in range(13)]; [p.tube(a,b,.007,BRASS) for a,b in zip(r,r[1:])]; p.done()
def bed(x,y,z,ang,w,l,cover,throw,king=False):
    p = Part("bed",x,y,z,ang); p.box(-w/2-.1,w/2+.1,-l/2-.02,l/2+.08,.12,.24,WALNUT); [p.box(sg*w/2-.06,sg*w/2+.06,t_*l/2*.86-.05,t_*l/2*.86+.05,0,.13,WALNUT) for sg in (-1,1) for t_ in (-1,1)]
    p.soft(-w/2,w/2,-l/2,l/2,.22,.52,LINEN,.12); n = 84; k = 72; pts = []                       # rumpled duvet
    for j in range(k+1):
        for i in range(n+1):
            u = (-w/2-.10)+(w+.2)*i/n; v_ = -l/2+l*.30+(l*.70+.06)*j/k; edge = max(0,abs(u)-w/2+.03)/.13; ef = max(0,v_-l/2+.03)/.09; q = Vector((u*.9+x+v_*.55,v_*.35+y,z)); e2 = Vector((u*3.4+v_*1.2+x,v_*1.1+y,3+z)); fold = (1-abs(noise.noise(q*2.6)))**5*.030+(1-abs(noise.noise(e2)))**7*.014; hang = .012*math.sin(v_*17+x)*min(1,edge)+.012*math.sin(u*15)*min(1,ef); pts.append((u+hang*(1 if u > 0 else -1),v_+(hang if ef > 0 else 0),.560+fold+.012*noise.noise(q*1.3)-.25*min(1,edge)**1.6-.23*min(1,ef)**1.6))
    p.add(pts,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k) for i in range(n)],cover,True)
    pts2 = [(a+math.copysign(.020*min(1,max(0,abs(a)-w/2+.06)/.10),a),b+.020*min(1,max(0,b-l/2+.05)/.08),c+.018) for (a,b,c) in pts if b > l*.17]; k2 = len(pts2)//(n+1)-1; p.add(pts2,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(max(0,k2-9)) for i in range(n)],throw,True)
    m = 2 if w > 1.2 else 1
    for i in range(m): c = (i-(m-1)/2)*w/m*.98; p.soft(c-w/m*.43,c+w/m*.43,-l/2+.03,-l/2+.20,.50,.92,LINEN,.45,(-24,-l/2+.1,.52)); p.soft(c-w/m*.38,c+w/m*.38,-l/2+.20,-l/2+.34,.51,.86,cover if i%2 else throw,.45,(-30,-l/2+.25,.52))
    H = 1.15; W = w/2+(.75 if king else .12); q = -W
    while q < W-.02: p.box(q,q+.055,-l/2-.10,-l/2-.06,.12,H,WALNUT); q += .085
    p.box(-W,W,-l/2-.12,-l/2-.10,.12,H,WALNUT); p.box(-W-.02,W+.02,-l/2-.13,-l/2-.045,H,H+.04,WALNUT); p.done()
def lamp(x,y,z,h=.5,r=.15): p = Part("lamp",x,y,z); p.cyl(0,0,0,.03,r*.55,BRASS); p.soft(-r*.5,r*.5,-r*.5,r*.5,.02,h*.45,plainc,.9); p.tube((0,0,h*.4),(0,0,h*.62),.008,BRASS); p.cyl(0,0,h*.55,h,r,SHADE,r*.8); p.done(0)
plainc = plain("glazed clay", (.30,.17,.09), .3, 0, .6); clay2 = plain("dark clay", (.09,.075,.06), .5); clay3 = plain("pale clay", (.62,.55,.45), .55)
def floorlamp(x,y,z,ang=0): p = Part("floor lamp",x,y,z,ang); p.cyl(0,0,0,.025,.15,BLACK); p.tube((0,0,.02),(0,0,1.45),.011,BRASS); p.tube((0,0,1.45),(0,.34,1.62),.009,BRASS); p.cyl(0,.34,1.42,1.62,.17,BRASS,.05); p.cyl(0,.34,1.425,1.45,.05,BULB); p.done(0)
LIGHTS = []
def glow(x,y,z,e=18,r=.12):
    l = bpy.data.lights.new("lamp",'POINT'); l.energy = e; l["day"] = e; l.color = (1,.70,.42); l.shadow_soft_size = r; o = bpy.data.objects.new("lamp",l); o.location = (x,y,z); o.visible_glossy = False; sc.collection.objects.link(o); LIGHTS.append(l)
def pendant(x,y,zc,drop,r=.17,m=None,e=14): p = Part("pendant",x,y,zc); p.tube((0,0,0),(0,0,-drop),.005,BLACK); q=[(r,0),(r*.96,.05),(r*.75,.11),(r*.35,.16),(r*.1,.18)]; [p.cyl(0,0,-drop-.18+a[1],-drop-.18+b[1],a[0],m or BRASS,b[0]) for a,b in zip(q,q[1:])]; p.cyl(0,0,-drop-.165,-drop-.12,.05,BULB); p.done(0); glow(x,y,zc-drop-.24,e)
def pot(x,y,z,s=1,kind=None,m=None): p = Part("pot",x,y,z); p.cyl(0,0,0,.34*s,.13*s,m or random.choice([plainc,clay2,clay3]),.19*s); p.cyl(0,0,.30*s,.335*s,.17*s,RUBBER); p.done(.01); put(kind or FERNS[0],x,y,z+.30*s,.72*s,1.25)
def art(x,y,z,ang,w,h):                                  # simple framed mid-century abstract, drawn here
    p = Part("artwork",x,y,z,ang); p.box(-w/2,w/2,0,.03,-h/2,h/2,WALNUT); p.box(-w/2+.03,w/2-.03,.03,.034,-h/2+.03,h/2-.03,PAPER); c = random.sample(ARTC,4)
    p.disc(-w*.12,.034,h*.12,min(w,h)*.21,.002,c[0]); p.box(-w*.36,w*.34,.0345,.0365,-h*.30,-h*.20,c[1]); p.box(-w*.30,w*.12,.0345,.0367,-h*.20,-h*.08,c[2]); p.disc(w*.20,.036,-h*.02,min(w,h)*.10,.002,c[3]); p.done(0)
PAPER = plain("art paper",(.72,.66,.55),.9); ARTC = [plain("art ink",c,.85) for c in ((.55,.13,.04),(.03,.12,.14),(.62,.36,.06),(.10,.14,.07),(.04,.035,.03),(.36,.16,.12))]
def toilet(x,y,z,ang): p = Part("toilet",x,y,z,ang); p.soft(-.19,.19,-.10,.42,.0,.40,WHITE,.55); p.soft(-.19,.19,-.12,.42,.38,.44,WHITE,.6); p.box(-.2,.2,-.30,-.12,.0,.78,WHITE); p.done(.02)
def basin(p,u,v,z):                                        # thin-walled bowl
    n = 32; prof = ((.02,.0),(.145,.0),(.185,.05),(.212,.115),(.210,.122),(.200,.118),(.172,.055),(.13,.022),(.02,.018)); p.add([(u+r*math.cos(2*math.pi*i/n),v+r*math.sin(2*math.pi*i/n),z+q) for r,q in prof for i in range(n)],[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]+[tuple(range(n))[::-1],tuple((len(prof)-1)*n+i for i in range(n))],WHITE,True)
def vanity(x,y,z,ang,w,basins=1,d=.55):
    p = Part("vanity",x,y,z,ang); p.box(-w/2,w/2,-d/2,d/2-.02,.22,.80,WALNUT); p.box(-w/2-.01,w/2+.01,-d/2,d/2,.80,.85,QUARTZ); n = max(2,round(w/.5)); [p.box(-w/2+w*i/n-.003,-w/2+w*i/n+.003,d/2-.025,d/2-.017,.24,.79,BLACK) for i in range(1,n)]
    for i in range(basins): c = (i-(basins-1)/2)*w/basins; basin(p,c,0,.85); p.tube((c,-d/2+.08,.85),(c,-d/2+.08,1.14),.012,BRASS); p.tube((c,-d/2+.08,1.14),(c,-.02,1.12),.010,BRASS); p.box(c-.36,c+.36,-d/2-.0,-d/2+.03,1.15,2.0,WALNUT); p.box(c-.33,c+.33,-d/2+.03,-d/2+.033,1.18,1.97,MIRROR)
    p.done(.004)
# ------------------------------------------------------------------ the music + books theme
TITLES = {m:plain("spine title",m.diffuse_color[:3],.6) for m in SPINES}; _bk = random.Random(77)      # the walkthrough prints a title on every one of these
def _title(n=128): k = _bk.randrange(n); c,q = k%4,k//4; return lambda a,b: ((c+.01+a*.98)/4,(q+.03+b*.94)/32)      # a runs down the spine, b across it
def book(p, u, v, z, w, h, d, m):                        # upright: cloth sides, a titled spine toward the room, paper showing on top
    p.uv = getattr(p,"uv",{}); f = _title(); k = len(p.f); P = [(a,b,c) for c in (z,z+h) for a,b in ((u,v-d),(u+w,v-d),(u+w,v),(u,v))]+[(u,v-.007,z+h),(u+w,v-.007,z+h)]
    p.add(P,[(0,4,7,3),(1,2,6,5),(8,9,6,7)],m); p.add([P[i] for i in (4,5,9,8)],[(0,1,2,3)],PAGES); p.uv[len(p.f)] = [f(1,0),f(0,0),f(0,1),f(1,1)]; p.add([P[i] for i in (3,7,6,2)],[(0,1,2,3)],TITLES[m])
def bookflat(p, u, v, z, w, h, t, m, ang=0):             # lying down: w = spine to edge, h = along the spine
    c,s = math.cos(math.radians(ang)),math.sin(math.radians(ang)); q = lambda a,b,e: (u+a*c-b*s,v+a*s+b*c,z+e); bx = lambda a0,a1,b0,b1,e0,e1,mm: p.add([q(a,b,e) for e in (e0,e1) for a,b in ((a0,b0),(a1,b0),(a1,b1),(a0,b1))],HEX,mm)
    bx(-w/2+.004,w/2-.004,-h/2+.004,h/2-.004,.003,t-.003,PAGES); bx(-w/2,w/2,-h/2,h/2,0,.003,m); bx(-w/2,w/2,-h/2,h/2,t-.003,t,m); p.uv = getattr(p,"uv",{}); f = _title(); p.uv[len(p.f)] = [f(1,1),f(1,0),f(0,0),f(0,1)]; p.add([q(-w/2-.0008,b,e) for b,e in ((-h/2,0),(-h/2,t),(h/2,t),(h/2,0))],[(0,1,2,3)],TITLES[m])
def books(p, u0, u1, v, z, maxh, fill=.92):
    u = u0
    while u < u1-.03:
        if random.random() > fill: u += rnd(.05,.16); continue
        w,h,d = rnd(.016,.045),min(maxh-.02,rnd(.19,.29)),rnd(.14,.19)
        if u+w > u1: break
        book(p,u,v,z,w-.001,h,d,random.choice(SPINES)); u += w
def records(p, u0, u1, v, z):                            # sleeves are 12 inches square and thin
    u = u0
    while u < u1-.008: w = rnd(.0045,.010); p.box(u,u+w*.93,v-.315-rnd(0,.008),v-rnd(0,.012),z,z+.315,random.choice(SPINES)); u += w
def sleeve(p, u, v, z, s=.31, lean=-8):                  # record cover on display
    a,b,c = random.sample(SPINES,3); r = (lean,v,z); p.box(u-s/2,u+s/2,v-.006,v,z,z+s,a,r); k = random.randrange(3); q = lambda *g: p.box(*g,r)
    if k==0: [q(u-s*.42+s*.14*i,u-s*.34+s*.14*i,v,v+.001,z+s*.1,z+s*(.3+.1*((i*3)%6)),(b,c)[i%2]) for i in range(6)]
    elif k==1: q(u-s*.3,u+s*.3,v,v+.001,z+s*.2,z+s*.8,b); q(u-s*.15,u+s*.15,v+.001,v+.002,z+s*.35,z+s*.65,c)
    else: q(u-s*.5,u+s*.5,v,v+.001,z,z+s*.45,b); q(u-s*.12,u+s*.12,v+.001,v+.002,z+s*.32,z+s*.56,c)
def turntable(p, u, v, z, s=1):
    p.box(u-.23*s,u+.23*s,v-.18*s,v+.18*s,z+.02,z+.09,WALNUT); [p.cyl(u+a,v+b,z,z+.02,.018,BLACK,n=12) for a in (-.19,.19) for b in (-.14,.14)]; p.cyl(u-.045,v,z+.09,z+.105,.152,STEEL,n=40); p.cyl(u-.045,v,z+.105,z+.109,.15,VINYL,n=40); p.cyl(u-.045,v,z+.109,z+.1105,.05,random.choice(SPINES[:3]+SPINES[6:7]),n=24); p.cyl(u-.045,v,z+.109,z+.12,.004,STEEL,n=8)
    p.cyl(u+.17,v-.11,z+.09,z+.135,.026,STEEL,n=16); p.tube((u+.17,v-.11,z+.135),(u+.135,v+.06,z+.128),.005,STEEL); p.tube((u+.135,v+.06,z+.128),(u+.075,v+.10,z+.116),.005,STEEL); p.cyl(u+.17,v+.12,z+.09,z+.10,.016,BRASS,n=12)
CONE = plain("speaker cone",(.05,.048,.045),.7); KEV = plain("tan cone",(.42,.27,.10),.6)
def speaker(p, u, v, z, h=.6, w=.28, d=.28):
    p.box(u-w/2,u+w/2,v-d,v,z,z+h,WALNUT); p.box(u-w/2+.012,u+w/2-.012,v,v+.006,z+.012,z+h-.012,BLACK); r = w*.36; c = z+h*.30 if h<.75 else z+h*.24
    def cone(zz,rr,m): p.disc(u,v+.006,zz,rr*1.12,.008,STEEL,rr*1.08); p.disc(u,v+.013,zz,rr,.002,RUBBER); p.disc(u,v+.014,zz,rr*.86,.003,m,rr*.3); p.disc(u,v+.016,zz,rr*.28,.008,BLACK,rr*.18)
    cone(c,r,KEV)
    if h>.75: cone(z+h*.52,r*.92,KEV)
    p.disc(u,v+.006,z+h*.80,r*.36,.007,BRASS,r*.26); p.disc(u,v+.012,z+h*.80,r*.16,.006,BLACK,r*.10)
def standspeaker(x,y,z,ang,h=1.05,w=.30): p = Part("floor speaker",x,y,z,ang); speaker(p,0,.16,.05,h,w,.34); [p.cyl(a,b,0,.05,.018,BRASS,n=10) for a in (-.1,.1) for b in (-.12,.1)]; p.done(.004)
def library(x,y,z,ang,w,h,vinyl=.3,player=None,d=.36,top_items=False,plants=True):
    """Built-in shelves filled with books and records. x,y = middle of the back. player = index of the bay holding a record player."""
    p = Part("library",x,y,z,ang); n = max(1,round(w/.86)); bw = w/n; row = .365; r = max(1,int((h-.08)/row)); row = (h-.06)/r
    p.box(-w/2,w/2,0,.02,0,h,WALNUT); [p.box(-w/2+bw*i-.014,-w/2+bw*i+.014,0,d,0,h,WALNUT) for i in range(n+1)]; [p.box(-w/2,w/2,0,d,.0+row*j,.03+row*j,WALNUT) for j in range(r)]; p.box(-w/2-.014,w/2+.014,0,d+.01,h-.03,h,WALNUT)
    for i in range(n):
        a,b = -w/2+bw*i+.02,-w/2+bw*(i+1)-.02
        for j in range(r):
            zz = .031+row*j
            if player == i and j == 2 and r > 4: turntable(p,(a+b)/2,.19,zz); continue
            if player == i and j == 3 and r > 4: continue
            if player is not None and r > 4 and j == 2 and abs(i-player) == 1: speaker(p,(a+b)/2,.27,zz,min(.33,row-.04),.22,.22); books(p,a,(a+b)/2-.13,d-.05,zz,row-.03); books(p,(a+b)/2+.13,b,d-.05,zz,row-.03); continue
            k = random.random(); low = j < 2
            if k < vinyl*(1.7 if low else .7) and row > .345: records(p,a,b-(rnd(0,.3) if random.random()<.4 else 0),d-.02,zz)
            elif k < .90: 
                q = b-rnd(0,.32) if random.random()<.4 else b; books(p,a,q,d-.05,zz,row-.03)
                if b-q > .16: c = (q+b)/2; p.soft(c-.055,c+.055,d-.22,d-.11,zz,zz+rnd(.1,.2),random.choice([plainc,clay2,clay3,BRASS]),.8)
            else: sleeve(p,(a+b)/2,d-.17,zz,min(.31,row-.05)); books(p,a,(a+b)/2-.18,d-.05,zz,row-.03)
    if player is not None and r <= 4: turntable(p,0,.18,h); speaker(p,-w/2+.16,.27,h,.34,.21,.22); speaker(p,w/2-.16,.27,h,.34,.21,.22)
    return p.done(0)
def credenza(x,y,z,ang,w,h=.62,gear=True,vin=True):      # low cabinet: records below, player and speakers on top
    p = Part("record credenza",x,y,z,ang); d = .42; p.box(-w/2,w/2,0,d,.16,.19,WALNUT); p.box(-w/2,w/2,0,d,h-.03,h,WALNUT); p.box(-w/2,w/2,0,.02,.16,h,WALNUT); n = max(2,round(w/.6)); [p.box(-w/2+(w-.025)*i/n,-w/2+(w-.025)*i/n+.025,0,d,.16,h,WALNUT) for i in range(n+1)]
    [p.tube((sg*(w/2-.12),q,.16),(sg*(w/2-.08),q+(.03 if q>.2 else -.0),0),.018,WALNUT,.011) for sg in (-1,1) for q in (.06,d-.07)]
    for i in range(n): a,b = -w/2+w*i/n+.03,-w/2+w*(i+1)/n-.02; (records if (i%3!=2 and vin and h>.53) else books)(p,a,b,d-.04,.191,*((.3,) if not(i%3!=2 and vin and h>.53) else ()))
    if gear: turntable(p,0,.21,h); speaker(p,-w/2+.17,.32,h,.40,.23,.24); speaker(p,w/2-.17,.32,h,.40,.23,.24); sleeve(p,.42 if w>1.7 else .36,.12,h) if w>1.5 else None
    p.done(.003)
def recordwall(x,y,z,ang,cols,rows,s=.31,gap=.05):       # covers displayed on slim ledges
    p = Part("record wall",x,y,z,ang)
    for j in range(rows): p.box(-cols*(s+gap)/2,cols*(s+gap)/2,0,.055,j*(s+gap+.04)-.02,j*(s+gap+.04),WALNUT); [sleeve(p,(i-(cols-1)/2)*(s+gap),.045,j*(s+gap+.04),s,-3) for i in range(cols)]
    p.done(0)
def guitar(x,y,z,ang,body,kind="electric",tilt=0):       # z = bottom of the body
    p = Part("guitar",x,y,z,ang); A = kind == "acoustic"; k = 1.18 if A else 1; pts = curve([(0,0),(.155*k,.055),(.175*k,.17),(.115*k,.27),(.135*k,.37),(.095*k,.43 if A else .46),(.03,.43),(-.03,.43),(-.095*k,.43 if A else .44),(-.135*k,.37),(-.115*k,.27),(-.175*k,.17),(-.155*k,.055)],True,5); th = .10 if A else .042
    p.plate(pts,0,th,body); p.box(-.027,.027,th*.45,th+.016,.30,.90,OAKW); p.box(-.025,.025,th+.016,th+.021,.30,.90,WALNUT); [p.box(-.025,.025,th+.021,th+.0225,.36+.045*i-.0009*i*i,.3615+.045*i-.0009*i*i,STEEL) for i in range(14)]
    p.plate([(-.03,.90),(.03,.90),(.045,.96),(.035,1.07),(-.03,1.05),(-.045,.96)],th*.45,th+.012,body if not A else WALNUT); [p.disc(sg*.05,th*.6,.94+.035*i,.008,.01,STEEL,n=8) for sg in (-1,1) for i in range(3)]
    if A: p.disc(0,th,.265,.05,.001,BLACK)
    else: p.plate([(.03,.10),(.12,.12),(.11,.25),(.05,.36),(-.06,.37),(-.05,.2)],th,th+.002,CREAMP); [p.box(-.035,.035,th+.002,th+.012,q,q+.022,BLACK) for q in (.16,.22,.28)]; [p.disc(.10,th,.09+.04*i,.011,.012,BRASS,n=10) for i in range(2)]
    p.box(-.04,.04,th,th+.012,.085,.105,BLACK if A else STEEL); [p.tube((q,th+.026,.095),(q*.8,th+.026,.93),.0009,STEEL,n=4) for q in (-.02,-.012,-.004,.004,.012,.02)]; p.done(0)
CREAMP = plain("pickguard",(.78,.72,.58),.3)
def amp(x,y,z,ang,w=.62,h=.52): p = Part("guitar amp",x,y,z,ang); p.box(-w/2,w/2,-.13,.12,.02,h,LEATHER); p.box(-w/2+.03,w/2-.03,.12,.125,.05,h-.12,JUTE); p.box(-w/2+.03,w/2-.03,.12,.126,h-.10,h-.03,BRASS); [p.disc(-w/2+.09+.07*i,.126,h-.065,.014,.016,BLACK,n=12) for i in range(7)]; p.tube((-.1,0,h+.02),(.1,0,h+.02),.012,LEATHER); p.done(.01)
def djbooth(x,y,z,ang):
    p = Part("dj booth",x,y,z,ang); w,d,h = 2.05,.62,.92; q = -w/2                             # slatted wood front faces the room
    while q < w/2-.03: p.box(q,q+.04,d/2-.02,d/2+.01,.06,h-.05,WALNUT); q += .062
    p.box(-w/2,w/2,-d/2,d/2-.02,h-.05,h,WALNUT); [p.box(a,a+.03,-d/2,d/2-.02,0,h-.05,WALNUT) for a in (-w/2,-.34,.31,w/2-.03)]; p.box(-w/2,w/2,-d/2,d/2-.03,.06,.09,WALNUT); p.box(-w/2,w/2,-d/2,d/2-.03,.47,.50,WALNUT); p.box(-w/2+.03,w/2-.03,d/2-.05,d/2-.03,.06,h-.05,RUBBER)
    for zz in (.09,.50): [records(p,a,b,d/2-.06,zz) for a,b in ((-w/2+.04,-.35),(-.30,.30),(.35,w/2-.04))]
    for sg in (-1,1): turntable(p,sg*.60,0,h,1)
    p.box(-.17,.17,-.18,.18,h,h+.075,BLACK); [p.cyl(-.11+.055*i,-.12+.05*j,h+.075,h+.093,.011,(STEEL,BRASS)[(i+j)%2],n=10) for i in range(5) for j in range(4)]; [p.box(-.10+.066*i,-.082+.066*i,.09,.16,h+.075,h+.088,STEEL) for i in range(4)]
    p.tube((.86,-.1,h+.02),(.86,.12,h+.02),.05,RUBBER); p.tube((-.95,-.2,h),(-.95,-.2,h+.3),.006,BRASS); p.cyl(-.95,-.2,h+.27,h+.34,.045,BRASS,.02); p.done(.002)
def keys(x,y,z,ang): p = Part("keyboard",x,y,z,ang); p.box(-.62,.62,-.15,.15,.70,.79,WALNUT); p.box(-.58,.58,-.02,.145,.79,.80,WHITE); [p.box(-.57+.0223*i*1,-.558+.0223*i,-.02,.075,.80,.812,BLACK) for i in range(52) if i%7 not in (2,6)]; [p.cyl(-.5+.09*i,-.09,.79,.805,.013,BRASS,n=10) for i in range(8)]; [p.tube((sg*.55,-.12*t_,.70),(-sg*.0+sg*.5,.16*t_,0),.014,BLACK) for sg in (-1,1) for t_ in (-1,1)]; p.done(.003)
def tv(x,y,z,ang,w=1.9): h = w*.5625; p = Part("tv",x,y,z,ang); p.box(-w/2,w/2,0,.035,-h/2,h/2,BLACK); canvas(p,w-.024,h-.024,.0365,"rosalie"); list(CANVASES.values())[-1]["tv"] = 1; p.done(0)          # shows the paintings and photographs in turn
def outdoor_chair(x,y,z,ang): p = Part("deck lounge chair",x,y,z,ang); p.box(-.36,.36,-.36,.36,.26,.30,TEAK); [p.box(a,a+.06,b,b+.06,0,.55,TEAK) for a in (-.40,.34) for b in (-.36,.30)]; [p.box(a,a+.08,-.38,.38,.55,.58,TEAK) for a in (-.41,.33)]; p.soft(-.33,.33,-.30,.36,.29,.43,LINEN,.25); p.soft(-.33,.33,-.40,-.24,.40,.86,LINEN,.3,(-16,-.3,.4)); [p.box(-.33+.11*i,-.27+.11*i,-.44,-.41,.28,.82,TEAK,(-16,-.3,.4)) for i in range(7)]; p.done(.004)
def lounger(x,y,z,ang): p = Part("pool lounger",x,y,z,ang); [p.box(a,a+.05,-.95,.95,.22,.28,TEAK) for a in (-.33,.28)]; [p.box(-.33,.33,-.93+.12*i,-.85+.12*i,.27,.29,TEAK) for i in range(16)]; [p.box(a,a+.05,b,b+.05,0,.24,TEAK) for a in (-.33,.28) for b in (-.85,.8)]; p.soft(-.30,.30,-.35,.95,.28,.38,LINEN,.2); p.soft(-.30,.30,-.95,-.33,.28,.38,LINEN,.2,(-34,-.35,.32)); p.soft(-.2,.2,-.93,-.72,.37,.47,RUST,.5,(-34,-.35,.32)); p.done(.004)
def car(x,y,z,m):
    p = Part("car",x,y,z); side = lambda pts: curve(pts,True,4); prof = side([(-2.2,.42),(-2.23,.68),(-1.75,.84),(-1.1,.93),(-.55,1.36),(.55,1.42),(1.35,1.05),(2.1,.98),(2.22,.7),(2.18,.40),(0,.30)]); p.plate([(u,q) for u,q in prof],-.88,.88,m); o = p.done(.09)
    p = Part("car glass",x,y,z); p.plate([(-.98,.96),(-.50,1.31),(.52,1.36),(1.18,1.04)],-.90,.90,SCREEN); [(p.disc(u,-.93,.33,.33,.24,RUBBER),p.disc(u,-.935,.33,.21,.01,STEEL),p.disc(u,.70,.33,.33,.24,RUBBER),p.disc(u,.935,.33,.21,.01,STEEL)) for u in (-1.38,1.38)]; [p.box(-2.24,-2.2,v,v+.35,.62,.70,WHITE) for v in (-.75,.4)]; p.done(.01)

# ------------------------------------------------------------------ version 6: stacked stairs, bunks, wardrobes, plain drawers
SLOPE = 2/3                                              # every flight climbs at this one angle, so stacked flights stay parallel
def flight(x0,x1,ya,za,zb,n,sides=(1,1)):                # open treads between two slim stringers, with rails running parallel. returns where it lands
    r = (zb-za)/n; run = r/SLOPE; L = (n-1)*run; line = lambda u: r+SLOPE*u; p = Part("stair",(x0+x1)/2,ya,za,90); h = (x1-x0)/2   # u = up the hill, v = toward the left
    for i in range(n-1): p.box(run*i-.03,run*(i+1),-h+.05,h-.05,r*(i+1)-.055,r*(i+1),OAKW)
    for sg in (-1,1):
        a,b = (h-.05,h) if sg > 0 else (-h,-h+.05); D = .27; p.plate([(-.04,0),((D-r)/SLOPE,0),(L,line(L)-D),(L,line(L)-.01),(-.04,line(-.04)-.01)],a,b,WALNUT)
        if not sides[0 if sg > 0 else 1]: continue
        c = (a+b)/2; tip = L+.02; p.tube((-.04,c,line(-.04)+.90),(tip,c,line(tip)+.90),.024,TEAK,n=12)
        for q in (.15,.30,.45,.60,.75): p.tube((-.02,c,line(-.02)+q),(L,c,line(L)+q),.0065,BRASS,n=6)
        for i in range(5): u = L*i/4-.0; p.tube((u,c,line(u)-.03),(u,c,line(u)+.90),.011,BLACK)
    p.done(0); return ya+L
def chest(x,y,z,ang,w,h=.72,d=.45,rows=3,legs=.14):      # drawers or a low cabinet: no books, no gear
    p = Part("chest",x,y,z,ang); n = max(1,round(w/.75)); p.box(-w/2,w/2,0,d,legs,h,WALNUT); p.box(-w/2-.01,w/2+.01,0,d+.015,h,h+.025,WALNUT); H = (h-legs-.02)/rows
    for i in range(n):
        for j in range(rows): a,b,c = -w/2+w*i/n+.012,-w/2+w*(i+1)/n-.012,legs+.012+H*j; p.box(a,b,d,d+.016,c,c+H-.012,OAKW); p.box((a+b)/2-.07,(a+b)/2+.07,d+.016,d+.03,c+H*.72,c+H*.72+.012,BRASS)
    [p.box(sg*(w/2-.06)-.02,sg*(w/2-.06)+.02,q,q+.04,0,legs,WALNUT) for sg in (-1,1) for q in (.03,d-.07)] if legs else None
    p.done(.003)
CLOTH = None
_cl = random.Random(31)
def garment(p, u, v, zr, L, c, r_=_cl):                 # seen from the side on its hanger: sloping shoulders, folds that deepen toward the hem, two sleeves
    ph,p2 = r_.uniform(0,6),r_.uniform(0,6); wide = r_.uniform(.94,1.04); n = 14; lev = [(0,.040,.011),(.016,.070,.016),(.034,.125,.018),(.070,.198,.019),(.125,.212,.021)]+[(.125+(L-.125)*t,.206+.014*t,.021+.010*t) for t in (.25,.5,.75,.97,1)]
    pts = []
    for dz,w,h in lev:
        t = dz/L
        for i in range(n): a = 2*math.pi*i/n; b = w*wide*math.copysign(abs(math.cos(a))**.8,math.cos(a)); fo = t*(.0075*math.sin(b*30+ph)+.0045*math.sin(b*67+p2)); pts.append((u+h*(1.0 if dz < L else .8)*math.copysign(abs(math.sin(a))**.7,math.sin(a))+fo,v+b,zr-.055-dz+(.012*math.sin(b*9+ph) if t > .9 else 0)))
    m = len(lev); p.add(pts,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(m-1) for i in range(n)]+[tuple((m-1)*n+i for i in range(n))],c,True)
    for sg in (-1,1):
        SL = min(.60,L*.86); q = [(.062,.186,.030,.016),(.16,.214,.040,.018),(.34,.222,.036,.017),(SL,.214+r_.uniform(-.008,.012),.030,.015)]; sp = []
        for j,(dz,b,hw,ht) in enumerate(q): sp += [(u+ht*math.sin(a)*1.05+.006*sg*j/3+.004*math.sin(a*3+ph+j),v+sg*b*wide+hw*math.cos(a),zr-.055-dz) for a in [2*math.pi*i/8 for i in range(8)]]
        p.add(sp,[(j*8+i,(j+1)*8+i,(j+1)*8+(i+1)%8,j*8+(i+1)%8) for j in range(3) for i in range(8)]+[tuple(24+i for i in range(8))],c,True)
    p.pipe([(u,v-.0,zr+.012),(u,v+.014,zr+.016),(u,v+.018,zr+.002),(u,v+.004,zr-.018),(u,v,zr-.062)],.0022,STEEL,n=5)
def folded(p, u0, u1, v0, v1, z0, z1, c, r_=_cl):       # a jumper folded in half: two rounded edges at the front with a crease between
    h = (z1-z0)/2; ring = [(v0,z0)]
    for k in range(2): e = v1-r_.uniform(0,.012); ring += [(e-h/2+h/2*math.sin(a),z0+h*k+h/2-h/2*math.cos(a)) for a in [math.pi*i/4 for i in range(5)]]+([(e-h*.75,z0+h)] if k == 0 else [])
    ring.append((v0,z1)); n = len(ring); st = [(u0,.80),(u0+.012,1),(u0+(u1-u0)*.35,1),(u0+(u1-u0)*.68,1),(u1-.012,1),(u1,.80)]; zc = (z0+z1)/2; ph = r_.uniform(0,6); pts = [(u,v-(1-k)*.02+.004*math.sin(u*14+ph),zc+(z-zc)*k*(1+.10*math.sin(u*9+ph))) for u,k in st for v,z in ring]
    p.add(pts,[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(len(st)-1) for i in range(n)]+[tuple(range(n)),tuple((len(st)-1)*n+i for i in range(n))[::-1]],c,True)
def wardrobe(x,y,z,ang,w,h=2.45,d=.56,plan=None):        # open built-in: hanging rails, folded shelves, drawers, a warm light strip
    global CLOTH; CLOTH = CLOTH or [LINEN,CREAM,NAVY,CHAR,RUST,SAGEF,OCHRE,JUTE]
    n = max(1,round(w/.86)); bw = w/n; plan = plan or ["long","fold","double"]; p = Part("wardrobe",x,y,z,ang); p.box(-w/2,w/2,0,.02,0,h,OAKW); [p.box(-w/2+bw*i-.015,-w/2+bw*i+.015,0,d,0,h,WALNUT) for i in range(n+1)]; p.box(-w/2-.015,w/2+.015,0,d+.01,h,h+.04,WALNUT); p.box(-w/2,w/2,0,d,.0,.08,WALNUT); p.box(-w/2,w/2,0,d,h-.36,h-.335,WALNUT); p.box(-w/2+.02,w/2-.02,d-.05,d-.035,h-.372,h-.361,BULB)
    def hang(a,b,zr,lo,hi):
        p.tube((a,.28,zr),(b,.28,zr),.012,BRASS); u = a+.05; c = random.choice(CLOTH); L = rnd(lo,hi)
        while u < b-.05:
            if random.random() < .35: c = random.choice(CLOTH)
            if random.random() < .3: L = rnd(lo,hi)
            t = rnd(.018,.032); garment(p,u,.28,zr,L,c); u += rnd(.05,.085)
    for i in range(n):
        a,b = -w/2+bw*i+.02,-w/2+bw*(i+1)-.02; k = plan[i%len(plan)]
        for q in (a+.02,(a+b)/2): p.soft(q+.02,q+bw/2-.06,.08,.46,h-.33,h-.33+rnd(.16,.26),random.choice((JUTE,LINEN,CHAR)),.25,None,12,6)
        if k == "long":
            hang(a,b,h-.45,.85,1.15)
            for q in range(3): u = a+.13+q*(b-a-.26)/2; [p.soft(u+e-.042,u+e+.042,.14,.42,.085,.17,(LEATHER,BLACK,CHAR)[q],.5,None,10,6) for e in (-.05,.05)]
        elif k == "double": hang(a,b,h-.45,.62,.74); hang(a,b,h-1.40,.62,.72)
        else:
            for j in range(3): c = .09+.21*j; p.box(a,b,d-.02,d,c,c+.20,OAKW); p.box((a+b)/2-.08,(a+b)/2+.08,d,d+.014,c+.14,c+.152,BRASS)
            p.box(a,b,0,d,.725,.75,WALNUT)
            for j in range(3):
                c = .75+.42*j; p.box(a,b,0,d-.03,c-.025,c,WALNUT)
                for q in range(2):
                    u = a+(b-a)*(q+.5)/2; H = c
                    for _ in range(random.randint(3,5)): t = rnd(.035,.055); folded(p,u-.16,u+.16,.12,.47,H,H+t*.93,random.choice(CLOTH)); H += t*.93
    p.done(0)
def bunks(x,y,z,ang,w=4.2,d=.98,cols=((0,1),(2,3))):     # built-in bunks, ship style. x,y = middle of the back wall
    p = Part("bunks",x,y,z,ang); n = len(cols); bw = w/n; H = 2.62; tone = (NAVY,OCHRE,SAGEF,RUST)
    p.box(-w/2,w/2,0,.025,0,H,OAKW); [p.box(-w/2+bw*i-.03,-w/2+bw*i+.03,0,d,0,H,WALNUT) for i in range(n+1)]; p.box(-w/2-.03,w/2+.03,0,d+.01,H,H+.05,WALNUT)
    for i in range(n):
        a,b = -w/2+bw*i+.03,-w/2+bw*(i+1)-.03
        for j,zz in enumerate((.42,1.56)):
            c = tone[cols[i][j]]; p.box(a,b,0,d,zz-.14,zz,WALNUT); p.soft(a+.01,b-.01,.03,d-.03,zz,zz+.17,LINEN,.14); s = 1 if i else -1; e = b if i else a
            p.soft(min(e-s*.05,e-s*.46),max(e-s*.05,e-s*.46),.14,d-.12,zz+.14,zz+.30,CREAM,.42); q0,q1 = (a+.02,b-.62) if i else (a+.62,b-.02); p.soft(q0,q1,.02,d-.015,zz+.11,zz+.235,c,.16); p.soft(q0,q1 if q1-q0 < .5 else q0+.5,.015,d-.01,zz+.13,zz+.265,CREAM,.2) if not i else p.soft(q1-.5,q1,.015,d-.01,zz+.13,zz+.265,CREAM,.2)
            u = e-s*.25; p.tube((u,.03,zz+.66),(u,.13,zz+.66),.008,BRASS); p.cyl(u,.14,zz+.58,zz+.67,.05,BRASS,.02); p.cyl(u,.14,zz+.575,zz+.585,.035,BULB); p.box(u-.17,u+.17,.025,.13,zz+.40,zz+.42,WALNUT)
        for q in (.24,.36): p.box(a if i else a+.46,b-.46 if i else b,d-.03,d,1.56+q-.035,1.56+q,WALNUT)      # guard rail with a gap at the ladder
        p.box(a+.05,b-.05,d-.02,d-.004,.05,.25,OAKW); [p.box(k_-.07,k_+.07,d-.004,d+.01,.19,.202,BRASS) for k_ in (a+bw*.27,b-bw*.27)]
        L0 = (b-.40,b-.06) if i else (a+.06,a+.40); [p.box(q-.018,q+.018,d+.01,d+.05,0,1.95,TEAK) for q in L0]; [p.box(L0[0],L0[1],d+.012,d+.048,.28+.27*q,.305+.27*q,TEAK) for q in range(5)]
    p.done(0)
    for i in range(n): a = math.radians(ang); u = (-w/2+bw*(i+.5)); v = .5; [glow(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a),z+q,4,.08) for q in (1.15,2.35)]
def curtain(x,y0,y1,z0,z1,m,axis="x"):                   # gathered cloth on a rail
    p = Part("curtain",0,0); n = 40; c = [(y0+(y1-y0)*i/n, .045*math.sin(i*1.35)) for i in range(n+1)]; w = lambda s,o,z: (s,x+o,z) if axis == "x" else (x+o,s,z)
    p.add([w(s,o,z) for z in (z0,z1) for s,o in c],[(i,i+1,n+2+i,n+1+i) for i in range(n)],m,True); p.done(0)
def jars(x,y,z,ang,w,rows=5,d=.34):                      # pantry shelves
    p = Part("pantry shelves",x,y,z,ang)
    for j in range(rows):
        zz = .25+.42*j; p.box(-w/2,w/2,0,d,zz-.03,zz,WALNUT); u = -w/2+.09
        while u < w/2-.09: r = rnd(.04,.075); p.cyl(u,rnd(.13,.2),zz,zz+rnd(.12,.28),r,random.choice([clay2,clay3,plainc,WHITE,OCHRE,JUTE]),r*rnd(.75,1),n=16); u += 2*r+rnd(.03,.09)
    p.done(0)

def tub(x,y,z,ang,l,w,h=.60):                            # hollow tub: smooth shell, rolled rim, water sitting below the rim
    p = Part("tub",x,y,z,ang); n = 48; P = lambda c: math.copysign(abs(c)**.62,c); ring = lambda a,b,q: [(a*P(math.cos(2*math.pi*i/n)),b*P(math.sin(2*math.pi*i/n)),q) for i in range(n)]
    A,B = l/2,w/2; prof = [(A*.80,B*.76,0),(A*.86,B*.84,.05),(A*.94,B*.93,h*.5),(A*.985,B*.98,h*.85),(A,B,h*.97),(A*.985,B*.97,h),(A*.95,B*.91,h),(A*.93,B*.875,h*.96),(A*.89,B*.82,h*.6),(A*.80,B*.72,.12)]; pts = [q for r in prof for q in ring(*r)]; m = len(prof)
    p.add(pts,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(m-1) for i in range(n)]+[tuple((m-1)*n+i for i in range(n))],WHITE,True); p.done(0)
    q = Part("tub water",x,y,z,ang); q.add(ring(A*.915,B*.855,h*.80),[tuple(range(n))],TUBW); q.done(0)
GLAZE = {k_: [plain(f"glaze {k_} {i}",tuple(c*f for c in col),.12) for i,f in enumerate((.72,.88,1,1.18))] for k_,col in (("sage",(.13,.20,.13)),("sea",(.035,.16,.17)),("clay",(.42,.17,.08)))}
def tiles(x,y,z,ang,w,h,tone="sage",tw=.075,th=.20):     # small upright glazed tiles, each a slightly different shade
    p = Part("glazed tile",x,y,z,ang); nu,nz = round(w/tw),round(h/th); a,b = w/nu,h/nz; p.box(-w/2,w/2,0,.004,0,h,plainc)
    for i in range(nu):
        for j in range(nz): p.box(-w/2+a*i+.002,-w/2+a*(i+1)-.002,.004,.010+rnd(0,.0015),b*j+.002,b*(j+1)-.002,random.choice(GLAZE[tone]))
    p.done(0)
def slats(x,y,z,ang,w,h):                                # upright redwood battens over a dark backing
    p = Part("slat wall",x,y,z,ang); p.box(-w/2,w/2,0,.008,0,h,CHAR); n = int(w/.078)
    for i in range(n): u = -w/2+w*(i+.5)/n; p.box(u-.021,u+.021,.008,.040,0,h,TEAK)
    p.done(0)

def jacket(x,y,z,ang,c):                                 # hanging coat: body, collar and two sleeves; z = hook height
    p = Part("jacket",x,y,z,ang); p.plate(curve([(-.10,-.05),(.10,-.05),(.21,-.12),(.235,-.45),(.25,-.80),(0,-.83),(-.25,-.80),(-.235,-.45),(-.21,-.12)],True,4),.03,.13,c)
    for sg in (-1,1): p.tube((sg*.18,.08,-.12),(sg*.285,.09,-.42),.062,c,.055,12); p.tube((sg*.285,.09,-.40),(sg*.30,.11,-.72),.055,c,.043,12)
    p.tube((-.09,.08,-.04),(.09,.08,-.04),.035,c,n=12); p.box(-.004,.004,.13,.134,-.80,-.10,BLACK); [p.disc(.02,.133,-.2-.13*i,.009,.004,BRASS,n=10) for i in range(5)]; p.done(.025)

# ------------------------------------------------------------------ version 6, second pass: water, forest floor, retreats, signs of life
def blade_leaf(v, f, c, d, L, w, fold=.18):             # one broad leaf, bent along its middle
    d = Vector(d).normalized(); s = d.cross(Vector((0,0,1))); s = (s if s.length > .05 else Vector((1,0,0))).normalized(); up = s.cross(d); c = Vector(c); b = len(v)
    out = [(.12,.42),(.28,.78),(.45,.80),(.62,1.0),(.80,.86),(.93,.45)]; mid = lambda t_: c+d*L*t_-Vector((0,0,L*.24*t_**2.2)); wave = rnd(0,6)
    v += [tuple(c)]+[tuple(q) for t_,k in out for q in (mid(t_)+s*w*k+up*(fold*k+.10*math.sin(t_*13+wave))*w,mid(t_),mid(t_)-s*w*k+up*(fold*k+.10*math.sin(t_*13+wave+2))*w)]+[tuple(mid(1))]; e = b+1+3*len(out)
    f += [(b,b+1,b+2),(b,b+2,b+3)]+[q for i in range(len(out)-1) for q in ((b+1+3*i,b+4+3*i,b+5+3*i,b+2+3*i),(b+2+3*i,b+5+3*i,b+6+3*i,b+3+3*i))]+[(e-3,e,e-2),(e-2,e,e-1)]
SORRELM = leafmat("redwood sorrel", (.035,.095,.022), (.085,.175,.045), .4); FIGM = leafmat("fig leaves", (.018,.055,.014), (.05,.11,.025), .2)
def sorrel():                                            # the clover-like carpet under redwoods
    v,f = [],[]
    for i in range(85):
        a = rnd(0,6.28); r = .62*math.sqrt(rnd(0,1)); x,y,z = r*math.cos(a),r*math.sin(a),rnd(.05,.13)*(1.25-r); q = rnd(0,2.1); w = rnd(.022,.034)
        for k in range(3): t_ = q+k*2.094; b = len(v); c,s = math.cos(t_),math.sin(t_); v += [(x,y,z),(x+w*1.2*c-w*.9*s,y+w*1.2*s+w*.9*c,z-.006),(x+w*1.05*c,y+w*1.05*s,z+.004),(x+w*1.2*c+w*.9*s,y+w*1.2*s-w*.9*c,z-.006)]; f.append((b,b+1,b+2,b+3))
    return proto("sorrel",v,f,[SORRELM])
FIGC = {}
def fiddle(v, f, k, c, d, L, w, r_):                     # one leaf: waisted like a violin, folded along the rib, edges rippling, veins paler
    d = Vector(d).normalized(); s = d.cross(Vector((0,0,1))); s = (s if s.length > .05 else Vector((1,0,0))).normalized(); up = s.cross(d); c = Vector(c); b = len(v); ph = r_.uniform(0,6); sag = r_.uniform(.10,.42); roll = r_.uniform(-.25,.25); s = (s*math.cos(roll)+up*math.sin(roll)).normalized(); up = s.cross(d); tone = r_.uniform(.80,1.25); young = r_.random() < .12
    out = [(0,.05),(.05,.30),(.12,.50),(.21,.60),(.31,.58),(.41,.62),(.52,.80),(.63,.96),(.73,1.0),(.82,.95),(.90,.78),(.96,.50),(1.0,.10)]; ac = (-1,-.72,-.40,-.10,0,.10,.40,.72,1); n = len(ac)
    for i,(t_,q) in enumerate(out):
        m = c+d*L*t_-Vector((0,0,L*sag*t_**2.1))
        for j,e in enumerate(ac):
            a_ = abs(e); side_ = t_*L*34+a_*2.1; ridge = .5+.5*math.cos(side_*1.9); lift = .30*a_**1.3+.13*math.sin(t_*15+ph+(1 if e > 0 else 2.6))*a_**2+.030*ridge*(1-a_)*(a_ > .05); v.append(tuple(m+s*w*q*e+up*w*q*lift)); base = (.030,.088,.022) if not young else (.085,.165,.040); vein = (.150,.215,.085); g = .85 if a_ < .05 else .34 if a_ < .15 else .26*ridge**6*(1-a_*.6); k.append(tuple((x*(1-g)+y*g)*tone*(1-.18*a_) for x,y in zip(base,vein)))
    f += [(b+i*n+j,b+i*n+j+1,b+(i+1)*n+j+1,b+(i+1)*n+j) for i in range(len(out)-1) for j in range(n-1)]
def fig(h=2.0):                                          # fiddle-leaf fig for indoor pots
    v,f = [],[]; stems = [[(0,0,-.05),(rnd(-.05,.05),rnd(-.05,.05),h*.35),(rnd(-.16,.16),rnd(-.16,.16),h*k)] for k in (.95,.78,.66)]; r_ = random.Random(int(h*100)); hold = random.getstate()
    for q in stems: limb(v,f,q,.020,.009,6)
    nb = len(f); k = [(.16,.105,.065)]*len(v)
    for q,m in zip(stems,(19,15,12)):
        for i in range(m): t_ = .34+.66*(i/(m-1))**.85; c = Vector(q[1]).lerp(Vector(q[2]),max(0,(t_-.34)/.66)); a = i*2.4+r_.uniform(-.4,.4); top = i/(m-1); fiddle(v,f,k,c,(math.cos(a),math.sin(a),r_.uniform(.25,.70)+top*1.0),r_.uniform(.27,.38)*(1-.30*top),r_.uniform(.085,.120)*(1-.28*top),r_)
    random.setstate(hold); [(rnd(-.3,.3),rnd(.1,.7),rnd(.20,.32),rnd(.065,.095),rnd(0,6)) for _ in range(51)]; me = proto("fig",v,f,[BARK,FIGM],[0]*nb+[1]*(len(f)-nb)); FIGC[me.name] = k; return me
def cascade(a, b, y, z0, z1, m=None, layers=3):          # falling water: thin ragged curtains that belly out as they drop
    m = m or SHEET; n = max(3,int((b-a)/.07)); k = 14; p = Part("cascade",0,0)
    for l in range(layers):
        ph = rnd(0,9); pts = []
        for j in range(k+1):
            t_ = j/k; z = z1+(z0-z1)*t_; dn = z1-z; out = .006+.008*l+(.030*l+.02)*min(1,dn/.4)+.10*min(1,dn/.8)**1.5*(.6+.25*l)
            for i in range(n+1): u = i/n; pts.append((a+(b-a)*(u+.012*math.sin(z*5+ph)), y-out-.022*min(1,dn/.3)*noise.noise(Vector((u*(b-a)*7+ph,z*.8,l))), z))
        p.add(pts,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k) for i in range(n)],m,True)
    p.done(0)
def rope(p, a, b, sag, r, m, seg=10, n=5):               # hanging line between two points
    a,b = Vector(a),Vector(b); pt = [a.lerp(b,i/seg)-Vector((0,0,4*sag*(i/seg)*(1-i/seg))) for i in range(seg+1)]; [p.tube(c,d,r,m,n=n) for c,d in zip(pt,pt[1:])]; return pt
CRUST = fabric("bread crust", (.34,.17,.065), (.24,.10,.035), 45, .5, 0); ROPE = fabric("rope", (.46,.36,.23), (.28,.21,.13), 180, .8, 0)
def festoon(a, b, sag, n):                               # string lights
    p = Part("string lights",0,0); pt = rope(p,a,b,sag,.006,BLACK,n,4); [(p.tube(q,q-Vector((0,0,.07)),.013,BLACK,n=6),p.soft(q.x-.032,q.x+.032,q.y-.032,q.y+.032,q.z-.15,q.z-.06,BULB,1,n=8,k=6)) for q in pt[1:-1]]; p.done(0); [glow(q.x,q.y,q.z-.2,2.2,.05) for q in pt[2:-1:3]]
def ropebridge(x0, x1, y, z, w=1.0, sag=.22):            # plank bridge with rope rails; gaps fall every 20 cm
    p = Part("rope bridge",0,0); zf = lambda x: z-4*sag*((x-x0)/(x1-x0))*(1-(x-x0)/(x1-x0)); x = x0
    while x < x1-.05: p.box(x+.012,min(x+.188,x1),y-w/2+rnd(0,.02),y+w/2-rnd(0,.02),zf(x+.1)-.05,zf(x+.1),TEAK); x += .2
    for sg in (-1,1):
        v = y+sg*w/2; pts = [x0+(x1-x0)*i/16 for i in range(17)]
        for o,r in ((-.06,.018),(.35,.009),(.68,.009),(1.0,.020)): [p.tube((a,v,zf(a)+o),(b,v,zf(b)+o),r,ROPE,n=6) for a,b in zip(pts,pts[1:])]
        [p.tube((a,v,zf(a)-.06),(a,v,zf(a)+1.0),.007,ROPE,n=5) for a in pts[1:-1]]
    p.done(0)
def ropefence(p, a, b, z, posts=3, h=1.0):               # posts with rope strung between them
    a,b = Vector((*a,z)),Vector((*b,z)); q = [a.lerp(b,i/(posts-1)) for i in range(posts)]; [p.tube(c,c+Vector((0,0,h+.05)),.035,TEAK,n=8) for c in q]
    for c,d in zip(q,q[1:]):
        for o in (.25,.5,.75,1.0): rope(p,c+Vector((0,0,h*o)),d+Vector((0,0,h*o)),.03,.011,ROPE,6,5)
def treehouse(x0, y0, z, base):                          # porch on the left where the bridge lands, cabin on the right, redwood trunk behind
    X1,Y1 = x0+4.2,y0+3.55; cx,cy = x0+1.0,y0+.55; ex,ey = X1-.35,Y1-.45
    box("treehouse deck",x0,X1,y0,Y1,z-.06,z,DECK); [box("treehouse joist",x0,X1,y,y+.12,z-.28,z-.06,BEAM) for y in (y0+.1,y0+1.75,Y1-.25)]; [box("treehouse joist",x,x+.12,y0,Y1,z-.24,z-.06,BEAM) for x in (x0,X1-.12)]
    p = Part("treehouse frame",0,0); tx,ty = x0+2.4,Y1+.7
    for a,b in ((x0+.2,y0+.2),(X1-.2,y0+.2)): p.tube((a,b,base(a,b)-.4),(a,b,z-.2),.11,BARK,.09,10); p.tube((a,b,z-1.5),(a+(.9 if a < tx else -.9),b,z-.25),.05,BEAM)
    for a in (x0+.6,X1-.6): p.tube((tx,ty-.35,z-2.0),(a,Y1-1.3,z-.25),.07,BEAM)
    ropefence(p,(x0,y0),(x0,y0+1.35),z,2); ropefence(p,(x0,y0+2.45),(x0,Y1),z,2); ropefence(p,(x0,y0),(X1,y0),z,5); ropefence(p,(x0,Y1),(x0+1.5,Y1),z,2); p.done(0)
    H = lambda y: z+2.72-.42*(y-cy)/(ey-cy)              # roof lifts toward the view
    def side(xa,ya,yb,za=None): za = z if za is None else za; mesh("treehouse wall",[(xa-.04,ya,za),(xa+.04,ya,za),(xa+.04,yb,za),(xa-.04,yb,za),(xa-.04,ya,H(ya)),(xa+.04,ya,H(ya)),(xa+.04,yb,H(yb)),(xa-.04,yb,H(yb))],HEX,WOOD)
    d0,d1 = y0+1.42,y0+2.38; side(cx,cy,d0); side(cx,d1,ey); side(cx,d0,d1,z+2.02); side(ex,cy,cy+.5); side(ex,ey-.5,ey); side(ex,cy+.5,ey-.5,z+2.0); box("treehouse wall",ex-.04,ex+.04,cy+.5,ey-.5,z,z+.7,WOOD); gy("treehouse window side",ex,cy+.5,ey-.5,z+.7,z+2.0,2,{0:"left"})
    box("treehouse wall",cx,ex,ey-.08,ey,z,z+2.3,WOOD); box("treehouse wall",cx,ex,cy-.04,cy+.04,z,z+.62,WOOD); gx("treehouse window",cx,ex,cy,z+.62,z+2.62,3,{0:"left",2:"right"}); [box("treehouse trim",cx-.06,cx+.06,q-.04,q+.04,z,z+2.06,TEAK) for q in (d0,d1)]; box("treehouse trim",cx-.06,cx+.06,d0-.04,d1+.04,z+2.0,z+2.08,TEAK)
    slope("treehouse roof",cx-.45,ex+.35,cy-.75,ey+.25,H(cy-.75)+.10,H(ey+.25)+.10,.05,ROOF); slope("treehouse roof boards",cx-.40,ex+.30,cy-.70,ey+.20,H(cy-.70)+.045,H(ey+.20)+.045,.04,SOFFIT)
    mx = (cx+ex)/2; rug(cx+.35,ex-.35,cy+.5,ey-.55,z,JUTE,(RUST,OCHRE,NAVY),6); p = Part("treehouse nest",0,0); p.box(cx+.06,ex-.05,cy+.05,cy+.50,z,z+.34,OAKW); p.soft(cx+.08,ex-.07,cy+.06,cy+.50,z+.33,z+.45,NAVY,.18); [p.soft(a,a+.4,cy+.07,cy+.22,z+.43,z+.78,c,.45) for a,c in ((cx+.15,OCHRE),(ex-.6,RUST))]
    p.soft(ex-.95,ex-.2,ey-.85,ey-.12,z,z+.42,CREAM,.8); p.box(cx+.7,cx+1.5,ey-.30,ey-.09,z+.85,z+.88,OAKW); [p.cyl(cx+.8+.14*i,ey-.19,z+.88,z+.88+rnd(.07,.14),.035,random.choice([clay2,clay3,plainc,OCHRE]),n=12) for i in range(5)]
    q = Vector((cx+.45,cy+.95,z)); [p.tube(q+Vector((0,0,.95)),q+Vector((.26*math.cos(a),.26*math.sin(a),0)),.014,TEAK) for a in (.4,2.5,4.6)]; p.tube(q+Vector((.06,.20,.86)),q+Vector((-.05,-.30,1.16)),.034,BRASS,n=14); p.tube(q+Vector((-.05,-.30,1.16)),q+Vector((-.07,-.36,1.196)),.042,BLACK,n=14); p.done(.003)      # a brass telescope
    pendant(mx,(cy+ey)/2+.2,z+2.45,.30,.14,SHADE,9); festoon((x0,y0+1.3,z+2.05),(cx-.35,cy-.65,z+2.75),.12,6); return tx,ty
def sauna(x0, x1, y0, y1, z):                            # cedar box, glass toward the valley, door standing open
    h = 2.25; box("sauna wall",x0,x0+.09,y0,y1,z,z+h,WOOD); box("sauna wall",x1-.09,x1,y0,y1,z,z+h,WOOD); box("sauna wall",x0,x1,y1-.09,y1,z,z+h,WOOD); box("sauna floor",x0,x1,y0,y1,z-.01,z+.02,OAKW); box("sauna ceiling",x0,x1,y0,y1,z+h,z+h+.05,SOFFIT); box("sauna roof",x0-.15,x1+.1,y0-.35,y1+.03,z+h+.05,z+h+.17,ROOF); dx = x1-.88
    [box("sauna frame",a,a+.07,y0,y0+.09,z,z+h,TEAK) for a in (x0+.09,dx-.07,x1-.16)]; box("sauna glass",x0+.16,dx-.07,y0+.035,y0+.05,z+.04,z+h-.04,GLASS); box("sauna frame",dx-.07,x1-.09,y0,y0+.09,z+2.06,z+h,TEAK); a = x1-.13; box("sauna door",a,a+.02,y0-.72,y0-.02,z+.03,z+2.03,GLASS); box("sauna door pull",a-.05,a-.02,y0-.66,y0-.63,z+.8,z+1.3,TEAK)
    p = Part("sauna benches",0,0)
    for v,zz in ((y1-.62,.92),(y1-1.16,.46)): [p.box(x0+.10,x1-.10,v+.105*i,v+.09+.105*i,z+zz-.03,z+zz,OAKW) for i in range(5)]; p.box(x0+.10,x1-.10,v,v+.03,z+zz-.14,z+zz-.03,OAKW)
    [p.box(x0+.10,x1-.10,y1-.13,y1-.10,z+1.15+.16*i,z+1.24+.16*i,OAKW) for i in range(3)]; hx,hy = x0+.40,y0+.42; p.box(hx-.2,hx+.2,hy-.17,hy+.17,z+.12,z+.62,BLACK); [p.box(hx-.27+.52*i,hx-.25+.52*i,hy-.25,hy+.25,z,z+.75,OAKW) for i in range(2)]; [p.soft(hx+a-.07,hx+a+.07,hy+b-.06,hy+b+.06,z+.58+c,z+.70+c,BOULDER,.75,n=10,k=6) for a,b,c in ((-.1,-.07,0),(.06,-.08,.01),(-.03,.07,.02),(.11,.06,0),(0,0,.07))]
    p.cyl(x1-.45,y1-.35,z+.94,z+1.14,.10,OAKW,.12); p.tube((x1-.45,y1-.35,z+1.1),(x1-.28,y1-.5,z+1.30),.012,OAKW); p.box(x0+.35,x0+.75,y1-.55,y1-.15,z+.925,z+.975,LINEN); p.box(x0+.12,x1-.12,y1-.66,y1-.645,z+.74,z+.76,BULB); p.done(.003); glow((x0+x1)/2,y1-.8,z+.62,9,.1); glow((x0+x1)/2,y0+.8,z+2.0,5,.1)
def netlounge(x0, x1, y0, y1, z):                        # a taut net set into the deck
    p = Part("net lounge",0,0); dip = lambda x,y: z-.03-.11*math.sin(math.pi*(x-x0)/(x1-x0))*math.sin(math.pi*(y-y0)/(y1-y0)); k = 7
    nx_,ny_ = round((x1-x0)/.085),round((y1-y0)/.085)
    for i in range(nx_+1): x = x0+(x1-x0)*i/nx_; q = [(x,y0+(y1-y0)*j/k) for j in range(k+1)]; [p.tube((a,b,dip(a,b)),(c,d_,dip(c,d_)),.0055,ROPE,n=4) for (a,b),(c,d_) in zip(q,q[1:])]
    for i in range(ny_+1): y = y0+(y1-y0)*i/ny_; q = [(x0+(x1-x0)*j/k,y) for j in range(k+1)]; [p.tube((a,b,dip(a,b)),(c,d_,dip(c,d_)),.0055,ROPE,n=4) for (a,b),(c,d_) in zip(q,q[1:])]
    for a,b in (((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): p.tube((*a,z-.03),(*b,z-.03),.022,ROPE,n=8)
    for u,v,c,r in ((x0+.55,y1-.45,CREAM,.42),(x0+1.35,y1-.40,RUST,.34),(x1-.55,y1-.55,NAVY,.38)): zz = dip(u,v); p.soft(u-r,u+r,v-r*.6,v+r*.6,zz,zz+.20,c,.5)
    p.done(0)
def springwall(x0, x1, y, z):                            # copper spout, water running down the stone, a hewn basin with ferns
    xm = (x0+x1)/2; box("spring basin",x0,x1,y-.42,y,z,z+.30,BOULDER); box("spring basin water",x0+.06,x1-.06,y-.36,y-.02,z+.295,z+.304,POOL); p = Part("spring spout",xm,y,z,S_); p.box(-.30,.30,0,.10,2.16,2.19,BRASS); p.box(-.30,.30,.09,.10,2.13,2.19,BRASS); p.done(.002); cascade(xm-.27,xm+.27,y+.02,z+.29,z+2.15,SHEET,2)
    for a,b,r in ((x0+.10,y-.33,.13),(x1-.12,y-.10,.15),(x1-.08,y-.36,.10)): put(ROCKS[int(r*50)%7],a,b,z+.26,r,.8)
    put(FERNS[1],x0+.10,y-.10,z+.28,.42); put(FERNS[2],x1-.10,y-.22,z+.28,.34); glow(xm,y-.55,z+2.3,7,.06)
def woodstack(x, y, z, ang, w=1.2, h=.8):                # split logs in a steel cradle
    p = Part("firewood",x,y,z,ang); [p.box(a,a+.03,.02,.34,0,h+.12,ROOF) for a in (-w/2-.03,w/2)]; p.box(-w/2,w/2,.02,.34,.04,.07,ROOF)
    for j in range(int((h-.05)/.105)):
        u = -w/2+.06+(.055 if j%2 else 0)
        while u < w/2-.05: r = rnd(.045,.057); a,b = rnd(-.01,.02),rnd(.33,.37); p.tube((u,a,.125+.105*j),(u,b,.125+.105*j),r,BARK,n=7); p.disc(u,b,.125+.105*j,r*.93,.004,OAKW,n=7); u += .113
    p.done(0)
def surfboard(x, y, z, ang, l, c, stripe): 
    p = Part("surfboard",x,y,z,ang); n = 22; o = [(math.copysign(1,s)*.27*math.sin(math.pi*min(1,(q*.96+.04)))**.62,l*q) for s,r in ((1,range(n+1)),(-1,range(n,-1,-1))) for q in [i/n for i in r]]; p.plate(o,.05,.11,c); p.plate([(a*.12,b) for a,b in o],.11,.112,stripe); p.plate([(a*.99,b) for a,b in o if l*.62 < b < l*.70],.11,.1115,stripe); p.done(.02)
def bike(x, y, z, ang, c):                               # leaning city bike, seen from the side
    p = Part("bicycle",x,y,z,ang); R = .34; A,B = (-.52,.30,R),(.52,.30,R)
    for w_ in (A,B):
        q = [(w_[0]+R*math.cos(i*math.pi/14),.30,R+R*math.sin(i*math.pi/14)) for i in range(29)]; [p.tube(a,b,.017,BLACK,n=6) for a,b in zip(q,q[1:])]; [p.tube(w_,q[i*2],.0025,STEEL,n=4) for i in range(14)]; p.disc(w_[0],.27,R,.03,.06,STEEL,n=10)
    bb,st,hd = (-.06,.30,.30),(-.22,.30,.80),(.36,.30,.82); [p.tube(a,b,.017,c,n=8) for a,b in ((bb,st),(bb,(.38,.30,.72)),(st,hd),(A,bb),(A,st),(hd,B))]; p.tube(st,(-.25,.30,.92),.013,STEEL); p.soft(-.38,-.13,.23,.37,.90,.97,LEATHER,.7); p.tube(hd,(.34,.30,.98),.013,STEEL); p.tube((.34,.05,1.0),(.34,.55,1.0),.012,STEEL); [p.tube((.34,a,1.0),(.26,b,.99),.017,LEATHER) for a,b in ((.05,.03),(.55,.57))]; p.disc(-.06,.26,.30,.09,.02,STEEL); p.done(0)
def throwover(x, y, z, ang, u, m, w=.62, d=.98):         # blanket draped over the back and seat of a sofa
    h = d/2; prof = [(-h-.02,.30),(-h-.03,.62),(-h+.0,.80),(-h+.12,.875),(-h+.28,.875),(-h+.40,.78),(-h+.46,.60),(-h+.55,.485),(-h+.75,.475),(h-.10,.475),(h+.01,.44),(h+.035,.33),(h+.03,.20)]; P_ = curve(prof,False,5); n = 18; p = Part("throw",x,y,z,ang); pts = [(u-w/2+w*i/n+.03*math.sin(j*.23),v+.004,q+.010*math.sin(i*1.9+j*.12)+.006) for j,(v,q) in enumerate(P_) for i in range(n+1)]
    p.add(pts,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(len(P_)-1) for i in range(n)],m,True); [p.tube((u-w/2+w*i/22+.03,h+.034,.20),(u-w/2+w*i/22+.03+rnd(-.008,.008),h+.04,.11),.004,m,n=4) for i in range(23)]; p.done(0)
def herbs(x, y, z, n=3):
    for i in range(n): cyl("herb pot",x+.17*i,y,z,z+.11,.045,random.choice([clay3,plainc,WHITE]),.058); put(SHRUB[1+i%2] if i%3 else FERNS[0],x+.17*i,y,z+.09,.13 if i%3 else .17)
def fallenlog(x, y, z, ang, l, r):
    p = Part("mossy log",x,y,z,ang); k = 14; n = 36; pts = []; rad = lambda u,i,j: r*(1.12-.35*j/k)*(1+.10*noise.noise(Vector((u*1.3,math.cos(2*math.pi*i/n)*1.5,x+math.sin(2*math.pi*i/n)*1.5))))*(1+.035*(1 if i%2 else -1)+.03*noise.noise(Vector((u*5,i*1.7,x))))
    for j in range(k+1): u = -l/2+l*j/k; pts += [(u,rad(u,i,j)*math.cos(2*math.pi*i/n),r*.7+rad(u,i,j)*math.sin(2*math.pi*i/n)) for i in range(n)]
    p.add(pts,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)],BARK,False); p.add(pts,[tuple(range(n))[::-1],tuple(range(k*n,k*n+n))],OAKW); p.done(0)

SOLIDWOOD = (WALNUT,TEAK,OAKW,BEAM)
def set_grain(objs):                                     # remember which way each board runs, so posts get upright grain and shelves get level grain
    for me in {o.data for o in objs if o.type == 'MESH' and any(m in SOLIDWOOD for m in o.data.materials)}:
        co = [v.co for v in me.vertices]; out = []
        for q in me.polygons:
            v = q.vertices; d = max((co[v[i]]-co[v[i-1]] for i in range(len(v))), key=lambda e: e.length_squared); d = d.normalized() if d.length > 1e-6 else Vector((1,0,0)); out += [abs(d.x) if max(map(abs,d)) == abs(d.x) and abs(d.x) > .98 else d.x, d.y, d.z]
        a = me.attributes.get("grain") or me.attributes.new("grain",'FLOAT_VECTOR','FACE'); a.data.foreach_set("vector",out)

# ------------------------------------------------------------------ version 7: real pictures, real fires, a real kitchen
import os
PICS = os.path.join(os.path.dirname(os.path.abspath(__file__)),"pictures"); CANVASES = {}      # one material per hanging picture: where it hangs, and which file is on it
GILT = plain("gilded frame",(.60,.37,.10),.36,1); GILTD = plain("old gold, shaded",(.30,.17,.045),.5,1); MATTE = plain("picture mat",(.80,.78,.73),.9)
def canvas(p, w, h, v, file, glass=0):                   # the picture itself, on a wall facing any way
    t = NT("painting "+file); b = t.b; a = math.atan2(p.s,p.c); ax = (-p.c/w,-p.s/w); o = p.w(w/2,v,-h/2); co = t.n("TexCoord"); d1 = t.n("VectorMath", operation="DOT_PRODUCT"); t.l(co.outputs["Object"],d1.inputs[0]); d1.inputs[1].default_value = (ax[0],ax[1],0); sp = t.n("SeparateXYZ"); t.l(co.outputs["Object"],sp.inputs[0])
    cb = t.n("CombineXYZ"); t.l(t.math("SUBTRACT",d1.outputs["Value"],ax[0]*o[0]+ax[1]*o[1]),cb.inputs[0]); t.l(t.math("DIVIDE",t.math("SUBTRACT",sp.outputs[2],o[2]),h),cb.inputs[1]); im = t.n("TexImage"); im.image = bpy.data.images.load(os.path.join(PICS,file+".jpg"),check_existing=True); im.extension = 'EXTEND'; t.l(cb.outputs[0],im.inputs["Vector"]); t.l(im.outputs[0],b.inputs["Base Color"]); t.set(Roughness=.42)
    m = done(t,(.35,.30,.25)); CANVASES[m] = dict(file=file,o=[o[0],o[1],o[2]],d=[ax[0],ax[1]],h=h,glass=glass); p.add([(-w/2,v,-h/2),(w/2,v,-h/2),(w/2,v,h/2),(-w/2,v,h/2)],[(0,3,2,1)],m)
def moulding(p, w, h, prof, m, seg=8):                   # a curved frame profile run round four sides with mitred corners; prof = [(outward, forward), ...]
    prof = prof+[(prof[-1][0],0),(prof[0][0],0)]          # closed at the back, so every side knows which way is out
    for (sx,sz) in ((0,1),(0,-1),(1,0),(-1,0)):
        pts = []; n = len(prof)
        for j in range(seg+1):
            for o,d in prof: q = (2*j/seg-1); pts.append((q*(w/2+o),d,sz*(h/2+o)) if sz else (sx*(w/2+o),d,q*(h/2+o)))
        fs = [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(seg) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(seg*n,seg*n+n))]; p.add(pts,[q[::-1] for q in fs] if (sz < 0 or sx > 0) else fs,m,True)   # bottom and right run the other way round, so turn them to face out; capped ends, so the packer can tell inside from outside
def painting(x, y, z, w, h, ang, file, light=6):         # oil painting: carved gilded frame, gold beads round the inside, brass picture light
    p = Part("painting",x,y,z,ang); canvas(p,w,h,.022,file); p.box(-w/2-.02,w/2+.02,0,.018,-h/2-.02,h/2+.02,WALNUT); p.done(0); k = min(1.35,max(.8,w/1.1)); p = Part("gilded frame",x,y,z,ang)
    moulding(p,w,h,[(-.004,.024),(.004,.032),(.012,.030)],GILT); moulding(p,w,h,[(.024*1,.030),(.034*k,.036),(.050*k,.052),(.066*k,.060),(.078*k,.058)],GILTD); moulding(p,w,h,[(.078*k,.058),(.086*k,.070),(.098*k,.078),(.112*k,.072),(.120*k,.052),(.124*k,.030),(.124*k,.0)],GILT)
    per = [(q,s_) for s_ in (-1,1) for q in range(int(w/.03)+1)]; nw,nh = int(w/.03),int(h/.03)
    for s_ in (-1,1): [p.soft(-w/2+w*i/nw-.0075,-w/2+w*i/nw+.0075,.026,.041,s_*(h/2+.018)-.0075,s_*(h/2+.018)+.0075,GILT,1,n=6,k=3) for i in range(nw+1)]; [p.soft(s_*(w/2+.018)-.0075,s_*(w/2+.018)+.0075,.026,.041,-h/2+h*i/nh-.0075,-h/2+h*i/nh+.0075,GILT,1,n=6,k=3) for i in range(1,nh)]
    for a in (-1,1):                                     # carved corners
        for b_ in (-1,1): cu,cz = a*(w/2+.062*k),b_*(h/2+.062*k); p.soft(cu-.046*k,cu+.046*k,.045,.082,cz-.046*k,cz+.046*k,GILT,.9,n=14); [p.soft(cu+q*a-.024*k,cu+q*a+.024*k,.045,.075,cz+r*b_-.024*k,cz+r*b_+.024*k,GILT,1,n=10) for q,r in ((-.062*k,.012*k),(.012*k,-.062*k),(-.10*k,.020*k),(.020*k,-.10*k))]
    p.done(0)
    if light:
        q = h/2+.135*k; p = Part("picture light",x,y,z,ang); p.tube((0,0,q),(0,.10,q+.07),.007,BRASS); p.tube((0,.10,q+.07),(0,.20,q+.05),.007,BRASS); p.tube((-w*.27,.20,q+.05),(w*.27,.20,q+.05),.017,BRASS,n=14); p.box(-w*.25,w*.25,.186,.212,q+.028,q+.034,BULB); p.done(0)
        for a in (-w*.24,w*.24): r = Part("",x,y,z,ang).w(a,.42,q+.02); glow(*r,light,.05)
def photo(x, y, z, w, h, ang, file, m=None, mat_=.075, light=0):  # a photograph behind glass: slim wood frame, white mat
    m = m or WALNUT; p = Part("photograph",x,y,z,ang); canvas(p,w,h,.016,file,1); W,H = w/2+mat_,h/2+mat_*1.05
    p.box(-W,W,.014,.021,h/2,H,MATTE); p.box(-W,W,.014,.021,-H,-h/2,MATTE); p.box(-W,-w/2,.014,.021,-h/2,h/2,MATTE); p.box(w/2,W,.014,.021,-h/2,h/2,MATTE); p.box(-W,W,0,.012,-H,H,BLACK); t_ = .020
    p.box(-W-t_,W+t_,0,.036,H,H+t_,m); p.box(-W-t_,W+t_,0,.036,-H-t_,-H,m); p.box(-W-t_,-W,0,.036,-H,H,m); p.box(W,W+t_,0,.036,-H,H,m); p.done(.0015)
    if light: r = Part("",x,y,z,ang).w(0,.9,H+.25); glow(*r,light,.08)

# fire: the walkthrough draws the moving flames itself, from this list of where every fire burns
EMBER = plain("glowing logs",(.10,.045,.025),.95); EMBER.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1,.20,.03,1); EMBER.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .8
t = NT("fire brick"); rand,fac = brick(t,"sz",.23,.066,.006); t.set(Base_Color=t.mix(t.ramp(rand,[(0,(.040,.028,.021)),(.5,(.066,.042,.030)),(1,(.10,.068,.050))]),(.022,.019,.017),fac),Roughness=.95); FIREBRICK = done(t,(.13,.082,.056)); GASF = plain("gas flame",(.05,.18,1),.5,0,0,3)
FIRES_AT = []
def firebed(x, y, z, w, d, h, ang, kind="logs", light=40):   # w along the logs, d across, h = how high the flames reach
    p = Part("fire logs",x,y,z,ang); fl = Part("fire",x,y,z,ang)
    if kind == "logs":
        for sg in (-1,1): p.tube((sg*w*.30,-d*.42,.035),(sg*w*.30,d*.42,.035),.011,BLACK); [p.tube((sg*w*.30,b*d*.40,0),(sg*w*.30,b*d*.40,.035),.010,BLACK) for b in (-1,1)]; p.tube((sg*w*.30,d*.42,.03),(sg*w*.30,d*.42,.17),.010,BLACK)
        for a,b,c,e,q0,q1,r in ((-.44,.42,-.16,-.12,.095,.10,.055),(-.40,.45,.16,.13,.10,.09,.050),(-.34,.30,.02,.05,.185,.17,.050),(-.38,.02,.22,-.12,.16,.27,.032),(.40,.05,-.24,.14,.15,.28,.030)):
            pt = curve([(a*w,c*d,q0),((a*.6+b*.4)*w,(c+e)/2*d+.012,(q0+q1)/2+.012),(b*w,e*d,q1)],False,3); p.pipe(pt,r*rnd(.98,1.05),EMBER,r*rnd(.85,1.0),n=12)
    if kind == "pit":
        for i in range(6): a = i*1.047+.3; p.tube((.30*w*math.cos(a),.30*w*math.sin(a),.04),(.035*math.cos(a+.6),.035*math.sin(a+.6),.34),.040,EMBER,.030,n=10)
    if kind != "oven" or True:
        for i in range(46 if kind != "oven" else 14): r = math.sqrt(rnd(0,1))*.42; a = rnd(0,6.28); s = rnd(.018,.038)*(1 if kind != "oven" else .5); u,v_ = r*w*math.cos(a),r*d*math.sin(a); p.soft(u-s,u+s,v_-s,v_+s,.0,s*1.5,EMBER,.8,n=7,k=3)
    p.done(0)
    for i in range(12): a = i*2.4; r = .30*math.sqrt(i/12); u,v_ = r*w*math.cos(a),r*d*math.sin(a); H = h*.62*(1-r*1.6); fl.add([(u-.035,v_,.09),(u+.035,v_,.09),(u+.02,v_,.09+H*.5),(u,v_,.09+H),(u-.02,v_,.09+H*.5)],[(0,1,2,3,4)],FIRE)
    fl.done(0); FIRES_AT.append(dict(at=[x,y,z],w=w,d=d,h=h,ang=math.radians(ang),kind=kind))
    if light: glow(x,y,z+h*.45,light,.14)
def firebox(x0, x1, y0, y1, z0, z1, open_=(1,1)):        # brick-lined box through the chimney, open to -X and/or +X
    t_ = .035; box("firebox",x0,x1,y0,y0+t_,z0,z1,FIREBRICK); box("firebox",x0,x1,y1-t_,y1,z0,z1,FIREBRICK); box("firebox",x0,x1,y0+t_,y1-t_,z0-.01,z0+.012,FIREBRICK); box("firebox",x0,x1,y0+t_,y1-t_,z1-.03,z1,BLACK)
    if not open_[0]: box("firebox",x0-.03,x0,y0,y1,z0,z1,FIREBRICK)
    if not open_[1]: box("firebox",x1,x1+.03,y0,y1,z0,z1,FIREBRICK)
    for ok,x,ang in ((open_[0],x0,W_),(open_[1],x1,E_)):
        if not ok: continue
        p = Part("fire surround",x,(y0+y1)/2,z0,ang); w,h = (y1-y0)/2,z1-z0
        p.box(-w-.05,-w,-.02,.016,-.05,h+.05,ROOF); p.box(w,w+.05,-.02,.016,-.05,h+.05,ROOF); p.box(-w,w,-.02,.016,h,h+.05,ROOF); p.box(-w,w,-.02,.016,-.05,0,ROOF); p.box(-w-.14,w+.14,0,.34,-.16,-.05,PAVE); p.done(.004)

ENAMEL = plain("oven enamel",(.05,.052,.058),.35); COPPER = plain("copper",(.72,.28,.13),.25,1); BSTEEL = plain("brushed steel",(.46,.455,.44),.3,1); IRON = plain("cast iron",(.02,.02,.021),.7)
def digits(p, u, v, z, s, txt="6:42"):                   # little glowing clock
    seg = {"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc","7":"abc","8":"abcdefg","9":"abcdfg"}; q = {"a":(0,1,1,0),"g":(0,.5,1,0),"d":(0,0,1,0),"f":(0,.5,0,.5),"b":(1,.5,0,.5),"e":(0,0,0,.5),"c":(1,0,0,.5)}
    for ch in txt:                                       # u runs right to left as you look at it
        if ch == ":": [p.box(u-s*.08,u+s*.02,v,v+.001,z+s*k,z+s*(k+.1),BULB) for k in (.25,.65)]; u -= s*.28; continue
        for c in seg[ch]: a,b,du,dz = q[c]; p.box(u-s*(.5*(a+du)+.05),u-s*(.5*a-.05),v,v+.001,z+s*(b-.05),z+s*(b+dz+.05),BULB)
        u -= s*.78
def ovendoor(p, u0, u1, z0, z1, v, food=None, win=.075, hz=None, m=None):   # see-in oven: enamel cavity, racks, lamp, steel frame, bar handle
    m = m or BSTEEL; w = win; a,b,c,d = u0+w,u1-w,z0+w,z1-w-.05; k = .34; p.box(u0,a,v-.04,v,z0,z1,m); p.box(b,u1,v-.04,v,z0,z1,m); p.box(a,b,v-.04,v,z0,c,m); p.box(a,b,v-.04,v,d,z1,m)
    p.box(a-.02,b+.02,v-k-.01,v-k,c-.02,d+.02,ENAMEL); p.box(a-.03,a-.02,v-k,v-.04,c-.02,d+.02,ENAMEL); p.box(b+.02,b+.03,v-k,v-.04,c-.02,d+.02,ENAMEL); p.box(a-.02,b+.02,v-k,v-.04,c-.03,c-.02,ENAMEL); p.box(a-.02,b+.02,v-k,v-.04,d+.02,d+.03,ENAMEL)
    for q in ((.30,.72) if d-c > .28 else (.35,)): zz = c+(d-c)*q; [p.tube((a-.02+(b-a+.04)*i/16,v-k+.01,zz),(a-.02+(b-a+.04)*i/16,v-.05,zz),.0028,BSTEEL,n=5) for i in range(17)]; [p.tube((a-.02,y_,zz),(b+.02,y_,zz),.004,BSTEEL,n=5) for y_ in (v-k+.02,v-.055)]
    p.disc(b-.03,v-k,d-.02,.022,.006,BULB,n=14); p.add([(a,v-.012,c),(b,v-.012,c),(b,v-.012,d),(a,v-.012,d)],[(0,3,2,1)],GLASS); r = p.w((a+b)/2,v-k*.5,d-.03); glow(*r,1.3,.02)
    if food == "bread": zz = c+(d-c)*.30; [p.soft((a+b)/2+q-.10,(a+b)/2+q+.10,v-k*.72,v-k*.30,zz,zz+.105,CRUST,.7) for q in (-.125,.125)]
    if food == "roast": zz = c+(d-c)*(.35 if d-c < .28 else .30); p.lathe((a+b)/2,v-k*.5,zz,[(0,.004),(.11,.004),(.125,.045),(.132,.045),(.115,-.001),(0,-.001)],IRON); p.soft((a+b)/2-.09,(a+b)/2+.09,v-k*.78,v-k*.24,zz+.01,zz+.10,CRUST,.85)
    hz = hz or z1-.045; p.tube((u0+.04,v+.052,hz),(u1-.04,v+.052,hz),.0125,m,n=14); [p.tube((q,v,hz),(q,v+.052,hz),.009,m,n=10) for q in (u0+.09,u1-.09)]
def knob(p, u, v, z, r=.024): p.disc(u,v,z,r*1.25,.006,BSTEEL,n=20); p.disc(u,v+.006,z,r,.026,BRASS,r*.86,n=20); p.box(u-.0025,u+.0025,v+.032,v+.034,z,z+r*.8,BLACK)
def rangecooker(p, d=.66):                               # 48 inch range: six burners and a griddle over two ovens; hollow behind the doors
    h = .60; p.box(-h,h,0,d-.36,.10,.86,BSTEEL); p.box(-h,h,d-.36,d-.02,.80,.86,BSTEEL); p.box(-h,h,.04,d-.06,.02,.10,BLACK); p.box(-h,h,d-.36,d-.02,.10,.13,BSTEEL); [p.box(a,b,d-.36,d-.02,.13,.80,BSTEEL) for a,b in ((-h,-h+.012),(h-.012,h),(.162,.186))]
    ovendoor(p,.19,h-.004,.135,.76,d,"roast",.07); ovendoor(p,-h+.004,.16,.135,.76,d,"bread",.085); p.box(-h,h,d-.02,d+.012,.775,.875,BSTEEL); [knob(p,-.52+.13*i,d+.012,.825) for i in range(9)]; p.box(-h,h,.02,d+.012,.875,.905,BSTEEL); p.box(-h+.02,h-.02,.05,d-.035,.905,.909,IRON); p.box(-h,h,0,.03,.905,1.0,BSTEEL)
    for i in range(3):                                   # three pairs of burners, then the griddle
        c = -.44+.30*i
        for v in (.20,.46): p.lathe(c,v,.909,[(0,.020),(.030,.020),(.036,.014),(.036,.008),(.050,.006),(.054,0)],IRON,n=24)
        for q in (-.138,.138): p.box(c+q-.006,c+q+.006,.07,.60,.930,.944,IRON)
        for v in (.075,.33,.595): p.box(c-.138,c+.138,v-.006,v+.006,.930,.944,IRON)
        for v in (.20,.46): [p.box(c+a,c+b,v-.005,v+.005,.930,.944,IRON) for a,b in ((-.138,-.035),(.035,.138))]; [p.box(c-.005,c+.005,v+a,v+b,.930,.944,IRON) for a,b in ((-.125,-.035),(.035,.125))]
        [p.box(c+a-.007,c+a+.007,v-.007,v+.007,.909,.932,IRON) for a in (-.13,.13) for v in (.08,.59)]
    p.box(.335,.575,.07,.60,.909,.935,BSTEEL); p.box(.35,.56,.10,.58,.935,.937,IRON)
def burnerflame(p, u, v, z=.925, r=.045):                # ring of small blue gas flames
    for i in range(18): a = i*math.pi/9; c,s = math.cos(a),math.sin(a); p.add([(u+r*c-.006*s,v+r*s+.006*c,z),(u+r*c+.006*s,v+r*s-.006*c,z),(u+(r+.016)*c,v+(r+.016)*s,z+.020)],[(0,1,2)],GASF)
def kettle(p, u, v, z):
    p.lathe(u,v,z,[(0,0),(.085,0),(.098,.02),(.095,.06),(.070,.105),(.040,.125),(.036,.128)],COPPER,n=36); p.lathe(u,v,z+.126,[(.040,0),(.036,.010),(.012,.018),(.010,.030),(.014,.040),(0,.046)],COPPER); q = curve([(-.085,0,.05),(-.135,0,.085),(-.150,0,.135)],False,5); p.pipe([(u+a[0],v,z+a[2]) for a in q],.015,COPPER,.008,12)
    q = curve([(-.055,0,.115),(-.05,0,.20),(0,0,.225),(.05,0,.20),(.055,0,.115)],False,5); p.pipe([(u+a[0],v,z+a[2]) for a in q],.0055,BRASS); p.pipe([(u+a[0],v,z+a[2]) for a in q[6:15]],.0105,WALNUT,n=12)
def pan(p, u, v, z, r=.12, h=.11, m=None, lid=True):
    m = m or COPPER; p.lathe(u,v,z,[(0,0),(r*.96,0),(r,.008),(r,h),(r*.97,h),(r*.96,.012),(0,.010)],m,n=36); [p.tube((u+sg*r,v-.03,z+h*.78),(u+sg*(r+.035),v-.026,z+h*.82),.006,BRASS) or p.tube((u+sg*(r+.035),v-.026,z+h*.82),(u+sg*(r+.035),v+.026,z+h*.82),.006,BRASS) or p.tube((u+sg*(r+.035),v+.026,z+h*.82),(u+sg*r,v+.03,z+h*.78),.006,BRASS) for sg in (-1,1)]
    if lid: p.lathe(u,v,z+h,[(r*1.02,0),(r*1.02,.006),(r*.6,.022),(.012,.030),(.010,.045),(.018,.052),(0,.058)],m,n=36)
def mug(p, u, v, z, m, h=.09, r=.040, a=0):
    p.lathe(u,v,z,[(0,0),(r*.86,0),(r,.010),(r,h),(r*.91,h),(r*.88,.012),(0,.010)],m,n=22); q = [(u+math.cos(a)*(r+.026*math.sin(t_)),v+math.sin(a)*(r+.026*math.sin(t_)),z+h*.5-.026*math.cos(t_)) for t_ in [math.pi*i/7 for i in range(8)]]; p.pipe(q,.0050,m,n=7)
def bowls(p, u, v, z, r, n, m): [p.lathe(u,v,z+.022*i,[(0,0),(r*.40,0),(r*.46,.006),(r*.85,r*.38),(r,r*.62),(r*.96,r*.62),(r*.80,r*.38),(r*.40,.012),(0,.010)],m) for i in range(n)]
def plates(p, u, v, z, r, n, m): [p.lathe(u,v,z+.011*i,[(0,0),(r*.60,0),(r*.68,.005),(r,.017),(r*.985,.020),(r*.66,.009),(0,.006)],m,n=32) for i in range(n)]
def vase(p, u, v, z, h, r, m, k=0):                      # three thrown shapes
    q = (((0,0),(.55,0),(.92,.18),(1,.38),(.80,.66),(.36,.84),(.30,.95),(.40,1),(.32,1),(.24,.9)),((0,0),(.70,0),(.88,.10),(1,.55),(.98,.80),(.72,.96),(.62,1),(.56,.97)),((0,0),(.50,0),(.58,.10),(.72,.5),(.95,.92),(1,1),(.93,1),(.68,.5),(0,.12)))[k%3]; p.lathe(u,v,z,[(a*r,b*h) for a,b in q],m)
def espresso(p, u, v, z):                                # twin-gauge espresso machine
    p.box(u-.17,u+.17,v-.20,v+.17,z,z+.075,BSTEEL); p.box(u-.17,u+.17,v-.20,v-.01,z+.075,z+.30,BSTEEL); p.box(u-.17,u+.17,v-.20,v+.12,z+.27,z+.37,BSTEEL); p.box(u-.15,u+.15,v+.0,v+.16,z+.075,z+.079,BLACK); [p.box(u-.15+.03*i,u-.142+.03*i,v+.01,v+.15,z+.079,z+.083,BSTEEL) for i in range(11)]
    p.cyl(u,v+.06,z+.225,z+.27,.036,BSTEEL,n=24); p.cyl(u,v+.06,z+.205,z+.225,.038,BRASS,n=24); p.tube((u,v+.09,z+.214),(u,v+.215,z+.200),.013,WALNUT,.016,n=12); [p.disc(u+q,v+.12,z+.32,.026,.008,BRASS,n=22) or p.disc(u+q,v+.128,z+.32,.021,.001,WHITE,n=22) for q in (-.055,.055)]; [p.disc(u+q,v+.12,z+.32,.012,.018,BLACK,n=14) for q in (-.13,.13)]
    p.tube((u+.13,v+.10,z+.27),(u+.145,v+.14,z+.12),.0045,BSTEEL); mug(p,u,v+.06,z+.083,WHITE,.055,.030,2); [mug(p,u-.11+.075*i,v-.08,z+.37,(WHITE,clay3)[i%2],.055,.032,i) for i in range(4)]
def mixer(p, u, v, z, m):                                # stand mixer
    p.soft(u-.10,u+.10,v-.17,v+.18,z,z+.05,m,.5); p.soft(u-.055,u+.055,v-.17,v-.05,z+.03,z+.30,m,.55); p.soft(u-.068,u+.068,v-.18,v+.18,z+.25,z+.39,m,.62); p.disc(u,v+.172,z+.32,.030,.012,BSTEEL,n=20); p.cyl(u,v+.08,z+.20,z+.26,.018,BSTEEL,n=14); p.lathe(u,v+.08,z+.045,[(0,0),(.055,0),(.095,.04),(.110,.10),(.112,.16),(.108,.16),(.105,.10),(.05,.01),(0,.01)],BSTEEL,n=32); p.disc(u+.068,v-.06,z+.31,.012,.012,BSTEEL,n=12)
def crock(p, u, v, z, m): p.lathe(u,v,z,[(0,0),(.055,0),(.062,.01),(.062,.15),(.055,.15),(.052,.02),(0,.015)],m); [(p.tube((u,v,z+.03),(u+.10*math.cos(a),v+.10*math.sin(a),z+.27+.02*(i%3)),.006,OAKW,n=6),p.soft(u+.112*math.cos(a)-.022,u+.112*math.cos(a)+.022,v+.112*math.sin(a)-.010,v+.112*math.sin(a)+.010,z+.27+.02*(i%3),z+.35+.02*(i%3),OAKW,.9,n=10)) for i,a in enumerate((.3,1.6,2.7,3.9,5.2))]
def knives(p, u, v, z): p.box(u-.05,u+.05,v-.07,v+.07,z,z+.21,WALNUT,(16,v-.07,z)); [p.box(u-.036+.036*(i%3)-.009,u-.036+.036*(i%3)+.009,v-.045+.05*(i//3)-.006,v-.045+.05*(i//3)+.010,z+.20,z+.30-.02*(i%3),BLACK,(16,v-.07,z)) for i in range(6)]
def toaster(p, u, v, z): p.soft(u-.15,u+.15,v-.09,v+.09,z+.01,z+.19,BSTEEL,.3); [p.box(u-.11,u+.11,v+q-.013,v+q+.013,z+.186,z+.1925,BLACK) for q in (-.032,.032)]; p.box(u-.158,u-.148,v-.012,v+.012,z+.11,z+.13,BLACK); p.box(u-.13,u+.13,v-.075,v+.075,z,z+.012,BLACK)
def wineglass(p, u, v, z): p.lathe(u,v,z,[(.034,0),(.032,.003),(.005,.006),(.004,.085),(.020,.100),(.038,.135),(.040,.165),(.033,.205)],GLASS,n=20)
GREENG = plain("bottle glass",(.018,.05,.022),.12,0,.6); RUSTP = plain("bottle foil",(.30,.03,.025),.4,.4); OILG = plain("olive oil bottle",(.10,.09,.015),.12,0,.6); OCHREG = plain("ochre glaze",(.52,.28,.06),.3,0,.5)
