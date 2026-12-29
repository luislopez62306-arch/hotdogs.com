import json,sys,urllib.request,os,concurrent.futures as c
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=60).read()
def dl(u,p):
    os.makedirs(os.path.dirname(p) or '.',exist_ok=True)
    if not os.path.exists(p): open(p,'wb').write(get(u))
ex=c.ThreadPoolExecutor(12)
def model(m,res='2k'):
    f=json.loads(get(f'https://api.polyhaven.com/files/{m}'))['blend']; r=res if res in f else sorted(f)[0]
    b=f[r]['blend']; jobs=[(b['url'],f'models/{m}/{m}.blend')]+[(v['url'],f'models/{m}/{k}') for k,v in b.get('include',{}).items()]
    return jobs
def tex(m,res='2k'):
    f=json.loads(get(f'https://api.polyhaven.com/files/{m}')); out=[]
    for k in ('Diffuse','nor_gl','Rough','Displacement','AO'):
        if k in f: e=f[k][res]; x='jpg' if 'jpg' in e else 'png'; out.append((e[x]['url'],f'tex/{m}/{k}.{x}'))
    return out
def hdri(m,res='2k'):
    f=json.loads(get(f'https://api.polyhaven.com/files/{m}'))['hdri'][res]['hdr']; return [(f['url'],f'hdri/{m}.hdr')]
if __name__=='__main__':
    jobs=[]
    for a in sys.argv[1:]:
        k,n=a.split(':'); 
        try: jobs+={'m':model,'t':tex,'h':hdri}[k](n)
        except Exception as e: print('X',a,e)
    list(ex.map(lambda j:dl(*j),jobs)); print(len(jobs))
