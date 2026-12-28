# Partidas largas jugadas solo con los mandos (ni una escritura en memoria), a ratos con cabeza y a ratos al azar: uno con palanca, uno con
# teclado (sin palanca conectada) y dos jugadores. Vigila lo que en una sesion de verdad no se ve hasta tarde: cuelgues, pila que crece, codigo,
# almacen, tablas o tarjeta de lenguaje pisados, valores imposibles; y al acabar sale a la portada y la compara punto a punto con la del arranque.
# Uso: media_hora.py [palanca|teclado|dos] [minutos de juego] [primera semilla] [partidas]      (10 minutos son unos 40 s con el emulador rapido)
import sys,os,random; sys.path.insert(0,os.path.dirname(__file__))
from driver import G
import pruebas,conductores
CLK=1015625; ESC=0x1B
def portada(g,f):            # lo que se ve en la portada, ya quieta
    g.shot(f); return open(f,'rb').read()[:-3*560*16]      # sin la ultima linea del menu: despues de jugar ofrece SEGUIR y NUEVA
class Mano:
    def __init__(s,g,modo,r): s.g=g; s.m=modo; s.r=r; s.plan=None; s.n=0; s.car=None; s.est=dict(escenas=set(),paradas=set(),caidas=0,detenciones=0,viajes=0,pausas=0,cambios=0,mision=0); s.ant=(0,0,0); s.quiere=0
    def pal(s,x=127,y=127,b0=0,b1=0):      # mueve al jugador 1 con lo que tenga
        g=s.g
        if s.m!='teclado': g.joy(x,y); g.c(f'btn 0 {b0}',f'btn 1 {b1}'); return
        k=0x20 if b1 else 0x5A if b0 and s.n%2 else 0x0B if y<70 else 0x0A if y>200 else 0x15 if x>176 else 8 if x<80 else 0; g.c(f'hold {k:x}')
    def dos(s,coche):                      # el segundo jugador, con el teclado
        if s.m=='dos' and s.n%5==0: s.g.c(f'hold {s.r.choice((0x15,8,0x5A,0x20,0) if coche else (0x15,0x15,8,0x5A,0x5A,0x0B,0x20,0)):x}')
    def suelta(s): s.g.joy(255 if s.m=='teclado' else 127,255 if s.m=='teclado' else 127); s.g.c('btn 0 0','btn 1 0','hold 0')
    def apie(s):
        g,r=s.g,s.r; v=lambda n:g.pk(n); x=g.w('nx'); x=x if x<40000 else 0; s.car=None; b=0
        if not s.plan or s.plan[1]<=0: s.plan=[r.choice(('azar','pelea','coche','coche','derecha','izquierda','sube','quieto')),r.randrange(20,110)]; s.d=r.choice((0,255))
        p=s.plan[0]; s.plan[1]-=1; gx=g.w('gx'); gx=gx if gx<40000 else 0; hay=v('gon') and v('gmode')<4; bl=v(g.L['blf']+2)
        X=127; Y=127; b0=b1=0
        if p=='azar': X=r.choice((0,127,255)); Y=r.choice((0,127,127,127,255)); b0=r.random()<.3; b1=r.random()<.1
        elif p=='pelea':
            if hay:
                d=gx>x
                if v('face')==(1 if d else 0): X=255 if d else 0
                else: b0=s.n%3==0 or v('arm')==1; X=127
                if bl and r.random()<.5: Y=0
            else: X=s.d
        elif p=='coche':
            c=2*pruebas.fichas()[v('scn')][10]      # el coche de esta pantalla; si no hay, a otra
            if not c: X=s.d
            else: X=255 if x<c-10 else 0 if x>c+10 else 127; b1=X==127 and s.n%6<2
        elif p=='derecha': X=255; Y=0 if s.n%23==0 else 127
        elif p=='izquierda': X=0; Y=0 if s.n%19==0 else 127
        elif p=='sube': X=r.choice((0,255,127)) if s.n%9==0 else 127; Y=0 if s.n%14<2 else 127; b1=s.n%50>8
        s.pal(X,Y,int(b0),int(b1)); s.dos(0); g.fl(1 if p=='pelea' else 2)
    def alvolante(s):
        g,r=s.g,s.r
        if s.car is None: s.car=conductores.C(g,r.choice(('medio','torpe','ladron','experto','machaca','zigzag','prudente')),r,s.m=='teclado'); s.car.hw=60; s.quiere=r.randrange(60,900); s.est['viajes']+=1
        if s.quiere>0:
            s.quiere-=1; v=s.car.paso()
            if v('rob') and not s.ant[2]: s.est['cambios']+=1
            s.ant=(*s.ant[:2],v('rob')); s.dos(1)
        else:                               # frena y se baja
            s.suelta(); s.pal(127,255); s.dos(1); g.fl(1)
            if g.pk('spd')<12: s.suelta(); s.pal(127,127,0,1); g.fl(2); s.suelta(); g.fl(2); s.est['paradas'].add(g.pk('scn')); s.frena=getattr(s,'frena',0)+1; s.quiere=s.r.randrange(30,300) if s.frena%8==0 else 0       # (el paso puede no dejar bajar ahi: a seguir)
    def paso(s):
        g=s.g; s.n+=1
        if s.r.random()<.002: s.suelta(); g.c('key %x'%s.r.choice((0x4D,0x52,0x52))); g.fl(1)        # M y R
        if s.r.random()<.001:                                                                      # pausa
            s.suelta(); g.fl(2); g.c('hold 1b','run 6','hold 0','run 40'); a=g.regs()[1]; g.c('run 20'); b=g.regs()[1]; s.est['pausas']+=a==b; g.c('hold 1b','run 6','hold 0','run 20')
        (s.alvolante if g.pk('fmode') else s.apie)()
