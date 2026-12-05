import cv2, math, numpy as np
from functools import lru_cache

def hexc(h):
    h=h.lstrip('#'); return (int(h[4:6],16),int(h[2:4],16),int(h[0:2],16))  # BGR
def mix(a,b,p): p=max(0,min(1,p)); return tuple(int(a[i]+(b[i]-a[i])*p) for i in range(3))
def clamp(x,a=0.0,b=1.0): return max(a,min(b,x))
def ease(p): p=clamp(p); return p*p*(3-2*p)
def seg(p,a,b): return clamp((p-a)/(b-a)) if b!=a else 0.0
def lerp(a,b,p): return a+(b-a)*p
OUT=hexc('#22201f'); FACE=hexc('#f8f5ec'); WHITE=hexc('#ffffff')

class Ctx:
    def __init__(s,W=960,H=540,boil=0):
        s.W=W;s.H=H;s.S=W/1920.0;s.boil=boil
        s.img=np.zeros((H,W,3),np.uint8)
        s.cx=960;s.cy=540;s.z=1.0;s.par=1.0
        s.shadow=hexc('#7f9a5c'); s.smokec=hexc('#e6e3dc')
    def cam(s,cx=960,cy=540,z=1.0): s.cx,s.cy,s.z=cx,cy,z
    def _cam(s):
        p=s.par; return 960+(s.cx-960)*p, 540+(s.cy-540)*p, 1+(s.z-1)*p
    def k(s): return s._cam()[2]*s.S
    def tf(s,a):
        cx,cy,z=s._cam(); o=np.empty(a.shape,np.float64)
        o[:,0]=((a[:,0]-cx)*z+960)*s.S*16; o[:,1]=((a[:,1]-cy)*z+540)*s.S*16
        return np.clip(o,-2e9,2e9).astype(np.int32)
    def sp(s,x,y):
        cx,cy,z=s._cam(); return ((x-cx)*z+960)*s.S*16,((y-cy)*z+540)*s.S*16
    def _j(s,a,amp=1.5):
        b=s.boil
        return np.stack([amp*np.sin(a[:,1]*0.043+b*1.7+a[:,0]*0.011),amp*np.cos(a[:,0]*0.037+b*2.3+a[:,1]*0.013)],1)
    def poly(s,pts,fill=None,line=OUT,lw=4,closed=True,jit=True):
        a=np.asarray(pts,np.float64)
        if jit: a=a+s._j(a)
        p=s.tf(a)
        if fill is not None: cv2.fillPoly(s.img,[p],fill,cv2.LINE_AA,4)
        if line is not None:
            cv2.polylines(s.img,[p],closed,line,max(1,int(round(lw*s.k()))),cv2.LINE_AA,4)
    def line(s,p0,p1,lw=5,col=OUT): s.poly([p0,p1],None,col,lw,False)
    def ell(s,x,y,rx,ry,ang=0,fill=None,line=None,lw=4):
        cx,cy=s.sp(x,y); k=s.k()
        ax=(max(1,int(rx*k*16)),max(1,int(ry*k*16))); c=(int(cx),int(cy))
        if fill is not None: cv2.ellipse(s.img,c,ax,ang,0,360,fill,-1,cv2.LINE_AA,4)
        if line is not None: cv2.ellipse(s.img,c,ax,ang,0,360,line,max(1,int(round(lw*k))),cv2.LINE_AA,4)
    def blob(s,x,y,rx,ry,fill=None,line=OUT,lw=4,n=26,ang=0):
        t=np.linspace(0,2*math.pi,n,endpoint=False); ca,sa=math.cos(math.radians(ang)),math.sin(math.radians(ang))
        px=rx*np.cos(t);py=ry*np.sin(t)
        s.poly(np.stack([x+px*ca-py*sa,y+px*sa+py*ca],1),fill,line,lw)
    def dot(s,x,y,r,col=OUT):
        cx,cy=s.sp(x,y); cv2.circle(s.img,(int(cx),int(cy)),max(1,int(r*s.k()*16)),col,-1,cv2.LINE_AA,4)
    def rect(s,x0,y0,x1,y1,fill,line=None,lw=4): s.poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],fill,line,lw,jit=False)
    def arc(s,x,y,r,a0,a1,lw=4,col=OUT,n=14):
        t=np.radians(np.linspace(a0,a1,n)); s.poly(np.stack([x+r*np.cos(t),y+r*np.sin(t)],1),None,col,lw,False,jit=False)

