from common import *
W=lambda t,sp=7.0,o=0: t*sp+o

# ---------------- Chapter 1 ----------------
@sc(1,'day',[('animal',1.8,1.2)])
def s1(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=5); c.cam(1000,640,1+0.18*p)
    horse(c,900,860,1.5,1,t*2,foal=True,pose='lie'); horse(c,1330,880,1.25,-1,t,pose='stand',head=0.7)
@sc(2,'day',[('animal',2.5,1.0)])
def s2(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=5); c.cam(1000,560,1.22+0.03*p)
    up=ease(seg(p,0.15,0.85)); 
    if p<0.35: horse(c,900,860,1.5,1,t*3,foal=True,pose='lie')
    else: horse(c,900,860,1.5,1,t*4,foal=True,pose='stand',wob=1-up*0.7)
    horse(c,1330,880,1.25,-1,t,pose='stand',head=0.75)
@sc(3,'day',[('hooves',0,4)])
def s3(c,t,d):
    p=t/d; x=lerp(500,1500,p); savanna(c,'day','mid',t,seed=5); c.cam(x+150,680,1.2)
    horse(c,x+260,880,1.25,1,W(t,7),pose='walk'); horse(c,x,870,1.5,1,W(t,7,2),foal=True,pose='walk',wob=0.25)
@sc(4,'day',[('hooves',0,1.4),('coo',2.0,1.0)])
def s4(c,t,d):
    p=t/d
    if p<0.32:
        savanna(c,'day','mid',t,seed=5); c.cam(960,780,2.5); horse(c,960,880,1.5,1,W(t,8),foal=True,pose='walk',wob=0.25)
    else:
        q=(p-0.32)/0.68; camp(c,'day','mid',t,smoke_on=True); c.cam(1000,800,lerp(1.5,2.3,ease(q)))
        person(c,'B',1300,860,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='calm',look=(-0.5,0.5),eyes=blink(t))
        baby(c,1040,838,1.0,1,rot=0,t=t)
