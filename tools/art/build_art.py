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
def lobed(x,y,rot,s,c=GREEN,d=GDK):
    """a tomato leaf: jagged leaflets in pairs, with one at the tip"""
    J='M0,0 C-6,-3 -10,-8 -9,-13 L-13,-16 C-11,-20 -9,-22 -8,-24 L-10,-29 C-5,-31 -2,-36 0,-41 C2,-36 5,-31 10,-29 L8,-24 C9,-22 11,-20 13,-16 L9,-13 C10,-8 6,-3 0,0 Z'
    o=P('M0,0 L0,-62','none',GDK,2)
    for t,k in((-14,.62),(-34,.8)):
        for sd in(-1,1): o+=f'<g transform="translate(0 {t}) rotate({sd*64}) scale({k})">'+P(J,c)+P('M0,0 L0,-34 M0,-12 L-5,-17 M0,-12 L5,-17','none',PALE,1)+'</g>'
    o+='<g transform="translate(0 -48)">'+P(J,d)+P('M0,0 L0,-34 M0,-12 L-6,-18 M0,-12 L6,-18','none',PALE,1)+'</g>'
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({s})">{o}</g>'
def tomato():
    up=twinepole(106,30,GY)+P('M100,230 C92,190 110,150 102,110 C98,84 104,64 102,42','none','#5F7F3F',5)
    for i,a in enumerate(((98,214,-78,.86),(103,196,74,.9),(99,166,-60,1),(104,142,62,1),(101,116,-58,.98),(102,92,54,.94),(101,70,-46,.84),(102,52,36,.74),(102,44,-8,.66))): up+=lobed(*a,*((GREEN,GDK) if i%2 else ('#6E9A45',GREEN)))
    def fr(x,y,q,c,d): return P(f'M{x},{y-q*.9} C{x+q*1.2},{y-q*1.1} {x+q*1.25},{y+q} {x},{y+q} C{x-q*1.25},{y+q} {x-q*1.2},{y-q*1.1} {x},{y-q*.9} Z',c)+P(f'M{f(x-q*.55)},{f(y-q*.3)} C{f(x-q*.7)},{y} {f(x-q*.6)},{f(y+q*.3)} {f(x-q*.42)},{f(y+q*.5)}','none',d,2.2)+P(f'M{x},{f(y-q*.85)} l-9,-3 M{x},{f(y-q*.85)} l9,-3 M{x},{f(y-q*.85)} l-6,5 M{x},{f(y-q*.85)} l6,5 M{x},{f(y-q*.85)} l0,-8','none',GDK,2.6)
    up+=P('M102,138 C124,138 138,146 144,176 M100,182 C80,180 70,184 66,196 M101,104 C82,104 74,110 70,122','none','#5F7F3F',2.8)
    for a in((128,154,12,'#C9562F','#EBA88A'),(150,160,14,'#B5482C','#DB8A66'),(136,180,17,'#B5482C','#DB8A66'),(66,208,19,'#B5482C','#DB8A66'),(70,132,12,'#C98A3C','#EBC98A'),(84,118,8.5,'#8DB45F','#CFE2A6')): up+=fr(*a)
    for x,y in((126,86),(76,66)): up+=flower(x,y,.86)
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
    def fan(x,y,rot,s):
        """three rounded lobes, each softly toothed, as on a real cilantro leaf"""
        c=GREEN if r.random()<.55 else '#6E9A45'; o=''
        for a2,k in((-58,.84),(58,.84),(0,1)):
            o+=f'<g transform="rotate({a2}) scale({k})">'+P('M0,2 C-3,-4 -9,-6 -11,-12 C-14,-13 -14,-18 -11,-19 C-12,-24 -7,-26 -4,-23 C-3,-28 3,-28 4,-23 C7,-26 12,-24 11,-19 C14,-18 14,-13 11,-12 C9,-6 3,-4 0,2 Z',c)+P('M0,0 L0,-20 M0,-8 L-7,-15 M0,-8 L7,-15','none',PALE,.9)+'</g>'
        return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(s)})">{o}</g>'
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
def g(cls,body): return f'<g class="{cls}">{body}</g>'
def svgc(body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 210" aria-hidden="true">{body}</svg>'
def look(pts,r): return g('blink',eyes('',pts,r))

# Each creature is a small puppet. A "pose-" group settles into a position for the mood and
# eases there when the mood changes. The group inside it carries the looping movement.
# src/creatures.css does the moving; joints are listed there as transform origins.
def vata(b=''):
    """a bird made of loose twine: every strand of its tail blows on its own"""
    strands=''.join(g(f'strand strand-{i+1}',P(d,'none',c,w)) for i,(d,c,w) in enumerate((
     
     ('M86,116 C58,112 40,86 14,92 C-4,97 0,118 14,114 C24,111 18,102 12,105',TW,4),('M86,124 C56,130 44,108 22,124 C6,136 14,152 26,146 C34,141 27,134 22,138',TWD,2.6),('M90,130 C66,146 50,136 34,152 C22,164 32,178 42,171',TW,3),('M90,110 C66,96 60,72 38,64 C24,60 18,74 28,78',TWL,4))))
    gusts=''.join(g(f'gust gust-{i+1}',P(d,'none',TW,2.4,'pathLength="100"')) for i,d in enumerate(('M10,44 C40,26 76,34 92,24','M150,186 C172,192 196,182 210,190','M-8,176 C14,166 30,190 58,184','M120,14 C146,4 172,12 204,2')))
    fluff=P('M0,0 L0,14 M0,0 L-7,-6 M0,0 L0,-9 M0,0 L7,-6 M0,0 L-9,0 M0,0 L9,0','none',TWD,1.3)
    seeds=''.join(f'<g transform="translate({x} {y})">{g(f"seed seed-{i+1}",fluff)}</g>' for i,(x,y) in enumerate(((52,16),(206,30),(206,140))))
    legs=P('M122,146 L120,184 M120,184 l-9,5 M120,184 l10,5 M120,184 l1,7 M142,143 C146,156 138,164 146,172 l9,1 M146,172 l4,8','none',TWD,2.4)
    body=P('M84,118 C84,82 118,66 142,72 C168,78 178,104 164,128 C150,152 106,154 84,118 Z','#F3E8D3',TWD,2.2)
    wing=P('M96,112 C108,92 138,92 150,110 C140,112 142,120 132,122 C126,128 120,126 114,132 C104,132 96,124 96,112 Z',TWL,TWD,1.8)+P('M106,112 C116,104 128,104 138,108 M108,120 C116,114 124,114 130,116','none',TWD,1.4)
    head=P('M134,74 C132,46 164,36 180,54 C190,66 184,86 168,90 C152,94 138,88 134,74 Z','#F3E8D3',TWD,2.2)+P('M183,62 L206,68 L183,75 Z',TW,TWD,1.6)
    crest=P('M152,46 C144,28 156,14 168,22 C174,28 164,34 162,28 M160,43 C164,30 178,24 184,34','none',TWD,2.4)
    return svgc(g('weather',gusts+seeds)+g('pose-legs',legs)+g('pose-body',g('hop',strands+body+g('wing',wing)+g('pose-head',g('head',g('crest',crest)+head+look([(166,64)],6.4))))))
def pitta(b=''):
    """a fox whose tail is a fire: three flames that never move together"""
    def flame(c,s,n): return g(f'flame flame-{n}',f'<g transform="translate(100 184) rotate(-24) scale({f(s)})">'+P('M0,0 C-42,-6 -52,-46 -34,-74 C-32,-60 -24,-58 -22,-64 C-30,-92 -8,-104 -2,-128 C6,-108 26,-96 22,-68 C30,-70 30,-78 30,-84 C46,-60 38,-8 0,0 Z',c)+'</g>')
    tail=g('pose-tail',flame(RUST,1,1)+flame(EMB,.74,2)+flame(FLM,.44,3))
    sparks=''.join(f'<g transform="translate({x} {y})">{g(f"spark spark-{i+1}",P("M0,0 c-5,-6 -3,-12 1,-17 c5,6 6,12 -1,17 Z",c))}</g>' for i,(x,y,c) in enumerate(((30,96,EMB),(62,70,FLM),(16,132,RUST),(84,52,EMB),(48,44,FLM))))
    body=P('M98,190 C84,150 100,112 134,108 C166,110 182,150 172,190 Z',RUST)+P('M120,190 C114,160 122,134 138,130 C154,136 160,162 154,190 Z','#F3E1C2')+P('M112,190 C110,182 118,178 124,182 L126,190 Z M148,190 C148,182 156,178 162,182 L164,190 Z','#6E3318')
    left=P('M100,42 L108,84 L132,68 Z',RUST)+P('M106,54 L112,80 L124,70 Z','#6E3318')
    right=P('M172,42 L164,84 L140,68 Z',RUST)+P('M166,54 L160,80 L148,70 Z','#6E3318')
    face=P('M98,92 C98,66 118,60 136,60 C154,60 174,66 174,92 C172,108 152,116 142,130 C139,134 133,134 130,130 C120,116 100,108 98,92 Z',RUST)+P('M98,92 C112,92 126,102 136,130 C146,102 160,92 174,92 C172,108 152,116 142,130 C139,134 133,134 130,130 C120,116 100,108 98,92 Z','#F3E1C2')+P('M136,60 C130,70 132,80 136,86 C140,80 142,70 136,60 Z',FLM)+P('M130,124 C132,121 140,121 142,124 C141,129 138,131 136,131 C134,131 131,129 130,124 Z',INK)
    return svgc(tail+g('weather',sparks)+g('chest',body)+g('pose-head',g('head',g('ear ear-left',left)+g('ear ear-right',right)+face+look([(117,94),(155,94)],6))))
def kapha(b=''):
    """a tortoise carrying a hill: earth above, water below, and no hurry at all"""
    pool=f'<ellipse cx="110" cy="190" rx="104" ry="11" fill="#C9D8CC"></ellipse>'+P('M26,189 h32 M150,194 h40','none','#8FA89A',1.8)
    rings=''.join(g(f'ring ring-{i+1}','<ellipse cx="110" cy="190" rx="100" ry="10.5" fill="none" stroke="#8FA89A" stroke-width="1.8"></ellipse>') for i in range(2))
    leg='M0,0 C-4,16 -4,24 0,29 L24,29 C28,20 26,8 24,0 Z'
    legs=''.join(g(f'leg leg-{i+1}',f'<g transform="translate({x} 160)">{P(leg,"#8A6B45",TWD,1.6)}</g>') for i,x in enumerate((58,127)))
    tail=g('stub',P('M30,164 C18,166 10,172 6,180 C18,180 28,176 38,170 Z','#8A6B45'))
    head=P('M146,150 C152,126 160,112 180,108 C202,104 216,118 214,134 C212,150 196,154 184,154 C174,166 158,170 146,166 Z','#A68557',TWD,1.8)+P('M192,143 C198,147 206,146 211,141','none',INK,2.2)
    shell=P('M24,166 C18,104 58,68 96,68 C138,68 166,108 160,166 C120,176 62,176 24,166 Z',"#6B4A2E",INK,2)+P('M30,146 C70,136 116,136 158,146 M40,120 C74,110 114,110 148,120 M96,70 C92,100 92,140 94,170 M62,84 C54,110 52,140 56,170 M130,86 C136,112 138,140 134,168','none','#A07A4E',1.8)
    moss=P('M42,104 C48,78 74,64 96,64 C118,64 142,80 148,104 C140,98 136,106 128,99 C122,94 116,104 108,97 C100,92 94,103 86,97 C78,92 72,104 64,98 C56,94 50,104 42,104 Z',GREEN)+P('M52,94 C62,78 78,70 96,70','none',LG,2.4)
    fern=''.join(g(f'fern fern-{i+1}',blade(*a,side=False)) for i,a in enumerate(((96,68,-6,34,7),(92,69,-42,26,6),(100,69,34,28,6),(74,74,-26,17,5),(122,76,24,18,5))))
    drops=''.join(f'<g transform="translate({x} {y})">{g(f"drop drop-{i+1}",P("M0,0 c-6,8 -5,14 0,14 c5,0 6,-6 0,-14 Z","#9DB8AB"))}</g>' for i,(x,y) in enumerate(((22,122),(44,70),(150,72),(166,104),(96,34))))
    return svgc(pool+rings+g('pose-legs',legs)+g('pose-body',g('sway-body',tail+g('pose-head',g('head',head+look([(192,127)],6)))+g('shell',shell+moss+fern)))+g('weather',drops))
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

# ---------- more vegetables ----------
def wide_leaf(rot,L,W,fill,dark,vein,seed,y=-6):
    """a broad cabbage-family leaf with a wavy edge"""
    r=random.Random(seed); N=22
    side=lambda sd:[(sd*W*math.sin(math.pi*min(1,(.1+.9*i/N)))**.6*(1.05 if i%3 else .93)*r.uniform(.97,1.03),-L*(.08+.92*i/N)) for i in range(N+1)]
    return f'<g transform="translate(100 {GY+y}) rotate({rot})">'+P('M0,0 L'+' L'.join(pt(*q) for q in side(-1))+' L'+' L'.join(pt(*q) for q in side(1)[::-1])+' Z',fill,dark,1.5)+P(f'M0,0 L0,{f(-L*.93)}'+''.join(f' M0,{f(-L*t)} Q{f(k*W*.4)},{f(-L*(t+.06))} {f(k*W*.74)},{f(-L*(t+.2))}' for t in(.16,.32,.48,.62) for k in(-1,1)),'none',vein,1.7)+'</g>'
def cabbage():
    up=''.join(wide_leaf(a,L,W,'#7FA572','#557A50','#D5E6C6',i) for i,(a,L,W) in enumerate([(-82,92,33),(82,92,33),(-58,106,36),(58,106,36),(-34,112,36),(34,112,36)]))
    up+=P(f'M100,{GY-4} C58,{GY-4} 48,{GY-38} 54,{GY-62} C62,{GY-92} 84,{GY-100} 102,{GY-100} C124,{GY-99} 142,{GY-88} 147,{GY-60} C151,{GY-34} 140,{GY-4} 100,{GY-4} Z','#A9CB8E','#5F8A52',1.8)
    up+=P(f'M100,{GY-4} C126,{GY-26} 132,{GY-70} 96,{GY-99} C124,{GY-101} 143,{GY-88} 147,{GY-60} C151,{GY-34} 140,{GY-4} 100,{GY-4} Z','#8FB876')
    up+=P(f'M96,{GY-99} C132,{GY-70} 126,{GY-26} 100,{GY-4} M112,{GY-40} C122,{GY-46} 134,{GY-50} 144,{GY-50} M114,{GY-62} C124,{GY-70} 134,{GY-74} 143,{GY-74} M98,{GY-10} C88,{GY-34} 72,{GY-52} 55,{GY-56} M90,{GY-30} C92,{GY-52} 84,{GY-76} 72,{GY-88} M80,{GY-42} C74,{GY-32} 64,{GY-26} 53,{GY-28}','none','#E3F0D2',1.9)
    return wrap(up,P(f'M93,{GY-6} L107,{GY-6} L105,{GY+18} L95,{GY+18} Z','#C9D5AC')+roots(100,GY+12,211,8,112,1.25))
def cauliflower():
    up=''.join(wide_leaf(a,L,W,'#6F9A66','#4B7249','#D5E6C6',i+20) for i,(a,L,W) in enumerate([(-74,112,29),(74,112,29),(-50,138,31),(50,138,31),(-27,150,31),(27,150,31)]))
    r=random.Random(3); B=[(100,152,30),(76,166,24),(124,166,24),(86,146,22),(114,146,22),(100,176,28),(68,182,17),(132,182,17),(84,188,19),(116,188,19)]
    for x,y,q in B: up+=f'<circle cx="{x}" cy="{y}" r="{q}" fill="#EFE5CC"></circle>'
    for x,y,q in B:
        up+=''.join(f'<circle cx="{f(x+math.cos(t)*q*k)}" cy="{f(y+math.sin(t)*q*k)}" r="{f(r.uniform(3,5.6))}" fill="{r.choice(["#FBF6E8","#F6EEDA","#E2D4B2"])}"></circle>' for t,k in((r.uniform(0,6.28),r.uniform(.1,.86)) for _ in range(15)))
    up+=''.join(wide_leaf(a,L,W,'#86B07A','#557A50','#E3F0D2',i+40,-2) for i,(a,L,W) in enumerate([(-62,78,22),(62,78,22)]))
    return wrap(up,P(f'M91,{GY-4} L109,{GY-4} L106,{GY+18} L94,{GY+18} Z','#C9D5AC')+roots(100,GY+12,221,8,116,1.25))
def celery():
    r=random.Random(6); up=''
    for i,(a,L) in enumerate([(-24,150),(24,150),(-15,172),(15,172),(-7,186),(8,184),(0,170)]):
        c=['#9CC06E','#8DB45F','#B2D088'][i%3]
        o=P(f'M-7,0 C-8,{f(-L*.3)} -4,{f(-L*.6)} -2.4,{f(-L*.72)} L2.4,{f(-L*.72)} C4,{f(-L*.6)} 8,{f(-L*.3)} 7,0 Z',c,'#6B8F45',1)+P(f'M-3.4,-4 L-1.4,{f(-L*.66)} M0,-4 L0,{f(-L*.68)} M3.4,-4 L1.4,{f(-L*.66)}','none','#DDEBC0',1)
        for t,sd in((.74,-1),(.74,1),(.86,-1),(.86,1)): o+=P(f'M0,{f(-L*t)} L{sd*15},{f(-L*t-9)}','none','#7FA84F',1.8)+f'<g transform="translate({sd*13} {f(-L*t-7)})">'+blade(0,0,sd*58,24,11,*((GREEN,GDK) if i%2 else ('#6E9A45',GREEN)))+blade(0,0,sd*16,19,8.5,GREEN,GDK,side=False)+'</g>'
        o+=P(f'M0,{f(-L*.7)} L0,{f(-L*.95)}','none','#7FA84F',2)+f'<g transform="translate(0 {f(-L*.9)})">'+blade(0,0,0,29,12)+blade(0,0,-44,22,9,side=False)+blade(0,0,44,22,9,side=False)+'</g>'
        up+=f'<g transform="translate({100+a*.55:.1f} {GY+2}) rotate({a*.62:.1f})">{o}</g>'
    return wrap(up,P(f'M80,{GY-6} C78,{GY+14} 90,{GY+24} 100,{GY+24} C110,{GY+24} 122,{GY+14} 120,{GY-6} Z','#E6EDCB','#A9BF84',1.4)+roots(100,GY+20,231,10,92,1.5,1.4))
def star(x,y,s,c,d,n=5): return f'<g transform="translate({f(x)} {f(y)}) scale({s})">'+''.join(P('M0,0 C-7,-4 -7,-12 0,-17 C7,-12 7,-4 0,0 Z',c,d,.9,f'transform="rotate({f(a*360/n)})"') for a in range(n))+'<circle r="3.6" fill="#E3BC4E"></circle></g>'
def eggplant():
    up=P('M100,232 C99,200 101,176 100,150 M100,176 C86,158 76,148 66,134 M100,170 C114,152 126,142 136,128 M100,152 L101,96','none','#6E5A78',5)
    for a in((66,136,-62,60,23),(68,134,-14,62,23),(136,130,60,60,23),(134,130,14,62,23),(101,100,-26,60,22),(101,100,26,60,22),(100,160,-86,48,18),(100,158,86,48,18),(101,102,0,58,20)): up+=blade(*a,'#5E8655','#466B42','#C9DDBB')
    def fr(x,y,s,rot): return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'+P('M0,-16 L0,0','none','#5F7F3F',4)+P('M0,0 C15,2 16,18 20,36 C26,60 14,76 0,76 C-14,76 -26,60 -20,36 C-16,18 -15,2 0,0 Z','#4A2447')+P('M8,4 C15,14 15,30 18,42 C22,60 12,74 0,76 C14,76 26,60 20,36 C17,22 16,8 8,4 Z','#371833')+P('M-9,22 C-14,36 -15,50 -10,62','none','#A57BA0',4)+P('M0,-6 C-10,-6 -17,2 -15,13 L-8,7 L-3,17 L2,7 L8,15 L15,11 C16,0 8,-6 0,-6 Z','#6E9A45','#456C2D',1)+'</g>'
    up+=fr(72,154,.86,4)+fr(130,148,.98,-3)+star(104,142,.72,'#B79AC4','#8A6A9A')
    return wrap(up,roots(100,GY,241,7,132,1.2))
def squash_flower(x,y,s=1,rot=0): return f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({s})">'+P('M0,6 C-7,-2 -13,-12 -17,-26 L-8,-19 L-5,-31 L0,-20 L5,-31 L8,-19 L17,-26 C13,-12 7,-2 0,6 Z','#E9B63A','#C08A22',1.2)+P('M0,2 L0,-15','none','#C98A22',3)+'</g>'
def zucchini():
    up=''
    for a,L in((-62,104),(60,106),(-34,142),(33,144),(0,154)):
        ar=math.radians(a); x,y=100+math.sin(ar)*L,GY-math.cos(ar)*L*.9; up+=P(f'M100,{GY} Q{pt(100+math.sin(ar)*L*.25,GY-L*.5)} {pt(x,y)}','none','#8DB45F',6)
    for a,L,s in((-62,96,1.02),(60,98,1.02),(-34,126,1.06),(33,128,1.06),(0,134,1.04)):
        ar=math.radians(a); up+=palm(100+math.sin(ar)*L,GY-math.cos(ar)*L*.9+14,a*.8,s,*((GREEN,GDK) if a else ('#6E9A45',GREEN)))
    def fr(x,y,rot,s): return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'+P('M0,-6 C10,-6 12,4 13,24 C14,52 14,70 0,74 C-14,70 -14,52 -13,24 C-12,4 -10,-6 0,-6 Z','#3F6B35')+P('M-6,8 L-7,60 M0,4 L0,68 M6,8 L7,60','none','#8DB45F',2,'stroke-dasharray="5 4"')+P('M-6,-14 L6,-14 L8,-2 L-8,-2 Z','#8DB45F')+'</g>'
    up+=fr(58,GY-32,64,.86)+fr(146,GY-30,-66,.92)+squash_flower(104,GY-34,.95,6)+squash_flower(166,GY-6,.62,58)
    return wrap(up,roots(100,GY,251,8,126,1.35))
def pumpkin():
    up=P(f'M100,{GY} C72,206 40,212 24,184 C14,164 30,140 20,116 M100,{GY} C96,190 118,166 104,138 C94,116 112,96 104,74','none','#7FA84F',4.4)
    for a in((26,180,-62,.76),(24,144,-14,.72),(102,150,-58,.88),(106,136,50,.9),(104,92,-22,.8),(106,84,30,.72),(58,208,-24,.7)): up+=palm(*a)
    up+=P('M24,118 C8,112 6,98 16,96 C24,95 25,104 19,105 M104,76 C92,64 98,52 107,55 C113,58 109,66 104,63','none','#8DB45F',1.8)+squash_flower(66,176,.8,-14)
    up+=P(f'M142,{GY-62} C140,{GY-74} 134,{GY-80} 126,{GY-82}','none','#6E8A45',8)
    c=('#C8702C','#DB8A3E','#E59B4C')
    for dx,w,k in((-34,17,0),(34,17,0),(-20,20,1),(20,20,1),(0,20,2)): up+=f'<ellipse cx="{142+dx}" cy="{GY-30}" rx="{w}" ry="{33-abs(dx)*.12:.1f}" fill="{c[k]}" stroke="#9A5320" stroke-width="1.3"></ellipse>'
    up+=P(f'M130,{GY-54} C124,{GY-42} 124,{GY-26} 128,{GY-12}','none','#F3C48A',3)
    return wrap(up,roots(100,GY,261,7,130,1.3))
def asparagus():
    r=random.Random(2); up=''
    def spear(x,h,w,rot): 
        o=P(f'M{-w},0 L{f(-w*.8)},{f(-h*.72)} C{f(-w*.9)},{f(-h*.86)} -3,{f(-h*.96)} 0,{-h} C3,{f(-h*.96)} {f(w*.9)},{f(-h*.86)} {f(w*.8)},{f(-h*.72)} L{w},0 Z','#8DB45F','#5F8A3F',1.2)
        for t in(.2,.38,.55): o+=P(f'M{-w*.5*(1 if int(t*10)%2 else -1):.1f},{f(-h*t)} l-4,-3 l4,-9 l4,9 Z','#7A5F88')
        for i in range(9):
            t=.7+i*.031; q=(1-(t-.7)/.32)*w*.9; o+=P(f'M{f((-1)**i*q*.45)},{f(-h*t+5)} l-4.4,-4 l4.4,-9 l4.4,9 Z',['#6E5580','#86699A','#6E9A45'][i%3])
        return f'<g transform="translate({x} {GY+4}) rotate({rot})">{o}</g>'
    fx,ft=146,26; up+=P(f'M{fx-12},{GY+4} C{fx-6},170 {fx-2},100 {fx},{ft}','none','#6C8C48',3)
    for i in range(17):
        t=i/16; y=ft+6+t*138; x=fx-t*7; w=(10+34*math.sin(math.pi*(.15+.72*t)))
        for sd in(-1,1):
            ex,ey=x+sd*w,y-w*.42; up+=P(f'M{pt(x,y)} L{pt(ex,ey)}','none','#6C8C48',1.1)
            up+=P(' '.join(f'M{pt(x+(ex-x)*k,y+(ey-y)*k)} l{f(sd*r.uniform(1,5))},{f(-r.uniform(5,9))} M{pt(x+(ex-x)*k,y+(ey-y)*k)} l{f(sd*r.uniform(4,8))},{f(r.uniform(0,4))}' for k in(.3,.5,.7,.9,1)),'none',GREEN,1.3)
    up+=spear(54,104,8.5,-7)+spear(80,142,10,-2)+spear(106,122,9.5,3)+spear(34,54,7.5,-12)
    big=''.join(P(f'M{100+dx*.3:.0f},{GY+12} C{100+dx*.7:.0f},{GY+28} {100+dx:.0f},{GY+58} {100+dx*1.25:.0f},{GY+L}','none','#DCC59C',5.4) for dx,L in((-60,84),(-40,112),(-20,124),(0,130),(20,122),(40,110),(60,80)))
    return wrap(up,big+roots(100,GY+60,271,5,86,1.2,1,RT)+P(f'M48,{GY+2} C52,{GY+18} 148,{GY+18} 152,{GY+2} C140,{GY-6} 60,{GY-6} 48,{GY+2} Z','#C9A877','#9A7443',1.4))
def peas():
    up=twinepole(100,14,GY)+P('M100,230 C80,206 120,186 101,160 C82,136 120,112 100,86 C86,66 112,48 101,26','none','#7FA84F',3.8)
    for x,y,sd,s in((94,204,-1,1),(110,180,1,1),(92,146,-1,1.05),(110,118,1,1),(92,86,-1,.92),(108,54,1,.8)):
        up+=P(f'M{x},{y} q{f(sd*18*s)},-10 {f(sd*40*s)},-12 q{f(sd*14*s)},-2 {f(sd*14*s)},-12 q{f(-sd*2)},-8 {f(-sd*8)},-3','none','#7FA84F',1.8)
        for dx,dy,a in((8,-3,70),(8,-3,14),(23,-9,84),(23,-9,18)): up+=blade(x+sd*dx*s,y+dy*s,sd*a,25*s,11.5*s,'#7BA65A','#5F8A45',side=False)
    def pod(x,y,rot,op):
        o=P('M0,0 C-12,14 -12,48 0,66 C12,48 12,14 0,0 Z','#8DBB5C','#5F8A3F',1.2)
        if op: o+=P('M0,6 C-7,18 -7,46 0,60 C7,46 7,18 0,6 Z','#D9E8B4')+''.join(f'<circle cy="{q}" r="5.4" fill="#6FA341"></circle><circle cx="-1.6" cy="{q-1.6}" r="1.6" fill="#C6E09A"></circle>' for q in(15,26,37,48))
        else: o+=P('M-4,12 C-7,26 -7,42 -3,54','none','#C6E09A',2)
        return f'<g transform="translate({x} {y}) rotate({rot})">'+P('M0,-9 L0,2 M0,0 l-6,-3 M0,0 l6,-3','none','#5F8A3F',2.4)+o+'</g>'
    up+=pod(126,126,-10,True)+pod(74,152,12,True)+pod(136,186,-16,False)
    for x,y in((70,98),(130,74)): up+=P(f'M{x},{y} C{x-14},{y-4} {x-13},{y-18} {x},{y-15} C{x+13},{y-18} {x+14},{y-4} {x},{y} Z','#FBF7F2','#C9BBB0',1)+P(f'M{x},{y-1} c-5,-3 -4,-9 0,-8 c4,-1 5,5 0,8 Z','#EADFE6','#C9BBB0',.8)
    r=random.Random(9); nod=''.join(f'<circle cx="{f(100+r.uniform(-42,42)*(.4+q/9))}" cy="{f(GY+20+q*10)}" r="{f(r.uniform(2.6,4.4))}" fill="#D09A92"></circle>' for q in range(8))
    return wrap(up,roots(100,GY,281,6,122,1.15)+nod)
def okra():
    up=P('M100,232 C98,180 102,120 100,40','none','#8A7A4A',6)
    L=[(98,206,44,196,-70,.84),(102,198,158,188,70,.86),(99,166,38,146,-58,.92),(101,150,162,128,56,.94),(100,116,46,90,-42,.84),(100,98,152,72,42,.8),(100,60,78,36,-30,.6),(100,52,122,30,32,.56)]
    for x,y,x2,y2,_,_ in L: up+=P(f'M{x},{y} Q{(x+x2)/2},{y-4} {x2},{y2}','none','#8A7A4A',2.6)
    for i,(_,_,x2,y2,rot,sc) in enumerate(L): up+=palm(x2,y2,rot,sc,*((GREEN,GDK) if i%2 else ('#6E9A45',GREEN)))
    def pod(x,y,rot,k): return f'<g transform="translate({x} {y}) rotate({rot}) scale({k})">'+P('M-7,0 C-9,-18 -5,-42 0,-60 C5,-42 9,-18 7,0 Z','#A3C873','#5F8A3F',1.4)+P('M-3,-2 C-4,-20 -2,-40 0,-56 M3,-2 C4,-20 2,-40 0,-56','none','#E0EFBE',1.4)+P('M-8,1 L8,1 L5,7 L-5,7 Z','#5F8A3F')+'</g>'
    up+=pod(92,186,-20,.9)+pod(109,172,20,.94)+pod(92,136,-18,.88)+pod(109,122,20,.86)
    up+='<g transform="translate(100 70) scale(.92)">'+''.join(P('M0,0 C-13,-6 -14,-22 -3,-27 C9,-27 13,-12 0,0 Z','#F3E3A4','#CDB565',1,f'transform="rotate({k})"') for k in range(0,360,72))+'<circle r="6.4" fill="#7E2F45"></circle>'+P('M0,0 L0,-12','none','#F6E9C0',3)+'</g>'
    return wrap(up,P(f'M96,{GY} C97,{GY+40} 99,{GY+80} 100,{GY+116} C101,{GY+80} 103,{GY+40} 104,{GY} Z','#D9C197')+roots(100,GY+8,291,6,116,1.1,1.4))
def fennel():
    r=random.Random(14); up=''
    for a,L in((-34,150),(-17,180),(0,192),(18,178),(35,146)):
        ar=math.radians(a); ex,ey=100+math.sin(ar)*L,GY-30-math.cos(ar)*L*.86; q=lambda t:(100+a*.3+(ex-100-a*.3)*t,GY-34+(ey-GY+34)*t)
        up+=P(f'M{pt(*q(0))} L{pt(*q(1))}','none','#9CBB72',4)
        hair=[]
        for i in range(12):
            t=.36+.64*i/11; x,y=q(t); L2=(1.15-t*.62)*34
            for sd in(-1,1):
                an=ar+sd*r.uniform(.7,1.05); x2,y2=x+math.sin(an)*L2,y-math.cos(an)*L2; hair.append(f'M{pt(x,y)} L{pt(x2,y2)}')
                for k in(.35,.6,.82): 
                    for s2 in(-1,1): an2=an+s2*.55; hair.append(f'M{pt(x+(x2-x)*k,y+(y2-y)*k)} l{f(math.sin(an2)*L2*.36)},{f(-math.cos(an2)*L2*.36)}')
        up+=P(' '.join(hair),'none',r.choice(['#7FA54A','#6E9440','#8FB45A']),1.2)
    up+=P(f'M100,{GY+16} C62,{GY+14} 56,{GY-14} 68,{GY-32} C74,{GY-42} 78,{GY-50} 80,{GY-62} L92,{GY-62} C92,{GY-44} 96,{GY-34} 100,{GY-28} C104,{GY-34} 108,{GY-44} 108,{GY-62} L120,{GY-62} C122,{GY-50} 126,{GY-42} 132,{GY-32} C144,{GY-14} 138,{GY+14} 100,{GY+16} Z','#EEF3DC','#9DB77C',1.8)
    up+=P(f'M72,{GY-22} C82,{GY-4} 92,{GY+6} 100,{GY+12} M128,{GY-22} C118,{GY-4} 108,{GY+6} 100,{GY+12} M86,{GY-52} C86,{GY-30} 92,{GY-10} 100,{GY+6} M114,{GY-52} C114,{GY-30} 108,{GY-10} 100,{GY+6}','none','#B9CF98',1.8)
    return wrap(up,roots(100,GY+12,301,6,112,1,1.5))

# ---------- spices ----------
def oval(x,y,rot,L,W,c=GREEN,d=GDK,v=PALE):
    """a glossy tropical leaf with three long veins"""
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)})">'+P(f'M0,0 C{f(-W)},{f(-L*.2)} {f(-W)},{f(-L*.7)} 0,{f(-L)} C{f(W)},{f(-L*.7)} {f(W)},{f(-L*.2)} 0,0 Z',c)+P(f'M0,0 L0,{f(-L)} C{f(W)},{f(-L*.7)} {f(W)},{f(-L*.2)} 0,0 Z',d)+P(f'M0,-2 L0,{f(-L*.93)} M0,{f(-L*.08)} C{f(-W*.55)},{f(-L*.34)} {f(-W*.45)},{f(-L*.66)} -1,{f(-L*.86)} M0,{f(-L*.08)} C{f(W*.55)},{f(-L*.34)} {f(W*.45)},{f(-L*.66)} 1,{f(-L*.86)}','none',v,1.1)+'</g>'
def turmeric():
    up=''
    for a,L,W in((-40,140,21),(40,140,21),(-20,178,24),(21,176,24),(0,194,25)):
        up+=f'<g transform="translate({f(100+a*.3)} {GY+4}) rotate({f(a*.7)})">'+P(f'M0,0 L0,{f(-L*.4)}','none','#8DB45F',6)+blade(0,-L*.3,0,L*.7,W,'#6E9A45',GREEN)+'</g>'
    up+=f'<g transform="translate(74 {GY-28})">'+P('M0,30 L0,4','none','#8DB45F',5)+''.join(P(f'M0,{8-i*9} C{-15+i*2},{4-i*9} {-15+i*2},{-9-i*9} -4,{-12-i*9} C8,{-10-i*9} {15-i*2},{-4-i*9} 0,{8-i*9} Z',c,'#C9A6A0',.9) for i,c in enumerate(('#DDE8C4','#EAE6D2','#F4E3DC','#F3D0CE')))+'</g>'
    k=f'M52,{GY+34} C46,{GY+18} 66,{GY+10} 80,{GY+18} C88,{GY+6} 112,{GY+6} 120,{GY+18} C136,{GY+10} 156,{GY+20} 150,{GY+36} C146,{GY+46} 132,{GY+46} 124,{GY+42} C128,{GY+62} 126,{GY+84} 116,{GY+86} C106,{GY+86} 104,{GY+64} 104,{GY+48} C98,{GY+50} 92,{GY+50} 88,{GY+46} C88,{GY+62} 80,{GY+76} 72,{GY+74} C62,{GY+70} 68,{GY+54} 72,{GY+44} C62,{GY+46} 54,{GY+42} 52,{GY+34} Z'
    down=roots(84,GY+44,311,5,84,1.1,1.4)+roots(122,GY+44,312,5,84,1.1,1.4)+P(k,'#C98A3A','#8A5A1E',1.8)+P(f'M66,{GY+18} q8,12 2,26 M84,{GY+14} q8,16 2,32 M102,{GY+10} q8,18 2,38 M120,{GY+16} q8,14 2,26 M136,{GY+16} q6,12 0,28 M106,{GY+60} h17 M106,{GY+72} h16 M72,{GY+56} l14,4','none','#8A5A1E',1.4)
    down+=f'<ellipse cx="116" cy="{GY+86}" rx="9" ry="5" fill="#E8902A" stroke="#8A5A1E" stroke-width="1.3"></ellipse><ellipse cx="150" cy="{GY+30}" rx="5.4" ry="8" fill="#E8902A" stroke="#8A5A1E" stroke-width="1.3" transform="rotate(-14 150 {GY+30})"></ellipse>'
    return wrap(up,down)
