"""Draws the artwork in src/art. Run from anywhere: python3 tools/art/build_art.py

Every drawing is code, so a new plant is a new function added to PL.
Plants share a 200 x 420 box with the soil line at y=230. `wrap(up, down)`
separates what sways above ground from what stays below it.
Creatures carry three sets of eyes (.asleep, .calm, .awake); CSS shows one.
"""
import bisect, json, math, os, random

INK, SUB, TW, TWL, TWD = '#35251A', '#6B5138', '#B98F5C', '#DCC19A', '#80592F'
GREEN, GDK = '#55803A', '#456C2D'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'art')
f=lambda x:('%.1f'%x).rstrip('0').rstrip('.')

def curve(pts,step=3):
    P=[pts[0]]+pts+[pts[-1]]; out=[]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1],P[i],P[i+1],P[i+2]
        n=max(6,int(math.dist(b,c)/step))
        for k in range(n):
            t=k/n
            out.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(3*b[j]-a[j]-3*c[j]+d[j])*t**3) for j in (0,1)))
    out.append(pts[-1]); return out
class Path:
    def __init__(s,pts):
        s.p=curve(pts); s.L=[0]
        for a,b in zip(s.p,s.p[1:]): s.L.append(s.L[-1]+math.dist(a,b))
        s.len=s.L[-1]
    def at(s,d):
        d=max(0,min(s.len-.01,d)); i=max(1,bisect.bisect_right(s.L,d)); a,b=s.p[i-1],s.p[min(i,len(s.p)-1)]
        g=s.L[i]-s.L[i-1] or 1; t=(d-s.L[i-1])/g; an=math.atan2(b[1]-a[1],b[0]-a[0])
        return a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,an
    def d(s,every=6): 
        q=s.p[::every]+[s.p[-1]]; return 'M'+' L'.join(f(x)+','+f(y) for x,y in q)
def rope(d,w,extra=''):
    return (f'<g fill="none" stroke-linecap="round" {extra}><path d="{d}" stroke="{TWD}" stroke-width="{f(w+1.4)}"></path>'
            f'<path d="{d}" stroke="{TWL}" stroke-width="{f(w)}"></path>'
            f'<path d="{d}" stroke="{TW}" stroke-width="{f(w)}" stroke-linecap="butt" stroke-dasharray="{f(max(1.4,w*.4))} {f(max(1.8,w*.5))}"></path></g>')
LEFT='M0,0 C-4,-9 -16,-14 -25,-8 C-37,0 -37,20 -29,34 C-21,48 -8,56 3,70 C8,56 25,48 31,33 C37,18 34,-1 23,-8 C14,-13 4,-9 0,0 Z'
RIGHT='M0,0 C-2,22 0,46 3,70 C8,56 25,48 31,33 C37,18 34,-1 23,-8 C14,-13 4,-9 0,0 Z'
VAR=['M-3,6 C-14,4 -24,10 -27,20 C-18,18 -8,20 -3,6 Z M4,30 C14,26 24,28 28,34 C20,40 10,44 4,30 Z',
     'M-1,20 C-12,22 -22,30 -22,38 C-12,38 -4,34 -1,20 Z M2,8 C12,2 22,2 27,8 C20,16 8,18 2,8 Z',
     'M2,14 C14,12 26,16 30,24 C18,26 8,28 2,14 Z M0,42 C-8,40 -15,42 -17,46 C-10,52 -2,54 0,42 Z M-4,4 C-12,0 -20,0 -24,6 C-16,10 -8,10 -4,4 Z']
def leaf(x,y,rot,s,v,flip,op=''):
    return (f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({"%.2f"%(s*flip)} {"%.2f"%s})"{op}>'
      f'<path d="{LEFT}" fill="{GREEN}"></path><path d="{RIGHT}" fill="{GDK}"></path><path d="{VAR[v%3]}" fill="#D6E0B4" opacity=".85"></path>'
      f'<path d="M0,0 C-2,22 0,46 3,66 M-1,16 C-10,14 -19,17 -25,23 M0,32 C-8,31 -15,34 -20,39 M-1,16 C10,12 19,14 26,19 M0,32 C9,29 17,31 23,36" fill="none" stroke="#C3D79C" stroke-width="1.1" stroke-linecap="round"></path></g>')
def fronds(w=300,h=400,seed=3):
    r=random.Random(seed); bx,by=w/2,h; stalk=[];leafl=[]
    for a,l in [(-46,.72),(-30,.9),(-15,1),(-3,.86),(9,1.04),(24,.92),(40,.76)]:
        L=h*.93*l; ar=math.radians(a); ex,ey=bx+math.sin(ar)*L,by-math.cos(ar)*L; cx,cy=bx+math.sin(ar)*L*.28,by-L*.62
        x0=bx+a*.35
        q=lambda t:((1-t)**2*x0+2*(1-t)*t*cx+t*t*ex,(1-t)**2*by+2*(1-t)*t*cy+t*t*ey)
        stalk.append(f'M{f(x0)},{f(by)} Q{f(cx)},{f(cy)} {f(ex)},{f(ey)}')
        for i in range(10):
            t=.3+.7*i/9.5; x,y=q(t); x2,y2=q(min(1,t+.03)); an=math.atan2(y2-y,x2-x)
            for sd in(-1,1):
                pl=(1-t*.72)*58*l*r.uniform(.8,1.15); pa=an+sd*r.uniform(.75,1.05)
                px,py=x+math.cos(pa)*pl,y+math.sin(pa)*pl; stalk.append(f'M{f(x)},{f(y)} L{f(px)},{f(py)}')
                for j in range(5):
                    u=.28+.18*j; jx,jy=x+(px-x)*u,y+(py-y)*u; ll=pl*.3*(1.15-u*.7)
                    for s2 in(-1,1):
                        la=pa+s2*.7; leafl.append(f'M{f(jx)},{f(jy)}l{f(math.cos(la)*ll)},{f(math.sin(la)*ll)}')
                leafl.append(f'M{f(px)},{f(py)}l{f(math.cos(pa)*pl*.16)},{f(math.sin(pa)*pl*.16)}')
    return (f'<g fill="none" stroke-linecap="round"><path d="{" ".join(leafl)}" stroke="{GREEN}" stroke-width="2.5"></path><path d="{" ".join(stalk)}" stroke="{GDK}" stroke-width="1.7"></path></g>')
def root(h,hw,cx,seed=5,ink=TWD,fill=TWL,lines=60,ns=''):
    r=random.Random(seed); N=46
    cr=hw*.62/h
    W=lambda t: hw*((1-(1-min(1,t/cr))**2.4)**.5)*((1-t)**.8*.93+.07*(1-t)**.3)*(1+.018*math.sin(t*41)+.012*math.sin(t*97))
    drift=lambda t: hw*.10*math.sin(t*5.2)*t
    TT=[cr*(i/14)**2 for i in range(14)]+[cr+(1-cr)*i/N for i in range(N+1)]
    Lp=[(cx+drift(t)-W(t),h*t) for t in TT]; Rp=[(cx+drift(t)+W(t),h*t) for t in TT][::-1]
    d='M'+' L'.join(f'{f(x)},{f(y)}' for x,y in Lp+Rp)+' Z'
    m=[];hair=[]
    for i in range(lines):
        t=max(.012,cr*.8)+.92*(i+r.random()*.7)/lines; w=W(t); c=cx+drift(t); y=h*t
        sd=r.choice([-1,1,1]); a=c+sd*w*.97; b=c+sd*w*r.uniform(.15,.72); b2=(a+b)/2
        m.append(f'M{f(a)},{f(y)} Q{f(b2)},{f(y+hw*.05)} {f(b)},{f(y+hw*.03)}')
        if r.random()<.3 and t>.12: 
            q=c+sd*w; hair.append(f'M{f(q)},{f(y)} q{f(sd*hw*.18)},{f(hw*.05)} {f(sd*hw*r.uniform(.25,.5))},{f(hw*r.uniform(.15,.4))}')
    shade='M'+' L'.join(f'{f(x)},{f(y)}' for x,y in Rp)+' L'+' L'.join(f'{f(cx+drift(t)+W(t)*.52)},{f(h*t)}' for t in TT)+' Z'
    return (f'<path d="{d}" fill="{fill}"></path><path d="{shade}" fill="{TW}" opacity=".38"></path><path d="{" ".join(m)}" fill="none" stroke="{ink}" stroke-width="1.5" stroke-linecap="round" {ns}></path>'
            f'<path d="{" ".join(hair)}" fill="none" stroke="{TW}" stroke-width="1.2" stroke-linecap="round" {ns}></path><path d="{d}" fill="none" stroke="{ink}" stroke-width="1.8" stroke-linejoin="round" {ns}></path>')
