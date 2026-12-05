from common import *
W=lambda t,sp=7.0,o=0: t*sp+o
def wild(c,t,seed=20,sky='day'): savanna(c,sky,'mid',t,seed=seed)
def seat(**k): return dict(drop=95,ff=(40,0),bf=(60,0),**k)

# ---------------- Chapter 7: hunting, cooking, sharing ----------------
@sc(61,'day',[('strike',0.8,3)])
def s61(c,t,d):
    p=t/d; c.img[:]=hexc('#b9d9d6'); c.shadow=hexc('#7f9a5c'); c.rect(-100,600,2100,1200,hexc('#c9a464'),OUT,4); c.cam(960,720,1.0)
    c.blob(960,820,130,70,hexc('#a9a39a'),OUT,5,16); c.blob(960,770,60,40,hexc('#8d8d88'),OUT,4,12)
    k=(t*1.6)%1; down=abs(math.sin(k*math.pi)); hx=1010; hy=lerp(380,740,down**0.7)
    hand_arm(c,1250,150,hx,hy); c.blob(hx,hy-10,26,20,hexc('#6f6f6b'),OUT,4,12)
    hand_arm(c,520,250,860,780,'#8b5e3c')
    if k>0.45:
        u=(k-0.45)*1.8; flake(c,880-u*40,780-math.sin(u*3)*80+u*140,1.6*(1.0-u*0.2))
    flake(c,1120,880,1.2)
@sc(62,'day',[('rustle',0,4)])
def s62(c,t,d):
    p=t/d; c.img[:]=hexc('#b9d9d6'); c.rect(-100,600,2100,1200,hexc('#c9a464'),OUT,4)
    lift=ease(seg(p,0.7,0.95)); ang=-14*lift
    def pt(x,y): 
        a=math.radians(ang); return (960+(x-960)*math.cos(a)-(y-640)*math.sin(a),640+(x-960)*math.sin(a)+(y-640)*math.cos(a))
    c.cam(960,660,1.2); 
    c.poly([pt(300,640),pt(1560,640)],None,hexc('#7a5230'),11,False,jit=False)
    c.poly([pt(1560,616),pt(1660,640),pt(1560,664)],hexc('#9a9a93'),OUT,4)
    bind=seg(p,0.1,0.6)
    for i in range(int(2+bind*7)): c.poly([pt(1500-i*10,614),pt(1514-i*10,666)],None,hexc('#c9b07a'),5,False,jit=False)
    hand_arm(c,1750,200,*pt(1530-bind*60,650)); 
    if p>0.7: hand_arm(c,300,260,*pt(900,670))
@sc(63,'day',[('steps',0,3),('wind',0,4)])
def s63(c,t,d):
    p=t/d; wild(c,t,21); c.cam(1000,800,1.3)
    antelope(c,1500,870,1.0,-1,0,'stand',head=0.9 if int(t*1.3)%3 else 0.1)
    for i,(w,x) in enumerate((('A',700),('X1',560))): person(c,w,x+p*180,880,1.0,1,drop=95,walk=W(t,2.2,i),amp=14,expr='calm',look=(1,0))
    fgrass(c,30,930,1090,'#4f8040',2.3,seed=9)
@sc(64,'day',[('spear',0.9,1),('thud',1.95,1),('hooves',2.2,2)])
def s64(c,t,d):
    p=t/d; wild(c,t,21); thr=seg(p,0.18,0.32); fl=seg(p,0.3,0.56); run_=seg(p,0.5,1)
    c.cam(lerp(1050,1250,seg(p,0,0.5)) if p<0.5 else lerp(1250,1650,run_),760,1.15)
    ph=person(c,'A',880,868,1.0,1,expr='open' if p>0.3 else 'calm',lean=lerp(0,-30,thr) if thr<1 else lerp(30,0,seg(p,0.35,0.6)),fh=(lerp(-40,110,ease(thr)),lerp(-230,-300,ease(thr))) if p<0.32 else (110,-250))
    if p<0.3: spear(c,ph['fh'][0]-30,ph['fh'][1]+40,ph['fh'][0]+170,ph['fh'][1]-30,1.0)
    else:
        ex=lerp(ph['fh'][0],1350,ease(fl)); ey=lerp(ph['fh'][1],870,fl)-math.sin(fl*math.pi)*140
        spear(c,ex-60,ey+(1-fl)*0+14*fl,ex+90,ey+14*fl*0.5+(1-fl)*-16+0,1.0) if fl<1 else spear(c,1290,880,1440,866,1.0)
    if p<0.5: antelope(c,1560,872,1.0,-1,0,'stand',head=0.9)
    else: antelope(c,1560+run_*run_*1100,872,1.0,1,t*14,'run',leap=abs(math.sin(t*9))*30)
    if fl>=1:
        u=seg(p,0.56,0.8)
        for i in range(6): c.blob(1360+i*14+u*30,868-u*18-(i%3)*8,10+u*14,8+u*10,mix(hexc('#cfb072'),c.shadow,u),None,0,10)
@sc(65,'day',[('steps',1.8,1.8)])
def s65(c,t,d):
    p=t/d; wild(c,t,21); c.cam(1180,760,1.2); spear(c,1180,882,1330,868,1.0)
    sh=seg(p,0.15,0.5)
    person(c,'A',1050,868,1,1,expr='flat',lean=lerp(0,8,sh),fh=(40,-300) if 0.2<p<0.4 else None,bh=(-40,-300) if 0.2<p<0.4 else None,look=(1,0.3),walk=None)
    person(c,'X1',900,868,1,1,expr='flat',look=(1,0))
    if p>0.55: 
        q=seg(p,0.55,1); person(c,'A',lerp(1050,1200,min(1,q*1.5)),868,1,1 if q<0.6 else -1,walk=W(t,6) if q<0.9 else None,expr='calm')
