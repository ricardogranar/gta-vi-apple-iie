# UN JUGADOR AUTOMATICO: juega con la palanca y los botones (o el teclado), sin escribir nada en la memoria del juego; solo la mira.
# Es la libreria de tools/historia.py y de las pruebas de las misiones.
#   J().empieza(); j.juega(hasta=lambda j: ...)
# El movimiento a pie se planea con una copia exacta de updnora y findplat (src/foot.s): se busca el camino mas corto en fotogramas y, si un
# golpe lo desvia, se vuelve a buscar.
import sys,os,re,json,collections,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from driver import G
import mundo as m
F=None; PAR=None
def fichas():
    global F
    if F is None: F={v['n']:v['ficha'] for v in json.load(open('build/escenas.json')).values()}
    return F
BALA={0:28,1:36,2:24,3:22,4:10,5:0,6:15,7:13}
class Atasco(Exception): pass
# --- fisica a pie ---
def sitio_propio(n,T=[]):      # donde queda tu coche en las paradas que no traen uno (0: no cabe, hay que ir al de al lado)
    if not T: t=open('build/ciudad.inc').read(); T.extend(int(x,16) for x in re.findall(r'\$([0-9A-F]{2})',t[t.index('cochx:'):])[:33])
    return T[n]
def suelo(f,x,p,y):      # findplat
    t=x>>1; c=lambda a: p<=a<=y
    for i in range(16,34,3):
        if not f[i]: break
        if c(f[i]) and f[i+1]<=t<f[i+2]: return f[i]
    for i in (14,12):
        if f[i]<=t<f[i+1]: return None
    return 148 if c(148) else None
def paso(f,s,dx,dy):     # un fotograma: s=(x,y,vy,en el suelo); dy -1 salta, 1 se descuelga. x=None: ha salido por un lado
    x,y,v,g=s; x+=5*dx
    if x<10:
        if f[1]!=255: return ('iz',)
        x=10
    elif x>=270:
        if f[2]!=255: return ('de',)
        x=269
    if g:
        if dy<0: g=0; v=-8
        elif dy>0 and y!=148: y+=1; g=0; v=1
        else:
            if suelo(f,x,y,y) is None: return (x,y,1,0)
            return (x,y,v,1)
    p=y; y+=v
    if v<0:
        v+=1
        if y<42: y=42; v=0
    else:
        if v<9: v+=1
        q=suelo(f,x,p,y)
        if q is not None: return (x,q,0,1)
    return (x,y,v,0)
def camino(f,s,meta,tope=60000,cae=False,evita=None):
    "acciones (dx,dy) hasta que meta(s); None si no se puede"
    A=((1,0),(-1,0),(0,0),(1,-1),(-1,-1),(0,-1),(0,1)); V=((1,0),(-1,0),(0,0)); de={s:None}; Q=collections.deque([s])
    while Q and len(de)<tope:
        s=Q.popleft()
        for a in (A if s[3] else V):
            n=paso(f,s,*a)
            if n in de: continue
            if len(n)>1 and n[1]>=157 and not cae: continue
            de[n]=(s,a)
            if meta(n):
                r=[]
                while de[n]: n,a=de[n]; r.append(a)
                return r[::-1]
            if len(n)>1 and n[1]<157: Q.append(n)
    return None
