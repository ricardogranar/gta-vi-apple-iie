# LOS MOMENTOS QUE NO SALEN JUGANDO BIEN: portada con cada menu (antes y despues de jugar, por disco y por cinta), logotipo de carga, pausa, avisos de
# la radio, armeria, taller, baile, contactos, los cinco fallos (a pie y al volante, con uno y dos jugadores), mision cumplida, creditos, encargos y
# grabar el disquete. Una hoja ampliada por grupo.
#   momentos.py [grupo ...] [-o carpeta]      sin grupos, todos
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pruebas_mision as P, mundo as m
from pruebas_mision import *
from pruebas import hasta,HW
from partida import guardia,alvolante
from vista import hoja
O='build/t/momentos'; F=[]
GR={}
def grupo(f): GR[f.__name__]=f; return f
def toma(g,t):
    f=f'{O}/_{len(F)}.ppm'; g.shot(f); F.append((f,t.encode('latin1','replace').decode('latin1')))
@grupo
def carga():
    g=G('floppy')
    for k in range(9): g.c('run 60'); toma(g,f'disquete, {1.2*(k+1):.1f} s')
    g.close()
def titulos(g,q):
    toma(g,q+': uno, Lucía'); g.c('key 15','run 30'); toma(g,q+': uno, Jason'); g.c('key 32','run 30'); toma(g,q+': dos, Jason'); g.c('key 15','run 30'); toma(g,q+': dos, Lucía')
@grupo
def portada():
    g=G(); g.c('run 400'); titulos(g,'antes'); g.close()
    g=G(); g.joy(255,255); g.c('run 400','key 32','run 30'); toma(g,'dos jugadores sin palanca'); g.close()
    if os.path.exists(HW):
        g=G(emu=HW); g.c('run 400','key 47','run 30'); toma(g,'G: grabar'); g.c('key 1b','run 30'); toma(g,'G y ESC'); g.close()
@grupo
def despues():
    for ori in (1,0):
        g=a_pie(0); ori or g.po('origen',0)
        for k in range(1 if ori else 7):
            g.po('rnd',1+k*37); g.c(f'key {ESC:x}','run 30','key 51'); hasta(g,'portada'); hasta(g,'playtitle'); g.c('run 60'); toma(g,f'despues de jugar, {"disco" if ori else "cinta"} {k}')
            if k==0: g.c('key 4e','run 30'); toma(g,'N: nueva')
            if k==1: g.c('key 47','run 30'); toma(g,'G despues de jugar'); g.c('key 1b','run 30'); toma(g,'G y ESC')
            g.c('btn 1 1','run 6','btn 1 0','run 60'); g.fl(3)
        g.close()
@grupo
def pausa():
    for two in (False,True):
        g=a_pie(0,two=two); g.c(f'key {ESC:x}','run 40'); toma(g,'pausa a pie'); g.c(f'key {ESC:x}','run 30')
        for t in 'RRRMM': g.c(f'key {ord(t):x}'); g.fl(6); toma(g,'tecla '+t)
        g.close(); g=alvolante(4,two=two); g.fl(20); g.c(f'key {ESC:x}','run 40'); toma(g,'pausa al volante'); g.c(f'key {ESC:x}','run 30')
        for t in 'RMM': g.c(f'key {ord(t):x}'); g.fl(6); toma(g,'al volante, tecla '+t)
        g.close()
@grupo
def servicios():
    for two in (False,True):
        g=tienda(two=two,cash=450)
        for i in range(4): toma(g,f'armeria {i}'); compra(g,'palanca'); toma(g,f'compra {i}'); baja(g,'palanca')
        g.close()
    F0=fichas()[HAB3]; i=next(i for i in (4,7) if F0[i+2]==0x81)
    for sig,d in ((4,500),(3,100),(0,500)):
        g=a_pie(HAB3,foto_=dict(cash=d)); g.po('sig',sig); vacia(g); g.po('mtmr',0); g.po2('nx',2*F0[i]); g.fl(8); toma(g,f'taller, {sig} barras, ${d}'); g.btn(1,2)
        for k in range(4): g.c('run 25'); toma(g,f'pintando {k}')
        g.close()
