# Prueba diferencial del dibujo a pie (src/render.s). Pone estados al azar justo antes de frestore y compara la pagina
# oculta entera, byte a byte, con un compositor independiente hecho solo con los dibujos (build/imagenes.npz y cajas.npy) sobre el fondo que dejo
# el compositor de pantallas (el de la auxiliar $2000, leido antes de pintar las cajas). Pasa por las 33 pantallas. Tambien comprueba
# que no se escribe fuera de sitio y mide ciclos. Uso: test_render.py [-n fotogramas] [--seed s] [--modo m] [--np 0|1] [-v]
import subprocess,re,sys,random,argparse,os
import numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); sys.path.insert(0,'tools')
import sprites,json,mundo; OIR=mundo.O_IR
MODOS={'juego':(1,0),'azar':(1,1),'anda':(1,0),'mezcla':(.5,.3),'quieto':(.12,.3),'borde':(.7,.6)}   # prob. de cambiar, de saltar lejos
ap=argparse.ArgumentParser(); ap.add_argument('-n',type=int,default=4000); ap.add_argument('--seed',type=int,default=1)
ap.add_argument('--modo',default='todos',choices=['todos']+list(MODOS)); ap.add_argument('--np',type=int,default=-1); ap.add_argument('-v',action='store_true'); ap.add_argument('-r',type=int,default=60,help='fotogramas por pantalla')
A=ap.parse_args(); R=random.Random(A.seed); TR=A.r
# --- emulador de tools/emu.c con ordenes de prueba: pokes, setpc, bin, mapa de escrituras y perfil en ciclos ---
# (en el mapa de escrituras, el banco 1 de la tarjeta de lenguaje principal sale como banco 1, $Dxxx)
def emulador():
    s=open('tools/emu.c').read()
    for a,b in (("static void wr(u16 a,u8 v){","static u8 wm[2][0x10000]; static u16 wpc[2][0x10000];\nstatic void wr(u16 a,u8 v){ {int bk=(a>=0x200&&a<0xC000)?ramwrt:a>=0xD000&&a<0xE000&&!lcbank2?1:altzp; wm[bk][a]=1; wpc[bk][a]=PC;}"),
        ("static void step(void){","static u64 hc[0x10000]; static void step0(void);\nstatic void step(void){ u16 p0=PC; u64 c0=cyc; step0(); if(prof)hc[p0]+=cyc-c0; }\nstatic void step0(void){"),
        ("char l[512];","char l[8192];"),
        ('    else if(!strncmp(l,"regs",4))','''    else if(!strncmp(l,"pokes ",6)){ char*q=l+6; int a0=strtol(q,&q,16); while(1){ char*e; int v0=strtol(q,&e,16); if(e==q)break; q=e; ram[0][a0++]=v0; } }
    else if(sscanf(l,"setpc %x",&n)==1){ PC=n; S=0xFF; }
    else if(sscanf(l,"bin %d %x %d",&k,&n,&m)==3) fwrite(ram[k]+n,1,m,stdout);
    else if(!strncmp(l,"wclr",4)) memset(wm,0,sizeof wm);
    else if(!strncmp(l,"wmap",4)){ fwrite(wm,1,sizeof wm,stdout); fwrite(wpc,1,sizeof wpc,stdout); }
    else if(!strncmp(l,"mide",4)) prof=l[5]=='1';
    else if(!strncmp(l,"ciclos",6)) fwrite(hc,8,0x10000,stdout);
    else if(!strncmp(l,"regs",4))''')):
        assert s.count(a)==1,('tools/emu.c ha cambiado',a); s=s.replace(a,b)
    f='build/tools/emu_t.c'
    if not os.path.exists('build/tools/emu_t') or not os.path.exists(f) or open(f).read()!=s:
        open(f,'w').write(s); subprocess.check_call(['clang','-O2','-w','-o','build/tools/emu_t',f])
