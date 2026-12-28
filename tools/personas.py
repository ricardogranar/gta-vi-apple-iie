# JUGADORES QUE NO SON PERFECTOS, para tools/diario.py y tools/traviesos.py. Usan solo los mandos (jugador.py); lo que escriba en la memoria
# (quedarse sin balas, sin dinero o sin vida en el peor momento) va en los que llevan TRAMPA.
# Ninguno ve a un enemigo en cuanto asoma: tarda REAC fotogramas (25 por segundo) en hacerle caso, y decide una vez por bala si la salta (ESQUIVA).
#   normal      lee los dialogos, piensa cuando cambia el objetivo, tarda en reaccionar y salta la mitad de las balas
#   torpe       ademas se equivoca: botones y direcciones que no tocan, y no esquiva nada
#   impaciente  se sale del camino: puertas, calles, coches y paradas que no son; aporrea los dialogos
#   desastre    muere o lo detienen en el peor momento: al cumplir un paso, al empezar un dialogo, al cambiar de pantalla
#   seco        sin balas, sin dinero y sin coche propio
#   nervioso    pausa a cada rato y a veces vuelve a la portada y sigue
#   caos        todo a la vez
import random
import mundo as m
from jugador import J,fichas,Atasco
class Normal(J):
    LEE=1.0; PIENSA=(20,50); ESQUIVA=0.5; REAC=(7,15); DUDA=0.012; YERRA=0; VAGA=0; MUERE=0; SECO=0; PAUSA=0; PORTADA=0
    def __init__(s,*a,semilla=1,**k):
        super().__init__(*a,**k); s.A=random.Random(semilla); s.elige=k.get('elige') or (lambda h: s.A.randrange(2)); s.kpc=None; s.vaga=0; s.hace=[]; s.R=random.Random(semilla+99); s.sabe={}; s.bala={}; s.quieto=None
    def mira(s):     # nunca a mitad de un cambio de pantalla: el compositor usa la pagina cero de los jugadores
        for _ in range(60):
            if not 0x2000<=s.regs()[2]<0x6000: break
            s.c('run 5')
        return super().mira()
    def apunta(s,t): s.hace.append(t); s.cuenta(f'{s.reloj():6.1f} s    ({t}) mision {s.mhec+1} paso {m.OPS[s.mop]} en {"coche" if s.fmode else m.IDS[s.scn]}')
    def modal(s):
        op=s.mop
        if op==m.O_ELIGE: s.suelta(); s.f1(int(50*s.LEE)+1); return super().modal()
        s.suelta()
        if s.LEE>=1: s.f1(2); return            # espera a que pase solo
        if s.LEE<=0: s.toca(1,1); s.f1(1); return
        for _ in range(int(60*s.LEE)):
            s.f1()
            if s.mop!=op: return
        s.toca(1,2); s.f1(3)
    def comprar(s):
        "lo que compraria una persona: un arma si no lleva ninguna buena, y vida si va mal"
        c=int(''.join(map(str,s.v('cash',4))))//100; r=[]; P=[q[0] for q in m.TIENDA]
        if not s.v('arm'): r+=[k for k in (2,1) if c>=P[k]+4][:1]; c-=sum(P[k] for k in r)
        if s.hp<4 and c>=P[3]+3: r.append(3)
        return r
    def enemigos(s):
        "solo los que ya ha visto: el que acaba de asomar tarda REAC fotogramas en existir para el"
        E=super().enemigos(); f=s.v('fcnt'); r=[]
        if s.sabe.get('n')!=s.scn: s.sabe={'n':s.scn}           # pantalla nueva: caras nuevas
        for q in [q for q in ('g','g2') if not s.v(q+'on')]: s.sabe.pop(q,None)
        for q,e in zip([q for q in ('g','g2') if s.v(q+'on')],E):
            if not -5<=e['x']<=285: s.sabe.pop(q,None); continue
            c=s.sabe.setdefault(q,[s.A.randrange(*s.REAC),f]); c[0]-=(f-c[1])&255; c[1]=f       # [lo que le falta para caer en la cuenta, ultimo fotograma]
            if c[0]<=0: r.append(e)
        return r
    def balas(s):
        "solo las que ha decidido saltar"
        b=super().balas(); v=s.v('blf',4); r=[]; k=0
        for i in (2,3):
            if not v[i]: s.bala.pop(i,None); continue
            if i not in s.bala or v[i]>s.bala[i][0]: s.bala[i]=[v[i],s.A.random()<s.ESQUIVA]
            s.bala[i][0]=v[i]; s.bala[i][1] and r.append(b[k]); k+=1
        return r
    def turno(s):
        fl=s.regs()[1]                             # la pantalla no avanza: se ha dejado un mostrador abierto (o la pausa puesta)
        if fl==s.quieto: s.c('hold 0','btn 1 0','key 1b','run 30'); s.kk=0
        s.quieto=fl
        k=(s.mhec,s.v('mpc',2),s.scn,s.fmode) if hasattr(s,'z') else None; A=s.A; nuevo=k!=s.kpc
        if nuevo:
            s.kpc=k; s.suelta()
            if s.MUERE and A.random()<s.MUERE: s.f1(A.randrange(0,4)); s.mata()
            elif s.PIENSA[1] and not s.fmode and not s.enemigos(): s.f1(A.randrange(*s.PIENSA))
        elif A.random()<s.DUDA: s.suelta(); s.plan=[]; s.f1(A.randrange(3,14))
        if s.MUERE and A.random()<s.MUERE/400: s.mata()
        if s.YERRA and A.random()<s.YERRA: s.yerra()
        elif s.rep0>=4 and not s.fmode and A.random()<.03: s.yerra()      # cuatro intentos iguales: prueba otra cosa
        if s.PAUSA and A.random()<s.PAUSA: s.pausa()
        if s.SECO and A.random()<s.SECO: s.seca()
        if s.VAGA and s.vaga<=0 and A.random()<s.VAGA: s.vaga=A.randrange(30,400); s.rumbo=None; s.apunta('se sale del camino')
        if s.vaga>0: s.vaga-=1; s.mira(); return s.pasea()
        q=(s.mhec,s.v('mpc',2),s.v('mn'),s.scn,s.hp,tuple(e['hp'] for e in s.enemigos()))      # diez segundos sin que cambie nada: prueba otra cosa
        if q!=getattr(s,'igual',None): s.igual=q; s.desde=s.regs()[1]
        elif s.regs()[1]-s.desde>250 and not s.fmode and s.enemigos(): s.desde+=100; s.yerra(); s.yerra()
        if s.dwn and m.O_TITULO<=s.mop<=m.O_ELIGE and s.v('mavt')==0: return s.modal()
        super().turno()
    def pelea(s,cerca=250):
        "con la policia, que no se acaba nunca, no se queda a pelear: sin balas corre, y con balas dispara un rato y sigue"
        if s.mop in (m.O_ELIMINAR,m.O_AGUANTAR) and s.scn==s.msit or any(e['tr'] for e in s.enemigos()): return super().pelea(cerca)
        if not (s.v('bal') if s.v('arm') else s.v('pis')) or int(s.reloj()/3)%2: return False
        return super().pelea(cerca)
    # --- lo que no deberia hacer ---
    def yerra(s):
        A=s.A; s.suelta(); s.plan=[]
        for _ in range(A.randrange(1,5)):
            q=A.randrange(8)
            if q<4: s.palo(*((-1,0),(1,0),(0,-1),(0,1))[q])
            elif q==4: s.bot(0,1)
            elif q==5: s.bot(1,1)
            elif q==6: s.palo(A.choice((-1,1)),-1)
            s.f1(A.randrange(1,16)); s.palo(); s.bot(0,0); s.bot(1,0); s.f1()
        s.suelta(); s.mira()
    def pasea(s):
        "a donde le da la gana: una pantalla al azar de la calle, o un coche y una parada al azar"
        A=s.A
        if s.dwn: s.suelta(); s.f1(3); return
        if s.v('mavt')==0 and m.O_TITULO<=s.mop<=m.O_ELIGE: return s.modal()
        if s.fmode:
            if s.rumbo is None or s.rumbo[0]!='p': s.rumbo=('p',(s.v('seg')//2+A.randrange(1,5))%24)
            return s.conduce(s.rumbo[1])
        if s.rumbo is None or s.rumbo[0]!='s' or s.rumbo[1]==s.scn or s.rumbo[1] not in s.calle(s.scn):
            if A.random()<0.3: s.rumbo=('s',s.scn); return s.al_coche() or s.f1()
            s.rumbo=('s',A.choice(sorted(s.calle(s.scn))))
        if s.enemigos() and A.random()<0.5 and s.pelea(130): return
        r=s.ruta(s.rumbo[1])
        if r is None or r==('ya',) or not s.tramo(r): s.rumbo=None; s.f1()
    def mata(s):
        "TRAMPA: cae ahora mismo (a pie), o lo detienen (al volante)"
        s.mira(); s.apunta('muere'); s.vaga=0
        if s.fmode: s.po('busted',1)
        elif not s.dwn:
            s.po('hp',0); s.po('dwn',2)
            if s.two: s.po('hp2',0); s.po('dwn2',2)
        s.f1(2); s.plan=[]
    def seca(s):
        "TRAMPA: ni balas, ni dinero, ni coche"
        s.apunta('se queda sin nada'); [s.po(n,0) for n in ('arm','bal','pis')]; [s.po(s.a('cash')+i,0) for i in range(4)]; s.po('ctuy',255)
        if s.two: [s.po(n,0) for n in ('arm2','bal2','pis2')]
        s.mira()
    def pausa(s):
        A=s.A; s.suelta(); s.c('key 1b','run 20'); a=s.regs()[1]; s.c('run 10')
        if s.regs()[1]!=a: s.apunta('ESC no pausa'); return        # en una tienda o en el baile, ESC sale
        if A.random()<s.PORTADA:
            s.apunta('vuelve a la portada'); s.c('key 51','run 420')
            s.c('btn 1 1','run 6','btn 1 0','run 60'); s.fl(3); s.mira(); s.plan=[]; s.rumbo=None; s.vaga=0; s.rep0=0; s.pl=None; s.kk=None; s.kd=0; return
        s.c(*(('btn 1 1','run 8','btn 1 0') if A.random()<.5 else ('key 1b',)),'run 12'); s.fl(2); s.mira(); s.apunta('pausa')
class Torpe(Normal): ESQUIVA=0.15; REAC=(14,28); DUDA=0.03; YERRA=0.02; PIENSA=(25,90)
class Habil(Normal): ESQUIVA=0.85; REAC=(4,9); DUDA=0; PIENSA=(8,20); LEE=0.3
class Impaciente(Normal): LEE=0; PIENSA=(0,0); VAGA=0.004; DUDA=0
class Desastre(Normal): LEE=0; PIENSA=(0,0); MUERE=0.12; DUDA=0
class Seco(Normal): LEE=0; PIENSA=(0,0); SECO=0.004; DUDA=0; ESQUIVA=1; REAC=(1,2)
class Nervioso(Normal): LEE=0.3; PIENSA=(0,0); PAUSA=0.004; PORTADA=0.4
class Caos(Normal): LEE=0; PIENSA=(0,10); VAGA=0.002; MUERE=0.03; SECO=0.001; PAUSA=0.002; PORTADA=0.4; YERRA=0.006; ESQUIVA=.5
PERSONAS=dict(bot=lambda semilla=1,**k: J(**k),normal=Normal,torpe=Torpe,habil=Habil,impaciente=Impaciente,desastre=Desastre,seco=Seco,nervioso=Nervioso,caos=Caos)
def hace(p,**k): return PERSONAS[p](**k)
