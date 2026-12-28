# Mide la musica de fondo en el altavoz con el juego en marcha: afinacion, compas y energia fuera de la nota.
# Uso: afina.py [situacion ...]  (situaciones: ver SIT). Deja las grabaciones en wav/.
import sys,os,re,random; sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from partida import situacion,vacia
import music
CLK=1015625.; SR=22050
RIGHT,LEFT,SPC=0x15,8,0x20
def senal(cl,c0,c1):      # chasquidos -> nivel medio de cada muestra
    n=int((c1-c0)/CLK*SR); e=np.array([c for c in cl if c0<c<c1],float); e=(e-c0)/CLK*SR
    niv=np.concatenate([[1.],np.where(np.arange(len(e))%2,1.,-1.)]); b=np.concatenate([[0],e,[n]])
    area=np.concatenate([[0],np.cumsum(niv*np.diff(b))]); return np.diff(np.interp(np.arange(n+1),b,area))
def notas(paso,trk):      # escrituras de mst -> (nota,inicio,fin) uniendo las que siguen sonando
    L=music._toks(music.TRACKS[trk][0]); o=[]; n=len(L)
    for (a,v),(b,_) in zip(paso,paso[1:]):
        x=L[(v-1)%n]
        if x=='.' and o: o[-1][2]=b
        else: o.append([x,a,b])
    return o
def mide(cl,o,corte=None):
    R=[]
    for x,a,b in o:
        if x in '.-' or b-a>5*CLK: continue
        a+=.004*CLK; b-=(.024)*CLK
        s=senal(cl,a,b); s=s-s.mean(); f0=music.hz(x)
        if len(s)<800 or not s.any(): R.append((x,f0,None,0,0,(a,b))); continue
        w=np.hanning(len(s)); N=1<<17; P=np.abs(np.fft.rfft(s*w,N))**2; F=np.arange(len(P))*SR/N; an=2.2*SR/len(s)
        k=(F>f0*.94)&(F<f0*1.06); i=np.argmax(np.where(k,P,0)); d=0
        y=np.log(P[i-1:i+2]+1e-30); d=(y[0]-y[2])/(2*(y[0]-2*y[1]+y[2])+1e-30); f=(i+d)*SR/N
        T=P[(F>90)&(F<6000)].sum(); H=sum(P[(F>j*f-an)&(F<j*f+an)].sum() for j in range(1,int(6000/f)))
        R.append((x,f0,1200*np.log2(f/f0),H/T,P[(F>f-an)&(F<f+an)].sum()/T,(a,b)))
    return R
def informe(n,cl,paso,trk,c0,c1,f0,f1,habla=True):
    o=notas(paso,trk); R=mide(cl,o); ok=[r for r in R if r[2] is not None]; ce=np.array([r[2] for r in ok]); q=np.array([r[3] for r in ok]); fu=np.array([r[4] for r in ok])
    d=np.diff([a for a,_ in paso])/CLK*1000; d=d[d<700]
    if not ok or not len(d): print(n,'sin notas',len(o)); return None
    if habla: print(f'{n:22s} {(f1-f0)*CLK/(c1-c0):5.1f} fps | {len(ok)}/{len(R)} notas, error {np.median(ce):+5.1f} cents (medio abs. {np.abs(ce).mean():4.1f}, peor {np.abs(ce).max():4.0f}) | en la nota y sus armonicos {100*np.median(q):3.0f}% (peor {100*q.min():3.0f}%), fundamental {100*np.median(fu):3.0f}% | paso {d.mean():6.1f} ms, desviacion {d.std():4.1f}, extremos {d.min():.0f}-{d.max():.0f}')
    return dict(fps=(f1-f0)*CLK/(c1-c0),cents=np.median(ce),peor=np.abs(ce).max(),energia=np.median(q),paso=d.mean(),desv=d.std(),notas=len(ok),total=len(R))
