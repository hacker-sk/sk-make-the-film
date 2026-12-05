from common import *
W=lambda t,sp=7.0,o=0: t*sp+o
def honey_bg(c,t,seed=9,sky='day'):
    savanna(c,sky,'mid',t,seed=seed,trees=False); honey_tree(c,1500,720,1.35); tree(c,1000,700,1.0); rock(c,1250,880,1.1); rock(c,900,905,0.8)

# ---------------- Chapter 4: honeyguide ----------------
@sc(31,'day',[('whistle',0.4,3),('birds',0,3.5)])
def s31(c,t,d):
    p=t/d; honey_bg(c,t); c.cam(1000,lerp(760,560,ease(seg(p,0.55,1))),1.25)
    for i in range(4): c.blob(1380+i*40+math.sin(t*8+i)*8,470+i*14+math.cos(t*7+i)*6,9,6,hexc('#3b3a33'),None,0)
    on=math.sin(t*9)>0
    person(c,'A',800,862,1.0,1,fh=(34,-306),bh=(22,-300),expr='o' if on else 'flat',tilt=8,look=(0.6,-0.5))
    for k in range(3 if on else 1): c.arc(880,556,20+k*18,-50,50,3,hexc('#6e7a80'))
@sc(32,'day',[('birds',0,2),('whistle',1.2,1)])
def s32(c,t,d):
    p=t/d; honey_bg(c,t); c.cam(1130,640,1.3)
    c.line((1150,500),(1450,470),11,hexc('#7a5636'))
    hop=abs(math.sin(t*3.2))*14*(1 if p>0.3 else 0)
    bird(c,1290,452-hop,1.4,-1,flap=0,beak=1); 
    person(c,'A',900,862,1.0,1,expr='o',look=(1,-1),tilt=-10,fh=(40,-200))
@sc(33,'day',[('wings',0,4)])
def s33(c,t,d):
    p=t/d; honey_bg(c,t); u=ease(seg(p,0.1,0.8)); bx=lerp(950,1330,u); by=lerp(450,610,u)-math.sin(u*math.pi)*30
    c.cam(lerp(1050,1250,u),620,1.3)
    fl=t*3.2 if 0.1<p<0.85 else 0
    bird(c,bx,by,1.3,1,flap=fl,tilt=0.4)
    person(c,'A',780,862,1.0,1,expr='o',look=(1,-0.7))
@sc(34,'day',[('steps',0,4.5),('wings',0.5,3)])
def s34(c,t,d):
    p=t/d; honey_bg(c,t,seed=11); ax=lerp(640,1330,p); c.cam(ax+250,720,1.22)
    hop=int(p*4); bx=ax+330+((p*4)%1<0.3)*0
    fl=((p*4)%1)<0.35
    bird(c,ax+340,lerp(560,590,(hop%2)),1.2,1,flap=t*3.5 if fl else 0)
    stepo=math.sin(W(t,6.5))
    person(c,'A',ax,862,1.0,1,walk=W(t,6.5),expr='calm',look=(1,-0.3))
    rock(c,1010,900,0.9); rock(c,1180,905,0.7)
@sc(35,'day',[('wings',0,1.2),('bees',2.5,2)])
def s35(c,t,d):
    p=t/d; honey_bg(c,t); c.cam(lerp(1250,1480,ease(p)),lerp(720,650,ease(p)),lerp(1.2,2.0,ease(p)))
    c.line((1330,560),(1420,520),9,hexc('#7a5636')); bird(c,1370,500+math.sin(t*5)*3,1.3,1,beak=1)
    person(c,'A',1180,862,1.0,1,expr='o',look=(1,-0.6),fh=(70,-190))
@sc(36,'day',[('bees',0,4)])
def s36(c,t,d):
    p=t/d; honey_bg(c,t); c.cam(1470,690,2.6)
    c.blob(1502,640,46,70,hexc('#d9a441'),OUT,4,18)
    for i in range(3):
        for j in range(3): c.poly([(1480+i*22,610+j*26),(1490+i*22,602+j*26),(1500+i*22,610+j*26),(1500+i*22,622+j*26),(1490+i*22,630+j*26),(1480+i*22,622+j*26)],hexc('#f0c14d'),hexc('#b8802a'),2,jit=False)
    bees(c,1500,640,t,9,90)
    person(c,'A',1260,870,1.0,1,expr='o',eyes='wide' if p>0.4 else 'open',look=(1,-0.2),lean=14)
