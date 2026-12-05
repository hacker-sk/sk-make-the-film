import numpy as np, scipy.signal as sg, wave, math
import scenes_a,scenes_b,scenes_c
from common import SC,dur
SR=44100; rng=np.random.RandomState(7)
starts=[0.0]
for n in range(1,101): starts.append(starts[-1]+dur(n))
T=starts[-1]; N=int(T*SR)+SR
def lp(x,f,o=2): return sg.lfilter(*sg.butter(o,f/(SR/2),'low'),x)
def hp(x,f,o=2): return sg.lfilter(*sg.butter(o,f/(SR/2),'high'),x)
def bp(x,a,b,o=2): return sg.lfilter(*sg.butter(o,[a/(SR/2),b/(SR/2)],'band'),x)
def noise(d): return rng.randn(int(d*SR))
def tt(d): return np.arange(int(d*SR))/SR
def env(n,a=0.005,r=0.1,sr=SR):
    e=np.ones(n); na=int(a*sr); nr=int(r*sr)
    if na>0: e[:na]=np.linspace(0,1,na)
    if nr>0: e[-nr:]*=np.linspace(1,0,nr)
    return e
def burst(d,f0,f1,amp=1.0,kind='noise',a=0.002,decay=8):
    t=tt(d); 
    if kind=='noise': x=bp(noise(d),f0,f1)
    else: x=np.sin(2*np.pi*np.cumsum(np.linspace(f0,f1,len(t)))/SR)
    return x*np.exp(-t*decay)*amp
def put(buf,x,at,g=1.0):
    i=int(at*SR); 
    if i<0 or i>=len(buf): return
    j=min(len(buf),i+len(x)); buf[i:j]+=x[:j-i]*g
def rep(buf,fn,start,d,period,jit=0.0,g=1.0):
    k=0
    while True:
        at=start+k*period+rng.uniform(-jit,jit)
        if at>=start+d: break
        put(buf,fn(),max(at,start),g); k+=1
def chirp(n=1):
    d=0.12; t=tt(d); f=rng.uniform(2800,4600); x=np.sin(2*np.pi*np.cumsum(f*(1+0.25*np.sin(2*np.pi*rng.uniform(18,30)*t)))/SR)
    return x*np.hanning(len(t))*0.25