@sc(66,'day',[('steps',0,4)])
def s66(c,t,d):
    p=t/d; wild(c,t,22); x=lerp(2000,1000,p); c.cam(x-100,780,1.1)
    ph1=person(c,'X4',x,868,1,-1,walk=W(t,5),expr='calm'); ph2=person(c,'X6',x+300,868,1,-1,walk=W(t,5,0.5),expr='calm',bh=None)
    a=ph1['sh'];b=ph2['sh']; c.poly([(a[0]-10,a[1]-6),(b[0]+10,b[1]-6)],None,hexc('#7a5230'),8,False,jit=False)
    mx=(a[0]+b[0])/2; c.blob(mx,a[1]+60,88,32,hexc('#c79a5b'),OUT,4,18); c.blob(mx-80,a[1]+78,26,14,hexc('#c79a5b'),OUT,3.5,12,ang=40)
    for dx in(-50,-20,22,52): c.poly([(mx+dx,a[1]+86),(mx+dx+4,a[1]+130+math.sin(t*5+dx)*4)],None,OUT,4.5,False)
    c.poly([(mx-100,a[1]+78),(mx-112,a[1]+110)],None,OUT,4,False)
    person(c,'A',x+520,868,1,-1,walk=W(t,5,1.2),expr='smile'); person(c,'X1',x+640,868,1,-1,walk=W(t,5,2.2),expr='smile')