def black_pepper():
    up=P(f'M104,{GY+2} L104,20','none','#8A6A45',13)+P(f'M100,{GY} L101,24 M107,{GY-20} L106,40','none','#B08D5E',1.6)
    up+=P(f'M96,{GY} C82,204 124,184 104,158 C84,134 124,112 104,86 C90,66 118,46 104,24','none','#6C8C48',4)
    for a in((90,200,-66,.9),(120,176,64,.9),(90,140,-60,1),(120,116,58,.96),(92,82,-52,.88),(116,56,46,.76),(104,34,-10,.68)): up+=heart(*a)
    r=random.Random(12)
    def spike(x,y,L,cols): 
        o=P(f'M{x},{y} q2,{f(L*.5)} 0,{L}','none','#8DB45F',2)
        for i in range(int(L/6.4)):
            for dx in(-4.6,0,4.6): o+=f'<circle cx="{f(x+dx+r.uniform(-.7,.7))}" cy="{f(y+7+i*6.4+abs(dx)*.4)}" r="3.8" fill="{r.choice(cols)}" stroke="#2E2A1C" stroke-width=".5"></circle>'
        return o
    up+=spike(70,150,58,['#6FA341','#8DBB5C','#5B8740'])+spike(140,128,62,['#A93B32','#6FA341','#C9562F'])+spike(76,88,46,['#6FA341','#8DBB5C'])+spike(136,190,34,['#3A2A20','#54402F','#2E2119'])
    return wrap(up,roots(100,GY,321,7,124,1.2))