def sfx_buf(name,d,p=None):
    b=np.zeros(int(d*SR)+SR)
    if name=='steps': rep(b,lambda:burst(0.12,80,500,0.7,decay=30),0,d,0.46,0.02,0.6)
    elif name=='wind': x=lp(noise(d),500)*(0.5+0.5*np.sin(tt(d)*1.3+rng.rand()*6)**2); b[:len(x)]+=x*0.8
    elif name=='birds':
        for _ in range(int(d*2.5)): 
            at=rng.uniform(0,d); 
            for k in range(rng.randint(2,5)): put(b,chirp(),at+k*0.14)
    elif name=='dig': rep(b,lambda:burst(0.2,60,900,0.8,decay=22)+burst(0.2,1500,4000,0.15,decay=14),0,d,0.5,0.04)
    elif name=='wings': rep(b,lambda:bp(noise(0.08),400,1800)*np.hanning(int(0.08*SR))*0.5,0,d,0.07,0.01)
    elif name=='bees':
        t=tt(d); f=210*(1+0.03*np.sin(2*np.pi*6*t)); x=sg.sawtooth(2*np.pi*np.cumsum(f)/SR)*0.12; x=bp(x,150,1400)*(0.7+0.3*np.sin(2*np.pi*3*t)); b[:len(x)]+=x*1.5
    elif name=='fire':
        x=lp(noise(d),350)*0.25; b[:len(x)]+=x
        for _ in range(int(d*18)): put(b,burst(0.02,1500,6000,rng.uniform(0.2,0.9),decay=100),rng.uniform(0,d),0.5)
    elif name=='rain': x=hp(noise(d),600)*0.18+lp(noise(d),300)*0.1; b[:len(x)]+=x
    elif name=='animal': t=tt(0.7); f=np.linspace(260,190,len(t)); put(b,np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(len(t))*0.3,0)
    elif name=='hooves': rep(b,lambda:burst(0.1,150,900,0.6,decay=40),0,d,0.38,0.02,0.5)
    elif name=='clap': 
        per=p or 0.5; rep(b,lambda:burst(0.08,900,5000,0.8,decay=45),0,d,per,0,0.8)
    elif name=='log':
        per=p or 0.5
        def lg(): t=tt(0.3); f=150*np.exp(-t*6)+90; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*14)*0.9
        rep(b,lg,0,d,per,0,0.9)
    elif name=='insects':
        t=tt(d); x=np.sin(2*np.pi*4800*t)*(np.sin(2*np.pi*28*t)>0.2)*(0.5+0.5*np.sin(2*np.pi*0.3*t)); b[:len(x)]+=x*0.06
        x=np.sin(2*np.pi*3900*t)*(np.sin(2*np.pi*23*t+1)>0.3); b[:len(x)]+=x*0.05
    elif name=='thud': rep(b,lambda:burst(0.18,50,300,1.0,decay=18),0,d,p or 1.0,0,0.8)
    elif name=='whistle':
        for k in range(int(d/0.9)+1): t=tt(0.5); f=1500+700*np.sin(np.pi*t/0.5)**1; put(b,np.sin(2*np.pi*np.cumsum(f)/SR)*np.hanning(len(t))*0.18,k*0.9)
    elif name=='spear': x=bp(noise(0.6),700,3500)*np.hanning(int(0.6*SR))*np.linspace(0.2,1,int(0.6*SR))*0.5; put(b,x,0)
    elif name=='splash': rep(b,lambda:bp(noise(0.25),500,4000)*np.exp(-tt(0.25)*9)*0.4,0,d,0.8,0.2)
    elif name=='rustle': rep(b,lambda:bp(noise(0.15),2000,7000)*np.hanning(int(0.15*SR))*0.3,0,d,0.12,0.06)
    elif name=='coo':
        for k in range(int(d/0.9)+1):
            t=tt(0.45); f=520+80*np.sin(2*np.pi*5*t)+120*np.sin(np.pi*t/0.45); x=np.sin(2*np.pi*np.cumsum(f)/SR)+0.4*np.sin(4*np.pi*np.cumsum(f)/SR); put(b,x*np.hanning(len(t))*0.12,k*0.9)
    elif name=='cry':
        for k in range(int(d/0.8)+1):
            t=tt(0.55); f=420+260*np.sin(np.pi*t/0.55)**0.7+25*np.sin(2*np.pi*7*t); ph=np.cumsum(f)/SR; x=sum(np.sin(2*np.pi*ph*h)/h for h in (1,2,3,4)); put(b,bp(x,350,3200)*np.hanning(len(t))*0.2,k*0.8)
    elif name=='cut': rep(b,lambda:bp(noise(0.2),1500,5000)*np.hanning(int(0.2*SR))*0.3,0,d,0.5,0.05)
    elif name=='strike': rep(b,lambda:burst(0.35,1800,2600,0.5,'sine',decay=14),0,d,0.66,0.0,0.7)
    elif name=='drip': rep(b,lambda:burst(0.15,900,1400,0.4,'sine',decay=28),0,d,0.55,0.1)
    elif name=='laugh':
        for k in range(int(d/0.9)+1):
            for j in range(5): t=tt(0.11); f=np.linspace(430,330,len(t))*rng.uniform(0.9,1.3)*(1.2 if k%2 else 1); x=bp(sum(np.sin(2*np.pi*np.cumsum(f)/SR*h) for h in (1,2,3)),500,2500); put(b,x*np.hanning(len(t))*0.15,k*0.9+j*0.16)
    elif name=='chew': rep(b,lambda:bp(noise(0.08),300,1500)*np.hanning(int(0.08*SR))*0.35,0,d,0.28,0.03)
    elif name=='thunder': x=lp(noise(d),120,3)*np.hanning(int(d*SR))*3.0; b[:len(x)]+=x
    elif name=='breath': t=tt(d); x=lp(noise(d),600)*(0.5+0.5*np.sin(2*np.pi*0.28*t))*0.2; b[:len(x)]+=x
    return b[:int(d*SR)]
