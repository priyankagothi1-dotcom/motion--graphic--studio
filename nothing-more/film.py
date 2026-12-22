"""NOTHING MORE - ingredient-to-product film. All geometry is procedural; rendered in Cycles.
Usage: python3 film.py OUTDIR FRAMES [scale%] [samples]     FRAMES: "all", "0-99" or "10,50,90"
"""
import bpy, sys, math, os, numpy as np
from scipy.ndimage import gaussian_filter1d
from mathutils import Vector
HERE=os.path.dirname(os.path.abspath(__file__)); TEX=HERE+'/tex/'
FPS=24
# shot: (name, first frame, last frame+1); neighbours overlap and are cross-dissolved in finish.py
SHOTS=[('A',0,174),('C',164,262),('D',252,356),('E',346,450)]
pi=math.pi
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def s5(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*t*(t*(6*t-15)+10)
mix=lambda a,b,t:a+(b-a)*t
def srgb(h):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)
GREEN,CREAM,BROWN,OLIVE=srgb('323D26'),srgb('FFF0D2'),srgb('3A1F14'),srgb('6B5D12')

# ---------------------------------------------------------------- materials
def mat(name,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.subsurface_method='BURLEY'
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,m.node_tree,b
def add_bump(nt,b,scale,strength,detail=3,dist=.02,stretch=(1,1,1),coord='Object'):
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist
    nt.links.new(tc.outputs[coord],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector'])
    nt.links.new(n.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); return n
def ramp(nt,src,stops):
    r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1)
    nt.links.new(src,r.inputs[0]); return r.outputs[0]
def materials():
    M={}
    m,nt,b=mat('butter',Base_Color=(.90,.65,.28,1),Subsurface_Weight=.5,Subsurface_Radius=(1,.62,.28),Subsurface_Scale=.10,Roughness=.36,Coat_Weight=.35,Coat_Roughness=.18)
    add_bump(nt,b,9,.22,6,.03); M['butter']=m
    m,nt,b=mat('cream',Base_Color=(.93,.84,.68,1),Subsurface_Weight=.5,Subsurface_Radius=(1,.72,.45),Subsurface_Scale=.07,Roughness=.33,Coat_Weight=.4,Coat_Roughness=.12)
    add_bump(nt,b,26,.07,5,.02); M['cream']=m
    m,nt,b=mat('oil',Base_Color=(1,.70,.20,1),Transmission_Weight=1,IOR=1.46,Roughness=.0); M['oil']=m
    m,nt,b=mat('shell',Roughness=.5,Coat_Weight=.12,Coat_Roughness=.3)
    n=add_bump(nt,b,5,.55,8,.05,(1,1,3)); nt.links.new(ramp(nt,n.outputs[0],[(.28,(.055,.018,.007)),(.5,(.17,.062,.022)),(.75,(.33,.145,.06))]),b.inputs['Base Color']); M['shell']=m
    m,nt,b=mat('rim',Roughness=.6)
    n=add_bump(nt,b,14,.4,5,.03); nt.links.new(ramp(nt,n.outputs[0],[(.3,(.20,.085,.032)),(.7,(.42,.22,.10))]),b.inputs['Base Color']); M['rim']=m
    # whole shea kernel: glossy brown with its pale scar
    m,nt,b=mat('kernel',Roughness=.27,Coat_Weight=.6,Coat_Roughness=.1)
    n=add_bump(nt,b,3,.12,7,.05,(4,4,.7)); body=ramp(nt,n.outputs[0],[(.3,(.06,.018,.007)),(.55,(.15,.05,.018)),(.8,(.27,.105,.04))])
    at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='scar'
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(at.outputs['Fac'],mx.inputs[0]); nt.links.new(body,mx.inputs[6]); mx.inputs[7].default_value=(.50,.30,.155,1)
    nt.links.new(mx.outputs[2],b.inputs['Base Color'])
    r=nt.nodes.new('ShaderNodeMapRange'); nt.links.new(at.outputs['Fac'],r.inputs[0]); r.inputs[3].default_value=.27; r.inputs[4].default_value=.6; nt.links.new(r.outputs[0],b.inputs['Roughness']); M['kernel']=m
    m,nt,b=mat('steel',Base_Color=(.80,.76,.70,1),Metallic=1,Roughness=.16); M['steel']=m
    # jar: frosted body, printed artwork multiplied into it
    m,nt,b=mat('jar',Subsurface_Weight=.35,Subsurface_Radius=(1,.8,.6),Subsurface_Scale=.04,Roughness=.36,Coat_Weight=.35,Coat_Roughness=.3)
    uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='UVMap'
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TEX+'label.png'); t.extension='EXTEND'; t.interpolation='Cubic'; nt.links.new(uv.outputs[0],t.inputs[0])
    at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='front'
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(1,1,1,1); nt.links.new(at.outputs['Fac'],mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[7])
    mu=nt.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[6].default_value=(.86,.765,.62,1); nt.links.new(mx.outputs[2],mu.inputs[7])
    nt.links.new(mu.outputs[2],b.inputs['Base Color']); M['jar']=m
    # bamboo lid: edge from the photograph, top procedural grain + the engraved leaf
    m,nt,b=mat('lidside',Roughness=.45,Coat_Weight=.15,Coat_Roughness=.3)
    uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='UVMap'
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TEX+'lidside.png'); t.extension='MIRROR'; t.interpolation='Cubic'; hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value=.518; hs.inputs['Saturation'].default_value=.93; hs.inputs['Value'].default_value=1.2; nt.links.new(uv.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],hs.inputs['Color']); nt.links.new(hs.outputs[0],b.inputs['Base Color'])
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.01; nt.links.new(t.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); M['lidside']=m
    m,nt,b=mat('lidtop',Roughness=.42,Coat_Weight=.15,Coat_Roughness=.3)
    n=add_bump(nt,b,7,.12,6,.01,(.35,9,1)); wood=ramp(nt,n.outputs[0],[(.3,(.42,.20,.065)),(.5,(.64,.36,.135)),(.72,(.76,.47,.20))])
    uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='UVMap'
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TEX+'leaf.png'); t.image.colorspace_settings.name='Non-Color'; t.extension='CLIP'; nt.links.new(uv.outputs[0],t.inputs[0])
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(t.outputs[0],mx.inputs[0]); nt.links.new(wood,mx.inputs[6]); mx.inputs[7].default_value=(.13,.045,.014,1); nt.links.new(mx.outputs[2],b.inputs['Base Color']); M['lidtop']=m
    # travertine plinth
    m,nt,b=mat('stone',Roughness=.75)
    n=add_bump(nt,b,2.2,.5,10,.06,(1,1,2.5)); col=ramp(nt,n.outputs[0],[(.3,(.42,.30,.215)),(.55,(.63,.50,.385)),(.8,(.74,.63,.51))])
    vo=nt.nodes.new('ShaderNodeTexNoise'); vo.inputs['Scale'].default_value=11; vo.inputs['Detail'].default_value=6
    tc=nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Object'],vo.inputs['Vector'])
    pit=ramp(nt,vo.outputs[0],[(.30,(.62,.56,.52)),(.40,(1,1,1))]); mu=nt.nodes.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1
    nt.links.new(col,mu.inputs[6]); nt.links.new(pit,mu.inputs[7]); nt.links.new(mu.outputs[2],b.inputs['Base Color'])
    b2=nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.6; b2.inputs['Distance'].default_value=.03; nt.links.new(pit,b2.inputs['Height']); nt.links.new(b.inputs['Normal'].links[0].from_socket,b2.inputs['Normal']); nt.links.new(b2.outputs[0],b.inputs['Normal']); M['stone']=m
    return M

