# EL MOTOR DE MISIONES CONTRA SU REFERENCIA: miles de sucesos al azar, uno a uno, en el 65C02 (src/mision.s dentro del juego construido) y en
# la clase Motor de tools/mundo.py. Despues de cada uno se comparan el estado entero y las 38 letras de la linea de texto.
#   duelo_motor.py [-n sucesos] [-s semilla] [-v]       por defecto, 6000 sucesos por cada una de 6 partidas
# Tambien es la libreria con la que otras pruebas llaman a una rutina suelta del juego (clase Placa).
import sys,os,re,random,subprocess,argparse
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.dirname(AQUI); os.chdir(RAIZ); sys.path.insert(0,AQUI)
import mundo as m, font
from idioma import P
def emulador():      # el de siempre con tres ordenes mas
    s=open('tools/emu.c').read()
    for a,b in (("char l[512];","char l[8192];"),('    else if(!strncmp(l,"regs",4))','''    else if(!strncmp(l,"pokes ",6)){ char*q=l+6; int a0=strtol(q,&q,16); while(1){ char*e; int v0=strtol(q,&e,16); if(e==q)break; q=e; ram[0][a0++]=v0; } }
    else if(sscanf(l,"setpc %x",&n)==1){ PC=n; S=0xFF; }
    else if(!strncmp(l,"regs",4))''')):
        assert s.count(a)==1,('tools/emu.c ha cambiado',a); s=s.replace(a,b)
    f='build/tools/emu_m.c'
    if not os.path.exists('build/tools/emu_m') or not os.path.exists(f) or open(f).read()!=s:
        open(f,'w').write(s); subprocess.check_call(['clang','-O2','-w','-o','build/tools/emu_m',f])
    return 'build/tools/emu_m'
ST=0x2000; RES=0x2048      # el trozo de codigo que llama, en las filas 0 y 64 de la pagina 1
class Placa:
    "el juego parado al empezar un fotograma a pie; llama() ejecuta una rutina suya"
    def __init__(s):
        from driver import G
        s.g=G(emu=emulador()).boot(); s.L=s.g.L; s.g.c(f'until {s.L["fmain"]:x} 200'); assert s.g.rd().strip()=='hit'
    def llama(s,*r):
        "r: (rutina, A, C) ... Devuelve (A, C) de la ultima"
        c=[]
        for q in r:
            n,a,k=(q,0,0) if isinstance(q,str) else (tuple(q)+(0,0))[:3]; at=s.L[n]; c+=[0x38 if k else 0x18,0xA9,a&255,0x20,at&255,at>>8]
        c+=[0x08,0x8D,RES&255,RES>>8,0x68,0x8D,RES+1&255,RES>>8]; fin=ST+len(c); c+=[0x4C,fin&255,fin>>8]; assert len(c)<0x48
        s.g.c('pokes %x '%ST+' '.join(f'{x:x}' for x in c),f'setpc {ST:x}',f'until {fin:x} 60',f'peek {RES:x} 2'); l=s.g.rd()
        if l.strip()!='hit': s.g.c('regs'); raise RuntimeError(f'{r}: {l} {s.g.rd()} {s.g.rd()}')
        a,p=[int(x,16) for x in s.g.rd().split()]; return a,p&1
    def pon(s,n,*v): s.g.c('pokes %x '%s.g.a(n)+' '.join(f'{x&255:x}' for x in v))