class Mano:               # juega sin parar: corre de un lado a otro, salta y dispara
    def __init__(s,g,tiros=.0,dos=False,quieto=False,salta=.12): s.s=salta; s.g=g; s.t=tiros; s.dos=dos; s.d=[1,1]; s.q=quieto; s.r=random.Random(3); s.k=0
    def paso(s):
        g=s.g; s.k+=1
        if s.q: g.fl(5); return
        x=g.w('nx'); s.d[0]=1 if x<70 else -1 if x>175 else s.d[0]
        y=0 if s.r.random()<s.s else 127; g.joy(255 if s.d[0]>0 else 0,y)
        if s.dos:
            x2=g.w('nx2'); s.d[1]=1 if x2<95 else -1 if x2>190 else s.d[1]
            g.c('hold b' if s.r.random()<s.s else f'hold {RIGHT if s.d[1]>0 else LEFT:x}')
        if s.r.random()<s.t: g.c('btn 0 1'); g.fl(2); g.c('btn 0 0'); g.fl(3)
        else: g.fl(5)
def sereno(g):            # el guardia persigue sin apuntar y nadie cae ni se queda sin balas: se mide la musica, no los efectos
    g.po('hp',6); g.po('hp2',6); g.po('pis',60); g.po('pis2',60); g.po('arm',0); g.po('arm2',0); g.po('sig',2)
    if g.pk('gon'): g.po('ghp',2); g.po('gcad',99); g.po('gmode',1) if g.pk('gmode')>1 else None
    else: g.po('grsp',255)
def graba(q,seg=20,wav=True,antes=None,cada=None,habla=True):
    g=situacion(q); m=Mano(g,.15 if 'tiro' in q else 0,'2' in q.split('_'),'quieto' in q,0 if 'corre' in q else .12); 
    if 'coche' in q: m=Volante(g,q)
    if antes: antes(g)
    g.fl(3); trk=g.pk('mtrk'); g.c(f'traza {g.L["mst"]:x}','wav0'); c0,f0,*_=g.regs()
    while g.regs()[0]<c0+seg*CLK:
        m.paso()
        g.po('hits',0)
        if 'coche' not in q and 'tiroteo' not in q: sereno(g)
        if 'guardia' in q:      # que persiga sin llegar a pillar
            x=g.w('nx'); y=g.pk('gx')
            if abs(x-y)<45: g.po('gx',max(5,min(250,x+60 if x<150 else x-60)))
        if cada: cada(g)
    c1,f1,*_=g.regs(); os.makedirs('build/t',exist_ok=True); b=f'build/t/afina_{q}_{int(seg)}'; g.c(f'clics {b}.cl',f'dumptraza {b}.tr')
    if wav: os.makedirs('wav',exist_ok=True); g.c(f'wav wav/{q}.wav')
    g.regs(); g.close()
    cl=[int(x) for x in open(b+'.cl')]; P=[(int(a),int(v)) for a,_,v in map(str.split,open(b+'.tr'))]
    return informe(q,cl,P,trk,c0,c1,f0,f1,habla)
class Volante:            # al volante: conduce, o fuerza en cada fotograma una situacion de tools/mide_carretera.py (coche_helicoptero...)
    def __init__(s,g,q=''):
        from mide_carretera import S
        s.g=g; s.k=0; s.f=next((S[x] for x in q.split('_') if x in S),None)
    def paso(s):
        g=s.g
        if s.f: s.f(g,s.k); s.k+=1; return g.fl(1) if s.f.__name__ not in ('conduce','conduce5','viaducto') else None
        px=g.sg('px'); g.joy(255 if px<-8 else 0 if px>8 else 127,0); g.fl(2)
SIT=['calle_quieto','calle','calle_2','club_guardia','club_tiros','club_guardia_2','puerto_guardia','club_tiroteo','club_tiroteo_2','coche','coche_parado','coche_helicoptero','coche_viaducto','coche_patrulla','coche_conduce5']
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex: list(ex.map(graba,sys.argv[1:] or SIT))