def umbel(x,y,rot,s,c,n=7):
    o=''
    for i in range(n):
        a=math.radians(-54+108*i/(n-1)); ex,ey=math.sin(a)*22,-math.cos(a)*22; o+=P(f'M0,0 L{pt(ex,ey)}','none','#7FA84F',1.2)+''.join(f'<circle cx="{f(ex+math.sin(q)*3.8)}" cy="{f(ey-2+math.cos(q)*3)}" r="2.3" fill="{c[(i+k)%len(c)]}"></circle>' for k,q in enumerate((0,1.5,3,4.6)))
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({s})">{o}</g>'
def cumin():
    r=random.Random(21); up=P('M100,232 L100,150 M100,196 C86,170 74,150 62,124 M100,190 C114,166 128,146 140,120 M100,150 C94,120 90,98 86,74 M100,150 C108,124 114,104 120,84','none','#7FA84F',2.8)
    h=[]
    for x0,y0,x1,y1 in((100,226,100,150),(100,196,62,124),(100,190,140,120),(100,150,86,74),(100,150,120,84)):
        for i in range(8):
            t=.12+.8*i/8; x,y=x0+(x1-x0)*t,y0+(y1-y0)*t
            for sd in(-1,1):
                l=r.uniform(18,32); h.append(f'M{pt(x,y)} q{f(sd*l*.5)},{f(-l*.2)} {f(sd*l)},{f(-l*r.uniform(.5,1))} M{f(x+sd*l*.45)},{f(y-l*.22)} l{f(sd*l*.5)},{f(-l*.12)}')
    up+=P(' '.join(h),'none',GREEN,1.5)
    pk=['#F2DADF','#FBF3F1','#E3B3BF']; sd_=['#B08A55','#8F6B3C','#C9A56C']
    up+=umbel(62,126,-20,1.05,pk)+umbel(140,122,20,1.05,pk)+umbel(86,76,-8,1.15,pk)+umbel(120,86,12,.95,pk)
    seeds=''.join(f'<g transform="translate({x} {y}) rotate({a})"><ellipse rx="2.7" ry="7.4" fill="#B08A55" stroke="#6E5230" stroke-width=".9"></ellipse><path d="M-1,-5 L-1,5 M1.2,-5 L1.2,5" stroke="#6E5230" stroke-width=".6"></path></g>' for x,y,a in((46,GY-6,70),(58,GY-5,104),(146,GY-6,80),(158,GY-5,54),(134,GY-4,100)))
    return wrap(up+seeds,P(f'M97,{GY} C98,{GY+40} 99,{GY+70} 100,{GY+104} C101,{GY+70} 102,{GY+40} 103,{GY} Z','#D9C197')+roots(100,GY+8,331,5,94,.9,1.1))
