# Juega la mision completa en el emulador y saca capturas
import subprocess,re,sys
from PIL import Image
L={n:int(a,16) for a,n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)',open('build/main.lbl').read())}
p=subprocess.Popen(['build/emu','build/golpe.po',sys.argv[1] if len(sys.argv)>1 else 'block'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
def c(s): p.stdin.write(s+'\n'); p.stdin.flush()
def rd():
    l=p.stdout.readline()
    if 'BRK' in l or 'ILEGAL' in l or 'DISK' in l or not l: print('FALLO:',l,p.stdout.readline()); sys.exit(1)
    return l
def pk(n,k=1): c(f'peek {L[n]:x} {k}'); v=[int(x,16) for x in rd().split()]; return v[0] if k==1 else v
def cyc(): c('regs'); l=rd(); assert 'dead=0' in l,l; return [int(x) for x in re.search(r'cyc=(\d+) flips=(\d+)',l).groups()]
x=lambda:(lambda v:v[0]+256*v[1])(pk('nx',2))
n=0
def shot(t):
    global n; n+=1; c(f'shot build/t/b{n}.ppm'); print(f'[{n}] {t}: escena={pk("scn")} mision={pk("mis")} señal={pk("sig")} x={x()} y={pk("ny")} vel={pk("spd")}')
def st(a=127,b=127): c(f'joy {a} {b}')
def fl(k): c(f'flips {k} {k*12+60}')
def goto(t,lim=200):
    s=pk('scn')
    for _ in range(lim):
        d=t-x()
        if abs(d)<6 or pk('scn')!=s: break
        st(255 if d>0 else 0); fl(1)
    st()
def jump(d): st(255 if d>0 else 0 if d<0 else 127,0); fl(2); st(255 if d>0 else 0 if d<0 else 127); 
def land():
    for _ in range(40):
        fl(1)
        if pk('ngr'): break
    st(); fl(1)
def act(k=2): c('btn 1 1'); fl(k); c('btn 1 0'); fl(1)
def fps(t,k=40):
    a=cyc(); fl(k); b=cyc(); print(f'    {t}: {(b[1]-a[1])*1015625/(b[0]-a[0]):.1f} fps')
def drive(zone,scene):
    for _ in range(1500):
        px=pk('px'); px-=256*(px>127); z=pk('oz',7)[4]; o=pk('ox',7)[4]; o-=256*(o>127); pol=pk('pol')
        c('btn 0 %d'%(1 if pol and z<60 and pk('nit')>8 else 0))
        t=0
        if z<70: t=(34 if o<4 else -34)
        st(255 if px<t-6 else 0 if px>t+6 else 127,0); fl(1)
        if pk('scn')==0 and pk('fmode')==0: return
        if (pk('seg')>>3)&3 in zone and pk('seg')&7>=2: break
    c('btn 0 0')
    for _ in range(60):
        st(127,255); fl(2)
        if pk('spd')<10: break
    st(); fl(3)
c('run 700'); c('btn 1 1'); c('run 4'); c('btn 1 0'); c('run 60'); fl(3); shot('inicio'); goto(110); st(255); fl(4); shot('corriendo'); fps('a pie',20)
goto(200); fl(4); shot('junto al coche'); act(); fl(12); shot('coche robado')
st(127,0); fl(40); fps('conduciendo'); shot('al volante')
drive((1,3),1); shot('frenando en el puerto'); act(); fl(4); shot('a pie en el puerto')


# --- resto de la mision: decide segun el estado, reintenta si lo pillan ---
import time
T=time.time(); seen=set()
def once(t):
    if t not in seen: seen.add(t); shot(t)
def gd(): v=pk('gx',2); return v[0]+256*v[1]-x()
def seenby(m=100): # el guardia mira hacia aqui y esta cerca?
    g=gd(); d=pk('gdir'); return pk('gon') and abs(g)<m and ((g>0)==(d==1))
def cross(t,lim=200):
    s=pk('scn')
    for _ in range(lim):
        d=t-x()
        if abs(d)<6 or pk('scn')!=s or pk('mis')in(6,7): break
        r=1 if d>0 else -1; g=gd()
        if pk('gon') and pk('ngr') and pk('ny')==148 and 0<g*r<58: jump(r)
        st(255 if d>0 else 0); fl(1)
    st()
caught=0; busts=0; last=pk('scn')
while time.time()-T<75 and pk('mis')<6:
    m,s=pk('mis'),pk('scn')
    if s==0 and last!=0 and m in(0,4) and x()<60: caught+=1
    last=s
    if s==0: cross(205); fl(2); act(); fl(6); once('robo'); st(127,0); fl(45); once('policia delante' if pk('pol') else 'carretera'); fps('conduciendo'); c('btn 0 1'); fl(12); once('turbo'); c('btn 0 0'); once('policia 2' if pk('pol') else 'carretera 2'); zone=(2,) if pk('mis')==5 else (1,3); once('persecucion'if m==4 else 'conduce'); drive(zone,0); act(); fl(4); once('llegada mision %d'%pk('mis'))
    elif s==1 and m in(1,2):
        if 'bengala' not in seen:
            for _ in range(200):
                if 40<gd()<170: break
                fl(2)
            st(255); fl(1); st(); c('btn 0 1'); fl(4); once('bengala'); c('btn 0 0'); fl(8); once('guardia aturdido'); fl(8); print('    aturdido:',pk('gst'))
        cross(275)
    elif s==1: once('huyendo por el puerto'); cross(5)
    elif s==2 and m==3:
        once('almacen'); y=pk('ny')
        if y==148 and x()<98:
            for _ in range(200):
                if not(pk('gon') and gd()<150): break
                fl(2)
            goto(98); jump(1); land(); once('sobre las cajas')
        elif y==120: goto(126 if x()<134 else 160); jump(1); land(); once('planta alta')
        elif y==92 and x()>168: goto(212); fl(2); c('btn 1 1'); fl(24); once('copiando la cinta'); fl(26); c('btn 1 0'); fl(2); once('cinta copiada')
        else: goto(90)
    elif s==2: cross(5)
    elif s==3: fl(2); break
shot('final'); print('veces atrapada:',caught,'choques ultimo viaje:',pk('hits')); print('MISION COMPLETA' if pk('mis')>=6 else 'NO COMPLETADA')