AMB={'day':[('wind',0.5),('birds',0.5)],'dawn':[('wind',0.4),('birds',1.0)],'night':[('insects',1.0),('wind',0.3)],'rain':[('rain',1.0)],
     'dry':[('wind',0.8)],'wet':[('wind',0.4),('birds',0.8)],'dusk':[('wind',0.4),('insects',0.4)],'indoor':[('breath',0.5)]}
amb=np.zeros(N); sfx=np.zeros(N)
for n in range(1,101):
    s=SC[n]; d=dur(n); t0=starts[n-1]
    for name,g in AMB.get(s['amb'],[]):
        x=sfx_buf(name,d+0.6)*g; e=np.ones(len(x)); k=int(0.3*SR); e[:k]=np.linspace(0,1,k); e[-k:]=np.linspace(1,0,k); put(amb,x*e,t0-0.0)
    for item in s['sfx']:
        name,a,dd=item[0],item[1],item[2]; per=item[3] if len(item)>3 else None
        if a>=d: continue
        dd=min(dd,d-a); x=sfx_buf(name,dd,per); put(sfx,x*env(len(x),0.02,0.15),t0+a)
# music
mus=np.zeros(N); bpm=84; beat=60/bpm
NOTE=lambda m:440*2**((m-69)/12)
chords=[(57,60,64),(53,57,60),(48,52,55),(55,59,62)]
pent=[57,60,62,64,67,69,72,74]
def pad(m,d,g):
    t=tt(d); x=sum(np.sin(2*np.pi*NOTE(m)*t*(1+0.002*i))+0.3*np.sin(4*np.pi*NOTE(m)*t) for i in range(2))
    return x*np.minimum(1,np.minimum(t/1.2,(d-t)/1.5))*g
def pluck(m,g):
    t=tt(1.4); f=NOTE(m); return sum(np.sin(2*np.pi*f*h*t)/h**1.3*np.exp(-t*(3+h)) for h in (1,2,3,4))*g
def drum(g,low=True):
    t=tt(0.4); f=95*np.exp(-t*8)+55; return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)*g
bar=4*beat; nb=int(T/bar)+1
dens=lambda tm:(0.0 if tm<2 else 0.5+0.5*math.sin(tm/410*math.pi*3)**2)
for b_ in range(nb):
    tm=b_*bar
    if tm>=T: break
    ch=chords[b_%4]; 
    if tm>T-14: ch=(48,52,55)
    for m in ch: put(mus,pad(m-12 if m>55 else m,bar+0.5,0.045),tm)
    ch_=int(tm/41)+1
    for k in range(4):
        if dens(tm)>0.3 and ch_ not in(1,) and rng.rand()<0.5+0.4*dens(tm): put(mus,drum(0.5 if k==0 else 0.28),tm+k*beat)
        if ch_>=3 and rng.rand()<0.35: put(mus,burst(0.05,6000,9000,0.25,decay=60),tm+k*beat+beat/2)
    if tm<T-12:
        for k in range(8):
            if rng.rand()<(0.25 if ch_<3 else 0.5): put(mus,pluck(int(rng.choice(pent)),0.07),tm+k*beat/2)
    if ch_ in (5,10) and b_%2==0: put(mus,pad(ch[0]+12,bar*2,0.03),tm)
# mix
def norm(x,peak): m=np.max(np.abs(x))+1e-9; return x/m*peak
mus=lp(mus,5000); 
mixd=norm(mus,0.22)+norm(amb,0.14)+norm(sfx,0.38)
fade=np.ones(N); k=int(2.0*SR); fade[int(T*SR)-k:int(T*SR)]=np.linspace(1,0,k); fade[int(T*SR):]=0; mixd*=fade
mixd=np.tanh(mixd*1.3)/np.tanh(1.3); mixd=norm(mixd,0.8)
def wr(name,x):
    y=(np.clip(x[:int(T*SR)],-1,1)*32767).astype(np.int16); st=np.stack([y,y],1)
    w=wave.open(name,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
wr('audio_mix.wav',mixd); wr('stem_music.wav',norm(mus,0.8)*fade); wr('stem_ambience.wav',norm(amb,0.8)*fade); wr('stem_sfx.wav',norm(sfx,0.8)*fade)
print('T',T)
