# Compilador de escenas: convierte los guiones de tools/escenas/*.py en los bytes que dibuja src/escenas.s.
# Manual para dibujantes: docs/ESCENAS.md. Para ver el resultado: tools/ver_escenas.py.
# Uso: escenas.py            compila y escribe build/escenas_datos.inc (lo llama tools/assets.py), con el resumen de tamanos
# Coordenadas en puntos de pantalla: x 0-279, y 0-159. En las pantallas las X van de 2 en 2 (se redondean); en las piezas, no.
import sys,os,json,glob,importlib.util
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import font
from idioma import T
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(AQUI)
# --- el plano (docs/DISENO.md) ---
IDS='CEN1 CEN2 CEN3 CEN4 CEN5 CEN6 RADIO PLA1 PLA2 PLA3 PLA4 CLUB DESP PUE1 PUE2 PUE3 NAVE BARCO HAB1 HAB2 HAB3 HAB4 ARMAS AER1 AER2 PAN1 PAN2 FAR1 FAR2 FAR3 FAR4 YATE SALON'.split()
CALLES=['CEN4 CEN1 CEN2 CEN3 CEN6','PLA1 PLA2 PLA3 PLA4','PUE1 PUE2 PUE3','HAB1 HAB2 HAB3 HAB4','AER1 AER2','PAN1 PAN2','FAR1 FAR2 FAR3 FAR4']
PUERTAS=[('CEN1','RADIO'),('PLA2','CLUB'),('CLUB','DESP'),('PUE2','BARCO'),('PUE3','NAVE'),('HAB2','ARMAS'),('FAR2','YATE'),('FAR4','SALON')]
ARRIBA={'CEN4':'CEN5'}
INTERIORES='RADIO CLUB DESP NAVE ARMAS SALON'.split()
SERVICIOS={'ARMERIA':0x80,'TALLER':0x81,'BAILAR':0x82,'CONTACTO':0x83}
ALTURAS=(148,120,92,64)
NOCHE,TARDE,DIA=1,2,4
# --- tramas: 0-8 grises (0 negro, 8 blanco), 9-29 dibujos de 8x8 (se declaran con "trama"), 30 la actual, 31 ventana al azar ---
NEGRO,GRIS1,GRIS2,GRIS3,GRIS4,GRIS5,GRIS6,GRIS7,BLANCO=range(9); ACTUAL,LUZ=30,31
# --- bordes de rectangulos, discos y poligonos ---
FILO,CONTORNO,FILO_CONTORNO=1,2,3
# --- plumas ---
BLANCA,NEGRA,CON_SOMBRA,DOBLE_CON_SOMBRA,DOBLE,GOMA3,GOMA4,NEGRA2=range(8)
# --- estilos de texto y de dibujos ---
LISO,TINTA,RECORTADO,NEON=range(4)
class Mal(Exception): pass
def exige(c,*m):
    if not c: raise Mal(' '.join(map(str,([_g[-1].nombre+':'] if _g else [])+list(m))))
_g=[]                                   # guion que se esta escribiendo
class Guion:
    def __init__(s,nombre,fino): s.nombre=nombre; s.fino=fino; s.o=[]; s.t=None; s.plat=[]; s.hue=[]; s.pue=[]; s.pos=None; s.auto=None
    def pon(s,*b): s.o.append(list(b))
def G():
    if not _g: raise Mal('orden fuera de una pantalla o de una pieza')
    return _g[-1]
def _b(v,n,a=0,z=255): v=int(round(v)); exige(a<=v<=z,n,'fuera de margen:',v,f'({a}..{z})'); return v&255
def _x(v):
    g=G(); v=int(round(v)); u=v if g.fino else v>>1
    exige(-56<=u<200,'x fuera de margen:',v); return u&255
def _w(v):
    g=G(); u=int(round(v)) if g.fino else max(1,int(round(v/2))); exige(1<=u<=255,'ancho fuera de margen:',v); return u
def _y(v): v=int(round(v)); exige(-128<=v<=175,'y fuera de margen:',v); return v&255
def _tr(t):
    if isinstance(t,Trama): t.usada=True; return t
    exige(0<=t<32,'trama',t); return t
