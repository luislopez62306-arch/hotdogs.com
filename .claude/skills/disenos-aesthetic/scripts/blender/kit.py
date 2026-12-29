import bpy, math, os, sys, random, numpy as np
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont, ImageFilter
X=os.environ.get('ESTUDIO',os.getcwd()+'/')
C=bpy.context; D=bpy.data
def srgb(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in v)+(1,)
STORY=os.environ.get('FMT')=='story'
def reset(w=1080,h=1350,view='AgX',look='AgX - Medium High Contrast',exp=0):
    if STORY: h=1920
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=C.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.render.resolution_x=w; s.render.resolution_y=h
    s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.02
    s.cycles.max_bounces=8; s.cycles.transparent_max_bounces=16; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    s.view_settings.view_transform=view
    try: s.view_settings.look=look
    except Exception as e: print('look',e)
    s.view_settings.exposure=exp; s.world=D.worlds.new('w'); s.world.use_nodes=True
    return s
def world(col='#ffffff',st=.3,hdri=None,rot=0):
    n=C.scene.world.node_tree; n.nodes.clear(); o=n.nodes.new('ShaderNodeOutputWorld'); b=n.nodes.new('ShaderNodeBackground'); b.inputs[1].default_value=st
    if hdri:
        e=n.nodes.new('ShaderNodeTexEnvironment'); e.image=D.images.load(X+f'lib/hdri/{hdri}.hdr'); m=n.nodes.new('ShaderNodeMapping'); t=n.nodes.new('ShaderNodeTexCoord'); m.inputs['Rotation'].default_value[2]=math.radians(rot)
        n.links.new(t.outputs['Generated'],m.inputs[0]); n.links.new(m.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],b.inputs[0])
    else: b.inputs[0].default_value=srgb(col)
    n.links.new(b.outputs[0],o.inputs[0])
def cam(loc,at,lens=70,f=None,focus=None,shift=(0,0),ortho=None):
    if STORY: lens*=1350/1920
    c=D.cameras.new('cam'); o=D.objects.new('cam',c); C.collection.objects.link(o); o.location=loc
    d=Vector(at)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.shift_x,c.shift_y=shift; c.sensor_fit='VERTICAL'; c.sensor_height=30; c.clip_start=.001
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=(Vector(focus or at)-Vector(loc)).length
    C.scene.camera=o; return o
def area(loc,at,size,power,col='#ffffff',sy=None,spread=180,vis=True):
    l=D.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=srgb(col)[:3]; l.spread=math.radians(spread)
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=D.objects.new('a',l); C.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if not vis: o.visible_glossy=False
    return o
def gobo(at,loc,power,col='#fff1df',size=.02,pattern='window'):
    "spot con patrón de ventana/hojas"
    l=D.lights.new('s','SPOT'); l.energy=power; l.shadow_soft_size=size; l.spot_size=math.radians(60); l.color=srgb(col)[:3]
    o=D.objects.new('s',l); C.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def mat(name,col='#ffffff',rough=.5,metal=0,**k):
    m=D.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=srgb(col) if isinstance(col,str) else col; b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for a,v in k.items():
        a={'sss':'Subsurface Weight','sssr':'Subsurface Radius','ssss':'Subsurface Scale','coat':'Coat Weight','coatr':'Coat Roughness','sheen':'Sheen Weight','sheenr':'Sheen Roughness','sheent':'Sheen Tint','trans':'Transmission Weight','ior':'IOR','alpha':'Alpha','spec':'Specular IOR Level','aniso':'Anisotropic','emit':'Emission Strength','emitc':'Emission Color'}[a]
        b.inputs[a].default_value=srgb(v) if isinstance(v,str) else v
    return m
def N(m): return m.node_tree.nodes['Principled BSDF']
def noise_bump(m,scale=300,strength=.15,dist=.0005,detail=8,coord='Object',prev=None):
    t=m.node_tree; n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
    c=t.nodes.new('ShaderNodeTexCoord'); b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist
    t.links.new(c.outputs[coord],n.inputs['Vector']); t.links.new(n.outputs[0],b.inputs['Height'])
    p=N(m).inputs['Normal']
    if p.links: t.links.new(p.links[0].from_socket,b.inputs['Normal'])
    t.links.new(b.outputs[0],p); return n