def cinnamon():
    up=''
    for x,lean,top in((84,-7,96),(118,9,88),(101,1,60)):
        up+=P(f'M{x},{GY+4} C{x+lean*.3:.1f},180 {x+lean:.1f},130 {x+lean*1.6:.1f},{top}','none','#8A5F3C',8)+P(f'M{x-1.6},{GY} C{x+lean*.3-1.6:.1f},180 {x+lean-1.6:.1f},130 {x+lean*1.6-1.6:.1f},{top+6}','none','#B58A5E',1.8)
    up+=P(f'M80,{GY-8} L79,176 L88,176 L89,{GY-8} Z','#D79A5C','#8A4E22',1.2)+P(f'M89,{GY-10} C104,{GY-16} 104,196 88,180','#C2783C','#8A4E22',1.4)
    N=[('#A9583C','#8A4028','#EBC3A8'),(GREEN,GDK,PALE),('#4C7A45','#38602F',PALE)]
    for i,a in enumerate([(72,98,-70,56,16),(74,96,-24,58,17),(72,122,-104,50,15),(133,90,68,56,16),(132,88,22,58,17),(130,120,100,50,15),(102,64,-40,58,17),(103,64,40,58,17),(103,62,0,60,17),(98,96,-60,44,13),(108,96,58,44,13)]): up+=oval(*a,*N[0 if i in(6,7,8) else 1+i%2])
    q=f'<g transform="translate(146 {GY-9}) rotate(-8)">'+P('M-32,-7 L30,-7 L30,7 L-32,7 Z','#B9743C','#7E4620',1.3)+P('M-32,0 L30,0 M-30,-3.5 L28,-3.5 M-30,3.6 L28,3.6','none','#7E4620',.9)+'<ellipse cx="31" cy="-3.2" rx="3" ry="4" fill="#E3B27C" stroke="#7E4620" stroke-width="1.1"></ellipse><ellipse cx="31" cy="4" rx="3" ry="3.6" fill="#E3B27C" stroke="#7E4620" stroke-width="1.1"></ellipse></g>'
    return wrap(up,roots(100,GY,341,8,138,1.3,2.4))+q