@sc(37,'day',[('fire',0.5,3.5),('bees',0,4.5)])
def s37(c,t,d):
    p=t/d; honey_bg(c,t); c.cam(1430,700,2.0)
    g=ease(seg(p,0.15,0.5)); hx,hy=lerp(1340,1445,g),lerp(770,665,g)
    person(c,'A',1330,870,1.0,1,expr='calm',look=(1,-0.4),fh=tolocal(1330,870,1,1,hx,hy),lean=10)
    c.blob(hx+10,hy-4,24,13,hexc('#b99a52'),OUT,3,12,ang=-20); glow(c,hx+20,hy-10,26,hexc('#f08a25'),0.7)
    for i in range(6):
        u=(t*0.6+i/6)%1; c.blob(hx+30+u*70+math.sin(u*9+i)*8,hy-24-u*20,6+u*12,6+u*10,mix(hexc('#e6e3dc'),c.shadow,u*0.6),None,0,10)
    c.blob(1502,640,46,70,hexc('#d9a441'),OUT,4,18); bees(c,1500,640,t,max(2,int(8*(1-seg(p,0.3,0.9)))),80,calm=1-0.7*seg(p,0.3,0.9))
@sc(38,'day',[('cut',0.5,3)])
def s38(c,t,d):
    p=t/d; honey_bg(c,t); c.cam(1430,700,2.0)
    pull=ease(seg(p,0.35,0.9)); c.blob(1502,640,46,70,hexc('#2b1d14'),OUT,4,18)
    cx=lerp(1500,1400,pull); cy=lerp(650,720,pull)
    c.poly([(cx-40,cy-34),(cx+22,cy-40),(cx+30,cy+36),(cx-28,cy+40)],hexc('#e8b73f'),OUT,4)
    for i in range(3):
        for j in range(3): c.dot(cx-24+i*20,cy-20+j*22,6,hexc('#c58a22'))
    tw=math.sin(t*9)*8 if p<0.4 else 0
    person(c,'A',1340,870,1.0,1,expr='calm',look=(1,-0.3),fh=tolocal(1340,870,1,1,1480+tw,630),bh=tolocal(1340,870,1,1,cx-30,cy+10),lean=12)
    flake(c,1485+tw,625,0.7); bees(c,1500,600,t,4,110,calm=0.5)
@sc(39,'day',[('drip',0,3)])
def s39(c,t,d):
    p=t/d; honey_bg(c,t); e=ease(seg(p,0.45,0.75)); c.cam(lerp(1390,1330,e),lerp(790,600,e),lerp(2.6,2.0,e))
    c.blob(1400,870,46,14,hexc('#8a6238'),OUT,3.5,14)
    for k in range(5):
        u=(t*0.9+k/5)%1; c.blob(1400,730+u*120,5,9,hexc('#e8a825'),None,0,8)
    c.poly([(1384,640),(1416,640),(1404,730),(1396,730)],hexc('#e8a825'),None,0)
    person(c,'A',1300,872,1.0,1,expr='smile',eyes='happy' if p>0.5 else 'open',fh=tolocal(1300,872,1,1,1400,640) if p<0.55 else (30,-265),bh=(40,-130),lean=10,look=(0.5,0.4))
    c.blob(1400,624,40,20,hexc('#e8b73f'),OUT,3.5,12) if p<0.55 else None
@sc(40,'day',[('wings',3.1,1.4),('rustle',1,2)])
def s40(c,t,d):
    p=t/d; honey_bg(c,t); c.cam(1300,720,1.3)
    c.line((1180,530),(1440,500),10,hexc('#7a5636'))
    go=seg(p,0.72,1)
    bird(c,lerp(1310,1800,go*go),lerp(512,300,go),1.3,-1 if go==0 else 1,flap=t*3.5 if go>0 else 0)
    mv=ease(seg(p,0.25,0.75)); ax=1300
    ph=person(c,'A',ax,872,1.0,1,expr='calm',walk=None,fh=tolocal(ax,872,1,1,lerp(1400,1120,mv),lerp(720,860,mv)),lean=10*(1-mv),look=(lerp(1,-1,mv),0.1))
    if mv<1: c.poly([(lerp(1380,1100,mv),lerp(700,845,mv)),(lerp(1430,1140,mv),lerp(700,845,mv)),(lerp(1420,1140,mv),lerp(740,872,mv)),(lerp(1388,1100,mv),lerp(742,872,mv))],hexc('#e8b73f'),OUT,3.5)
    if mv>0.9:
        for i in range(8): c.blob(1100+i*10,860-(i%3)*6,16,8,hexc('#5f9a45'),OUT,2.5,8)