# ---------------- IK / people ----------------
def ik(b,t,l1,l2,pref):
    dx,dy=t[0]-b[0],t[1]-b[1]; d=math.hypot(dx,dy)
    d=clamp(d,abs(l1-l2)+1,l1+l2-1); a=math.atan2(dy,dx)
    bb=math.acos(clamp((l1*l1+d*d-l2*l2)/(2*l1*d),-1,1)); best=None
    for sg in(1,-1):
        e=(b[0]+l1*math.cos(a+sg*bb),b[1]+l1*math.sin(a+sg*bb)); sc=pref(e)
        if best is None or sc>best[0]: best=(sc,e)
    return best[1],(b[0]+d*math.cos(a),b[1]+d*math.sin(a))

def _h(i): return (math.sin(i*12.9898)*43758.5453)%1.0
HAIR={ # a0,a1,spikes,lo,hi_range,fringe
 'shag':(-172,-8,9,1.03,(1.3,1.62),-0.20),'grey':(-172,-8,8,1.03,(1.25,1.5),-0.16),
 'tuft':(-170,-10,7,1.03,(1.15,1.4),-0.16),'bowl':(-176,-4,8,1.03,(1.1,1.2),-0.06),
 'two':(-150,-30,3,1.0,(1.5,1.75),-0.30),'spike':(-120,-60,3,1.0,(1.5,1.9),-0.36),
 'mess':(-176,-4,11,1.0,(1.25,1.65),-0.12),'baby':(-110,-70,3,1.0,(1.3,1.5),-0.40)}
def hair_pts(style,R,seed=0):
    a0,a1,n,lo,(h0,h1),fr=HAIR[style]; pts=[]
    for i in range(2*n+1):
        a=math.radians(a0+(a1-a0)*i/(2*n)); r=lo if i%2==0 else lerp(h0,h1,_h(i+seed*3))
        pts.append((R*r*math.cos(a),R*r*math.sin(a)))
    xe=R*0.99*math.cos(math.radians(a1)); xs=R*0.99*math.cos(math.radians(a0))
    for j in range(7):
        u=j/6; pts.append((lerp(xe,xs,u),R*fr+(0.07*R if j%2 else 0)))
    return pts

CAST={
 'A':dict(hair=('shag','#4a3022'),tun='#8b5e3c',strap=1,sc=1.0),
 'B':dict(hair=('tuft','#33231b'),tun='#a8532f',sc=0.97,tuft=1),
 'E':dict(hair=('grey','#8d8176'),tun='#5b3f2e',sc=0.9,stoop=12,beard=1),
 'K1':dict(hair=('two','#4a3a2a'),tun='#c28b3e',sc=0.58),
 'K2':dict(hair=('bowl','#2f2520'),tun='#7c8b4a',sc=0.5),
 'K3':dict(hair=('spike','#5a4030'),tun='#9b4b3a',sc=0.66),
 'K4':dict(hair=('mess','#3b2c22'),tun='#b99870',sc=0.44),
 'T1':dict(hair=('mess','#3b2c22'),tun='#8a6a45',sc=0.82),
 'X1':dict(hair=('bowl','#3a2a20'),tun='#6e4b2f',sc=0.98),
 'X2':dict(hair=('shag','#5b4030'),tun='#b0803f',sc=1.0,strap=1),
 'X3':dict(hair=('tuft','#2b2019'),tun='#7a5a35',sc=0.95,tuft=1),
 'X4':dict(hair=('mess','#463226'),tun='#9a6a3a',sc=1.02),
 'X5':dict(hair=('bowl','#6a4a36'),tun='#8f4f33',sc=0.94),
 'X6':dict(hair=('shag','#2f241c'),tun='#a58a55',sc=1.0,strap=1),
 'M1':dict(hair=('shag','#4a3022'),tun='#5c7fa8',sc=1.0,mod=1),
 'M2':dict(hair=('tuft','#33231b'),tun='#6c9a6b',sc=0.97,mod=1,tuft=1),
 'M3':dict(hair=('grey','#8d8176'),tun='#b0697a',sc=0.92,mod=1,stoop=8),
}

