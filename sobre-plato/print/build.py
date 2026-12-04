import json,math,random
S=json.load(open('stickers.json'));random.seed(11)
INK={'r':'#7a2432','g':'#23362b'}
def st(k,cx,cy,scale,rot=0,shadow=True):
    if k=='tree':
        w,h,sil,ink=tree_svg();sc=scale*980/h*.9
        return f'<g transform="translate({cx} {cy}) rotate({rot}) scale({sc}) translate({-w/2} {-h/2})" filter="url(#shs)"><path d="{sil}" fill="#fffdf8" stroke="#fffdf8" stroke-width="26" stroke-linejoin="round"/><g fill="none" stroke="#23362b" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" filter="url(#ink)">{ink}</g></g>'
    d=S[k];w,h=d['w'],d['h']
    return f'''<g transform="translate({cx} {cy}) rotate({rot}) scale({scale}) translate({-w/2} {-h/2})" {'filter="url(#shs)"' if shadow else ''}>
<path d="{d['sil']}" fill="#fffdf8" fill-rule="evenodd" stroke="#f1ece2" stroke-width="2"/><path d="{d['ink']}" fill="{INK[d['color']]}" fill-rule="evenodd" filter="url(#ink)"/></g>'''

def tree_svg():
    rnd=random.Random(5);W,H=230,440;cx=W/2
    out=[]
    def bow(x,y,sc,rot):
        return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.0f}) scale({sc:.2f})"><path d="M0 0 C-8 -11 -19 -8 -17 0 C-15 8 -6 5 0 0 C6 5 15 8 17 0 C19 -8 8 -11 0 0Z M0 0 C-3 8 -8 14 -12 20 M0 0 C3 8 9 14 13 19 M-9 -3 C-11 1 -9 3 -6 3 M9 -3 C11 1 9 3 6 3"/></g>'
    def sq(x,y,L,rot):
        n=max(2,int(L/11));d=f'M{-L/2:.1f} 0'+''.join(f' q5.5 {-7 if i%2==0 else 7} 11 0' for i in range(n))
        return f'<path transform="translate({x:.1f} {y:.1f}) rotate({rot:.0f})" d="{d}"/>'
    y=70;row=0
    while y<H-26:
        half=(y-8)/(H-34)*(W/2-20)
        n=max(1,int(half*2/30))
        xs=[cx-half+ (i+.5)*(half*2/n) for i in range(n)]
        for i,x in enumerate(xs):
            if (i+row)%2==0:out.append(bow(x+rnd.uniform(-5,5),y+rnd.uniform(-4,4),rnd.uniform(.7,.9),rnd.uniform(-25,25)))
            else:out.append(sq(x+rnd.uniform(-4,4),y+rnd.uniform(-4,6),rnd.uniform(24,38),rnd.uniform(-10,10)))
        y+=25;row+=1
    top=f'<g transform="translate({cx} 34) scale(1.25)"><path d="M0 0 C-8 -11 -19 -8 -17 0 C-15 8 -6 5 0 0 C6 5 15 8 17 0 C19 -8 8 -11 0 0Z M0 0 C-3 8 -8 14 -12 20 M0 0 C3 8 9 14 13 19 M0 -12 V-20 M-5 -16 L5 -8 M5 -16 L-5 -8"/></g>'
    sil=f'M{cx} 14 L{W-22} 418 L{W-30} 428 L30 428 L22 418Z'
    ink=''.join(out)+top
    return W,H,sil,ink

def wavy(w,h,N=1600):
    per=2*(w+h);pts=[]
    p=[random.uniform(0,6.28) for _ in range(6)]
    for i in range(N):
        t=i/N*per
        if t<w:x,y,nx,ny=t,0,0,-1
        elif t<w+h:x,y,nx,ny=w,t-w,1,0
        elif t<2*w+h:x,y,nx,ny=w-(t-w-h),h,0,1
        else:x,y,nx,ny=0,h-(t-2*w-h),-1,0
        u=t/per*6.2832
        k=8*math.sin(u*9+p[0])+4*math.sin(u*15+p[1])
        k*=1.0 if ny!=0 else 1.2
        pts.append((x+nx*k,y+ny*k))
    return 'M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in pts)+'Z'