LG='#8FB05F'; PALE='#C6D8A0'; RT='#CFB186'; RUST='#A3532A'; EMB='#CE8240'; FLM='#EBBE6E'; GY=230
def pt(x,y): return f'{f(x)},{f(y)}'
def P(d,fill='none',st=None,sw=1.5,x=''): return f'<path d="{d}" fill="{fill}"'+(f' stroke="{st}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"' if st else '')+f' {x}></path>'
def blade(x,y,rot,L,W,fill=GREEN,dark=GDK,vein=PALE,side=True):
    a=f'M0,0 C{f(-W)},{f(-L*.25)} {f(-W*.8)},{f(-L*.75)} 0,{f(-L)}'; b=f' C{f(W*.8)},{f(-L*.75)} {f(W)},{f(-L*.25)} 0,0 Z'
    v=f'M0,0 L0,{f(-L*.92)}'
    if side:
        for t in(.25,.45,.65): v+=f' M0,{f(-L*t)} L{f(-W*.55)},{f(-L*(t+.14))} M0,{f(-L*t)} L{f(W*.55)},{f(-L*(t+.14))}'
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)})">'+P(a+b,fill)+P(f'M0,0 L0,{f(-L)}'+b,dark)+P(v,'none',vein,.9)+'</g>'
def roots(x,y,seed,n=5,depth=120,spread=1.1,w=1.8,col=RT):
    r=random.Random(seed); big=[];fine=[]
    for i in range(n):
        a=math.pi/2+(i-(n-1)/2)/max(1,n-1)*spread*2*.8; px,py=x,y; L=depth*r.uniform(.65,1.05); s=[pt(px,py)]; k=9
        for j in range(k):
            a+=r.uniform(-.24,.24)+(math.pi/2-a)*.10; px+=math.cos(a)*L/k; py+=abs(math.sin(a))*L/k+.6; s.append(pt(px,py))
            if j>1 and r.random()<.75:
                b=a+r.choice([-1,1])*r.uniform(.6,1.1); l=L*r.uniform(.08,.2); fine.append(f'M{pt(px,py)} q{pt(math.cos(b)*l*.5,abs(math.sin(b))*l*.3)} {pt(math.cos(b)*l,abs(math.sin(b))*l)}')
        big.append('M'+' L'.join(s))
    return P(' '.join(big),'none',col,w)+P(' '.join(fine),'none',col,.9,'opacity=".8"')
def twinepole(x,y0,y1): return rope(f'M{x},{y0} L{x},{y1}',3.2)
def palm(x,y,rot,s,fill=GREEN,dark=GDK):
    pts=[(0,0),(-14,-3),(-27,-14),(-22,-22),(-31,-35),(-17,-40),(-9,-50),(0,-62),(9,-50),(17,-40),(31,-35),(22,-22),(27,-14),(14,-3)]
    q=lambda l:'M'+' L'.join(pt(*p) for p in l)+' Z'
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({s})">'+P(q(pts),fill,fill,3)+P(q([(0,0)]+[(0,-62)]+pts[8:]),dark,dark,2)+P('M0,0 L0,-54 M0,-6 L-20,-31 M0,-6 L20,-31 M0,-4 L-19,-13 M0,-4 L19,-13','none',PALE,1.1)+'</g>'
def flower(x,y,s=1,c='#E3BC4E'):
    return f'<g transform="translate({f(x)} {f(y)}) scale({s})">'+''.join(f'<ellipse cx="0" cy="-6" rx="3.6" ry="6.4" fill="{c}" transform="rotate({a})"></ellipse>' for a in range(0,360,72))+f'<circle r="2.6" fill="{TWD}"></circle></g>'
def tleaf(x,y,rot,s):  # tomato compound leaf
    o=P('M0,0 L0,-58','none',GDK,2)
    for t,l,w in((-16,20,8),(-34,24,10)): o+=blade(0,t,-62,l,w,side=False)+blade(0,t,62,l,w,side=False)
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({s})">'+o+blade(0,-46,0,32,13)+'</g>'
def ruffle(rot,L,W,fill,dark,seed):
    r=random.Random(seed); N=34; l=[]
    for i in range(N+1):
        t=i/N; an=math.pi*t; w=W*math.sin(an)**.75; yy=-L*(1-math.cos(an))/2
        l.append((-(W*(math.sin(an)**.8))*(1 if t<=1 else 0),yy))
    out=[]
    for sd in(-1,1):
        s=[]
        for i in range(N+1):
            t=i/N; w=W*(math.sin(math.pi*min(1,t*.5+.0)))**.9 if t<1 else W
            y=-L*t*.86; ed=1+(.10 if i%2 else -.05)*min(1,t*2.2)*r.uniform(.7,1.3); s.append((sd*w*ed*.98,y))
        M=12
        for i in range(1,M+1):
            a=math.pi/2*i/M; ed=1+(.09 if i%2 else -.05); s.append((sd*W*math.cos(a)*ed,-L*.86-L*.14*math.sin(a)*ed))
        out.append(s)
    q='M0,0 L'+' L'.join(pt(*p) for p in out[0])+' L'+' L'.join(pt(*p) for p in out[1][::-1])+' Z'
    v=f'M0,0 L0,{f(-L*.9)}'+''.join(f' M0,{f(-L*t)} Q{pt(sd*W*.3,-L*(t+.06))} {pt(sd*W*.62*min(1,t*1.9),-L*(t+.17))}' for t in(.18,.34,.5,.66) for sd in(-1,1))
    return f'<g transform="translate(100 {GY+3}) rotate({f(rot)})">'+P(q,fill,dark,1.1)+P(v,'none','#EEF3D8',1.5)+'</g>'
def wrap(up,down): return f'<g class="grow">{down}<g class="sway">{up}</g></g>'
def lettuce():
    G=[('#6E9A45','#4F7A33'),('#82AC52','#5E8A3C'),('#9BC06A','#6E9A45'),('#B4D184','#82AC52')]
    up=''
    for k,(rots,L,W) in enumerate([((-70,70,-40,40),92,31),((-54,54,-14,14),104,32),((-32,32),92,30),((-13,13),74,27)]):
        for i,a in enumerate(rots): up+=ruffle(a,L,W,*G[k],seed=k*9+i)
    return wrap(up,roots(100,GY,3,6,120)+P(f'M92,{GY} L108,{GY} L103,{GY+16} L97,{GY+16} Z','#E4D3AE'))
def radish():
    up=''
    for a,L,W in((-38,96,17),(34,100,17),(-14,122,18),(13,116,18)):
        o=P(f'M0,0 L0,{f(-L*.5)}','none',"#B5626A",3.4)
        for t in(.3,.42): o+=blade(0,-L*t,-58,15,6,side=False)+blade(0,-L*t,58,15,6,side=False)
        up+=f'<g transform="translate(100 {GY-8}) rotate({a})">{o}{blade(0,-L*.42,0,L*.62,W)}</g>'
    down=P(f'M100,{GY-14} C142,{GY-14} 144,{GY+38} 112,{GY+58} C104,{GY+66} 102,{GY+90} 99,{GY+132} C98,{GY+90} 96,{GY+66} 88,{GY+58} C56,{GY+38} 58,{GY-14} 100,{GY-14} Z','#A9434E')+P(f'M112,{GY+58} C104,{GY+66} 102,{GY+90} 99,{GY+132} C98,{GY+90} 96,{GY+66} 88,{GY+58} C96,{GY+63} 104,{GY+63} 112,{GY+58} Z','#F0E2CF')+P(f'M74,{GY+6} C70,{GY+18} 74,{GY+32} 82,{GY+42}','none','#DB949A',3.5)
    hair=roots(99,GY+84,8,3,60,1.2,1,RT)
    return wrap(up,hair+down)
