"""Quien juega en las pruebas masivas. Todos usan los mandos; los que ademas escriben en la memoria (empezar en una mision, saltar de
pantalla, quedarse sin balas) lo hacen por las mismas variables que usa el juego y queda grabado en el guion del fallo.
  con criterio   los de tools/jugador.py y tools/personas.py, y aqui: ladron, puertas, suicida, tacano
  al azar        los mandos los mueve vigia.c (azar, humano, teclado, dos, extremo, machaca, parado, pausas, ruido)
Al acabar, un jugador normal hereda la partida (relevo): tiene que poder salir de la pantalla y hacer avanzar la mision."""
import os,random
from driver import G
try:
    import mundo as m
    from jugador import J,Atasco,fichas
    from personas import Normal,PERSONAS
except ImportError:
    J=G; Normal=G; PERSONAS={}; m=None; fichas=None
    class Atasco(Exception): pass
try: import conductores as K            # los conductores de la carretera viva, con reflejos de persona (tools/conductores.py), si estan
except ImportError: K=None
OP=lambda n: getattr(m,'O_'+n,-1)
AZAR=dict(azar=0,humano=1,teclado=2,palanca=3,dos=4,extremo=5,machaca=6,parado=7,pausas=8)
class Muerta(Exception): pass          # la maquina se ha parado: ya esta apuntado por que
def sg(v): return v-256*(v>127)
class Base:
    "lo que comparten todos: leer mas deprisa, y la carretera viva cuando la haya (etiquetas pxl y pbaj)"
    rumbo=None
    def _bloque(s):
        b=s.p.stdout.buffer; s.c('peekb 0 256','peekb 1a00 1536'); s.z=b.read(256); s.b=b.read(1536)
        if len(s.b)<1536: raise Muerta()
    def rd(s):
        l=s.p.stdout.readline()
        if not l: raise Muerta()
        return l
    def regs(s):
        r=super().regs(); s.pasos=getattr(s,'pasos',0)+1
        return r
    def v(s,n,k=1):
        a=s.L[n] if isinstance(n,str) else n; q,a=(s.z,a) if a<256 else (s.b,a-0x1A00); return q[a] if k==1 else q[a:a+k]
    def nopausa(s):
        "si el ESC de salir de un sitio ha llegado tarde y ha dejado el juego en pausa, la quita"
        s.c('fase'); q=s.rd().split()
        if q[3]=='pausa': s.c('key 1b','run 20')
    viva=property(lambda s: 'pxl' in s.L and 'pbaj' in s.L)
    def conduce(s,parada=None):
        if not s.viva: return super().conduce(parada)
        v=s.v; px=sg(v('px')); spd=v('spd'); seg=v('seg'); n=8; ok,ty,oz,ox,pb=(v(q,n) for q in ('ok','otyp','oz','ox','pbaj')); hw=s.pk(s.L['hw']+74); lim=v('pxl')-4; op=getattr(s,'mop',None); busca=op in (OP('EMBESTIR'),OP('SEGUIR'),OP('DERRIBAR')) or not m and v('obj_t')>0; mal=[]; meta=0; pers=v('pst') in (1,2,3,4) if 'pst' in s.L else v('pol')
        if parada is not None and seg//2>=parada and seg//8==parada//4:
            if spd>=12: s.palo(0,1); s.f1(); return
            s.palo(); s.toca(); s.f1(2); return
        for i in range(n):
            if ok[i]!=3: continue
            u=sg(ox[i])*hw/64
            if ty[i]==5 or busca and ty[i]!=4 and i==4: meta=u; continue
            if oz[i]<(170 if ty[i]==4 else 110) and pb[i]<14: mal.append((u,38 if ty[i]==4 else 29))
        c=[t for t in range(-lim,lim+1,3) if all(abs(t-u)>k for u,k in mal)] or [max(range(-lim,lim+1,3),key=lambda t:min(abs(t-u) for u,_ in mal))]
        t=min(c,key=lambda t:abs(t-meta)*.6+abs(t-px)); gas=-1
        if op==OP('SEGUIR'): gas=-1 if oz[4]>45 and spd<44 or spd<14 else 1 if oz[4]<38 and spd>18 else 0
        if (op==OP('DERRIBAR') or pers) and spd>=16 and abs(meta-px)<11 and not s.R.randrange(3): s.bot(1,1); s.f1(); s.bot(1,0)
        dx=1 if px<t-3 else -1 if px>t+3 else 0
        if not s.tecla: s.bot(0,pers and v('nit')>6)
        if s.tecla:
            if gas<0 and not v('kgas'): s.palo(0,-1)
            elif gas>=0 and v('kgas') or gas>0: s.palo(0,1)
            else: s.palo(dx,0)
        else: s.palo(dx,gas)
        s.f1()