def person(c,who,x,y,s=1.0,f=1,walk=None,amp=38,drop=0,lean=0,tilt=0,look=(0,0),eyes='open',expr='smile',
           bh=None,fh=None,bf=None,ff=None,hold=None,bob=0,hold_front=False,pre=None,post=None,shadow=True):
    d=CAST[who]; s=s*d['sc']; lean=lean+d.get('stoop',0)
    L=lambda lx,ly:(x+f*lx*s,y+ly*s)
    hipy=-(150-drop)+bob; hx=lean*0.35; sh=(lean,hipy-100); R=58.0
    hc=(lean*1.15+tilt*0.5,sh[1]-64)
    lw=6*(0.55+0.45*s)
    if shadow: c.ell(x,y+4*s,70*s,13*s,0,c.shadow)
    # feet
    if walk is not None:
        A=walk; ff=ff or (hx+14+amp*math.sin(A),-max(0,math.cos(A))*26)
        bf=bf or (hx-14-amp*math.sin(A),-max(0,-math.cos(A))*26)
        sw=math.sin(A)
        fh=fh or (sh[0]+30-34*sw,sh[1]+108-abs(sw)*8); bh=bh or (sh[0]-30+34*sw,sh[1]+108-abs(sw)*8)
    ff=ff or (hx+24,0); bf=bf or (hx-24,0)
    fh=fh or (sh[0]+38,sh[1]+112); bh=bh or (sh[0]-38,sh[1]+112)
    legpref=lambda e:e[0]; armpref=lambda e:e[1]*1.0
    def limb(base,tgt,l1,l2,pref):
        e,h=ik(base,tgt,l1,l2,pref); return [L(*base),L(*e),L(*h)],L(*h),h
    if pre: pre()
    for (hb,ft) in (((hx-14,hipy+8),bf),((hx+14,hipy+8),ff)):
        pts,anc,al=limb(hb,ft,74,74,legpref)
        c.poly(pts,None,OUT,lw,False)
        c.ell(*L(al[0]+9,al[1]+3),17*s,8*s,0,FACE,OUT,3.5)
    bpts,bhand,_=limb((sh[0]-22,sh[1]+8),bh,58,62,armpref)
    c.poly(bpts,None,OUT,lw,False); c.dot(*bhand,11*s,OUT); c.dot(*bhand,8.2*s,FACE)
    # tunic
    tc=hexc(d['tun']); dk=mix(tc,OUT,0.35); hem=hipy+28
    pts=[L(sh[0]-30,sh[1]-4),L(sh[0]+30,sh[1]-4),L(hx+40,hem)]
    if d.get('mod'): pts+= [L(hx-40,hem)]
    else:
        for i in range(5): pts.append(L(hx+40-i*20,hem+(16 if i%2==0 else -2)))
        pts.append(L(hx-40,hem+10))
    c.poly(pts,tc,OUT,4.2)
    if d.get('strap'): c.poly([L(sh[0]-28,sh[1]-2),L(sh[0]-6,sh[1]-2),L(sh[0]+30,sh[1]+70),L(sh[0]+14,sh[1]+78)],dk,None,3)
    if hold:
        hx_,hy_,bd=hold; baby(c,*L(hx_,hy_),s=s*0.85,f=f,**bd)
    # head
    c.blob(*L(*hc),R*s,R*s,FACE,OUT,4.6,28)
    hs,hcol=d['hair']; hcol=hexc(hcol)
    def rotl(p):
        a=math.radians(tilt); return (hc[0]+(p[0]-hc[0])*math.cos(a)-(p[1]-hc[1])*math.sin(a),hc[1]+(p[0]-hc[0])*math.sin(a)+(p[1]-hc[1])*math.cos(a))
    hp=[rotl((hc[0]+px,hc[1]+py)) for px,py in hair_pts(hs,R,sum(map(ord,who))%7)]
    c.poly([L(*p) for p in hp],hcol,OUT,3.6)
    if d.get('tuft'):
        for k_ in range(3):
            b=(hc[0]-0.95*R, hc[1]+0.1*R+k_*14); c.poly([L(*rotl(b)),L(*rotl((b[0]-28,b[1]+8+k_*3))),L(*rotl((b[0]+6,b[1]+16)))],hcol,OUT,3)
    if d.get('beard'):
        bp=[(hc[0]-0.92*R,hc[1]+0.25*R)]+[(hc[0]+R*math.cos(math.radians(a))*1.1,hc[1]+R*math.sin(math.radians(a))*(1.08+(0.16 if i%2 else 0))) for i,a in enumerate(range(165,14,-15))]+[(hc[0]+0.92*R,hc[1]+0.25*R)]
        c.poly([L(*rotl(p)) for p in bp],hcol,OUT,3)
    fo=0.16*R+look[0]*0.22*R; ey=hc[1]+0.04*R+look[1]*0.1*R
    for sx in(-1,1):
        ex=hc[0]+fo+sx*0.32*R; p=rotl((ex,ey))
        if eyes=='closed' or eyes=='happy':
            q=[rotl((ex-9,ey+(2 if eyes=='closed' else 4))),rotl((ex,ey+(8 if eyes=='closed' else -4))),rotl((ex+9,ey+(2 if eyes=='closed' else 4)))]
            c.poly([L(*u) for u in q],None,OUT,3.4,False,jit=False)
        else: c.dot(*L(*p),(7.2 if eyes=='wide' else 5.2)*s,OUT)
        if expr in('worry','angry','surp'):
            by=ey-(20 if expr!='surp' else 24); sl=(-6 if expr=='worry' else 6)*sx*-1
            if expr=='surp': sl=0
            c.line(L(*rotl((ex-9,by+sl))),L(*rotl((ex+9,by-sl))),3.2)
    mx=hc[0]+fo; my=hc[1]+0.46*R; w=0.2*R
    if expr in('smile','worry','frown','flat','wavy','calm'):
        pts=[]
        for u in np.linspace(-1,1,9):
            yy={'smile':8*(1-u*u),'calm':4*(1-u*u),'frown':-8*(1-u*u)+8,'worry':3*math.sin(u*9)+2,'wavy':4*math.sin(u*10),'flat':2}[expr]
            pts.append(L(*rotl((mx+u*w,my+yy))))
        c.poly(pts,None,OUT,3.4,False,jit=False)
    elif expr in('open','big','cry'):
        rr=(0.16 if expr!='big' else 0.24)*R
        c.poly([L(*rotl((mx+rr*math.cos(t),my+rr*(1.1 if expr!='big' else 0.9)*math.sin(t)*(1 if math.sin(t)>0 or expr!='big' else 0.1)))) for t in np.linspace(0,2*math.pi,16,endpoint=False)],hexc('#6b2d2d'),OUT,3.2)
    elif expr=='o': c.blob(*L(*rotl((mx,my+2))),0.1*R*s,0.12*R*s,hexc('#6b2d2d'),OUT,3,12)
    if post: post()
    fp,fhand,_=limb((sh[0]+22,sh[1]+8),fh,58,62,armpref)
    c.poly(fp,None,OUT,lw,False); c.dot(*fhand,11*s,OUT); c.dot(*fhand,8.2*s,FACE)
    return dict(fh=fhand,bh=bhand,head=L(*hc),sh=L(*sh))