def cardamom():
    up=''
    for x,top,n,lean in((70,70,7,-9),(98,30,9,0),(128,62,7,9)):
        X=lambda t:x+lean*t*2.4; Y=lambda t:GY+4-(GY+4-top)*t
        up+=P(f'M{x},{GY+6} L{f(X(1))},{top}','none','#7FA558',6.4)
        for i in range(n):
            t=.22+.78*i/(n-1); sd=1 if i%2 else -1; up+=blade(X(t),Y(t),sd*(72-40*t),70-12*t,11,*((GREEN,GDK) if i%3 else ('#6E9A45',GREEN)),side=False)
    for sd in(-1,1):
        up+=P(f'M{100+sd*6},{GY-2} C{100+sd*34},{GY-22} {100+sd*58},{GY-18} {100+sd*86},{GY-6}','none','#A9B870',2.6)
        for i,(dx,dy) in enumerate(((30,-20),(46,-22),(62,-18),(76,-12))): up+=f'<g transform="translate({100+sd*dx} {GY+dy}) rotate({sd*(20+i*14)})">'+P('M0,-2 C-7,2 -7,14 0,20 C7,14 7,2 0,-2 Z','#A9C67E','#6B8A45',1.2)+P('M0,0 L0,18 M-3.6,3 C-4.6,8 -4,13 -2,17','none','#E3EFC4',1.1)+'</g>'
    up+=f'<g transform="translate(112 {GY-24})">'+P('M0,10 C-9,6 -11,-6 0,-12 C11,-6 9,6 0,10 Z','#FBF7F0','#B9AFA2',1)+P('M0,8 L0,-8 M-3,6 L-5,-4 M3,6 L5,-4','none','#A34E7C',1.2)+'</g>'
    k=f'M54,{GY+12} C52,{GY+2} 148,{GY+2} 146,{GY+12} C150,{GY+28} 128,{GY+30} 100,{GY+30} C72,{GY+30} 50,{GY+28} 54,{GY+12} Z'
    return wrap(up,roots(100,GY+24,351,10,104,1.45,1.5)+P(k,'#D2B586','#947044',1.6)+P(f'M72,{GY+6} q5,10 0,22 M92,{GY+5} q5,12 0,24 M112,{GY+5} q5,12 0,24 M130,{GY+7} q5,10 0,20','none','#947044',1.2))
def tree(trunk,seed,n,spread,c,L=(34,46),W=(9,12),top=24,base=150):
    r=random.Random(seed); o=P(f'M94,{GY+4} C97,196 96,172 97,150 L105,150 C105,176 105,200 109,{GY+4} Z',trunk)+P('M101,160 C84,142 68,134 50,128 M101,158 C118,140 134,132 152,126 M100,152 C92,120 84,96 74,74 M102,152 C108,120 118,94 128,70 M101,152 L101,56','none',trunk,5.4); q=[]
    for i in range(n):
        a=r.uniform(0,6.28); k=math.sqrt(r.random()); q.append((101+math.cos(a)*spread*k,(top+base)/2+math.sin(a)*(base-top)/2*k))
    q.sort(key=lambda z:z[1])
    for x,y in q: o+=oval(x,y,math.degrees(math.atan2(x-101,(base+10)-y))*1.0+r.uniform(-34,34),r.uniform(*L),r.uniform(*W),*r.choice(c))
    return o
def clove():
    up=tree('#7A5A3E',31,44,64,[('#4C7A45','#38602F',PALE),(GREEN,GDK,PALE),('#5F8F4C','#47733A','#D6E0B4')],top=34,base=146)
    def bud(x,y,s): return f'<g transform="translate({x} {y}) scale({s})">'+''.join(f'<g transform="rotate({a})">'+P('M-2.6,0 L-3.2,-15 L3.2,-15 L2.6,0 Z',c,'#7E2F2A',.9)+P('M-5,-15 L-3,-20 L0,-16 L3,-20 L5,-15 Z',c,'#7E2F2A',.9)+f'<circle cy="-19.6" r="3.9" fill="{k}" stroke="#7E2F2A" stroke-width=".8"></circle></g>' for a,c,k in((-46,'#C9605A','#EBC9A8'),(-16,'#B9483F','#F0D9BC'),(16,'#C9605A','#EBC9A8'),(46,'#B9483F','#F0D9BC')))+'</g>'
    up+=bud(58,96,1)+bud(142,92,1)+bud(100,60,1.05)+bud(84,134,.9)+bud(126,132,.9)
    dried=''.join(f'<g transform="translate({x} {GY-5}) rotate({a})">'+P('M-2,8 L-2.6,-6 L2.6,-6 L2,8 Z','#5A3420')+P('M-5,-6 L-2.6,-10 L0,-7 L2.6,-10 L5,-6 Z','#5A3420')+'<circle cy="-9.4" r="3.2" fill="#7A4A2C"></circle></g>' for x,a in((40,78),(56,112),(150,70)))
    return wrap(up,roots(100,GY,361,9,150,1.35,2.4))+dried
def nutmeg():
    up=tree('#7A5A3E',41,42,66,[('#4C7A45','#38602F',PALE),(GREEN,GDK,PALE),('#6E9A45',GREEN,'#D6E0B4')],top=32,base=146)
    whole=lambda x,y:P(f'M{x},{y-15} C{x+15},{y-15} {x+16},{y+12} {x},{y+16} C{x-16},{y+12} {x-15},{y-15} {x},{y-15} Z','#E3C36A','#A9832F',1.2)+P(f'M{x-6},{y-7} C{x-9},{y} {x-8},{y+6} {x-5},{y+10}','none','#F6E3A8',2.4)+P(f'M{x},{y-15} l1,-9','none','#7A5A3E',2.4)
    split=f'<g transform="translate(118 134)">'+P('M0,-22 l1,-9','none','#7A5A3E',2.8)+P('M0,-22 C-26,-20 -29,14 -12,25 C-6,16 -4,6 0,-22 Z','#E3C36A','#A9832F',1.3)+P('M0,-22 C26,-20 29,14 12,25 C6,16 4,6 0,-22 Z','#D6B052','#A9832F',1.3)+'<ellipse cy="8" rx="10.5" ry="14.5" fill="#5A3420"></ellipse>'+P('M-10,4 C-6,-2 -4,-7 0,-8 C4,-7 6,-2 10,4 M-10,12 C-5,6 -3,2 0,-6 M10,12 C5,6 3,2 0,-6 M-7,19 C-4,12 -1,6 0,-6 M7,19 C4,12 1,6 0,-6','none','#C23A2C',3.2)+'</g>'
    up+=whole(58,112)+whole(94,82)+whole(148,96)+split
    seed=f'<g transform="translate(46 {GY-10}) rotate(18)"><ellipse rx="13" ry="10" fill="#8A5F3C" stroke="#54361E" stroke-width="1.3"></ellipse>'+P('M-9,-3 q4,3 8,0 M0,4 q4,-3 9,0 M-6,5 q3,2 5,0 M2,-5 q3,2 6,1','none','#54361E',1)+'</g>'
    return wrap(up,roots(100,GY,371,9,150,1.35,2.4))+seed
