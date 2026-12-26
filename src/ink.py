"""鋼筆手繪的筆觸：粗細不勻的線、排線和小記號。"""
import math,random,json
R=random.Random(7); RED='#8f1620'; K='#1c1a1a'; GY='#5e5a5a'
f=lambda v:('%.1f'%v).rstrip('0').rstrip('.')
def sm(p,closed=False,step=5):
    n=len(p);o=[];rng=range(n if closed else n-1)
    for i in rng:
        a,b,c,d=(p[(i-1)%n],p[i],p[(i+1)%n],p[(i+2)%n]) if closed else (p[max(0,i-1)],p[i],p[i+1],p[min(n-1,i+2)])
        k=max(2,int(math.dist(b,c)/step))
        for j in range(k):
            t=j/k;o.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in(0,1)))
    o.append(p[0] if closed else p[-1]);return o
def ink(p,w=2,closed=False,j=.8,smooth=True):
    s=sm(p,closed) if smooth else p; n=len(s)
    if n<2:return ''
    a,b,c=(R.uniform(0,6.3) for _ in'abc');L=[];M=[]
    for i,(x,y) in enumerate(s):
        x0,y0=s[max(0,i-1)];x1,y1=s[min(n-1,i+1)];d=math.hypot(x1-x0,y1-y0) or 1;nx,ny=-(y1-y0)/d,(x1-x0)/d
        o=j*(math.sin(i*.55+a)*.6+math.sin(i*1.31+b)*.5);h=w/2*(.72+.4*math.sin(i*.8+c)+R.uniform(-.12,.2))
        if not closed and i in(0,n-1):h*=.4
        L.append((x+nx*(o+h),y+ny*(o+h)));M.append((x+nx*(o-h),y+ny*(o-h)))
    return 'M'+'L'.join(f(x)+' '+f(y) for x,y in L+M[::-1])+'Z'
def pip(x,y,P):
    r=False;j=len(P)-1
    for i in range(len(P)):
        a,b=P[i];c,d=P[j]
        if (b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a:r=not r
        j=i
    return r
def grain(P,ang=60,sp=7,w=2,m=4,wob=3,gap=.12):
    S=sm(P,True);cx=sum(x for x,y in S)/len(S);cy=sum(y for x,y in S)/len(S);r=max(math.dist((cx,cy),q) for q in S)
    ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang));d='';v=-r;ph=R.uniform(0,6)
    while v<r:
        run=[];u=-r
        while u<=r+4:
            vv=v+wob*math.sin(u*.09+ph+v*.05);x=cx+u*ca-vv*sa;y=cy+u*sa+vv*ca
            ok=all(pip(x+m*math.cos(t),y+m*math.sin(t),S) for t in(0,1.57,3.14,4.71)) and R.random()>gap*.35
            if ok:run.append((x,y))
            if(not ok or u>r)and run:
                if len(run)>2:d+=ink(run,w*R.uniform(.7,1.25),j=.5,smooth=False)
                run=[]
            u+=4
        v+=sp*R.uniform(.8,1.25)
    return d
class Sk:
    def __init__(s):s.o=[]
    def shape(s,P,ang=None,w=2.1,fill='#fff',c=K,**k):
        s.o.append((''.join(('M' if i==0 else 'L')+f(x)+' '+f(y) for i,(x,y) in enumerate(sm(P,True)))+'Z',fill));d=ink(P,w,True)
        if ang is not None:d+=grain(P,ang,**k)
        s.o.append((d,c));return s
    def line(s,P,w=2,c=K):s.o.append((ink(P,w),c));return s
    def ground(s,x0,x1,y):
        d=ink([(x0,y),((x0+x1)/2,y+2),(x1,y-1)],2.6);x=x0
        while x<x1-8:
            d+=ink([(x,y+R.uniform(4,7)),(x+R.uniform(7,13),y+R.uniform(1,3))],2.4);x+=R.uniform(3.5,6)
        s.o.append((d,K));return s
    def mark(s,t,x,y,z):
        p=[]
        if t=='spiral':p=[[(x+z*q/14*math.cos(q*.75),y+z*q/14*math.sin(q*.75)) for q in range(1,15)]]
        if t=='ray':p=[[(x+z*.35*math.cos(a),y+z*.35*math.sin(a)),(x+z*math.cos(a+.1),y+z*math.sin(a+.1))] for a in [k*1.047+.2 for k in range(6)]]
        if t=='moon':p=[[(x+z*.4,y-z),(x-z*.55,y-z*.45),(x-z*.5,y+z*.6),(x+z*.5,y+z)],[(x+z*.4,y-z),(x+z*.0,y-z*.1),(x+z*.5,y+z)]]
        if t=='sprig':p=[[(x-z,y+z),(x,y),(x+z*.7,y-z)],[(x-z*.2,y+z*.2),(x-z*.7,y-z*.5)],[(x+.1*z,y-z*.1),(x+z*.9,y+z*.1)],[(x-z*.6,y+z*.6),(x+z*.1,y+z*.8)]]
        if t=='wave':p=[[(x-z,y),(x-z*.5,y-z*.5),(x,y),(x+z*.5,y+z*.5),(x+z,y)],[(x-z*.8,y+z*.7),(x-z*.3,y+z*.3),(x+z*.2,y+z*.8),(x+z*.7,y+z*1.1)]]
        if t=='drop':p=[[(x,y-z),(x+z*.6,y+z*.3),(x,y+z*.85),(x-z*.6,y+z*.3),(x,y-z)]]
        s.o.append((''.join(ink(q,max(1.6,z*.2),j=.4) for q in p),RED));return s
    def svg(s,w,h,st='',label=''):
        g=[]
        for d,c in s.o:
            if g and g[-1][1]==c and c!='#fff':g[-1][0]+=d
            else:g.append([d,c])
        a=f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
        return f'<svg {a} width="{w}" height="{h}" viewBox="0 0 {w} {h}" style="display: block; {st}">'+''.join(f'<path d="{d}" fill="{c}"/>' for d,c in g)+'</svg>'
def leafp(x,y,a,L,W):
    c,s=math.cos(math.radians(a)),math.sin(math.radians(a));return[(x+u*c-v*s,y+u*s+v*c) for u,v in[(0,0),(L*.3,-W),(L*.7,-W*.8),(L,0),(L*.68,W*.8),(L*.28,W)]]
# scenes
