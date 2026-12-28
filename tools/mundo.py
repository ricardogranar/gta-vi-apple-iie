# EL MUNDO COMO DATOS: mapa, tiendas, 15 misiones y encargos sin fin. Lo lee el motor de misiones en 65C02.
# El manual (semantica de cada paso, formato binario y guion completo) es docs/MISIONES.md.
#   mundo.py            compila, comprueba y escribe build/mundo.inc, build/mundo.bin y build/mundo.lst
#   mundo.py simula     juega todo con un jugador que solo sigue la linea de objetivo; tiempos y ritmo de cada mision
#   mundo.py aguanta    estropea cada paso de todas las maneras (morir, irse, perder el coche...) y comprueba que hay salida
#   mundo.py docs       reescribe en docs/MISIONES.md la parte que sale de los datos
#   mundo.py traza N    sucesos y linea de pantalla de la mision N, para comparar con el motor del Apple (JSON, uno por linea)
import sys,os,json,random,copy
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(AQUI); sys.path.insert(0,AQUI)
sys.modules.setdefault('mundo',sys.modules[__name__])   # guion.py importa este mismo modulo
import font
from idioma import T,INGLES
# ---------------------------------------------------------------- mapa (docs/DISENO.md)
IDS='CEN1 CEN2 CEN3 CEN4 CEN5 CEN6 RADIO PLA1 PLA2 PLA3 PLA4 CLUB DESP PUE1 PUE2 PUE3 NAVE BARCO HAB1 HAB2 HAB3 HAB4 ARMAS AER1 AER2 PAN1 PAN2 FAR1 FAR2 FAR3 FAR4 YATE SALON'.split()
CALLES=['CEN4 CEN1 CEN2 CEN3 CEN6','PLA1 PLA2 PLA3 PLA4','PUE1 PUE2 PUE3','HAB1 HAB2 HAB3 HAB4','AER1 AER2','PAN1 PAN2','FAR1 FAR2 FAR3 FAR4']
PADRE={'RADIO':'CEN1','CEN5':'CEN4','CLUB':'PLA2','DESP':'CLUB','BARCO':'PUE2','NAVE':'PUE3','ARMAS':'HAB2','YATE':'FAR2','SALON':'FAR4'}   # por donde se entra
ARRIBA=['CEN5']                          # a estas se sube; a las demas se entra por una puerta
PARADA=[IDS.index(q) for q in 'CEN4 CEN1 CEN2 CEN3 PLA1 PLA2 PLA3 PLA4 PUE1 PUE2 PUE3 PUE1 HAB1 HAB2 HAB3 HAB4 AER1 AER2 PAN1 PAN2 FAR1 FAR2 FAR3 FAR4'.split()]
DEPORTIVO,TAXI,FURGONETA,PATRULLA=range(4)
COCHES={'CEN1':DEPORTIVO,'CEN2':FURGONETA,'CEN3':PATRULLA,'PLA1':DEPORTIVO,'PLA4':TAXI,'PUE1':TAXI,'PUE3':FURGONETA,'HAB1':TAXI,'HAB3':DEPORTIVO,'AER1':TAXI,'PAN2':FURGONETA,'FAR1':DEPORTIVO,'FAR3':TAXI,'FAR4':DEPORTIVO}
if os.path.exists(RAIZ+'/build/escenas.json'):          # mandan las pantallas dibujadas (tools/escenas.py); lo de arriba, si no estan todas
    _e=json.load(open(RAIZ+'/build/escenas.json'))
    if len(_e)==len(IDS): COCHES={q:_e[q]['ficha'][11] for q in IDS if _e[q]['ficha'][10]}
# nombre de cada sitio con su preposicion: siempre se usa detras de un verbo de ir ("VE", "LLEVA EL COCHE")
NOMBRE=dict(CEN1='AL CENTRO',CEN2='AL BANCO',CEN3='A LA COMISARÍA',CEN4='AL CALLEJÓN',CEN5='A LA AZOTEA',CEN6='A LA OBRA',RADIO='A VICE RADIO',
 PLA1='A OCEAN DRIVE',PLA2='AL CLUB',PLA3='A LA PLAYA',PLA4='AL PASEO',CLUB='AL CLUB',DESP='AL DESPACHO',
 PUE1='A LA GRÚA',PUE2='AL MUELLE',PUE3='A LA ADUANA',NAVE='A LA NAVE 04',BARCO='AL CARGUERO',HAB1='A LA CALLE 8',HAB2='A LA ARMERÍA',HAB3='AL TALLER',HAB4='AL MOTEL',
 ARMAS='A LA ARMERÍA',AER1='AL AEROPUERTO',AER2='AL HANGAR',PAN1='AL PANTANO',PAN2='A LA CABAÑA',FAR1='AL FARO',FAR2='A LA MARINA',FAR3='AL PUENTE',FAR4='A LA MANSIÓN',YATE='AL YATE',SALON='AL SALÓN')
NOCHE,TARDE,DIA=0,1,2
# quien espera en cada interior o en cada esquina (el motor lo dibuja en el sitio de contacto de la ficha)
RAY,JEFA,CUBANO,CAPITAN,REGINA=range(5)
CONTACTO={'RADIO':RAY,'CLUB':JEFA,'HAB1':CUBANO,'PLA4':CAPITAN,'SALON':REGINA}
# ---------------------------------------------------------------- dinero (en cientos)
DAR_BALAS,DAR_METRALLETA,DAR_ESCOPETA,DAR_BOTIQUIN=range(4)     # los mismos tipos que las cajas de src/lucha.s
TIENDA=[(1,DAR_BALAS,'BALAS DE PISTOLA'),(8,DAR_METRALLETA,'METRALLETA'),(12,DAR_ESCOPETA,'ESCOPETA'),(3,DAR_BOTIQUIN,'BOTIQUÍN')]
PINTAR=4; MULTA=(3,5,0,0,0)               # repintar; lo que cuesta cada fallo (muerte, detencion, tiempo, visto, huida)
BILLETE=350; BALAS0=12
# ---------------------------------------------------------------- pasos
OPS='FIN HORA BUSCA REGLA GUARDIAS MARCA SI SALTA DAR CHARLA REPITE TITULO HABLA ELIGE IR ROBAR LLEVAR COGER ELIMINAR AGUANTAR USAR SERVICIO PERDER EMBESTIR SEGUIR META DERRIBAR'.split()
for _i,_n in enumerate(OPS): globals()['O_'+_n]=_i
NARG=[1,1,1,1,2,1,2,1,1,0,0, 0,0,2,1,1,1,1,2,2,2,1,1,1,1,1,1]
ESPERA=O_TITULO; MODAL=(O_TITULO,O_HABLA,O_ELIGE)   # desde ESPERA, el paso dura hasta que se cumple; los modales paran el reloj
CON_TEXTO=(O_CHARLA,O_TITULO,O_HABLA,O_ELIGE)       # estos llevan texto siempre, sin F_TEXTO
F_TEXTO,F_TIEMPO,F_PUNTO=32,64,128
SIGILO,AGUA=1,2                                     # REGLA
GUARDIA,MATON,METRALLA,BLINDADO,JEFE=range(5)       # clases de enemigo
ARMERIA,TALLER,BAILAR=range(3); SITIO_SERVICIO=('ARMAS','HAB3','CLUB')
NADA,AZAR_A,AZAR_B=63,62,61; SEGUN_RONDA=15
S0,S1,S2,CONT=range(4)                              # sitio de USAR: las tres cajas de la ficha o el contacto
AUTO=lambda m: 128|m                                # tiempo segun la distancia y m segundos de margen
SIGUE=0                                             # sigue corriendo el reloj del paso anterior
CAUSAS=('MUERTE','DETENIDO','TIEMPO','VISTO','ESCAPA')
OBJ={O_IR:'VE _',O_ROBAR:'ROBA *',O_LLEVAR:'LLÉVALO _',O_COGER:'COGE LAS CAJAS: #',O_ELIMINAR:'ACABA CON ELLOS: #',O_AGUANTAR:'AGUANTA SIN SALIR',O_USAR:'MANTÉN BOTÓN 1',
 O_SERVICIO:'VE _',O_PERDER:'DESPISTA A LA POLICÍA',O_EMBESTIR:'EMBÍSTELO: #',O_SEGUIR:'SÍGUELO DE LEJOS: #',O_META:'CRUZA LAS PUERTAS: #',O_DERRIBAR:'TUMBA PATRULLAS: #'}
FALLO=['¡HAS CAÍDO! HOSPITAL -$300','¡DETENIDO! MULTA -$500','¡TARDE! OTRA VEZ','¡TE HAN VISTO! OTRA VEZ','¡SE ESCAPA! OTRA VEZ']
PISTAS=['SAL','BAJA','SUBE','PUERTA','COCHE','< COCHE','COCHE >','¡FRENA!','KM','¡FRENA!','¡CORRE!']
TIPOS=['UN DEPORTIVO','UN TAXI','UNA FURGONETA','UNA PATRULLA','UN COCHE']
AVISOS=['¡MISIÓN CUMPLIDA! +$','NO TE LLEGA EL DINERO','AÚN NO','FRENA Y PULSA BOTÓN 1','YA TIENES TODA LA VIDA']
NOMBRE={q:T(t) for q,t in NOMBRE.items()}; OBJ={q:T(t) for q,t in OBJ.items()}; TIENDA=[(c,q,T(t)) for c,q,t in TIENDA]; FALLO,PISTAS,TIPOS,AVISOS=([T(t) for t in l] for l in (FALLO,PISTAS,TIPOS,AVISOS))
class Mal(Exception): pass
class Paso:
    def __init__(s,op,args=(),texto=None,t=None,punto=False): s.op=op; s.args=list(args); s.texto=T(texto) if texto else texto; s.t=t; s.punto=punto; s.salto=None