def saffron():
    up=''
    for a,L in((-34,96),(-22,122),(-9,112),(10,118),(24,124),(36,92)): up+=blade(100,GY+4,a,L,3.6,'#5F8A45','#456C2D',side=False)
    def cup(x,y,s,rot):
        o=P(f'M0,{f((GY-y)/s)} L0,10','none','#E6DCEB',5)
        for a,c in((-38,'#8A6AA8'),(38,'#8A6AA8'),(0,'#9C7DBA')): o+=P('M0,14 C-15,2 -15,-32 0,-48 C15,-32 15,2 0,14 Z',c,'#5F447E',1.1,f'transform="rotate({a})"')
        o+=P('M0,6 C-4,-14 -16,-26 -25,-31 M0,6 C0,-16 2,-34 1,-46 M0,6 C5,-14 17,-24 27,-28','none','#C23A22',3.4)+P('M0,8 L-5,-14 M0,8 L6,-13','none','#E8B23A',2.6)
        for a,c in((-17,'#B29AD0'),(18,'#A88EC8')): o+=P('M0,14 C-12,4 -13,-20 -2,-32 C10,-22 11,2 0,14 Z',c,'#5F447E',1.1,f'transform="rotate({a}) translate(0 3)" opacity=".94"')+P(f'M0,10 L0,-22','none','#6E5290',.9,f'transform="rotate({a})"')
        return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">{o}</g>'
    up+=cup(68,150,.96,-7)+cup(134,158,.9,8)+cup(101,112,1.12,0)
    corm=P(f'M100,{GY+16} C132,{GY+16} 142,{GY+40} 128,{GY+56} C118,{GY+66} 82,{GY+66} 72,{GY+56} C58,{GY+40} 68,{GY+16} 100,{GY+16} Z','#C49A66','#7E5A30',1.8)+P(f'M100,{GY+18} C84,{GY+30} 82,{GY+48} 88,{GY+62} M100,{GY+18} C116,{GY+30} 118,{GY+48} 112,{GY+62} M74,{GY+28} C70,{GY+40} 72,{GY+48} 76,{GY+56} M126,{GY+28} C130,{GY+40} 128,{GY+48} 124,{GY+56} M66,{GY+42} C86,{GY+48} 114,{GY+48} 134,{GY+42}','none','#7E5A30',1.1)
    return wrap(up,roots(100,GY+62,381,11,76,1.5,1.2)+P(f'M96,{GY} L104,{GY} L105,{GY+20} L95,{GY+20} Z','#E9DFC9')+corm)
def chili():
    up=P('M100,232 C100,200 98,180 100,156 M100,166 C88,144 76,132 66,112 M100,166 C112,144 124,132 136,110 M100,156 L100,88','none','#5F7F3F',4.6)
    for a in((66,114,-74,44,14),(68,112,-26,48,15),(136,112,72,44,14),(134,112,24,48,15),(100,92,-34,46,15),(100,92,34,46,15),(100,90,0,48,14),(96,150,-80,42,13),(104,150,80,42,13),(98,192,-72,36,12),(102,190,74,36,12)): up+=blade(*a)
    def fr(x,y,rot,s,c,h): return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'+P('M0,-12 C1,-6 0,-3 0,0','none','#5F7F3F',2.8)+P('M-7,0 C-10,20 -5,44 5,60 C8,46 10,18 7,0 Z',c)+P('M-3.6,6 C-5,20 -3,34 1,44','none',h,2)+P('M-8,1 C-6,-6 6,-6 8,1 C4,3 -4,3 -8,1 Z','#6E9A45')+'</g>'
    for a in((70,136,8,.94,'#B5301F','#E58A70'),(84,120,-4,.82,'#B5301F','#E58A70'),(132,134,-8,.98,'#B5301F','#E58A70'),(118,124,6,.8,'#5F8A40','#A9C67E'),(86,172,10,.8,'#5F8A40','#A9C67E'),(118,170,-10,.88,'#C9562F','#EFB08C')): up+=fr(*a)
    return wrap(up+star(100,132,.62,'#FBF7F2','#B9AFA2'),roots(100,GY,391,7,128,1.2))
def mustard():
    r=random.Random(23); up=P('M100,232 C101,180 99,120 100,56 M100,176 C88,148 76,124 66,92 M100,166 C112,140 126,116 136,84','none','#7FA84F',3.6)
    for a in((99,214,-62,60,19),(101,208,62,60,19),(99,186,-44,44,13),(101,180,46,44,13)): up+=blade(*a,'#7BA65A','#5F8A45')
    for x0,y0,x1,y1 in((100,150,100,66),(84,138,68,100),(116,132,133,94)):
        for i in range(6):
            t=i/6; x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; sd=1 if i%2 else -1; up+=P(f'M{pt(x,y)} q{sd*5},-2 {sd*8},-8','none','#7FA84F',1.4)+P(f'M{f(x+sd*8)},{f(y-8)} c{sd*4},-6 {sd*5},-15 {sd*6},-24 c{-sd*6},5 {-sd*9},14 {-sd*6},24 Z','#9CBB72','#6B8F45',.8)
    def fl(x,y,s): return f'<g transform="translate({f(x)} {f(y)}) rotate({f(r.uniform(0,80))}) scale({s})">'+''.join(f'<ellipse cy="-6" rx="4.4" ry="6.2" fill="#EBC63C" stroke="#C49A22" stroke-width=".7" transform="rotate({q})"></ellipse>' for q in(0,90,180,270))+'<circle r="2" fill="#8DB45F"></circle></g>'
    for cx,cy in((100,50),(66,86),(136,78)):
        for dx,dy in((0,-12),(-12,-4),(12,-5),(-7,8),(8,8),(0,0)): up+=fl(cx+dx,cy+dy,.92)
    seeds=''.join(f'<circle cx="{x}" cy="{y}" r="3.7" fill="{c}" stroke="#7E5A22" stroke-width=".8"></circle>' for x,y,c in((44,GY-4,'#D9A93A'),(53,GY-4,'#C98F2C'),(49,GY-10,'#E3BC5A'),(150,GY-4,'#5A3A20'),(158,GY-4,'#D9A93A'),(143,GY-4,'#C98F2C')))
    return wrap(up,P(f'M96,{GY} C97,{GY+40} 99,{GY+80} 100,{GY+118} C101,{GY+80} 103,{GY+40} 104,{GY} Z','#D9C197')+roots(100,GY+6,401,6,110,1.05,1.3))+seeds
PL.update({'cabbage':cabbage,'cauliflower':cauliflower,'celery':celery,'eggplant':eggplant,'zucchini':zucchini,'pumpkin':pumpkin,'asparagus':asparagus,'peas':peas,'okra':okra,'fennel':fennel,
  'turmeric':turmeric,'black-pepper':black_pepper,'cumin':cumin,'cinnamon':cinnamon,'cardamom':cardamom,'clove':clove,'nutmeg':nutmeg,'saffron':saffron,'green-chili':chili,'mustard-seed':mustard})

# ---------- ten more vegetables ----------
def leek():
    up=''
    for i,(a,L) in enumerate(((-46,112),(46,114),(-30,142),(30,144),(-14,162),(14,164),(0,150))):
        y=GY-46-i*5; up+=f'<g transform="translate(100 {y}) rotate({a})">'+P(f'M-6,6 C-9,{f(-L*.4)} -8,{f(-L*.76)} 0,{-L} C8,{f(-L*.76)} 9,{f(-L*.4)} 6,6 Z',['#5F8F62','#4F7F55','#6E9C6C'][i%3],'#3F6B47',1)+P(f'M0,4 L0,{f(-L*.92)}','none','#BFD8B4',1.2)+'</g>'
    shaft=P(f'M87,{GY-78} C86,{GY-30} 84,{GY+20} 82,{GY+54} C82,{GY+72} 118,{GY+72} 118,{GY+54} C116,{GY+20} 114,{GY-30} 113,{GY-78} Z','#F6F3E2','#A9BF84',1.5)+P(f'M87,{GY-78} C86,{GY-44} 86,{GY-22} 85,{GY-4} L115,{GY-4} C114,{GY-22} 114,{GY-44} 113,{GY-78} Z','#C3D9A2')+P(f'M94,{GY-76} C93,{GY-20} 92,{GY+30} 91,{GY+62} M106,{GY-76} C107,{GY-20} 108,{GY+30} 109,{GY+62} M100,{GY-60} L100,{GY+64}','none','#A9BF84',1.2)
    return wrap(up,roots(100,GY+66,411,13,78,1.7,1.4)+shaft)
def daikon():
    up=''
    for a,L,W in((-50,104,15),(48,106,15),(-30,138,17),(28,140,17),(-10,156,18),(10,150,17)):
        o=P(f'M0,0 L0,{f(-L*.9)}','none','#B8CF8E',3.6)
        for t in(.24,.36,.48,.6):
            for sd in(-1,1): o+=blade(0,-L*t,sd*62,20+t*16,8.5,*((GREEN,GDK) if sd>0 else ('#6E9A45',GREEN)),side=False)
        up+=f'<g transform="translate(100 {GY-16}) rotate({a})">{o}{blade(0,-L*.62,0,L*.38,W)}</g>'
    down=roots(100,GY+132,421,4,34,1.1,1,RT)+P(f'M100,{GY-22} C126,{GY-22} 129,{GY-4} 128,{GY+30} C127,{GY+84} 116,{GY+126} 101,{GY+162} C88,{GY+126} 75,{GY+84} 73,{GY+30} C71,{GY-4} 76,{GY-22} 100,{GY-22} Z','#F8F5EA','#B9B08E',1.8)
    down+=P(f'M76,{GY-12} C79,{GY-20} 88,{GY-22} 100,{GY-22} C114,{GY-22} 125,{GY-19} 127,{GY-8} C116,{GY-3} 88,{GY-3} 76,{GY-12} Z','#CFE0AE')+P(f'M116,{GY-16} C126,{GY+20} 122,{GY+80} 103,{GY+150} C118,{GY+122} 127,{GY+80} 128,{GY+30} C129,{GY+4} 127,{GY-14} 116,{GY-16} Z','#E4DDC6')+P(f'M82,{GY+18} h9 M108,{GY+38} h9 M84,{GY+62} h8 M106,{GY+84} h7 M92,{GY+108} h7','none','#B9B08E',1.3)
    return wrap(up,down)
def bud(x,y,s,op=False):
    """an artichoke: scales in rows, or a thistle flower once it opens"""
    o=P('M0,30 L0,12','none','#7F9A6A',7)
    if op:
        r=random.Random(7); o+=P(' '.join(f'M0,-4 L{f(math.sin(t)*r.uniform(22,30))},{f(-6-math.cos(t)*r.uniform(26,36))}' for t in[(-1.25+2.5*i/34) for i in range(35)]),'none','#8A5FA8',2.4)+P(' '.join(f'M0,-4 L{f(math.sin(t)*24)},{f(-8-math.cos(t)*24)}' for t in[(-1+2*i/14) for i in range(15)]),'none','#B79AD0',1.4)
    for row,(n,yy,w,sz) in enumerate(((3,-14,9,19),(4,-4,17,20),(5,6,22,19),(4,15,17,16))):
        if op and row==0: continue
        for i in range(n):
            dx=-w+2*w*i/(n-1); o+=f'<g transform="translate({f(dx)} {yy}) rotate({f(dx*1.1)})">'+P(f'M-8,5 C-10,{f(-sz*.4)} -4,{f(-sz*.8)} 0,{-sz} C4,{f(-sz*.8)} 10,{f(-sz*.4)} 8,5 C3,9 -3,9 -8,5 Z',('#8FB07C','#7FA26E','#A3C08E')[(i+row)%3],'#54764C',1.2)+P(f'M0,{-sz} l0,-3','none','#7A5F88',1.8)+'</g>'
    return f'<g transform="translate({x} {y}) scale({s})">{o}</g>'
