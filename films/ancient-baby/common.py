from animals import *
import cv2
SC={}
def sc(n,amb='day',sfx=()):
    def d(fn): SC[n]=dict(fn=fn,amb=amb,sfx=list(sfx)); return fn
    return d
DUR=[3.5,4,4,4.5,4,4,4.5,4,4,4.5]
def dur(n): return DUR[(n-1)%10]
def tolocal(x,y,s,f,wx,wy): return ((wx-x)/(s*f),(wy-y)/s)
def blink(t,per=2.4,off=0): return 'closed' if ((t+off)%per)<0.12 else 'open'
HOLDH=dict(fh=(50,-163),bh=(6,-170))
def hold(rot=-25,size=1.0,**kw): return (32,-185,dict(rot=rot,size=size,**kw))
def glow(c,x,y,r,col,a):
    cx,cy=c.sp(x,y)
    ov2=c.img.copy()
    for f,al in((1.0,0.25),(0.75,0.25),(0.5,0.25),(0.28,0.25)):
        o=ov2.copy(); cv2.circle(o,(int(cx/16),int(cy/16)),int(r*f*c.k()),col,-1,cv2.LINE_AA); cv2.addWeighted(o,a*al*2,ov2,1-a*al*2,0,ov2)
    c.img[:]=ov2
def tint(c,col,a): ov=np.empty_like(c.img); ov[:]=col; cv2.addWeighted(ov,a,c.img,1-a,0,c.img)
def hand_arm(c,x0,y0,x1,y1,tun='#8b5e3c',w=5.5,s=1.0):
    mx,my=(x0+x1)/2+10,(y0+y1)/2+18
    c.poly([(x0,y0),(mx,my),(x1,y1)],None,OUT,w*1.1,False,jit=False)
    c.poly([(x0,y0),(x0+(mx-x0)*0.45,y0+(my-y0)*0.45)],None,hexc(tun),30,False,jit=False)
    c.dot(x1,y1,13*s,OUT); c.dot(x1,y1,10*s,FACE)
def sleeper(c,who,x,y,f=1,t=0,blanket='#c9974e',s=1.0):
    d=CAST[who]; tc=hexc(d['tun']); br=1+0.05*math.sin(t*2)
    c.ell(x,y+8*s,120*s,14*s,0,c.shadow)
    c.blob(x,y-26*s,96*s,28*s*br,tc,OUT,4,22)
    hx=x+f*116*s; hy=y-34*s
    c.blob(hx,hy,48*s,46*s,FACE,OUT,4.2,22)
    hp=[(hx+f*(px*0.8)+0,hy+py*0.8) for px,py in hair_pts(d['hair'][0],58)]
    c.poly(hp,hexc(d['hair'][1]),OUT,3.2)
    for sx in(-1,1): c.poly([(hx+f*20+sx*14-6,hy+4),(hx+f*20+sx*14,hy+9),(hx+f*20+sx*14+6,hy+4)],None,OUT,3,False,jit=False)
    c.poly([(x-f*30*s,y-38*s),(x+f*80*s,y-40*s),(x+f*86*s,y-8*s),(x-f*40*s,y-6*s)],hexc(blanket),OUT,4)
def waterhole(c,x,y,s=1.0,level=0.6,t=0):
    c.ell(x,y,250*s,52*s,0,hexc('#8b6b47'),OUT,3.5); c.ell(x,y+2*s,230*s*level,42*s*level,0,hexc('#7fb5c9'),OUT,3)
    if level>0.2:
        r=((t*0.6)%1); c.ell(x+20*s,y,60*s*r*level,12*s*r*level,0,None,hexc('#d6edf3'),2.5)
def prints(c,x0,y0,x1,y1,n=7):
    for i in range(n):
        u=i/(n-1); x=lerp(x0,x1,u);y=lerp(y0,y1,u)+(10 if i%2 else -10)
        c.ell(x,y,7,4,0,hexc('#6e5236')); c.ell(x+12,y,7,4,0,hexc('#6e5236'))
def fgrass(c,n=16,y0=960,y1=1100,col='#5d8a45',h=1.6,seed=4,sway=0.0):
    for x,y,r in scat(seed,n,-400,2400,y0,y1): grass(c,x+sway*8*math.sin(x),y,r*h,col)
def hut(c,x,y,s=1.0,door=True,roof='#c9a45c',wall='#b98a58'):
    c.poly([(x-110*s,y),(x-110*s,y-90*s),(x+110*s,y-90*s),(x+110*s,y)],hexc(wall),OUT,4)
    c.poly([(x-140*s,y-84*s),(x,y-210*s),(x+140*s,y-84*s)],hexc(roof),OUT,4.5)
    for i in range(-3,4): c.line((x+i*34*s,y-92*s),(x+i*15*s,y-190*s),2.5,mix(hexc(roof),OUT,0.35))
    if door: c.poly([(x-28*s,y),(x-28*s,y-62*s),(x+28*s,y-62*s),(x+28*s,y)],hexc('#4a3220'),OUT,3.5)
def jar(c,x,y,s=1.0,col='#b9764a'):
    c.blob(x,y-30*s,28*s,32*s,hexc(col),OUT,3.5,16); c.poly([(x-14*s,y-58*s),(x+14*s,y-58*s),(x+10*s,y-70*s),(x-10*s,y-70*s)],hexc(col),OUT,3)
def meat(c,x,y,s=1.0,n=1):
    for i in range(n): 
        c.blob(x+i*30*s,y,22*s,15*s,hexc('#b5503c'),OUT,3,12); c.blob(x+i*30*s-4*s,y-3*s,10*s,5*s,hexc('#e6b9a2'),None,0,8)
def leaf(c,x,y,s=1.0): c.blob(x,y,70*s,24*s,hexc('#6fa14c'),OUT,3.5,16); c.line((x-60*s,y),(x+60*s,y),2.5,hexc('#4d7b35'))
def seq(p,n): return min(n-1,int(p*n)),(p*n)%1
def twostep(t,sp=3.0): return math.sin(t*sp*math.pi)
def ground_bg(c,sky='day',ground='mid',t=0,seed=1,**k): savanna(c,sky,ground,t,seed,**k)
def honey_tree(c,x=1500,y=720,s=1.35): tree(c,x,y,s,'#6e9a4b',hollow=True)
def run(c,fn):
    d=Ctx(32,18,c.boil); fn(d); c.cam(d.cx,d.cy,d.z); fn(c)
def split(c,fl,fr,x=0.5):
    c2=Ctx(c.W,c.H,c.boil); run(c,fl); run(c2,fr); m=int(c.W*x); c.img[:,m:]=c2.img[:,m:]; cv2.line(c.img,(m,0),(m,c.H),OUT,4)