LET=font.ORDER
class Duelo:
    def __init__(s,b,P,semilla,pc=None,jug=1,ver=False):
        s.b=b; s.P=P; s.R=random.Random(semilla); s.ver=ver; s.n=0; s.sorteo=(0,0); s.hist=[]; g=P.g
        class M(m.Motor):
            def sortea(q): q.ga,q.gb=s.lee_sorteo()
        P.pon('np',jug-1); P.pon('hero',0); P.pon('fval',0); P.pon('sig',0); P.pon('arm',0); P.pon('bal',0); P.pon('pis',12); q=g.a('p2blk'); P.pon(q+14,0,0,12); P.pon('mflc',0)
        P.llama('mnueva')
        k=min(b.nm,b.ini.index(pc)) if pc is not None else 0       # misiones ya hechas: dicen que trozo del guion toca
        if pc is not None: P.pon('mpc',pc&255,pc>>8); P.pon('mhec',k); P.llama('mventana',('mpasar',0,0))
        s.m=M(b,pc=pc or 0,jugadores=jug)
        if pc is not None: s.m.hechas=list(range(k))
        s.compara('empieza')
    def lee_sorteo(s): v=s.P.g.pk('mga',2); return v[0],v[1]
    def estado(s):
        L=s.P.L; g=s.P.g; a=L["mpc"]; B=g.pk(a,L["mpg"]-a+1); f=lambda n: B[L[n]-a]
        z={n:g.pk(n) for n in ('sig','arm','bal','pis','fmode','scn','seg')}; q=g.pk(g.a('p2blk')+14,3); c=B[L['cash']-a:L['cash']-a+4]
        return dict(pc=B[0]+256*B[1],regla=f('mreg'),hora=f('hora'),marcas=f('mmar'),gl=f('mgl'),gt=f('mgt'),sig=z['sig'],cash=c[0]*1000+c[1]*100+c[2]*10+c[3],arma=z['arm'],bal=z['bal'],pis=z['pis'],
            modo='coche' if z['fmode'] else 'pie',scn=z['scn'],seg=z['seg'],tipoc=f('tipoc'),ronda=f('mron'),mt=f('mt'),n=f('mn'),rep=f('mrep'),hechas=f('mhec'),prog=f('mprg'),creditos=f('mcred'),jug2=(q[0],q[1],q[2]))
    def refer(s):
        r=s.m; d={q:getattr(r,q) for q in 'regla hora marcas gl gt sig cash arma bal pis modo scn seg tipoc ronda rep'.split()}; d['pc']=r.pc
        d.update(mt=r.mt or 0,n=r.n,hechas=min(255,len(r.hechas)),prog=r.prog,creditos=int(r.creditos),jug2=(r.arma,r.bal,r.pis)); return d
    def compara(s,q):
        s.n+=1; a,b=s.estado(),s.refer(); op=s.m.op
        if op not in (m.O_COGER,m.O_ELIMINAR,m.O_EMBESTIR,m.O_SEGUIR,m.O_META,m.O_DERRIBAR,m.O_AGUANTAR): a.pop('n'); b.pop('n')
        if op!=m.O_USAR: a.pop('prog'); b.pop('prog')
        if b['gl']==m.NADA: a.pop('gt'); b.pop('gt')
        mal={k:(a[k],b[k]) for k in b if a[k]!=b[k]}
        modal=op in m.MODAL; s.P.pon('curm',0xF1 if modal else 0xF0); s.P.llama('mcompon'); t=''.join(LET[x] if x<len(LET) else '?' for x in s.P.g.pk('mbuf',38)); w=s.m.linea()
        if op==m.O_TITULO: k=len(s.m.hechas); w=(f'{k+1}. ' if k<s.b.nm else P('ENCARGO:')+' ')+s.m.texto; ok=t.strip()==w and abs(len(t)-len(t.rstrip())-(len(t)-len(t.lstrip())))<2
        else: ok=t==w
        if s.ver: print(f'{q:24} {b["pc"]:04X} {t}')
        if mal or not ok: raise SystemExit(f'DISTINTOS tras {s.n} sucesos: {q}\n  {mal}\n  apple     |{t}|\n  referencia|{w}|\n  ultimos: {s.hist[-12:]}')
    def suceso(s,n,*a):
        P=s.P; r=s.m; s.hist.append((n,)+a); f0=len(r.fallos)
        if n=='seguir': P.llama('mseguir'); r.seguir()
        elif n=='elegir': P.llama(('melegir',a[0])); r.elegir(a[0])
        elif n=='pantalla': P.llama(('mpant',a[0])); r.pantalla(a[0])
        elif n=='al_volante': P.llama(('mvol',a[0])); r.al_volante(a[0])
        elif n=='tramo': r.tramo(); P.pon('seg',r.seg)
        elif n=='senal': P.pon('sig',a[0]); P.llama(('mpaso',0)); r.senal(a[0])
        elif n=='segundo': P.llama('msegun'); r.segundo()
        elif n=='caja': P.llama(('mcaja',a[0])); r.caja(a[0])
        elif n=='distancia': P.llama(('mdist',0,a[0])); r.distancia(a[0])
        elif n in ('puede_bajar','puede_cambiar'):
            c=P.llama({'puede_bajar':'mbajar','puede_cambiar':'mcambia'}[n])[1]; assert c==int(getattr(r,n)()),(n,c,s.hist[-9:])
        elif n=='compra':
            k=r.cash<100*m.TIENDA[a[0]][0]; c=P.llama(('mcompra',a[0]))[1]; assert c==int(k),n; r.compra(a[0])
        elif n in ('usa_servicio','fallo'): P.llama(({'usa_servicio':'musa','fallo':'mfallo'}[n],a[0])); getattr(r,n)(a[0])
        else: P.llama({'agua':'magua','baja':'mbaja','boton':'mboton','visto':'mvisto','golpe':'mgolpe','puerta':'mpuerta','patrulla':'mpatr','pinta':'mpinta'}[n]); getattr(r,n)()
        if len(r.fallos)>f0:
            assert P.g.pk('mrec')==1,'falta el aviso de repetir'; P.pon('mrec',0); P.llama('marmas')
        else: assert P.g.pk('mrec')==0,('mrec sin fallo',r.op,s.estado(),s.refer(),s.hist[-8:])
        s.compara((n,)+a if a else n)
    def util(s):
        "un suceso que acerca al final del paso"
        r=s.m; op=r.op; l=r.sitio(); R=s.R
        if op in (m.O_TITULO,m.O_HABLA): return 'seguir',
        if op==m.O_ELIGE: return 'elegir',R.randrange(2)
        if op==m.O_ROBAR: return 'al_volante',R.randrange(4) if r.a[0]&63==m.NADA else r.a[0]>>6
        if op==m.O_LLEVAR:
            if r.modo=='pie' or r.tipoc!=r.a[0]>>6: return 'al_volante',r.a[0]>>6
            return ('pantalla',l) if r.puede_bajar() else ('tramo',)
        if op==m.O_SERVICIO: return ('pinta',) if r.a[0]==1 else ('usa_servicio',r.a[0])
        if op==m.O_PERDER: return 'senal',max(0,r.sig-1)
        if op in (m.O_EMBESTIR,m.O_SEGUIR,m.O_META):
            if r.modo=='pie': return 'al_volante',R.randrange(4)
            return {m.O_EMBESTIR:('golpe',),m.O_SEGUIR:('distancia',int(R.random()<.8)),m.O_META:('puerta',)}[op]
        if op==m.O_DERRIBAR: return 'patrulla',
        if r.modo!='pie' or r.scn!=l: return 'pantalla',l
        if op==m.O_COGER: return R.choice([('caja',R.randrange(3)),('caja',R.randrange(3)),('agua',)])
        return {m.O_ELIMINAR:('baja',),m.O_AGUANTAR:('segundo',),m.O_USAR:('boton',)}[op]
    def cualquiera(s):
        R=s.R; r=s.m; k=[('pantalla',R.randrange(33)),('al_volante',R.randrange(4)),('senal',R.randrange(6)),('segundo',),('segundo',),('segundo',),('caja',R.randrange(3)),('agua',),('baja',),('boton',),('puede_bajar',),('puede_cambiar',),('compra',R.randrange(4)),('pinta',),
            ('usa_servicio',R.randrange(3)),('golpe',),('puerta',),('patrulla',),('distancia',R.randrange(2)),('seguir',),('elegir',R.randrange(2))]
        if r.modo=='coche': k+=[('tramo',)]*6
        if R.random()<.12: k=[('fallo',R.randrange(2)),('visto',)]
        return R.choice(k)
    def corre(s,n,torpe):
        while s.n<n: s.suceso(*(s.cualquiera() if s.R.random()<torpe else s.util()))
        return s.n
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('-n',type=int,default=6000); ap.add_argument('-s',type=int,default=1); ap.add_argument('-v',action='store_true'); ap.add_argument('--partidas',type=int,default=6); A=ap.parse_args()
    b=m.compila(); P=Placa(); tot=0; hechas=set(); fallos=0
    for k in range(A.partidas):
        d=Duelo(b,P,A.s*100+k,pc=None if k%3==0 else b.ini[random.Random(A.s*7+k).randrange(len(b.ini))],jug=1+k%2,ver=A.v); tot+=d.corre(A.n,(.05,.3,.6)[k%3]); hechas|={h for h in d.m.hechas}; fallos+=len(d.m.fallos)
        print(f'  partida {k+1}: {d.n} sucesos iguales, {len(d.m.hechas)} misiones hechas, {len(d.m.fallos)} fallos, ronda {d.m.ronda}')
    print(f'motor igual que la referencia en {tot} sucesos; {len(hechas)} misiones y encargos distintos acabados, {fallos} fallos')
if __name__=='__main__': main()
