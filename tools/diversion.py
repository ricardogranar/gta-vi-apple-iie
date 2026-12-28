# ES DIVERTIDO? Partidas enteras de jugadores con ritmo de persona (tools/personas.py) y, por mision, lo que se puede contar: cuanto dura, cuanta
# carretera, el rato mas largo al volante SIN NADA (ni policia a la vista, ni control, ni helicoptero, ni objetivo de carretera, ni charla), la vida que
# quitan, las veces que se repite y el dinero.
#   diversion.py [-p normal,torpe] [-n partidas] [-s semilla] [-m misiones] [-2|-t] [-j procesos] [-o fichero.json]     juega y suma al fichero
#   diversion.py tabla fichero.json [otro.json ...]                                                                     solo las tablas
import sys,os,argparse,json,collections,time
from statistics import mean,median
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import mundo as m
CARRETERA=(m.O_EMBESTIR,m.O_SEGUIR,m.O_META,m.O_DERRIBAR)
def juega(a):
    p,sem,two,tecla,n=a
    from personas import hace
    from jugador import Atasco
    h=time.time(); j=hace(p,two=two,tecla=tecla,semilla=sem); M=[]; S=dict(t=None); fin='bien'; gasto=[]
    def nueva(k): return dict(m=k+1,t=0.0,coche=0.0,vacio=0.0,vmax=0.0,vida=0,vida2=0,minima=6,caidas=0,rep=0,causas=[],pasos={},tiros=0,din0=None,din1=0,fondos=0)
    try:
        j.empieza()
        def mira(s):
            if s.hp>6: return False            # leido a mitad de un cambio de pantalla: el compositor usa esa pagina cero
            v=s.v; t=s.reloj(); k=s.mhec; d=0 if S['t'] is None else t-S['t']; S['t']=t; din=int(''.join(map(str,v('cash',4)))); at=(s.mpc,s.mop)
            if not M or M[-1]['m']!=k+1: M.append(nueva(k)); M[-1]['din0']=din; S.update(hp=s.hp,hp2=v('hp2'),rep=s.fallos,seco=0.0,din=din)
            q=M[-1]; q['t']+=d; q['din1']=din; pp=q['pasos'].setdefault(f'{s.mpc:04x} {m.OPS[s.mop]}',[0.0,0]); pp[0]+=d
            if din<S['din']: gasto.append((round(t),k+1,m.OPS[s.mop],m.IDS[s.scn],S['din']-din))
            S['din']=din
            if s.hp<S['hp']: q['vida']+=S['hp']-s.hp
            if two and v('hp2')<S['hp2']: q['vida2']+=S['hp2']-v('hp2')
            S['hp']=s.hp; S['hp2']=v('hp2')
            if not s.fmode and s.hp: q['minima']=min(q['minima'],s.hp)
            if s.fallos>S['rep']: q['rep']+=s.fallos-S['rep']; pp[1]+=s.fallos-S['rep']; q['causas'].append([m.OPS[s.mop],v('mavq'),'coche' if s.fmode else m.IDS[s.scn]]); S['rep']=s.fallos
            if s.fmode:
                q['coche']+=d; pst=v('pst'); algo=0<pst<5 and (pst>1 or v('persec')<170) or v('ctl') or v('hel') or s.mop in CARRETERA or v('chs')==1 or v('rob') or v('mavt') or v('ok',8)[7]==3 and v('otyp',8)[7]==5
                if algo: S['seco']=0.0
                else: q['vacio']+=d; S['seco']+=d; q['vmax']=max(q['vmax'],S['seco'])
            else: S['seco']=0.0
            return k>=n
        j.juega(mira,5400); t=j.reloj()
    except (Atasco,RuntimeError,AssertionError) as e:
        fin='FALLO: '+str(e); t=S['t'] or 0
        try: j.shot(f'build/t/diversion_{p}_{sem}.ppm')
        except Exception: pass
    r=dict(p=p+('2' if two else 't' if tecla else ''),s=sem,t=t,fallos=j.fallos,fin=fin,gasto=gasto,M=[q for q in M if q['m']<=n],mq=time.time()-h); j.close(); return r
