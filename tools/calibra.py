# Calibra el reloj de la musica de fondo (src/musica.s) con el juego en marcha y dice que constante poner en cada punto.
# Uso: calibra.py pie|coche|situacion+situacion... [aplica]     Hay que repetirlo cuando cambie lo que tarda el dibujo.
# Con "aplica" cambia las constantes en el codigo (luego, compilar y repetir hasta que los cambios sean de 0 o 1).
# El altavoz solo se puede mover en los puntos de reloj, asi que cada golpe llega tarde: entre 0 y lo que dure el tramo sin
# reloj. Si el reloj va adelantado medio tramo, llega la mitad de las veces antes y la otra mitad despues: la nota no se
# mueve de sitio al pasar de los tramos largos (dibujo) a los cortos (espera) y suena mucho mas limpia, sin gastar un ciclo.
# Aqui se buscan, por minimos cuadrados sobre varias partidas, las constantes que dejan asi todos los puntos a la vez.
# "suma" es lo que suma hoy (media, en unidades de 16 ciclos); "cambio", lo que hay que anadir a esa constante.
import sys,os,re,bisect,random; sys.path.insert(0,os.path.dirname(__file__))
import numpy as np
from partida import situacion
from afina import sereno
RIGHT,LEFT=0x15,8; GR=3000   # un tramo de mas de GR ciclos sin reloj es un corte: se avisa y no cuenta para el ajuste
TURNO={'pie':{'COCHE','AUXCOCHE','COCHELC','BSSCOCHE'},'coche':{'PIE','AUXPIE','AUXD','ESPEJOS','SPRLC','BSSPIE'}}      # segmentos del otro turno: ocupan las mismas direcciones
def ajenas(q):           # etiquetas que no son del turno de esa situacion (ni de la portada)
    D={'seg':{},'sym':[]}
    for l in open('build/main.dbg'):
        t,_,r=l.rstrip('\n').partition('\t'); d=dict((a,b.strip('"')) for a,b in re.findall(r'(\w+)=("[^"]*"|[^,]*)',r))
        if t=='seg': D['seg'][d['id']]=d['name']
        elif t=='sym' and d.get('type')=='lab' and 'seg' in d: D['sym'].append(d)
    X=TURNO['coche' if q.startswith('coche') else 'pie']|{'TITLE','GRABA','GRABV','TONO'}; return {d['name'] for d in D['sym'] if D['seg'][d['seg']] in X}
def carga(f,L,fuera):    # -> ciclos sin contar los golpes, lo sumado y el punto
    K=sorted((x,m) for m,x in L.items() if x>=0x3900 and m not in fuera); ks=[x for x,_ in K]
    def nom(p): i=bisect.bisect(ks,p)-1; return f'{K[i][1]}+{p-K[i][0]}'
    lo,hi=L['mclic'],L['mclicz']-1; rl,rh=L['mreloj'],L['mclic']; T=[];S=[];P=[]; mem={}; pv=None; q=0
    for l in open(f):
        c,p,v,r=l.split(); c=int(c); p=int(p,16); v=int(v)
        if lo<=p<=hi: pv=v; q+=c-ca+z; ca=c; z=0; continue   # lo que tarda el golpe no es tiempo de reloj (tools/music.py, CLIC)
        k=('r',r) if rl<=p<rh else ('p',p)
        if k not in mem: mem[k]=n=nom(int(r,16)+1)+' (mreloj)' if k[0]=='r' else nom(p)
        TAB[mem[k]]=k; n=mem[k]; z=0 if k[0]=='r' else next((x for m,x in (('espera',8),('mborde',8),('fw7',9),('palanca',29)) if n.startswith(m)),5)   # vuelta del golpe
        if pv is not None: T.append(c-q); S.append((v-pv)&255); P.append(mem[k])
        pv=v; ca=c
    return np.array(T,float),np.array(S,float)*16,P
DIR={}
def CAR():
    from mide_carretera import S
    return S