@sc(5,'day',[('rustle',0.5,3)])
def s5(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(930,690,2.3)
    fl=-25-30*math.sin(clamp(p*2.5)*math.pi)*(1-p*0.3)
    person(c,'A',900,860,1.0,1,hold=hold(fl-20,t=t),fh=(50,-163),bh=(54,-208),expr='worry',look=(0.4,0.7),tilt=6)
@sc(6,'day',[('cry',0,4)])
def s6(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1180,740,1.6)
    c.ell(1130,850,120,22,0,hexc('#8a6a45'),OUT,3)
    person(c,'B',1340,860,1.0,-1,drop=65,lean=45,expr='calm',look=(-0.4,0.5),fh=(-10,-150),bh=(40,-95),ff=(60,0),bf=(10,0))
    baby(c,1120+2*math.sin(t*14),838,1.0,1,rot=0,cry=True,t=t,arms=1.0)
@sc(7,'day',[('rustle',0.3,3.5)])
def s7(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1010,740,lerp(1.5,1.95,ease(p)))
    e=ease(seg(p,0.35,0.8)); gx,gy=1040,842; ax,ay=900,860; hx,hy=ax+32,ay-185
    bx,by=lerp(gx,hx,e),lerp(gy,hy,e); rot=lerp(0,-25,e)
    ph=person(c,'A',ax,ay,1.0,1,drop=lerp(80,0,ease(seg(p,0.4,0.85))),lean=lerp(50,0,e),expr='calm',look=(0.4,0.6),
              fh=tolocal(ax,ay,1,1,bx+20,by+10),bh=tolocal(ax,ay,1,1,bx-30,by+14))
    baby(c,bx,by,0.9,1,rot=rot,t=t)
    person(c,'B',1240,860,1.0,-1,drop=90,ff=(40,0),bf=(60,0),fh=tolocal(1240,860,1,-1,bx+60,by-10) if p>0.6 else None,expr='calm')
@sc(8,'day',[('hooves',0,4)])
def s8(c,t,d):
    p=t/d
    def L(c):
        savanna(c,'day','mid',t,seed=5); c.cam(480+30*p,720,1.15); horse(c,430,880,1.25,1,W(t,6),pose='walk'); horse(c,230,870,1.5,1,W(t,6,2),foal=True,pose='walk',wob=0.2)
    def R(c):
        camp(c,'day','mid',t); c.cam(1450-30*p,700,1.2); person(c,'A',1450,860,1.0,-1,hold=hold(-25,t=t),fh=(50,-163),bh=(6,-170),expr='smile',look=(-0.4,0.4))
    split(c,L,R)
@sc(9,'day',[('wind',0,4)])
def s9(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=5); z=lerp(1.7,0.95,ease(p)); c.cam(lerp(1150,960,p),lerp(720,540,ease(p)),z)
    tree(c,1500,680,0.9); 
    camp_small(c,1300,640,t)
def camp_small(c,x,y,t,s=0.22):
    c.ell(x,y+6,60,14,0,hexc('#c9a464')); tree(c,x-110,y,s*1.5); fire(c,x,y,t,s,1.0); smoke(c,x,y-30,t,4,10,70,5)
    for i,w in enumerate(('A','X1','B')): person(c,w,x-40+i*40,y+8,s,1,shadow=False)
@sc(10,'dawn',[('steps',2.0,2.5),('wind',0,4.5)])
def s10(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(lerp(700,1250,ease(p)),700,1.08)
    person(c,'X1',860,870,1,1,drop=90,ff=(40,0),bf=(60,0),fh=(70,-70),expr='smile')
    person(c,'X3',1060,870,1,-1,drop=0,fh=tolocal(1060,870,1,-1,980,780),expr='calm')
    person(c,'X2',520,860,1,1,walk=W(t,5),expr='smile'); basket(c,590,880,0.8,0.4)
    person(c,'K1',700,870,0.9,1,walk=W(t,6),expr='big')
    person(c,'A',1450,860,1.0,1,hold=hold(-25,t=t),fh=(50,-163),bh=(6,-170),expr='worry' if p<0.6 else 'calm',look=(lerp(0.2,1,ease(seg(p,0.6,0.9))),0))

# ---------------- Chapter 2 ----------------
@sc(11,'day',[('fire',0,3.5)])
def s11(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1260+20*p,760,1.5)
    person(c,'B',1400,860,1.0,-1,drop=95,ff=(40,0),bf=(60,0),eyes=blink(t,3.0,0.5),expr='calm',bob=math.sin(t*2)*1.5,look=(-0.6,0.5))
    baby(c,1250,838,1.0,1,rot=0,eyes='closed',t=t)
@sc(12,'day',[('fire',0,4)])
def s12(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1260,760,lerp(1.35,1.7,ease(p)))
    person(c,'B',1430,860,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='calm',look=(-0.5,0.5))
    baby(c,1290,838,1.0,1,rot=0,eyes='closed',t=t)
    person(c,'A',1090,860,1.0,1,drop=70,lean=40,expr='worry',look=(lerp(-1,1,ease(seg(p,0.3,0.7))),0.7),tilt=4,fh=(60,-150),bh=(30,-80),ff=(40,0),bf=(70,0))
@sc(13,'day',[('coo',1,2)])
def s13(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1000,700,2.5)
    gx,gy=1010,830; ax=880
    baby(c,gx,gy,1.0,1,rot=0,t=t); 
    hx,hy=gx+55,gy-34; curl=ease(seg(p,0.35,0.7))
    person(c,'A',ax,860,1.0,1,drop=75,lean=50,expr='smile',look=(0.6,0.7),fh=tolocal(ax,860,1,1,hx-10+curl*6,hy+4),bh=(30,-80),ff=(40,0),bf=(70,0))
    c.dot(hx+3,hy,9,OUT); c.dot(hx+3,hy,6.5,FACE)
@sc(14,'day',[('cry',0,4.5),('rustle',0.5,4)])
def s14(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1100,720,1.45); sw=math.sin(t*3.2)
    person(c,'A',1000+sw*4,860,1.0,1,hold=hold(-25+sw*7,cry=p<0.7,t=t,arms=0.5),fh=(50,-163),bh=(6,-170),expr='worry',look=(0.4,0.6))
    person(c,'B',1290,860,1.0,-1,expr='worry',fh=tolocal(1290,860,1,-1,1060,690),lean=20,look=(-0.5,0.3))
@sc(15,'day',[('steps',3,1.5)])
def s15(c,t,d):
    p=t/d; camp(c,'day','mid',t); cx=lerp(1350,1050,ease(seg(p,0,0.3))); cx=lerp(cx,1650,ease(seg(p,0.6,0.95))); c.cam(cx,740,1.35)
    person(c,'B',1400,860,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='calm',hold=(30,-120,dict(rot=-10,t=t)),fh=(48,-98),bh=(10,-100))
    basket(c,1010,885,1.0,0); 
    rub=seg(p,0.2,0.6)
    person(c,'A',1150,860,1.0,1,expr='worry',fh=(24-6*math.sin(t*8)*(rub>0),-175) if rub>0 else None,look=(lerp(-1,1,seg(p,0.55,0.8)),0.5),lean=-6)
@sc(16,'day',[('rustle',1,2)])
def s16(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1450,740,1.5)
    g=ease(seg(p,0.15,0.5)); ax=1450
    gx,gy=1580-0*g,740
    flake(c,1380,872,1.0)
    hp=tolocal(ax,860,1,1,lerp(1500,ax+70,ease(seg(p,0.5,0.75))),lerp(780,860-150,ease(seg(p,0.5,0.75))))
    person(c,'A',ax,860,1.0,1,expr='worry' if p<0.6 else 'calm',look=(lerp(1,-1,ease(seg(p,0.55,0.8))),0.3),fh=tolocal(ax,860,1,1,lerp(1520,1530,0),lerp(850,770,ease(seg(p,0.15,0.5))) ) if p<0.5 else fh_hold(ax),lean=lerp(0,22,seg(p,0.1,0.4)) if p<0.5 else 0)
    # spear: leaning on rock until grabbed then in hand
    if p<0.5: spear(c,1540,880,1620,640)
    else: 
        e=ease(seg(p,0.5,0.8)); spear(c,lerp(1540,ax+80,e),lerp(880,860+10,e),lerp(1620,ax+120,e),lerp(640,860-300,e))
def fh_hold(ax): return (80,-170)
@sc(17,'day',[('fire',0,4.5),('coo',1,2)])
def s17(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1250,760,1.5)
    person(c,'B',1330,860,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='calm',hold=(30,-125,dict(rot=-10,t=t,eyes='closed')),fh=(48,-100),bh=(10,-102),look=(-0.4,0.5),bob=math.sin(t*1.6)*1.2)
    person(c,'A',1000,800,0.72,1,expr='calm',walk=None,fh=(60,-200),bh=(-30,-120)); spear(c,1055,820,1090,560,0.72)
@sc(18,'day',[('steps',0,2),('rustle',2.6,1.2)])
def s18(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1150,760,1.4)
    ex=lerp(640,1090,ease(seg(p,0,0.55)))
    walking=p<0.55
    ph=person(c,'E',ex,862,1.0,1,walk=W(t,6.5) if walking else None,expr='smile',fh=(60,-130) if not walking else None,look=(0.4,0.3))
    if p<0.7: gourd(c,ph['fh'][0]+6,ph['fh'][1]+30,0.7)
    else: gourd(c,1230,870,0.9)
    person(c,'B',1360,860,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',hold=(30,-125,dict(rot=-10,t=t,eyes='closed')),fh=(48,-100),bh=(10,-102),look=(-0.7,0.3))
@sc(19,'day',[('rustle',1.5,2),('fire',0,4)])
def s19(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(1180,750,1.42)
    e=ease(seg(p,0.25,0.6)); bx0,by0=1330-30*1+0,860-125; xx=1090
    bx,by=lerp(bx0,xx+32,e),lerp(by0,860-185,e)
    person(c,'X1',xx,860,1.0,1,expr='smile',look=(0.6,0.4),fh=tolocal(xx,860,1,1,bx+18,by+16),bh=tolocal(xx,860,1,1,bx-26,by+18))
    baby(c,bx,by,0.88,1,rot=lerp(-10,-25,e),eyes='closed',t=t)
    eat=seg(p,0.6,1)
    person(c,'B',1360,860,1.0,-1,drop=95,ff=(40,0),bf=(60,0),expr='smile',fh=((-5,-285) if (eat>0 and math.sin(t*4.5)>0) else (55,-130)),look=(-0.5,0.2))
@sc(20,'day',[('steps',3.2,1.3),('fire',0,4.5)])
def s20(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(lerp(850,1550,ease(p)),740,1.12)
    person(c,'X1',860,870,1.0,1,drop=95,ff=(40,0),bf=(60,0),expr='smile',hold=(28,-125,dict(rot=-12,t=t,eyes='closed')),fh=(46,-100),bh=(8,-102))
    chop=math.sin(t*7); person(c,'X2',1150,862,1.0,-1,drop=60,lean=30,expr='calm',fh=(40,-170+chop*22),bh=(40,-100)); c.ell(1070,880,40,14,0,hexc('#a9a39a'),OUT,3); meat(c,1110,868,0.5,2)
    person(c,'E',1350,862,1.0,-1,expr='calm',fh=(60,-300),look=(-1,-0.2))
    ax=lerp(1500,2150,ease(seg(p,0.4,1))); person(c,'A',ax,862,1.0,1,walk=W(t,6.5) if p>0.4 else None,expr='calm',look=(0.5,0))

# ---------------- Chapter 3 ----------------
@sc(21,'dawn',[('birds',0,3.5)])
def s21(c,t,d):
    p=t/d; a=SKY['dawn'];b=SKY['day']; sk=(mix(hexc(a[0]),hexc(b[0]),p*0.6),mix(hexc(a[1]),hexc(b[1]),p*0.5))
    camp(c,'day','mid',t,skyc=sk,fk=0.5); c.cam(960,640,1.06)
    for i,(w,x,f) in enumerate((('X1',700,1),('X3',1180,-1),('X5',840,1),('A',1500,-1))):
        up=ease(seg(p,0.15+i*0.15,0.45+i*0.15)); person(c,w,x,860,1,f,drop=lerp(100,0,up*0.0+0),eyes='closed' if up<0.4 else 'open',expr='calm' if up<0.5 else 'smile',ff=(40,0),bf=(60,0),fh=(40,-300+up*0) if (0.3<up<0.9 and math.sin(t*5)>-9) else None,lean=lerp(10,-5,up))
@sc(22,'dawn',[('fire',0,4),('wind',0,2)])
def s22(c,t,d):
    p=t/d; camp(c,'day','mid',t,skyc=(hexc('#9cc0d6'),hexc('#f4d890')),fk=lerp(0.25,1.1,ease(seg(p,0.3,0.9)))); c.cam(900,740,lerp(2.0,2.5,p))
    person(c,'X2',740,865,1.0,1,drop=105,lean=70,expr='o',ff=(40,0),bf=(60,0),fh=(100,-100),bh=(60,-90),look=(0.8,0.6))
    for i in range(3): c.poly([(815+i*8,730+i*12),(872+i*10,736+i*12)],None,hexc('#dfe8ea'),3,False)
@sc(23,'day',[('steps',0,3)])
def s23(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(900,740,1.08)
    g=seg(p,0.15,0.55)
    person(c,'X2',1180,862,1,1,expr='open' if g>0 else 'calm',fh=tolocal(1180,862,1,1,1500,640) if g>0 else None,look=(1,-0.2))
    person(c,'X3',760,862,1,-1,expr='calm',fh=tolocal(760,862,1,-1,200,700) if g>0.2 else None,look=(1,0))
    person(c,'A',980,862,1,1,expr='calm',look=(lerp(-0.8,0.8,ease(p)),0)); person(c,'X4',1380,862,1,-1,expr='smile',look=(lerp(1,-0.5,p),0))
@sc(24,'day',[('rustle',0,2),('strike',2.4,1.5)])
def s24(c,t,d):
    p=t/d; c.img[:]=hexc('#c9b28a'); c.shadow=hexc('#b49a70'); camp(c,'day','mid',t,fire_on=False); c.cam(lerp(900,1250,ease(p)),840,2.3)
    c.ell(1000,860,420,90,0,hexc('#8a6a45'),OUT,4)
    stick(c,820,870,1010,830); flake(c,1160,850,1.6); spear(c,1280,875,1500,825,1.2)
    hx=1160+(math.sin(t*6)*12 if p>0.65 else 0); hy=760+(1-abs(math.sin(t*5)))*20 if p>0.65 else 760
    hand_arm(c,hx-80,420,hx,hy+30) if p>0.4 else hand_arm(c,lerp(850,1000,p*2),420,lerp(900,1010,p*2),780)
@sc(25,'day',[('steps',0,4)])
def s25(c,t,d):
    p=t/d; camp(c,'day','mid',t); c.cam(lerp(780,1350,p),740,1.1)
    for i,(w,x0,y,s,mk) in enumerate((('X4',640,880,1.0,'d'),('X3',420,872,1.0,'b'),('K3',520,885,1.0,'k'),('A',700,770,0.82,'s'),('X1',560,765,0.82,'s'))):
        x=x0+p*1250*(0.9 if y<800 else 1.0)
        ph=person(c,w,x,y,s,1,walk=W(t,6.2,i),expr='smile' if mk!='s' else 'calm')
        if mk=='d': stick(c,ph['fh'][0]-12,ph['fh'][1]+40,ph['fh'][0]+40,ph['fh'][1]-110)
        if mk=='b': basket(c,ph['fh'][0]+8,ph['fh'][1]+50,0.6)
        if mk=='s': spear(c,ph['fh'][0]-10,ph['fh'][1]+40,ph['fh'][0]+28,ph['fh'][1]-170,0.82)
@sc(26,'day',[('dig',0.5,3.2)])
def s26(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=14); c.cam(900,820,1.55)
    c.rect(820,850,1120,990,hexc('#7a5a3a'),OUT,4)
    for i in range(6): c.dot(850+i*45,880+(i*13)%60,5,hexc('#5f4429'))
    c.blob(1010,925,16,70,hexc('#e8d6a4'),OUT,3,14,ang=70)
    for dx in (-30,0,30,60): c.poly([(960+dx,846),(960+dx+18,780-dx*0.2),(960+dx+36,850)],hexc('#5f9a45'),OUT,3)
    ph=person(c,'X4',760,850,1.0,1,drop=45,lean=50,expr='calm',look=(0.6,0.8),fh=tolocal(760,850,1,1,930+math.sin(t*5)*6,lerp(800,840,abs(math.sin(t*4)))) ,bh=(60,-130))
    stick(c,ph['fh'][0]+8,ph['fh'][1]-170 if False else ph['fh'][1]-70,1010+math.sin(t*5)*6,880+abs(math.sin(t*4))*30)
    for i in range(4):
        a=(t*2+i*0.3)%1; c.dot(1030+i*14+a*30,840-math.sin(a*3.1)*50,5,hexc('#7a5a3a'))
@sc(27,'day',[('rustle',2.7,1.2)])
def s27(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=14); c.cam(950,800,1.75)
    c.ell(820,880,60,18,0,hexc('#6e5236'),OUT,3)
    up=ease(seg(p,0,0.35)); put=ease(seg(p,0.6,0.95)); fill=put
    tx=lerp(lerp(820,900,up),1090,put); ty=lerp(lerp(880,640,up),770,put*0.9)
    ph=person(c,'X4',950,862,1.0,1,expr='smile',lean=lerp(30,0,up),fh=tolocal(950,862,1,1,tx-20,ty+25),bh=(-20,-110),look=(0.5,0.5))
    brush=seg(p,0.35,0.6)
    c.blob(tx+(math.sin(t*20)*3 if brush>0 and put<0.1 else 0),ty,14,62,hexc('#e8d6a4'),OUT,3,14,ang=70-40*up*(1-put))
    if 0<brush<1 and put<0.1:
        for i in range(5): c.dot(tx-30+i*16,ty+20+((t*60+i*9)%40),3,hexc('#8a6a45'))
    basket(c,1120,885,1.0,fill)
@sc(28,'day',[('rustle',0,4)])
def s28(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=15); c.cam(1050,730,1.55)
    shrub(c,1120,780,2.4,'#6f9a52',berry='#b43a35'); 
    ph=person(c,'X3',880,862,1.0,1,expr='smile',fh=tolocal(880,862,1,1,1040,640+math.sin(t*4)*20),lean=14)
    taste=0.35<p<0.65
    person(c,'K3',1340,880,1.0,-1,expr='smile',eyes='happy' if taste else 'open',fh=(10,-215) if taste else tolocal(1340,880,1,-1,1220,700+math.sin(t*5)*16),look=(-0.5,0.2))
    basket(c,1080,905,1.0,0.3+0.5*p,True)
@sc(29,'day',[('steps',0,2)])
def s29(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=16); c.cam(1000,lerp(780,640,ease(seg(p,0.6,1))),1.45)
    c.ell(1000,900,520,70,0,hexc('#b79565'))
    prints(c,560,920,1420,880,9)
    person(c,'A',850,870,1.0,1,drop=85,lean=40,expr='calm',ff=(40,0),bf=(60,0),fh=tolocal(850,870,1,1,1060,905),look=(0.8,0.7))
    person(c,'X1',1160,872,1.0,1,drop=85,lean=30,expr='calm',ff=(40,0),bf=(60,0),look=(lerp(0.4,1,p),0),fh=(60,-110) if p>0.4 else None)
@sc(30,'day',[('steps',0,1.8),('hooves',1.9,2),('rustle',0,4)])
def s30(c,t,d):
    p=t/d; savanna(c,'day','mid',t,seed=16); c.cam(1100,760,1.2)
    run_=seg(p,0.42,1)
    ax=1500+run_*run_*900; 
    if p<0.42: antelope(c,1500,880,1.1,-1,0,'stand',head=0.9 if p<0.25 else 0.0)
    else: antelope(c,ax,880,1.1,1,t*14,'run',leap=abs(math.sin(t*9))*30)
    mood=p>0.5
    person(c,'A',lerp(850,1050,seg(p,0,0.4)),872,1.0,1,drop=lerp(60,0,run_),lean=lerp(35,-10,run_),walk=W(t,3) if p<0.4 else None,expr='flat' if mood else 'calm',look=(1,0))
    person(c,'X1',lerp(700,900,seg(p,0,0.4)),872,1.0,1,drop=lerp(60,0,run_),lean=lerp(35,-10,run_),walk=W(t,3,1) if p<0.4 else None,expr='frown' if mood else 'calm',look=(1,0))
    fgrass(c,22,900,1050,'#5d8a45',1.5)