def artichoke():
    up=''
    for i,(a,L) in enumerate(((-74,104),(74,104),(-54,124),(54,124),(-34,128),(34,128))):
        o=P(f'M0,0 L0,{f(-L*.94)}','none','#C3D3B4',3.4)
        for t in(.24,.4,.56,.7,.82):
            for sd in(-1,1): o+=f'<g transform="translate(0 {f(-L*t)}) rotate({sd*(66-t*22)})">'+P(f'M0,3 C-7,-2 -8,-12 -5,-17 L-8,-22 L-2,-23 L0,-{34-t*12:.0f} L3,-23 L8,-22 L5,-17 C8,-12 7,-2 0,3 Z',('#86A584','#7A9A7A')[i%2],'#5F7F62',.9)+'</g>'
        up+=f'<g transform="translate(100 {GY}) rotate({a})">{o}{blade(0,-L*.84,0,24,8,"#86A584","#6E8F70",side=False)}</g>'
    up+=P(f'M100,{GY} C100,180 100,130 100,84 M100,176 C90,150 72,138 62,124 M100,168 C112,144 130,132 140,112','none','#7F9A6A',7)
    up+=bud(62,104,.8)+bud(141,92,.86,True)+bud(100,56,1.14)
    return wrap(up,P(f'M94,{GY} C95,{GY+30} 98,{GY+70} 100,{GY+110} C102,{GY+70} 105,{GY+30} 106,{GY} Z','#C9AE82')+roots(100,GY+4,431,7,128,1.3,2))
def brussels_sprouts():
    up=''
    for a,L,W in((-72,64,20),(72,64,20),(-46,78,23),(46,78,23),(-18,80,23),(20,80,23)): up+=f'<g transform="translate(0 {-GY+88})">'+wide_leaf(a,L,W,'#6F9A78','#4B7254','#D5E6C6',int(a+90),0)+'</g>'
    up+=P(f'M91,{GY+2} C93,170 94,120 95,78 L105,78 C106,120 107,170 109,{GY+2} Z','#B9CC93','#7F9A5C',1.4)
    r=random.Random(12)
    for i in range(9):
        y=GY-12-i*14.4
        for dx in(-17,0,17):
            q=(9.6-i*.36)*(1 if dx else 1.02); yy=y+(6 if dx==0 else 0)+r.uniform(-1.5,1.5); up+=f'<g transform="translate({f(100+dx*(1-i*.02))} {f(yy)}) scale({f(q/10)})">'+P('M0,10 C-11,9 -12,-7 0,-11 C12,-7 11,9 0,10 Z',('#8FBA68','#A3C97C','#7FAB5C')[(i+dx)%3],'#55803A',1.1)+P('M0,10 C-5,3 -4,-6 0,-11 M0,10 C6,2 6,-4 3,-9 M-8,4 C-4,0 -3,-5 -4,-9','none','#D6EABB',1.1)+'</g>'
    return wrap(up,roots(100,GY,441,8,118,1.25))
def green_beans():
    up=twinepole(100,14,GY)+P('M100,230 C78,208 122,190 100,164 C78,140 122,118 100,92 C80,70 118,54 100,28','none','#6C8C48',3.8)
    for a in((92,206,-80,.8),(108,182,74,.84),(90,144,-74,.94),(108,118,76,.94),(92,78,-64,.84),(104,46,48,.7),(100,32,-18,.56)): up+=trif(*a)
    def pod(x,y,rot,L,c): return f'<g transform="translate({x} {y}) rotate({rot})">'+P('M0,-10 L0,1','none','#6C8C48',2)+P(f'M-3.6,0 C-6,{f(L*.3)} -5,{f(L*.75)} 1,{L} C5,{f(L*.75)} 5,{f(L*.3)} 3.6,0 Z',c,'#4F7A35',1)+P(f'M-1.4,5 C-3,{f(L*.35)} -2.4,{f(L*.7)} 0,{f(L*.88)}','none','#C6E09A',1.5)+'</g>'
    for a in((72,150,8,64,'#7FB050'),(80,152,2,58,'#6FA341'),(126,124,-8,66,'#7FB050'),(134,126,-14,58,'#8DBB5C'),(118,128,0,54,'#6FA341'),(70,88,8,44,'#7FB050'),(128,184,-8,42,'#8DBB5C')): up+=pod(*a)
    up+=flower(80,108,.72,'#F3ECF1')+flower(122,70,.66,'#F3ECF1')
    r=random.Random(14); nod=''.join(f'<circle cx="{f(100+r.uniform(-44,44)*(.4+q/9))}" cy="{f(GY+22+q*11)}" r="{f(r.uniform(2.8,4.6))}" fill="#D09A92"></circle>' for q in range(8))
    return wrap(up,roots(100,GY,451,7,132,1.2)+nod)
def spoon(rot,L,W,stem,c,d,v,sw=9):
    """a thick pale stalk that opens into a rounded leaf"""
    return f'<g transform="translate(100 {GY-2}) rotate({rot})">'+P(f'M{-sw},0 C{-sw*1.15:.1f},{f(-L*.2)} {f(-sw*.5)},{f(-L*.4)} -2.4,{f(-L*.56)} L2.4,{f(-L*.56)} C{f(sw*.5)},{f(-L*.4)} {sw*1.15:.1f},{f(-L*.2)} {sw},0 Z',stem,d,1)+P(f'M0,{f(-L*.36)} C{f(-W*.9)},{f(-L*.36)} {f(-W*1.1)},{f(-L*.86)} 0,{-L} C{f(W*1.1)},{f(-L*.86)} {f(W*.9)},{f(-L*.36)} 0,{f(-L*.36)} Z',c,d,1.3)+P(f'M-2.6,{f(-L*.36)} L0,{f(-L*.9)} L2.6,{f(-L*.36)} Z',stem)+P(' '.join(f'M0,{f(-L*t)} Q{f(k*W*.4)},{f(-L*(t+.05))} {f(k*W*.7)},{f(-L*(t+.13))}' for t in(.46,.58,.7) for k in(-1,1)),'none',v,1.6)+'</g>'
def bok_choy():
    up=''.join(spoon(a,L,W,'#F1F4E4',*(('#4F8A3E','#38692C','#DCEBC4') if i%2 else ('#5F9A4A','#3F7232','#DCEBC4')),sw=11) for i,(a,L,W) in enumerate(((-62,118,29),(62,118,29),(-42,142,31),(42,142,31),(-21,158,31),(21,158,31),(0,162,31))))
    up+=P(f'M72,{GY-30} C68,{GY-6} 82,{GY+8} 100,{GY+8} C118,{GY+8} 132,{GY-6} 128,{GY-30} C120,{GY-14} 112,{GY-6} 100,{GY-4} C88,{GY-6} 80,{GY-14} 72,{GY-30} Z','#F8F9EF','#B9CF98',1.3)
    return wrap(up,roots(100,GY+6,461,9,104,1.35,1.4))
def parsnip():
    up=''
    for a,L in((-48,112),(46,116),(-27,146),(25,150),(-7,164),(9,158)):
        o=P(f'M0,0 L0,{f(-L*.92)}','none','#8DB45F',3.4)
        for t in(.44,.62,.78):
            for sd in(-1,1): o+=f'<g transform="translate(0 {f(-L*t)}) rotate({sd*66}) scale({f(1.02-t*.4)})">'+P('M0,2 C-7,-1 -11,-8 -9,-14 L-13,-18 L-8,-22 L-9,-28 L-3,-29 L0,-37 L3,-29 L9,-28 L8,-22 L13,-18 L9,-14 C11,-8 7,-1 0,2 Z',GREEN if sd>0 else '#6E9A45',GDK,.8)+P('M0,0 L0,-30 M0,-12 L-7,-18 M0,-12 L7,-18','none',PALE,1)+'</g>'
        o+=f'<g transform="translate(0 {f(-L*.88)}) scale(.9)">'+P('M0,2 C-7,-1 -11,-8 -9,-14 L-13,-18 L-8,-22 L-9,-28 L-3,-29 L0,-37 L3,-29 L9,-28 L8,-22 L13,-18 L9,-14 C11,-8 7,-1 0,2 Z',GREEN,GDK,.8)+P('M0,0 L0,-30','none',PALE,1)+'</g>'
        up+=f'<g transform="translate(100 {GY-8}) rotate({a})">{o}</g>'
    down=P(f'M100,{GY-10} C130,{GY-12} 136,{GY+4} 130,{GY+26} C122,{GY+66} 108,{GY+116} 99,{GY+172} C92,{GY+116} 78,{GY+66} 70,{GY+26} C64,{GY+4} 70,{GY-12} 100,{GY-10} Z','#EBDDB4','#A98F55',1.8)+P(f'M118,{GY-7} C124,{GY+24} 112,{GY+90} 100,{GY+160} C110,{GY+110} 122,{GY+66} 130,{GY+26} C135,{GY+6} 131,{GY-5} 118,{GY-7} Z','#D6C28E')+P(f'M74,{GY+10} h14 M110,{GY+16} h15 M77,{GY+30} h10 M106,{GY+40} h14 M82,{GY+54} h10 M104,{GY+68} h10 M88,{GY+82} h8 M100,{GY+100} h7 M84,{GY-2} C90,{GY+4} 110,{GY+4} 116,{GY-2}','none','#A98F55',1.3)
    hair=P(f'M74,{GY+42} q-14,8 -22,22 M124,{GY+50} q13,10 18,26 M82,{GY+78} q-12,10 -16,24 M112,{GY+94} q11,10 14,22','none',RT,1.2)
    return wrap(up,hair+down)