def limites(g):
    v=lambda n,k=1:g.pk(n,k); assert v('mhec')<=15 and v('scn')<33 and v('sig')<=5 and v('mrep')<=4 and max(v('cash',4))<10,('imposible',v('mhec'),v('scn'),v('sig'),v('mrep'),v('cash',4))
    for n in ('hp','hp2'): h,a,b,p=v(n,4); assert h<=6 and a<=2 and b<=90 and p<=60,(n,h,a,b,p)
    if v('fmode'): assert v('spd')<=70 and v('tipoc')<4 and v('dis')<6 and v('seg')<48 and v('hits')<=12,('imposible',v('spd'),v('tipoc'),v('dis'),v('seg'),v('hits'))
def recorta(g,h):   # el codigo que mueve el coche (coche.s, gentr) mide segun el modelo: lo de detras son restos del coche anterior
    c=h.get('codigo del coche') and g.pk(0xB800,2048)
    if c is None: return h
    o=[]
    for i in (0,1024):
        n=0; a=i
        while n<2: n+=c[i]==0x60; i+={0x9C:3,0x8D:3,0xA9:2,0x60:1}[c[i]]
        o+=c[a:i]
    h['codigo del coche']=o; return h
def almacen(g):
    import almacen as A; m=g.mem()
    for i,(a,b) in enumerate(A.bloques()): assert m[a:a+len(b)]==b,('almacen pisado',i)
def operandos():     # posiciones de la auxiliar de a pie que el compositor de pantallas se escribe a si mismo (operandos e instrucciones): cambian con la pantalla
    import re,turnos; q={(n,int(k or 0)) for n,k in re.findall(r'^[^;\n]*st[axyz] (@?\w+)(?:\+([12]))?\s*(?:;|$)',open('src/escenas.s').read()+open('src/adornos.s').read(),re.M)}
    D=turnos.lee('build/main.dbg'); S={x['id'] for x in D['seg'] if x['name'] in ('AUXD','AUXPIE')}; return {int(x['val'],16)+k-0x3900 for x in D['sym'] if x.get('type')=='lab' and x.get('seg') in S for n,k in q if x['name']==n}