# ---------------------------------------------------------------- mesh helpers
def obj(name,v,f,m,smooth=True,uv=None,attr=None,sub=0):
    me=bpy.data.meshes.new(name); me.from_pydata(np.asarray(v).tolist(),[],[tuple(int(i) for i in q) for q in f]); me.update()
    if smooth: me.shade_smooth()
    if uv is not None:
        li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,float)[li].ravel())
    if attr:
        for k,a in attr.items(): me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(a,float))
    for q in (m if isinstance(m,list) else [m]): me.materials.append(q)
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if sub:
        s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def setv(o,v):
    o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def grid_faces(nu,nv,cu=False,cv=False):
    U=nu if cu else nu-1; V=nv if cv else nv-1
    i,j=np.meshgrid(np.arange(U),np.arange(V),indexing='ij'); a=(i%nu)*nv+j; b=((i+1)%nu)*nv+j; c=((i+1)%nu)*nv+(j+1)%nv; d=(i%nu)*nv+(j+1)%nv
    return np.stack([a,b,c,d],-1).reshape(-1,4)
def lathe(p,n=256):
    p=np.asarray(p,float); th=np.linspace(0,2*pi,n,endpoint=False)
    v=np.stack([p[None,:,0]*np.sin(th)[:,None],-p[None,:,0]*np.cos(th)[:,None],np.repeat(p[None,:,1],n,0)],-1).reshape(-1,3)
    return v,grid_faces(n,len(p),cu=True),np.repeat(th,len(p)),np.tile(np.arange(len(p)),n)
def wob(v,amp,fr,seed=0):
    r=np.random.default_rng(seed); o=np.zeros(len(v))
    for k in range(7):
        d=r.normal(size=3); d/=np.linalg.norm(d); f=fr*(1+k*.45); o+=np.sin(v@d*f+r.uniform(0,6.28))/(1+k*.6)
    return amp*o/2.2
def arc(cx,cz,r,a0,a1,n): a=np.radians(np.linspace(a0,a1,n)); return [(cx+r*math.cos(q),cz+r*math.sin(q)) for q in a]
# jar silhouette measured off the product photograph (body radius = 1)
PROFILE=[(0,0),(.4,0),(.70,0)]+arc(.80,.20,.20,-90,0,14)[1:]+[(1,.45),(1,.75),(1,1.0),(1,1.12)]+[(.80+.20*math.cos(math.radians(a)),1.12+.27*math.sin(math.radians(a))) for a in np.linspace(6,90,16)]+arc(.795,1.425,.03,-60,60,7)+[(.785,1.46),(.785,1.60)]
def resample(p,n):
    p=np.asarray(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; s=np.linspace(0,d[-1],n); return np.stack([np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1])],-1)

