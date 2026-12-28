# Ensena las figuras: hoja ampliada, tiras animadas y capturas del juego de verdad (en el emulador, con los estados puestos a mano).
# Uso: ver_figuras.py hoja [-o f.png] [-z 6]            todos los fotogramas, tras fundir parejas (build/imagenes.npz)
#      ver_figuras.py tiras                             build/fig/*.gif: carrera, salto y combate de cada uno, sobre claro y oscuro
#      ver_figuras.py juego PANTALLA [hora 0-2] [-d DIR] [-o f.png]   captura: Lucia, Jason y dos enemigos
import sys,os,re,json,subprocess,argparse,math
import numpy as np
from PIL import Image,ImageDraw
RAIZ=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def dibujos(d=RAIZ):
    z=np.load(os.path.join(d,'build/imagenes.npz')); return [(z[f'a{i}'],z[f'm{i}']) for i in range(len(z.files)//2)]
def hoja(F,sal,Z=6,cols=8,sel=None):
    sel=list(sel if sel is not None else range(len(F))); w,h=46,52; im=Image.new('RGB',(cols*w*Z,math.ceil(len(sel)/cols)*(h*Z+12)),(90,90,90)); t=ImageDraw.Draw(im)
    for k,i in enumerate(sel):
        a,m=[np.pad(q,((0,50-q.shape[0]),(0,44-q.shape[1]))) for q in F[i]]; c=np.full((50,44,3),90,np.uint8); c[m>0]=0; c[a>0]=255; x,y=(k%cols)*w*Z,(k//cols)*(h*Z+12)
        im.paste(Image.fromarray(c).resize((44*Z,50*Z),0),(x,y+12)); t.text((x+2,y),str(i),fill=(255,255,0))
    im.save(sal)
def pon(b,F,i,x,y,izq=False):       # como src/render.s: la fila de abajo del contorno en y, la columna 21 en x
    a,m=F[i]; ys,xs=np.where(m); y1=ys.max()
    for yy,xx in zip(ys,xs):
        px=x+(21-xx if izq else xx-21); py=y-y1+yy
        if 0<=py<b.shape[0] and 0<=px<b.shape[1]: b[py,px]=a[yy,xx]
class Juego:                        # el juego en build/ del directorio d, parado antes de dibujar un fotograma
    def __init__(s,d=RAIZ,emu=None):
        s.d=d; s.L={n:int(a,16) for a,n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)',open(d+'/build/main.lbl').read())}
        L=s.L; L.update({n+'2':L['p2blk']+L[n]-L['p1blk'] for n in ('dwn','inv','bfl')}); L['gon2']=L['g2blk']+L['gon']-L['gblk']
        s.p=subprocess.Popen([os.path.abspath(emu or RAIZ+'/build/tools/emu_t'),'build/golpe.po','block'],cwd=d,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        for x in ('run 700','btn 1 1','run 4','btn 1 0','run 100'): s.c(x)
        s.hasta('frestore')
    def c(s,x): s.p.stdin.write((x+'\n').encode())
    def hasta(s,a): s.c(f'until {s.L[a]:x} 400'); s.p.stdin.flush(); l=s.p.stdout.readline().decode(); assert l.strip()=='hit',(a,l)
    def bin(s,b,a,n): s.c(f'bin {b} {a:x} {n}'); s.p.stdin.flush(); return np.frombuffer(s.p.stdout.read(n),np.uint8)
    def poke(s,n,*v): s.c(f'pokes {s.L[n]:x} '+' '.join(f'{x&255:x}' for x in v))
    def calma(s):
        import mundo
        s.poke('nx',100,0,148,0,0); s.poke('ngr',1); s.poke('nfr',8); s.poke('hp',5); s.poke('blf',0,0,0,0); s.poke('grsp',255); s.poke('mop',mundo.O_IR); s.poke('msit',255); s.poke('mt',0); s.poke('mgl',63); s.poke('mavt',0); s.poke('chg',255); s.poke('mgua',0)
        for v in ('gon','gon2','gst','sig','busted','np','dwn','dwn2','inv','inv2','bfl','bfl2','mreg','chs'): s.poke(v,0)
    def escena(s,n,hora=0):
        s.calma(); s.poke('scn',n); s.poke('hora',hora); s.poke('entm',0); s.c(f"setpc {s.L['loadscene']:x}"); s.hasta('fmain'); s.calma(); s.hasta('frestore')
    def foto(s,p1=None,p2=None,g=(),balas=()):
        "p = (x,y,izquierda,fotograma,caido,brazo) con hero 0/2 delante; g = (x,y,izquierda,modo,fotograma,cuenta,clase)"
        for _ in range(3):          # las dos paginas, y que asiente
            h,x,y,f,n,dw,b=p1 or (0,-100,148,0,8,0,0); s.poke('nx',x,x>>8,y); s.poke('face',f); s.poke('hero',h); s.poke('nfr',n); s.poke('dwn',dw); s.poke('inv',0); s.poke('bfl',b)
            s.poke('np',int(p2 is not None))
            if p2: h,x,y,f,n,dw,b=p2; s.poke('p2blk',x,x>>8,y,0,f,h,1,n); s.poke('dwn2',dw); s.poke('inv2',0); s.poke('bfl2',b)
            for q,e in zip(('gblk','g2blk'),(*g,None,None)):
                if e: x,y,f,mo,fr,st,cl=e; s.poke(q,x,x>>8,y,f,1,mo,fr,st); s.c(f"poke {s.L[q]+s.L['gcl']-s.L['gblk']:x} {cl:x}")
                else: s.c(f"poke {s.L[q]+s.L['gon']-s.L['gblk']:x} 0")
            pg=int(s.bin(0,s.L['pg'],1)[0]); s.hasta('fdend')
            I=np.array([((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40 for y in range(192)])[:,None]+np.arange(40); z=s.bin(0,pg*256,8192)[I]; s.calma(); s.hasta('frestore')
        return ((z[:,:,None]>>np.arange(7))&1).reshape(192,280)
def fondo(w,h,claro):
    y,x=np.indices((h,w)); b=((x+y)%2).astype(int) if claro==1 else np.ones((h,w),int)*(1-((y%4==0)&(x%4==0))) if claro==2 else (((y%4==0)&(x%4==0))|((y%4==2)&(x%4==2))).astype(int); b[h-6:]=1; b[h-3]=0; return b
def guion():    # lo que hace cada uno, fotograma a fotograma (25 por segundo): dibujo, avance, altura
    salto=[]; y,v=0,-8
    while y<=0 and not (y==0 and v>-8): salto.append((y,)); y+=v; v+=1
    def heroe(corre,q,s): return [(q,0,0)]*20+[(corre(i),5,0) for i in range(1,17)]+[(s,5,k[0]) for k in salto[1:]]+[(corre(i),5,0) for i in range(3,18)]+[(q,0,0)]*20
    return dict(lucia=heroe(lambda i:i&7,8,9),jason=heroe(lambda i:12+((i&7)>>1),10,11),
        policia=[(16+((25+i)>>3)%4,1,0) for i in range(40)]+[(16+((64+4*i)>>3)%4,4,0) for i in range(16)]+[(22,0,0)]*14+[(23,-1,0)]*5+[(24,0,0)]*25)
def tiras(F,d,Z):
    for n,G in guion().items():
        for c in (0,1,2):
            L=[]; x=24; b0=fondo(250,64,c)
            for f,dx,y in G: x+=dx; b=b0.copy(); pon(b,F,f,x,59+y); L.append(Image.fromarray((b*255).astype(np.uint8)).resize((250*Z,64*Z),0))
            L[0].save(f'{d}/{n}{c}.gif',save_all=True,append_images=L[1:],duration=40,loop=0)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('que',choices=['hoja','tiras','juego']); ap.add_argument('arg',nargs='*'); ap.add_argument('-d',default=RAIZ); ap.add_argument('-o',default='build/fig/ver.png'); ap.add_argument('-z',type=int,default=6); A=ap.parse_args(); os.makedirs('build/fig',exist_ok=True)
    if A.que=='hoja': hoja(dibujos(A.d),A.o,A.z)
    if A.que=='tiras': tiras(dibujos(A.d),A.arg[0] if A.arg else 'build/fig',A.z)
    if A.que=='juego':
        j=Juego(A.d); j.escena(int(A.arg[0]),int(A.arg[1]) if len(A.arg)>1 else 0)
        Image.fromarray((j.foto((0,60,148,0,3,0,0),(2,115,148,0,0,0,0),[(185,148,1,0,2,0,1),(240,148,1,2,0,5,0)])*255).astype(np.uint8)).resize((280*A.z,192*A.z),0).save(A.o)