OPE=operandos()
def fijas(g):
    h=pruebas.firme(g)
    if g.pk('turno')==1:
        b=bytearray(h['auxiliar'])
        for a in OPE:
            if a<len(b): b[a]=0
        h['auxiliar']=bytes(b)
    return h
def partida(modo,minutos,sem,sale=True):
    r=random.Random(sem*7919+len(modo)); g=G(); f0=f'build/t/mh{modo}{sem}.ppm'
    if modo=='teclado': g.joy(255,255)
    g.c('run 600'); p0=portada(g,f0); g.close(); g=G()
    if modo=='teclado': g.joy(255,255)
    g.boot(two=modo=='dos',jason=bool(sem&1)); m=Mano(g,modo,r); t0,f,_,_=g.regs(); ref={}; pila=255; prox=t0; ult=(t0,f); s0=0; quieto=0; busc=0
    try:
        while 1:
            m.paso(); t,f,pc,s=g.regs()
            if (t-t0)/CLK>minutos*60: break
            pila=min(pila,s); quieto=max(quieto,(t-ult[0])/CLK) if f==ult[1] else quieto
            if f!=ult[1]: ult=(t,f)
            assert (t-ult[0])/CLK<8,('cuelgue',hex(pc)); m.est['mision']=max(m.est['mision'],g.pk('mhec')); busc=max(busc,g.pk('sig'))
            if not g.pk('fmode'): m.est['escenas'].add(g.pk('scn'))
            if t>prox:
                prox=t+12*CLK; m.suelta(); g.c('flips 2 600'); limites(g);      # (justo entre dos fotogramas, no a mitad de una carga)
                q=(g.pk('turno'),g.pk('tipoc')*(g.pk('turno')==2)); assert s>=0xD0,('pila',hex(s)); c=pruebas.codigo(g); assert not c,c[:4]; h=recorta(g,fijas(g)); pruebas.compara(ref.setdefault(q,h),h,(modo,sem,round((t-t0)/CLK)))
        almacen(g); m.suelta(); g.fl(2); assert pila>=0xC0,hex(pila)
        if modo=='teclado': g.joy(255,255)
        ok=None
        if sale:
            for _ in range(4):               # a la portada
                g.c('hold 1b','run 6','hold 0','run 60','key 51','run 700')
                if 0x2000<=g.regs()[2]<0x4000 or g.pk(0x2000,64)==list(open('build/title.bin','rb').read(64)): break
            x=open('build/title.bin','rb').read(); assert g.pk(0x2000,len(x))==list(x),'codigo de la portada'
            assert portada(g,f0)==p0,('la portada no es igual',f0); ok='portada exacta'
        o=f'{modo} {sem}: {(g.regs()[0]-t0)/CLK/60:.1f} min, {f} fotogramas, pila ${pila:02X}, misiones {m.est["mision"]}, busqueda {busc}, escenas {len(m.est["escenas"])}, viajes {m.est["viajes"]}, paradas {len(m.est["paradas"])}, coches robados en marcha {m.est["cambios"]}, pausas {m.est["pausas"]}, imagen quieta {quieto:.1f} s como mucho; {ok}'
    except (AssertionError,RuntimeError,LookupError) as e: o=f'FALLO {modo} {sem}: {type(e).__name__} {str(e)[:400]}'
    finally: g.close(); os.path.exists(f0) and os.remove(f0)
    return o
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    A=sys.argv[1:]+['']*4; M=[A[0]] if A[0] and A[0]!='todos' else ['palanca','teclado','dos']; mi=float(A[1] or 10); s=int(A[2] or 0); k=int(A[3] or 1); mal=0
    with ThreadPoolExecutor(int(os.environ.get('J',2))) as ex:
        for o in ex.map(lambda a:partida(*a),[(m,mi,i) for i in range(s,s+k) for m in M]): print(o,flush=True); mal+=o.startswith('FALLO')
    print('TODO BIEN' if not mal else f'{mal} FALLOS'); sys.exit(mal>0)
