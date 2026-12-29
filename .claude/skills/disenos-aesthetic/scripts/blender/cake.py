from kit import *
import bmesh
def lathe(prof,n=160,name='torno'):
    v=[];q=[];k=len(prof)
    for i in range(n):
        a=2*math.pi*i/n
        for r,z in prof: v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(n):
        for j in range(k-1): q.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1))
    me=D.meshes.new(name); me.from_pydata(v,[],q); o=D.objects.new(name,me); smooth(o); return o
def shell_mesh(ridges=8,nu=64,nv=22):
    "concha de betún: gota estriada"
    v=[];q=[]
    for j in range(nv+1):
        t=j/nv; r=math.sin(math.pi*min(t*1.02,1)**.62)*(1-.35*t); r=max(r,.001)
        for i in range(nu):
            a=2*math.pi*i/nu; rr=r*(1+.17*math.cos(ridges*a+ .9*t)); v.append((t*2.1-.6,rr*math.cos(a)*.62,rr*math.sin(a)*.62+.25*math.sin(math.pi*t)))
    for j in range(nv):
        for i in range(nu): q.append((j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i))
    me=D.meshes.new('concha'); me.from_pydata(v,[],q); me.polygons.foreach_set('use_smooth',[True]*len(q)); return me
SH=None
def pipe(pts,s,m,par,up=(0,0,1),jit=.06):
    global SH
    key=m.name
    me=shell_mesh(); me.materials.append(m)
    n=len(pts)
    for i,(p,t,u) in enumerate(pts):
        o=D.objects.new('c',me); C.collection.objects.link(o); t=Vector(t).normalized(); u=(Vector(u)-Vector(u).dot(t)*t).normalized(); w=u.cross(t); M=Matrix((t,w,u)).transposed().to_4x4(); k=s*(1+random.uniform(-jit,jit)); o.matrix_world=Matrix.Translation(p)@M@Matrix.Rotation(random.uniform(-.08,.08),4,'X')@Matrix.Scale(k,4); o.parent=par
def ring(r,z,s,m,par,out=0,step=1.18):
    n=int(2*math.pi*r/(s*step)); pipe([((r*math.cos(a),r*math.sin(a),z),(-math.sin(a),math.cos(a),0),(math.cos(a)*out,math.sin(a)*out,1-out)) for a in (2*math.pi*i/n for i in range(n))],s,m,par)
def swags(r,z,drop,k,s,m,par,off=0):
    P=[]
    for j in range(k):
        n=max(8,int((2*math.pi*r/k)*1.25/(s*1.1)))
        for i in range(n):
            t=(i+.5)/n; a=2*math.pi*(j+t)/k+off; zz=z-drop*4*t*(1-t); da=2*math.pi/k*r; dz=-drop*4*(1-2*t); e=(math.cos(a),math.sin(a),0)
            P.append(((r*e[0],r*e[1],zz),(-math.sin(a)*da,math.cos(a)*da,dz),e))
    pipe(P,s,m,par)
def cherry(loc,par,r=.0085,m=None,st=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=r,location=loc); o=C.object; smooth(o); o.scale=(1,1,.92); o.data.materials.append(m); o.parent=par
    c=D.curves.new('rabo','CURVE'); c.dimensions='3D'; c.bevel_depth=.0006; s=c.splines.new('BEZIER'); s.bezier_points.add(1); a=random.uniform(0,6.28); s.bezier_points[0].co=(0,0,r*.8); s.bezier_points[0].handle_right=(0,0,r*2.4); s.bezier_points[1].co=(.010*math.cos(a),.010*math.sin(a),r*4); s.bezier_points[1].handle_left=(.002*math.cos(a),.002*math.sin(a),r*3.4); s.bezier_points[0].handle_left=(0,0,0); s.bezier_points[1].handle_right=s.bezier_points[1].co; q=D.objects.new('rabo',c); C.collection.objects.link(q); c.materials.append(st); q.location=loc; q.parent=par
def cake(tiers,x,y,base,pipe1,pipe2,stand,ch,st,rot=0):
    g=D.objects.new('pastel',None); C.collection.objects.link(g); z=.085
    # base de vidrio/porcelana
    R0=tiers[0][0]+.022
    o=lathe([(0,0),(.042,0),(.043,.004),(.022,.010),(.010,.022),(.008,.045),(.012,.062),(.03,.071),(R0,.076),(R0+.003,.080),(R0+.001,.0845),(0,.084)]); link(o,stand); o.parent=g
    for i,(r,h) in enumerate(tiers):
        b=.010; pr=[(0,z),(r,z)]+[(r-b+b*math.cos(a),z+h-b+b*math.sin(a)) for a in (math.pi/2*k/8 for k in range(9))]+[(0,z+h)]
        o=lathe(pr); link(o,base); o.parent=g
        ring(r+.004,z+.007,.0085,pipe1,g,.5); k=max(5,int(2*math.pi*r/.062)); swags(r+.003,z+h-.013,.021,k,.0052,pipe2,g); swags(r+.0045,z+h-.009,.011,k,.0040,pipe1,g)
        ring(r-.006,z+h+.002,.0075,pipe1,g,.0)
        top=i==len(tiers)-1; rr=r-.022 if top else (r+tiers[i+1][0])/2+.004; m=int(2*math.pi*rr/.036)
        for q in range(m): a=2*math.pi*q/m+.2; cherry((rr*math.cos(a),rr*math.sin(a),z+h+.0085),g,m=ch,st=st)
        for q in range(k):
            a=2*math.pi*q/k; bow=(math.cos(a)*(r+.005),math.sin(a)*(r+.005),z+h-.012); pipe([(bow,(-math.sin(a),math.cos(a),.35),(math.cos(a),math.sin(a),0)),(bow,(math.sin(a),-math.cos(a),.35),(math.cos(a),math.sin(a),0))],.0062,pipe1,g)
        z+=h
    g.location=(x,y,0); g.rotation_euler=(0,0,rot); return g,z