# ---------------- Chapter 5 ----------------
@sc(41,'day',[('rustle',0.5,2.5)])
def s41(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1300,740,1.5); e=ease(seg(p,0.2,0.75))
    person(c,'B',1330,860,1.0,-1,drop=lerp(95,0,e),ff=(40,0),bf=(60,0),expr='calm',hold=hold(-20,t=t,eyes='closed'),fh=(50,-163),bh=(6,-170),look=(-0.6,0.4))
@sc(42,'day',[('steps',0,4),('rustle',0,4)])
def s42(c,t,d):
    p=t/d; x=lerp(480,1500,p); savanna(c,'day','mid',t,seed=12); c.cam(x+100,740,1.3)
    person(c,'B',x,862,1.0,1,walk=W(t,6),expr='calm',hold=hold(-70+math.sin(W(t,6)*2)*4,t=t,eyes='closed'),fh=(50,-163),bh=(6,-170),bob=abs(math.sin(W(t,6)))*3)
    fgrass(c,18,940,1060,'#5d8a45',1.5,seed=8); 
@sc(43,'day',[('dig',0,4),('rustle',1,2)])
def s43(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=12); c.cam(930,780,1.55)
    baby(c,1040,850,0.95,1,rot=0,eyes='open',t=t)
    ph=person(c,'B',890,865,1.0,1,drop=lerp(0,80,ease(seg(p,0,0.35))),lean=lerp(0,45,ease(seg(p,0,0.35))),expr='calm',look=(0.6,0.7),
        fh=tolocal(890,865,1,1,960+math.sin(t*5)*8,880),bh=tolocal(890,865,1,1,1000,820),ff=(40,0),bf=(60,0))
    basket(c,770,885,0.9,0.4+0.4*p)