def make_jar(M):
    p=resample(PROFILE,220); v,f,th,_=lathe(p,320); sp,cp=math.sin(math.radians(7)),math.cos(math.radians(7))
    px=781+756*v[:,0]; py=1555-756*v[:,2]*cp-756*sp*v[:,1]
    j=obj('jar',v,f,M['jar'],uv=np.stack([px/1560,1-py/1680],-1),attr={'front':(v[:,1]<-.12)*(v[:,2]<1.36)*1.})
    r=.88; q=[(r-.03,1.515)]+arc(r-.025,1.54,.025,-90,0,5)+[(r,1.7)]+arc(r-.035,1.865,.035,0,90,7)
    q=np.array([(.70,1.515)]+q); v,f,th,k=lathe(q,320); th2=np.where(th>pi,th-2*pi,th)
    # unrolled photo spans +-1.15 rad; mirrored beyond
    side=obj('lidside',v,f,M['lidside'],uv=np.stack([.5+th2/2.3,(v[:,2]-1.51)/.39],-1))
    rr=np.linspace(0,r-.035,24); v,f,th,k=lathe(np.stack([rr,np.full(24,1.90)],-1),160)
    s=.62; top=obj('lidtop',v,f[:, ::-1],M['lidtop'],uv=np.stack([.5+v[:,0]/s,.5+v[:,1]/(s*1.2)],-1))
    e=bpy.data.objects.new('jarroot',None); l=bpy.data.objects.new('lidroot',None)
    for o in(e,l): bpy.context.scene.collection.objects.link(o)
    j.parent=e; l.parent=e; side.parent=l; top.parent=l
    return e,l,j
def make_kernel(M,seed=0):
    n,m=72,48; u=np.linspace(0,2*pi,n,endpoint=False); w=np.linspace(0,pi,m)
    U,W=np.meshgrid(u,w,indexing='ij'); v=np.stack([np.sin(W)*np.cos(U)*.62,np.sin(W)*np.sin(U)*.58,np.cos(W)*(.88+.10*np.cos(W))],-1).reshape(-1,3)
    v*=(1+wob(v,.035,3,seed))[:,None]; sc=ss(.36,.42,v[:,0])*ss(.36,.24,np.abs(v[:,1]+.05*np.sin(v[:,2]*7)))
    return obj('kernel',v,grid_faces(n,m,cu=True)[:, ::-1],M['kernel'],attr={'scar':sc},sub=1)
def swirl(x,y,seed=0):      # hand-scooped butter surface
    r=np.hypot(x,y); a=np.arctan2(y,x); return .20*(1-r**2)+.055*np.sin(a*1+r*8+seed)*ss(0,.35,r)*ss(1,.7,r)+.02*np.sin(a*2-r*15+seed*2)*ss(1,.6,r)
def make_half(M,seed=0):
    t=np.linspace(-pi/2,0,26); w=.10
    out=[(math.cos(a),.86*math.sin(a)) for a in t]; rim=[(1-.02,.03),(1-w/2,.045),(1-w+.02,.03)]; inn=[((1-w)*math.cos(a),(.86-w)*math.sin(a)) for a in t[::-1][:8]]
    v,f,th,k=lathe(out,96); v=v*(1+wob(v,.03,4,seed))[:,None]; v[:,1]*=.94; a=obj('shell',v,f,M['shell'])
    v,f,th,k=lathe([out[-1]]+rim+inn,96); v=v*(1+wob(v,.03,4,seed))[:,None]; v[:,2]+=.018*np.sin(th*9+seed)+.012*np.sin(th*23); v[:,1]*=.94; b=obj('rim',v,f,M['rim'])
    rr=np.linspace(0,.93,60); v,f,th,k=lathe(np.stack([rr,rr*0],-1),128); q=v/.93; v[:,2]=swirl(q[:,0],q[:,1],seed)-.05; v[:,1]*=.94; c=obj('fill',v,f[:, ::-1],M['butter'])
    e=bpy.data.objects.new('half',None); bpy.context.scene.collection.objects.link(e)
    for o in(a,b,c): o.parent=e
    return e
def make_chunk(M,seed):    # broken piece of raw butter
    n=22; pts=[];fs=[];o=0; r=np.random.default_rng(seed); g=np.linspace(-1,1,n); A,B=np.meshgrid(g,g,indexing='ij')
    for ax in range(3):
        for s in(-1,1):
            q=np.zeros((n,n,3)); q[...,ax]=s; q[...,(ax+1)%3]=A; q[...,(ax+2)%3]=B; f=grid_faces(n,n)+o; fs.append(f if s>0 else f[:, ::-1]); pts.append(q.reshape(-1,3)); o+=n*n
    v=np.concatenate(pts); nrm=(np.abs(v)**7).sum(1)**(1/7); v=v/nrm[:,None]
    for k in range(5):      # facet it with random cuts
        d=r.normal(size=3); d/=np.linalg.norm(d); h=v@d-r.uniform(.80,1.05); v-=np.outer(np.clip(h,0,None)*.93,d)
    v*=(1+wob(v,.03,6,seed)+wob(v,.012,19,seed+5))[:,None]; v*=np.array([1,.8,.66]); o=obj('chunk',v,np.concatenate(fs),M['butter'],sub=1)
    w=o.modifiers.new('w','WELD'); w.merge_threshold=.004; o.modifiers.move(1,0); return o