@grupo
def bailes():
    for two in (False,True):
        g=pista(two=two); ult=-1; toma(g,'empieza el baile')
        for _ in range(500):
            i=g.pk('bpa')
            if i>=16 or g.pk('curm')==255: break
            q=g.pk('bdi',16)[i]
            if i!=ult and i%5!=3 and (12*i+(2*i+3*i//4+8 if g.pk('bpe') else 0)+36-g.pk('bfr'))&255<=2:
                ult=i; g.joy(*((0,127),(255,127),(127,0),(127,255))[q]); g.fl(2); i in (0,4,7,10) and toma(g,f'flecha {i}'); g.joy(); g.fl(1)
            else: g.fl(1); i%5==3 and _%9==0 and toma(g,f'flecha {i}, fallada')
        g.fl(2); toma(g,'acaba'); g.c('run 40'); toma(g,'acaba'); g.fl(4); toma(g,'vuelve'); g.close()
@grupo
def contactos():
    for n in range(33):
        if not fichas()[n][46]: continue
        g=a_pie(n); g.po('mtmr',0); g.po('oft',0); g.po2('nx',2*fichas()[n][46]); g.po('ny',148); g.po('ngr',1); g.fl(8); toma(g,m.IDS[n]); g.btn(1,2); g.fl(6); toma(g,m.IDS[n]+' habla'); g.close()
@grupo
def fallos():
    b=guion()
    for two in (False,True):
        ya=set()
        for k in range(b.nm):
            if len(ya)>=8: break
            L=[(pc,op) for pc,op,a,pt in pasos(k) if op>=m.O_IR]; vistos=set()
            for n in range(len(L)):
                op=L[n][1]; 
                if op not in (m.O_SEGUIR,m.O_META,m.O_AGUANTAR,m.O_COGER,m.O_USAR,m.O_LLEVAR) and n and k not in (0,1): continue
                j=en(k,clase=J,two=two,**fotografia(k,0)); j.two=two; j.mira(); j.t0=j.regs()[0]; j.elige=lambda h:0
                try:
                    j.juega(lambda s: s.mhec>k or s.mop>=m.O_IR and s.v('mavt')==0 and s.mpc==L[n][0] and s.mhec==k,400)
                    if j.mhec>k: continue
                    fm=j.fmode; causa,_=estropea(j)
                except (Atasco,AssertionError) as e: print('fallos',k,n,e); j.close(); continue
                if causa is not None and (causa,fm) not in ya: ya.add((causa,fm)); toma(j,f'M{k+1} {m.OPS[op]} {m.CAUSAS[causa]}, a punto'); j.c('run 14'); toma(j,f'M{k+1} {m.CAUSAS[causa]} {"coche" if fm else "a pie"}'); j.c(f'until {j.L["mentra"]:x} 300'); j.rd(); j.fl(4); toma(j,'y se repite')
                j.close()
        print('fallos',two,sorted(ya))
@grupo
def caidas():
    g=a_pie(1,True); [g.po(g.L['cest']+i,120) for i in range(3)]; g.po2('nx',60); g.po2('nx2',150); g.po('ny2',148); g.po('hp2',1); g.po('inv2',0); guardia(g,215); g.fl(40); toma(g,'cae el 2'); g.fl(20); toma(g,'cae el 2'); g.po('gon',0); g.joy(255); g.fl(16); g.joy(); toma(g,'lo levanta'); g.fl(20); toma(g,'lo levanta'); g.close()
    g=a_pie(1); g.po('pis',0); g.po('bal',0); g.btn(0,2); g.fl(3); toma(g,'sin balas'); g.close()
    g=a_pie(1); guardia(g,200); g.fl(3)
    for k in range(5): g.fl(4); toma(g,f'guardia que apunta {k}')
    g.close()
    g=a_pie(1); g.po('sig',3); g.po('grsp',3)
    for k in range(4): g.fl(14); toma(g,f'llega la policia {k}')
    g.close()
@grupo
def creditos():
    k=guion().nm-1; pc=next(p for p,op,a,_ in pasos(k) if op==m.O_FIN); ant=[p for p,op,a,_ in pasos(k) if p<pc and op>=m.O_TITULO][-1]
    g=en(pc=ant,scn=ID['SALON'],marcas=255); n=0
    for _ in range(40):
        if g.pk('mhec')>k: break
        g.btn(1,2); g.fl(6)
    toma(g,'mision cumplida')
    for i in range(6): g.c('run 60'); toma(g,f'creditos {i}')
    g.c('btn 1 1','run 10','btn 1 0','run 60'); toma(g,'despues'); g.close()
@grupo
def encargos():
    b=guion()
    for k in range(b.nm,len(b.ini)-0):
        if not any(op==m.O_FIN for _,op,_,_ in pasos(k)): continue
        for two in (False,True)[:1+(k%2)]:
            j=en(k,clase=J,two=two,**fotografia(k,0)); j.two=two; j.mira(); j.t0=j.regs()[0]; vis=set(); st=[None,0]
            def mira(s):
                q=(s.mpc,s.fmode,bool(s.v('mavt')),s.v('curm') if s.v('curm')<64 else 0); st[1]=st[1]+1 if q==st[0] else 0; st[0]=q
                if st[1]==4 and q not in vis: vis.add(q); toma(s,f'encargo {k-b.nm+1} {m.OPS[s.mop]}')
                return s.mhec!=k and s.mop not in (m.O_TITULO,m.O_HABLA) and s.v('mavt')==0
            try: j.juega(mira,400)
            except Atasco as e: print('encargo',k,e)
            j.close()
def main():
    global O
    a=sys.argv[1:]; O=a.pop(a.index('-o')+1) if '-o' in a else O; a=[x for x in a if x!='-o']; os.makedirs(O,exist_ok=True)
    for n in a or GR:
        GR[n]()
        for i in range(0,len(F),9): hoja(F[i:i+9],f'{O}/{n}{i//9}.png'); print(f'{O}/{n}{i//9}.png')
        [os.remove(f) for f,_ in F]; F.clear()
if __name__=='__main__': main()
