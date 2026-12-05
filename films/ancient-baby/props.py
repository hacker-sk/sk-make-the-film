from engine import *
import numpy as np, math
from functools import lru_cache

SKY={'day':('#a9d8de','#cfe9e4'),'dawn':('#8fb6d6','#f6d68e'),'dusk':('#6d5f8f','#f2a45c'),'night':('#1b2a4b','#243660'),
     'rain':('#8b9fae','#aebdc4'),'dry':('#b9dde0','#e8ecd6'),'warm':('#fbe9d0','#fbe9d0')}
GROUND={'mid':'#93b873','dry':'#d3bd7b','wet':'#79a553','night':'#2f4a49','dusk':'#9a8f5d'}
def skycol(name): return tuple(hexc(x) for x in SKY[name])

@lru_cache(maxsize=None)
def scat(seed,n,x0,x1,y0,y1):
    r=np.random.RandomState(seed); return np.stack([r.uniform(x0,x1,n),r.uniform(y0,y1,n),r.uniform(0.7,1.3,n)],1)

def shrub(c,x,y,s=1.0,col='#6f9a52',berry=None,night=False):
    col=hexc(col); parts=[(-46,0,34),(-10,-18,40),(36,-4,36),(70,6,26)]
    for dx,dy,r in parts: c.blob(x+dx*s,y+dy*s,r*s+3,r*s*0.85+3,OUT,None,0,14)
    for dx,dy,r in parts: c.blob(x+dx*s,y+dy*s,r*s,r*s*0.85,col,None,0,14)
    if berry:
        for i in range(9):
            c.dot(x+(-60+i*17)*s,y+(-18+((i*7)%5)*9)*s,6*s,hexc(berry))
def grass(c,x,y,s=1.0,col='#6a9650'):
    col=hexc(col)
    for i,dx in enumerate((-12,-4,4,12)): c.poly([(x+dx*s,y),(x+(dx+(i-1.5)*6)*s,y-(30+i%2*14)*s)],None,col,3,False)
def rock(c,x,y,s=1.0,col='#a9a39a'):
    c.poly([(x-50*s,y),(x-38*s,y-30*s),(x-8*s,y-44*s),(x+30*s,y-34*s),(x+52*s,y-4*s),(x+30*s,y+6*s)],hexc(col),OUT,4)
def tree(c,x,y,s=1.0,leaf='#6e9a4b',hollow=False,flower=False):
    tr=hexc('#7a5636')
    c.poly([(x-22*s,y),(x-12*s,y-150*s),(x-30*s,y-230*s),(x-10*s,y-250*s),(x+4*s,y-170*s),(x+26*s,y-250*s),(x+40*s,y-240*s),(x+16*s,y-140*s),(x+24*s,y)],tr,OUT,4)
    if hollow: c.blob(x+2*s,y-80*s,13*s,28*s,hexc('#2b1d14'),OUT,3,14)
    lf=hexc(leaf)
    for dx,dy,rx,ry in((-10,-290,170,46),(110,-262,110,34),(-130,-250,90,30)):
        c.blob(x+dx*s,y+dy*s,rx*s+3,ry*s+3,OUT,None,0,18); 
    for dx,dy,rx,ry in((-10,-290,170,46),(110,-262,110,34),(-130,-250,90,30)):
        c.blob(x+dx*s,y+dy*s,rx*s,ry*s,lf,None,0,18)
    if flower:
        for i in range(10): c.dot(x+(-150+i*34)*s,y+(-300+(i*13)%40)*s,6*s,hexc('#f6d95a'))
def basket(c,x,y,s=1.0,fill=0.0,ber=False):
    bc=hexc('#b7864a')
    if fill>0:
        for i in range(int(2+fill*7)): c.dot(x+(-26+i*8)*s,y-30*s-(i%3)*5*s,8*s,hexc('#b43a35') if ber else hexc('#e3c58a'))
    c.poly([(x-40*s,y-30*s),(x+40*s,y-30*s),(x+30*s,y),(x-30*s,y)],bc,OUT,4)
    for i in range(-2,3): c.line((x+i*14*s,y-30*s),(x+i*10*s,y),2.5,mix(bc,OUT,0.4))
    c.line((x-40*s,y-14*s),(x+36*s,y-14*s),2.5,mix(bc,OUT,0.4))
def spear(c,x0,y0,x1,y1,s=1.0):
    c.line((x0,y0),(x1,y1),5.5*s,hexc('#7a5230')); a=math.atan2(y1-y0,x1-x0)
    p=(x1+22*s*math.cos(a),y1+22*s*math.sin(a)); n=(-math.sin(a)*8*s,math.cos(a)*8*s)
    c.poly([(x1+n[0],y1+n[1]),p,(x1-n[0],y1-n[1])],hexc('#9a9a93'),OUT,3)