class Etiqueta: pass
class Mision:
    def __init__(s,titulo,dif,situacion,giro,decision,pasos,quien=''): s.titulo=titulo; s.dif=dif; s.situacion=situacion; s.giro=giro; s.decision=decision; s.quien=quien; s.pasos=[titulo_(titulo)]+llano(pasos)
def llano(p):
    r=[]
    for q in p: r+=llano(q) if isinstance(q,list) else [q]
    return r
def _l(q): return q if isinstance(q,int) else IDS.index(q)
def titulo_(t): return Paso(O_TITULO,(),t)
def hora(h): return Paso(O_HORA,[h])
def busca(n): return Paso(O_BUSCA,[n])
def regla(r): return Paso(O_REGLA,[r])
def guardias(l,tipo,n,a_la_vez=1): return Paso(O_GUARDIAS,[_l(l)|(a_la_vez-1)<<6,tipo<<4|n])
def marca(k): return Paso(O_MARCA,[k])
def dar(q): return Paso(O_DAR,[q])
def dinero(n): return Paso(O_DAR,[128|n])
def fin(n): return Paso(O_FIN,[n])
def charla(*t): return [Paso(O_CHARLA,(),q) for q in t]      # se oye mientras se juega
def habla(*t): return [Paso(O_HABLA,(),q) for q in t]        # para el juego (a pie)
def ir(l,texto=None,t=None): return Paso(O_IR,[_l(l)],texto,t)
def robar(tipo=None,l=NADA,texto=None,t=None): return Paso(O_ROBAR,[(tipo or 0)<<6|_l(l)],texto,t)
def llevar(tipo,l,texto=None,t=None): return Paso(O_LLEVAR,[tipo<<6|_l(l)],texto,t)
def coger(l,n,texto=None,t=None): return Paso(O_COGER,[(n-1)<<6|_l(l)],texto,t)
def eliminar(l,tipo,n,a_la_vez=1,texto=None,t=None): return Paso(O_ELIMINAR,[_l(l)|(a_la_vez-1)<<6,tipo<<4|n],texto,t)
def aguantar(l,tipo,t,a_la_vez=1,texto=None): return Paso(O_AGUANTAR,[_l(l)|(a_la_vez-1)<<6,tipo<<4],texto,t)
def usar(l,sitio,segundos,texto=None,t=None): return Paso(O_USAR,[_l(l)|sitio<<6,int(segundos*4)],texto,t)
def servicio(q,texto=None,t=None): return Paso(O_SERVICIO,[q],texto,t)
def perder(n=0,l=NADA,texto=None,t=None): return Paso(O_PERDER,[_l(l)|n<<6],texto,t)
def embestir(n,tipo,texto=None,t=None): return Paso(O_EMBESTIR,[tipo<<4|n],texto,t)
def seguir(s,texto=None): return Paso(O_SEGUIR,[s],texto)
def meta(n,mas,t,texto=None): return Paso(O_META,[mas<<4|n],texto,t)
def derribar(n,texto=None,t=None): return Paso(O_DERRIBAR,[n],texto,t)
def punto(p): p.punto=True; return p
def elige(texto,a,b,cuesta=0):
    "a: rama de la izquierda (y lo que cuesta, en cientos); b: rama de la derecha"
    a,b=llano(a),llano(b); e=Paso(O_ELIGE,[cuesta,0],texto); fb,ff=Etiqueta(),Etiqueta(); e.salto=fb
    if not b: e.salto=ff; return [e]+a+[ff]
    j=Paso(O_SALTA,[0]); j.salto=ff; return [e]+a+[j,fb]+b+[ff]
def si(k,a,b=()):
    "a si esta marcada; b si no"
    a,b=llano(a),llano(b); e=Paso(O_SI,[k,0]); fb,ff=Etiqueta(),Etiqueta(); e.salto=fb
    if not b: e.salto=ff; return [e]+a+[ff]
    j=Paso(O_SALTA,[0]); j.salto=ff; return [e]+a+[j,fb]+b+[ff]
# marcas: lo que se decidio y se cobra mas adelante
M_JEFA,M_CINTA,M_TITO,M_APUESTA,M_PATOS,M_BECARIO,M_CAPITAN,M_SOBRE=range(8)
MARCAS='devolviste el coche a la Jefa|te llevaste la cinta original|perdonaste a Tito|apostaste en la carrera|tiraste los patitos al mar|soltaste al becario|salvaste al Capitán|abriste el sobre'.split('|')
from guion import MISIONES,ENCARGOS
# ---------------------------------------------------------------- textos: letras y parejas (cada pareja, dos simbolos; se anidan)
FINT=255; PAR0=68;    # sustituciones: _ el sitio del paso, # cuantos faltan, * el tipo de coche
def letras(t):
    for c in t:
        if c not in font.ORDER: raise Mal(f'la letra {c!r} no esta en la fuente: {t}')
    return [font.ORDER.index(c) for c in t]
def parejas(textos):
    "compresion por parejas: la mas repetida pasa a ser un simbolo nuevo, mientras se gane algo"
    T=[letras(t)+[FINT] for t in textos]; P=[]; hondo={}     # el final tambien se empareja: siempre queda a la derecha del todo
    while PAR0+len(P)<FINT:
        c={}
        for t in T:
            u=None
            for i in range(len(t)-1):
                q=(t[i],t[i+1])
                if q==u: u=None; continue             # 'AAA' cuenta una vez
                c[q]=c.get(q,0)+1; u=q
        c={q:n for q,n in c.items() if max(hondo.get(q[0],0),hondo.get(q[1],0))<10}
        if not c: break
        q=min(c,key=lambda k:(-c[k],k)); n=c[q]
        if n<3: break                                 # cuesta 2 bytes de tabla y ahorra uno por aparicion
        s=PAR0+len(P); P.append(q); hondo[s]=1+max(hondo.get(q[0],0),hondo.get(q[1],0))
        for t in T:
            i=0
            while i<len(t)-1:
                if (t[i],t[i+1])==q: t[i:i+2]=[s]
                i+=1
    # los simbolos que acaban un texto, los ultimos: asi basta comparar con MFIN0 para saber que se ha terminado, sin descomprimir
    acaba={FINT}
    for k,q in enumerate(P):
        if q[1] in acaba: acaba.add(PAR0+k)
    o=[PAR0+k for k in range(len(P)) if PAR0+k not in acaba]+sorted(acaba-{FINT}); nuevo={v:PAR0+k for k,v in enumerate(o)}; f=lambda c: nuevo.get(c,c)
    return [[f(c) for c in t] for t in T],[(f(P[v-PAR0][0]),f(P[v-PAR0][1])) for v in o],PAR0+len(P)+1-len(acaba)
class Binario: pass
def compila(misiones=None,encargos=None):
    M=(MISIONES if misiones is None else misiones); E=(ENCARGOS if encargos is None else encargos); b=Binario()
    grupos=[('mnom',[NOMBRE[q] for q in IDS]),('mobj',[OBJ[k] for k in range(O_IR,len(OPS))]),('mfal',FALLO),('mpis',PISTAS),('mtip',TIPOS),('mavi',AVISOS),('mtie',[t for _,_,t in TIENDA])]
    todos=[t for _,g in grupos for t in g]; pasos=[p for m in M+E for p in m.pasos if isinstance(p,Paso)]
    todos+=[p.texto for p in pasos if p.texto is not None]; T,P,b.fin0=parejas(todos); b.pares=P; b.cod=dict(zip(todos,T)); b.crudo=sum(len(t)+1 for t in todos)
    b.grupos=[(n,[x for t in g for x in b.cod[t]],g) for n,g in grupos]
    def largo(p): return 1+len(p.args)+(p.t is not None)+(len(b.cod[p.texto]) if p.texto is not None else 0)
    g=[]; b.ini=[]; b.donde={}; b.lista=[]; eti={}; pc=0
    for k,m in enumerate(M+E):
        b.ini.append(pc)
        for p in m.pasos:
            if isinstance(p,Etiqueta): eti[p]=pc
            else: pc+=largo(p)
    for k,m in enumerate(M+E):
        for p in m.pasos:
            if isinstance(p,Etiqueta): continue
            at=len(g); b.donde[at]=(k,p); b.lista.append((at,k,p))
            if p.salto is not None:
                d=eti[p.salto]-(at+len(p.args))                       # se cuenta desde el propio byte del salto, que es el ultimo argumento
                if not 0<d<256: raise Mal(f'{m.titulo}: salto de {d} bytes')
                p.args[-1]=d
            if len(p.args)!=NARG[p.op] or any(not 0<=a<256 for a in p.args): raise Mal(f'{m.titulo}: argumentos de {OPS[p.op]}: {p.args}')
            op=p.op|(F_TEXTO if p.texto is not None and p.op not in CON_TEXTO else 0)|(F_TIEMPO if p.t is not None else 0)|(F_PUNTO if p.punto else 0)
            g+=[op]+p.args+([p.t] if p.t is not None else [])+(b.cod[p.texto] if p.texto is not None else [])
    b.guion=bytes(g); b.nm=len(M); b.ne=len(E); b.nombres=[m.titulo for m in M+E]
    b.orden=bytes(0x80|IDS.index(PADRE[q]) if q in PADRE else next(i<<4|c.split().index(q) for i,c in enumerate(CALLES) if q in c.split()) for q in IDS)
    b.parada=bytes(PARADA.index(IDS.index(raiz(q)))|(128 if q in COCHES else 0) if IDS.index(raiz(q)) in PARADA else 3 for q in IDS)
    b.contacto=bytes(IDS.index(next(q for q in CONTACTO if CONTACTO[q]==k)) for k in range(5))
    b.tablas=[('mpl',bytes(a for a,_ in P)),('mpr',bytes(d for _,d in P)),('mord',b.orden),('mpar',b.parada),('mparl',bytes(PARADA)),('mcon',b.contacto),
     ('mtpr',bytes(v for q in TIENDA for v in q[:2])),('mmul',bytes(MULTA))]
    b.total=len(g)+sum(len(t) for _,t in b.tablas)+sum(len(t) for _,t,_ in b.grupos)
    return b