def cucumber():
    vine='M100,230 C84,196 122,170 102,136 C84,104 118,74 100,38'
    up=twinepole(100,14,GY)+P(vine,'none','#6C8C48',4)
    up+=P('M108,160 C132,150 140,158 136,168 C132,176 124,170 130,164 M95,112 C70,102 62,110 66,120 C70,128 78,122 72,116 M106,70 C128,58 136,64 133,73 C130,80 123,75 128,70','none',LG,1.8)
    up+=palm(101,140,-74,.82)+palm(102,92,70,.86)+palm(98,56,-60,.72)+palm(100,42,12,.62)+palm(104,190,78,.7)
    up+=P('M94,166 L74,172','none','#6C8C48',2.6)+P('M74,170 C62,172 58,186 58,206 C58,222 64,230 71,230 C79,230 85,220 85,204 C86,186 84,170 74,170 Z','#5B8740')+P('M68,178 C64,190 64,206 67,222 M76,178 C78,192 78,208 74,223','none','#A9C67E',1.8)+flower(71,166,.8)+flower(128,120,.95)
    return wrap(up,roots(100,GY,21,6,140))
def tomato():
    up=twinepole(106,40,GY)+P('M100,230 C92,190 110,150 102,110 C98,84 104,64 102,48','none','#5F7F3F',5)
    for a in((99,200,-72,.86),(103,176,66,.92),(104,140,-62,1),(103,116,62,1),(101,82,-48,.86),(102,62,44,.8),(102,50,-4,.7)): up+=tleaf(*a)
    def fr(x,y,r,c,d): return P(f'M{x},{y-r*.9} C{x+r*1.2},{y-r*1.1} {x+r*1.25},{y+r} {x},{y+r} C{x-r*1.25},{y+r} {x-r*1.2},{y-r*1.1} {x},{y-r*.9} Z',c)+P(f'M{f(x-r*.55)},{f(y-r*.3)} C{f(x-r*.7)},{y} {f(x-r*.6)},{f(y+r*.3)} {f(x-r*.42)},{f(y+r*.5)}','none',d,2.2)+P(f'M{x},{f(y-r*.85)} l-9,-3 M{x},{f(y-r*.85)} l9,-3 M{x},{f(y-r*.85)} l-6,5 M{x},{f(y-r*.85)} l6,5 M{x},{f(y-r*.85)} l0,-8','none',GDK,2.6)
    up+=P('M102,150 C120,150 128,156 132,164 M100,176 C84,176 74,182 72,190','none','#5F7F3F',2.6)
    up+=fr(134,178,17,'#B5482C','#DB8A66')+fr(70,204,19,'#B5482C','#DB8A66')+fr(152,152,10,'#C98A3C','#EBC98A')+flower(60,120,.8)
    return wrap(up,roots(100,GY,31,7,150,1.25))
def carrot():
    c=root(150,25,30,lines=26,ink='#8C4A1E',fill='#D08040').replace(TW,'#A95C28')
    return wrap(f'<g transform="translate(14 32) scale(.573 .5)">{fronds(300,400)}</g>',f'<g transform="translate(70 {GY-6})">{c}</g>')
def trif(x,y,rot,s): return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({s})">'+P('M0,0 L0,-26','none','#6C8C48',2.4)+blade(0,-22,-72,40,17)+blade(0,-22,72,40,17)+blade(0,-26,0,46,19)+'</g>'
def bean():
    up=twinepole(100,14,GY)+P('M100,230 C78,208 122,190 100,164 C78,140 122,118 100,92 C80,70 118,54 100,28','none','#6C8C48',3.8)
    for a in((92,204,-78,.82),(108,180,70,.86),(90,142,-70,.95),(108,118,72,.95),(92,76,-62,.84),(104,44,46,.7),(100,32,-20,.55)): up+=trif(*a)
    def pod(x,y,r,c): return f'<g transform="translate({x} {y}) rotate({r})">'+P('M0,0 C-9,12 -8,44 2,60 C10,44 9,12 0,0 Z',c,GDK,1)+''.join(f'<ellipse cx="0.5" cy="{q}" rx="4.4" ry="5.2" fill="{INK}"></ellipse>' for q in(15,28,41))+'</g>'
    up+=pod(118,142,-10,'#A9C67E')+pod(130,146,-24,'#A9C67E')+pod(74,170,14,'#A9C67E')+flower(76,104,.7,'#EFE3EE')
    r=random.Random(4); nod=''.join(f'<circle cx="{f(100+r.uniform(-46,46)*(.4+q/9))}" cy="{f(GY+22+q*11)}" r="{f(r.uniform(3,5))}" fill="#D09A92"></circle>' for q in range(9))
    return wrap(up,roots(100,GY,44,7,140,1.2)+nod)
def corn():
    up=P('M100,232 L101,52','none','#7C9E50',9)+P('M96,206 h9 M96,172 h9 M97,138 h8 M97,104 h8','none',GDK,1.6)
    def lf(y,s,L,h,c): return P(f'M100,{y} C{100+s*L*.35},{y-h} {100+s*L*.8},{y-h*.9} {100+s*L},{y+12} C{100+s*L*.72},{y-h*.45} {100+s*L*.35},{f(y-h*.42)} 100,{y+13} Z',c)+P(f'M101,{y+6} C{100+s*L*.35},{f(y-h*.7)} {100+s*L*.74},{f(y-h*.68)} {100+s*L*.97},{y+8}','none',PALE,1)
    up+=lf(190,-1,80,46,GDK)+lf(160,1,88,56,GREEN)+lf(122,-1,86,60,GREEN)+lf(92,1,78,54,GDK)+lf(74,-1,58,46,GREEN)
    up+=P('M101,56 L101,14 M101,46 L84,20 M101,46 L118,20 M101,40 L92,12 M101,40 L111,12','none',TW,2.6)
    ear='<g transform="translate(108 166) rotate(17)">'+P('M0,8 C-15,-4 -14,-46 0,-64 C14,-46 15,-4 0,8 Z','#DDAF45')+''.join(f'<circle cx="{x}" cy="{y}" r="2.7" fill="#F0CE78"></circle>' for y in range(-50,0,7) for x in(-6,0,6))+P('M0,12 C-19,2 -20,-26 -12,-40 C-10,-20 -4,-6 0,0 C4,-6 12,-20 13,-36 C20,-22 18,2 0,12 Z',LG,GDK,1)+P('M0,-62 C-4,-74 -12,-76 -14,-86 M0,-62 C2,-76 -2,-80 2,-90 M0,-62 C6,-72 12,-72 15,-82','none',TWD,1.6)+'</g>'
    prop=P('M100,214 C90,222 86,232 80,250 M100,214 C110,222 114,232 121,250 M100,218 C96,226 94,236 92,252 M100,218 C105,226 107,236 109,252','none',RT,3)
    return wrap(up+ear,roots(100,GY,52,9,155,1.35)+prop)
def pepper():
    up=P('M100,232 C100,200 98,180 100,156 M100,160 C88,136 78,124 70,104 M100,160 C112,136 122,126 132,104 M100,156 L100,96','none','#5F7F3F',5)
    for a in((70,108,-70,50,20),(72,106,-20,54,20),(132,106,66,52,20),(130,106,18,54,20),(100,100,-12,58,21),(100,112,34,44,17),(92,142,-78,48,18),(110,142,80,48,18),(99,186,-74,38,14),(101,186,76,38,14)): up+=blade(*a)
    def pp(x,y,c,h): return P(f'M{x},{y-12} C{x+2},{y-6} {x},{y-4} {x},{y}','none','#5F7F3F',4)+P(f'M{x},{y} C{x+9},{y-7} {x+25},{y-3} {x+22},{y+20} C{x+21},{y+38} {x+12},{y+50} {x+6},{y+46} C{x+2},{y+51} {x-3},{y+51} {x-6},{y+46} C{x-13},{y+50} {x-21},{y+38} {x-22},{y+20} C{x-25},{y-3} {x-9},{y-7} {x},{y} Z',c)+P(f'M{x-13},{y+8} C{x-16},{y+18} {x-14},{y+28} {x-10},{y+36} M{x+6},{y+4} C{x+10},{y+18} {x+9},{y+32} {x+6},{y+44}','none',h,2.4)
    up+=pp(72,150,'#B4402B','#DE8567')+pp(134,142,'#5F8A40','#A9C67E')
    return wrap(up,roots(100,GY,61,7,130,1.2))
