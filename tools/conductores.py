# Conductores de mentira con reflejos y torpeza de persona, para medir las persecuciones (no son pruebas: ver pruebas_carretera.py).
# Ven lo que se ve en la pantalla con unos fotogramas de retraso. Uso: conductores.py [perfil,...|todos] [barras,...] [partidas] [segundos] [semilla]
import sys,os,random; sys.path.insert(0,os.path.dirname(__file__))
from driver import G
import partida
def sg(v): return v-256*(v>127)
#           retraso, vista, zona muerta, error al calcular, despistes, turbo si persec<, dispara cada, salta (prob. por fotograma), punta, frena ante lo que no puede esquivar
PERFIL=dict(
 fondo    =dict(ret=0,vista=130,muerta=3,err=0,lapso=0,turbo=0,tiro=0,salta=0,vmax=99),
 experto  =dict(ret=2,vista=130,muerta=3,err=2,lapso=0,turbo=140,tiro=7,salta=.05,vmax=99),
 medio    =dict(ret=5,vista=95,muerta=5,err=6,lapso=.006,turbo=100,tiro=10,salta=.02,vmax=99),
 medio_nt =dict(ret=5,vista=95,muerta=5,err=6,lapso=.006,turbo=0,tiro=0,salta=0,vmax=99,apuro=.03),
 prudente =dict(ret=5,vista=110,muerta=5,err=6,lapso=.004,turbo=0,tiro=0,salta=0,vmax=36,apuro=.03),
 torpe    =dict(ret=8,vista=65,muerta=9,err=12,lapso=.03,turbo=0,tiro=25,salta=.01,vmax=99,apuro=.03),
 zigzag   =dict(ret=5,vista=0,muerta=5,err=0,lapso=0,turbo=0,tiro=0,salta=0,vmax=99,zig=22),
 parado   =dict(ret=0,vista=0,muerta=9,err=0,lapso=0,turbo=0,tiro=0,salta=0,vmax=0),
 ladron   =dict(ret=3,vista=110,muerta=4,err=4,lapso=0,turbo=0,tiro=0,salta=1,vmax=99),
 pistolero=dict(ret=3,vista=110,muerta=4,err=4,lapso=0,turbo=0,tiro=2,salta=0,vmax=99),
 ciego    =dict(ret=0,vista=0,muerta=99,err=0,lapso=0,turbo=0,tiro=0,salta=0,vmax=99),
 machaca  =dict(ret=5,vista=95,muerta=5,err=6,lapso=.006,turbo=100,tiro=3,salta=.5,vmax=99))
class C:
    def __init__(s,g,perfil,q,teclado=False,**k):
        s.g=g; s.p=dict(PERFIL[perfil],**k); s.q=q; s.cola=[]; s.laps=0; s.ld=0; s.n=0; s.bt=0; s.kt=0; s.tec=teclado; s.e={}
    def ve(s):
        g=s.g; z=g.pk(0,256); b=g.pk(0x600,0x200)+g.pk(0x1A00,0x600); L=g.L      # pagina cero, BSSCOCHE y BSS
        s.v=lambda n,i=0: z[L[n]+i] if L[n]<256 else b[L[n]+i-(0x600 if L[n]<0x800 else 0x1800)]
        return s.v
    def paso(s):
        "un fotograma; devuelve la foto de las variables de antes de moverse"
        g=s.g; p=s.p; q=s.q; v=s.ve(); s.n+=1; w=dict(px=sg(v('px')),spd=v('spd'),co=[(v('oz',i),v('ox',i),v('otyp',i),v('pbaj',i)) for i in (4,7) if v('ok',i)==3],pst=v('pst'),per=v('persec'),nit=v('nit'),rob=v('robable'),roto=v('hits')>=6 or v('spd')<26,cur=v('curve'))
        s.cola.append(w); o=s.cola[0] if len(s.cola)>p['ret'] else w; 
        if len(s.cola)>p['ret']: s.cola.pop(0)
        hw=s.hw; lim=max(0,v('pxl')-3); mal=[]
        for oz,ox,ty,pb in o['co']:
            va=ty==4 or any(t==4 and abs(z-oz)<9 for z,_,t,_ in o['co'])   # (la patrulla que tapa el otro lado se ve a la vez que la valla)
            if ty==5 or oz>=(p['vista']*1.5 if va else p['vista']) or pb>13: continue
            i=(ox,ty); s.e.setdefault(i,q.gauss(0,p['err'])); mal.append((sg(ox)*hw/64+s.e[i],38 if ty==4 else 29))
        if len(s.e)>60: s.e.clear()
        c=[t for t in range(-lim,lim+1,3) if all(abs(t-u)>m for u,m in mal)] or [max(range(-lim,lim+1,3),key=lambda t:min(abs(t-u) for u,_ in mal))]
        x=w['px'] if p['ret']<4 else o['px']; t=min(c,key=lambda t:abs(t)*.5+abs(t-x))
        if 'zig' in p: t=p['zig'] if s.n//9%2 else -p['zig']
        d=1 if x<t-p['muerta'] else -1 if x>t+p['muerta'] else 0
        if s.laps: s.laps-=1; d=s.ld
        elif q.random()<p['lapso']: s.laps=q.randrange(3,10); s.ld=q.choice((-1,0,1))
        gas=v('spd')<p['vmax']; fr=v('spd')>p['vmax']+4
        tu=p['turbo'] and o['pst'] in (1,2,3,4) and (o['pst']>1 or o['per']<p['turbo']) and v('nit')>(0 if v('turb') else 12)
        if s.bt: s.bt=0
        elif v('spd')<16: pass   # (tan despacio, el boton 1 es bajarse)
        elif (p['salta'] or p.get('apuro') and o['roto']) and o['rob'] and not v('rob') and q.random()<max(p['salta'],p.get('apuro',.1) if o['roto'] else 0): s.bt=1
        elif p['tiro'] and o['pst'] in (1,2,3,4) and (o['pst']>1 or o['per']<100) and s.n%p['tiro']==0: s.bt=1
        if s.tec: s.teclas(d,gas,fr,tu)
        else: g.joy(255 if d>0 else 0 if d<0 else 127,255 if fr else 0 if gas else 127); g.c(f'btn 0 {int(bool(tu))}',f'btn 1 {s.bt}')
        g.fl(1); return v
    def teclas(s,d,gas,fr,tu):
        "solo teclado: una tecla cada vez, como en el IIe"
        k=0x20 if s.bt else 0x15 if d>0 else 0x08 if d<0 else 0x0A if fr else 0x5A if tu and s.n%3 else 0x0B if gas and s.n%12<3 else 0
        s.g.c(f'hold {k:x}')