def make_drop(M,seed,n=48):
    u=np.linspace(0,2*pi,n,endpoint=False); w=np.linspace(0,pi,n//2); U,W=np.meshgrid(u,w,indexing='ij'); v=np.stack([np.sin(W)*np.cos(U),np.sin(W)*np.sin(U),np.cos(W)],-1).reshape(-1,3)
    o=obj('drop',v,grid_faces(n,n//2,cu=True)[:, ::-1],M['oil']); o['seed']=seed; o.modifiers.new('w','WELD').merge_threshold=1e-4; return o,v
def sweep(c,w,th,twist,nv=40,ridges=0,ridge=.0,up=None):
    """ribbon verts: centreline c[n,3], half-width w[n], thickness th[n], twist angle[n]"""
    T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    up=np.array([0,0,1.]) if up is None else up
    A=np.cross(T,up); A/=np.linalg.norm(A,axis=1)[:,None]+1e-9; B=np.cross(A,T); ca,sa=np.cos(twist)[:,None],np.sin(twist)[:,None]; A,B=A*ca+B*sa,B*ca-A*sa
    q=np.linspace(0,2*pi,nv,endpoint=False); x=np.sign(np.cos(q))*np.abs(np.cos(q))**.75; y=np.sign(np.sin(q))*np.abs(np.sin(q))**.75
    y=y*(1+ridge*np.cos(x*pi*ridges)) if ridges else y
    return (c[:,None]+A[:,None]*(x[None,:,None]*w[:,None,None])+B[:,None]*(y[None,:,None]*th[:,None,None])).reshape(-1,3)

# ---------------------------------------------------------------- scene / light / camera
def reset(samples,scale):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles
    s.render.resolution_x,s.render.resolution_y=1080,1920; s.render.resolution_percentage=scale; s.render.fps=FPS
    c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.045; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=8; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=7; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.sample_clamp_direct=12
    s.render.use_persistent_data=True; s.render.threads_mode='FIXED' if os.environ.get('THREADS') else 'AUTO'; s.render.threads=int(os.environ.get('THREADS',4)); s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera=cam; cam.data.dof.use_dof=True; cam.data.sensor_fit='HORIZONTAL'; cam.data.sensor_width=24
    return s,cam
def world(c,st=1):
    b=next(n for n in bpy.context.scene.world.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=st
def aim(o,p,t):
    o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def area(p,t,size,power,col=(1,.93,.82),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.color=col; l.size=size; l.shape='RECTANGLE'; l.size_y=sy or size
    o=bpy.data.objects.new('a',l); bpy.context.scene.collection.objects.link(o); aim(o,p,t); return o
def camera(cam,p,t,lens,focus,fstop):
    aim(cam,p,t); cam.data.lens=lens; cam.data.dof.focus_distance=(Vector(focus)-Vector(p)).length; cam.data.dof.aperture_fstop=fstop
def backdrop(c0,c1,size=30,y=9,cx=.5,cz=.55,rad=.45,st=1.):
    """softly graded wall that ignores scene lights"""
    m=bpy.data.materials.new('bg'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=st
    uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; d=nt.nodes.new('ShaderNodeVectorMath'); d.operation='DISTANCE'; d.inputs[1].default_value=(cx,cz,0); nt.links.new(uv.outputs[0],d.inputs[0])
    nt.links.new(ramp(nt,d.outputs['Value'],[(0,c0),(rad*.45,tuple(mix(np.array(c0),np.array(c1),.45))),(rad,c1)]),e.inputs[0]); nt.links.new(e.outputs[0],o.inputs[0])
    h=size/2; return obj('bg',[(-h,y,-h),(h,y,-h),(h,y,h),(-h,y,h)],[(0,1,2,3)],m,False,uv=[(0,0),(1,0),(1,1),(0,1)])
def put(o,p,s,rot): o.location=p; o.scale=(s,)*3 if np.isscalar(s) else s; o.rotation_euler=rot

# ================================================================ SHOT A - origin -> ingredient dance (one continuous move)
class ShotA:
    def __init__(S,M,cam):
        S.cam=cam; world((.05,.055,.032),.55)
        backdrop(tuple(np.array(GREEN)*2.1),tuple(np.array(GREEN)*.30),34,10,rad=.30)
        area((-4.5,-1.5,5.5),(0,0,0),3.2,620); area((5,2.8,2.0),(0,0,0),2.2,560,(1,.84,.60),4); area((-4.5,4,-1.5),(0,0,0),2,260,(1,.9,.7),4); area((0,-6,-4),(0,0,0),4,70,(.95,.95,.8))
        r=np.random.default_rng(11); S.items=[]
        #            maker     pos (x,y,z)          size  spin
        L=[('half',(-.10,-.1,.05),.74),('kern',(1.02,.75,1.35),.50),('chunk',(-1.25,.6,1.55),.52),('kern',(-1.05,-.35,-1.45),.44),('chunk',(1.05,-.1,-1.25),.46),
           ('half',(1.75,2.2,-.1),.62),('chunk',(.35,1.7,2.35),.42),('kern',(-1.95,2.1,.35),.50),('chunk',(-.35,1.9,-2.35),.50),('half',(-.75,2.8,3.05),.55),('kern',(.70,-1.0,-2.5),.36)]
        for i,(k,p,s) in enumerate(L):
            o={'half':lambda:make_half(M,i),'kern':lambda:make_kernel(M,i),'chunk':lambda:make_chunk(M,i)}[k]()
            rot=np.array((.62,-.22,.3)) if i==0 else r.uniform(-2,2,3); S.items.append((o,np.array(p),s,rot,r.uniform(-.28,.28,3),k))
        S.drops=[]
        for i in range(46):
            o,v=make_drop(M,i); p=np.array([r.uniform(-1.9,1.9),r.uniform(-1.9,3),r.uniform(-3,3)]); s=.035+.17*r.random()**2.6
            if p[1]<-.8: s*=.6
            S.drops.append((o,v,p,s,r.uniform(0,6.28,4)))
        S.N=420; S.rib=[]
        for i in range(2): S.rib.append(obj('ribbon',np.random.rand(S.N*40,3),grid_faces(S.N,40,cv=True),M['butter' if i==0 else 'cream']))
        S.oil=obj('oilstream',np.random.rand(S.N*28,3),grid_faces(S.N,28,cv=True),M['oil'])
    def pose(S,f):
        t=f/FPS; D=s5(2.9,5.6,t); W=s5(5.3,7.2,t); spin=1.15*max(0,t-2.7)**1.6*.62      # D dance, W gather
        for i,(o,p,s,r0,w,k) in enumerate(S.items):
            rad=math.hypot(p[0],p[1]); a=math.atan2(p[1],p[0])+spin*(1.05-.12*rad)
            q=np.array([math.cos(a)*rad,math.sin(a)*rad,p[2]]); tgt=np.array([math.cos(a)*(1.25+.18*(i%3)),math.sin(a)*(1.25+.18*(i%3)),p[2]*.62])
            q=mix(q,tgt,D); q=mix(q,q*np.array([.30,.30,.25]),W); q[2]+=.05*math.sin(t*.9+i*1.7)
            put(o,q,s*mix(1,.72,D)*mix(1,.05,s5(5.7,6.8,t)),r0+w*t*mix(1,3.2,D))
        for o,v,p,s,h in S.drops:
            rad=math.hypot(p[0],p[1]); a=math.atan2(p[1],p[0])+spin*(1.3-.12*rad); q=np.array([math.cos(a)*rad,math.sin(a)*rad,p[2]+.10*math.sin(t*.7+h[0])+.05*t])
            q=mix(q,q*np.array([.72,.72,.72]),D); q=mix(q,q*.25,W)
            wv=.07*(np.sin(v[:,0]*2.1+h[1]+t*2.6)+np.sin(v[:,2]*2.4+h[2]+t*2.1)); st=.18*D
            c=v*(1+wv)[:,None]; tang=np.array([-math.sin(a),math.cos(a),.25]); c=c+np.outer(c@tang,tang)*st
            setv(o,c); put(o,q,s*mix(1,.3,W),(0,0,0))
        # butter and cream ribbons wind up around the ingredients, oil spirals between them
        u=np.linspace(0,1,S.N)
        for i,o in enumerate(S.rib+[S.oil]):
            gr=s5(2.95+.25*i,5.5+.12*i,t); o.hide_render=bool(gr<=.01)
            if o.hide_render: continue
            uu=u*gr; a=2*pi*(1.75+.2*i)*uu+[.3,.3+pi,1.9][i]+spin*.95-2.2
            R=(1.55-.55*uu+.22*np.sin(uu*9+t*1.1+i*2))*mix(1,.42,W); R=R*[1,.86,.70][i]
            z=mix(-2.7,2.55,uu)*mix(1,.50,W)+.24*np.sin(uu*11-t*1.4+i)
            c=np.stack([R*np.cos(a),R*np.sin(a),z],-1); tip=np.sqrt(np.clip(1-np.clip(1-np.minimum(u/.075,(1-u)/.075),0,1)**2,0,1))
            if i<2: v=sweep(c,(.30+.09*np.sin(uu*8+t))*tip*mix(1,1.5,W)+1e-3,(.060+.012*np.sin(uu*13))*tip*mix(1,2.2,W)+1e-3,1.15*np.sin(uu*6.3-t*.8+i*2)+.4,40,7,.16)
            else:
                w=(.070+.042*np.sin(uu*34-t*4.2)+.02*np.sin(uu*13+t))*tip+1e-3; v=sweep(c,w,w,0*u,28)
            setv(o,v)
        k=s5(0,3.6,t); m_=s5(2.6,5.2,t); z=s5(5.6,7.25,t)
        ang=mix(-.36,.10,k)+.30*m_+.25*z; d=mix(mix(4.1,4.9,k),8.6,m_); d=mix(d,2.9,z)
        tgt=np.array([mix(-.14,0,m_),0,mix(.36,.02,k)*(1-m_)]); p=tgt+np.array([math.sin(ang)*d,-math.cos(ang)*d,mix(mix(2.0,.9,k),.7,m_)*mix(1,.8,z)])
        camera(S.cam,p,tgt,50,tgt+np.array([0,mix(-.35,-.7,m_)*(1-z),0]),mix(mix(.55,.9,k),1.5,m_)*.5)

# ================================================================ SHOT C - whipping (viscous height-field simulation)
class ShotC:
    G=560; EXT=2.7
    def __init__(S,M,cam):
        S.cam=cam; world((.17,.115,.07),.45); g=np.linspace(-S.EXT,S.EXT,S.G); S.X,S.Y=np.meshgrid(g,g,indexing='ij')
        area((-3.2,2.6,2.3),(0,0,0),1.1,330,(1,.90,.76)); area((3.4,1.6,1.7),(0,0,.1),1.2,85,(1,.83,.62),3); area((0,-3,5),(0,0,0),3.5,14,(1,.95,.88))
        S.o=obj('creamfield',np.stack([S.X,S.Y,S.X*0],-1).reshape(-1,3),grid_faces(S.G,S.G),M['cream'])
        # balloon whisk
        S.w=bpy.data.objects.new('whisk',None); bpy.context.scene.collection.objects.link(S.w)
        for k in range(6):
            a=pi*k/6; q=np.linspace(0,2*pi,90); prof=np.sin(q)*(.40-.13*np.cos(q))*1.0; z=.62-.62*np.cos(q); prof*=np.where(z>.62,1-.62*((z-.62)/.62)**2,1)
            c=np.stack([prof*math.cos(a),prof*math.sin(a),z],-1); v=sweep(c,np.full(90,.0135),np.full(90,.0135),0*q,10,up=np.array([-math.sin(a),math.cos(a),1e-3])); obj('wire',v,grid_faces(90,10,cv=True),M['steel']).parent=S.w
        v,f,_,_=lathe([(0,1.12),(.07,1.12),(.085,1.2),(.085,1.5),(.075,2.6)],48); obj('handle',v,f,M['lidtop'],uv=v[:,:2]*0-5).parent=S.w
        S.f0=SHOTS[1][1]; S.cache=[]; S.sim()
    def path(S,t):
        """whisk position over local time; stops and lifts at the centre"""
        T=2.35; tt=min(t,T); a=2*pi*(1.02*tt-.10*tt*tt)+.6; q=s5(1.55,2.35,t); r=mix(.56+.13*math.sin(a*1.31),0,q); return np.array([r*math.cos(a),r*math.sin(a)]),a
    def sim(S):
        X,Y=S.X,S.Y; from scipy.ndimage import gaussian_filter,map_coordinates
        r=np.random.default_rng(3); h=gaussian_filter(r.normal(size=X.shape),26); h=h/h.std()*.05; n2=gaussian_filter(r.normal(size=X.shape),7); n2/=n2.std(); px=S.G/(2*S.EXT); sub=5
        pre=-1.5; n=SHOTS[1][2]-SHOTS[1][1]; prev=None; I,J=np.indices(X.shape)
        for k in range(int(pre*FPS*sub),n*sub):
            t=k/FPS/sub; c,a=S.path(t); lift=s5(2.12,2.5,t)
            if prev is None: prev=c
            v=c-prev; sp=np.linalg.norm(v); prev=c
            if sp>1e-5 and lift<1:
                d=v/sp; dx,dy=X-c[0],Y-c[1]; al=dx*d[0]+dy*d[1]; pe=-dx*d[1]+dy*d[0]; rr=np.hypot(dx,dy)
                # material is dragged along with the whisk ...
                w=np.exp(-(rr/.44)**4)*.60*(1-lift); h=map_coordinates(h,[I-v[0]*px*w,J-v[1]*px*w],order=1,mode='nearest')
                # ... and every wire leaves its own furrow with a soft ridge either side
                foot=np.exp(-(rr/.40)**6)*ss(.10,-.12,al); tr=0
                for i,o_ in enumerate(np.linspace(-.36,.36,6)):
                    q=(pe-o_-.02*math.sin(a*3+i))/.032; tr=tr-.105*np.exp(-q*q)+.052*np.exp(-((abs(q)-1.75)/.9)**2)
                bank=.20*np.exp(-((abs(pe)-.46)/.10)**2)*np.exp(-(al/.25)**2)
                g=np.clip(foot*sp*20*(1-lift),0,.75); h=h*(1-g)+g*(tr-.055+.022*n2+.10*np.exp(-(pe/.5)**2)*.5); h=h+bank*sp*1.7*(1-lift)*ss(.15,.6,np.hypot(X,Y))
            if k%8==0: h=gaussian_filter(h,.55)
            h-=h.mean()*.02
            if k%2==0: h=np.where(h>.10,.10+.13*np.tanh((h-.10)/.13),h)
            if k>=0 and k%sub==0: S.cache.append(h.astype(np.float32).copy())
    def pose(S,f):
        i=f-S.f0; t=i/FPS; h=S.cache[i].astype(float); X,Y=S.X.copy(),S.Y.copy(); c,a=S.path(t)
        # soft peak drawn up by the whisk, then relaxing with a curled tip
        up=s5(2.10,3.05,t); rel=s5(3.0,4.1,t); H=.92*up*(1-.10*rel); r=np.hypot(X,Y); an=np.arctan2(Y,X)
        body=np.exp(-r/.30)*.72+.28*np.exp(-(r/.13)**2)*1.0; flute=1+.16*np.sin(an*5+r*7)*ss(.03,.25,r)*ss(1.2,.4,r)
        z=h*(1-.55*up*np.exp(-(r/.45)**2))+H*body*flute; tw=1.7*up*np.exp(-r/.42); X2=X*np.cos(tw)-Y*np.sin(tw); Y2=X*np.sin(tw)+Y*np.cos(tw)
        k=np.clip(z/.95,0,1.2); X2+=.20*(k**3)*(.4+.6*rel); Y2-=.05*k**3; z-=.10*rel*k**5
        setv(S.o,np.stack([X2,Y2,z],-1).reshape(-1,3))
        l=s5(2.10,3.35,t); S.w.location=(c[0],c[1],-.11+l*2.6); S.w.rotation_euler=(.16*math.sin(a)*(1-l),-.16*math.cos(a)*(1-l)+.1*l,a*2.1)
        q=s5(0,4.1,t); an=mix(-.55,.25,q); d=mix(3.05,3.0,q); e=mix(.92,.44,s5(.8,3.7,t)); tg=np.array([0,0,mix(-.02,.36,s5(1.6,3.4,t))])
        p=tg+d*np.array([math.sin(an)*math.cos(e),-math.cos(an)*math.cos(e),math.sin(e)]); camera(S.cam,p,tg,46,(tg[0]+math.sin(an)*.12,-.12,tg[2]),1.4)

# ================================================================ SHOTS D / E - sculptural spiral -> jar, then the brand moment
def studio():
    c0=np.array(srgb('E2C49A')); c1=np.array(srgb('8A6540')); world(tuple(np.array(srgb('D0AF82'))),.26)
    return backdrop(tuple(c0*.95),tuple(c1*.42),40,11,rad=.32,cz=.56)
def plinth(M,r=2.0,h=1.2):
    p=[(0,0),(r*.5,0),(r-.06,0)]+arc(r-.06,-.06,.06,90,0,6)+[(r,-.3),(r,-h)]; v,f,th,k=lathe(resample(p[::-1],90),240); v*=(1+.006*wob(v,1,5,2))[:,None]; v[:,2]-=v[:,2].max(); return obj('plinth',v,f,M['stone'])
class ShotD:
    NU,NV,TURNS=1400,64,6.0
    def __init__(S,M,cam):
        S.cam=cam; S.f0=SHOTS[2][1]; studio(); plinth(M)
        S.key=area((-4.2,-3.0,4.6),(0,0,.9),1.7,520,(1,.92,.80)); area((4.6,1.8,2.6),(0,0,.9),1.6,300,(1,.85,.64),4); area((1.5,-5,1.5),(0,0,.9),3,35)
        S.root,S.lid,S.jar=make_jar(M); S.jar.data.materials[0]=M['jar']
        m=M['cream'].copy(); nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='keep'; nt.links.new(at.outputs['Fac'],b.inputs['Alpha'])
        S.o=obj('spiral',np.random.rand(S.NU*S.NV,3),grid_faces(S.NU,S.NV,cv=True),m,attr={'keep':np.ones(S.NU*S.NV)}); S.o.parent=S.root
        S.prof=resample(PROFILE,1600)
        # soft-serve silhouette, bottom to curled tip, sampled the same way
        q=np.linspace(0,1,1600); rad=.80*np.sin(np.clip(q*1.02+.10,0,1)*pi)**.75*(1-.45*q); S.sw=np.stack([rad*ss(1.0,.93,q)**.8,mix(-.15,2.55,q**.95)],-1)
    def pose(S,f):
        t=(f-S.f0)/FPS; m=s5(1.25,2.45,t); cl=s5(1.5,2.55,t); wipe=s5(2.35,3.25,t); gr=s5(-.7,1.15,t)
        u=np.linspace(0,1,S.NU); uu=u*mix(1,1,gr); lead=ss(gr*1.12,gr*1.12-.12,u) if gr<1 else np.ones(S.NU)
        half=mix(.068,.5/S.TURNS*1.12,cl); th=mix(.20,.004,s5(1.65,2.6,t)); an=2*pi*S.TURNS*uu+2.4*(1-s5(-.5,2.8,t))*2.2
        x=np.linspace(0,2*pi,S.NV,endpoint=False); cx=np.cos(x); sy=np.sin(x); cx=np.sign(cx)*abs(cx)**.85; sy=np.sign(sy)*abs(sy)**.75; cap=np.clip((1-u)/.20,0,1)**.8; lead=lead*mix(cap,1,cl); uu=uu*mix(.965,1,cl)
        s=np.clip(uu[:,None]*(1+.0)+cx[None]*half*lead[:,None]*np.minimum(1,ss(-.01,.06,u))[:,None],0,1); g=np.linspace(0,1,1600)
        P=lambda T:np.stack([np.interp(s,g,T[:,0]),np.interp(s,g,T[:,1])],-1)
        A,B=P(S.sw),P(S.prof); R=mix(A,B,m); sm=mix(S.sw,S.prof,m); sm=np.stack([gaussian_filter1d(sm[:,i],30,mode='nearest') for i in(0,1)],-1); dR=np.gradient(sm,axis=0); nn=np.stack([dR[:,1],-dR[:,0]],-1); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
        N=np.stack([np.interp(s,g,nn[:,0]),np.interp(s,g,nn[:,1])],-1); ed=(sy*(1+.075*np.cos(cx*pi*5)*(1-cl)))[None]*th*lead[:,None]; R=R+N*(ed[...,None]+.004*cl)
        rr=np.maximum(R[...,0],0); z=R[...,1]; tw=(1-m)*.55*z; a=an[:,None]+tw; br=1+(1-m)*.035*np.sin(z*5-t*3)
        X=rr*br*np.sin(a); Y=-rr*br*np.cos(a); k=np.clip(z/2.5,0,1)**5*(1-m); X=X+.16*k; setv(S.o,np.stack([X,Y,z],-1).reshape(-1,3))
        edge=mix(1.95,-.35,wipe)+.05*np.sin(a*3+1)+.03*np.sin(a*7+z*6); keep=ss(-.05,.05,edge-z) if wipe>0 else np.ones_like(z)
        S.o.data.attributes['keep'].data.foreach_set('value',keep.astype(np.float32).ravel()); S.o.hide_render=bool(wipe>=1)
        S.jar.hide_render=bool(cl<.985)
        L=s5(2.55,3.75,t); S.lid.location=(0,0,(1-L)*2.3); S.lid.rotation_euler=(.20*(1-L),.10*(1-L),-2.6*(1-L))
        for c in S.lid.children: c.hide_render=bool(t<2.45)
        S.root.location=(0,0,mix(.62,0,s5(1.9,3.7,t))+.03*math.sin(t*1.6)*(1-s5(2.4,3.6,t)))
        k=s5(-.4,4.2,t); an=mix(-1.9,.0,k); d=mix(7.4,7.9,k); tg=np.array([0,0,mix(1.45,1.0,s5(1.4,3.8,t))]); e=math.radians(mix(3,8.5,k))
        p=tg+d*np.array([math.sin(an)*math.cos(e),-math.cos(an)*math.cos(e),math.sin(e)])
        # backdrop and lights travel with the camera, so the studio stays composed while the form turns
        S.rig(an); camera(S.cam,p,tg,58,tg+(p-tg)/d*.95,1.5)
    def rig(S,an):
        if not hasattr(S,'base'): S.base=[(o,o.matrix_world.copy() if o.name.startswith('bg') else o.matrix_basis.copy()) for o in bpy.context.scene.objects if o.type=='LIGHT' or o.name.startswith('bg')]
        from mathutils import Matrix
        for o,b in S.base: o.matrix_world=Matrix.Rotation(an,4,'Z')@b
class ShotE:
    def __init__(S,M,cam):
        S.cam=cam; S.f0=SHOTS[3][1]; studio(); plinth(M,2.25)
        area((-4.2,-3.0,4.6),(0,0,.9),1.7,440,(1,.92,.80)); area((4.6,1.8,2.6),(0,0,.9),1.6,260,(1,.85,.64),4); area((1.5,-5,1.5),(0,0,.9),3,35)
        S.sw=area((-4,-3.2,1.6),(0,0,.8),.35,0,(1,.95,.86),3.2); S.root,S.lid,S.jar=make_jar(M)
        h=make_half(M,3); put(h,(-1.00,-1.12,.27),.30,(.42,.10,.5)); k=make_kernel(M,5); put(k,(-.52,-1.50,.135),.235,(1.5,.25,1.0)); c=make_chunk(M,4); put(c,(.98,-1.08,.15),.235,(.05,.02,.5)); c=make_chunk(M,8); put(c,(.76,-1.42,.095),.145,(.0,.03,1.6))
        r=np.random.default_rng(5); S.dr=[]
        for i,(x,y,s) in enumerate([(.36,-1.50,.075),(.18,-1.60,.040),(-.14,-1.56,.055)]):
            o,v=make_drop(M,i); v=v.copy(); v[:,2]=np.where(v[:,2]<0,v[:,2]*.25,v[:,2]*.62); setv(o,v); put(o,(x,y,s*.22),s,(0,0,0))
        for i,(p,s) in enumerate([]): o,v=make_drop(M,20+i); S.dr.append((o,v,np.array(p),s,i))
    def pose(S,f):
        t=(f-S.f0)/FPS
        for o,v,p,s,i in S.dr: setv(o,v*(1+.05*np.sin(v[:,2]*2+t*2+i))[:,None]); put(o,p+np.array([0,0,.06*math.sin(t*.8+i*2)]),s,(0,0,0))
        q=s5(.5,3.0,t); S.sw.data.energy=95*math.sin(pi*q)**1.2; aim(S.sw,(mix(-4.6,4.6,q),-3.4,1.7),(mix(-.4,.4,q),0,.85))
        k=ss(-.6,4.4,t)*.5+.5*np.clip((t+.6)/5,0,1); an=mix(.10,-.035,k); d=mix(8.0,7.2,k); e=math.radians(7.6); tg=np.array([0,0,1.62])
        p=tg+d*np.array([math.sin(an)*math.cos(e),-math.cos(an)*math.cos(e),math.sin(e)]); camera(S.cam,p,tg,60,(0,-.98,.8),2.2)

if __name__=='__main__':
    out,fr=sys.argv[1],sys.argv[2]; scale=int(sys.argv[3]) if len(sys.argv)>3 else 67; samp=int(sys.argv[4]) if len(sys.argv)>4 else 40; os.makedirs(out,exist_ok=True)
    want=None if fr=='all' else set(range(int(fr.split('-')[0]),int(fr.split('-')[1])+1)) if '-' in fr else set(map(int,fr.split(',')))
    import time
    for (name,a,b),K in zip(SHOTS,(ShotA,ShotC,ShotD,ShotE)):
        todo=[f for f in range(a,b) if (want is None or f in want) and not os.path.exists(f'{out}/{name}_{f:04d}.png')]
        if not todo: continue
        s,cam=reset(samp,scale); shot=K(materials(),cam)
        for f in todo:
            t0=time.time(); s.cycles.seed=f; shot.pose(f); s.render.filepath=f'{out}/tmp_{os.getpid()}.png'; bpy.ops.render.render(write_still=True); os.replace(s.render.filepath,f'{out}/{name}_{f:04d}.png'); print(name,f,round(time.time()-t0,1),'s',flush=True)
