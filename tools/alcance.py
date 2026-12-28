# Se llega a todo? Recorre las pantallas con la fisica del juego (updnora y findplat, src/foot.s) y lo repite JUGANDO en el emulador con la palanca.
# Uso: alcance.py            solo el calculo, en todas las pantallas
#      alcance.py juega [PANTALLA...]   ademas, lo juega: sube a cada caja, a cada puesto, al contacto y a cada puerta, y sale por cada lado
# Se queja si a algo no se llega, si de algun sitio al que se llega no se puede salir, o si el Apple no hace lo que dice el calculo.
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import escenas as E
from collections import deque
ACC=[(d,v) for v in (0,1) for d in (0,1,-1)]+[(0,-1)]     # direccion; 1 salta, -1 se descuelga
def suelo(f,x,p,y):
    "findplat: altura a la que se queda quien baja de p a y en la columna x, o None"
    t=x>>1
    for i in range(16,34,3):
        if not f[i]: break
        if p<=f[i]<=y and f[i+1]<=t<f[i+2]: return f[i]
    if any(f[i]<=t<f[i+1] for i in (12,14)): return None
    return 148 if p<=148<=y else None
def paso(f,e,a):
    "un fotograma: e = (x, y, velocidad, en el suelo)"
    x,y,v,g=e; d,s=a; x=min(269,max(10,x+5*d)); p=y
    if g:
        if s==1: g=0; v=-8
        elif s==-1 and y!=148: y+=1; g=0; v=1; p=y
        else:
            return (x,y,0,1) if suelo(f,x,y,y) is not None else (x,y,1,0)
    y+=v
    if v>=0:
        if v<9: v+=1
        q=suelo(f,x,p,y)
        return (x,y,v,0) if q is None else (x,q,0,1)
    v+=1
    return (x,42,0,0) if y<42 else (x,y,v,0)
def explora(f,ini):
    "todos los estados a los que se llega desde ini: {estado: (anterior, accion)}"
    P={e:None for e in ini}; c=deque(ini); caidas=set()
    while c:
        e=c.popleft()
        for a in ACC:
            n=paso(f,e,a)
            if n[1]>175: caidas.add(e); continue
            if n not in P: P[n]=(e,a); c.append(n)
    return P,caidas
def camino(f,e,meta):
    P={e:None}; c=deque([e])
    while c:
        e=c.popleft()
        if meta(e):
            r=[]
            while P[e]: e,a=P[e]; r.append(a)
            return r[::-1]
        for a in ACC:
            n=paso(f,e,a)
            if n[1]<=175 and n not in P: P[n]=(e,a); c.append(n)
def metas(f):
    "[(nombre, x, y, margen)] de todo lo que hay que poder pisar"
    r=[]
    for n,i0 in (('caja',40),('puesto',34)):
        for k in range(3):
            if f[i0+2*k]: r.append((f'{n} {k}',2*f[i0+2*k],f[i0+2*k+1],6))
    for i in (4,7):
        if f[i+2]!=255: r.append((f'puerta a {E.IDS[f[i+2]] if f[i+2]<128 else [k for k,v in E.SERVICIOS.items() if v==f[i+2]][0]}',2*f[i],f[i+1],8))
    if f[46]: r.append(('contacto',2*f[46],148,8))
    if f[10]: r.append(('coche',2*f[10],148,20))
    for k in range(16,34,3):
        if f[k]: r.append((f'plataforma {f[k]}',f[k+1]+f[k+2],f[k],max(4,(f[k+2]-f[k+1])-6)))
    if f[1]!=255: r.append(('salida izquierda',10,148,3))
    if f[2]!=255: r.append(('salida derecha',269,148,3))
    return r
def en(m): return lambda e: e[3] and e[1]==m[2] and abs(e[0]-m[1])<=m[3]
def salidas(f):
    s=[en(m) for m in metas(f) if m[0].startswith(('salida','puerta')) and not m[0].endswith(('ARMERIA','TALLER','BAILAR'))]
    if f[3]!=255: s.append(lambda e: e[3] and e[1]==64)
    return s
def entradas(f):
    r=[]
    if f[1]!=255: r.append((18,148,0,1))
    if f[2]!=255: r.append((262,148,0,1))
    for i in (4,7):
        if f[i+2]<128: r.append((2*f[i],f[i+1],0,1))
    if not r: r=[(18,148,0,1)]
    return r