def raiz(q):
    while q in PADRE: q=PADRE[q]
    return q
def abre(b,at):
    "descomprime el texto que empieza en at; devuelve (texto, siguiente)"
    r=[]; g=b.guion
    def suelta(c):                                       # cierto cuando sale el final
        if c==FINT: return True
        if c<PAR0: r.append(font.ORDER[c]); return False
        return suelta(b.pares[c-PAR0][0]) or suelta(b.pares[c-PAR0][1])
    while not suelta(g[at]): exige(g[at]<b.fin0,'MFIN0 mal'); at+=1
    exige(g[at]>=b.fin0,'MFIN0 mal'); return ''.join(r),at+1
def lee(b,at):
    "un paso tal como esta en el binario: (op, args, tiempo o None, texto o None, punto, siguiente)"
    q=b.guion[at]; op=q&31; at+=1; a=list(b.guion[at:at+NARG[op]]); at+=NARG[op]; t=None; x=None
    if q&F_TIEMPO: t=b.guion[at]; at+=1
    if q&F_TEXTO or op in CON_TEXTO: x,at=abre(b,at)
    return op,a,t,x,bool(q&F_PUNTO),at
def escribe(b):
    os.makedirs(RAIZ+'/build',exist_ok=True); o=['; hecho por tools/mundo.py: no tocar. Manual: docs/MISIONES.md',f'MPAR0={PAR0}          ; primer simbolo que es una pareja',f'MFIN0={b.fin0}         ; desde aqui, el simbolo acaba el texto',f'NMIS={b.nm}',f'NENC={b.ne}']
    o+=[f'O{n}={i}' for i,n in enumerate(OPS)]+[f'OESPERA={ESPERA}         ; desde aqui, el paso espera a que se cumpla','FTEXTO=32','FTIEMPO=64','FPUNTO=128']+[f'MT{n}={font.ORDER.index(c)}' for n,c in (('SITIO','_'),('FALTAN','#'),('TIPO','*'),('CERO','0'))]+[f'MPINTAR={PINTAR}',f'MENC1={b.ini[b.nm]}        ; donde empiezan los encargos en el guion',f'MGLARGO={len(b.guion)}']
    def by(n,d):
        o.append(n+':'); o.extend(' .byte '+','.join(f'${v:02X}' for v in d[i:i+16]) for i in range(0,len(d),16))
    # Con MSEPARA definido (src/mision.s) las tablas van en dos segmentos, MUNDO1 ($0200, 496 bytes) y MUNDO2 ($0400), y el guion aparte, en mguion.inc
    ya=0; corte=False
    for n,t in [('mnarg',NARG)]+b.tablas+[(n,t) for n,t,_ in b.grupos]:
        ya+=len(t)
        if ya>496 and not corte: corte=True; o+=['.ifdef MSEPARA','.segment "MUNDO2"','.endif']
        by(n,t)
    o+=['.ifndef MSEPARA','.include "mguion.inc"','.endif']; open(RAIZ+'/build/mundo.inc','w').write('\n'.join(o)+'\n'); o=['; hecho por tools/mundo.py: no tocar']
    o.append('mguion:'); fin_=b.ini+[len(b.guion)]
    for k in range(len(b.ini)): o.append(f'; {b.nombres[k]}'); by(f'mis{k+1:02d}' if k<b.nm else f'enc{k-b.nm+1}',b.guion[fin_[k]:fin_[k+1]])
    o.append('mguionz:'); open(RAIZ+'/build/mguion.inc','w').write('\n'.join(o)+'\n'); open(RAIZ+'/build/mundo.bin','wb').write(b.guion)
    for k in range(b.nm+1):                               # un trozo del almacen por mision, y otro con todos los encargos: 2 bytes (lo que hay que sumar a un desplazamiento) y el guion
        z=b.guion[b.ini[k]:b.ini[k+1] if k<b.nm else None]; exige(len(z)<=254,'mision de',len(z),'bytes: no cabe en su ventana'); d=0x0802-b.ini[k]&0xFFFF; open(f'{RAIZ}/build/t_mis{k}.bin','wb').write(bytes([d&255,d>>8])+z)
    with open(RAIZ+'/build/mundo.lst','w') as f:
        for at,k,p in b.lista:
            if p.op==O_TITULO: f.write(f'\n--- {k+1} {b.nombres[k]}\n')
            op,a,t,x,pt,n=lee(b,at); f.write(f'{at:04X} {b.guion[at:at+1+NARG[op]+(t is not None)].hex(" "):12} {explica(op,a,t,x,pt)}\n')
def sitio(l): return {NADA:'-',AZAR_A:'azar A',AZAR_B:'azar B'}.get(l) or IDS[l]
NTIPO='deportivo taxi furgoneta patrulla'.split(); NENEMIGO='guardia matón metralleta blindado jefe'.split(); NDAR='balas metralleta escopeta botiquín'.split()
def cuantos(n): return 'según la ronda' if n==SEGUN_RONDA else str(n)
def explica(op,a,t,x,punto,texto=True):
    l=a[0]&63 if a else 0; h=a[0]>>6 if a else 0
    d={O_FIN:lambda:f'${(a[0]&127)*100}'+(' y créditos' if a[0]&128 else ''),O_HORA:lambda:'noche atardecer día'.split()[a[0]],O_BUSCA:lambda:f'{a[0]} barras',O_REGLA:lambda:{0:'ninguna',1:'sigilo',2:'agua',3:'sigilo y agua'}[a[0]],
     O_GUARDIAS:lambda:f'{sitio(l)}: {cuantos(a[1]&15)} {NENEMIGO[a[1]>>4]}, de {h+1} en {h+1}',O_MARCA:lambda:f'{a[0]} ({MARCAS[a[0]]})',O_SI:lambda:f'marca {a[0]} ({MARCAS[a[0]]}); si no, salta {a[1]}',O_SALTA:lambda:f'{a[0]}',
     O_DAR:lambda:f'${(a[0]&127)*100}' if a[0]&128 else NDAR[a[0]],O_ELIGE:lambda:f'coste ${a[0]*100}, salto {a[1]}',O_IR:lambda:sitio(l),O_ROBAR:lambda:'cualquier coche' if l==NADA else f'{NTIPO[h]} (hay uno en {sitio(l)})',O_LLEVAR:lambda:f'{NTIPO[h]} a {sitio(l)}',
     O_COGER:lambda:f'{h+1} cajas en {sitio(l)}',O_ELIMINAR:lambda:f'{sitio(l)}: {cuantos(a[1]&15)} {NENEMIGO[a[1]>>4]}, de {h+1} en {h+1}',O_AGUANTAR:lambda:f'{sitio(l)}: {NENEMIGO[a[1]>>4]}, de {h+1} en {h+1}',O_USAR:lambda:f'{sitio(l)}, sitio {"caja 0,caja 1,caja 2,contacto".split(",")[h]}, {a[1]/4:g} s',
     O_SERVICIO:lambda:('armería','taller','bailar')[a[0]],O_PERDER:lambda:f'hasta {h} barras'+('' if l==NADA else f' (pista: {sitio(l)})'),O_EMBESTIR:lambda:f'{NTIPO[a[0]>>4]}, {cuantos(a[0]&15)} golpes',O_SEGUIR:lambda:f'{a[0]} s',O_META:lambda:f'{cuantos(a[0]&15)} puertas, +{a[0]>>4} s cada una',O_DERRIBAR:lambda:f'{cuantos(a[0])}'}
    r=OPS[op]+' '+(d[op]() if op in d else '')
    if t is not None: r+=' · reloj: '+('sigue' if t==0 else f'viaje + {t&127} s' if t&128 else f'{t} s')
    if x is not None and texto: r+=f' "{x}"'
    return r+(' [PUNTO]' if punto else '')