def stick(c,x0,y0,x1,y1,s=1.0): c.line((x0,y0),(x1,y1),5*s,hexc('#8a6238'))
def gourd(c,x,y,s=1.0):
    c.blob(x,y-26*s,24*s,28*s,hexc('#c9a064'),OUT,4,16); c.blob(x,y-58*s,10*s,10*s,hexc('#c9a064'),OUT,3.5,10)
def flake(c,x,y,s=1.0): c.poly([(x-14*s,y),(x,y-12*s),(x+16*s,y-2*s),(x+2*s,y+6*s)],hexc('#8d8d88'),OUT,3)
def fire(c,x,y,t,s=1.0,k=1.0):
    c.ell(x,y+6*s,100*s,28*s,0,mix(c.shadow,OUT,0.25))
    for a in range(10):
        ang=a*math.pi/5; c.ell(x+math.cos(ang)*92*s,y+6*s+math.sin(ang)*22*s,15*s,10*s,0,hexc('#a7a39b'),OUT,3)
    c.line((x-52*s,y+4*s),(x+46*s,y-16*s),9*s,hexc('#6b4426')); c.line((x+52*s,y+4*s),(x-46*s,y-16*s),9*s,hexc('#7a4f2d'))
    for i,(dx,h,w) in enumerate(((-26,0.85,26),(0,1.15,34),(28,0.75,24))):
        hh=86*s*k*h*(1+0.13*math.sin(t*9.5+i*2.1)); sw=8*math.sin(t*7+i)
        for col,sc in((hexc('#ef8a25'),1.0),(hexc('#ffd23f'),0.58)):
            c.poly([(x+(dx-w*sc)*s,y-4*s),(x+(dx-w*0.6*sc)*s,y-hh*0.5*sc),(x+dx*s+sw*sc,y-hh*sc),(x+(dx+w*0.6*sc)*s,y-hh*0.45*sc),(x+(dx+w*sc)*s,y-4*s)],col,OUT if sc==1.0 else None,3.5)
def smoke(c,x,y,t,n=5,drift=30,rise=230,r0=14):
    for i in range(n):
        ph=(t*0.3+i/n)%1; px=x+math.sin(ph*5+i*2)*16+ph*drift; py=y-ph*rise
        c.blob(px,py,r0+ph*28,r0+ph*26,mix(c.smokec,c.shadow,ph*0.7),None,0,12)
def cloud(c,x,y,s=1.0,col='#f4f8f6'):
    for dx,dy,r in((-50,0,34),(0,-14,44),(52,0,36),(0,10,40)): c.blob(x+dx*s,y+dy*s,r*s,r*s*0.7,hexc(col),None,0,14)
def hills(c,sky_hex,col,col2,night=False):
    c.par=0.45; c.poly([(-2500,560),(-2200,430),(-1700,470),(-1100,380),(-500,460),(100,400),(700,470),(1300,410),(1900,470),(2600,390),(3300,470),(4200,420),(5000,520),(5000,700),(-2500,700)],hexc(col2),OUT,3)
    c.par=0.7; c.poly([(-2500,640),(-1900,500),(-1200,560),(-600,480),(0,570),(700,520),(1400,590),(2100,500),(2900,580),(3600,520),(5000,600),(5000,760),(-2500,760)],hexc(col),OUT,3.5)
    c.par=1.0

