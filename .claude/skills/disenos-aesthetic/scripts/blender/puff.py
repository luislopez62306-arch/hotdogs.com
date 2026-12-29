from kit import *
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, zoom
def mask(ch,font,W=700,H=1500,pad=40):
    f=ImageFont.truetype(X+f'f/{font}.ttf',1000); b=f.getbbox(ch); im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8),0); ImageDraw.Draw(im).text((4-b[0],4-b[1]),ch,font=f,fill=255)
    im=im.resize((W-2*pad,H-2*pad),Image.LANCZOS); o=Image.new('L',(W,H),0); o.paste(im,(pad,pad)); return np.array(o)>127
def inflate(m,it=900):
    "∇²u=-1 dentro de la letra; √u da el perfil de un globo"
    s=4; a=m[::s,::s].astype(float); u=distance_transform_edt(a); M=a>0
    for _ in range(it): u=np.where(M,(np.roll(u,1,0)+np.roll(u,-1,0)+np.roll(u,1,1)+np.roll(u,-1,1)+1)/4,0)
    u=map_coordinates(u,np.meshgrid(np.linspace(0,a.shape[0]-1,m.shape[0]),np.linspace(0,a.shape[1]-1,m.shape[1]),indexing='ij'),order=1); u=np.sqrt(np.maximum(u,0)); return u/u.max()
def surf(name,z,m,w,h,amp,n=520,both=True):
    "malla de la letra a partir de alturas; recorta fuera de la máscara"
    import bmesh
    k=int(n*h/w); d=distance_transform_edt(m)-distance_transform_edt(~m)
    zz=np.where(m,z,-.02*(np.minimum(-d,20)))
    o=grid(name,w,h,n,k,zz,amp); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<-.03*amp],context='VERTS'); bm.to_mesh(o.data); bm.free(); smooth(o); C.collection.objects.link(o)
    if both:
        b=D.objects.new(name+'b',o.data.copy()); b.data.transform(Matrix.Scale(-1,4,(0,0,1))); b.data.flip_normals(); C.collection.objects.link(b); b.parent=o
    return o
def outline(m,w,h,simp=1.2):
    from skimage import measure