def paper(name='papel',col='#efe6d6',scale=1,bump=.35):
    m=mat(name,col,.92,sss=.08,ssss=.002,spec=.25); noise_bump(m,900*scale,bump,.0006); noise_bump(m,120*scale,bump*.6,.0012,3); return m
def img(path,cs='sRGB'):
    i=D.images.load(path,check_existing=True); i.colorspace_settings.name=cs; return i
def imgmat(name,path,rough=.5,emit=0,coat=0,coatr=.05,alpha=False,bump=0,mult=1):
    m=mat(name,rough=rough,coat=coat,coatr=coatr); t=m.node_tree; n=t.nodes.new('ShaderNodeTexImage'); n.image=img(path); n.extension='EXTEND'; b=N(m)
    t.links.new(n.outputs[0],b.inputs['Base Color'])
    if emit: t.links.new(n.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    if alpha: t.links.new(n.outputs[1],b.inputs['Alpha'])
    if bump: noise_bump(m,900,bump,.0005)
    return m
def pbr(name,tex,scale=1,tint=None,rough=None,nstr=1,**k):
    m=mat(name,**k); t=m.node_tree; p=X+f'lib/tex/{tex}/'; f={x.split('.')[0]:p+x for x in os.listdir(p)}; b=N(m)
    c=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; t.links.new(c.outputs['UV'],mp.inputs[0])
    def ti(k,cs):
        n=t.nodes.new('ShaderNodeTexImage'); n.image=img(f[k],cs); t.links.new(mp.outputs[0],n.inputs[0]); return n
    d=ti('Diffuse','sRGB')
    if tint:
        bw=t.nodes.new('ShaderNodeRGBToBW'); t.links.new(d.outputs[0],bw.inputs[0]); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=[x*.45 for x in srgb(tint)[:3]]+[1]; r.color_ramp.elements[1].color=srgb(tint); r.color_ramp.elements[1].position=.55; t.links.new(bw.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    else: t.links.new(d.outputs[0],b.inputs['Base Color'])
    if 'Rough' in f and rough is None: t.links.new(ti('Rough','Non-Color').outputs[0],b.inputs['Roughness'])
    elif rough is not None: b.inputs['Roughness'].default_value=rough
    if 'nor_gl' in f:
        nm=t.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=nstr; t.links.new(ti('nor_gl','Non-Color').outputs[0],nm.inputs['Color']); t.links.new(nm.outputs[0],b.inputs['Normal'])
    return m
def link(o,m=None,loc=(0,0,0),rot=(0,0,0),scale=1):
    if o.name not in C.collection.objects: C.collection.objects.link(o)
    o.location=loc; o.rotation_euler=[math.radians(r) for r in rot]; o.scale=(scale,)*3 if not hasattr(scale,'__len__') else scale
    if m: o.data.materials.clear(); o.data.materials.append(m)
    return o
def smooth(o,ang=None):
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if ang:
        C.view_layer.objects.active=o; o.select_set(True)
        try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
        except Exception: pass
        o.select_set(False)
    return o
def grid(name,w,h,nx,ny,hm=None,amp=0,f=None):
    "malla de rejilla con UV; hm = matriz de alturas (0..1), arriba = +y"
    xs=np.linspace(-w/2,w/2,nx); ys=np.linspace(-h/2,h/2,ny); gx,gy=np.meshgrid(xs,ys); z=np.zeros_like(gx)
    if hm is not None:
        from scipy.ndimage import map_coordinates
        H,W=hm.shape; z=map_coordinates(hm,[(1-(gy/h+.5))*(H-1),(gx/w+.5)*(W-1)],order=1,mode='nearest')*amp
    if f: gx,gy,z=f(gx,gy,z)
    v=np.stack([gx,gy,z],-1).reshape(-1,3); i=np.arange(nx*ny).reshape(ny,nx)
    q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    me=D.meshes.new(name); me.from_pydata(v.tolist(),[],q.tolist()); uv=me.uv_layers.new(name='UVMap'); uu=np.stack(np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny)),-1).reshape(-1,2)
    uv.data.foreach_set('uv',uu[q.reshape(-1)].ravel()); o=D.objects.new(name,me); smooth(o); return o