class Trama:
    todas={}
    def __init__(s,nombre,filas):
        s.nombre=nombre; f=filas.split() if isinstance(filas,str) else filas; assert len(f) in (1,2,4,8) and all(len(q) in (1,2,4,8) for q in f),nombre
        f=[(q*8)[:8] for q in list(f)*(8//len(f))]; s.b=[sum((c in '#1')<<i for i,c in enumerate(q)) for q in f]; s.usada=False; s.id=None; Trama.todas[nombre]=s
trama=Trama
def tinta(t):
    "elige la trama actual (1 byte; no gasta si ya lo era)"
    g=G(); t=_tr(t)
    if t==ACTUAL: exige(g.t is None,'ACTUAL es la trama que habia al llamar a la pieza: usala antes de elegir otra'); return
    if g.t is not t and g.t!=t: g.pon(('trama',t)); g.t=t
def rect(x,y,w,h,t=None,borde=0):
    if t is not None: tinta(t)
    G().pon(0xC0|borde,_x(x),_y(y),_w(w),_b(h,'alto',1))
def disco(x,y,rx,ry=None,t=None,borde=0):
    if t is not None: tinta(t)
    G().pon(0xC4|borde,_x(x),_y(y),_b(rx,'radio',1,120),_b(ry or rx,'radio',1,80))
def poligono(p,t=None,borde=0):
    "figura convexa; ningun vertice a mas de 126 puntos del primero"
    if t is not None: tinta(t)
    exige(3<=len(p)<=12,'poligono de',len(p),'vertices'); exige(all(abs(q[0]-p[0][0])<=126 for q in p),'poligono demasiado ancho: parte la figura o empieza por el centro')
    G().pon(0xC8|borde,len(p),*[v for q in p for v in (_x(q[0]),_y(q[1]))])
def linea(x0,y0,x1,y1,pluma=BLANCA): exige(abs(x1-x0)<=250,'linea demasiado ancha'); G().pon(0xD0|pluma,_x(x0),_y(y0),_x(x1),_y(y1))
def polilinea(p,pluma=BLANCA):
    if len(p)==2: return linea(*p[0],*p[1],pluma)
    G().pon(0xD8|pluma,len(p),*[v for q in p for v in (_x(q[0]),_y(q[1]))])
def ancho_texto(s,ancho=1,ancha=False): return len(s)*(6*ancho+(ancho if ancha else 0))-ancho-(ancho if ancha else 0)
def texto(s,x,y,estilo=LISO,ancho=1,alto=1,vertical=False,ancha=False,en=None):
    "en=(x0,w): lo centra en ese tramo (y no hace caso de x)"
    t=T(s); d=len(s)-len(t)                    # traducido, centrado en el sitio que ocupa en espanol
    if vertical: y+=4*alto*d
    elif not en: x+=(ancho_texto(s,ancho,ancha)-ancho_texto(t,ancho,ancha))//2
    s=t; w=5*ancho if vertical else ancho_texto(s,ancho,ancha)
    if en: x=en[0]+(en[1]-w+1)//2
    if not G().fino: exige(0<=x and x+w<=280,'el texto no cabe:',s,x,w); exige(0<=y and y+(8*alto*len(s) if vertical else 7*alto)<=160,'el texto no cabe:',s)
    c=font.enc(s); G().pon(0xE9,estilo|(ancho-1)<<2|(alto-1)<<4|vertical<<6|ancha<<7,_x(x),_y(y),*c[:-1],c[-1]|128)
def cielo(h,x=0,w=280,y=0):
    "degradado segun la hora hasta la fila h-1. x, w, y: para pintar solo el trozo que se ve (el degradado no cambia)"
    exige(0<=y<h<=160,'cielo de la fila',y,'a la',h); G().pon(0xEA,_x(x),y,_w(w),_b(h-y,'alto',1,160))
def ciudad(x,y,w,alto):
    "torres al azar (cambian con semilla()): y = base, alto = la mas alta. x multiplo de 8: ahi casan las luces"
    exige(not G().fino,'ciudad solo en pantallas'); exige(x%8==0,'ciudad: x tiene que ser multiplo de 8 y es',x); G().pon(0xEB,_x(x),_y(y),_w(w),_b(alto,'alto',5,150))
def mar(y,h,reflejo=None): G().pon(0xEC,_y(y),_b(h,'alto',1,160),99 if reflejo is None else _b(reflejo//7,'reflejo',0,39))
def semilla(n): G().pon(0xED,_b(n,'semilla'))
def grueso(): exige(not G().o,'grueso() va lo primero en la pieza'); G().pon(0xEE); G().fino=False
class si:
    "with si(NOCHE,TARDE): ordenes que solo se dibujan a esas horas (2 bytes)"
    def __init__(s,*h): s.m=sum(set(h))
    def __enter__(s): g=G(); s.o=g.o; g.o=[]; s.t=g.t; g.t=None
    def __exit__(s,*e):
        if e[0]: return
        g=G(); d=g.o; g.o=s.o; exige(d,'bloque si vacio'); g.pon(0xE0|s.m,('largo',d)); g.o+=d; g.t=None
class repite:
    "with repite(nx,ny,dx,dy): UNA orden, repetida en rejilla (4 bytes). Con ny=1, dy tambien cuenta a cada paso: sale en diagonal"
    def __init__(s,nx,ny=1,dx=0,dy=0): s.a=(nx,ny,dx,dy)
    def __enter__(s): g=G(); s.o=g.o; g.o=[]
    def __exit__(s,*e):
        if e[0]: return
        g=G(); d=g.o; g.o=s.o; nx,ny,dx,dy=s.a
        while d and isinstance(d[0][0],tuple) and d[0][0][0]=='trama': g.o.append(d.pop(0))
        exige(len(d)==1,'repite solo admite una orden: mete las demas en una pieza'); exige(1<=nx<=16 and 1<=ny<=16,'repite',nx,ny); g.pon(0xE8,nx-1|(ny-1)<<4,_x(dx),_y(dy)); g.o+=d
class Pieza:
    todas={}
    def __init__(s,f): s.f=f; s.nombre=f.__name__; s.g=None; s.id=None; s.__doc__=f.__doc__; assert s.nombre not in Pieza.todas,('pieza repetida',s.nombre); Pieza.todas[s.nombre]=s
    def compila(s):
        if s.g is None:
            s.g=Guion('pieza '+s.nombre,True); _g.append(s.g)
            try: s.f()
            finally: _g.pop()
        return s
    def __call__(s,x,y,espejo=False): s.compila(); G().pon(('pieza',s,espejo),_x(x),_y(y))
pieza=Pieza
def H(n=0): return ('H',n)              # en un mueble: medida contada desde su alto
def _cota(v): v=192+v[1] if isinstance(v,tuple) else 32+v; assert 0<=v<256,('cota de mueble',v); return v
class Mueble:
    todos={}
    def __init__(s,nombre,franjas,alto=None):   # franjas: (trama, borde, metida izquierda, metida derecha, y, alto)
        s.nombre=nombre; s.alto=alto; s.f=franjas; s.id=None; assert nombre not in Mueble.todos,nombre; Mueble.todos[nombre]=s
        assert all(-8<=a<=7 and -8<=b<=7 for _,_,a,b,_,_ in franjas),nombre
    def __call__(s,x,y,w,h=None,plataforma=False,hueco=False):
        g=G(); h=h or s.alto; exige(h,'falta el alto del mueble',s.nombre)
        for t,*_ in s.f: _tr(t)
        if plataforma or hueco:
            exige(not g.fino,'plataformas y huecos solo se declaran en la pantalla'); g.pon(0xEF if plataforma else 0xF0)
            (g.plat if plataforma else g.hue).append((y,x//2*2,x//2*2+_w(w)*2))
        g.pon(('mueble',s),_x(x),_y(y),_w(w),_b(h,'alto',1))
mueble=Mueble
class Mapa:
    todos={}
    def __init__(s,nombre,filas):       # filas de texto: '#' = punto encendido
        f=filas.strip('\n').split('\n') if isinstance(filas,str) else list(filas); w=max(map(len,f)); s.w=(w+6)//7; s.h=len(f); s.nombre=nombre; s.id=None; assert s.w<=7,(nombre,'mas de 49 puntos de ancho')
        f=[q.ljust(s.w*7) for q in f]; s.b=[s.w,s.h]+[sum((q[c*7+k] in '#1')<<k for k in range(7)) for q in f for c in range(s.w)]; assert nombre not in Mapa.todos,nombre; Mapa.todos[nombre]=s
    def __call__(s,x,y,estilo=RECORTADO): G().pon(0xCC|estilo,('mapa',s),_x(x),_y(y))
mapa=Mapa
TIPOS=('deportivo','taxi','furgoneta','patrulla')
def coche(tipo,x):
    "coche aparcado: x = centro. Queda apuntado en la ficha"
    g=G(); exige(not g.fino,'coche solo en la pantalla'); g.pon(0xF4+TIPOS.index(tipo),_x(x)); g.auto=(x//2,TIPOS.index(tipo))
    for t in TIPOS: Pieza.todas[t].compila()
def puerta(x,destino,y=148):
    "puerta: x = centro del umbral. Solo apunta la ficha; el dibujo va aparte"
    g=G(); d=SERVICIOS[destino] if destino in SERVICIOS else IDS.index(destino); exige(len(g.pue)<2,'solo caben dos puertas'); g.pue.append((x//2,y,d)); g.pon(0xF1,_x(x),_y(y),d)
def puestos(enemigos=(),cajas=()):
    "hasta 3 enemigos y 3 cajas: (x, y); la x se redondea a 8 puntos"
    g=G(); exige(len(enemigos)<=3 and len(cajas)<=3,'demasiados puestos'); b=[]; g.pos=[]
    for l in (enemigos,cajas):
        for i in range(3):
            if i<len(l): x,y=l[i]; exige(y in ALTURAS and 8<=x<=272,'puesto',x,y); q=int(round(x/8)); b.append(q<<2|ALTURAS.index(y)); g.pos.append((q*4,y))
            else: b.append(0); g.pos.append((0,0))
    g.pon(0xF2,*b)
class Escena:
    todas={}
    def __init__(s,id,f,**k): s.id=id; s.f=f; s.k=k; s.n=IDS.index(id); assert id not in Escena.todas,('pantalla repetida',id); Escena.todas[id]=s
    def compila(s):
        k=dict(s.k); s.g=g=Guion(s.id,False); v={q:(None,None) for q in IDS}
        for c in CALLES:
            c=c.split()
            for i,q in enumerate(c): v[q]=(c[i-1] if i else None,c[i+1] if i+1<len(c) else None)
        num=lambda q: 255 if q is None else IDS.index(q)
        s.vec=[num(k.pop('izq',v[s.id][0])),num(k.pop('der',v[s.id][1])),num(k.pop('arriba',ARRIBA.get(s.id)))]
        ban=(1 if s.id in INTERIORES else 0)|(2 if k.pop('agua',False) else 0)|(4 if k.pop('ronda',False) else 0)
        nom=k.pop('nombre'); exige(len(nom)<=24,'nombre demasiado largo'); 
        if nom not in NOMBRES: NOMBRES.append(nom)
        con=k.pop('contacto',0); exige(not k,'no conozco',list(k)); s.cab=[ban,*s.vec,NOMBRES.index(nom),con//2]; s.nom=nom
        _g.append(g)
        try: s.f(); s.reglas()
        finally: _g.pop()
        return s
    def reglas(s):                      # lo que no debe pasar en el plano
        g=s.g; P=[(148,0,280)]
        for y,a,b in g.hue:
            exige(b-a<=40,'hueco de',b-a,'puntos: el salto llega a 40'); P=[r for p in P for r in ([(148,p[1],a),(148,b,p[2])] if p[1]<=a and b<=p[2] else [p])]
        P=[p for p in P if p[2]-p[1]>=10]; todo=P+g.plat
        exige(len(g.plat)<=6,'mas de 6 plataformas'); exige(len(g.hue)<=2,'mas de 2 huecos')
        for y,a,b in g.plat:
            exige(y in ALTURAS[1:],'plataforma a y =',y,'(solo 120, 92 y 64)'); exige(b-a>=14,'plataforma de solo',b-a,'puntos')
            exige(any(q in (y+28,y) and (q,c,d)!=(y,a,b) and c<=b+40 and d>=a-40 for q,c,d in todo),'no se llega a la plataforma',(y,a,b))
        s._alturas(g,0)
        for x,y,d in g.pue:
            exige(any(q==y and a<=2*x<=b for q,a,b in todo),'puerta en el aire:',2*x,y)
            if d<128: exige((s.id,IDS[d]) in PUERTAS or (IDS[d],s.id) in PUERTAS,'esa puerta no esta en el plano:',IDS[d])
        for x,y in g.pos or []: exige(x==0 or any(q==y and a<=2*x<=b for q,a,b in todo),'puesto en el aire:',2*x,y)
        if g.auto: exige(52<=2*g.auto[0]<=228,'el coche no cabe'); exige(not any(a<2*g.auto[0]+52 and b>2*g.auto[0]-52 for _,a,b in g.hue),'coche sobre un hueco')
        faltan=[b if a==s.id else a for a,b in PUERTAS if s.id in (a,b)]; faltan=[q for q in faltan if IDS.index(q) not in [d for _,_,d in g.pue]]; exige(not faltan,'falta la puerta a',faltan)
    def _alturas(s,g,oy,rep=(0,)):      # lineas y poligonos no se recortan por arriba, ni las lineas por abajo
        veces=rep
        for o in g.o:
            v=o[0]; donde=f'{s.id}'+('' if g is s.g else f', {g.nombre}')
            if v==0xE8: n,ny,dy=(o[1]&15)+1,(o[1]>>4)+1,(o[3]^128)-128; veces=[r+k*dy for r in rep for k in range(ny if ny>1 else n)]; continue
            for r in veces:
                if isinstance(v,tuple) and v[0]=='pieza': s._alturas(v[1].g,oy+r+o[2])
                elif isinstance(v,int) and (0xC8<=v<0xCC or 0xD0<=v<0xE0):
                    p=o[2:] if v<0xD0 or v>=0xD8 else o[1:]; q=[(oy+r+y)&255 for y in p[1::2]]; q=[y-256*(y>=200) for y in q]
                    if min(q)<0: raise Mal(f'{donde}: linea o poligono que pasa de la fila 0 por arriba ({min(q)})')
                    if v>=0xD0 and max(q)>158: raise Mal(f'{donde}: linea por debajo de la fila 158 ({max(q)})')
            veces=rep
    def ficha(s):                       # los 48 bytes que tiene que escribir el Apple
        g=s.g; f=[0]*48; f[0:4]=s.cab[:4]; f[47],f[46]=s.cab[4:6]; f[6]=f[9]=255
        for i,p in enumerate(g.pue): f[4+3*i:7+3*i]=p
        if g.auto: f[10:12]=g.auto
        for i,(y,a,b) in enumerate(g.hue): f[12+2*i:14+2*i]=[a//2,b//2]
        for i,(y,a,b) in enumerate(g.plat): f[16+3*i:19+3*i]=[y,max(0,a//2),b//2]
        for i,(x,y) in enumerate(g.pos or []): f[34+2*i:36+2*i]=[x,y]
        return f
NOMBRES=[]
def escena(id,**k): return lambda f: Escena(id,f,**k)
LIMITE=8040   # lo que queda en $3900-$5FFF quitando el dibujo de los personajes (1625) y el combate (unos 320)
class Compilado: pass
def carga():
    for q in ['comun']+sorted((os.path.basename(f)[:-3] for f in glob.glob(AQUI+'/escenas/*.py') if not f.endswith('comun.py')),key=lambda q:(not q.startswith('piezas'),q)):   # piezas_*.py, antes que los distritos
        e=importlib.util.spec_from_file_location('esc_'+q,f'{AQUI}/escenas/{q}.py'); m=importlib.util.module_from_spec(e); sys.modules['esc_'+q]=m; e.loader.exec_module(m)
def compila(solo=None):
    "devuelve los datos: tablas, piezas, tramas, dibujos y guiones ya numerados"
    if not Pieza.todas: carga()
    C=Compilado(); C.esc=[]
    for t in TIPOS: Pieza.todas[t].compila()
    for i in IDS:
        if i in Escena.todas: C.esc.append(Escena.todas[i].compila())
    # solo entra lo que se usa, en orden de aparicion
    C.pie=[Pieza.todas[t] for t in TIPOS]; C.mue=[Mueble.todos[f'torre{i}'] for i in range(4)]; C.map=[]; C.tra=[]; visto=set()
    def anda(g):
        for o in g.o:
            for v in o:
                if not isinstance(v,tuple) or v[0]=='largo': continue
                k,q=v[0],v[1]; l={'pieza':C.pie,'mueble':C.mue,'mapa':C.map}.get(k)
                if k=='trama':
                    if isinstance(q,Trama) and q not in C.tra: C.tra.append(q)
                    continue
                if q not in l: l.append(q)
                if k=='mueble':
                    for t,*_ in q.f:
                        if isinstance(t,Trama) and t not in C.tra: C.tra.append(t)
                if k=='pieza' and q not in visto: visto.add(q); anda(q.g)
    for p in list(C.pie): visto.add(p); anda(p.g)
    for m in C.mue: C.tra+=[t for t,*_ in m.f if isinstance(t,Trama) and t not in C.tra]
    for e in C.esc: anda(e.g)
    enm=[t for m in C.mue for t,*_ in m.f]; C.tra.sort(key=lambda t: t not in enm)      # las de los muebles, con los numeros bajos: en su byte solo caben 21
    if sum(t in enm for t in C.tra)>21: raise Mal('demasiadas tramas distintas en los muebles (tope: 21)')
    for l,a,n,q in ((C.pie,1,63,'piezas'),(C.mue,0,32,'muebles'),(C.map,0,128,'dibujos'),(C.tra,9,120,'tramas')):
        if len(l)>n: raise Mal(f'demasiadas {q}: {len(l)} de {n}')
        for i,x in enumerate(l): x.id=i+a
    for t in C.tra: t.id+=2*(t.id>29)       # 30 y 31 son ACTUAL y LUZ; de 32 en adelante, la orden gasta 2 bytes
    nt=lambda t: t.id if isinstance(t,Trama) else t
    def cod(o):
        b=[]
        for v in o:
            if not isinstance(v,tuple): b.append(v); continue
            k,q=v[0],v[1]
            if k=='trama': b+=[0xA0|nt(q)] if nt(q)<32 else [0xF3,nt(q)]
            elif k=='largo':
                n=sum(len(cod(x)) for x in q)
                if n>255: raise Mal(f'bloque si de {n} bytes (tope: 255)')
                b.append(n)
            else: b.append(q.id|(0x40 if v[2] else 0) if k=='pieza' else 0x80|q.id if k=='mueble' else q.id)
        return b
    C.cod=cod
    def by(g): return [v for o in g.o for v in cod(o)]+[0]
    C.bp=[by(p.g) for p in C.pie]; C.be=[e.cab+by(e.g) for e in C.esc]
    for e,b in zip(C.esc,C.be):
        if len(b)>250: raise Mal(f'{e.id}: el guion ocupa {len(b)} bytes y el tope es 250')      # el juego le suma numero, largo y la orden del coche propio (GUIMAX, src/mundo.s)
    C.bm=[[v for i,(t,bo,a,z,y,h) in enumerate(m.f) for v in (nt(t)|bo<<5|(128 if i==len(m.f)-1 else 0),(a&15)<<4|z&15,_cota(y),_cota(h))] for m in C.mue]
    C.bt=[t.b for t in C.tra]; C.bd=[m.b for m in C.map]
    C.tam=dict(guiones=sum(map(len,C.be)),piezas=sum(map(len,C.bp)),muebles=sum(map(len,C.bm)),tramas=8*len(C.bt),dibujos=sum(map(len,C.bd)),tablas=2*(len(C.be)+len(C.bp)+len(C.bm)+len(C.bd))+1)
    return C
def emite(C,f,ids=None):
    'escribe los datos para src/escenas.s: todas las piezas, y los guiones de ids (todos, si no se dice)'
    o=open(f,'w'); o.write('; generado por tools/escenas.py\nP_COCHE=1\n')
    by=lambda n,b: o.write(n+':\n'+''.join(' .byte '+','.join('$%02X'%v for v in b[i:i+16])+'\n' for i in range(0,len(b),16)))
    for n,l,p in (('pie_t',C.bp,'pz'),('mue_t',C.bm,'mu'),('map_t',C.bd,'mp')):
        o.write(f'{n}:'+(' .addr '+','.join(f'{p}{i}' for i in range(len(l))) if l else '')+'\n')
        for i,b in enumerate(l): by(f'{p}{i}',b)
    by('tra_d',[v for b in C.bt for v in b] or [0])
    o.write('guiones:\n')               # siempre lo ultimo: asi se puede cambiar por los de otro distrito sin mover nada mas
    for i,(e,b) in enumerate(zip(C.esc,C.be)):
        if not ids or e.id in ids: o.write(f' .byte {e.n},{len(b)} ; {e.id}\n'); by(f'gu{i}',b)
    o.write(' .byte $FF\n'); o.close()
def lista(C,ids): return bytes(v for e,b in zip(C.esc,C.be) if e.id in ids for v in (e.n,len(b),*b))+b'\xff'
DISTRITOS=dict(CEN='CEN1 CEN2 CEN3 CEN4 CEN5 CEN6 RADIO',PLA='PLA1 PLA2 PLA3 PLA4 CLUB DESP',PUE='PUE1 PUE2 PUE3 NAVE BARCO',HAB='HAB1 HAB2 HAB3 HAB4 ARMAS',AER='AER1 AER2 PAN1 PAN2',FAR='FAR1 FAR2 FAR3 FAR4 YATE SALON')
EN_JUEGO='CEN1 PUE1 NAVE FAR1'.split()   # los guiones que el juego lleva residentes: los de splano (src/foot.s). Al cargar por distritos, los del primero
def nombres_inc(f):                     # nombres de las calles, para quien los quiera escribir en pantalla
    with open(f,'w') as o:
        for i,n in enumerate(NOMBRES): o.write(f'nom{i}: .byte '+','.join(map(str,font.enc(n)+[255]))+f' ; {n}\n')
        o.write('.define NOML '+','.join(f'nom{i}' for i in range(len(NOMBRES)))+'\n')
def resumen(C,detalle=False):
    if detalle:
        for e,b in zip(C.esc,C.be): print(f'  {e.id:6s} {len(b):4d} bytes  {e.nom}')
        print('  piezas:',' '.join(f'{p.nombre}={len(b)}' for p,b in zip(C.pie,C.bp))); print('  muebles:',' '.join(f'{p.nombre}={len(b)}' for p,b in zip(C.mue,C.bm)))
        print('  dibujos:',' '.join(f'{p.nombre}={len(b)}' for p,b in zip(C.map,C.bd))); print('  tramas:',' '.join(t.nombre for t in C.tra))
    t=sum(C.tam.values()); print(f'  escenas: {len(C.esc)} de 33 pantallas; '+', '.join(f'{k} {v}' for k,v in C.tam.items())+f'; {t} bytes de datos')
def main():
    os.makedirs(RAIZ+'/build',exist_ok=True)
    try: C=compila()
    except Mal as e: print('ESCENAS:',e); sys.exit(1)
    emite(C,RAIZ+'/build/escenas_datos.inc',[i for i in EN_JUEGO if any(e.id==i for e in C.esc)]); nombres_inc(RAIZ+'/build/escenas_nombres.inc')
    for d,l in DISTRITOS.items(): open(f'{RAIZ}/build/guiones_{d}.bin','wb').write(lista(C,l.split()))   # para cargarlos por distritos (docs/ESCENAS.md)
    json.dump({e.id:dict(n=e.n,bytes=len(b),ficha=e.ficha(),nombre=e.nom) for e,b in zip(C.esc,C.be)},open(RAIZ+'/build/escenas.json','w'))
    resumen(C,'-v' in sys.argv)
if __name__=='__main__': import escenas; escenas.main()
