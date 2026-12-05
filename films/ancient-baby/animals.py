from props import *

def horse(c,x,y,s=1.0,f=1,ph=0,foal=False,pose='stand',head=0.0,wob=0.0):
    """x,y at ground under body centre. head: 0 up .. 1 lowered"""
    col=hexc('#9b6a3e' if not foal else '#c08a55'); dk=mix(col,OUT,0.45)
    bl=110 if not foal else 66; lg=100 if not foal else 84; bh=lg+ (40 if not foal else 26)
    L=lambda a,b:(x+f*a*s,y+b*s)
    if pose=='lie':
        by=-34*s/s; legs=[((bl*0.7,-6),(bl*1.0+20,-10)),((bl*0.5,-4),(bl*0.9+10,6)),((-bl*0.5,-4),(-bl*1.0,2)),((-bl*0.7,-6),(-bl*0.9-10,-14))]
        k=math.sin(ph*5)*12
        c.blob(*L(0,-40),bl*s,36*s*(1.0 if not foal else 1.0),col,OUT,4,24)
        for i,(a,b) in enumerate(legs): c.poly([L(*a),L(b[0],b[1]+(k if i%2 else -k))],None,OUT,5.5,False); 
        c.poly([L(bl*0.8,-55),L(bl*1.15,-90),L(bl*1.35,-80),L(bl*1.0,-35)],col,OUT,4)
        c.blob(*L(bl*1.35,-78),26*s,18*s,col,OUT,4,14,ang=20*f)
        c.dot(*L(bl*1.4,-86),4*s); return
    if pose=='stand' and wob>0: 
        ph=ph; 
    sw=[math.sin(ph+i*math.pi*(1 if i%2 else 0)+ (i//2)*math.pi) for i in range(4)]
    # legs 4: front-near, front-far, back-near, back-far
    hipy=-lg*s/s
    for i,(lx,cl) in enumerate(((bl*0.62,1),(bl*0.42,0.55),(-bl*0.55,1),(-bl*0.75,0.55))):
        a=sw[i]*(1 if pose=='walk' else 0); w=wob*math.sin(ph*3+i*1.7)*10
        top=(lx,-lg-6); foot=(lx+a*30+w,-max(0,math.cos(ph+ (i%2)*math.pi))*(16 if pose=='walk' else 0))
        mid=((top[0]+foot[0])/2+8*(1 if i<2 else -1)*0+ (6 if i<2 else -6),(top[1]+foot[1])/2)
        c.poly([L(*top),L(*mid),L(*foot)],None,OUT,6.2*(0.7+0.3*s),False)
        c.poly([L(foot[0]-6,foot[1]),L(foot[0]+9,foot[1])],None,OUT,7,False)
    c.blob(*L(0,-lg-30),bl*s,38*s*(1.0 if not foal else 0.95),col,OUT,4.2,26)
    c.poly([L(-bl*1.0,-lg-40),L(-bl*1.35,-lg+10+10*math.sin(ph*2)),L(-bl*1.2,-lg-10)],None,dk,7*s,False)
    ang=lerp(-60,25,head)  # neck angle relative
    nb=(bl*0.82,-lg-48); nt=(bl*0.82+ (46 if not foal else 28)*math.cos(math.radians(ang))*1.2, -lg-48-(70 if not foal else 46)*math.sin(math.radians(-ang)+0.35)*(1-head*0.5)+head*40)
    c.poly([L(nb[0]-22,nb[1]+14),L(nt[0]-14,nt[1]),L(nt[0]+16,nt[1]+4),L(nb[0]+20,nb[1]+34)],col,OUT,4)
    c.blob(*L(nt[0]+(22 if head<0.5 else 14),nt[1]+(8 if head<0.5 else 22)),(30 if not foal else 20)*s,(17 if not foal else 12)*s,col,OUT,4,14,ang=(25+head*40)*f)
    c.dot(*L(nt[0]+(26 if head<0.5 else 20),nt[1]+(2 if head<0.5 else 14)),3.8*s)
    c.poly([L(nt[0]-8,nt[1]-2),L(nt[0]-14,nt[1]-26),L(nt[0]+6,nt[1]-6)],dk,OUT,3)
    c.poly([L(nt[0]-14,nt[1]+2),L(nb[0]-26,nb[1]+24)],None,dk,6,False)

def antelope(c,x,y,s=1.0,f=1,ph=0,mode='stand',head=0.0,leap=0.0):
    col=hexc('#c79a5b'); 
    L=lambda a,b:(x+f*a*s,y+b*s-leap*s)
    for i,lx in enumerate((58,38,-48,-66)):
        sw=math.sin(ph+(i%2)*math.pi)*(36 if mode=='run' else 0); up=0 if mode!='run' else -abs(math.sin(ph))*20
        c.poly([L(lx,-98),L(lx+sw*0.6,-50),L(lx+sw,up)],None,OUT,5,False)
    c.blob(*L(0,-120),82*s,34*s,col,OUT,4,22); c.blob(*L(0,-104),70*s,16*s,hexc('#efe0c0'),None,0,16)
    nt=(78,-168+head*60)
    c.poly([L(56,-136),L(nt[0]-8,nt[1]),L(nt[0]+14,nt[1]+6),L(72,-110)],col,OUT,4)
    c.blob(*L(nt[0]+16,nt[1]+10),22*s,12*s,col,OUT,4,12,ang=(20+head*40)*f); c.dot(*L(nt[0]+14,nt[1]+4),3.4*s)
    c.poly([L(nt[0]+2,nt[1]-2),L(nt[0]-6,nt[1]-40),L(nt[0]+10,nt[1]-34)],None,OUT,3.5,False)
    c.poly([L(-80,-132),L(-100,-112)],None,OUT,5,False)

def hyena(c,x,y,s=1.0,f=1,col='#1d2230'):
    L=lambda a,b:(x+f*a*s,y+b*s); k=hexc(col)
    c.poly([L(-90,-70),L(-60,-110),L(0,-100),L(60,-84),L(100,-96),L(128,-80),L(110,-62),L(90,-56),L(70,-4),L(52,-4),L(50,-50),L(-20,-48),L(-34,-4),L(-54,-4),L(-60,-52),L(-84,-30)],k,None,0,jit=True)
    c.poly([L(96,-96),L(112,-118),L(120,-90)],k,None,0)
    c.dot(*L(118,-84),3,hexc('#e8d36a'))

def bird(c,x,y,s=1.0,f=1,flap=0.0,tilt=0.0,beak=0.0):
    L=lambda a,b:(x+f*a*s,y+b*s); olive=hexc('#707560')
    c.poly([L(-18,0),L(-62,10+tilt*8),L(-58,-8+tilt*8)],olive,OUT,3)
    c.blob(*L(0,0),30*s,19*s,olive,OUT,3.5,16,ang=-10*f+tilt*10)
    c.blob(*L(6,6),20*s,11*s,hexc('#e9e3d1'),None,0,12)
    c.blob(*L(26,-12),13*s,12*s,mix(olive,hexc('#ffffff'),0.08),OUT,3.5,12)
    c.poly([L(36,-12),L(52,-10+beak*3),L(36,-6)],hexc('#d8b54a'),OUT,2.5)
    c.dot(*L(29,-14),2.8*s)
    a=math.sin(flap*2*math.pi)*52
    c.poly([L(-6,-4),L(-26,-4-38-a*0.4),L(10,-14-32-a*0.6),L(16,-4)],mix(olive,OUT,0.2),OUT,3)

def bees(c,x,y,t,n=7,r=70,calm=1.0):
    for i in range(n):
        a=t*(2.4*calm)+i*2.1; bx=x+math.cos(a)*r*(0.6+0.4*math.sin(i)); by=y+math.sin(a*1.3)*r*0.6
        c.blob(bx,by,8,6,hexc('#f2c230'),OUT,2,8); c.line((bx-2,by-5),(bx-2,by+5),2.5)
        c.blob(bx-1,by-9,6,3,hexc('#e8f1f4'),None,0,8)

def antlers_dummy(): pass