def alvolante(par,sig,semilla,two=False,**k):
    g=partida.alvolante(par,sig,two); g.po('rnd',semilla%255+1)
    for a,v in k.items(): g.po(a,v)
    return g
def persigue(perfil,sig,semilla,seg=90,teclado=False,**k):
    "una persecucion entera: hasta quedarse sin barras, detenido o seg segundos"
    q=random.Random(semilla); g=alvolante(q.randrange(24),sig,q.randrange(1,255)); c=C(g,perfil,q,teclado,**k); c.hw=g.pk(0xD30+74); a=g.regs(); r=dict(perfil=perfil,sig=sig,t1=None,fin='tiempo',t=0,golpes=0,emb=0,roto=0,min=9,cambios=0,junto=0,estr=0,tdet=0,conp=0); h0=0; e0=0; ps=0; ti=0; ro=0; n=0; sg0=sig
    while 1:
        v=c.paso(); n+=1
        if n%16==0: c.hw=g.pk(0xD30+74); 
        if n%8==0: r['t']=(g.regs()[0]-a[0])/1015625
        h=v('hits'); r['golpes']+=max(0,h-h0); h0=h; e=v('emp'); r['emb']+=e>e0; e0=e; r['roto']|=h>=6; p=v('pst'); r['junto']+=p in(2,3); r['estr']+=p==5 and ps!=5; ps=p; r['cambios']+=v('rob')==0 and ro>0; ro=v('rob'); r['tdet']+=v('tdet')>0; r['conp']+=p>0
        if v('sig')<sg0 and r['t1'] is None: r['t1']=r['t']
        if v('mrep') or v('busted'): r['fin']='detenido'; break           # (el motor de misiones repite desde el punto de control, que puede ser al volante)
        if v('fmode')==0: r['fin']='bajado'; break
        if v('sig')==0: r['fin']='libre'; break
        if r['t']>seg: break
    r['n']=n; r['t']=(g.regs()[0]-a[0])/1015625; r['fps']=n/r['t']; r['sf']=v('sig'); g.close(); return r
def tabla(rs):
    from statistics import mean,median
    ks=sorted({(r['perfil'],r['sig']) for r in rs},key=lambda k:(list(PERFIL).index(k[0]),k[1]))
    print('perfil    barras  n  libre det. tiempo | t.1a barra  t.libre  t.det | golpes embest. estrell. cambios coche roto  %al lado %con pol.  fps')
    for k in ks:
        x=[r for r in rs if (r['perfil'],r['sig'])==k]; m=len(x); f=lambda z:[r for r in x if r['fin']==z]; md=lambda l:f'{median(l):6.0f}' if l else '     -'
        print(f"{k[0]:10}{k[1]:3} {m:5} {100*len(f('libre'))//m:4}% {100*len(f('detenido'))//m:3}% {100*len(f('tiempo'))//m:3}%  |  {md([r['t1'] for r in x if r['t1'] is not None])}   {md([r['t'] for r in f('libre')])}  {md([r['t'] for r in f('detenido')])} | {mean(r['golpes'] for r in x):5.1f} {mean(r['emb'] for r in x):6.1f} {mean(r['estr'] for r in x):7.1f} {mean(r['cambios'] for r in x):7.1f}  {100*mean(r['roto'] for r in x):6.0f}%  {100*mean(r['junto']/r['n'] for r in x):6.0f}% {100*mean(r['conp']/r['n'] for r in x):6.0f}%  {mean(r['fps'] for r in x):5.1f}")
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    A=sys.argv+['']*6; P=list(PERFIL) if A[1] in ('','todos') else A[1].split(','); B=[int(x) for x in (A[2] or '1,2,3,4,5').split(',')]; N=int(A[3] or 12); S=int(A[4] or 90); Z=int(A[5] or 0)
    with ThreadPoolExecutor(2) as ex: rs=list(ex.map(lambda a:persigue(a[0],a[1],a[2],S),[(p,b,Z+1000*b+i) for p in P for b in B for i in range(N)]))
    tabla(rs)