emulador()
L={n:int(a,16) for a,n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)',open('build/main.lbl').read())}; L.update({n+'2':L['p2blk']+L[n]-L['p1blk'] for n in ('dwn','inv','bfl')}); L['g2on']=L['g2blk']+L['gon']-L['gblk']
FI={v['n']:v['ficha'] for v in json.load(open('build/escenas.json')).values()}
FIN=L['fdib']+6        # fdib: jsr frestore / jsr fdraw
p=subprocess.Popen(['build/tools/emu_t','build/golpe.po','block'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def c(s): p.stdin.write((s+'\n').encode())
def linea(): p.stdin.flush(); l=p.stdout.readline().decode(); assert l and 'BRK' not in l,l; return l
def regs(): c('regs'); return linea()
def hasta(a,f=400): c(f'until {a:x} {f}'); l=linea(); assert l.strip()=='hit',(hex(a),l,regs())
def cyc(): return int(re.search(r'cyc=(\d+)',regs()).group(1))
def binr(b,a,n,t=np.uint8): c(f'bin {b} {a:x} {n}'); p.stdin.flush(); return np.frombuffer(p.stdout.read(n),t)
def poke(n,*v): c(f'pokes {L[n]:x} '+' '.join(f'{x&255:x}' for x in v))
# --- referencia ---
SP=[]
Z=np.load('build/imagenes.npz')      # los dibujos, tras fundir las parejas mascara/borde casi iguales (tools/sprites.py)
for i in range(len(sprites.FR)):
    a,m=Z[f'a{i}'],Z[f'm{i}']; ys,xs=np.where(m); SP.append((ys,xs,a[ys,xs],ys.max()))
Z=np.load('build/cabezas.npz')       # el policia con las otras dos cabezas
VAR={}
for k in Z.files:
    if k[0]=='a': i,q=map(int,k[1:].split('_')); a,m=Z[k],Z['m'+k[1:]]; ys,xs=np.where(m); VAR[i,q]=(ys,xs,a[ys,xs],ys.max())
CAJ=np.load('build/cajas.npy')
ALTO=[16,16,16,16,12,16,16]
def caja(o,col,suelo,b):  # pinta en el fondo o una caja de 3 bytes de ancho
    b=np.array(b).reshape(-1,3); h=len(b); o[suelo-h+1:suelo+1,col*7:col*7+21]=((b[:,:,None]>>np.arange(7))&1).reshape(h,21)
IDX=np.array([((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40 for y in range(160)])[:,None]+np.arange(40)
def fondo(): return ((binr(1,0x2000,6400).reshape(160,40)[:,:,None]>>np.arange(7))&1).reshape(160,280).copy()
IMXO=[int(x,16) for x in re.findall(r'\$(\w+)',re.search(r'imxo:(.*?)imal:',open('build/spr_assets.inc').read(),re.S).group(1))]
def ref(scn,ents):      # de atras adelante; la fila de abajo del contorno cae en y, la columna 21 en x
    o=BG.copy(); est=binr(0,L['cest'],4); cc,cf,ct=(binr(0,L[n],4) for n in ('ccol','cfil','ctip'))
    for k in (3,0,1,2):
        if est[k]&128:
            if k<3: q=FI[scn][40+2*k:42+2*k]; assert abs(int(cc[k])*7+10-2*q[0])<=4 and cf[k]==q[1],('caja fuera de su sitio',scn,k,q,cc[k],cf[k])
            caja(o,int(cc[k]),int(cf[k]),CAJ[ct[k]][:3*ALTO[ct[k]]])
    for img,x,y,d in ents:
        v=img if isinstance(img,tuple) else None; img=v[0] if v else img
        if x+IMXO[2*img+d]<0: continue        # asi de a la izquierda ya no se dibuja (src/render.s, nove)
        ys,xs,v,y1=VAR[v] if v else SP[img]; sx=x+(21-xs if d else xs-21); sy=y-y1+ys; k=(sx>=0)&(sx<280)&(sy>=0)&(sy<160); o[sy[k],sx[k]]=v[k]
    return (o.reshape(160,40,7)<<np.arange(7)).sum(2)
sprites_CAB=range(int(re.search(r'NCAB=(\d+)',open('build/spr_assets.inc').read()).group(1))); CABD=[]
class St: pass
def ents(s,cnt):
    def pl(q):
        if q.dwn: return [] if cnt&8 and 23<=q.dwn<38 else [(24,q.x,q.y,q.f)]
        if q.inv&2: return []
        return [(q.nfr+q.hero if q.nfr>=8 else 12+(q.nfr>>1) if q.hero else q.nfr,q.x,q.y,q.f)]
    G=[]; B=[]
    for g in s.g:             # detras, el segundo enemigo (g2blk); delante, el que se mueve en gblk
        n=23 if g.mode==3 or g.mode==4 and g.st>=40 else (None if g.st<16 and g.st&2 else 24) if g.mode==4 else 22 if g.st else 16+(((~g.x if g.dir else g.x)>>3)&3)
        if g.cl==1 and n==22: n=18                       # el maton no tiene pistola
        if n and n<23 and (0,1,1,0,2)[g.cl]: n=(n,(0,1,1,0,2)[g.cl])      # mismo cuerpo, otra cabeza
        if g.on and n: G.append((n,g.x,g.y,g.dir))
    for i in range(4):
        q=(s.p1,s.p2,None,None)[i]
        if q and q.bfl and (i==0 or s.np): B.append((26 if q.bfl>=8 else 25,q.x,max(0,q.y-22),q.f))
        elif s.b[i].life: B.append((s.b[i].img,s.b[i].x,s.b[i].y,s.b[i].d))
    return G+(pl(s.p2) if s.np else [])+pl(s.p1)+B
# --- estados ---
def jugador(q,lejos):
    if lejos: q.x=R.choice([R.randint(10,269),R.randint(10,30),R.randint(240,269)]); q.y=R.choice([148,148,120,92,64,R.randint(28,156)]); q.hero=R.choice([0,2])
    else: q.x=min(269,max(10,q.x+R.choice([-5,5,-5,5,0]))); q.y=min(156,max(28,q.y+R.choice([0,0,0,-8,-5,3,9])))
    q.f=R.randint(0,1); q.nfr=R.choice([R.randint(0,7),R.randint(0,7),8,9]); q.dwn=0 if R.random()<.8 else R.randint(1,125); q.inv=0 if R.random()<.7 else R.randint(0,16); q.bfl=R.choice([0,0,0,1,2,3,9,10,11])
def guardia(g,lejos):       # de -16 a 292: puede estar entero fuera de la pantalla, y tambien caer alli
    g.mode=R.choice([0,1,1,2,3,4,5]); g.st=0 if g.mode in (0,5) else R.randint(1,8) if g.mode==3 else R.randint(1,45) if g.mode==4 else R.randint(0,14)
    if lejos: g.cl=R.choice((0,0,1,1,2,3,4)); g.x=R.choice([R.randint(0,275),R.randint(-16,10),R.randint(255,292)]); g.y=R.choice([148,148,120,92,64,R.randint(40,148)])
    else: g.x=min(292,max(-16,g.x+R.choice([-4,-1,1,4])))
    g.on=int(R.random()<.9); g.fr=R.randint(0,255); g.dir=R.randint(0,1)
IMGA=(27,27,28,None,20,20,20,28)
def bengala(s,lejos):
    for i,b in enumerate(s.b):
        b.life=R.choice([0,R.randint(1,18)]) if i!=1 or s.np else 0; b.arma=R.choice((0,1,2,5)) if i<2 else R.choice((4,6,7)); b.img=IMGA[b.arma]
        if lejos: b.x=R.choice([R.randint(0,271),R.randint(0,12),R.randint(255,271)]); b.y=R.randint(4,124); b.d=R.randint(0,1)
        else:
            b.x+=-28 if b.d else 28
            if not 0<=b.x<=271: b.x=R.randint(0,271); b.d^=1
def juego(s,k):         # los dos corren, saltan y disparan sin parar, el guardia patrulla y persigue, balas en vuelo
    if k==0:
        for q in (s.p1,s.p2): q.y=148; q.nfr=R.randint(0,7); q.vy=q.aire=0
        for g in s.g: g.x=R.randint(40,240)
        for b in s.b: b.life=0
    for q in (s.p1,s.p2):
        q.dwn=0; q.inv=max(0,q.inv-1) if R.random()>.01 else 16; q.bfl=max(0,q.bfl-1); q.f^=R.random()<.03; q.x+=-5 if q.f else 5
        if q.x<10: q.x=10; q.f=0
        if q.x>269: q.x=269; q.f=1
        if not q.aire and R.random()<.04: q.aire=1; q.vy=-8
        if q.aire:
            q.y+=q.vy; q.vy+=1; q.nfr=9
            if q.y>=148: q.y=148; q.aire=0; q.nfr=0
        else: q.nfr=(q.nfr+1)&7
    for n,g in enumerate(s.g): g.on=1; g.y=(148,120)[n]; g.fr=k; g.mode=(k//60+n)&1; g.dir=(k//(37+9*n))&1; g.x=min(250,max(20,g.x+(4 if g.mode else 1)*(-1 if g.dir else 1)))
    for i,(b,v) in enumerate(zip(s.b,(28,28,9,12))):
        if b.life: b.life-=1; b.x+=-v if b.d else v
        if b.life and not 0<=b.x<=271: b.life=0
        if not b.life and R.random()<.2 and (i!=1 or s.np):
            q=(s.p1,s.p2,None,None)[i]; b.life=30 if i>=2 else 6; b.arma=4 if i>=2 else 0; b.img=IMGA[b.arma]
            if q: b.x=q.x; b.y=max(0,q.y-22); b.d=q.f; q.bfl=3
            else: g=s.g[i-2]; b.x=g.x; b.y=g.y-26; b.d=g.dir; g.st=4
    for g in s.g: g.st=max(0,g.st-1)
def poner(s):
    poke('nx',s.p1.x,s.p1.x>>8,s.p1.y); poke('face',s.p1.f); poke('hero',s.p1.hero); poke('nfr',s.p1.nfr); poke('dwn',s.p1.dwn); poke('inv',s.p1.inv); poke('bfl',s.p1.bfl)
    poke('np',s.np); poke('p2blk',s.p2.x,s.p2.x>>8,s.p2.y,0,s.p2.f,s.p2.hero,1,s.p2.nfr); poke('dwn2',s.p2.dwn); poke('inv2',s.p2.inv); poke('bfl2',s.p2.bfl if s.np else 0)
    for n,g in zip(('g2blk','gblk'),s.g): poke(n,g.x,g.x>>8,g.y,g.dir,g.on,g.mode,g.fr,g.st); c(f"poke {L[n]+L['gcl']-L['gblk']:x} {g.cl:x}")
    b=s.b; poke('bxl',*(q.x for q in b)); poke('bxh',*(q.x>>8 for q in b)); poke('byy',*(q.y for q in b)); poke('bdr',*(q.d for q in b)); poke('blf',*(q.life for q in b)); poke('bwp',*(q.arma for q in b))
def inocuo():           # para que la logica del juego no haga nada entre fotogramas: a pie, con un paso que no se cumple aqui y nadie mas
    poke('nx',100,0,148,0,0); poke('ngr',1); poke('nfr',8); poke('hp',5); poke('blf',0,0,0,0); poke('grsp',255); poke('grsp2',255) if 'grsp2' in L else None
    poke('mop',OIR); poke('msit',255); poke('mt',0); poke('mgl',63); poke('mavt',0); poke('chg',255); poke('mgua',0)
    for v in ('gon','g2on','gst','sig','busted','np','dwn','dwn2','inv','inv2','bfl','bfl2','mreg','chs'): poke(v,0)
    if R.random()<.1:      # a veces pisa una caja y se la lleva, o vuelve una que faltaba
        k=R.randrange(3); q=FI[s.scn][40+2*k:42+2*k]
        if q[0]: poke('nx',2*q[0],2*q[0]>>8,q[1])
    for k in range(3):
        if R.random()<.05 and FI[s.scn][40+2*k] and not binr(0,L['cest']+k,1)[0]&128 and binr(0,L['ctip']+k,1)[0]<7: c(f"poke {L['cest']+k:x} 1")
c('run 700'); c('btn 1 1'); c('run 4'); c('btn 1 0'); c('run 100'); hasta(L['frestore'])
CABD=[int(x)+256*int(y) for x,y in zip(binr(0,L['cabl'],14),binr(0,L['cabh'],14)) if y]
s=St(); s.p1=St(); s.p2=St(); s.g=[St(),St()]; s.b=[St(),St(),St(),St()]; ORD=list(range(33)); R.shuffle(ORD); mal=0; T=[]
for it in range(A.n):
    if it%TR==0:
        s.scn=ORD[(it//TR)%33]; inocuo(); poke('scn',s.scn); poke('hora',R.randrange(3)); poke('entm',R.randrange(4)); c(f"setpc {L['loadscene']:x}"); hasta(L['cajini']); BG=fondo(); hasta(L['fmain']); inocuo(); hasta(L['frestore'])
        modo=A.modo if A.modo!='todos' else R.choice(list(MODOS)); pc,pl=MODOS[modo]; s.np=R.randint(0,1) if A.np<0 else A.np
        jugador(s.p1,1); jugador(s.p2,1); guardia(s.g[0],1); guardia(s.g[1],1); bengala(s,1); cnt=int(binr(0,L['fcnt'],1)[0])
    if modo=='juego': juego(s,it%TR)
    else:
        for f,q in ((jugador,s.p1),(jugador,s.p2),(guardia,s.g[0]),(guardia,s.g[1]),(bengala,s)):
            if R.random()<pc: f(q,R.random()<pl)
        if modo=='borde':
            for q in (s.p1,s.p2): q.x=R.choice([R.randint(10,26),R.randint(248,269),q.x])
    poner(s); pgv=int(binr(0,L['pg'],1)[0]); c('wclr'); c('mide 1'); c0=cyc(); hasta(L['fdend']); c('mide 0'); T.append((cyc()-c0,s.scn,s.np)); cnt+=1
    c('wmap'); p.stdin.flush(); w=np.frombuffer(p.stdout.read(0x20000),np.uint8).reshape(2,-1); wp=np.frombuffer(p.stdout.read(0x40000),np.uint16).reshape(2,-1)
    ok=np.zeros((2,0x10000),bool); ok[0,:0x200]=1; ok[0,0xC000:0xC100]=1; ok[0,(IDX+pgv*256).ravel()]=1     # pila, interruptores y las 160 filas
    ok[0,L['rbuf1']:L['rbuf1']+64]=1; ok[0,L['rbuf2']:L['rbuf2']+64]=1; ok[0,L['nyy']:L['fl']+2*8]=1; ok[0,L['cpend']:L['cpend']+2]=1   # estado propio
    ok[0,L['lcini']:L['imcel']]=1; ok[0,L['rephf']+1]=1; ok[1,0x200:0x5C1]=1; ok[1,0xC00:0xFC1]=1                            # operandos del nucleo y RTS provisional (una pagina en cada sitio)
    ok[0,L['cabe']:L['cabe']+14]=1
    for a in CABD: ok[0,a:a+len(sprites_CAB)]=1       # las cabezas de los enemigos, encima de sus imagenes
    ok[0,L['moff']:L['efb']+22]=1                                                                        # musica de fondo (src/musica.s)
    b=np.argwhere((w>0)&~ok)
    if len(b): mal+=1; print('ESCRITURA FUERA DE SITIO',it,[(int(x),hex(y),'pc '+hex(wp[x,y])) for x,y in b[:6]])
    hasta(FIN); d=np.argwhere(binr(0,pgv*256,8192)[IDX]!=ref(s.scn,ents(s,cnt)))
    if len(d):
        mal+=1; print(f'DISTINTO fotograma {it} modo {modo} escena {s.scn} pagina ${pgv:02X}00: {len(d)} bytes, filas {d[:,0].min()}-{d[:,0].max()} columnas {d[:,1].min()}-{d[:,1].max()}',vars(s.p1),vars(s.p2) if s.np else '',[vars(g) for g in s.g],[vars(b) for b in s.b])
        if mal>10: break
    inocuo(); hasta(L['frestore'])
T=np.array(T); print(f'{len(T)} fotogramas, {mal} fallos')
print('ciclos de frestore+fdraw    min   media    p99     max')
for e in sorted(set(T[:,1])):
    for q in (0,1):
        k=T[(T[:,1]==e)&(T[:,2]==q),0]
        if len(k): print(f'  escena {e}, {q+1} jugador{"es" if q else "  "}  {k.min():6d} {k.mean():7.0f} {np.percentile(k,99):7.0f} {k.max():6d}')
if A.v:
    c('ciclos'); p.stdin.flush(); h=np.frombuffer(p.stdout.read(8*65536),np.uint64)/len(T); K=sorted((a,n) for n,a in L.items() if a>=0x6000); q={}; i=0
    for a in np.nonzero(h)[0]:
        while i+1<len(K) and K[i+1][0]<=a: i+=1
        n='afon' if 0x200<=a<0x5C1 or 0xC00<=a<0x1000 else 'arepon' if 0x3900<=a<0x6000 else K[i][1]; q[n]=q.get(n,0)+h[a]
    print('ciclos por fotograma:',' '.join(f'{k}={v:.0f}' for k,v in sorted(q.items(),key=lambda x:-x[1])[:30]))
sys.exit(mal>0)