def onion():
    up=''
    for a,L in((-30,128),(28,134),(-15,168),(13,176),(-2,190)): 
        up+=f'<g transform="translate(100 {GY-14}) rotate({a})">'+P(f'M-6,0 C-8,{f(-L*.4)} -5,{f(-L*.8)} 0,{-L} C5,{f(-L*.8)} 8,{f(-L*.4)} 6,0 Z','#6F9A4A')+P(f'M0,0 C2,{f(-L*.4)} 1,{f(-L*.8)} 0,{-L} C5,{f(-L*.8)} 8,{f(-L*.4)} 6,0 Z',GDK)+'</g>'
    b=f'M100,{GY-26} C108,{GY-12} 148,{GY-6} 146,{GY+30} C144,{GY+58} 116,{GY+68} 100,{GY+68} C84,{GY+68} 56,{GY+58} 54,{GY+30} C52,{GY-6} 92,{GY-12} 100,{GY-26} Z'
    down=roots(100,GY+66,71,9,80,1.5,1.4)+P(b,'#D3A35C')+P(f'M100,{GY-22} C122,{GY-4} 134,{GY+40} 104,{GY+66} C116,{GY+68} 144,{GY+58} 146,{GY+30} C148,{GY-6} 108,{GY-12} 100,{GY-22} Z','#B98343','none',0)+P(f'M100,{GY-18} C76,{GY-2} 64,{GY+36} 92,{GY+66} M100,{GY-18} C90,{GY+4} 86,{GY+44} 99,{GY+67} M100,{GY-18} C112,{GY+4} 116,{GY+44} 101,{GY+67} M100,{GY-18} C126,{GY-2} 138,{GY+36} 109,{GY+66}','none','#8F5F2C',1.3)+P(f'M72,{GY+8} C66,{GY+20} 68,{GY+36} 74,{GY+46}','none','#F1DBAA',3.6)
    return wrap(up,down)
def cilantro():
    r=random.Random(9); up=''
    def fan(x,y,rot,s): return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(s)})">'+P('M0,0 C-6,-4 -17,-8 -18,-17 C-14,-16 -13,-19 -13,-23 C-8,-20 -6,-25 -5,-30 C-2,-26 2,-26 5,-30 C6,-25 8,-20 13,-23 C13,-19 14,-16 18,-17 C17,-8 6,-4 0,0 Z',GREEN if r.random()<.6 else '#6E9A45')+P('M0,0 L0,-22 M0,-4 L-10,-15 M0,-4 L10,-15','none',PALE,.9)+'</g>'
    for a,L in((-44,104),(-26,134),(-9,160),(9,150),(27,136),(45,100)):
        ar=math.radians(a); ex,ey=100+math.sin(ar)*L,GY-math.cos(ar)*L; cx,cy=100+math.sin(ar)*L*.25,GY-L*.55
        up+=P(f'M100,{GY} Q{pt(cx,cy)} {pt(ex,ey)}','none','#6C8C48',2.4)
        q=lambda t:((1-t)**2*100+2*(1-t)*t*cx+t*t*ex,(1-t)**2*GY+2*(1-t)*t*cy+t*t*ey)
        for t in(.52,.74):
            x,y=q(t)
            for sd in(-1,1):
                x2,y2=x+math.cos(ar)*sd*17,y-11; up+=P(f'M{pt(x,y)} L{pt(x2,y2)}','none','#6C8C48',1.6)+fan(x2,y2,a+sd*48,.86)
        up+=fan(ex,ey+2,a,1.12)
    return wrap(up,roots(100,GY+10,82,4,110,.9,1.2)+P(f'M95,{GY} C96,{GY+30} 99,{GY+80} 101,{GY+128} C103,{GY+80} 105,{GY+30} 105,{GY} Z','#D9C197'))
def avocado():
    up=P('M100,236 C97,190 104,150 100,96 M101,150 C112,136 126,132 138,128 M100,130 C88,118 78,116 66,112','none','#7C5B38',5.4)
    for a in((100,100,-8,74,17),(100,102,-44,68,17),(100,102,36,72,17),(68,113,-88,54,15),(70,112,-34,56,15),(136,129,84,52,15),(134,129,28,58,15),(101,112,74,50,14),(99,116,-104,44,13)): up+=blade(*a)
    def fr(x,y,s): return f'<g transform="translate({x} {y}) scale({s})">'+P('M0,-10 L0,2','none','#5F7F3F',3)+P('M0,0 C10,2 12,16 17,28 C24,46 12,60 0,60 C-12,60 -24,46 -17,28 C-12,16 -10,2 0,0 Z','#40592C')+P('M-9,20 C-15,32 -15,42 -9,50','none','#86A35E',2.8)+'</g>'
    up+=fr(70,136,.92)+fr(134,146,.98)
    pit=P(f'M100,{GY+2} C126,{GY+6} 128,{GY+46} 100,{GY+52} C72,{GY+46} 74,{GY+6} 100,{GY+2} Z','#8B5A33')+P(f'M100,{GY+2} C93,{GY+18} 107,{GY+34} 100,{GY+52}','none','#E4CDA0',3)+P(f'M84,{GY+16} C80,{GY+26} 82,{GY+34} 87,{GY+40}','none','#BE8B58',2.6)
    return wrap(up,roots(100,GY+48,91,5,105,1,2)+pit)
PL=dict(lettuce=lettuce,radish=radish,cucumber=cucumber,tomato=tomato,carrot=carrot,bean=bean,corn=corn,pepper=pepper,onion=onion,cilantro=cilantro,avocado=avocado)
def eyes(b,pts,r,ink=INK,up=False):
    o=f'<g class="asleep">'+P(' '.join(f'M{f(x-r*1.15)},{f(y)} Q{f(x)},{f(y+r*1.1)} {f(x+r*1.15)},{f(y)}' for x,y in pts),'none',ink,2.6)+'</g>'
    o+=f'<g class="calm">'+''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r*.72)}" fill="{ink}"></circle><circle cx="{f(x+r*.24)}" cy="{f(y-r*.24)}" r="{f(r*.24)}" fill="#fff"></circle>' for x,y in pts)+'</g>'
    o+=f'<g class="awake">'+''.join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r*1.3)}" fill="#fff" stroke="{ink}" stroke-width="2"></circle><circle cx="{f(x)}" cy="{f(y)}" r="{f(r*.66)}" fill="{ink}"></circle>' for x,y in pts)+'</g>'
    return o
def svgc(b,body,label): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 210" aria-hidden="true"><g class="breathe">{body}</g></svg>'
def vata(b='cv'):
    strands=''.join(P(d,'none',c,w) for d,c,w in[
     ('M86,116 C58,112 40,86 14,92 C-4,97 0,118 14,114 C24,111 18,102 12,105',TW,4),('M86,124 C56,130 44,108 22,124 C6,136 14,152 26,146 C34,141 27,134 22,138',TWD,2.6),('M90,130 C66,146 50,136 34,152 C22,164 32,178 42,171',TW,3),('M90,110 C66,96 60,72 38,64 C24,60 18,74 28,78',TWL,4)])
    gust=f'<g class="awake">'+P('M10,44 C40,26 76,34 92,24 M150,186 C172,192 196,182 210,190 M-8,176 C14,166 30,190 58,184','none',TW,2.4)+''.join(f'<g transform="translate({x} {y}) rotate({r})">'+P('M0,0 L0,14 M0,0 L-7,-6 M0,0 L0,-9 M0,0 L7,-6 M0,0 L-9,0 M0,0 L9,0','none',TWD,1.3)+'</g>' for x,y,r in((52,16,20),(206,30,-24),(206,140,30)))+'</g>'
    body=P('M84,118 C84,82 118,66 142,72 C168,78 178,104 164,128 C150,152 106,154 84,118 Z','#F3E8D3',TWD,2.2)
    wing=P('M96,112 C108,92 138,92 150,110 C140,112 142,120 132,122 C126,128 120,126 114,132 C104,132 96,124 96,112 Z',TWL,TWD,1.8)+P('M106,112 C116,104 128,104 138,108 M108,120 C116,114 124,114 130,116','none',TWD,1.4)
    head=P('M134,74 C132,46 164,36 180,54 C190,66 184,86 168,90 C152,94 138,88 134,74 Z','#F3E8D3',TWD,2.2)+P('M183,62 L206,68 L183,75 Z',TW,TWD,1.6)+P('M152,46 C144,28 156,14 168,22 C174,28 164,34 162,28 M160,43 C164,30 178,24 184,34','none',TWD,2.4)
    legs=P('M122,146 L120,184 M120,184 l-9,5 M120,184 l10,5 M120,184 l1,7 M142,143 C146,156 138,164 146,172 l9,1 M146,172 l4,8','none',TWD,2.4)
    return svgc(b,strands+gust+legs+body+wing+head+eyes(b,[(166,64)],6.4),'Vata, a bird made of loose twine and wind')