@sc(67,'day',[('thud',1.3,1),('steps',0,1.4)])
def s67(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(lerp(1300,1100,p),780,1.1)
    lo=ease(seg(p,0.2,0.6)); 
    c.ell(1080,880,150,22,0,hexc('#8a6a45'),OUT,3)
    ay=lerp(740,830,lo); c.blob(1090,ay,86,30,hexc('#c79a5b'),OUT,4,18); c.blob(1010,ay-10,24,13,hexc('#c79a5b'),OUT,3.5,12,ang=40)
    for dx in(-40,-10,36,64): c.poly([(1090+dx,ay+12),(1090+dx+6,ay+44)],None,OUT,4.5,False)
    person(c,'X4',lerp(1380,1230,seg(p,0,0.3)),866,1,-1,drop=lerp(0,50,lo),lean=lerp(0,25,lo),walk=W(t,5) if p<0.3 else None,expr='calm',fh=tolocal(1380,866,1,-1,1200,ay)); 
    person(c,'X6',lerp(950,930,0),866,1,1,drop=lerp(0,50,lo),lean=lerp(0,25,lo),expr='calm',fh=tolocal(950,866,1,1,1010,ay)); 
    for w,x,f,sd in (('X1',780,1,0.35),('X2',640,1,0.5),('X3',1500,-1,0.6)): 
        mvx=lerp(x+f*-150,x,seg(p,sd-0.3,sd)); person(c,w,mvx,872,1,f,walk=W(t,6) if seg(p,sd-0.3,sd)<1 else None,expr='smile')
@sc(68,'day',[('cut',0.3,4)])
def s68(c,t,d):
    p=t/d; c.img[:]=hexc('#c9b28a'); c.rect(-100,560,2100,1200,hexc('#c9a464'),OUT,4); c.cam(960,700,1.0)
    leaf(c,1250,820,1.9); leaf(c,700,840,1.6)
    c.blob(940,740,200,70,hexc('#b5503c'),OUT,5,20); c.blob(920,720,90,24,hexc('#e6b9a2'),None,0,14)
    k=(t*1.3)%1; hx=lerp(760,1100,k)+ (0); hy=700+math.sin(k*9)*18
    hand_arm(c,hx-420,150,hx,hy,'#8b5e3c'); flake(c,hx+10,hy+30,1.4)
    n=int(p*5); 
    for i in range(n): meat(c,1100+i*10,820-(i%2)*14,1.4,1) if i<3 else meat(c,640+(i-3)*60,848,1.2,1)
    hand_arm(c,1750,200,1010,700,'#a8532f')
@sc(69,'day',[('fire',0,4),('rustle',0,3)])
def s69(c,t,d):
    p=t/d; camp(c,'day','mid',t,fk=1.2); c.cam(1000,740,lerp(1.5,2.0,p))
    for x in(790,1130): c.poly([(x,830),(x+(-8 if x<900 else 8),700),(x-12,670),(x+12,672)],None,hexc('#7a5230'),7,False,jit=False)
    c.line((795,690),(1125,690),6,hexc('#8a6238')); 
    for i in range(4): meat(c,860+i*70,680+math.sin(t*3+i)*2,1.4,1)
    person(c,'X1',1320,866,1,-1,drop=70,lean=25,expr='smile',fh=tolocal(1320,866,1,-1,1135+math.sin(t*4)*10,690+math.cos(t*4)*10),look=(-1,0.3))
@sc(70,'day',[('chew',2,2),('laugh',3,1.2),('fire',0,4.5)])
def s70(c,t,d):
    p=t/d; camp(c,'day','mid',t,skyc=(mix(hexc('#a9d8de'),hexc('#f3c88f'),0.4),mix(hexc('#cfe9e4'),hexc('#f6d4a0'),0.5))); c.cam(lerp(900,1100,p),770,1.18)
    g=seg(p,0.2,0.6)
    person(c,'A',760,868,1,1,**seat(expr='smile',fh=(lerp(50,100,g),-120+ -30*math.sin(g*3.1))))
    person(c,'B',1010,868,1,-1,**seat(expr='smile',hold=(30,-125,dict(rot=-10,t=t,eyes='closed')),fh=(48,-100),bh=(10,-102)))
    c.dot(lerp(860,960,g),770-math.sin(g*3.1)*40,9,hexc('#b5503c')) if g<1 else None
    person(c,'K3',1250,876,1,-1,**seat(expr='big',eyes='happy')); person(c,'K1',1370,876,1,-1,**seat(expr='smile')); person(c,'X2',1510,868,1,-1,**seat(expr='smile',fh=(60,-110)))
    person(c,'X5',600,868,1,1,**seat(expr='smile'))

# ---------------- Chapter 8: not only survival ----------------
def dusk_sky(p): 
    a=SKY['day'];b=SKY['dusk']; return (mix(hexc(a[0]),hexc(b[0]),p),mix(hexc(a[1]),hexc(b[1]),p))
def circle(c,t,names,r=330,cy=860,ph=0,drop=95):
    n=len(names)
    for i,w in enumerate(names):
        a=ph+i*2*math.pi/n; x=960+math.cos(a)*r*1.35; y=cy+math.sin(a)*55; 
        yield i,w,x,y
@sc(71,'dusk',[('fire',0,3.5),('birds',0,2)])
def s71(c,t,d):
    p=t/d; camp(c,'day','mid',t,skyc=dusk_sky(p*0.9+0.1)); tint(c,hexc('#d98a4a'),0.12*p); c.cam(960,740,1.15)
    glow(c,960,780,260,hexc('#f6a04a'),0.18*p+0.05)
    for i,(w,x0,f) in enumerate((('X1',500,1),('X2',1450,-1),('X3',640,1),('X5',1300,-1),('K3',760,1),('K1',1200,-1))):
        x=lerp(x0,960+(-1 if f>0 else 1)*(330-i*30),ease(seg(p,0,0.7)))
        person(c,w,x,868+i%2*8,1,f,walk=W(t,5,i) if p<0.7 else None,**(seat() if p>0.7 else {}),expr='smile')
@sc(72,'dusk',[('fire',0,4),('laugh',2,1)])
def s72(c,t,d):
    p=t/d; camp(c,'day','mid',t,skyc=dusk_sky(0.8)); tint(c,hexc('#d98a4a'),0.1); glow(c,960,780,300,hexc('#f6a04a'),0.2); c.cam(lerp(800,1100,ease(p)),770,1.3)
    g=seg(p,0.3,0.7)
    for i,(w,x,f) in enumerate((('X1',680,1),('X2',830,1),('K3',1130,-1),('K1',1250,-1),('X3',1400,-1),('K2',560,1))):
        person(c,w,x,870,1,f,**seat(expr='smile',fh=(lerp(50,90,g),-130) if w=='X1' else None,look=(f,0.2)))
    c.dot(lerp(740,830,g),775-math.sin(g*3.1)*30,8,hexc('#b5503c')) if 0<g<1 else None
@sc(73,'dusk',[('fire',0,4),('wind',0,4)])
def s73(c,t,d):
    p=t/d; camp(c,'day','mid',t,skyc=dusk_sky(0.95)); tint(c,hexc('#4a4a7a'),0.2); glow(c,960,780,320,hexc('#f6a04a'),0.2); c.cam(1000,740,1.35)
    g=ease(seg(p,0.2,0.5)); swing=math.sin(t*3)*20
    person(c,'E',1130,866,1,-1,expr='open' if int(t*2)%2 else 'smile',fh=(lerp(60,100,g)+swing,-250-g*120),bh=(-40,-240-g*80),look=(-0.3,-0.6))
    for i,(w,x,f) in enumerate((('K3',720,1),('K1',840,1),('X1',620,1),('X2',500,1),('K4',930,1))):
        person(c,w,x,872,1,f,**seat(expr='smile',tilt=math.sin(t*1.5+i)*8,look=(0.4,-0.3)))
@sc(74,'dusk',[('laugh',1.5,3),('fire',0,4.5)])
def s74(c,t,d):
    p=t/d; camp(c,'day','mid',t,skyc=dusk_sky(0.95)); tint(c,hexc('#4a4a7a'),0.2); glow(c,960,780,320,hexc('#f6a04a'),0.2); c.cam(980,750,1.35)
    hop=abs(math.sin(t*4))*10
    person(c,'E',1180,866,1,-1,lean=40,drop=40,expr='smile',fh=(60,-300),bh=(30,-310),bob=-hop*0.4)
    person(c,'K3',840,876,1,1,lean=36,drop=50,expr='big',eyes='happy',fh=(50,-215),bh=(30,-225),bob=-hop*0.5,tilt=math.sin(t*4)*6)
    for i,(w,x,f) in enumerate((('X1',600,1),('K1',1330,-1),('X2',1480,-1),('K2',470,1))): person(c,w,x,872,1,f,**seat(expr='big',eyes='happy',bob=-abs(math.sin(t*5+i))*6))
@sc(75,'dusk',[('log',0.25,3.6,0.5),('clap',0.5,3.4,0.5),('fire',0,4)])
def s75(c,t,d):
    p=t/d; camp(c,'day','mid',t,skyc=dusk_sky(1.0)); tint(c,hexc('#4a4a7a'),0.25); glow(c,960,780,320,hexc('#f6a04a'),0.2); c.cam(960,760,1.3)
    c.blob(680,860,86,34,hexc('#7a5230'),OUT,4,18); c.ell(600,860,16,32,0,hexc('#4a3220'),OUT,3)
    k=((t-0.25)/0.5)%1; hit=abs(math.sin(k*math.pi)); 
    person(c,'X2',700,872,1,1,drop=75,lean=22,expr='smile',fh=(60,lerp(-190,-90,hit**2)),bh=(30,lerp(-190,-90,1-hit**2)),look=(1,0.5))
    cl=abs(math.sin(((t)/0.5)*math.pi))
    person(c,'X3',1230,868,1,-1,expr='smile',fh=(lerp(60,22,cl),-230),bh=(lerp(10,30,1-cl)*0+lerp(-10,18,cl),-230),look=(-1,0.2),tilt=math.sin(t*6)*4)
    person(c,'K3',1060,876,1,-1,**seat(expr='smile'))
@sc(76,'dusk',[('clap',0,4),('fire',0,4),('log',0,4,0.5)])
def s76(c,t,d):
    p=t/d; camp(c,'day','mid',t,skyc=dusk_sky(1.0)); tint(c,hexc('#4a4a7a'),0.25); glow(c,960,780,330,hexc('#f6a04a'),0.22); c.cam(960+90*math.sin(p*math.pi*0.9),760,1.2)
    names=('X1','K3','A','K1','B','X2','K2'); items=list(circle(c,t,names,330,880,t*0.9))
    for i,w,x,y in sorted(items,key=lambda q:q[3]):
        bob=abs(math.sin(t*6+i))*14; a=t*0.9+i*2*math.pi/len(names); f=1 if math.cos(a+math.pi/2)>0 else -1
        person(c,w,x,y,1.0,f,walk=W(t,6,i),amp=16,bob=-bob,expr='big',eyes='happy',fh=(40,-300+bob*3) if int(t*3+i)%2 else None,bh=(-40,-300) if int(t*3+i)%2==0 else None)
@sc(77,'dusk',[('steps',0,4.5),('laugh',1,2)])
def s77(c,t,d):
    p=t/d; camp(c,'day','mid',t,skyc=dusk_sky(0.85)); tint(c,hexc('#d98a4a'),0.1); c.cam(620,760,1.2)
    rock(c,520,840,1.0)
    for i,w in enumerate(('K1','K3','K2')):
        a=t*2.4-i*0.9; x=250+math.cos(a)*300; y=860+math.sin(a)*40; f=1 if -math.sin(a)>0 else -1
        person(c,w,x,y,1.0,f,walk=W(t,10,i),amp=24,expr='big',eyes='happy')
    person(c,'X1',1000,868,1,-1,**seat(expr='smile',look=(-1,0))); person(c,'X5',1180,868,1,-1,**seat(expr='smile',look=(-1,0)))
@sc(78,'night',[('insects',0,4.5),('fire',0,4)])
def s78(c,t,d):
    p=t/d; camp(c,'night','mid',t,fk=1.0); glow(c,960,780,300,hexc('#f08a25'),0.18); e=math.sin(p*math.pi)
    c.cam(960,lerp(700,260,ease(seg(p,0,0.45)) if p<0.55 else 1-ease(seg(p,0.55,0.95))),1.15)
    person(c,'A',1180,868,1,-1,**seat(expr='calm',look=(1,-0.1) if p>0.6 else (-0.5,0)))
@sc(79,'night',[('insects',0,4),('breath',0,4)])
def s79(c,t,d):
    p=t/d; camp(c,'night','mid',t,fire_on=True,fk=0.6); glow(c,960,780,300,hexc('#f08a25'),0.14); c.cam(1200,790,1.35)
    sleeper(c,'A',1080,862,1,t); sleeper(c,'B',1500,862,-1,t+1)
    baby(c,1295,838,0.9,1,rot=0,eyes='closed',t=t,size=0.95)
    sleeper(c,'X1',600,880,1,t+2,'#8a6a45',0.9)
@sc(80,'night',[('insects',0,4.5),('fire',0,4)])
def s80(c,t,d):
    p=t/d; camp(c,'night','mid',t); glow(c,960,780,300,hexc('#f08a25'),0.18); c.cam(760,740,1.3)
    hx=lerp(380,820,seg(p,0.1,0.55)); vis=seg(p,0.05,0.2)>0 and p<0.8
    if p<0.75:
        hyena(c,hx if p<0.55 else lerp(820,380,seg(p,0.55,0.75)),700,0.55,1 if p<0.55 else -1)
    aw=ease(seg(p,0.25,0.4))
    person(c,'A',1050,868,1,-1,**seat(expr='o' if 0.3<p<0.75 else 'calm',lean=lerp(0,-12,aw) if p<0.75 else 0,look=(1,-0.1)))

# ---------------- Chapter 9: growing up ----------------
@sc(81,'day',[('coo',0.5,2),('birds',0,3.5)])
def s81(c,t,d):
    p=t/d; camp(c,'day','mid',t,skyc=(mix(hexc('#a9d8de'),hexc('#f6d68e'),0.2),hexc('#e8ecd6'))); c.cam(1180,770,1.5)
    c.ell(1130,850,130,22,0,hexc('#8a6a45'),OUT,3)
    r=lerp(0,-70,ease(p)); baby(c,1130,832,1.0,1,rot=r,t=t,size=1.2,arms=0.6)
    person(c,'B',1340,862,1,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',look=(-1,0.4),eyes=blink(t))
@sc(82,'day',[('steps',0.5,3.5),('coo',1,2)])
def s82(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1250,790,1.5); x=lerp(1000,1210,ease(p)); ph=math.sin(t*5)
    person(c,'K1',x,872,0.9,1,drop=100,lean=70,expr='smile',fh=(lerp(52,76,(ph+1)/2),-6),bh=(lerp(76,52,(ph+1)/2),-6),ff=(-30,-4),bf=(-50,-4),look=(1,0.2))
    c.line((1290,876),(1340,860),9,hexc('#b99870')); c.blob(1350,858,16,10,hexc('#8a5a2f'),OUT,3,10)
    person(c,'B',1480,862,1,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',look=(-1,0.5),fh=(60,-100) if p>0.5 else None)
@sc(83,'day',[('thud',0.5,3.2,0.8),('laugh',3,1)])
def s83(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1010,770,1.55)
    k=((t-0.2)/0.8)%1; tap=abs(math.sin(k*math.pi)); 
    person(c,'A',800,866,1,1,drop=70,lean=26,expr='smile',fh=(70,lerp(-150,-40,tap**2)),bh=(30,-90),look=(0.8,0.6),ff=(40,0),bf=(70,0)); stick(c,860,lerp(690,830,tap**2)-10,900,lerp(790,880,tap**2))
    k2=((t-0.5)/0.8)%1; tp=abs(math.sin(k2*math.pi))
    person(c,'K1',1090,874,1.15,-1,expr='big',eyes='happy',fh=(56,lerp(-190,-70,tp**2)),bh=(20,-120),look=(-1,0.5),lean=6); stick(c,1034,lerp(700,860,tp**2),1004,lerp(780,884,tp**2),0.8)
@sc(84,'day',[('steps',0,4),('laugh',0.8,2)])
def s84(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(960,780,1.35)
    u=(t*0.6)%1; fwd=(int(t*0.6)%2==0)
    px=lerp(760,1160,u if fwd else 1-u); c.blob(px,880,15,10,hexc('#7a5230'),OUT,3,10)
    for i,(w,x,f) in enumerate((('K1',700,1),('K2',1240,-1),('K4',960,1))):
        person(c,w,x+math.sin(t*3+i)*30*(i==2),876,1.2 if i==0 else 1.0,f,walk=W(t,7,i) if i==2 else None,expr='big',eyes='happy',bob=-abs(math.sin(t*4+i))*5,fh=(50,-110) if i<2 else None)
@sc(85,'day',[('rustle',0,3)])
def s85(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=23); c.cam(1000,760,1.35)
    shrub(c,780,800,1.7,'#6f9a52',berry='#b43a35')
    for sx in(-30,10,60,100): c.poly([(1210+sx,800),(1204+sx,740),(1225+sx,770),(1214+sx,712),(1240+sx,770)],hexc('#4e6b3a'),OUT,2.5)
    shrub(c,1260,810,1.7,'#42663a',berry='#3a2a5b')
    g=seg(p,0.15,0.5); g2=seg(p,0.55,0.9)
    person(c,'E',1010,866,1,1,expr='open' if int(t*2)%2 else 'smile',fh=tolocal(1010,866,1,1,780,700) if (0.1<p<0.5) else (tolocal(1010,866,1,1,1250,720) if p>0.55 else None),look=(1,0))
    person(c,'K3',1100,880,1,-1,expr='smile',tilt=lerp(0,10,g)*math.sin(p*20)+0,look=(-1,0.2)); person(c,'K2',1200,884,1,-1,expr='calm',tilt=6*math.sin(p*14),look=(-1,0.2))
@sc(86,'day',[('rustle',0,2),('steps',2.4,2)])
def s86(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=23); c.cam(lerp(1000,1300,ease(seg(p,0.5,1))),770,1.3)
    shrub(c,900,800,1.6,'#6f9a52',berry='#b43a35')
    pick=seg(p,0,0.5); x=lerp(1000,1500,ease(seg(p,0.55,1)))
    walking=p>0.55
    ph=person(c,'K1',x,880,1.0*1.05,1,walk=W(t,6) if walking else None,expr='smile',fh=None if walking else tolocal(x,880,1.05,1,940,730+math.sin(t*6)*22),lean=0 if walking else 14,look=(-0.4,0.3) if not walking else (1,0))
    basket(c,ph['bh'][0]+4,ph['bh'][1]+34,0.5,0.1+0.8*p,True)
@sc(87,'day',[('strike',0.6,3.4)])
def s87(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1050,780,1.4)
    k=(t*1.5)%1; hit=abs(math.sin(k*math.pi))
    person(c,'X2',1380,866,1,-1,drop=70,lean=26,expr='calm',fh=(70,lerp(-170,-80,hit**2)),bh=(34,-90),look=(-1,0.6),ff=(40,0),bf=(70,0)); c.blob(1270,866,16,11,hexc('#8d8d88'),OUT,3,10)
    k2=((t+0.4)*1.2)%1; h2=abs(math.sin(k2*math.pi))
    person(c,'K1',830,876,1.4,1,drop=50,lean=26,expr='calm',look=(1,0.5),fh=(lerp(60,76,h2),lerp(-130,-70,h2**2)),bh=(lerp(76,60,h2),-70),ff=(30,0),bf=(60,0))
@sc(88,'day',[('rustle',1,2),('laugh',2.6,1.2)])
def s88(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1020,790,1.8); g=ease(seg(p,0.3,0.7))
    person(c,'K1',860,880,1.3,1,expr='smile',eyes='happy' if g>0.5 else 'open',fh=(lerp(30,95,g),-135),bh=(-20,-100),look=(1,0.2))
    person(c,'K3',1180,880,1.15,-1,expr='big' if g>0.6 else 'smile',eyes='happy' if g>0.6 else 'open',fh=(70,-135) if g>0.5 else None,look=(-1,0.2))
    bx=lerp(lerp(930,1000,0),1050,g); c.blob(bx,744+(0),20,14,hexc('#b99a62'),OUT,3,12); c.dot(bx-6,740,5,hexc('#b43a35')); c.dot(bx+6,744,5,hexc('#b43a35'))
@sc(89,'day',[('steps',0,3.5),('laugh',3.2,1.2)])
def s89(c,t,d):
    p=t/d; camp(c,'day','mid',t); 
    if p<0.4:
        c.cam(1000,780,1.5); x=lerp(1500,1300,p/0.4); ph=person(c,'K1',x,880,0.85,-1,walk=W(t,6),expr='smile'); basket(c,ph['bh'][0]+2,ph['bh'][1]+30,0.4,0.5,True)
    else:
        q=seg(p,0.4,1); c.cam(lerp(1200,1000,q),760,1.2); x=lerp(1700,1220,ease(seg(q,0,0.8)))
        ph=person(c,'K1',x,872,1.35,-1,walk=W(t,6) if q<0.8 else None,expr='smile'); basket(c,ph['bh'][0]+2,ph['bh'][1]+40 if q<0.8 else 880,0.6,0.7,True)
        person(c,'X1',860,866,1,1,expr='smile',fh=(60,-290) if q>0.6 else None,look=(1,0)); person(c,'B',1000,866,1,1,expr='smile',look=(1,0))
@sc(90,'day',[('fire',0,4.5),('laugh',1,2),('steps',0,3)])
def s90(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(lerp(1100,960,ease(p)),lerp(740,600,ease(p)),lerp(1.25,0.92,ease(p)))
    person(c,'A',1250,866,1,-1,walk=None,expr='smile',fh=(40+10*math.sin(t*5),-150),look=(-1,0)); stick(c,1180,880,1130,780)
    person(c,'B',780,866,1,1,drop=60,lean=30,expr='smile',fh=tolocal(780,866,1,1,860,880+math.sin(t*5)*5)); basket(c,880,890,0.8,0.6)
    person(c,'X1',1040,866,1,-1,**seat(expr='smile'),fh=(60,-110)); person(c,'X3',1480,866,1,-1,walk=W(t,5),expr='smile'); basket(c,1420,830,0.7,0.8)
    person(c,'T1',650,872,1.0,1,expr='smile',walk=W(t,5,1)); person(c,'K1',540,880,1.35,1,expr='smile',fh=tolocal(540,880,1.35,1,620,810)); 
    for i,w in enumerate(('K2','K4')): person(c,w,330+i*130+math.sin(t*3+i)*30,884,1,1,walk=W(t,6,i),expr='big')

# ---------------- Chapter 10: what changed ----------------
def farm_bg(c,t,sky='dawn',crop=0.0,hut_on=True):
    savanna(c,sky,'wet' if crop<0.99 else 'mid',t,seed=30,trees=False,clouds=False,gdens=0.3)
    c.rect(-2000,640,4000,1400,hexc('#9bb765'),None,0,)
    for i in range(7):
        y=720+i*55; c.rect(-200,y,2200,y+34,hexc('#8a6a45'),OUT,3)
        for x in range(-100,2100,60):
            h=crop*(40+((x*7+i)%5)*3)
            if crop>0.02: 
                col=mix(hexc('#6fae4a'),hexc('#e0b84a'),seg(crop,0.6,1))
                c.poly([(x,y+16),(x-8,y+14-h),(x+4,y+10-h*1.1),(x+10,y+16)],col,OUT,2.2)
            else: c.dot(x,y+17,3,hexc('#5f4429'))
    if hut_on: hut(c,380,720,1.1); hut(c,640,700,0.8)
@sc(91,'dawn',[('wind',0,3.5),('birds',1.5,2)])
def s91(c,t,d):
    p=t/d
    if p<0.42:
        camp(c,'day','mid',t,skyc=(hexc('#8fb6d6'),hexc('#f6d68e'))); c.cam(960,720,lerp(2.4,4.6,p/0.42))
    else:
        q=seg(p,0.42,1); farm_bg(c,t,'dawn',0,True); c.cam(960,540,lerp(1.4,1.0,ease(q)))
        c.par=0.1; c.blob(960,lerp(700,380,ease(q)),lerp(120,70,q),lerp(120,70,q),hexc('#f5a43a'),None,0,22); c.par=1.0
        tint(c,hexc('#f6c88a'),0.18*(1-q))
@sc(92,'day',[('rustle',0,4),('birds',0,2)])
def s92(c,t,d):
    p=t/d; farm_bg(c,t,'day',0,True); c.cam(lerp(800,1200,p),800,1.25)
    for i,(w,x,f) in enumerate((('X5',900,1),('X3',1300,1))):
        xx=x+p*140; person(c,w,xx,860+i*10,1,f,drop=70,lean=45,expr='calm',fh=tolocal(xx,860+i*10,1,f,xx+90,900+i*10+math.sin(t*5)*6),look=(1,0.6),ff=(40,0),bf=(60,0))
    person(c,'K2',1100,900,1,1,expr='smile',look=(1,0.2))
@sc(93,'day',[('rustle',2.4,2),('wind',0,4)])
def s93(c,t,d):
    p=t/d; g=ease(seg(p,0,0.55)); farm_bg(c,t,'day',g,True); c.cam(1000,800,1.2)
    if p>0.55:
        for i,(w,x) in enumerate((('X5',900),('X3',1250))): person(c,w,x,870+i*20,1,1,drop=50,lean=35,expr='smile',fh=tolocal(x,870+i*20,1,1,x+80,860+i*20+math.sin(t*5+i)*18)); 
        basket(c,1060,930,1.1,0.9*seg(p,0.55,1))
@sc(94,'day',[('steps',0,3),('rustle',1,3)])
def s94(c,t,d):
    p=t/d; farm_bg(c,t,'day',1.0,False); c.cam(1050,760,1.2)
    c.poly([(1060,640),(1060,520),(1180,420),(1300,520),(1300,640)],hexc('#c9a45c'),OUT,4.5); c.rect(1020,640,1340,664,hexc('#7a5230'),OUT,4)
    for x in(1050,1310): c.line((x,664),(x,740),9,hexc('#7a5230'))
    c.poly([(1150,640),(1150,570),(1210,570),(1210,640)],hexc('#4a3220'),OUT,3)
    for i in range(3):
        u=seg(p,i*0.22,i*0.22+0.4); x=lerp(700+i*40,1180,ease(u)); y=lerp(868,740,ease(seg(u,0.7,1)))
        if u<1: person(c,('X5','X3','X1')[i],x-30,870,1,1,walk=W(t,5,i),expr='calm',fh=(40,-150)); jar(c,x+20,y-100,0.7)
    person(c,'X2',1450,870,1,-1,expr='smile',look=(-1,0),fh=(60,-130) if p>0.7 else None); jar(c,1520,880,0.8); jar(c,1580,882,0.7)
@sc(95,'day',[('animal',1,3),('rustle',2,2)])
def s95(c,t,d):
    p=t/d; farm_bg(c,t,'day',0.8,True); c.cam(1000,800,1.35)
    for x in range(760,1500,120): c.line((x,860),(x,780),8,hexc('#7a5230'))
    c.line((760,800),(1480,800),6,hexc('#7a5230')); c.line((760,835),(1480,835),6,hexc('#7a5230'))
    for i,x in enumerate((980,1200,1360)): antelope(c,x,880+i*3,0.5,-1 if i%2 else 1,0,'stand',head=0.8 if int(t*1.3+i)%2 else 0.1)
    person(c,'K2',700,890,1.2,1,expr='smile',fh=tolocal(700,890,1.2,1,lerp(780,950,ease(p)),700),look=(1,0.2)); person(c,'X5',620,880,1.0,1,expr='smile',fh=tolocal(620,880,1,1,lerp(700,930,ease(p)),720),look=(1,0.3))
@sc(96,'day',[('rustle',0,4),('steps',2.7,1.2)])
def s96(c,t,d):
    p=t/d; i,q=seq(p,3)
    if i==0:
        c.img[:]=hexc('#b78f5f'); c.rect(-100,640,2100,1200,hexc('#8a6a45'),OUT,4); c.cam(960,700,1.0)
        for k in range(4): jar(c,500+k*90,820,1.3,'#b9764a'); 
        c.blob(1250,800,150,60,hexc('#e0b84a'),OUT,4,20)
        person(c,'X5',900,880,1,1,expr='smile',fh=(60,-100+math.sin(t*5)*10),look=(0.5,0.2))
    elif i==1:
        farm_bg(c,t,'day',0.6,False); c.cam(960,780,1.2)
        for k in range(8): rock(c,700+k*76,880,0.4)
        person(c,'X1',720,876,1,1,expr='calm',fh=(70,-170),look=(1,0)); person(c,'X6',1260,876,1,-1,expr='calm',fh=(70,-170),look=(-1,0))
    else:
        farm_bg(c,t,'day',0.6,True); c.cam(380,790,1.7)
        c.poly([(330,720),(330,640),(430,640),(430,720)],hexc('#4a3220'),OUT,3)
        for k,(w,x,s) in enumerate((('X5',300,1.0),('X3',430,0.98),('K2',360,0.6))): person(c,w,x,860,s,1,expr='smile',look=(0.2,0))
# ---- modern indoor
def room(c,t,wall='#efe2c9',floor='#7a5236'):
    c.img[:]=hexc(wall); c.rect(-200,760,2200,1200,hexc(floor),OUT,4); c.shadow=hexc('#5e4029'); c.smokec=hexc('#e6e3dc')
    c.rect(1380,170,1760,520,hexc('#bfe3ea'),OUT,6); c.line((1570,170),(1570,520),5); c.line((1380,345),(1760,345),5)
    c.blob(1600,260,40,40,hexc('#f9e27d'),None,0,16)
def sofa(c,x=1130,y=800,s=1.0):
    c.poly([(x-260*s,y-210*s),(x+260*s,y-210*s),(x+260*s,y),(x-260*s,y)],hexc('#7d93ab'),OUT,5); c.poly([(x-300*s,y-90*s),(x+300*s,y-90*s),(x+300*s,y+10*s),(x-300*s,y+10*s)],hexc('#8aa1ba'),OUT,5)
    c.poly([(x-60*s,y-90*s),(x+120*s,y-80*s),(x+90*s,y-30*s),(x-80*s,y-34*s)],hexc('#f0cd6a'),OUT,3.5)
def cot(c,x=420,y=830):
    c.poly([(x-140,y-130),(x+140,y-130),(x+140,y),(x-140,y)],hexc('#d9b98a'),OUT,5)
    for i in range(-5,6): c.line((x+i*26,y-130),(x+i*26,y-10),4,hexc('#8a6238'))
    c.line((x-140,y-130),(x+140,y-130),8,hexc('#8a6238'))
def plant(c,x=1830,y=830):
    c.poly([(x-40,y),(x-30,y-60),(x+30,y-60),(x+40,y)],hexc('#b9764a'),OUT,4)
    for a in(-50,-20,10,40): c.blob(x+a,y-110-abs(a)*0.5,16,38,hexc('#6aa056'),OUT,3,12,ang=a)
@sc(97,'indoor',[('cry',0,4.5),('rustle',2,2)])
def s97(c,t,d):
    p=t/d; room(c,t); cot(c); plant(c); sofa(c,1130,820); c.cam(1080,720,1.2)
    cry=p<0.7; sw=math.sin(t*3)
    person(c,'M1',1130,830,1,-1,drop=80,ff=(50,0),bf=(70,0),expr='worry' if cry else 'smile',hold=(32,-125+0,dict(rot=-15+sw*6*(p>0.4),cry=cry,eyes='open' if cry else 'closed',t=t,arms=0.5)),fh=(50,-98),bh=(10,-102),look=(-0.3,0.5),shadow=False)
@sc(98,'indoor',[('rustle',1.5,2),('steps',0,1.5)])
def s98(c,t,d):
    p=t/d; room(c,t); cot(c); plant(c); sofa(c,1130,820); c.cam(1180,750,1.42)
    e=ease(seg(p,0.25,0.6)); xx=lerp(800,1000,ease(seg(p,0,0.3)))
    bx0,by0=1360-30,830-125; bx,by=lerp(bx0,xx+32,e),lerp(by0,830-185,e)
    person(c,'M2',xx,862,1.0,1,walk=W(t,6.5) if p<0.3 else None,expr='smile',fh=tolocal(xx,862,1,1,bx+18,by+16) if p>0.25 else None,bh=tolocal(xx,862,1,1,bx-26,by+18) if p>0.25 else None,look=(0.6,0.4))
    baby(c,bx,by,0.88,1,rot=lerp(-10,-25,e),eyes='closed',t=t)
    eat=seg(p,0.6,1)
    person(c,'M1',1360,830,1.0,-1,drop=80,ff=(50,0),bf=(70,0),expr='smile',fh=((-5,-270) if (eat>0 and math.sin(t*4.5)>0) else (55,-110)),look=(-0.5,0.2),shadow=False)
@sc(99,'day',[('fire',0,4),('rustle',0,4)])
def s99(c,t,d):
    p=t/d; m=seg(p,0.45,1.0)
    def L(c):
        camp(c,'day','mid',t); c.cam(960,780,1.25)
        for i,(w,x,f) in enumerate((('X1',700,1),('X2',1220,-1),('B',860,1),('A',1080,-1))): person(c,w,x,866,1,f,**seat(expr='smile',fh=(55,-100)) if w!='A' else dict(expr='smile',hold=hold(-20,t=t,eyes='closed'),fh=(50,-163),bh=(6,-170)))
    def R(c):
        room(c,t); sofa(c,1000,820); c.cam(960,780,1.25)
        person(c,'M3',700,830,1,1,expr='smile',drop=80,ff=(50,0),bf=(70,0)); person(c,'M2',1290,830,1,-1,expr='smile',drop=80,ff=(50,0),bf=(70,0),fh=(55,-110))
        person(c,'M1',1000,862,1,-1,expr='smile',hold=hold(-20,t=t,eyes='closed'),fh=(50,-163),bh=(6,-170))
    split(c,L,R,0.5)
    if m>0:
        c2=Ctx(c.W,c.H,c.boil); run(c2,R); a=ease(m); cv2.addWeighted(c2.img,a,c.img,1-a,0,c.img)
@sc(100,'indoor',[('coo',0.5,3)])
def s100(c,t,d):
    p=t/d; fade=ease(seg(p,0.55,0.95)); room(c,t)
    cot(c); plant(c); sofa(c,1130,820)
    tint(c,hexc('#fbe9d0'),fade); c.cam(960,740,lerp(1.15,0.95,ease(p)))
    c.shadow=hexc('#e3cfb0')
    person(c,'M3',700,860,1,1,expr='smile',drop=0,fh=(55,-120),look=(1,0.4),lean=10)
    person(c,'M2',1230,860,1,-1,expr='smile',fh=(55,-120),look=(-1,0.4),lean=10)
    person(c,'M1',960,866,1,-1,drop=80,ff=(50,0),bf=(70,0),expr='smile',hold=(32,-125,dict(rot=-12,eyes='closed',t=t)),fh=(50,-98),bh=(10,-102),look=(0.2,0.5))