def turnip():
    up=''
    for a,L,W in((-52,106,15),(50,108,15),(-32,138,17),(30,140,17),(-11,152,18),(11,148,18)):
        o=P(f'M0,0 L0,{f(-L*.6)}','none','#B5C98A',4)
        for t in(.26,.4,.52):
            for sd in(-1,1): o+=blade(0,-L*t,sd*60,14+t*22,7.5,*((GREEN,GDK) if sd>0 else ('#6E9A45',GREEN)),side=False)
        up+=f'<g transform="translate(100 {GY-22}) rotate({a})">{o}{blade(0,-L*.52,0,L*.5,W)}</g>'
    body=f'M100,{GY-28} C146,{GY-28} 158,{GY+2} 148,{GY+28} C138,{GY+50} 112,{GY+56} 104,{GY+68} C101,{GY+84} 100,{GY+104} 98,{GY+130} C97,{GY+104} 97,{GY+84} 94,{GY+68} C86,{GY+56} 62,{GY+50} 52,{GY+28} C42,{GY+2} 54,{GY-28} 100,{GY-28} Z'
    down=roots(99,GY+90,471,3,50,1.1,1,RT)+P(body,'#F6F1E4','#9A7F8F',1.8)+P(f'M49,{GY+10} C46,{GY-16} 66,{GY-28} 100,{GY-28} C134,{GY-28} 154,{GY-16} 151,{GY+10} C140,{GY+2} 128,{GY+12} 116,{GY+4} C104,{GY-2} 92,{GY+12} 80,{GY+5} C68,{GY} 58,{GY+4} 49,{GY+10} Z','#A35A86')+P(f'M62,{GY-6} C56,{GY+6} 58,{GY+20} 66,{GY+32}','none','#E8CFDD',3.6)+P(f'M78,{GY-20} C90,{GY-15} 110,{GY-15} 122,{GY-20} M96,{GY+84} h6 M96,{GY+98} h5','none','#7E3F66',1.3)
    return wrap(up,down)
def chard():
    up=''
    for i,(a,L,W,st) in enumerate(((-60,116,24,'#D9A23A'),(60,118,24,'#C23A52'),(-40,150,28,'#C23A52'),(40,150,28,'#E07A3A'),(-19,172,29,'#E8C14A'),(20,172,29,'#D8518A'),(0,180,29,'#C23A52'))):
        c,d=(('#4F7F3C','#38602C'),('#5F8F45','#44703A'))[i%2]
        r=random.Random(i+60); N=20; side=lambda sd:[(sd*W*max(0,math.sin(math.pi*(.08+.92*k/N)))**.62*(1.08 if k%2 else .9),-L*(.36+.64*k/N)) for k in range(N+1)]
        up+=f'<g transform="translate(100 {GY-2}) rotate({a})">'+P(f'M0,{f(-L*.34)} L'+' L'.join(pt(*q) for q in side(-1))+' L'+' L'.join(pt(*q) for q in side(1)[::-1])+' Z',c,d,1.4)+P(f'M-5,0 C-5,{f(-L*.3)} -2.6,{f(-L*.7)} 0,{f(-L*.94)} C2.6,{f(-L*.7)} 5,{f(-L*.3)} 5,0 Z',st)+P(' '.join(f'M0,{f(-L*t)} Q{f(k*W*.36)},{f(-L*(t+.05))} {f(k*W*.72)},{f(-L*(t+.15))}' for t in(.44,.56,.68,.79) for k in(-1,1)),'none',st,1.8)+'</g>'
    return wrap(up,P(f'M86,{GY-6} C86,{GY+26} 95,{GY+70} 99,{GY+112} C103,{GY+70} 114,{GY+26} 114,{GY-6} Z','#D9B98A','#9A7443',1.4)+roots(100,GY+30,481,6,92,1.15,1.3))
def arugula():
    up=''
    def lobes(rot,L,c,d):
        o=P(f'M0,0 L0,{f(-L*.94)}','none','#9CBB72',2.6)
        for t,k in((.3,.5),(.45,.72),(.6,.92)):
            for sd in(-1,1): o+=f'<g transform="translate(0 {f(-L*t)}) rotate({sd*62}) scale({k})">'+P('M0,4 C-7,2 -9,-8 -7,-15 C-6,-22 6,-22 7,-15 C9,-8 7,2 0,4 Z',c)+'</g>'
        return f'<g transform="translate(100 {GY-2}) rotate({rot})">{o}'+P(f'M0,{f(-L*.6)} C-14,{f(-L*.64)} -17,{f(-L*.86)} -9,{f(-L*.96)} C-4,{f(-L*1.02)} 4,{f(-L*1.02)} 9,{f(-L*.96)} C17,{f(-L*.86)} 14,{f(-L*.64)} 0,{f(-L*.6)} Z',c,d,.8)+P(f'M0,{f(-L*.3)} L0,{f(-L*.95)} M0,{f(-L*.74)} L-7,{f(-L*.84)} M0,{f(-L*.74)} L7,{f(-L*.84)}','none',PALE,1.2)+'</g>'
    for i,(a,L) in enumerate(((-74,84),(74,84),(-52,104),(52,106),(-31,118),(31,118),(-10,122))): up+=lobes(a,L,*(('#5F8F45','#44703A') if i%2 else ('#6FA04E','#4F7F3C')))
    up+=P(f'M102,{GY-2} C104,170 106,110 108,58 M105,130 C114,116 122,104 128,90 M104,150 C94,132 88,118 82,104','none','#8DB45F',2.8)
    def fl(x,y,s): return f'<g transform="translate({x} {y}) scale({s})">'+''.join(f'<g transform="rotate({q})">'+P('M0,0 C-7,-5 -7,-15 0,-17 C7,-15 7,-5 0,0 Z','#FBF6E3','#C9B98A',.8)+P('M0,-2 L0,-14 M0,-7 L-3,-12 M0,-7 L3,-12','none','#7A5F88',.8)+'</g>' for q in(45,135,225,315))+'<circle r="2.2" fill="#C9CF6E"></circle></g>'
    for a in((108,52,1),(98,62,.8),(119,64,.8),(129,84,.84),(81,98,.84)): up+=fl(*a)
    return wrap(up,P(f'M97,{GY-2} C98,{GY+34} 99,{GY+66} 100,{GY+98} C101,{GY+66} 102,{GY+34} 103,{GY-2} Z','#D9C197')+roots(100,GY+6,491,6,96,1.1,1.2))
PL.update({'leek':leek,'daikon':daikon,'artichoke':artichoke,'brussels-sprouts':brussels_sprouts,'green-beans':green_beans,'bok-choy':bok_choy,'parsnip':parsnip,'turnip':turnip,'chard':chard,'arugula':arugula})


def smaller(draw,k):
    """scales a wide plant about its soil line so it fits the 200-wide box"""
    return lambda: f'<g transform="translate({f(100-100*k)} {f(GY-GY*k)}) scale({k})">{draw()}</g>'
for name,k in(('zucchini',.8),('cauliflower',.86),('sweet-potato',.9),('kale',.9)): PL[name]=smaller(PL[name],k)

def vine(pts,w,h,s,rw,seed=8,n=30,start=.7,end=.35,at=None):
    """a rope with n knots, and for each knot the stem and leaves that grow over it"""
    r=random.Random(seed); path=Path(pts); gap=path.len/(n-1+start+end); K=[gap*(start+i) for i in range(n)]
    if at: K=[path.L[min(range(len(path.p)),key=lambda j:math.dist(path.p[j],q))] for q in at]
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
    worm='<g class="worm"><path d="M506,146 c14,-14 26,12 40,-1 c12,-12 26,10 38,-3" fill="none" stroke="#C08F7C" stroke-width="7" stroke-linecap="round"></path><path d="M526,144 l2,-6 M532,146 l3,-6" stroke="#D9AF9E" stroke-width="2"></path></g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 230" preserveAspectRatio="xMidYMin slice" aria-hidden="true">{t}{s}{worm}</svg>'

def save(name,text):
    p=os.path.join(OUT,name); os.makedirs(os.path.dirname(p),exist_ok=True)
    with open(p,'w') as h: h.write(text+'\n')

if __name__=='__main__':
    for k,draw in PL.items(): save(f'plants/{k}.svg',f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 420" aria-hidden="true">{draw()}</svg>')
    for k,draw in(('vata',vata),('pitta',pitta),('kapha',kapha)): save(f'creatures/{k}.svg',draw(k))
    wide=[(-20,30),(130,54),(270,30),(400,54),(540,30),(680,54),(810,30),(950,54),(1080,30),(1200,50),(1310,34)]
    narrow=[(-6,14),(50,22),(110,13),(170,22),(230,13),(290,22),(345,13),(396,18)]
    save('vine-wide.json',json.dumps(vine(wide,1280,104,.6,4),separators=(',',':')))
    save('vine-narrow.json',json.dumps(vine(narrow,390,56,.3,2.2),separators=(',',':')))
    # the frame around Today: up the left side, across the top, down the right
    left=[(72,560),(44,480),(84,396),(42,312),(78,228),(40,146),(48,74),(-24,14)]
    right=[(164,14),(92,74),(100,146),(62,228),(98,312),(56,396),(96,480),(68,560)]
    tall=lambda p:[(x,y*1.044) for x,y in p]
    save('vine-left.json',json.dumps(vine(tall(left),140,564,.78,4.4,seed=5,n=7,start=.55,end=.5),separators=(',',':')))
    save('vine-top.json',json.dumps(vine(wide,1280,104,.7,4.4,seed=8,n=16),separators=(',',':')))
    save('vine-right.json',json.dumps(vine(tall(right),140,564,.78,4.4,seed=9,n=7,start=.5,end=.55),separators=(',',':')))
    # the week page: every knot sits where its plant's name can be read
    row=lambda y,a,b,n=6,am=9:[(a+(b-a)*i/n,y+(am if i%2 else -am)) for i in range(n+1)]
    big=[(-24,64)]+row(74,60,1140)+[(1236,120),(1250,190),(1200,262)]+row(290,1110,130)+[(44,340),(28,410),(76,482)]+row(508,150,1200)+[(1310,520)]
    bigat=[(86+118*i,74) for i in range(10)]+[(1140-114*i,290) for i in range(10)]+[(150+116*i,508) for i in range(10)]
    save('vine-week-wide.json',json.dumps(vine(big,1280,650,1.08,6,seed=21,at=bigat),separators=(',',':')))
    small=[(-14,46)]+row(50,30,330,4,5)+[(376,84),(372,128)]+row(166,330,50,4,5)+[(14,200),(16,246)]+row(284,60,330,4,5)+[(378,318),(374,364)]+row(402,330,50,4,5)+[(14,436),(16,482)]+row(520,60,330,4,5)+[(378,554),(374,600)]+row(638,330,40,4,5)+[(-14,640)]
    smallat=[p for j in range(6) for p in [((40+72*i) if j%2==0 else (330-70*i),50+118*j) for i in range(5)]]
    save('vine-week-narrow.json',json.dumps(vine(small,390,730,.7,4,seed=21,at=smallat),separators=(',',':')))
    save('soil.svg',soil())
