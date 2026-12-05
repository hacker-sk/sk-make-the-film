import sys,subprocess,os,time,cv2,numpy as np
import scenes_a,scenes_b,scenes_c
from common import SC,dur,Ctx,run
FPS=24
def frame(n,t,W,H,fidx=0):
    c=Ctx(W,H,boil=fidx//3); run(c,lambda cc:SC[n]['fn'](cc,t,dur(n))); return c.img
def render_scene(n,W,H,outdir,crf=20):
    d=dur(n); nf=int(round(d*FPS)); out=f'{outdir}/s{n:03d}.mp4'
    if os.path.exists(out): return
    tmp=f'{outdir}/s{n:03d}.tmp.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf',str(crf),'-pix_fmt','yuv420p','-r',str(FPS),'-g','24',tmp],stdin=subprocess.PIPE)
    for i in range(nf):
        p.stdin.write(frame(n,i/FPS,W,H,i).tobytes())
    p.stdin.close(); 
    if p.wait()==0: os.rename(tmp,out)
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='sheet':
        a,b=int(sys.argv[2]),int(sys.argv[3]); fr=float(sys.argv[4]) if len(sys.argv)>4 else 0.5
        tiles=[]
        for n in range(a,b+1):
            try: im=frame(n,dur(n)*fr,640,360)
            except Exception as e:
                import traceback; print('ERR',n,repr(e)); traceback.print_exc(limit=3); im=np.zeros((360,640,3),np.uint8)
            im=cv2.resize(im,(384,216),interpolation=cv2.INTER_AREA); cv2.putText(im,str(n),(6,24),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,255),2); tiles.append(im)
        while len(tiles)%5: tiles.append(np.zeros((216,384,3),np.uint8))
        rows=[np.hstack(tiles[i:i+5]) for i in range(0,len(tiles),5)]
        cv2.imwrite(sys.argv[5] if len(sys.argv)>5 else 'sheet.png',np.vstack(rows))
    elif mode=='scenes':
        W,H=int(sys.argv[2]),int(sys.argv[3]); outdir=sys.argv[4]; os.makedirs(outdir,exist_ok=True); a,b=int(sys.argv[5]),int(sys.argv[6])
        t0=time.time()
        for n in range(a,b+1):
            render_scene(n,W,H,outdir); print(n,round(time.time()-t0,1),flush=True)
            if time.time()-t0>float(sys.argv[7] if len(sys.argv)>7 else 240): break