def pitta(b='cp'):
    def flame(c,s): return f'<g transform="translate(100 184) rotate(-24) scale({f(s)})">'+P('M0,0 C-42,-6 -52,-46 -34,-74 C-32,-60 -24,-58 -22,-64 C-30,-92 -8,-104 -2,-128 C6,-108 26,-96 22,-68 C30,-70 30,-78 30,-84 C46,-60 38,-8 0,0 Z',c)+'</g>'
    tail=f'<g class="tail"><g class="flicker">'+flame(RUST,1)+flame(EMB,.74)+flame(FLM,.44)+'</g></g>'
    sparks=f'<g class="awake">'+''.join(P(f'M{x},{y} c-5,-6 -3,-12 1,-17 c5,6 6,12 -1,17 Z',c) for x,y,c in((22,52,EMB),(92,34,EMB),(8,96,RUST),(196,44,EMB),(108,58,FLM)))+'</g>'
    body=P('M98,190 C84,150 100,112 134,108 C166,110 182,150 172,190 Z',RUST)+P('M120,190 C114,160 122,134 138,130 C154,136 160,162 154,190 Z','#F3E1C2')+P('M112,190 C110,182 118,178 124,182 L126,190 Z M148,190 C148,182 156,178 162,182 L164,190 Z','#6E3318')
    head=P('M100,42 L108,84 L132,68 Z M172,42 L164,84 L140,68 Z',RUST)+P('M106,54 L112,80 L124,70 Z M166,54 L160,80 L148,70 Z','#6E3318')+P('M98,92 C98,66 118,60 136,60 C154,60 174,66 174,92 C172,108 152,116 142,130 C139,134 133,134 130,130 C120,116 100,108 98,92 Z',RUST)+P('M98,92 C112,92 126,102 136,130 C146,102 160,92 174,92 C172,108 152,116 142,130 C139,134 133,134 130,130 C120,116 100,108 98,92 Z','#F3E1C2')+P('M136,60 C130,70 132,80 136,86 C140,80 142,70 136,60 Z',FLM)+P('M130,124 C132,121 140,121 142,124 C141,129 138,131 136,131 C134,131 131,129 130,124 Z',INK)
    return svgc(b,tail+sparks+body+head+eyes(b,[(117,94),(155,94)],6),'Pitta, a fox with a tail of flame')
def kapha(b='ck'):
    pool=f'<ellipse cx="110" cy="190" rx="104" ry="11" fill="#C9D8CC"></ellipse>'+P('M26,189 h32 M150,194 h40','none','#8FA89A',1.8)
    legs=P('M58,160 C54,176 54,184 58,189 L82,189 C86,180 84,168 82,160 Z M126,160 C124,176 124,184 128,189 L152,189 C156,180 154,168 150,160 Z','#8A6B45',TWD,1.6)+P('M30,164 C18,166 10,172 6,180 C18,180 28,176 38,170 Z','#8A6B45')
    head=P('M146,150 C152,126 160,112 180,108 C202,104 216,118 214,134 C212,150 196,154 184,154 C174,166 158,170 146,166 Z','#A68557',TWD,1.8)+P('M192,143 C198,147 206,146 211,141','none',INK,2.2)
    shell=P('M24,166 C18,104 58,68 96,68 C138,68 166,108 160,166 C120,176 62,176 24,166 Z',"#6B4A2E",INK,2)+P('M30,146 C70,136 116,136 158,146 M40,120 C74,110 114,110 148,120 M96,70 C92,100 92,140 94,170 M62,84 C54,110 52,140 56,170 M130,86 C136,112 138,140 134,168','none','#A07A4E',1.8)
    moss=P('M42,104 C48,78 74,64 96,64 C118,64 142,80 148,104 C140,98 136,106 128,99 C122,94 116,104 108,97 C100,92 94,103 86,97 C78,92 72,104 64,98 C56,94 50,104 42,104 Z',GREEN)+P('M52,94 C62,78 78,70 96,70','none',LG,2.4)
    fern=blade(96,68,-6,34,7,side=False)+blade(92,69,-42,26,6,side=False)+blade(100,69,34,28,6,side=False)+blade(74,74,-26,17,5,side=False)+blade(122,76,24,18,5,side=False)
    drops=f'<g class="awake">'+''.join(P(f'M{x},{y} c-6,8 -5,14 0,14 c5,0 6,-6 0,-14 Z','#9DB8AB') for x,y in((18,112),(40,60),(168,82),(6,140),(150,58)))+P('M10,204 h48 M96,206 h70 M184,203 h26','none','#8FA89A',2.4)+'</g>'
    return svgc(b,pool+legs+head+shell+moss+fern+drops+eyes(b,[(192,127)],6),'Kapha, a tortoise carrying a mossy hill above a pool')
CR=dict(V=vata,P=pitta,K=kapha)

def seedling():
    """stands in for any plant that has no drawing yet"""
    up=P('M100,232 C98,205 104,180 100,150','none','#6C8C48',5)+blade(101,176,-66,48,17)+blade(101,170,64,52,18)+blade(100,154,-14,44,15)+blade(100,154,20,36,12)
    return wrap(up,roots(100,GY,101,5,110)+P(f'M88,{GY+2} C92,{GY-6} 108,{GY-6} 112,{GY+2} C110,{GY+13} 90,{GY+13} 88,{GY+2} Z','#B98F5C',TWD,1.2))
PL['seedling']=seedling

def garlic():
    up=''
    for a,L in((-44,96),(40,104),(-26,136),(24,142),(-9,160),(8,150)):
        up+=blade(100,GY-10,a,L,7.5,'#6F9A4A',GDK,side=False)
    up+=P(f'M100,{GY-20} C99,150 102,104 106,74 C110,50 134,46 134,66 C134,82 112,82 114,64','none','#7FA558',4)+P('M114,64 C108,56 110,46 116,40 C121,48 121,57 114,64 Z','#E6D9C6',TWD,1.2)
    bulb=f'M100,{GY-22} C106,{GY-8} 142,{GY-2} 142,{GY+28} C142,{GY+50} 120,{GY+58} 100,{GY+58} C80,{GY+58} 58,{GY+50} 58,{GY+28} C58,{GY-2} 94,{GY-8} 100,{GY-22} Z'
    down=roots(100,GY+57,111,9,74,1.5,1.3)+P(bulb,'#F4ECDF')+P(f'M100,{GY-20} C120,{GY} 132,{GY+34} 112,{GY+58} C130,{GY+56} 142,{GY+48} 142,{GY+28} C142,{GY-2} 106,{GY-8} 100,{GY-20} Z','#E2D2C6')
    down+=P(f'M100,{GY-18} C84,{GY+4} 80,{GY+40} 90,{GY+58} M100,{GY-18} C116,{GY+4} 120,{GY+40} 110,{GY+58} M97,{GY-12} C70,{GY+2} 62,{GY+30} 72,{GY+52} M103,{GY-12} C130,{GY+2} 138,{GY+30} 128,{GY+52}','none','#A98A93',1.4)
    down+=P(f'M99,{GY-4} C94,{GY+14} 94,{GY+36} 98,{GY+50} M74,{GY+12} C70,{GY+24} 72,{GY+36} 76,{GY+44} M124,{GY+12} C128,{GY+24} 128,{GY+34} 124,{GY+42}','none','#C9A9B2',2.6)
    return wrap(up,down)