def calcula(id,f):
    mal=[]
    for ini in entradas(f):
        P,c=explora(f,[ini])
        for m in metas(f):
            if not any(en(m)(e) for e in P): mal.append(f'entrando en {ini[:2]} no se llega a {m[0]} {m[1:3]}')
        S=salidas(f); R={}                                  # al reves: desde donde se puede salir
        for e in P:
            for a in ACC:
                n=paso(f,e,a)
                if n in P: R.setdefault(n,[]).append(e)
        c2=deque(e for e in P if any(s(e) for s in S)); V=set(c2)
        while c2:
            for q in R.get(c2.popleft(),[]):
                if q not in V: V.add(q); c2.append(q)
        q=[e for e in P if e[3] and e not in V]
        if q: mal.append(f'entrando en {ini[:2]}, {len(q)} sitios sin salida, p. ej. {q[0][:2]}')
    return mal
class Juego:
    def __init__(s):
        import ver_escenas as V, driver
        V.emulador(); s.C=E.compila(); s.g=driver.G(emu='build/tools/emu_e'); s.g.boot(); s.g.po('sig',0); s.V=V
    def pon(s,id,h=0):
        g=s.g; b=E.lista(s.C,[id]); L=g.L['guiones']
        for i,v in enumerate(b): g.c(f'pokeaux {L+i:x} {v:x}')
        g.po('splano',E.IDS.index(id)); g.po('shora',h); g.po('mis',0); g.po('sig',0); g.joy(); g.po('chg',0); g.fl(3)
        assert g.pk('escd',48)==E.Escena.todas[id].ficha(),(id,'ficha')
    def sitio(s,x,y): g=s.g; g.po2('nx',x); g.po('ny',y); g.po('ngr',1); g.po('vy',0)
    def estado(s): g=s.g; v=g.pk('nx',2); return (v[0]+256*v[1],g.pk('ny'),g.sg('vy'),1 if g.pk('ngr') else 0)
    def ve(s,f,m,lim=400):
        "juega hasta m con la palanca; devuelve (fotogramas, desvios) o None"
        g=s.g; meta=en(m); n=des=0; e=s.estado()
        while n<lim:
            if meta(e): g.joy(); return n,des
            r=camino(f,e,meta)
            if r is None: return None
            for d,v in r:
                g.joy(127+128*d if d>=0 else 0,127 if v==0 else 0 if v>0 else 255); g.fl(1); n+=1
                p=paso(f,e,(d,v)); e=s.estado()
                if e!=p: des+=1; break
        return None
def main():
    C=E.compila(); F={e.id:e.ficha() for e in C.esc}; mal=0; juega=sys.argv[1:2]==['juega']; ids=sys.argv[2:] or list(F); J=Juego() if juega else None; tot=0
    for id in ids:
        f=F[id]; M=metas(f); r=calcula(id,f)
        if juega:
            J.pon(id,E.IDS.index(id)%3 if id not in E.INTERIORES else 0); os.makedirs('build/alcance',exist_ok=True); nf=nd=0
            J.sitio(*entradas(f)[0][:2]); J.g.fl(2)
            for m in M:
                if m[0].startswith('salida'): continue
                q=J.ve(f,m)
                if q is None: r.append(f'jugando no se llega a {m[0]} {m[1:3]} (se queda en {J.estado()})'); J.sitio(*entradas(f)[0][:2]); J.g.fl(2)
                else:
                    nf+=q[0]; nd+=q[1]; tot+=1
                    if m[0][:2] in ('ca','pu') and m[2]<148: J.g.fl(2); J.g.shot(f'build/alcance/{id}-{m[0].replace(" ","_")}.ppm')
            for m in M:
                if m[0].startswith('salida'):
                    q=J.ve(f,m); r+=[] if q else [f'jugando no se sale: {m[0]}']
                    if q: nf+=q[0]; nd+=q[1]; tot+=1
        mal+=len(r); print(f'  {id:6s} {len(M):2d} sitios'+(f', {nf} fotogramas jugados, {nd} desvios del calculo' if juega else ''),'BIEN' if not r else 'MAL: '+'; '.join(r),flush=True)
    if J: J.g.close(); print(f'  {tot} sitios alcanzados jugando')
    print('TODO SE ALCANZA' if not mal else f'{mal} FALLOS'); sys.exit(mal>0)
if __name__=='__main__': main()