def sparkle(x,y,s,c,kind):
    if kind==0:return f'<path transform="translate({x} {y}) scale({s})" d="M0 -10 L2 -2 L10 0 L2 2 L0 10 L-2 2 L-10 0 L-2 -2Z" fill="{c}"/>'
    return f'<g transform="translate({x} {y}) scale({s})" stroke="{c}" stroke-width="1.8" stroke-linecap="round"><path d="M0 -9V9M-8 -4.5L8 4.5M-8 4.5L8 -4.5"/></g>'
R,G='#b3323d','#2f4a3c'
sp=''.join(sparkle(*a) for a in [(560,640,3.2,R,1),(710,600,2.2,G,0),(790,700,2.4,R,0),(470,720,2.6,G,1),(450,1010,2.6,R,0),(745,1040,2.2,G,1),(690,1270,2.4,R,1),(540,1220,2.2,G,0),(830,1190,2.2,R,0),(640,700,1.6,R,0),(850,950,2,R,1),(400,860,2,R,0)])
W,H,CW,CH=1200,1800,640,1060
card=wavy(CW,CH)
html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Great+Vibes&display=swap" rel="stylesheet">
<style>*{{margin:0}}body{{background:#fff}}.t{{font-family:'Great Vibes',cursive;fill:#6a1f2c}}</style></head><body>
<svg id="p1" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f3f1ee"/><stop offset="1" stop-color="#e4e0db"/></linearGradient>
<linearGradient id="lite" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#b9a47a" stop-opacity=".18"/></linearGradient><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 .5 0 0 0 0 .42 0 0 0 0 .3 0 0 0 .16 0" result="c"/><feComposite in="c" in2="SourceAlpha" operator="in"/></filter>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="10" dy="18" stdDeviation="16" flood-color="#3b2a22" flood-opacity=".28"/></filter>
<filter id="shs" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="3" dy="6" stdDeviation="5" flood-color="#3b2a22" flood-opacity=".35"/></filter>
<filter id="ink"><feTurbulence baseFrequency=".04" numOctaves="2" seed="2" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.5"/></filter>
<filter id="txt"><feTurbulence baseFrequency=".05" numOctaves="2" seed="9" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="1.6"/></filter>
</defs>
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<g transform="translate({(W-CW)/2} {(H-CH)/2}) rotate(0)">
<path d="{card}" fill="#f2ead6" filter="url(#sh)"/><path d="{card}" fill="#f2ead6" filter="url(#grain)"/><path d="{card}" fill="url(#lite)"/>
</g>
<g id="art">
{sp}
<g filter="url(#txt)"><text class="t" x="600" y="850" font-size="200" text-anchor="middle">Merry</text>
<text class="t" x="610" y="1000" font-size="200" text-anchor="middle">Christmas</text>
<text class="t" x="585" y="1180" font-size="108" text-anchor="middle" transform="rotate(-4 585 1180)">Abigail</text></g>
{st('nut',305,565,.56,-5)}
{st('bow',890,545,.56,8)}
{st('disco',600,505,.55,0)}
{st('tree',350,1275,.56,-4)}
{st('ginger',850,1295,.5,6)}
</g></svg>
<svg id="p2" xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{''}</defs><rect width="{W}" height="{H}" fill="#fff"/>
<g>{st('nut',260,380,.7,0)}{st('bow',760,330,.8,0)}{st('ginger',280,900,.8,0)}{st('tree',760,900,.8,0)}{st('disco',270,1380,.8,0)}{st('bow',760,1360,.6,-20)}{st('ginger',560,1550,.4,12)}</g></svg>
</body></html>'''
open('sobre-plato-print.html','w').write(html)