@sc(44,'day',[('steps',0,1.5),('rustle',1.8,1.5)])
def s44(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1150,740,1.35)
    ax=lerp(1600,1180,ease(seg(p,0,0.35)))
    e=ease(seg(p,0.35,0.65)); bx0,by0=1230,860-125
    bx,by=lerp(bx0,ax+32,e),lerp(by0,860-185,e)
    ph=person(c,'A',ax,862,1.0,1,walk=W(t,7) if p<0.35 else None,expr='smile',
        fh=tolocal(ax,862,1,1,bx+18,by+16) if p>0.3 else (50,-130),bh=tolocal(ax,862,1,1,bx-24,by+18) if p>0.3 else None,look=(-0.5,0.4))
    baby(c,bx,by,0.88,1,rot=lerp(-10,-25,e),eyes='closed',t=t)
    if p<0.3: basket(c,ph['fh'][0]+10,ph['fh'][1]+50,0.7,0.8)
    dr=seg(p,0.65,1)
    person(c,'B',1290,862,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',fh=(-5,-290) if (dr>0 and math.sin(t*3.5)>0) else (55,-130),look=(-0.3,0.2))
    gourd(c,1220 if dr==0 else 1255,872,0.8) if dr==0 else None
@sc(45,'day',[('fire',0,4),('cry',0,2.2),('coo',2.4,1.5)])
def s45(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1040,750,lerp(1.4,1.75,ease(p))); cry=p<0.55; sw=math.sin(t*2.6)
    person(c,'A',1060+sw*2,862,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='worry' if cry else 'smile',eyes=blink(t,2.5) if not cry else 'open',
       hold=(30,-125,dict(rot=-12+sw*5,cry=cry,eyes='closed' if not cry else 'open',t=t,arms=0.4)),fh=(48,-100),bh=(10,-102),look=(-0.4,0.6))
@sc(46,'day',[('laugh',1,2),('coo',2.5,1.5)])
def s46(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1130,780,1.55)
    person(c,'K3',980,872,1.0,1,expr='big' if int(t*3)%2 else 'wavy',eyes='wide' if int(t*3)%2 else 'happy',tilt=math.sin(t*5)*10,fh=(40,-240),bh=(30,-250),look=(1,0))
    baby(c,1200,850,1.0,-1,rot=0,t=t,eyes='open')
    person(c,'X1',1330,862,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',fh=tolocal(1330,862,1,-1,1235,810),look=(-0.7,0.4))
@sc(47,'day',[('laugh',0.5,1),('fire',0,4.5)])
def s47(c,t,d):
    p=t/d; i,q=seq(p,3); 
    if i==0:
        camp(c,'day','mid',t); c.cam(960,760,1.5)
        person(c,'X1',760,862,1,1,drop=95,ff=(40,0),bf=(60,0),expr='smile',fh=(70+q*60,-110),look=(1,0.2)); person(c,'X2',1160,862,1,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',fh=(55,-120),look=(1,0.2))
        c.dot(960+0,745+q*0,9,hexc('#b5503c'))
    elif i==1:
        camp(c,'day','mid',t); c.cam(1380,770,1.5)
        person(c,'X3',1280,862,1,1,drop=95,ff=(40,0),bf=(60,0),expr='calm',look=(1,0.3),bob=math.sin(t*3)); person(c,'K2',1400,870,1,1,drop=80,ff=(30,0),bf=(40,0),expr='smile'); person(c,'X5',1540,862,1,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',look=(-1,0.2),tilt=4)
    else:
        camp(c,'day','mid',t); c.cam(700,760,1.4)
        x=500+q*400
        person(c,'X4',x,866,1,1,walk=W(t,5),expr='smile'); person(c,'X6',x+130,866,1,1,walk=W(t,5,1),expr='calm'); basket(c,x+75,820,0.8,0.7); person(c,'K4',x+250,880,1,1,walk=W(t,7),expr='big')
@sc(48,'day',[('steps',0,2),('laugh',2,1.5),('rustle',1,2)])
def s48(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(lerp(800,1300,ease(p)),760,1.35)
    person(c,'X1',700,862,1,1,drop=95,ff=(40,0),bf=(60,0),expr='smile',fh=(60,-130) if p<0.3 else None)
    person(c,'X2',1000,862,1,-1,expr='smile',fh=(60,-130) if 0.3<p<0.6 else None,look=(-1,0))
    person(c,'X5',1300,862,1,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',fh=(55,-125) if p>0.6 else None,look=(-1,0))
    kx=lerp(800,1210,ease(p)); person(c,'K1',kx,880,1,1,walk=W(t,5) if (p%0.33)<0.2 else None,expr='big',eyes='happy')
    u=(p*3)%1; c.dot(lerp(700,1000,u)+ (300*int(p*3)) ,780-math.sin(u*3.1)*60,8,hexc('#b5503c'))
@sc(49,'day',[('chew',0.5,3),('fire',0,4)])
def s49(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1050,790,1.5)
    ch=int(t*4)%2
    person(c,'K4',880,876,1.3,1,drop=60,ff=(30,0),bf=(45,0),expr='big' if ch else 'smile',eyes='happy',fh=(30,-150) if int(t*1.5)%2 else (40,-100),look=(1,0))
    c.blob(960,880,34,10,hexc('#8a5a2f'),OUT,3,12)
    person(c,'X5',1110,862,1,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',look=(-1,0.3))
    person(c,'B',1360,862,1,-1,drop=95,ff=(40,0),bf=(60,0),expr='calm',hold=(30,-125,dict(rot=-10,t=t,eyes='closed')),fh=(48,-100),bh=(10,-102),look=(-0.4,0.4))
@sc(50,'day',[('wind',0,4.5),('laugh',1,1.5)])
def s50(c,t,d):
    p=t/d; camp(c,'day','mid',t); z=lerp(1.5,0.8,ease(p)); c.cam(lerp(1150,960,p),lerp(760,520,ease(p)),z)
    person(c,'B',1300,862,1,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',hold=(30,-125,dict(rot=-10,t=t,eyes='closed')),fh=(48,-100),bh=(10,-102))
    person(c,'X1',850,862,1,1,drop=95,ff=(40,0),bf=(60,0),expr='smile'); person(c,'X2',1060,862,1,-1,expr='calm',fh=tolocal(1060,862,1,-1,980,800))
    for i,(w,sx) in enumerate((('K1',300),('K2',420),('K4',360))): person(c,w,sx+math.sin(t*3+i)*40,880+i*6,1,1 if math.sin(t*3+i)>0 else -1,walk=W(t,6,i),expr='big')
    ax=lerp(1750,1450,ease(p)); person(c,'A',ax,862,1,-1,walk=W(t,6.5),expr='smile'); basket(c,ax-60,830,0.8,0.8)

# ---------------- Chapter 6: seasons ----------------
@sc(51,'dry',[('wind',0,3.5)])
def s51(c,t,d):
    p=t/d; camp(c,'dry','dry',t,fire_on=False,smoke_on=False); c.cam(lerp(900,-100,ease(p)),700,1.0)
    waterhole(c,-350,800,1.0,0.35,t)
    for i in range(5): c.poly([(x,590+i*4+math.sin(x*0.03+t*4+i)*3) for x in range(-1000,2400,60)],None,hexc('#f6f1de'),2.5,False,jit=False)
@sc(52,'dry',[('splash',2,2),('wind',0,4)])
def s52(c,t,d):
    p=t/d; savanna(c,'dry','dry',t,seed=3); c.cam(lerp(-120,-330,ease(p)),820,2.2)
    waterhole(c,-350,800,1.0,0.4,t); prints(c,100,860,-200,812,8)
@sc(53,'dry',[('splash',1,3),('wind',0,4)])
def s53(c,t,d):
    p=t/d; savanna(c,'dry','dry',t,seed=3); c.cam(-150,770,1.35); waterhole(c,-350,800,1.0,0.5,t)
    for i,(x,f) in enumerate(((-480,1),(-300,1),(-200,-1))):
        antelope(c,x,860+i*6,0.85,f,0,'stand',head=0.9 if (int(t*1.2+i)%3) else 0.2)
    person(c,'A',-20,868,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='calm',look=(1,0)); person(c,'X1',110,868,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='calm',look=(1,0))
    shrub(c,-40,880,1.2,'#b3ad63'); shrub(c,130,884,1.1,'#b3ad63')
@sc(54,'dry',[('steps',0.5,3),('wind',0,4.5)])
def s54(c,t,d):
    p=t/d; savanna(c,'dry','dry',t,seed=3); c.cam(lerp(-100,200,p),770,1.3); waterhole(c,-350,800,1.0,0.5,t)
    for x in(-440,-310): antelope(c,x,860,0.7,1,0,'stand',head=0.9)
    sig=seg(p,0.05,0.35); x1=lerp(-50,260,seg(p,0.3,1)); 
    person(c,'A',x1,870,1.0,1,drop=70,walk=W(t,4) if p>0.3 else None,fh=(60,-280) if 0<sig<1 and p<0.3 else None,expr='calm',look=(-0.3,0))
    person(c,'X1',x1-150,870,1.0,1,drop=70,walk=W(t,4,1) if p>0.3 else None,expr='calm',look=(-0.3 if p>0.3 else 1,0))
    shrub(c,x1+60,885,1.4,'#b3ad63')
@sc(55,'dry',[('wind',0,4),('thunder',2.5,1.5)])
def s55(c,t,d):
    p=t/d; a=SKY['dry'];b=SKY['rain']; sk=(mix(hexc(a[0]),hexc(b[0]),p),mix(hexc(a[1]),hexc(b[1]),p))
    camp(c,'dry','dry',t,skyc=sk,fire_on=True,fk=0.7); c.cam(960,lerp(560,400,ease(p)),1.15)
    for i in range(int(3+p*6)): cloud(c,200+i*230+t*20,160+(i%3)*30-p*20,lerp(1.2,2.4,p),'#8c98a2' if p>0.4 else '#e0e6e6')
@sc(56,'rain',[('rain',0,4),('thunder',0.2,1.5)])
def s56(c,t,d):
    p=t/d; camp(c,'rain','mid',t,fire_on=False,smoke_on=False); c.cam(1250,760,1.2)
    bun=ease(seg(p,0.3,0.7)); basket(c,1100,885,1.0,0.8); 
    if bun>0: c.poly([(1040,850),(1170,850),(1160+30*bun,880),(1050-30*bun,880)],hexc('#8a6a45'),OUT,4)
    person(c,'A',lerp(950,1120,ease(seg(p,0,0.5))),862,1.0,1,walk=W(t,7) if p<0.5 else None,drop=lerp(0,60,bun) if p>0.5 else 0,lean=20,expr='worry',fh=(70,-100) if p>0.5 else None)
    person(c,'B',lerp(1450,1400,p),862,1.0,-1,drop=lerp(80,0,ease(seg(p,0,0.4))),expr='worry',hold=hold(-15,t=t,eyes='closed'),fh=(50,-163),bh=(6,-170))
    rain_fx(c,t,90)
@sc(57,'wet',[('rain',0,1.5),('rustle',2.5,1.5),('birds',2,2)])
def s57(c,t,d):
    p=t/d; g=ease(p); savanna(c,'day',float(g),t,seed=17,gdens=1+g*0.8); c.cam(1100,780,1.4)
    for x,y,r in scat(31,20,300,1900,780,980): grass(c,x,y,r*(0.5+g*1.4),'#6a9650' if g>0.5 else '#b8a85a')
    shrub(c,1120,800,2.2,'#5a9a46' if g>0.5 else '#b3ad63',berry='#b43a35' if g>0.4 else None)
    hx,hy=lerp(700,1050,ease(seg(p,0.5,0.9))),lerp(880,720,ease(seg(p,0.5,0.9)))
    if p>0.5: hand_arm(c,hx-180,300,hx,hy)
@sc(58,'wet',[('dig',0,2),('rustle',2,2),('birds',0,4)])
def s58(c,t,d):
    p=t/d; savanna(c,'day','wet',t,seed=17,gdens=1.4); c.cam(960,740,1.12)
    for x,y,r in scat(31,20,300,1900,780,980): grass(c,x,y,r*1.4,'#6a9650')
    person(c,'X4',620,862,1,1,drop=50,lean=40,expr='smile',fh=tolocal(620,862,1,1,780+math.sin(t*5)*6,880),look=(0.6,0.7)); stick(c,770+math.sin(t*5)*6,840,790,890); basket(c,520,890,0.8,0.2+0.7*p)
    shrub(c,1250,800,1.9,'#5a9a46',berry='#b43a35'); person(c,'X3',1100,872,1,1,expr='smile',fh=tolocal(1100,872,1,1,1210,700+math.sin(t*4)*18),lean=8); basket(c,1050,895,0.8,0.15+0.75*p,True)
@sc(59,'wet',[('birds',0,4),('wings',1,2)])
def s59(c,t,d):
    p=t/d; savanna(c,'day','wet',t,seed=18,trees=False); tree(c,1350,720,1.25,'#5f9a45',flower=True); c.cam(1150,700,1.3)
    bird(c,1230+math.sin(t*2)*60,520+math.cos(t*3)*30,1.2,1 if math.sin(t*2)>0 else -1,flap=t*3)
    person(c,'A',860,862,1,1,expr='o' if p>0.2 else 'calm',look=(1,-1),fh=(80,-310) if p>0.2 else None)
    person(c,'X1',1000,862,1,1,expr='smile',look=(1,-0.7) if p>0.5 else (-1,0)); 
@sc(60,'day',[('rustle',0,2),('steps',2.2,2.3)])
def s60(c,t,d):
    p=t/d; camp(c,'day','mid',t,fire_on=True,fk=lerp(1.0,0.3,seg(p,0.4,0.6)) if p<0.5 else 0.3); w=seg(p,0.45,1); c.cam(lerp(1000,1500,w),760,lerp(1.3,0.95,w))
    mv=lambda x0,d_:x0+ease(w)*d_
    person(c,'A',mv(1250,700),862,1,1,walk=W(t,5) if w>0 else None,lean=-15,expr='calm',fh=None if w>0 else tolocal(1250,862,1,1,1300,700))
    c.poly([(mv(1190,700),700),(mv(1250,700),690),(mv(1260,700),790),(mv(1200,700),800)],hexc('#8a6a45'),OUT,4) 
    person(c,'B',mv(1400,720),862,1,1,walk=W(t,5,1) if w>0 else None,expr='calm',hold=hold(-60,t=t,eyes='closed'),fh=(50,-163),bh=(6,-170))
    person(c,'X1',mv(900,700),862,1,1,walk=W(t,5,2) if w>0 else None,expr='calm'); basket(c,mv(960,700),840,0.8,0.7)
    person(c,'X2',mv(780,740),862,1,1,walk=W(t,5,.5) if w>0 else None,expr='calm',lean=-10); person(c,'K3',mv(1100,800),880,1,1,walk=W(t,6.5) if w>0 else None,expr='smile')
    if w>0: smoke(c,960,730,t)