class Ladron(Normal):
    "se sube a todos los coches que ve, da una vuelta y los deja tirados"
    LEE=0; PIENSA=(0,0); DUDA=0; ESQUIVA=.5
    def turno(s):
        s.mira(); A=s.A
        if s.dwn: s.suelta(); s.f1(3); return
        if s.v('mavt')==0 and m.O_TITULO<=s.mop<=m.O_ELIGE: return s.modal()
        if s.fmode:
            if s.rumbo is None: s.rumbo=(s.v('seg')//2+A.randrange(1,6))%24; s.hace.append('coche')
            return s.conduce(s.rumbo)
        s.rumbo=None; s.bot(1,0)
        if s.enemigos() and A.random()<.4 and s.pelea(120): return
        if s.al_coche(None) is False: s.palo(); s.f1()
class Puertas(Normal):
    "entra y sale de todas las puertas, tiendas y azoteas, y cambia de idea a medias"
    LEE=0; PIENSA=(0,0); DUDA=.01; ESQUIVA=.3
    def turno(s):
        s.mira(); A=s.A
        if s.dwn: s.suelta(); s.f1(3); return
        if s.v('mavt')==0 and m.O_TITULO<=s.mop<=m.O_ELIGE: return s.modal()
        if s.fmode: return s.conduce(s.v('seg')//2+1)
        f=s.f; k=(s.scn,); o=getattr(s,'ob',None)
        if o is None or o[0]!=s.scn or A.random()<.004:
            q=[('p',i) for i in (4,7) if f[i+2]!=255]*3+[(n,) for n,i in (('iz',1),('de',2),('az',3)) if f[i]<33]; s.ob=o=(s.scn,A.choice(q) if q else ('n',)); s.plan=[]; s.hace.append(o)
        o=o[1]
        if o[0]=='p':
            x,y,d=2*f[o[1]],f[o[1]+1],f[o[1]+2]
            if not s.en(x,y,10):
                if not s.a_punto(x,y,8): s.ob=None; s.palo(); s.f1()
                return
            s.palo(); s.toca(1,A.randrange(1,4)); s.f1(2); s.ob=None
            if d==0x80 and A.random()<.8: s.compra([A.randrange(4) for _ in range(A.randrange(3))])
            elif d==0x82 and A.random()<.6: s.baila()
            elif d>=0x80: s.c('run 40',*(('key 1b',) if A.random()<.7 else ()),'run 30'); s.nopausa(); s.mira()
        elif o[0]=='n': s.f1(); s.ob=None
        elif not s.tramo(o): s.ob=None; s.palo(); s.f1()
class Suicida(Normal):
    "se tira a los huecos y al agua, y va derecho a las balas"
    LEE=0; PIENSA=(0,0); DUDA=0; ESQUIVA=0
    def turno(s):
        s.mira(); A=s.A
        if s.dwn: s.suelta(); s.f1(3); return
        if s.v('mavt')==0 and m.O_TITULO<=s.mop<=m.O_ELIGE: return s.modal()
        if s.fmode: s.palo(A.choice((-1,-1,0,1)),-1); s.f1(A.randrange(1,9)); return
        if (s.f[12] or s.f[14]) and A.random()<.5 and s.ir_a(lambda q: len(q)>1 and q[1]>=157,True): return
        E=[e for e in s.enemigos() if e['m']!=4]
        if E:
            e=A.choice(E); s.palo(1 if e['x']>s.x else -1,-1 if A.random()<.1 else 0); s.f1(A.randrange(1,5)); return
        if A.random()<.01: s.palo(); s.toca(0,2); return      # un tiro al aire, a ver si viene alguien
        super().turno()
if m:
    CLASES={**{k:v for k,v in PERSONAS.items() if isinstance(v,type)},'bot':J,'ladron':Ladron,'puertas':Puertas,'suicida':Suicida}
    CLASES['tacano']=type('Tacano',(CLASES['seco'],),dict(SECO=.02))
    CLASES={k:type('V'+k,(Base,c),{}) for k,c in CLASES.items()}
else:
    class Sencillo(Base,G):
        "en un arbol sin misiones ni jugador automatico: los mandos, y al volante conduce de verdad"
        two=tecla=fmode=False; kk=None; mop=None
        def __init__(s,*a,**k): super().__init__(*a,**k); s.R=random.Random(7)
        def palo(s,dx=0,dy=0):
            if s.tecla: s.tec(0x0b if dy<0 else 0x0a if dy>0 else 0x15 if dx>0 else 8 if dx<0 else 0)
            else: s.joy(127+128*dx if dx>0 else 127+127*dx,255 if dy>0 else 0 if dy<0 else 127)
        def tec(s,k):
            if k!=s.kk: s.c(f'hold {k:x}'); s.kk=k
        def bot(s,b,on): s.tec((0x20 if b else 0x5a) if on else 0) if s.tecla else s.c(f'btn {b} {int(on)}')
        def toca(s,b=1,n=2): s.bot(b,1); s.fl(n); s.bot(b,0); s.fl(1)
        def f1(s,n=1): s.fl(n); s.mira()
        def mira(s): s._bloque(); s.fmode=s.v('fmode')
    CLASES={'sencillo':Sencillo}
def chofer(j,q,r,vida):
    "se sube al coche y conduce, con los perfiles de conductores.py o con el conductor de aqui; cambia de tramo y de busqueda para verlo todo"
    j.R=random.Random(r.random()); t0=j.regs()[0]; pas=lambda: (j.regs()[0]-t0)/1015625
    while pas()<vida:
        j.mira()
        if not j.fmode:
            j.suelta() if hasattr(j,'suelta') else j.c('hold 0','btn 0 0','btn 1 0'); j.kk=None; j.po('gon',0); j.po('sig',0)
            try: j.sube()
            except (RuntimeError,AssertionError) as e:
                if isinstance(e,Muerta): raise
                j.c('hold 0','btn 0 0','btn 1 0','joy 127 127',f'azar 1 {r.randrange(200,600)}'); j.regs()
            continue
        if q['saltos']: r.random()<.5 and j.po('seg',2*r.randrange(24)); j.po('sig',r.randrange(6)); r.random()<.5 and j.po('nit',64)
        pf=r.choice(['']*3+sorted(K.PERFIL) if K else ['']); c=K.C(j,pf,random.Random(r.random()),j.tecla) if pf else None; fin=pas()+r.randrange(20,90); n=0; par=r.randrange(24) if not pf and r.random()<.4 else None
        while 1:
            if n%16==0:
                if not pf: j.mira()
                if pas()>fin or not j.pk('fmode') or not j.viva: break
                if c: c.hw=j.pk(j.L['hw']+74)
            n+=1
            if c: c.paso()
            elif j.fmode: j.conduce(par)
            else: break
        j.kk=None; j.c('hold 0','btn 0 0','btn 1 0','joy 127 127')
def larga(j,q,r,vida,azar):
    "una sesion de una hora sin volver a empezar: cada uno o cuatro minutos cambia el jugador, con la partida tal como este"
    t0=j.regs()[0]; pas=lambda: (j.regs()[0]-t0)/1015625
    while pas()<vida:
        p=r.choice(('bot','normal','torpe','impaciente','desastre','nervioso','caos','ladron','puertas','suicida','tacano','azar','humano','extremo','machaca','pausas')); t=r.randrange(60,240); j.c('persona larga '+p+(' dos' if q['two'] else '')); vuelve(j); q['pasan']=q.get('pasan',0)+1
        if p in AZAR: azar(j,dict(q,persona=p),r,__import__('jugones'),t); vuelve(j); continue
        if j.pk('np') and not j.two: j.two=True; j.tecla=False
        n=object.__new__(CLASES[p]); n.__dict__.update(j.__dict__); n.elige=lambda h:r.randrange(2); n.A=random.Random(r.random()); n.kpc=None; n.vaga=0; n.hace=[]; n.rumbo=None; n.rep0=0; n.no={}; n.paz=False; n.R=random.Random(r.random()); a=n.reloj()
        try: n.juega(lambda s:s.reloj()-a>t,1e9)
        except Atasco as e: n.c(f"mal 0 ATASCO {p} mision {n.mhec+1}|{str(e)[:160]}")
        n.suelta(); [setattr(j,k,v) for k,v in n.__dict__.items() if k in ('kk','kd','km','disp','campos','pasos')]
def segundo(j):
    "el del teclado tiene que poder andar: a un lado o a otro"
    if not j.pk('np') or j.fmode: return
    x=lambda: j.w('nx2'); 
    for v in range(4):
        j.mira()
        if j.fmode or j.pk('dwn2') or j.v('busted') or j.v('mavt') or not m.O_IR<=j.mop: return
        a=x()
        for k in (0x15,8):
            j.c(f'hold {k:x}'); j.fl(8); j.c('hold 0'); j.fl(2)
            if x()!=a: return True
            if j.pk('fmode'): return
    j.mira()
    if not (j.fmode or j.pk('dwn2') or j.v('busted') or j.v('mavt')) and j.mop>=m.O_IR: j.c(f"mal 0 SEGUNDO {m.IDS[j.scn]}|el segundo jugador no se mueve con las flechas: x={x()} y={j.pk('ny2')}; mision {j.mhec+1} paso {m.OPS[j.mop]}")
# --- relevo ---
def vuelve(j):
    "deja los mandos quietos y espera a que el juego este en su bucle, a pie o al volante; si esta en la portada, empieza"
    j.c('joy 127 127' if not j.sinpal else 'regs'); j.sinpal and j.rd(); j.c('hold 0','btn 0 0','btn 1 0')
    bien=0                       # la ultima tecla puede estar aun por leer: tiene que estar jugando tres veces seguidas
    for _ in range(60):
        j.c('fase'); f,e,_,q=j.rd().split(); f=int(f); e=int(e)
        if f==1: j.c(*(('hold 20','run 8','hold 0') if j.sinpal else ('btn 1 1','run 8','btn 1 0')),'run 40')
        elif e: j.c(*(('key 1b',) if q in ('pausa','armeria','baile') else ()),'run 25')
        else:
            bien+=1; j.c('run 5')
            if bien>3:       # y que saque fotogramas: durante la carga de una pantalla (1 s) tampoco se ha leido el ESC que quede
                j.fl(4); j.c('run 5','fase'); f,e,_,q=j.rd().split()
                if int(f)!=1 and not int(e): break
                bien=0
            continue
        bien=0; j.regs()
    j.fl(2); j.mira(); j.kk=None; j.kd=0; j.plan=[]; j.pl=None; j.atas=0
def cede(j):
    "otro jugador, con el mismo emulador"
    n=object.__new__(CLASES['bot']); n.__dict__.update(j.__dict__); n.elige=lambda h:(n.pasos//40)&1; n.paz=False; n.no={}; n.rep0=0; n.R=random.Random(5)
    if j.pk('np') and not j.two: n.two=True; n.tecla=False; j.c('hold 0','joy 127 127')       # el azar ha empezado otra partida con dos jugadores: el teclado lleva al segundo
    return n
def sale(j,tope=60):
    "sale de la pantalla en la que este, por donde pueda: segundos que ha tardado, o None"
    a=j.scn; F=j.f; t0=j.reloj(); k=0
    if j.fmode: return 0
    q=[x for x in (('iz',),('de',),('pu',4),('pu',7),('az',)) if (F[{'iz':1,'de':2,'az':3}[x[0]]] if len(x)==1 else F[x[1]+2])<33]; muertes=0
    while j.reloj()-t0<tope:
        j.mira()
        if j.scn!=a or j.fmode: return j.reloj()-t0
        if j.dwn or j.v('busted'): j.suelta(); j.fl(3); t0=j.reloj() if muertes<3 else t0; muertes+=1 if not j.v('dwn') else 0; continue
        if j.v('mavt')==0 and m.O_TITULO<=j.mop<=m.O_ELIGE: j.modal(); continue
        if not q: return j.al_coche() and 0
        if not j.tramo(q[k%len(q)]): k+=1; j.palo(); j.f1()
        elif j.reloj()-t0>(k+1)*tope/len(q)/1.2: k+=1
    return None
def relevo(j,nota):
    "la partida tal como la ha dejado el otro: ?se puede seguir?"
    vuelve(j); j=cede(j); j.mira(); a=(j.mhec,j.mpc); d=dict(sitio=m.IDS[j.scn] if not j.fmode else 'coche',mision=j.mhec+1,paso=m.OPS[j.mop]); d['segundo']=segundo(j); vuelve(j); j.mira(); a=(j.mhec,j.mpc)
    if j.fmode==0 and nota.random()<.5:
        t=sale(j)
        if t is None: j.c(f"mal 0 ATRAPADO {m.IDS[j.scn]}|60 s sin conseguir salir; mision {j.mhec+1} paso {m.OPS[j.mop]} {tuple(j.marg)} en ({j.x},{j.y})")
        d['sale']=t; vuelve(j); a=(j.mhec,j.mpc)
    t0=j.reloj(); f0=j.fallos
    try:
        while True:
            t1=j.reloj(); ya=lambda s:(s.mhec,s.mpc)!=a and s.mop>=m.O_IR
            j.juega(lambda s:ya(s) or s.reloj()-t1>85 or s.reloj()-t0>300,1e9); t=j.reloj()-t0
            if ya(j) or t>=300: break
            for _ in range(8):          # el jugador automatico puede quedarse dudando entre dos sitios: unos pasos al azar y otra vez
                if j.fmode or j.mop<m.O_IR or j.v('mavt') or j.v('busted'): break
                j.palo(nota.choice((-1,1)),nota.choice((-1,0,0,1))); j.f1(nota.randrange(4,12))
            j.suelta(); j.fl(2); j.mira(); j.plan=[]; j.pl=None
    except Atasco as e: j.c(f"mal 0 ATASCO {d['mision']} {m.OPS[j.mop]}|{str(e)[:150]}"); return dict(d,avanza=None)
    if t>=300: j.c(f"mal 0 {'DIFICIL' if j.fallos-f0>2 else 'NOAVANZA'} mision {d['mision']} {m.OPS[j.mop]}|300 s con el jugador normal sin cambiar de paso, {j.fallos-f0} intentos fallidos, {tuple(j.marg)} en {'coche' if j.fmode else m.IDS[j.scn]} ({j.x},{j.y})")
    return dict(d,avanza=round(t),fallos=j.fallos-f0)