def firme(f,x,y,k=7): return suelo(f,max(0,x-k),y,y) is not None and suelo(f,min(279,x+k),y,y) is not None      # no esta en un borde
class J(G):
    def __init__(s,modo='block',two=False,jason=False,tecla=False,elige=None,ver=False,**k):
        super().__init__(modo,**k); s.two=two; s.jason=jason; s.tecla=tecla; s.elige=elige or (lambda h: 0); s.ver=ver; s.log=[]; s.fallos=0; s.rep0=0; s.kd=0; s.R=random.Random(7); s.campos=0; s.plan=[]; s.pl=None; s.t0=0; s.kk=None; s.disp=0; s.huye=0; s.lado=0; s.paz=False; s.km=0
        s.saltos=0; s.vistas=set(); s.usadas=set()
    # --- mirar ---
    def _bloque(s):
        L=s.L; s.z=s.pk(0,256); s.b=s.pk(0x1A00,1536)
    def v(s,n,k=1):
        a=s.a(n); q=s.z if a<256 else s.b; a-=0 if a<256 else 0x1A00; r=q[a:a+k]; return r[0] if k==1 else r
    def mira(s):
        s._bloque(); v=s.v
        s.scn,s.mop,s.fmode,s.mhec,s.sig,s.hp,s.dwn=(v(n) for n in ('scn','mop','fmode','mhec','sig','hp','dwn')); s.x=v('nx',2)[0]+256*v('nx',2)[1]; s.y=v('ny'); s.vy=v('vy'); s.ngr=v('ngr'); s.marg=v('marg',2); s.msit=v('msit'); s.f=v('escd',48)
        s.mpc=v('mpc',2)[0]+256*v('mpc',2)[1]; r=v('mrep'); s.fallos+=max(0,r-s.rep0); s.rep0=r; return s
    def sg1(s,q): return q-256*(q>127)
    # --- mandos ---
    def palo(s,dx=0,dy=0):
        if not s.tecla: s.joy(127+128*dx if dx>0 else 127+127*dx,255 if dy>0 else 0 if dy<0 else 127); return
        k=0x0b if dy<0 else 0x0a if dy>0 else 0x15 if dx>0 else 8 if dx<0 else 0
        if dy==0 and dx and s.kk==0x5A and s.kd==dx: return        # sigue corriendo: la direccion dura mientras haya algo pulsado
        if dy==0: s.kd=dx
        if k!=s.kk: s.c(f'hold {k:x}'); s.kk=k
    def bot(s,b,on):
        if not s.tecla: s.c(f'btn {b} {int(on)}'); return
        k=(0x20 if b else 0x5A) if on else 0
        if k!=s.kk: s.c(f'hold {k:x}'); s.kk=k
    def f1(s,n=1): s.dos(); s.fl(n); return s.mira()
    def dos(s):
        "el segundo jugador, con el teclado: dispara a lo que tiene a su altura y va a levantar al primero"
        if not s.two or s.fmode or s.tecla: return
        if s.km: s.km=0; s.kd=None                       # al bajarse suelta la tecla con la que llevaba la mira
        k=0; v=s.v; b=s.a('p2blk'); q=s.z[b:b+21]; x=q[0]+256*q[1]; y=q[2]; s.k2=not getattr(s,'k2',False)
        if not q[12] and s.mop>=m.O_IR and not v('mavt'):
            E=[e for e in s.enemigos() if e['m']!=4 and -22<=e['y']-y<30 and 8<=e['x']<=272]
            if s.dwn and s.y==y: k=0x15 if s.x>x else 8
            elif E and not (s.v('mreg')&1 and s.scn==s.v('mgl')) and not s.paz:
                d=min((e['x']-x for e in E),key=abs)
                if q[4]!=(0 if d>0 else 1): k=0x15 if d>0 else 8
                elif abs(d)<160: k=0x5A if s.k2 else 0
        if k!=getattr(s,'kd',0): s.c(f'hold {k:x}'); s.kd=k
    def toca(s,b=1,n=2): s.bot(b,1); s.fl(n); s.bot(b,0); s.fl(1)
    def suelta(s): s.kd=0; s.c(*(['hold 0'] if s.two and not s.tecla else [])); s.palo(); s.bot(0,0); s.bot(1,0); s.disp=0
    def cuenta(s,t):
        if s.ver: print(t,flush=True)
        s.log.append(t)
    def empieza(s):
        s.boot(two=s.two,jason=s.jason); s.mira(); s.t0=s.regs()[0]; return s
    def reloj(s): return (s.regs()[0]-s.t0)/1015625
    # --- a pie ---
    def ir_a(s,meta,cae=False):
        "un fotograma del camino a meta (funcion del estado). Devuelve False si no hay camino"
        e=(s.x,s.y,s.sg1(s.vy) if not s.ngr else 0,1 if s.ngr else 0)
        if s.pl is None or s.pl[0]!=e or not s.plan or s.pl[1] is not meta.__code__ or s.pl[2]!=s.scn or s.pl[3]!=meta.__defaults__:
            q=(meta.__code__,s.scn,meta.__defaults__); s.nt=getattr(s,'nt',0)+1; no=s.__dict__.setdefault('no',{})
            if no.get(q,-99)>s.nt: return False                  # hace poco no habia camino: buscarlo otra vez es lo mas lento de todo
            s.plan=camino(s.f,e,meta,cae=cae)
            if s.plan is None: s.plan=[]; s.pl=None; no[q]=s.nt+12; return False
            if not s.plan: return True
        a=s.plan.pop(0); n=paso(s.f,e,*a); s.palo(*a); s.fuego(a[0]); s.f1(); s.pl=(n,meta.__code__,s.scn,meta.__defaults__)
        return True
    def fuego(s,dx):
        "va corriendo o por el aire hacia uno que tiene a su altura: dispara sin pararse"
        if s.paz or s.v('mreg')&1 and s.scn==s.v('mgl') or not (s.v('bal') if s.v('arm') else s.v('pis')): return
        der=dx>0 if dx else s.v('face')==0; on=any(e['m']!=4 and -20<=e['y']-s.y<28 and 0<(e['x']-s.x)*(1 if der else -1)<130 for e in s.enemigos())
        if s.tecla:
            if on and dx and s.kd==dx and s.kk==(0x15 if dx>0 else 8): s.c('hold 5a'); s.kk=0x5A
            elif s.kk==0x5A and not (on and s.v('arm')==1): s.c('hold 0'); s.kk=0
            return
        s.disp=1 if on and (s.v('arm')==1 or not s.disp) else 0; s.bot(0,s.disp)
    def en(s,x,y,d=7): return s.y==y and s.ngr and abs(s.x-x)<=d
    def a_punto(s,x,y,d=7): return s.ir_a(lambda q,x=x,y=y,d=d: len(q)>1 and q[3] and q[1]==y and abs(q[0]-x)<=d)
    def enemigos(s):
        r=[]
        for q in ('g','g2'):
            if s.v(q+'on'): r.append(dict(x=s.v(q+'x',2)[0]+256*s.v(q+'x',2)[1]-(65536 if s.v(q+'x',2)[1]>127 else 0),y=s.v(q+'y'),m=s.v(q+'mode'),st=s.v(q+'st'),d=s.v(q+'dir'),hp=s.v(q+'hp'),cl=s.v(q+'cl'),tr=s.v(q+'tr')))
        return r
    def balas(s):
        r=[]
        for i in (2,3):
            if s.v('blf',4)[i]: r.append((s.v('bxl',4)[i]+256*s.sg1(s.v('bxh',4)[i]),s.v('byy',4)[i],s.v('bdr',4)[i],BALA[s.v('bwp',4)[i]],s.v('blf',4)[i]))
        return r
    def esquiva(s):
        "salta si una bala va a llegar mientras esta en el aire"
        if not s.ngr: return False
        for x,y,d,v,l in s.balas():
            if not 0<=s.y-y-8<40: continue
            q=(s.x-x)*(-1 if d else 1)
            if q>-8 and 2<=q/v<=6 and l*v>=q-20: s.bot(0,0); s.disp=0; s.palo(0,-1); s.saltos+=1; s.f1(); s.palo(); return True
        return False
    def pelea(s,cerca=250):
        "un fotograma de combate; False si no hay nadie con quien pelear"
        E=[e for e in s.enemigos() if e['m']!=4 and -5<=e['x']<=285 and abs(e['x']-s.x)<=cerca]
        if s.esquiva(): return True
        if not E: return False
        c=(s.y,s.v('pis'),s.v('bal'),s.hp,tuple((e['x'],e['y'],e['hp']) for e in E)); x0=getattr(s,'px0',-99)      # en un saliente con el otro justo debajo se quedaba yendo y viniendo: se va a otro sitio
        if c!=getattr(s,'pq',None) or abs(s.x-x0)>12: s.pq=c; s.px0=s.x; s.pn=0
        s.pn+=1
        if s.pn>90 or getattr(s,'huye',0)>0:
            s.huye=(s.huye if s.pn<=90 else 45)-1; s.pn=0; s.bot(0,0); s.disp=0; e=E[0]
            if s.ir_a(lambda q,x=e['x']//8*8,y=e['y']: len(q)>1 and q[3] and q[1]==y and 40<=abs(q[0]-x)<=90): return True
            s.palo(1 if s.x<140 else -1); s.f1(); return True
        arma=s.v('arm'); balas=s.v('bal') if arma else s.v('pis'); alc={0:165,1:140,2:85}[arma] if balas else 24
        if balas and s.fallos: alc-=(s.fallos*37)%60                 # si ha fallado, prueba otra distancia
        tiro=[e for e in E if -22<=e['y']-s.y<30]
        e=min(tiro,key=lambda e: abs(e['x']-s.x)) if tiro else None
        if tiro and s.ngr and firme(s.f,s.x,s.y,7 if s.v('face')==(0 if e['x']>s.x else 1) else 13):
            d=e['x']-s.x; der=d>0
            if abs(d)<12:                                        # encima: se aparta
                k=40 if e['x']<140 else -40
                for q in (s.x+k,s.x-k,s.x+k/2,s.x-k/2):
                    q=int(q)
                    if 12<=q<=268 and firme(s.f,q,s.y) and s.a_punto(q,s.y,8): return True
            if abs(d)>=8 and s.v('face')!=(0 if der else 1): s.bot(0,0); s.disp=0; s.palo(1 if der else -1); s.f1(); s.palo(); return True
            if abs(d)<=alc:
                s.palo()
                if s.disp and arma!=1: s.bot(0,0); s.disp=0
                else: s.bot(0,1); s.disp=1
                s.f1(); return True
            s.bot(0,0); s.disp=0; q=e['x']-(alc-20)*(1 if der else -1); 
            if s.a_punto(max(15,min(262,q)),s.y,8): return True
            if s.a_punto(max(15,min(262,q)),s.y,30): return True
        s.bot(0,0); s.disp=0
        e=min(E,key=lambda e: abs(e['x']-s.x)+2*abs(e['y']-s.y))
        def alli(q,x=e['x']//8*8,y=e['y'],a=alc,f=tuple(s.f)): return len(q)>1 and q[3] and -22<=y-q[1]<30 and 20<=abs(q[0]-x)<=a-10 and firme(f,q[0],q[1],14)
        if s.ngr and s.en_meta(alli): s.palo(); s.f1(); return True
        if s.ir_a(alli): return True
        if s.ir_a(lambda q,x=e['x']//8*8,y=e['y'],a=alc: len(q)>1 and q[3] and -22<=y-q[1]<30 and abs(q[0]-x)<=a-10): return True
        return False
    def en_meta(s,f): return f((s.x,s.y,0,s.ngr))
    # --- por la ciudad ---
    def ruta(s,a,mal=None):
        "primer tramo para ir a pie de la pantalla actual a la a: ('iz',), ('de',), ('pu',i), ('az',); None: no se puede a pie"
        F=fichas(); de={s.scn:None}; Q=collections.deque([s.scn])
        while Q:
            n=Q.popleft(); f=F[n]
            if n==a:
                r=None
                while de[n]: n,r=de[n][0],de[n][1]
                return r or ('ya',)
            for q,k in ((f[1],('iz',)),(f[2],('de',)),(f[3],('az',)),(f[6],('pu',4)),(f[9],('pu',7))):
                if q<128 and q not in de: de[q]=(n,k); Q.append(q)
        return None
    def calle(s,n):
        F=fichas(); de={n}; Q=[n]
        while Q:
            f=F[Q.pop()]
            for q in (f[1],f[2],f[3],f[6],f[9]):
                if q<128 and q not in de: de.add(q); Q.append(q)
        return de
    def coche_en(s,n): f=fichas()[n]; t=s.v('ctuy')==n and not f[10] and sitio_propio(n); return (f[10] or t),(s.v('ctut') if t else f[11])
    def cerca_coche(s,tipo=None):
        c=[]
        for n in s.calle(s.scn):
            x,t=s.coche_en(n)
            if x and (tipo is None or t==tipo): c.append(n)
        if not c: return None
        F=fichas(); d={s.scn:0}; Q=collections.deque([s.scn])
        while Q:
            n=Q.popleft()
            for q in (F[n][1],F[n][2],F[n][3],F[n][6],F[n][9]):
                if q<128 and q not in d: d[q]=d[n]+1; Q.append(q)
        return min(c,key=lambda n:d.get(n,99))
    def tramo(s,k):
        "un fotograma hacia la salida k"
        if k[0]=='iz': return s.ir_a(lambda q: q==('iz',))
        if k[0]=='de': return s.ir_a(lambda q: q==('de',))
        if k[0]=='pu':
            x,y=2*s.f[k[1]],s.f[k[1]+1]
            if s.en(x,y,10): s.palo(); s.toca(); s.mira(); return True
            return s.a_punto(x,y,8)
        if k[0]=='az':
            pl=[(s.f[i+1]*2,s.f[i+2]*2) for i in range(16,34,3) if s.f[i]==64]
            if s.y==64 and s.ngr: s.palo(); s.toca(); s.mira(); return True
            return s.ir_a(lambda q: len(q)>1 and q[3] and q[1]==64)
    def ve(s,a):
        "un paso hacia la pantalla a, a pie o en coche"
        if s.scn==a and not s.fmode: return True
        r=s.ruta(a)
        if r: return s.tramo(r)
        return s.al_coche()
    def al_coche(s,tipo=None):
        n=s.cerca_coche(tipo)
        if n is None: n=s.cerca_coche()
        if n!=s.scn: return s.tramo(s.ruta(n))
        x=2*s.f[10]
        if s.en(x,148,30):
            s.palo(); s.toca(1,2)
            for _ in range(60):
                s.f1()
                if s.fmode: return True
            return True
        return s.a_punto(x,148,24)
    # --- al volante ---
    def conduce(s,parada=None):
        "un fotograma de la carretera viva: esquiva, busca lo que pide el paso, dispara a la patrulla y salta de coche si el suyo no da mas"
        v=s.v; op=s.mop; px=s.sg1(v('px')); spd=v('spd'); seg=v('seg'); lim=v('pxl')-7; pst=v('pst'); per=v('persec'); lento=v('hits')>=6; gas=-1; s.nc=getattr(s,'nc',0)+1; ini=lento
        ok,ty,oz,ox,pb=(v(n,8) for n in ('ok','otyp','oz','ox','pbaj')); hw=s.pk(0xD30+74); marca=op in (m.O_EMBESTIR,m.O_SEGUIR) and s.pk('obst'); mal=[]; meta=0; peso=.6; quiero=None
        if s.km and not (s.two and pst): s.km=0; s.c('hold 0')
        for i in (4,7):
            if ok[i]!=3: continue
            u=s.sg1(ox[i])*hw/64
            if ty[i]==5 or i==4 and marca and op==m.O_EMBESTIR:
                if op in (m.O_META,m.O_EMBESTIR): meta=u; peso=1.5
                continue
            if oz[i]<(170 if ty[i]==4 else 110) and pb[i]<14: mal.append((u,38 if ty[i]==4 else 29))
        c=[t for t in range(-lim,lim+1,3) if all(abs(t-u)>k for u,k in mal)] or [max(range(-lim,lim+1,3),key=lambda t:min(abs(t-u) for u,_ in mal))]
        t=min(c,key=lambda t:abs(t-meta)*(peso if mal else 2)+abs(t-px)); dx=1 if px<t-3 else -1 if px>t+3 else 0
        if parada is not None and seg//2>=parada and seg//8==parada//4:
            if spd<13: s.palo(); s.toca(); s.f1(2); return
            gas=1
        if op==m.O_SEGUIR and marca: z=oz[4]; gas=-1 if z>45 and spd<46 or spd<16 else 1 if z<36 and spd>18 else 0
        rob=v('robable'); otro=ty[rob-1] if rob else None                                       # saltar al de al lado: si el suyo no anda o si el paso pide otro
        pide=s.marg[0]>>6 if op==m.O_LLEVAR or op==m.O_ROBAR and s.marg[0]&63!=m.NADA else None
        tiro=spd>=16 and not v('rob') and s.nc%4==0 and (rob and (ini or pide is not None and otro==pide and v('tipoc')!=pide) or not rob and (1<pst<5 or pst==1 and per<70 or op==m.O_EMBESTIR and marca and abs(px-meta)<14 and oz[4]<140))
        if s.two and pst and not marca:                                                         # el del teclado lleva la mira hacia la patrulla y dispara
            e=(s.sg1(ox[7])*hw/64 if ok[7]==3 and ty[7]==3 else 0)-s.sg1(v('aim')); k=0 if abs(e)<13 else 0x15 if e>0 else 8
            if k!=s.km: s.km=k; s.c(f'hold {k:x}')
            if not k and s.nc%4==2: s.c('key 20')
        turbo=gas<0 and op!=m.O_SEGUIR and (pst and per<140 or op==m.O_EMBESTIR and marca and oz[4]>60) and v('nit')>(0 if v('turb') else 12)
        if s.tecla:                                              # una tecla cada vez; flecha arriba deja el acelerador fijo
            if tiro: s.c('key 20')
            elif turbo and dx==0: s.c('hold 5a'); s.kk=0x5A
            elif gas<0 and not v('kgas'): s.palo(0,-1)
            elif gas>=0 and v('kgas') or gas>0: s.palo(0,1)
            else: s.palo(dx,0)
        else: s.palo(dx,gas); s.c(f'btn 0 {int(bool(turbo))}'); tiro and s.c('btn 1 1')
        s.f1(); tiro and not s.tecla and s.c('btn 1 0')
    # --- servicios ---
    def baila(s):
        for _ in range(400):
            s.mira(); i=s.v('bpa'); 
            if i>=16 or s.v('curm')==255: break
            c=(12*i+(2*i+3*i//4+8 if s.v('bpe') else 0)+36-s.v('bfr'))&255                    # lo que le falta a la flecha para llegar a la marca (bcolu, servicios.s)
            if c<=2 or c>=254: q=s.v('bdi',16)[i]; s.palo((-1,1,0,0)[q],(0,0,-1,1)[q]); s.fl(2); s.palo(); s.fl(1)
            else: s.fl(1)
        s.palo(); s.f1(12)
    def compra(s,que=()):
        "en el mostrador: compra los articulos que y sale"
        s.f1(4)
        for a in (*que,4):
            for _ in range(8):
                s.mira(); 
                if s.v('vop')==a: break
                s.palo(0,1); s.c('run 4'); s.palo(); s.c('run 4')
            s.c('btn 1 1' if not s.tecla else 'hold 20','run 4','btn 1 0','hold 0','run 12'); s.kk=0
        s.f1(3)
    # --- cada paso ---
    def modal(s):
        s.suelta(); op=s.mop
        if op==m.O_ELIGE:
            izq=s.elige(s.mhec)==0; s.palo(); s.fl(2); p=s.mpc; s.palo(-1 if izq else 1)
            for _ in range(30):
                s.f1()
                if s.mpc!=p or s.mop!=op: break
            s.palo(); s.f1()
        else: s.fl(6); s.toca(1,2); s.f1(4)
    def objetivo(s):
        op=s.mop; a=s.marg[0]; l=s.msit
        if op==m.O_IR: return s.ve(l)
        if op==m.O_ROBAR:
            tipo=None if a&63==m.NADA else a>>6
            aqui=s.coche_en(s.scn); aqui=aqui[0] and tipo in (None,aqui[1])
            if l<33 and s.scn!=l and not aqui: return s.ve(l)
            return s.al_coche(tipo)
        if op==m.O_LLEVAR: return s.al_coche(a>>6)
        if op==m.O_PERDER:
            c=s.v('cash',4); hay=c[0]*10+c[1]>=2
            if hay and l==20 or l==20: 
                if s.scn!=20: return s.ve(20)
                return s.puerta(0x81)
            return s.bailar()
        if op==m.O_SERVICIO:
            if a==2: return s.bailar()
            if s.scn!=l: return s.ve(l)
            return s.puerta(0x80+a)
        if op in (m.O_EMBESTIR,m.O_SEGUIR,m.O_META,m.O_DERRIBAR): return s.al_coche()
        if s.scn!=l: return s.ve(l)
        if op==m.O_COGER:
            for i in range(3):
                if s.v('mcaj')>>i&1: return s.a_punto(2*s.f[40+2*i],s.f[41+2*i],9)
        if op==m.O_USAR:
            i=a>>6; x,y=(2*s.f[46],148) if i==3 else (2*s.f[40+2*i],s.f[41+2*i])
            if s.en(x,y,10):
                s.palo(); s.bot(1,1); s.f1(); return True
            s.bot(1,0); return s.a_punto(x,y,8)
        return None                                              # ELIMINAR y AGUANTAR: a esperar
    def puerta(s,q):
        for i in (4,7):
            if s.f[i+2]==q:
                if s.en(2*s.f[i],s.f[i+1],10):
                    s.palo(); s.toca(); s.f1(2)
                    if q==0x80: s.compra(s.comprar())
                    else: s.f1(40)
                    return True
                return s.a_punto(2*s.f[i],s.f[i+1],8)
        raise Atasco(f'no hay puerta {q:x} en {m.IDS[s.scn]}')
    def comprar(s): return ()
    def bailar(s):
        if s.scn!=11: return s.ve(11)
        if s.enemigos(): return None
        if s.en(196,148,40): s.palo(); s.toca(); s.f1(3); s.baila(); return True
        return s.a_punto(196,148,30)
    def espera(s):
        "nadie a la vista y nada que hacer: al centro de la pantalla"
        if not s.a_punto(140,s.y,60): s.palo(); s.f1()
    def turno(s):
        s.mira()
        if s.v('arm')>2: s.fl(1); return      # (se ha mirado mientras se dibuja una pantalla, que usa la pagina cero y la devuelve al acabar; el rango de verdad lo vigila masivas)
        op=s.mop; clave=(s.mhec,s.mpc)
        s.vistas.add((s.scn,s.fmode))
        if clave!=getattr(s,'clave',None):
            s.clave=clave; s.bot(1,0)
            if op>=m.O_IR: s.cuenta(f'{s.reloj():6.1f} s  mision {s.mhec+1:2d}  {m.OPS[op]} {m.IDS[s.msit] if s.msit<33 else ""}  vida {s.hp} sig {s.sig} {"coche" if s.fmode else m.IDS[s.scn]}')
        if s.fmode:
            if op in (m.O_ELIGE,): raise Atasco('ELIGE al volante')
            l=s.msit; p=None
            if op in (m.O_IR,m.O_LLEVAR,m.O_COGER,m.O_ELIMINAR,m.O_AGUANTAR,m.O_USAR,m.O_SERVICIO,m.O_PERDER,m.O_ROBAR) and s.v('mavt')==0:
                if op==m.O_LLEVAR and s.v('tipoc')!=s.marg[0]>>6: p=s.v('seg')//2+1
                elif l<33: p=s.parada_de(l)
                elif op==m.O_PERDER: p=s.parada_de(11)
            return s.conduce(p)
        if s.dwn: s.suelta(); s.fl(3); return
        if m.O_TITULO<=op<=m.O_ELIGE and s.v('mavt')==0: return s.modal()
        lucha=op in (m.O_ELIMINAR,m.O_AGUANTAR) and s.scn==s.msit
        if not s.paz and (lucha or s.enemigos()):
            if s.v('mreg')&1 and s.scn==s.v('mgl'): 
                if s.sigilo(): return
            elif s.pelea(280 if lucha else 130): s.bot(1,0); return
        elif s.esquiva(): return
        s.bot(0,0); s.disp=0; r=s.objetivo()
        if r is None: s.espera()
        elif r is False:
            s.palo(); s.f1(); s.atas=getattr(s,'atas',0)+1
            if s.atas>60: raise Atasco(f'sin camino: {m.IDS[s.scn]} ({s.x},{s.y}) paso {op} {s.marg} sitio {s.msit} mision {s.mhec+1}')
        else: s.atas=0
    def sigilo(s):
        "hay que pasar sin que lo vean: por la espalda, y de un golpe"
        E=[e for e in s.enemigos() if e['m']!=4]
        if not E: return False
        for e in E:
            d=e['x']-s.x; mia=abs(e['y']-s.y)<18; mira=(d<0)==(e['d']==0)      # mira hacia mi
            if mia and not mira and abs(d)<34: s.palo(); s.toca(1,2); s.mira(); return True
            if mia and not mira and abs(d)<150 and s.ngr: 
                if s.a_punto(e['x']-(24 if d>0 else -24),s.y,8): return True
            if mia and mira and abs(d)<125:                                   # se quita de delante: a otra altura, o lejos
                if s.ir_a(lambda q,x=s.x,y=s.y: len(q)>1 and q[3] and (abs(q[1]-y)>=28)): return True
                if s.a_punto(max(12,min(266,s.x-(100 if d>0 else -100))),s.y,30): return True
                if s.ngr: s.palo(0,-1); s.f1(); s.palo(); return True
        return False
    def parada_de(s,l):
        global PAR
        if PAR is None: PAR=m.compila().parada
        return PAR[l]&31
    def juega(s,hasta,tope=1800):
        "juega hasta que hasta(s). tope: segundos de juego"
        f=s.fallos; h=s.reloj()
        while True:
            if s.fallos>f: f=s.fallos; s.cuenta(f'{s.reloj():6.1f} s  FALLO en la mision {s.mhec+1}, intento {s.rep0}'); s.suelta(); s.f1(2); s.plan=[]
            if hasta(s): return s
            s.turno()
            if s.reloj()-h>tope: raise Atasco(f'mas de {tope} s: mision {s.mhec+1} paso {s.mop} {s.marg} en {m.IDS[s.scn]} ({s.x},{s.y})')
