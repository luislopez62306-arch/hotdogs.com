from kit import *
def mod(d,pre,H=None,loc=(0,0,0),rot=(0,0,0),base=True,s=None):
    "trae un modelo CC0 (Poly Haven), lo normaliza y lo apoya en el piso"
    with D.libraries.load(X+f'lib/models/{d}/{d}.blend') as (a,b): b.objects=list(a.objects)
    g=D.objects.new(d,None); C.collection.objects.link(g); K=[o for o in b.objects if o and o.type=='MESH' and o.name.startswith(pre)]
    for o in K:
        C.collection.objects.link(o)
    C.view_layer.update()
    for o in K: 
        w=o.matrix_world.copy(); o.parent=None; o.matrix_world=w
        for md in list(o.modifiers):
            if md.type=='ARMATURE': o.modifiers.remove(md)
        for c in list(o.constraints): o.constraints.remove(c)
    P=np.array([o.matrix_world@Vector(c) for o in K for c in o.bound_box]); mn,mx=P.min(0),P.max(0); k=s or (H/(mx[2]-mn[2]) if H else 1); c=(mn+mx)/2
    pv=D.objects.new('piv',None); C.collection.objects.link(pv); pv.parent=g; pv.scale=(k,)*3; pv.location=(-c[0]*k,-c[1]*k,-(mn[2] if base else c[2])*k)
    for o in K: o.parent=pv
    g.location=loc; g.rotation_euler=[math.radians(a) for a in rot]; return g
def tarjeta(path,w,h,loc,rot,t=.0025,r=.004,rough=.7,col='#f5eddf'):
    g=D.objects.new('tarj',None); C.collection.objects.link(g); b=smooth(poly('b',rrect(w,h,r,8),t,.0002,2),40); link(b,mat('canto'+str(len(D.materials)),col,.8)); b.parent=g
    s=uvplane(poly('f',rrect(w-.0006,h-.0006,r,8),.0001),w,h); m=imgmat('t'+str(len(D.materials)),path,rough); link(s,m,(0,0,t/2+.0003)); s.parent=g
    g.location=loc; g.rotation_euler=[math.radians(a) for a in rot]; return g
def liston(pts,w,m,z=.0,n=900,seed=0):
    "listón de satín que ondula de canto sobre la mesa"
    from scipy.interpolate import CubicSpline
    P=np.array(pts,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; cs=CubicSpline(t,P); u=np.linspace(0,t[-1],n); q=cs(u); d=cs(u,1)[:,:2]; d/=np.hypot(*d.T)[:,None]; nn=np.stack([-d[:,1],d[:,0]],1)
    r=np.random.RandomState(seed); tw=.75*np.sin(u*14+seed)+.45*np.sin(u*31+1.3*seed); V=[];uv=[]; k=9
    for i in range(n):
        for j in range(k):
            s=(j/(k-1)-.5)*w; a=tw[i]; V.append((q[i,0]+nn[i,0]*s*math.cos(a),q[i,1]+nn[i,1]*s*math.cos(a),z+q[i,2]+abs(math.sin(a))*w*.5+s*math.sin(a)+.001)); uv.append((u[i]/w,j/(k-1)))
    I=np.arange(n*k).reshape(n,k); f=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); me=D.meshes.new('liston'); me.from_pydata(V,[],f.tolist()); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.array(uv)[f.ravel()].ravel()); o=D.objects.new('liston',me); smooth(o); link(o,m); return o
def tela(w,h,m,kind='seda',seed=0,n=700,amp=.03,fr=1,hole=None):
    "tela a sangre: pliegues suaves con deformación; hole=(x,y,w,h,rot) aplana donde descansa el teléfono"
    r=np.random.RandomState(int(seed*10))
    def f(x,y,_):
        nz=lambda a,b,c:np.sin(a*x+b*y+c)
        dx=.13*np.sin(3.1*y+seed)+.05*nz(3,7,seed*2)+.016*np.sin(19*y+5*x+seed); a=.5+seed+.45*np.sin(2.3*x+1.7*y+seed); 
        s=(x+dx)*math.cos(.5+seed)+(y+.06*nz(5,-3,seed*1.7))*math.sin(.5+seed)+.05*np.sin(4*a)
        g1=.35+.65*np.clip(.5+.7*nz(4.1,-2.7,seed*3),0,1); g2=np.clip(.45+.8*nz(-3.3,5.2,seed),0,1); g3=np.clip(.4+.8*nz(6.1,4.4,seed*5),0,1)
        z=1.05*g1*(1-np.abs(np.sin(s*7.2*fr+seed)))**2.0+.55*g2*(1-np.abs(np.sin(s*17*fr+2.2*seed+3*y)))**2.0+.26*g3*(1-np.abs(np.sin(s*37*fr+x*9)))**1.8+.30*nz(3,2,seed)
        if hole:
            hx,hy,hw,hh,rt=hole; c,s_=math.cos(math.radians(rt)),math.sin(math.radians(rt)); X_=(x-hx)*c+(y-hy)*s_; Y_=-(x-hx)*s_+(y-hy)*c; d=np.maximum(np.abs(X_)-hw/2,np.abs(Y_)-hh/2); k=np.clip(d/.11,0,1); k=k*k*(3-2*k); z=z*(.12+.88*k)+.35*np.exp(-((d-.022)/.016)**2)
        return x,y,z*amp
    o=grid('tela',w,h,n,int(n*h/w),None,0,f); link(o,m); return o

def etiqueta(texto,padre=None,w=.074,h=.0165,u=0,v=0,rot=0,col='#ffe45c'):
    im=Image.new('RGB',(900,int(900*h/w)),col); d=ImageDraw.Draw(im); d.text((450,im.height/2),texto,font=ImageFont.truetype(X+'f/monob.ttf',88),fill='#1c1512',anchor='mm'); p=X+'tx/etiqueta.png'; im.save(p)
    P,n,ok=pixel(u,v); q=n.to_track_quat('Z','Y').to_matrix().to_4x4(); o=grid('etq',w,h,12,4); link(o,imgmat('etq',p,.7)); o.matrix_world=Matrix.Translation(P+n*.0012)@q@Matrix.Rotation(math.radians(rot),4,'Z'); C.view_layer.update()
    if padre: m=o.matrix_world.copy(); o.parent=padre; o.matrix_parent_inverse=padre.matrix_world.inverted(); o.matrix_world=m; print('ETQ',[list(r) for r in padre.matrix_world.inverted()@m])
    return o