def baby(c,x,y,s=1.0,f=1,rot=0,cry=False,eyes='open',size=1.0,arms=0.0,t=0,**kw):
    k=s*size
    if f<0: rot=180-rot
    u=(math.cos(math.radians(rot)),math.sin(math.radians(rot)))
    bc=hexc('#c9974e')
    c.blob(x,y,62*k,30*k,bc,OUT,4,22,rot)
    c.poly([(x-u[0]*30*k-u[1]*26*k,y-u[1]*30*k+u[0]*26*k),(x+u[0]*20*k-u[1]*34*k,y+u[1]*20*k+u[0]*34*k),(x+u[0]*24*k-u[1]*20*k,y+u[1]*24*k+u[0]*20*k)],mix(bc,OUT,0.25),None,3)
    hx,hy=x+u[0]*66*k,y+u[1]*66*k
    if arms:
        for sg in(-1,1):
            a=math.radians(rot-90+sg*(30+25*math.sin(t*9+sg)*arms)); ax,ay=x+u[0]*44*k,y+u[1]*44*k
            c.line((ax,ay),(ax+34*k*math.cos(a),ay+34*k*math.sin(a)),4); c.dot(ax+34*k*math.cos(a),ay+34*k*math.sin(a),7*k,OUT);c.dot(ax+34*k*math.cos(a),ay+34*k*math.sin(a),5*k,FACE)
    r=27*k; c.blob(hx,hy,r,r,FACE,OUT,4,20)
    c.poly([(hx+q[0]*k*0.466,hy+q[1]*k*0.466) for q in hair_pts('baby',58)],hexc('#3b2c22'),OUT,3)
    for sx in(-1,1):
        if eyes=='closed' or cry: c.poly([(hx+sx*10*k-6*k,hy-2*k),(hx+sx*10*k,hy+3*k),(hx+sx*10*k+6*k,hy-2*k)],None,OUT,3,False,jit=False)
        else: c.dot(hx+sx*10*k+f*3*k,hy-2*k,3.6*k)
    if cry: c.blob(hx+f*3*k,hy+11*k,6*k,8*k,hexc('#6b2d2d'),OUT,2.5,10)
    else: c.poly([(hx+f*3*k-5*k,hy+10*k),(hx+f*3*k,hy+13*k),(hx+f*3*k+5*k,hy+10*k)],None,OUT,2.6,False,jit=False)
    if cry:
        for sg in(-1,1): c.dot(hx+sg*21*k,hy+8*k+((t*40)%14)*k,3*k,hexc('#8fc4e8'))
    return (hx,hy)