def savanna(c,sky='day',ground='mid',t=0,seed=1,sun=True,clouds=True,rain=0,dust='#c9a464',skyc=None,gdens=1.0,trees=True):
    top,hor=skyc if skyc else skycol(sky); c.img[:]=top
    c.par=0.2; c.rect(-3000,380,6000,640,hor); c.par=1.0
    night=sky=='night'
    if night:
        c.par=0.1
        for x,y,r in scat(7,40,-300,2300,20,330): c.dot(x,y,r*2.2,hexc('#e8ecff'))
        c.blob(1500,170,46,46,hexc('#f3ecc6'),None,0,22); c.blob(1524,160,40,40,top,None,0,22); c.par=1.0
    elif sun and sky in('day','dry','dawn','dusk','rain') and rain==0:
        sy={'day':150,'dry':110,'dawn':440,'dusk':430}.get(sky,150); c.par=0.1
        c.blob(1500 if sky!='dawn' else 700,sy,60,60,hexc('#f9e27d' if sky in('day','dry') else '#ffb347'),None,0,22); c.par=1.0
    if clouds and not night:
        c.par=0.15; ccol='#f2f6f3' if sky!='rain' else '#7e8d99'
        for i,(x,y,r) in enumerate(scat(3,6,-200,2200,60,230)): cloud(c,x+(t*6 if rain else t*3),y,r*(1.1 if rain else 0.9),ccol)
        c.par=1.0
    hcol={'day':('#b98f5e','#cfae82'),'dry':('#c59a62','#d9bc90'),'dawn':('#a68a6d','#c1a58b'),'dusk':('#8a6a62','#a58478'),'night':('#2b3a52','#34466a'),'rain':('#8c7d6c','#a09484')}[sky]
    hills(c,hor,hcol[0],hcol[1])
    g=hexc(GROUND['night'] if night else GROUND['dusk'] if sky=='dusk' else GROUND[ground]) if not (isinstance(ground,float) and not night and sky!='dusk') else mix(hexc(GROUND['dry']),hexc(GROUND['wet']),ground); c.poly([(-3000,560),(6000,560),(6000,3000),(-3000,3000)],g,OUT,3.5,jit=False)
    c.shadow=mix(g,OUT,0.22); c.smokec=mix(hexc('#ece8df'),hor,0.1) if not night else hexc('#46506a')
    leaf=(('#%02x%02x%02x'%mix(hexc('#a6a85d'),hexc('#5f9a45'),ground)[::-1]) if isinstance(ground,float) else {'mid':'#6e9a4b','dry':'#a6a85d','wet':'#5f9a45'}[ground]) if not night else '#2a4647'
    shr=(('#%02x%02x%02x'%mix(hexc('#b3ad63'),hexc('#5a9a46'),ground)[::-1]) if isinstance(ground,float) else {'mid':'#6f9a52','dry':'#b3ad63','wet':'#5a9a46'}[ground]) if not night else '#294a48'
    if trees:
        for x,y,r in scat(seed,6,-1400,3400,590,650): tree(c,x,y,r*0.55,leaf)
    for x,y,r in scat(seed+1,int(14*gdens),-1400,3400,600,700): shrub(c,x,y,r*0.7,shr)
    for x,y,r in scat(seed+2,int(26*gdens),-1000,3000,640,760): grass(c,x,y,r,'#6a9650' if not night else '#254240')
    for x,y,r in scat(seed+3,5,-1000,3000,620,700): rock(c,x,y,r*0.5,'#a9a39a' if not night else '#3c4a63')

def rain_fx(c,t,n=70,amt=1.0):
    r=scat(11,n,-200,2200,-200,1100)
    for i,(x,y,_) in enumerate(r):
        yy=(y+t*1500*(0.8+_*0.3))%1300-150; xx=x-yy*0.25
        c.poly([(xx,yy),(xx-14,yy+36)],None,hexc('#6e92ab'),2.5,False,jit=False)

def camp(c,sky='day',ground='mid',t=0,fire_on=True,fk=1.0,seed=1,tree_on=True,shelter=True,skyc=None,smoke_on=True):
    savanna(c,sky,ground,t,seed,skyc=skyc,trees=False)
    # path to right
    c.poly([(1500,640),(1900,610),(3400,590),(3400,640),(2000,700),(1560,760)],hexc('#cdb177') if ground!='wet' else hexc('#a99166'),None,0,jit=False)
    for x,y,r in scat(21,6,1750,3300,610,660): shrub(c,x,y,r*0.75,'#6f9a52' if ground=='mid' else '#a8a95e' if ground in('dry',) else '#5a9a46')
    c.ell(960,805,330,70,0,hexc('#c9a464') if ground!='wet' else hexc('#9a7a52'))
    if tree_on: tree(c,250,700,1.15,'#6e9a4b' if ground=='mid' else '#a6a85d' if ground=='dry' else '#5f9a45')
    if shelter:
        rock(c,1560,740,1.5); rock(c,1700,735,1.0,'#b7b1a7')
        c.poly([(1240,760),(1330,590),(1500,560),(1560,760)],hexc('#a8794a'),OUT,4.5)
        c.poly([(1330,590),(1300,780)],None,OUT,4.5,False); c.line((1240,760),(1250,770),4)
        c.poly([(1380,640),(1470,640),(1490,700)],mix(hexc('#a8794a'),OUT,0.2),None,0)
        c.ell(1395,812,170,26,0,hexc('#8a6a45'))   # hide mat
    if fire_on: fire(c,960,800,t,1.0,fk)
    if smoke_on and fire_on: smoke(c,960,730,t)