# ---------------------------------------------------------------- semantica de referencia: lee el binario, no los objetos
TRAMOS=48
class Motor:
    """El motor de misiones, tal como debe portarse el del Apple. El mundo le cuenta lo que pasa (sucesos) y el decide.
    Estado que se guarda en cada punto de control (FOTO): ver docs/MISIONES.md."""
    FOTO='pc regla hora marcas gl gt sig cash arma bal pis modo scn seg tipoc'.split()
    def __init__(s,b,pc=0,jugadores=1,ronda=0,azar=None,**k):
        s.b=b; s.jug=jugadores; s.ronda=ronda; s.azar=azar or random.Random(1)
        s.pc=pc; s.regla=0; s.hora=0; s.marcas=0; s.gl=NADA; s.gt=0; s.sig=0; s.cash=BILLETE; s.arma=0; s.bal=0; s.pis=BALAS0
        s.modo='pie'; s.scn=0; s.seg=0; s.tipoc=0; s.ga=s.gb=0; s.mt=None; s.sobra=None; s.rep=0; s.n=0; s.fallos=[]; s.hechas=[]; s.fondo=None; s.aviso=None; s.diario=[]; s.foto=None; s.fin=False; s.creditos=False
        for a,v in k.items(): setattr(s,a,v)
        s.lee(s.pc)
    # --- mapa ---
    def raiz(s,l):
        while s.b.orden[l]&128: l=s.b.orden[l]&63
        return l
    def par(s,l): return s.b.parada[l]&31
    def coche_en(s,l): return s.b.parada[l]&128
    def lugar(s,l): return {AZAR_A:s.ga,AZAR_B:s.gb}.get(l,l)
    def sitio(s):
        "pantalla a la que manda el paso en curso, o None"
        if s.op in (O_IR,O_ROBAR,O_LLEVAR,O_COGER,O_ELIMINAR,O_AGUANTAR,O_USAR,O_PERDER): l=s.lugar(s.a[0]&63); return None if l==NADA else l
        if s.op==O_SERVICIO: return IDS.index(SITIO_SERVICIO[s.a[0]])
        return None
    def viaje(s,l):
        "segundos que se calculan para llegar a l"
        if l is None: return 0
        if s.modo=='pie' and s.b.orden[s.raiz(l)]>>4==s.b.orden[s.raiz(s.scn)]>>4: return 16
        o=s.seg if s.modo=='coche' else 2*s.par(s.scn); d=(2*s.par(l)-o)%TRAMOS
        return 2*d+d//2+(12 if s.modo=='pie' else 0)
    # --- marcha de los pasos ---
    def lee(s,pc,repite=False):
        while True:
            if s.fin: return
            s.pc=pc; s.op,s.a,s.t,s.texto,pt,s.sig_pc=lee(s.b,pc); op,a=s.op,s.a
            if pt and not repite: s.rep=0; s.foto={q:getattr(s,q) for q in s.FOTO}
            repite=False
            if op>=ESPERA: break
            pc=s.sig_pc
            if op==O_FIN: s.cash=min(9999,s.cash+100*((a[0]&127)+s.ronda)); s.hechas.append(s.mision()); s.creditos|=bool(a[0]&128); s.regla=0; s.gl=NADA; s.fondo=None; s.aviso=f'{AVISOS[0]}{(a[0]&127)+s.ronda}00'
            elif op==O_REPITE: s.ronda=min(9,s.ronda+1); pc=s.b.ini[s.b.nm]
            elif op==O_HORA: s.hora=a[0]
            elif op==O_BUSCA: s.sig=a[0]
            elif op==O_REGLA: s.regla=a[0]
            elif op==O_GUARDIAS: s.gl=s.lugar(a[0]&63); s.gt=s.tropa(a[1])
            elif op==O_MARCA: s.marcas|=1<<a[0]
            elif op==O_SI:
                if not s.marcas>>a[0]&1: pc=s.pc+2+a[1]
            elif op==O_SALTA: pc=s.pc+1+a[0]
            elif op==O_DAR: s.da(a[0])
            elif op==O_CHARLA:
                if s.fondo is None or s.fondo[1]!=s.pc: s.fondo=[s.pc,s.sig_pc]        # charlas seguidas: una sola cola
                else: s.fondo[1]=s.sig_pc
        s.empieza()
    def mision(s): return max(k for k,i in enumerate(s.b.ini) if i<=s.pc)
    def tropa(s,a):
        n=a&15
        if n==SEGUN_RONDA: n=2+s.ronda//2
        if a>>4!=JEFE: n+=(s.jug-1)*(n//2)               # con dos jugadores, la mitad mas
        return a&0xF0|min(14,n)
    def da(s,q):
        if q&128: s.cash=min(9999,s.cash+100*(q&127))
        elif q==DAR_BALAS: s.pis=min(99,s.pis+24)
        elif q==DAR_BOTIQUIN: pass                       # vida entera a los dos
        else: s.arma=q; s.bal=(0,50,20)[q]
    def empieza(s):
        op,a=s.op,s.a; l=s.sitio()
        if s.t is not None:
            if s.t&128: s.mt=min(250,s.viaje(l)+max(6,(s.t&127)-2*s.ronda)+10*s.rep)
            elif s.t: s.mt=s.menos(s.t) if op==O_AGUANTAR else s.t+10*s.rep
            elif s.mt is None: raise Mal('SIGUE sin reloj en marcha')
        elif op not in MODAL: s.mt=None
        s.prog=0; s.fuera=0
        if op==O_TITULO: s.regla=0; s.gl=NADA; s.fondo=None; s.rep=0; s.sortea(); s.foto={q:getattr(s,q) for q in s.FOTO}
        elif op==O_COGER: s.n=(a[0]>>6)+1; s.cajas=[True]*s.n; s.ultima=None
        elif op in (O_ELIMINAR,O_AGUANTAR): s.gl=l; s.gt=s.tropa(a[1]); s.n=s.gt&15
        elif op in (O_META,O_EMBESTIR): s.n=2+s.ronda//2 if a[0]&15==SEGUN_RONDA else a[0]&15
        elif op==O_DERRIBAR: s.n=max(1,(2+s.ronda//2 if a[0]==SEGUN_RONDA else a[0])-s.rep)      # cada intento fallido, una patrulla menos
        elif op==O_SEGUIR: s.n=s.menos(a[0])
        s.mira()
    def menos(s,v): return max(8,v-3*s.rep) if s.rep else v       # AGUANTAR y SEGUIR: cada intento fallido pide 3 s menos
    def sortea(s): p=s.seg>>1 if s.modo=='coche' else s.par(s.scn); a=(p+3+s.azar.randrange(8))%24; s.ga=PARADA[a]; s.gb=PARADA[(a+4+s.azar.randrange(8))%24]
    def mira(s):
        "condiciones de estado: pueden estar cumplidas ya al empezar"
        op,a=s.op,s.a; pie=s.modo=='pie'; l=s.sitio()
        if op==O_IR and pie and s.scn==l or op==O_ROBAR and not pie and ((a[0]&63)==NADA or s.tipoc==a[0]>>6) or op==O_LLEVAR and pie and s.scn==l and s.tipoc==a[0]>>6 \
           or op==O_PERDER and s.sig<=a[0]>>6 or op in (O_COGER,O_ELIMINAR,O_EMBESTIR,O_SEGUIR,O_META,O_DERRIBAR) and s.n<=0: s.hecho()
    def hecho(s):
        s.sobra=s.mt
        if s.op in (O_ELIMINAR,O_AGUANTAR): s.gl=NADA
        s.lee(s.sig_pc)
    def fallo(s,c):
        "c: CAUSAS. Vuelve al ultimo punto de control tal como estaba, menos la multa"
        s.fallos.append((s.mision(),s.pc,c)); f=s.foto; f['cash']=max(0,f['cash']-100*MULTA[c]); f['pis']=max(BALAS0,f['pis'])
        for q in s.FOTO: setattr(s,q,f[q])
        if s.regla&SIGILO and s.gt&15>1: s.gt-=1                     # en las de sigilo, al repetir hay un guardia menos
        s.rep=min(4,s.rep+1); s.fondo=None; s.mt=None; s.aviso=FALLO[c]; s.lee(s.pc,True)
    # --- sucesos: los cuenta el juego ---
    def seguir(s):
        "HABLA y TITULO: se acabo el tiempo de la linea o han pulsado el boton 1"
        if s.op in (O_TITULO,O_HABLA): s.hecho()
    def elegir(s,b):
        "ELIGE: palanca a la izquierda (0) o a la derecha (1)"
        if s.op!=O_ELIGE: return
        if b: s.lee(s.pc+2+s.a[1]); return
        if s.cash<100*s.a[0]: s.aviso=AVISOS[1]; return
        s.cash-=100*s.a[0]; s.hecho()
    def segundo(s):
        "un segundo de juego (no corre en los pasos modales ni en la pausa)"
        if s.op in MODAL or s.mt is None: return
        if s.op==O_AGUANTAR and not (s.modo=='pie' and s.scn==s.sitio()): return
        s.mt-=1
        if s.mt<=0:
            if s.op==O_AGUANTAR: s.hecho()
            else: s.fallo(2)
    def pantalla(s,l): s.modo='pie'; s.scn=l; s.prog=0; s.mira()       # se ha cargado la pantalla l a pie (andando, por una puerta o al bajar del coche)
    def al_volante(s,tipo,seg=None):                                 # ha subido a un coche, o ha robado otro en marcha (seg=None)
        if s.modo=='pie': s.seg=2*s.par(s.scn)
        s.modo='coche'; s.tipoc=tipo; s.mira()
    def llega(s,l): p=s.seg>>1; q=s.par(l); return p>=q and p>>2==q>>2      # la parada, o pasada sin salir del distrito: al bajar se vuelve a ella
    def puede_bajar(s): return s.op!=O_LLEVAR or s.llega(s.sitio())
    def puede_cambiar(s): return s.op!=O_LLEVAR
    def tramo(s): s.seg=(s.seg+1)%TRAMOS
    def senal(s,n): s.sig=max(0,min(5,n)); s.mira()
    def caja(s,i):
        if s.op==O_COGER and s.modo=='pie' and s.scn==s.sitio() and i<len(s.cajas) and s.cajas[i]: s.cajas[i]=False; s.ultima=i; s.n-=1; s.mira()
    def agua(s):
        if s.regla&AGUA and s.op==O_COGER and s.ultima is not None: s.cajas[s.ultima]=True; s.ultima=None; s.n+=1
    def baja(s):
        "uno de la cuadrilla, fuera de combate"
        if s.gt&15 and s.modo=='pie' and s.scn==s.gl and s.op!=O_AGUANTAR:
            s.gt-=1
            if s.op==O_ELIMINAR: s.n-=1; s.mira()
    def boton(s,cuartos=1):
        "boton 1 mantenido un cuarto de segundo en el sitio de USAR"
        if s.op==O_USAR and s.modo=='pie' and s.scn==s.sitio():
            s.prog+=cuartos
            if s.prog>=s.a[1]: s.hecho()
    def compra(s,i):
        "articulo i de la armeria; lo comprado pasa a la foto: no se pierde al fallar"
        c,q,_=TIENDA[i]
        if s.cash<100*c: s.aviso=AVISOS[1]; return
        s.cash-=100*c; s.da(q)
        if s.foto: s.foto.update(cash=s.cash,arma=s.arma,bal=s.bal,pis=s.pis)
    def pinta(s): s.cash=max(0,s.cash-100*PINTAR); s.usa_servicio(TALLER); s.senal(0)       # sin dinero, por lo que lleves
    def usa_servicio(s,q):
        if s.op==O_SERVICIO and q==s.a[0]: s.hecho()
    def visto(s):
        if s.regla&SIGILO: s.fallo(3)
    def golpe(s):
        if s.op==O_EMBESTIR and s.modo=='coche': s.n-=1; s.mira()
    def puerta(s):
        if s.op==O_META and s.modo=='coche': s.n-=1; s.mt+=s.a[0]>>4; s.mira()
    def patrulla(s):
        if s.op==O_DERRIBAR: s.n-=1; s.mira()
    def distancia(s,bien):
        "SEGUIR, una vez por segundo al volante: bien = dentro de la franja"
        if s.op!=O_SEGUIR or s.modo!='coche': return
        if bien: s.fuera=0; s.n-=1; s.mira()
        else:
            s.fuera+=1
            if s.fuera>=6+2*s.rep: s.fallo(4)
    # --- lo que se ve en la linea 21 ---
    def pista(s):
        "7 letras: como llegar al sitio del paso"
        P=PISTAS; l=s.sitio(); coche=s.modo=='coche'; calle=s.op in (O_EMBESTIR,O_SEGUIR,O_META,O_DERRIBAR) or s.op in (O_ROBAR,O_PERDER) and l is None
        if coche:
            if l is None: return ''
            return P[7] if s.llega(l) else f'{(2*s.par(l)-s.seg)%TRAMOS} {P[8]}'
        o=s.b.orden
        if not calle:
            if l is None or s.scn==l: return P[4] if s.op==O_ROBAR else ''
            r=l                                           # el sitio, o la puerta que lleva a el desde aqui
            while o[r]&128:
                if o[r]&63==s.scn: return P[2] if IDS[r] in ARRIBA else P[3]
                r=o[r]&63
        if o[s.scn]&128: return P[1] if IDS[s.scn] in ARRIBA else P[0]
        if not calle and o[r]>>4==o[s.scn]>>4: d=o[r]-o[s.scn]; return f'{d} >' if d>0 else f'< {-d}'
        if s.coche_en(s.scn): return P[4]
        for d in range(1,5):                              # el coche mas cercano de la calle, primero a la izquierda
            for k,t in ((-d,P[5]),(d,P[6])):
                for q in range(33):
                    if o[q]==o[s.scn]+k and o[q]>>4==o[s.scn]>>4 and s.coche_en(q): return t
        raise Mal('calle sin coches: '+IDS[s.scn])
    def objetivo(s):
        "26 letras"
        t=s.texto if s.texto is not None else abre_n(s.b,'mobj',s.op-O_IR); l=s.sitio()
        if s.op not in (O_COGER,O_ELIMINAR,O_EMBESTIR,O_SEGUIR,O_META,O_DERRIBAR): n=''
        else: n=str(max(0,s.n))
        if '_' in t: t=t.replace('_',abre_n(s.b,'mnom',l))
        tipo=4 if s.op==O_ROBAR and s.a[0]&63==NADA else s.a[0]>>6 if s.op in (O_ROBAR,O_LLEVAR) else s.a[0]>>4 if s.op==O_EMBESTIR else 0
        return t.replace('*',TIPOS[tipo]).replace('#',n)
    def linea(s):
        "las 38 letras de la fila 21"
        if s.op in MODAL: return s.texto.ljust(38)
        return s.objetivo().ljust(27)+s.pista().ljust(8)+s.numero().rjust(3)
    def numero(s):
        "3 letras: el reloj; si no hay, los segundos que quedan de mantener el boton"
        if s.mt is not None: return str(s.mt)
        return str((s.a[1]-s.prog+3)//4) if s.op==O_USAR and s.prog else ''
def abre_n(b,grupo,i):
    g=next(t for n,t,_ in b.grupos if n==grupo); at=0
    for _ in range(i): _,at=abre(B_(b,g),at)
    return abre(B_(b,g),at)[0]
class B_:                                                 # un grupo de textos visto como guion
    def __init__(s,b,g): s.guion=g; s.pares=b.pares; s.fin0=b.fin0
# ---------------------------------------------------------------- un jugador que solo hace caso de la linea 21
MODOS={O_COGER:'plataformas',O_ELIMINAR:'combate',O_AGUANTAR:'combate',O_EMBESTIR:'embestir',O_SEGUIR:'seguir',O_META:'carrera',O_DERRIBAR:'patrullas'}
VTRAMO=(1.9,2.2,2.5,1.85)                 # segundos por tramo a velocidad de crucero (src/fisica.s: 48, 42, 37 y 50)
TENEMIGO=(4,3,5,7,20)                     # segundos en tumbar a cada clase
class Atasco(Exception): pass
class Jugador:
    def __init__(s,m,elige=lambda k:0,torpe=1.2,azar=None): s.m=m; s.elige=elige; s.torpe=torpe; s.t=0.0; s.r=0.0; s.k=0; s.mod=0; s.hol=[]; s.sitios=[]; s.modos=[]; s.via=0; s.aburre=0.0; s.lento=0.0; s.rep=[]; s.tfoto=0.0; s.pf=None; s.va(m.scn)
    def va(s,l):
        if l is not None and (not s.sitios or s.sitios[-1][1]!=l): s.sitios.append((s.t,l))
    def pasa(s,dt,torpe=True):
        "corre el tiempo; falso si entretanto ha cambiado el paso"
        dt*=s.torpe if torpe else 1; q=(s.m.pc,len(s.m.fallos)); s.t+=dt; s.r+=dt
        while s.r>=1:
            s.r-=1; mt=s.m.mt; s.m.segundo()
            if (s.m.pc,len(s.m.fallos))!=q: return False
        return True
    def modo(s,n):
        if not s.modos or s.modos[-1][1]!=n: s.modos.append((s.t,n))
    def tramo(s):
        m=s.m; m.tramo(); s.via+=1
        if m.sig and s.via%8==0: m.senal(m.sig-1)
        s.modo('huida' if m.sig>=2 else 'conducir')
        return s.pasa(VTRAMO[m.tipoc])
    def paso(s):
        m=s.m; q=m.pc; op=m.op; mt0=m.mt
        if m.foto and s.pf is not m.foto: s.pf=m.foto; s.tfoto=s.t
        if op in (O_TITULO,O_HABLA): s.t+=2.5 if op==O_TITULO else 1+len(m.texto)*.08; m.seguir(); return
        if op==O_ELIGE:
            if m.modo=='coche': raise Mal(f'decision al volante: {m.texto}')
            s.t+=3; k=s.elige(s.k); s.k+=1; c=m.pc; m.elegir(k); m.pc==c and m.elegir(1); return
        p=m.pista(); l=m.sitio(); linea=m.linea()
        if len(linea)!=38: raise Mal(f'linea de {len(linea)}: {linea!r}')
        s.hace(op,p,l)
        if mt0 is not None and m.pc!=q and op!=O_AGUANTAR: s.hol.append((q,mt0))
    def hace(s,op,p,l):
        m=s.m; q=(m.pc,len(m.fallos)); o=m.b.orden
        if p and m.modo=='coche':
            if p!=PISTAS[7]: s.tramo(); return
            if s.pasa(2.5) or True:
                if m.modo=='coche' and m.puede_bajar(): d=PARADA[m.par(l)]; s.va(d); m.pantalla(d)
            return
        if p:
            if p==PISTAS[4]:
                if s.pasa(2.5) and m.modo=='pie': m.al_volante(COCHES[IDS[m.scn]])
                return
            if p in PISTAS[:2]: d=o[m.scn]&63
            elif p in PISTAS[2:4]: d=next(k for k in range(33) if o[k]&128 and o[k]&63==m.scn)
            else: d=next(k for k in range(33) if o[k]==o[m.scn]+(-1 if '<' in p else 1))
            s.modo('sigilo' if m.regla&SIGILO else 'andar')
            if s.pasa(4 if p in PISTAS[1:3] else 2.5): s.va(d); m.pantalla(d)
            return
        if op in MODOS and op not in (O_EMBESTIR,O_SEGUIR,O_META,O_DERRIBAR): s.modo('sigilo' if m.regla&SIGILO else MODOS[op])
        if op in (O_EMBESTIR,O_SEGUIR,O_META,O_DERRIBAR):
            if op==O_META:
                s.modo('carrera')
                if s.pasa(4): m.tramo(); m.tramo(); m.puerta()
            elif op==O_EMBESTIR:
                s.modo('embestir')
                if s.pasa(6): m.tramo(); m.tramo(); m.tramo(); m.golpe()
            elif op==O_SEGUIR:
                s.modo('seguir')
                if s.pasa(1): s.via+=1; s.via%2==0 and m.tramo(); m.distancia(s.via%7>1)
            else:
                s.modo('patrullas')
                if s.pasa(8): m.tramo(); m.tramo(); m.tramo(); m.patrulla()
        elif op==O_PERDER:
            if m.modo=='coche': s.tramo()
            else:                                         # en el taller
                s.modo('baile' if m.scn==IDS.index('CLUB') else 'compras')
                if s.pasa(4): m.pinta() if m.scn==IDS.index('HAB3') else m.senal(0)
        elif op==O_USAR:
            s.modo('sigilo' if m.regla&SIGILO else 'plataformas' if m.a[0]>>6!=CONT else 'andar')
            if m.gl==m.scn and m.gt&15: s.pelea()
            elif m.prog or s.pasa(4):
                if s.pasa(.25,False): m.boton()
        elif op==O_COGER:
            if m.gt&15 and m.gl==m.scn: s.pelea()
            elif s.pasa(4): m.caja(m.cajas.index(True))
        elif op==O_ELIMINAR: s.pelea()
        elif op==O_AGUANTAR: s.pasa(1,False)
        elif op==O_SERVICIO:
            s.modo('baile' if m.a[0]==BAILAR else 'compras')
            if s.pasa(5): m.a[0]==BAILAR and m.senal(0); m.op==op and m.usa_servicio(m.a[0])
        else: raise Atasco(f'no se que hacer: {explica(op,m.a,None,None,False)} en {IDS[m.scn]} ({m.modo})')
    def pelea(s):
        m=s.m; k=2 if m.pis==0 and not m.arma else 1
        if s.pasa(k*TENEMIGO[m.gt>>4]/(1+(m.jug-1)*.6)): m.baja()
    def hasta(s,n,limite=1500):
        "juega hasta tener n misiones hechas"
        t=s.t
        while len(s.m.hechas)<n:
            s.paso()
            if s.t-t>limite: raise Atasco(f'atascado en {s.m.pc:04X} {explica(s.m.op,s.m.a,s.m.t,s.m.texto,False)}; {s.m.modo} {IDS[s.m.scn]} seg {s.m.seg}; {s.m.linea()!r}')
# ---------------------------------------------------------------- comprobador
def exige(c,*m):
    if not c: raise Mal(' '.join(map(str,m)))
def comprueba(b,M=None):
    M=M or MISIONES+ENCARGOS; n=0
    # --- el mapa ---
    for c in CALLES: exige(any(q in COCHES for q in c.split()),'calle sin ningun coche:',c)
    exige(sorted(PADRE.keys()|{q for c in CALLES for q in c.split()})==sorted(IDS),'pantallas sueltas o repetidas'); exige(all(sum(p==q for p in PADRE.values())<=1 for q in IDS),'solo una puerta por pantalla: la pista dice PUERTA y no cual')
    for p,l in enumerate(PARADA): exige(IDS[l] not in PADRE,'parada dentro de un edificio:',IDS[l])
    m=Motor(b); m.regla=0; m.op=O_IR; m.texto=None; m.t=None; m.mt=None; peor=0      # siguiendo la pista se llega de cualquier sitio a cualquier otro
    for d in range(33):
        for o in range(33):
            m.modo='pie'; m.scn=o; m.a=[d]; k=0; v=0
            while not (m.modo=='pie' and m.scn==d):
                p=m.pista(); k+=1; exige(k<70,'la pista no lleva de',IDS[o],'a',IDS[d]); exige(len(p)<=7,'pista larga',p)
                if m.modo=='coche':
                    if p==PISTAS[7]: m.modo='pie'; m.scn=PARADA[m.par(m.sitio())]
                    else: m.seg=(m.seg+1)%TRAMOS
                elif p==PISTAS[4]: m.modo='coche'; m.seg=2*m.par(m.scn); v+=1
                elif p in PISTAS[:2]: m.scn=b.orden[m.scn]&63
                elif p in PISTAS[2:4]: m.scn=next(q for q in range(33) if b.orden[q]&128 and b.orden[q]&63==m.scn)
                else: m.scn=next(q for q in range(33) if b.orden[q]==b.orden[m.scn]+(-1 if '<' in p else 1))
            exige(v<=1,'dos viajes en coche de',IDS[o],'a',IDS[d]); peor=max(peor,k)
    # --- los textos ---
    for q in IDS: exige(INGLES or NOMBRE[q].split()[0] in ('A','AL'),'el nombre va detras de "VE":',NOMBRE[q])
    def ancho(t,l,tipo=4): 
        w=len(t)-('_' in t)-('#' in t)-('*' in t); return w+(len(NOMBRE[IDS[l]]) if l is not None and l<33 else max(map(len,NOMBRE.values())))*('_' in t)+2*('#' in t)+len(TIPOS[tipo])*('*' in t)
    vistas=set(); casa={}
    for k,mi in enumerate(M):
        P=[p for p in mi.pasos if isinstance(p,Paso)]; quien=mi.titulo+':'; exige(len(mi.titulo)<=20,quien,'titulo largo'); hist=k<len(MISIONES); seguidas=0; ops=set(); sig=False; anterior=None; saltos=0
        exige(not hist or any(p.op==O_ELIGE for p in P),quien,'sin decision'); exige(not hist or mi.situacion and mi.giro and mi.decision,quien,'sin situacion, giro o decision')
        exige(P[-1].op in (O_FIN,O_REPITE),quien,'no acaba en FIN'); exige(sum(p.op==O_FIN for p in P)==1,quien,'un solo FIN')
        for p in P:
            op,a=p.op,p.args; l=a[0]&63 if a and op in (O_GUARDIAS,O_IR,O_ROBAR,O_LLEVAR,O_COGER,O_ELIMINAR,O_AGUANTAR,O_USAR,O_PERDER) else None; n+=1
            if op==O_SERVICIO: l=IDS.index(SITIO_SERVICIO[a[0]])
            if l is not None: exige(l<33 or l in (AZAR_A,AZAR_B) and not hist or l==NADA and op in (O_ROBAR,O_PERDER),quien,'pantalla que no existe:',l)
            seguidas=seguidas+1 if op==O_HABLA else seguidas if op in (O_ELIGE,O_MARCA,O_SALTA,O_BUSCA,O_DAR,O_HORA,O_REGLA) else 0; exige(seguidas<=4,quien,'mas de 4 lineas seguidas de charla')
            if op in (O_HABLA,O_CHARLA): exige(ancho(p.texto,None)<=38,quien,ancho(p.texto,None),'letras:',p.texto); exige(': ' in p.texto[:10],quien,'falta quien habla:',p.texto); exige(not set('_#*')&set(p.texto),quien,'_, # y * solo en objetivos')
            elif op==O_ELIGE: exige(len(p.texto)<=38 and p.texto[:2]=='< ' and p.texto[-2:]==' >' and '  ' in p.texto,quien,'opciones mal puestas:',len(p.texto),p.texto); exige(a[0]==0 or f'${a[0]*100}' in p.texto,quien,'la opcion no dice lo que cuesta')
            elif op>=O_IR:
                t=p.texto or OBJ[op]; tipo=4 if op==O_ROBAR and l==NADA else a[0]>>6 if op in (O_ROBAR,O_LLEVAR) else a[0]>>4 if op==O_EMBESTIR else 0
                exige(ancho(t,l,tipo)<=26,quien,'objetivo de',ancho(t,l,tipo),'letras:',t); exige('_' not in t or l not in (None,NADA),quien,'_ sin sitio:',t)
            if op==O_ROBAR and l!=NADA: exige(COCHES.get(IDS[l])==a[0]>>6,quien,f'en {IDS[l]} no hay {NTIPO[a[0]>>6]}')
            if op==O_LLEVAR: exige(l>=33 or l in PARADA and PARADA.index(l)==b.parada[l]&31,quien,'ahi no se puede bajar del coche'); exige(anterior and anterior.op==O_ROBAR and anterior.args[0]>>6==a[0]>>6 and anterior.args[0]&63!=NADA,quien,'LLEVAR tiene que ir detras de ROBAR el mismo tipo'); exige(p.punto,quien,'LLEVAR sin punto de control: si te detienen, sin coche')
            if op==O_AGUANTAR: exige(p.t and p.t<128,quien,'AGUANTAR necesita segundos'); exige(p.punto,quien,'AGUANTAR sin punto de control')
            if op==O_META: exige(p.t and p.t<128 and a[0]>>4,quien,'META necesita reloj'); 
            if op in (O_ELIMINAR,O_GUARDIAS) and a[1]&15!=SEGUN_RONDA: exige(0<a[1]&15<=8,quien,'cuantos enemigos?')
            if op==O_BUSCA and a[0]>=2: sig=True
            if op==O_MARCA: casa[a[0]]=k
            if op==O_SI: exige(a[0] in casa and casa[a[0]]<=k,quien,'marca que nadie pone:',a[0])
            if hist and op in (O_USAR,O_COGER,O_ELIMINAR,O_AGUANTAR,O_SERVICIO): vistas.add((k,op,l))
            if op>=O_IR: anterior=p
    # ninguna situacion se repite: mismo tipo de paso en la misma pantalla, en dos misiones distintas
    r={}
    for k,op,l in vistas: r.setdefault((op,l),set()).add(k)
    for (op,l),ks in r.items(): exige(len(ks)==1,'situacion repetida:',OPS[op],IDS[l],'en',[M[k].titulo for k in ks])
    usadas={M_ for M_ in casa}; leidas={p.args[0] for mi in M for p in mi.pasos if isinstance(p,Paso) and p.op==O_SI}; exige(usadas==leidas,'marcas que se ponen y no se leen:',usadas-leidas)
    pis={p.args[0]&63 for mi in M[:len(MISIONES)] for p in mi.pasos if isinstance(p,Paso) and p.op in (O_IR,O_ROBAR,O_LLEVAR,O_COGER,O_ELIMINAR,O_AGUANTAR,O_USAR,O_PERDER)}|{IDS.index(q) for q in SITIO_SERVICIO}
    return dict(pasos=n,pistas=peor,sin_ir=[q for i,q in enumerate(IDS) if i not in pis])
def caminos(b,k):
    "todas las combinaciones de marcas que mira la mision k y de decisiones: (marcas, decisiones)"
    P=[p for at,q,p in b.lista if q==k]; ms=sorted({p.args[0] for p in P if p.op==O_SI}-{p.args[0] for p in P if p.op==O_MARCA}); ne=sum(p.op==O_ELIGE for p in P)
    for a in range(1<<len(ms)):
        for e in range(1<<ne): yield sum(1<<ms[i] for i in range(len(ms)) if a>>i&1),[e>>i&1 for i in range(ne)]
def empieza_en(k):
    "pantalla donde acaba la mision anterior"
    if k==0: return 0
    r=0
    for p in (MISIONES+ENCARGOS)[k-1].pasos:
        if isinstance(p,Paso) and p.op in (O_IR,O_LLEVAR,O_COGER,O_ELIMINAR,O_AGUANTAR,O_USAR) and p.args[0]&63<33: r=p.args[0]&63
        elif isinstance(p,Paso) and p.op==O_SERVICIO: r=IDS.index(SITIO_SERVICIO[p.args[0]])
    return r
def una(b,k,marcas=0,dec=(),jug=1,torpe=1.2,cash=BILLETE,semilla=1,ronda=0,desde=None):
    m=Motor(b,b.ini[k],jug,ronda,random.Random(semilla),marcas=marcas,cash=cash,scn=empieza_en(k) if desde is None else desde); return m,Jugador(m,lambda i:dec[i] if i<len(dec) else 0,torpe)
def simula(b,ver=print):
    "la historia seguida y luego cada mision por todos los caminos: duraciones, sitios, holgura de los relojes"
    m=Motor(b); j=Jugador(m); T=[]; D=[]
    while len(m.hechas)<b.nm+b.ne:
        k=len(m.hechas); j.hasta(k+1); T.append((k,j.t)); D.append(m.cash)
    exige(not m.fallos,'el jugador de prueba falla:',m.fallos); ant=0; R=[]
    for k,t in T:
        si_=[IDS[l] for q,l in j.sitios if ant<=q<t]; mo=[]; 
        for q,x in j.modos:
            if ant<=q<t and x not in mo: mo.append(x)
        R.append(dict(titulo=b.nombres[k],seg=t-ant,acaba=t,sitios=si_,modos=mo,dinero=D[k],dif=(MISIONES+ENCARGOS)[k].dif)); ant=t
    pri={l for q,l in j.sitios if q<=300}; mod={x for q,x in j.modos if q<=300}-{'andar'}; exige(len(pri)>=5 and len(mod)>=4,'los primeros 5 minutos son pobres:',pri,mod)
    H=[]
    for k in range(b.nm+b.ne):
        for ma,dec in caminos(b,k):
            for torpe in (1.0,1.35):
                for jug in (1,2):
                    m,j2=una(b,k,ma,dec,jug,torpe); q0=None; t0=None
                    while not m.hechas:
                        if m.pc!=q0: q0=m.pc; t0=m.mt
                        o=m.op; j2.paso()
                        if m.pc!=q0 and t0 and m.sobra and o!=O_AGUANTAR and o not in MODAL and torpe>1: H.append((m.sobra/t0,k,q0,m.sobra,t0))
                        exige(j2.t<900,'no acaba:',b.nombres[k],ma,dec)
                    exige(not m.fallos,'reloj imposible para un jugador torpe:',b.nombres[k],ma,dec,m.fallos)
    ver(f'primeros 5 minutos: {len(pri)} pantallas y {len(mod)} formas de jugar: {", ".join(sorted(mod))}'); ver('  # misión            dura  acaba dif dinero  pantallas / formas de jugar')
    for i,r in enumerate(R): ver(f' {i+1:2} {r["titulo"]:16} {r["seg"]:5.0f}s {r["acaba"]/60:5.1f}m {r["dif"]:3} ${r["dinero"]:<5} {len(set(r["sitios"])):2} {" ".join(dict.fromkeys(r["sitios"]))} / {", ".join(r["modos"])}')
    justo={}
    for x in H: justo[x[1:3]]=min(x,justo.get(x[1:3],x))
    ver('relojes (jugador torpe, un 35 % más lento): '+'; '.join(f'{b.nombres[k]}, {explica(*lee(b,q)[:3],None,False)}: sobran {a} de {t}' for _,k,q,a,t in sorted(justo.values())))
    return R,j,H
ESTROPICIOS='muerte detenido visto irse dos-pantallas pasarse bajarse otro-coche sin-balas sin-dinero cinco-barras dormirse tres-muertes agua comprar-y-morir'.split()
def estropea(m,j,q,r):
    if q=='muerte': m.fallo(0)
    elif q=='detenido': m.fallo(1)
    elif q=='tres-muertes':
        for _ in range(3): m.fallo(0)
    elif q=='visto': m.visto()
    elif q=='agua': m.agua()
    elif q in('irse','dos-pantallas') and m.modo=='pie':
        for _ in range(1+(q!='irse')):
            o=m.b.orden; v=[k for k in range(33) if o[k]==m.b.orden[m.scn]+1 or o[k]==o[m.scn]-1 and not o[k]&128 or o[k]&128 and o[k]&63==m.scn] if not o[m.scn]&128 else [o[m.scn]&63]+[k for k in range(33) if o[k]&128 and o[k]&63==m.scn]
            v=[k for k in v if k!=m.scn and (o[k]&128 or o[m.scn]&128 or o[k]>>4==o[m.scn]>>4)]; m.op not in MODAL and m.pantalla(r.choice(v))
    elif q=='pasarse' and m.modo=='coche':
        for _ in range(r.randrange(1,20)): m.tramo()
    elif q=='bajarse' and m.modo=='coche' and m.op not in MODAL:
        if m.puede_bajar(): m.pantalla(PARADA[m.seg>>1])
    elif q=='otro-coche' and m.op not in MODAL:
        if m.modo=='pie': m.scn=raiz_n(m,m.scn); m.al_volante(r.randrange(4))
        elif m.puede_cambiar(): m.al_volante(r.randrange(4))
    elif q=='sin-balas': m.pis=0; m.arma=0
    elif q=='comprar-y-morir': m.compra(r.randrange(4)); m.fallo(0)
    elif q=='sin-dinero': m.cash=0
    elif q=='cinco-barras': m.senal(5)
    elif q=='dormirse':
        for _ in range(260): m.segundo()
def raiz_n(m,l): return m.raiz(l)
def aguanta(b,ver=print,veces=1):
    "en cada paso de cada mision y por cada camino, un estropicio (o varios al azar); luego se sigue jugando y hay que acabar"
    n=0; peor=(0,'')
    for k in range(b.nm+b.ne):
        for ma,dec in caminos(b,k):
            m,j=una(b,k,ma,dec,1); pcs=[]
            while not m.hechas:
                if m.pc not in pcs: pcs.append(m.pc)
                j.paso()
            for pc in pcs:
                for q in ESTROPICIOS:
                    r=random.Random(pc*31+len(q)); m,j=una(b,k,ma,dec,1+(pc&1),cash=0 if q=='sin-dinero' else BILLETE)
                    while not m.hechas and m.pc!=pc: j.paso()
                    if m.hechas: continue
                    t=j.t; estropea(m,j,q,r); j.k=0 if m.op in (O_TITULO,) else j.k
                    try: j.hasta(1)
                    except Atasco as e: raise Mal(f'SIN SALIDA: {b.nombres[k]}, paso {pc:04X}, {q}: {e}')
                    n+=1; peor=max(peor,(j.t-t,f'{b.nombres[k]} {q}'))
    r=random.Random(7); m=Motor(b); j=Jugador(m,lambda i:r.randrange(2),1.2); u=0                # y la partida entera a golpes: un estropicio al azar cada poco
    for v in range(veces*3):
        m=Motor(b,jugadores=1+v%2,azar=random.Random(v)); j=Jugador(m,lambda i:r.randrange(2),1.2)
        while len(m.hechas)<b.nm+2*b.ne:
            h=len(m.hechas); t=j.t; x=0
            while len(m.hechas)==h:
                if r.random()<.02 and x<12: estropea(m,j,r.choice(ESTROPICIOS),r); x+=1; u+=1
                else: j.paso()
                if j.t-t>6000: raise Mal(f'SIN SALIDA jugando a golpes: {b.nombres[h] if h<len(b.nombres) else h} {m.linea()!r}')
    ver(f'{n} estropicios de {len(ESTROPICIOS)} clases, uno por paso y camino, y {u} al azar en {veces*3} partidas enteras: siempre hay salida. La vuelta mas larga, {peor[0]:.0f} s hasta acabar ({peor[1]})')
def traza(b,k,marcas=0,dec=()):
    "la mision k jugada por el jugador de prueba: cada suceso que recibe el motor y como queda"
    m,j=una(b,k,marcas,dec); out=[]
    for n in 'seguir elegir segundo pantalla al_volante tramo senal caja agua baja boton usa_servicio compra pinta visto golpe puerta patrulla distancia'.split():
        def env(f,n=n):
            def g(*a):
                if m.hechas: return
                f(*a); out.append(dict(suceso=n,args=list(a),pc=m.pc-b.ini[k],linea=m.linea(),sig=m.sig,dinero=m.cash,reloj=m.mt,faltan=m.n))
            return g
        setattr(m,n,env(getattr(m,n)))
    while not m.hechas: j.paso()
    return out
# ---------------------------------------------------------------- lo que sale de los datos en docs/MISIONES.md
def necesita():
    "lo que las misiones le piden a cada pantalla: sitios de caja, enemigos y coche"
    r={q:dict(cajas=0,enemigos=set(),usos=[]) for q in IDS}
    for mi in MISIONES+ENCARGOS:
        for p in mi.pasos:
            if not isinstance(p,Paso) or not p.args or p.args[0]&63>32: continue
            l,h=IDS[p.args[0]&63],p.args[0]>>6
            if p.op==O_COGER: r[l]['cajas']=max(r[l]['cajas'],h+1); r[l]['usos'].append(f'{mi.titulo}: coger {h+1}')
            elif p.op==O_USAR: r[l]['cajas']=max(r[l]['cajas'],h+1 if h<3 else 0); r[l]['usos'].append(f'{mi.titulo}: mantener botón en caja {h}' if h<3 else f'{mi.titulo}: contacto')
            elif p.op in (O_ELIMINAR,O_AGUANTAR,O_GUARDIAS): r[l]['enemigos'].add(NENEMIGO[p.args[1]>>4]); r[l]['usos'].append(f'{mi.titulo}: '+('vigilancia' if p.op==O_GUARDIAS else 'pelea'))
    return r
def docs(b):
    exige(not INGLES,'docs/MISIONES.md va en espanol: compila antes en espanol (tools/build.sh)')
    f=RAIZ+'/docs/MISIONES.md'; s=open(f).read(); R,_,H=simula(b,lambda *_:None); o=[]
    for k,mi in enumerate(MISIONES+ENCARGOS):
        if k==b.nm: o+=['### Encargos sin fin','','Van en rueda después de la historia; al acabar el último empieza otra ronda. Los sitios `azar A` y `azar B` se sortean en cada título.','']
        o.append(f'#### {k+1}. {mi.titulo}' if k<b.nm else f'#### Encargo {k-b.nm+1}: {mi.titulo}'); o.append('')
        if k<b.nm: o+=[f'Dificultad {mi.dif} de 10 · unos {R[k]["seg"]:.0f} s · {", ".join(R[k]["modos"])}  ',f'**Situación:** {mi.situacion}  ',f'**Giro:** {mi.giro}  ',f'**Decisión:** {mi.decision}','']
        else: o+=[mi.situacion,'']
        o+=['| Byte | Paso | Texto |','|---|---|---|']; fin_=(b.ini+[len(b.guion)])[k+1]
        for at,q,p in b.lista:
            if q!=k: continue
            op,a,t,x,pt,_=lee(b,at); d=''
            if op in (O_ELIGE,O_SI): d=f' → {at+2+a[1]:04X}'
            if op==O_SALTA: d=f' → {at+1+a[0]:04X}'
            e=explica(op,a,t,None,False).rstrip()
            if x is None and op>=O_IR: x='*'+OBJ[op].replace('_',NOMBRE[IDS[a[0]&63]] if op not in (O_SERVICIO,) and a and a[0]&63<33 else NOMBRE[SITIO_SERVICIO[a[0]]] if op==O_SERVICIO else '…').replace('*',TIPOS[4 if a[0]&63==NADA else a[0]>>6]).replace('#','n')+'*'
            o.append(f'| {at:04X} | {"**●** " if pt else ""}{e}{d} | {x or ""} |')
        o.append('')
    ini,fin_='<!-- guion: lo escribe tools/mundo.py docs -->','<!-- fin del guion -->'; exige(ini in s and fin_ in s,'faltan las marcas en docs/MISIONES.md')
    s=s[:s.index(ini)+len(ini)]+'\n\n'+'\n'.join(o)+'\n'+s[s.index(fin_):]
    q=['| Pantalla | Coche | Sitios de caja | Enemigos | Para qué |','|---|---|---|---|---|']
    for l,v in necesita().items():
        c=NTIPO[COCHES[l]] if l in COCHES else ''
        if c or v['usos']: q.append(f'| {l} | {c} | {v["cajas"] or ""} | {", ".join(sorted(v["enemigos"]))} | {"; ".join(dict.fromkeys(v["usos"]))} |')
    ini,fin_='<!-- pantallas: lo escribe tools/mundo.py docs -->','<!-- fin de pantallas -->'; s=s[:s.index(ini)+len(ini)]+'\n'+'\n'.join(q)+'\n'+s[s.index(fin_):]
    q=['| # | Misión | Dif. | Dura | Acaba en | Formas de jugar |','|---|---|---|---|---|---|']+[f'| {i+1} | {r["titulo"]} | {r["dif"]} | {r["seg"]:.0f} s | {r["acaba"]/60:.1f} min | {", ".join(r["modos"])} |' for i,r in enumerate(R[:b.nm])]
    ini,fin_='<!-- ritmo: lo escribe tools/mundo.py docs -->','<!-- fin del ritmo -->'; s=s[:s.index(ini)+len(ini)]+'\n'+'\n'.join(q)+'\n'+s[s.index(fin_):]
    open(f,'w').write(s); print('docs/MISIONES.md al dia')
if __name__=='__main__':
    orden=sys.argv[1] if len(sys.argv)>1 else ''
    try:
        b=compila(); escribe(b); c=comprueba(b); nt=sum(len(b.cod[p.texto]) for _,_,p in b.lista if p.texto is not None)
        if orden!='traza': print(f'mundo: {b.total} bytes ({nt} de textos del guion, {len(b.guion)-nt} de pasos, {2*len(b.pares)} de parejas, {sum(len(t) for _,t,_ in b.grupos)} de nombres y avisos, {b.total-len(b.guion)-2*len(b.pares)-sum(len(t) for _,t,_ in b.grupos)} de tablas); {b.crudo} letras; {b.nm} misiones y {b.ne} encargos, {c["pasos"]} pasos; ninguna mision manda a {" ".join(c["sin_ir"])}')
        if b.total>=3072: print('AVISO: pasa de 3 KB')
        if orden=='simula': simula(b)
        elif orden=='aguanta': aguanta(b)
        elif orden=='traza':
            for l in traza(b,int(sys.argv[2])-1): print(json.dumps(l,ensure_ascii=False))
        elif orden=='docs': docs(b)
    except (Mal,Atasco) as e: print('MAL:',e); sys.exit(1)