def poly(name,pts,depth,bevel=0,res=4,holes=()):
    c=D.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=depth/2; c.bevel_depth=bevel; c.bevel_resolution=res
    for P in (pts,*holes):
        s=c.splines.new('POLY'); s.points.add(len(P)-1); s.points.foreach_set('co',np.array([[x,y,0,1] for x,y in P]).ravel()); s.use_cyclic_u=True
    o=D.objects.new(name,c); return tomesh(o)
def tomesh(o):
    if o.name not in C.collection.objects: C.collection.objects.link(o)
    C.view_layer.update(); dg=C.evaluated_depsgraph_get(); me=D.meshes.new_from_object(o.evaluated_get(dg)); n=D.objects.new(o.name+'_m',me); C.collection.objects.unlink(o); C.collection.objects.link(n); return n
def rrect(w,h,r,n=16):
    P=[]
    for cx,cy,a in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(n+1): t=math.radians(a+90*i/n); P.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return P
def squircle(w,p=5,n=256): 
    return [(w/2*math.copysign(abs(math.cos(t))**(2/p),math.cos(t)),w/2*math.copysign(abs(math.sin(t))**(2/p),math.sin(t))) for t in (2*math.pi*i/n for i in range(n))]
def text(s,font,size=.1,depth=.01,bevel=0,align='CENTER',res=12,track=1,line=1,bres=4):
    c=D.curves.new('t','FONT'); c.body=s; c.font=D.fonts.load(X+f'f/{font}.ttf',check_existing=True); c.size=size; c.extrude=depth/2; c.bevel_depth=bevel; c.bevel_resolution=bres; c.align_x=align; c.align_y='CENTER'; c.resolution_u=res; c.space_character=track; c.space_line=line
    return tomesh(D.objects.new('txt',c))
def uvplane(o,w,h):
    "UV planar xy"
    me=o.data; uv=me.uv_layers.active or me.uv_layers.new(name='UVMap'); 
    co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li)
    u=np.stack([co[li,0]/w+.5,co[li,1]/h+.5],-1); uv.data.foreach_set('uv',u.ravel()); return o
def phone(path,w=.072,emit=1.0,body='#1b1113',loc=(0,0,0),rot=(0,0,0),bright=1):
    "teléfono físico: cuerpo metálico + cristal; pantalla 390x844"
    h=w*844/390; r=w*.155; g=D.objects.new('phone',None); C.collection.objects.link(g)
    a=smooth(poly('body',rrect(w+.0052,h+.0052,r+.0026),.0055,.0011,6),40); link(a,mat('metal',body,.28,1)); a.parent=g
    b=poly('bisel',rrect(w+.0036,h+.0036,r+.0018),.0002); link(b,mat('negro','#050304',.05,coat=1),(0,0,.0039)); b.parent=g
    s=uvplane(poly('pant',rrect(w,h,r),.0001),w,h); m=imgmat('pantalla',path,.12,emit,coat=.6,coatr=.02); link(s,m,(0,0,.0041)); s.parent=g
    if emit: N(m).inputs['Base Color'].links and m.node_tree.links.remove(N(m).inputs['Base Color'].links[0]); N(m).inputs['Base Color'].default_value=(0,0,0,1)
    g.location=loc; g.rotation_euler=[math.radians(x) for x in rot]; return g