def tabla(R):
    for p in sorted({r['p'] for r in R}):
        x=[r for r in R if r['p']==p]; b=[r for r in x if r['fin']=='bien']; T=sum(q['t'] for r in x for q in r['M']) or 1
        print(f"\n=== {p}: {len(x)} partidas, {len(b)} acabadas; {mean(r['t'] for r in b or x)/60:.1f} min de media; fallos por partida: {mean(r['fallos'] for r in x):.1f} (de {min(r['fallos'] for r in x)} a {max(r['fallos'] for r in x)}); carretera {100*sum(q['coche'] for r in x for q in r['M'])/T:.0f} %, vacia {100*sum(q['vacio'] for r in x for q in r['M'])/T:.0f} %")
        print(' m  titulo           seg  coche  vacio  mayor hueco | vida quitada (2.)  minima | repeticiones por partida (peor) donde | dinero al acabar')
        for k in range(1,1+max(q['m'] for r in x for q in r['M'])):
            Q=[q for r in x for q in r['M'] if q['m']==k]
            if not Q: continue
            f=lambda c: mean(q[c] for q in Q); ca=collections.Counter(f'{c[0]}/{m.CAUSAS[c[1]] if c[1]<5 else "?"}' for q in Q for c in q['causas']).most_common(3)
            print(f"{k:2d}  {(m.MISIONES+m.ENCARGOS)[k-1].titulo:15s} {f('t'):4.0f}  {100*f('coche')/max(1,f('t')):4.0f}%  {f('vacio'):4.0f}s  {f('vmax'):4.0f}s ({max(q['vmax'] for q in Q):3.0f}) |  {f('vida'):4.1f} {f('vida2'):4.1f}   {f('minima'):4.1f} | {f('rep'):4.2f} ({max(q['rep'] for q in Q)}) "+' '.join(f'{a} x{n}' for a,n in ca)+f" | ${median(q['din1'] for q in Q):.0f}")
        g=collections.Counter(); 
        for r in x:
            for t,k,op,sc,n in r['gasto']: g[f'{sc}/{op}']+=n
        print('   dinero que se va, por partida: '+', '.join(f'{a} ${n/len(x):.0f}' for a,n in g.most_common(9)))
        for r in x:
            if r['fin']!='bien': print('   semilla',r['s'],r['fin'])
def main():
    if sys.argv[1:2]==['tabla']: return tabla([r for f in sys.argv[2:] for r in json.load(open(f))])
    a=argparse.ArgumentParser(); a.add_argument('-p',default='normal'); a.add_argument('-n',type=int,default=2); a.add_argument('-s',type=int,default=1); a.add_argument('-m',type=int,default=15); a.add_argument('-2',dest='dos',action='store_true'); a.add_argument('-t',action='store_true'); a.add_argument('-j',type=int,default=2); a.add_argument('-o',default=''); a.add_argument('-q',action='store_true'); A=a.parse_args()
    from multiprocessing import Pool
    L=[(p,s,A.dos,A.t,A.m) for s in range(A.s,A.s+A.n) for p in A.p.split(',')]; R=[]
    with Pool(A.j) as P:
        for r in P.imap_unordered(juega,L):
            R.append(r); print(f"{r['p']:9s} semilla {r['s']:3d}: {r['t']/60:5.1f} min, {r['fallos']:2d} fallos, {r['mq']:.0f} s de maquina  {r['fin']}",flush=True)
            if A.o: d=(json.load(open(A.o)) if os.path.exists(A.o) else [])+[r]; json.dump(d,open(A.o,'w'))
    if not A.q: tabla(R)
if __name__=='__main__': main()