def spud(x,y,rx,ry,rot,c='#B98B55',d='#8A6238'):
    return f'<g transform="translate({x} {y}) rotate({rot})">'+P(f'M{-rx},0 C{-rx},{f(-ry*1.1)} {f(-rx*.4)},{-ry} {f(rx*.1)},{f(-ry*.95)} C{f(rx*.8)},{f(-ry*.9)} {rx},{f(-ry*.4)} {rx},{f(ry*.1)} C{rx},{f(ry*.9)} {f(rx*.3)},{ry} {f(-rx*.2)},{ry} C{f(-rx*.8)},{ry} {-rx},{f(ry*.6)} {-rx},0 Z',c,d,1.6)+P(f'M{f(-rx*.5)},{f(-ry*.35)} q4,-4 8,0 M{f(rx*.25)},{f(-ry*.1)} q4,-4 8,0 M{f(-rx*.2)},{f(ry*.45)} q4,-4 8,0 M{f(rx*.45)},{f(ry*.45)} q3,-3 6,0','none',d,1.8)+P(f'M{f(-rx*.7)},{f(-ry*.3)} C{f(-rx*.55)},{f(-ry*.7)} {f(-rx*.2)},{f(-ry*.75)} {f(rx*.1)},{f(-ry*.72)}','none','#DDB987',2.4)+'</g>'
def potato():
    up=P('M100,232 C98,196 92,164 84,136 M100,232 C102,190 110,158 122,128 M100,232 L101,118 M100,210 C80,196 66,190 54,184 M100,206 C120,194 136,188 150,184','none','#6C8C48',4.6)
    for a in((84,140,-34,.92),(122,132,30,.96),(101,124,-2,1.02),(56,186,-70,.8),(148,186,70,.82),(92,172,-58,.74),(110,168,56,.76)): up+=tleaf(*a)
    for x,y in((70,86),(84,72),(132,74)): up+=f'<g transform="translate({x} {y})">'+''.join(f'<ellipse cy="-6.5" rx="4.6" ry="7" fill="#F3ECF1" stroke="#B9A3B6" stroke-width=".8" transform="rotate({q})"></ellipse>' for q in range(0,360,72))+'<circle r="3" fill="#E3BC4E"></circle></g>'
    down=roots(100,GY,121,5,118,1.1,1.4)+P(f'M100,{GY+8} C84,{GY+26} 66,{GY+30} 52,{GY+46} M100,{GY+8} C118,{GY+22} 134,{GY+30} 148,{GY+42} M100,{GY+12} C96,{GY+42} 92,{GY+58} 88,{GY+80} M100,{GY+12} C108,{GY+48} 122,{GY+66} 132,{GY+92}','none',RT,3)
    return wrap(up,down+spud(46,GY+58,25,18,-14)+spud(154,GY+54,24,18,18)+spud(86,GY+98,27,20,8)+spud(136,GY+108,20,15,-20)+spud(104,GY+44,14,11,10))
def heart(x,y,rot,s,c=GREEN,d=GDK):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({s})">'+P('M0,0 C-6,10 -26,10 -28,-8 C-29,-28 -10,-40 0,-56 C10,-40 29,-28 28,-8 C26,10 6,10 0,0 Z',c)+P('M0,0 L0,-56 C10,-40 29,-28 28,-8 C26,10 6,10 0,0 Z',d)+P('M0,0 L0,-46 M0,-4 L-17,-12 M0,-4 L17,-12 M0,-16 L-13,-28 M0,-16 L13,-28','none','#B98AA0',1.3)+'</g>'
def sweet_potato():
    up=P('M100,230 C94,196 60,204 40,180 C26,162 34,140 20,122 M100,230 C108,190 142,204 158,176 C170,156 160,138 178,118 M100,230 C98,196 108,172 100,142','none','#7C6A4C',4)
    up+=P('M40,180 L36,158 M66,200 L62,176 M158,176 L166,156 M132,200 L138,176 M100,172 L86,152 M102,160 L120,142 M100,142 L100,126 M22,124 L16,110 M176,120 L184,106','none','#7C6A4C',2.4)
    for a in((36,162,-24,.8),(62,180,-8,.86),(166,160,22,.8),(138,180,10,.86),(86,154,-40,.82),(120,144,40,.84),(100,128,2,.92),(16,114,-24,.6),(184,110,26,.6)): up+=heart(*a)
    up+='<g transform="translate(118 196)">'+P('M0,10 L-3,0 C-16,-2 -19,-14 -12,-20 C-6,-26 6,-26 12,-20 C19,-14 16,-2 3,0 Z','#EBDDE8','#B48CA8',1.2)+P('M0,-4 L-8,-17 M0,-4 L8,-17 M0,-4 L0,-21','none','#B48CA8',1.2)+'<circle cy="-9" r="4.5" fill="#9A5F86"></circle></g>'
    def tuber(x,y,rot,L,W): return f'<g transform="translate({x} {y}) rotate({rot})">'+P(f'M0,-8 C{W*.5},{L*.06} {W},{L*.22} {W},{L*.46} C{W},{L*.76} {W*.4},{L*.86} 0,{L*1.16} C{-W*.4},{L*.86} {-W},{L*.76} {-W},{L*.46} C{-W},{L*.22} {-W*.5},{L*.06} 0,-8 Z','#B9643A','#7E3F22',1.6)+P(f'M{-W*.55},{L*.3} C{-W*.7},{L*.45} {-W*.6},{L*.62} {-W*.4},{L*.74}','none','#E09A6C',3)+P(f'M{W*.1},{L*.3} h{W*.5} M{-W*.2},{L*.56} h{W*.5} M{W*.2},{L*.72} h{W*.4}','none','#7E3F22',1.3)+'</g>'
    return wrap(up,roots(100,GY,131,5,100,1.2,1.4)+tuber(84,GY+14,26,88,18)+tuber(118,GY+14,-24,92,19)+tuber(101,GY+20,-2,112,21))
def broccoli():
    up=''
    for a,L,W in((-74,92,24),(74,92,24),(-48,112,26),(48,112,26)):
        up+=f'<g transform="translate(100 {GY-14}) rotate({a})">'+blade(0,0,0,L,W,'#6B8F6A','#557A57','#D3E2C8')+'</g>'
    up+=P(f'M88,{GY+2} C90,190 88,164 86,142 L114,142 C112,164 110,190 112,{GY+2} Z','#A9C67E','#6E9A45',1.4)+P('M94,158 C84,144 72,136 62,130 M106,158 C116,144 128,136 138,130 M100,158 L100,120 M97,158 C92,142 84,128 80,118 M103,158 C108,142 116,128 120,118','none','#A9C67E',11)
    r=random.Random(5); D=[(62,122,20),(138,122,20),(78,104,23),(122,104,23),(100,96,26),(88,124,20),(112,124,20),(100,114,22)]
    for i,(x,y,q) in enumerate(D):
        up+=f'<circle cx="{x}" cy="{y}" r="{q}" fill="{["#4C7A45","#55854C","#5F9156"][i%3]}"></circle>'
        up+=''.join(f'<circle cx="{f(x+math.cos(t)*q*k)}" cy="{f(y+math.sin(t)*q*k)}" r="{f(r.uniform(2.2,3.6))}" fill="{r.choice(["#77A765","#3F6A3B","#8DB978"])}"></circle>' for t,k in((r.uniform(0,6.28),r.uniform(.1,.95)) for _ in range(20)))
    return wrap(up,roots(100,GY,141,7,125,1.25))
def curl(rot,L,W,fill,dark,seed):
    """a kale leaf: a pale rib with a tightly ruffled edge"""
    r=random.Random(seed); N=30; side=lambda sd:[(sd*(W*max(0,math.sin(math.pi*(.12+.88*i/N)))**.7*(1.12 if i%2 else .8)*r.uniform(.92,1.08)),-L*(.2+.8*i/N)-(4 if i%2 else 0)) for i in range(N+1)]
    a,b=side(-1),side(1)
    return f'<g transform="translate(100 {GY-4}) rotate({rot})">'+P('M0,'+f(-L*.16)+' L'+' L'.join(pt(*q) for q in a)+' L'+' L'.join(pt(*q) for q in b[::-1])+' Z',fill,dark,1.6)+P(f'M0,2 L0,{f(-L*.92)}'+''.join(f' M0,{f(-L*t)} L{f(k*W*.62)},{f(-L*(t+.14))}' for t in(.3,.44,.58,.72) for k in(-1,1)),'none','#C9DDBB',1.7)+P(f'M0,4 L0,{f(-L*.5)}','none','#C9DDBB',4)+'</g>'