def wax(path_mask=None,r=.012,seed=1,col='#7a1220',draw=None,n=420,h=.0032,rough=.22):
    "sello de lacre con borde irregular; draw(ImageDraw,size) pinta el relieve blanco sobre negro"
    rng=np.random.RandomState(seed); N_=1024; im=Image.new('L',(N_,N_),0)
    if draw: draw(ImageDraw.Draw(im),N_)
    rel=np.array(im.filter(ImageFilter.GaussianBlur(3)),float)/255
    y,x=np.mgrid[0:N_,0:N_]/(N_-1)*2-1; y=-y; R=np.hypot(x,y); T=np.arctan2(y,x)
    k=[(rng.uniform(-1,1)/(f**.9),f,rng.uniform(0,6.28)) for f in (2,3,4,5,7,9,11)]
    edge=.86+.055*sum(a*np.cos(f*T+p) for a,f,p in k); inner=.63+.006*np.cos(3*T+1)
    prof=np.clip((edge-R)/.11,0,1); dome=np.sqrt(1-(1-prof)**2)
    z=dome*(.80+.10*np.exp(-((R-.73)/.07)**2)+.05*sum(a*np.cos(f*T*1.0+p+2) for a,f,p in k)*np.clip((R-.6)*6,0,1))
    step=1/(1+np.exp((R-inner)/.008)); z=z*(1-step)+step*(.52+.02*(R/inner)**2)
    z+=.20*rel*step+.035*np.exp(-((R-.575)/.012)**2)*step
    zz=np.where(R<edge,z,-.3)
    o=grid('lacre',2*r,2*r,n,n,zz,h)
    # quita lo que queda fuera
    me=o.data; import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.02*h],context='VERTS'); bm.to_mesh(me); bm.free(); smooth(o)
    m=mat('lacre',col,rough,sss=.25,ssss=.0015,sssr=(1,.25,.2),coat=.35,coatr=.12,spec=.6); noise_bump(m,260,.12,.0004,4); link(o,m); return o
def append(model,names=None,loc=(0,0,0),rot=(0,0,0),scale=1):
    p=X+f'lib/models/{model}/{model}.blend'
    with D.libraries.load(p) as (a,b): b.objects=[n for n in a.objects if names is None or n in names]
    g=D.objects.new(model,None); C.collection.objects.link(g); out=[]
    for o in b.objects:
        if o and o.type in('MESH','EMPTY','CURVE') and 'LOD' not in o.name.upper().replace('LOD0',''): C.collection.objects.link(o); out.append(o)
    for o in out:
        if o.parent is None: o.parent=g
    g.location=loc; g.rotation_euler=[math.radians(x) for x in rot]; g.scale=(scale,)*3; bpy.ops.file.make_paths_absolute() if False else None; return g,out
def floor(m,z=0,size=6,back=None,rad=.35):
    "ciclorama"
    P=[(-size,0)]; b=back if back is not None else size
    for i in range(17): t=math.pi/2*i/16; P.append((b-rad+rad*math.sin(t),rad-rad*math.cos(t)))
    P.append((b,size)); v=[];q=[]
    for i,(y,zz) in enumerate(P): v+=[(-size,y,zz+z),(size,y,zz+z)]
    for i in range(len(P)-1): q.append((2*i,2*i+1,2*i+3,2*i+2))
    me=D.meshes.new('ciclo'); me.from_pydata(v,[],q); o=D.objects.new('ciclo',me); smooth(o); link(o,m); return o
def shot(name,samples=64,pct=100,save=True):
    s=C.scene; s.cycles.samples=samples; s.render.resolution_percentage=pct; s.render.filepath=X+f'r/{name}.png'; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_depth='16'
    import time; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',name,round(time.time()-t),'s')
    if save:
        try: bpy.ops.wm.save_as_mainfile(filepath=X+f'blend/{name}.blend',compress=True)
        except Exception as e: print('save',e)
Q=os.environ.get('Q','test')
def go(name,final=(110,150),test=(24,45)):
    if STORY: name+='_story'
    a,b=((min(final[0],64),final[1]) if Q=='final' else test); shot(name if Q=='final' else name+'_t',a,b,Q=='final')

def pixel(u,v):
    "punto y normal de la escena bajo el píxel relativo (u,v) desde arriba-izquierda"
    C.view_layer.update(); s=C.scene; c=s.camera; F=c.data.view_frame(scene=s); tr,br,bl,tl=F; p=tl+(tr-tl)*u+(bl-tl)*v; M=c.matrix_world; o=M.translation; d=(M@p-o).normalized(); h=s.ray_cast(C.evaluated_depsgraph_get(),o,d); return h[1],h[2],h[0]