def mueve(g,q,i,r):
    if q[:6]=='coche_' and q[6:] in CAR(): CAR()[q[6:]](g,i); return      # situaciones de tools/mide_carretera.py
    if q.startswith('coche'): px=g.sg('px'); g.joy(255 if px<-8 else 0 if px>8 else 127,0 if not q.endswith('lento') or g.pk('spd')<15 else 127); g.po('hits',0); return
    if 'quieto' in q: g.joy(); return
    for k,n in enumerate(('nx','nx2') if '2' in q.split('_') else ('nx',)):   # de un lado a otro sin pegarse a los bordes (ahi las filas cuestan mas)
        x=g.w(n); s=DIR.get((q,k),1); DIR[q,k]=s=1 if x<45 else -1 if x>205-60*('guardia' in q) else s; j=r.random()<.05
        if k: g.c('hold b' if j else f'hold {RIGHT if s>0 else LEFT:x}')
        else: g.joy(255 if s>0 else 0,0 if j else 127)
    sereno(g)
    if 'guardia' in q: g.po('gx',200+(i&15)); g.po('gx',200) if i%40==0 else None
def partida(q,n=100):
    g=situacion(q); r=random.Random(5)
    if q.startswith('coche'): g.joy(127,0); g.fl(30)
    g.fl(2); g.c(f'traza {g.a("mclk"):x}'); c0,f0,*_=g.regs()
    for i in range(n//2*(3 if 'viaducto' in q else 1)): mueve(g,q,i,r); g.fl(2)
    c1,f1,*_=g.regs(); os.makedirs('build/t',exist_ok=True); f=f'build/t/cal_{q}.txt'; g.c(f'dumptrazar {f}'); g.regs(); L=g.L; g.close()
    return (*carga(f,L,ajenas(q)),(f1-f0)*1015625/(c1-c0))
def ventanas(T,w): # medias por ventana de w ciclos: el desfase general no importa, el que cambia dentro si
    return np.searchsorted(T,np.arange(T[0],T[-1],w))
def sucio(T,E,d,w=61000): # desviacion de la llegada de los golpes, en ciclos
    c=0; n=0
    for a,b in zip(ventanas(T,w),[*ventanas(T,w)[1:],len(T)]):
        if b-a<3 or d[a:b].max()>GR: continue
        e=E[a:b]; q=d[a:b]; o=np.average(e-q/2,weights=q+1e-9); c+=(q*((e-o-q/2)**2+q*q/12)).sum(); n+=q.sum()
    return (c/n)**.5
TAB={}                   # punto -> direccion que lo identifica
def lineas(q):           # direccion -> (fichero, linea), de la informacion de depuracion de ld65, en el turno de la situacion q
    X0=TURNO['coche' if q.startswith('coche') else 'pie']|{'TITLE','GRABA','GRABV','TONO','ZPTIT'}
    d={'file':{},'seg':{},'span':{}}; L=[]
    for l in open('build/main.dbg'):
        t,_,r=l.partition('\t'); q=dict(re.findall(r'(\w+)=("[^"]*"|[^,\s]+)',r))
        if t in d: d[t][q['id']]=q
        elif t=='line' and 'span' in q: L.append(q)
    M={}; X={}           # X: lineas con reloj, tambien dentro de otra macro
    for q in L:
        for x in q['span'].split('+'):
            x=d['span'][x]
            if d['seg'][x['seg']]['name'].strip('"') in X0: continue
            a=int(d['seg'][x['seg']]['start'],16)+int(x['start']); f=(d['file'][q['file']]['name'].strip('"'),int(q['line']))
            if q.get('type')!='2': M.setdefault(a,f)
            if f[0] not in TX: TX[f[0]]=open(f[0]).read().split('\n')
            if re.match(r'(\S*:)? *MRELOJ[CAD]? #\d',TX[f[0]][f[1]-1]): X[a]=f
    return M,X
TX={}
def sitio(p,M,X):        # punto -> (fichero, linea) de su constante, o None si no es una constante suelta (sale de una tabla o de una cuenta)
    k,a=TAB[p]
    if k!='r':           # la escritura en mclk va 9 bytes detras del principio de la macro
        a=next((b for b in range(a,a-13,-1) if b in X),None); return a and (X[a][0],X[a][1]-1)
    a=int(a,16)-2
    if a not in M: return None
    f,n=M[a]; n-=1; t=TX[f]; m=re.search(r'jsr (\w+)',t[n])
    if m and m[1]!='mreloj':      # acaba en "jmp mreloj": la constante esta en la rutina llamada
        n=next((i for i,x in enumerate(t) if x.startswith(m[1]+':')),len(t)); n=next((i for i in range(n,min(n+200,len(t))) if 'jmp mreloj' in t[i]),0)
    return (f,n-1) if n and re.match(r'(\S*:)? *(lda|adc) #\d',t[n-1]) else None
def aplica(cam,D):       # punto -> cambio
    for p,c in cam.items():
        f,n=D[p]; m=re.match(r'(.*?#)(\d+)(.*)$',TX[f][n]); v=max(0,int(m[2])+int(c)); TX[f][n]=f'{m[1]}{v}{m[3]}'; print(f'  {f}:{n+1} {m[2]} -> {v}')
    for f in {D[p][0] for p in cam}: open(f,'w').write('\n'.join(TX[f]))
def calibra(qs,fijos=(),n=100,apl=False):
    D=[partida(q,n) for q in qs]; Q=sorted({p for d in D for p in d[2]}); libre=[p for p in Q if not any(p.startswith(x) for x in fijos) and ('mreloj' in p or p[:7] not in ('espera+','mborde+','palanca'))]
    if apl: MX=lineas(qs[0]); donde={p:sitio(p,*MX) for p in libre}; print('  sin constante suelta (se dejan como estan):',*[p for p in libre if not donde[p]]); libre=[p for p in libre if donde[p]]
    ix={p:i for i,p in enumerate(libre)}
    if apl:              # dos puntos con la misma linea (una macro que sale dos veces, una rutina con dos llamadas): una sola constante
        u=sorted(set(donde[p] for p in libre)); ix={p:u.index(donde[p]) for p in libre}
    NV=max(ix.values())+1
    H=np.zeros((NV,)*2); B=np.zeros(NV); W=61000
    for T,S,P,_ in D:
        d=np.append(np.diff(T),16.); E=np.cumsum(S)-(T-T[0]); A=np.zeros((len(T),NV)); I=np.array([ix.get(p,-1) for p in P]); k=I>=0; A[np.nonzero(k)[0],I[k]]=16.; A=np.cumsum(A,0)
        for w,w0,z in ((W,0,1),(W,W//2,1),(9*W,0,.1),(9*W,4*W,.1)):   # ventanas cortas: que no baile; largas: que no se vaya de tono
            v=ventanas(T[np.searchsorted(T,T[0]+w0):],w)+np.searchsorted(T,T[0]+w0)
            for a,b in zip(v,v[1:]):
                q=d[a:b]
                if q.max()>GR: continue
                u=q/q.sum(); X=A[a:b]-u@A[a:b]; y=q/2-E[a:b]; y=y-u@y; H+=z*(X.T*u@X); B+=z*(X.T@(u*y))
    c=np.linalg.solve(H+np.eye(len(H))*1e-3*np.trace(H)/len(H)*1e-3,B); r=np.zeros(len(c))   # redondeo por pasos: cada entero, contando con los ya puestos
    m0=np.full(NV,-99.)
    for p,i in ix.items(): m0[i]=max(m0[i],-min(s for d in D if p in d[2] for s,x in zip(d[1],d[2]) if x==p)//16)   # ninguna constante puede bajar de 0
    r=np.maximum(np.round(c),m0)
    for _ in range(4000):
        m=0
        for i in range(len(r)):
            b=(B[i]-H[i]@r+H[i,i]*r[i])/H[i,i] if H[i,i]>0 else 0; b=max(m0[i],round(b))
            if b!=r[i]: r[i]=b; m=1
        if not m: break
    for q,(T,S,P,fps) in zip(qs,D):
        d=np.append(np.diff(T),16.); E=np.cumsum(S)-(T-T[0]); K=np.array([r[ix[p]]*16 if p in ix else 0 for p in P]); print(f'== {q:16s} {fps:5.2f} fps: los golpes se mueven {sucio(T,E,d):4.0f} ciclos; con los cambios, {sucio(T,E+np.cumsum(K),d):4.0f}; lo minimo con estos tramos, {((d[d<GR]**3).sum()/12/d[d<GR].sum())**.5:4.0f}',f' | CORTES sin reloj: {(d>GR).sum()}, hasta {d.max():.0f} ciclos' if d.max()>GR else '')
    print(f'{"punto":34s} veces  tarda  suma cambio'); fr=sum((d[0][-1]-d[0][0])/1015625*d[3] for d in D)
    for p in libre:
        x=[(s/16,t) for T,S,P,_ in D for s,t,z in zip(S[1:],np.diff(T),P[1:]) if z==p]
        if x: print(f'{p:34s} {len(x)/fr:5.1f} {np.mean([b for _,b in x])/16:6.1f} {np.mean([a for a,_ in x]):5.1f} {r[ix[p]]:+4.0f}')
    sig={}; par={}     # adelanto que le toca a cada punto (medio tramo de los que salen de el) y lo que queda sin contar en cada pareja
    for T,S,P,_ in D:
        for p,z in zip(P,np.diff(T)): sig.setdefault(p,[]).append(z)
    ade={p:sum(z*z for z in x)/2/sum(x) for p,x in sig.items()}
    for q,(T,S,P,_) in zip(qs,D):
        for a,b,z,u in zip(P,P[1:],np.diff(T),S[1:]): par.setdefault((a,b),{}).setdefault(q,[]).append(z-u-(r[ix[b]]*16 if b in ix else 0)-ade.get(a,0)+ade.get(b,0))
    print('parejas que no se arreglan con una constante (ciclos por fotograma que faltan):')
    for (a,b),x in sorted(par.items(),key=lambda z:-abs(sum(map(sum,z[1].values()))))[:16]: v=[z for y in x.values() for z in y]; print(f'  {sum(v)/fr:+5.0f}  {a} -> {b}: {len(v)/fr:.2f} por fotograma, de {min(v):+.0f} a {max(v):+.0f}  ',*(f'{q}:{np.mean(y):+.0f}' for q,y in x.items()))
    big={}
    for T,S,P,_ in D:
        for a,b,t in zip(P,P[1:],np.diff(T)): big.setdefault((a,b),[]).append(t)
    t=sum(sum(z**3 for z in x) for x in big.values()); print('tramos que mas ensucian (convendria partirlos):')
    for (a,b),x in sorted(big.items(),key=lambda z:-sum(q**3 for q in z[1]))[:12]: print(f'  {100*sum(q**3 for q in x)/t:4.0f}%  {a} -> {b}: {len(x)/fr:.1f} por fotograma, {np.mean(x):.0f} ciclos (hasta {max(x):.0f})')
    if apl: aplica({p:r[i] for i,p in {ix[p]:p for p in libre}.items() if r[i]},donde)
if __name__=='__main__':
    m=sys.argv[1] if len(sys.argv)>1 else 'pie'
    calibra(fijos=('palanca',)*m.startswith('coche'),qs=dict(pie=['calle_quieto','calle','calle_2','club_guardia','club_2_guardia','puerto_2_guardia'],coche=['coche','coche_lento','coche_parado','coche_trafico','coche_patrulla','coche_helicoptero','coche_viaducto']).get(m) or m.split('+'),apl='aplica' in sys.argv)