def kale():
    up=''
    for k,(a,L,W) in enumerate([(-66,118,24),(66,118,24),(-44,148,27),(44,148,27),(-22,172,27),(22,172,27),(0,180,27)]): up+=curl(a,L,W,*[('#446B4E','#2F5239'),('#4F7A58','#37603F'),('#5C8A62','#3F6B47')][k%3 if k<6 else 2],seed=k+3)
    return wrap(up,P(f'M92,{GY-6} L108,{GY-6} L104,{GY+20} L96,{GY+20} Z','#B9C79A')+roots(100,GY+8,151,7,128,1.2))
def spinach():
    up=''
    for a,L in((-78,86),(78,86),(-56,108),(56,108),(-34,122),(34,122),(-13,132),(12,128)):
        up+=f'<g transform="translate(100 {GY-2}) rotate({a})">'+P(f'M0,0 L0,{f(-L*.5)}','none','#86AD5C',4)+P(f'M0,{f(-L*.42)} C-8,{f(-L*.36)} -22,{f(-L*.40)} -23,{f(-L*.56)} C-24,{f(-L*.78)} -9,{f(-L*.92)} 0,{-L} C9,{f(-L*.92)} 24,{f(-L*.78)} 23,{f(-L*.56)} C22,{f(-L*.40)} 8,{f(-L*.36)} 0,{f(-L*.42)} Z','#4F8A3E','#386A2C',1.2)+P(f'M0,{f(-L*.42)} L0,{f(-L*.93)} M0,{f(-L*.5)} L-13,{f(-L*.62)} M0,{f(-L*.5)} L13,{f(-L*.62)} M0,{f(-L*.66)} L-11,{f(-L*.78)} M0,{f(-L*.66)} L11,{f(-L*.78)}','none','#B7D693',1.4)+'</g>'
    return wrap(up,roots(100,GY+16,161,5,100,1,1.3)+P(f'M91,{GY-4} C92,{GY+20} 97,{GY+66} 100,{GY+112} C103,{GY+66} 108,{GY+20} 109,{GY-4} Z','#D9A3A8')+P(f'M95,{GY+34} C97,{GY+66} 99,{GY+90} 100,{GY+112} C101,{GY+90} 103,{GY+66} 105,{GY+34} Z','#E9D9C0'))
def beet():
    up=''
    for a,L,W in((-46,108,18),(44,112,18),(-24,140,20),(23,136,20),(0,150,21)):
        up+=f'<g transform="translate(100 {GY-10}) rotate({a})">'+P(f'M0,0 L0,{f(-L*.5)}','none','#9A2F4E',5)+blade(0,-L*.36,0,L*.66,W,'#4F7F3C','#3E6A30','#B23A5C')+P(f'M0,{f(-L*.36)} L0,{f(-L*.92)}','none','#9A2F4E',2.4)+'</g>'
    down=roots(99,GY+96,171,3,56,1.2,1,RT)+P(f'M100,{GY-16} C146,{GY-16} 152,{GY+34} 122,{GY+58} C108,{GY+70} 103,{GY+96} 99,{GY+146} C96,{GY+96} 92,{GY+70} 78,{GY+58} C48,{GY+34} 54,{GY-16} 100,{GY-16} Z','#7E2440')+P(f'M106,{GY-15} C140,{GY-6} 142,{GY+36} 108,{GY+66} C116,{GY+62} 146,{GY+50} 146,{GY+14} C144,{GY-8} 126,{GY-16} 106,{GY-15} Z','#651A33')
    down+=P(f'M68,{GY+4} C62,{GY+18} 66,{GY+34} 76,{GY+46}','none','#C26A86',3.6)+P(f'M76,{GY-6} C90,{GY-1} 110,{GY-1} 124,{GY-6} M84,{GY+62} C94,{GY+66} 106,{GY+66} 114,{GY+63} M94,{GY+88} h11 M96,{GY+106} h7','none','#4F1226',1.4)
    return wrap(up,down)
def apple():
    up=P('M92,234 C96,200 94,176 96,150 L106,150 C106,176 106,200 110,234 Z','#7C5B38')+P('M100,168 C84,148 66,140 50,132 M101,162 C118,144 136,138 152,130 M100,154 C94,130 84,110 76,92 M101,154 C106,128 116,108 126,90 M101,154 L101,84','none','#7C5B38',6)
    r=random.Random(17)
    for x,y in((50,132),(152,130),(76,92),(126,90),(101,78),(62,112),(140,110),(88,116),(114,114),(38,120),(164,118),(100,100),(72,140),(130,140)):
        for _ in range(4): up+=blade(x+r.uniform(-9,9),y+r.uniform(-7,7),r.uniform(-165,165) if r.random()<.4 else r.uniform(-85,85),r.uniform(25,36),r.uniform(8.5,11.5),*r.choice([(GREEN,GDK),('#6E9A45','#55803A'),('#4C7A45',GDK)]),side=False)
    def fruit(x,y,q,c,h): return P(f'M{x},{y-q*.7} C{x+q*.5},{y-q*1.2} {x+q*1.25},{y-q*.8} {x+q*1.08},{y+q*.2} C{x+q*.95},{y+q*1.05} {x+q*.35},{y+q*1.1} {x},{y+q*.92} C{x-q*.35},{y+q*1.1} {x-q*.95},{y+q*1.05} {x-q*1.08},{y+q*.2} C{x-q*1.25},{y-q*.8} {x-q*.5},{y-q*1.2} {x},{y-q*.7} Z',c)+P(f'M{x-q*.6},{y-q*.35} C{x-q*.8},{y} {x-q*.7},{y+q*.35} {x-q*.5},{y+q*.55}','none',h,2.6)+P(f'M{x},{y-q*.6} C{x+1},{y-q} {x+3},{y-q*1.2} {x+5},{y-q*1.35}','none','#5B3F24',2.2)
    for a in((58,150,14,'#A93B32','#DE9084'),(146,148,14,'#A93B32','#DE9084'),(88,96,12.5,'#B4502F','#E8AE8C'),(122,122,13.5,'#A93B32','#DE9084'),(80,126,12,'#B4502F','#E8AE8C')): up+=fruit(*a)
    for x,y in((108,72),(44,112)): up+=f'<g transform="translate({x} {y})">'+''.join(f'<ellipse cy="-6" rx="4.4" ry="6.2" fill="#FBEFF0" stroke="#D9A9AE" stroke-width=".9" transform="rotate({q})"></ellipse>' for q in range(0,360,72))+'<circle r="2.4" fill="#E3BC4E"></circle></g>'
    return wrap(up,roots(100,GY,181,9,150,1.35,2.6))
def rice():
    r=random.Random(8); up=''
    for i in range(15):
        a=-52+i*7.4+r.uniform(-3,3); L=r.uniform(118,178)*(1-abs(a)/190); ar=math.radians(a); x0=100+a*.22
        ex,ey=x0+math.sin(ar)*L*1.05,GY-math.cos(ar)*L*.86; cx,cy=x0+math.sin(ar)*L*.35,GY-L*.98
        up+=P(f'M{f(x0-2.4)},{GY} Q{pt(cx-2,cy)} {pt(ex,ey)} Q{pt(cx+3,cy+5)} {f(x0+2.4)},{GY} Z',r.choice(['#7FA84F','#6B9440','#93B862']))
    for a,L in((-30,150),(-12,176),(9,180),(29,154)):
        ar=math.radians(a); x0=100+a*.3; tx,ty=x0+math.sin(ar)*L*.62,GY-L*.94; sd=1 if a>0 else -1; ex,ey=tx+sd*38,ty+52
        up+=P(f'M{f(x0)},{GY} C{f(x0+math.sin(ar)*20)},{f(GY-L*.5)} {f(tx-sd*8)},{f(ty+16)} {f(tx)},{f(ty)} Q{f(tx+sd*26)},{f(ty-6)} {f(ex)},{f(ey)}','none','#A98F45',2.2)
        for k in range(15):
            t=k/14; qx=(1-t)**2*tx+2*(1-t)*t*(tx+sd*26)+t*t*ex; qy=(1-t)**2*ty+2*(1-t)*t*(ty-6)+t*t*ey
            for q in(-1,1): up+=f'<ellipse cx="{f(qx+q*4)}" cy="{f(qy+5)}" rx="2.7" ry="5.4" fill="{r.choice(["#DDB65C","#CBA047","#E8C878"])}" transform="rotate({f(-sd*22+q*16)} {f(qx+q*4)} {f(qy+5)})"></ellipse>'
    water=P(f'M4,{GY-9} C40,{GY-13} 70,{GY-6} 100,{GY-9} C130,{GY-13} 160,{GY-6} 196,{GY-9} L196,{GY} L4,{GY} Z','#BFD3C8',x='opacity=".85"')+P(f'M18,{GY-5} h30 M126,{GY-4} h40 M70,{GY-3} h20','none','#8FA89A',1.6)
    return wrap(up,roots(100,GY,191,11,118,1.35,1.4)+water)
def ginger():
    up=''
    for x,top,n,lean in((78,74,7,-6),(106,44,9,3),(132,92,6,9)):
        X=lambda t:x+lean*t*2.2; Y=lambda t:GY+4-(GY+4-top)*t
        up+=P(f'M{x},{GY+6} Q{f(X(.5)-lean)},{f(Y(.5))} {f(X(1))},{top}','none','#7FA558',6)
        for i in range(n):
            t=.24+.76*i/(n-1); sd=1 if i%2 else -1; up+=blade(X(t),Y(t),sd*(74-46*t),58-12*t,8,*((GREEN,GDK) if i%3 else ('#6E9A45',GREEN)),side=False)
    up+=P(f'M154,{GY+6} C155,206 156,190 158,178','none','#8AA55C',4.6)+P('M158,182 C146,170 148,148 160,136 C172,148 172,170 158,182 Z','#A9B870','#6F7D3C',1.4)+P('M150,166 q9,7 18,0 M150,156 q10,7 20,0 M153,147 q7,5 14,0','none','#6F7D3C',1.4)
    knob=f'M46,{GY+30} C40,{GY+12} 62,{GY+4} 74,{GY+16} C80,{GY+2} 104,{GY} 110,{GY+16} C122,{GY+4} 146,{GY+6} 146,{GY+22} C162,{GY+20} 172,{GY+34} 162,{GY+46} C154,{GY+56} 142,{GY+50} 136,{GY+46} C138,{GY+66} 122,{GY+78} 110,{GY+68} C104,{GY+62} 104,{GY+54} 102,{GY+48} C92,{GY+54} 86,{GY+52} 80,{GY+48} C80,{GY+64} 62,{GY+70} 54,{GY+60} C48,{GY+52} 52,{GY+44} 46,{GY+30} Z'
    down=roots(80,GY+46,201,5,92,1.1,1.5)+roots(124,GY+56,202,5,84,1.1,1.5)+P(knob,'#D8B27A','#9A7443',1.8)
    down+=P(f'M58,{GY+16} q8,10 2,26 M78,{GY+16} q7,14 2,30 M98,{GY+8} q8,18 3,38 M118,{GY+12} q8,16 4,34 M138,{GY+14} q8,14 0,30 M152,{GY+24} q6,10 0,24 M108,{GY+56} q10,4 22,0 M56,{GY+52} q10,5 20,1','none','#A98250',1.4)+P(f'M62,{GY+20} C70,{GY+16} 74,{GY+20} 76,{GY+24} M88,{GY+12} C94,{GY+8} 100,{GY+9} 104,{GY+13}','none','#F0D9AE',3)
    return wrap(up,down)
PL.update({'garlic':garlic,'potato':potato,'sweet-potato':sweet_potato,'broccoli':broccoli,'kale':kale,'spinach':spinach,'beet':beet,'apple':apple,'rice':rice,'ginger':ginger})

def vine(pts,w,h,s,rw,seed=8,n=30,start=.7,end=.35):
    """a rope with n knots, and for each knot the stem and leaves that grow over it"""
    r=random.Random(seed); path=Path(pts); gap=path.len/(n-1+start+end); K=[gap*(start+i) for i in range(n)]
    def stem(a,b):
        q=[]; m=int((b-a)/5)+1
        for i in range(m+1):
            d=a+(b-a)*i/m; x,y,an=path.at(d); k=math.sin(d/(26*s+6))*(rw*.9+2*s); q.append((x-math.sin(an)*k,y+math.cos(an)*k))
        return P('M'+' L'.join(pt(*p) for p in q),'none','#6C8C48',f(2.2+1.8*s))
    knots=[]
    for i,k in enumerate(K):
        x,y,an=path.at(k); side=1 if i%2 else -1
        if abs(math.sin(an))<.6: rot=r.uniform(-32,32); side=1 if rot>0 else -1
        else: rot=side*r.uniform(30,62)
        sz=s*r.uniform(.86,1.2); pl=(13+r.random()*12)*s
        def one(rot,size,l): 
            a=math.radians(rot); lx,ly=x-math.sin(a)*l,y+math.cos(a)*l
            return P(f'M{pt(x,y)} Q{pt(x,(y+ly)/2)} {pt(lx,ly)}','none','#6C8C48',f(1.2+1.3*s))+leaf(lx,ly,rot,size,r.randrange(3),r.choice([1,-1]))
        young=one(-side*r.uniform(38,74),sz*r.uniform(.46,.64),pl*.9)
        q=rw*.95+1.2
        bud=f'<g transform="translate({pt(x,y).replace(",", " ")}) rotate({f(math.degrees(an))})"><ellipse rx="{f(q*.8)}" ry="{f(q*1.15)}" fill="{TWL}" stroke="{TWD}" stroke-width="1.2"></ellipse><path d="M{f(-q*.5)},{f(-q*.6)} L{f(q*.4)},{f(q*.8)}" stroke="{TWD}" stroke-width="1.1"></path></g>'
        knots.append(dict(bud=bud,leaf=stem(K[i-1] if i else 0,k)+young+one(rot,sz,pl),x=round(x,1),y=round(y,1)))
    return dict(viewBox=f'0 0 {w} {h}',rope=rope(path.d(2),rw),knots=knots)

def soil():
    r=random.Random(12)
    t=''.join(f'<path d="M{x},{y} q{r.randint(40,90)},{r.randint(-22,22)} {r.randint(110,170)},{r.randint(-14,14)} t{r.randint(110,170)},{r.randint(-16,16)}" fill="none" stroke="#6E5239" stroke-width="1.3"></path>' for x,y in[(r.randint(-60,1150),r.randint(70,205)) for _ in range(17)])
    s=''.join(f'<ellipse cx="{r.randint(0,1280)}" cy="{r.randint(14,215)}" rx="{r.randint(3,9)}" ry="{r.randint(2,6)}" fill="#5C432E"></ellipse>' for _ in range(46))
    worm='<path d="M506,146 c14,-14 26,12 40,-1 c12,-12 26,10 38,-3" fill="none" stroke="#C08F7C" stroke-width="7" stroke-linecap="round"></path><path d="M526,144 l2,-6 M532,146 l3,-6" stroke="#D9AF9E" stroke-width="2"></path>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 230" preserveAspectRatio="xMidYMin slice" aria-hidden="true">{t}{s}{worm}</svg>'

def save(name,text):
    p=os.path.join(OUT,name); os.makedirs(os.path.dirname(p),exist_ok=True)
    with open(p,'w') as h: h.write(text+'\n')

if __name__=='__main__':
    for k,draw in PL.items(): save(f'plants/{k}.svg',f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 420" aria-hidden="true">{draw()}</svg>')
    for k,draw in(('vata',vata),('pitta',pitta),('kapha',kapha)): save(f'creatures/{k}.svg',draw(k))
    wide=[(-20,30),(130,54),(270,30),(400,54),(540,30),(680,54),(810,30),(950,54),(1080,30),(1200,50),(1310,34)]
    narrow=[(-14,34),(60,52),(130,34),(205,56),(290,36),(352,60),(362,104),(310,128),(230,120),(150,142),(70,124),(28,156),(44,204),(120,222),(200,208),(290,232),(404,212)]
    save('vine-wide.json',json.dumps(vine(wide,1280,104,.6,4),separators=(',',':')))
    save('vine-narrow.json',json.dumps(vine(narrow,390,250,.52,3.6),separators=(',',':')))
    save('soil.svg',soil())
