# LA HISTORIA JUGADA POR GENTE QUE NO HACE LO QUE DEBE (tools/personas.py), vigilando que no se atasque ni se estropee nada:
#   traviesos.py [-p persona[,persona]] [-n partidas] [-s semilla] [-m misiones] [-2|-1] [-t] [--tope SEG]
# En cada partida, cada 20 s de juego: el codigo, el almacen y las tablas siguen intactos, la pila esta en su sitio, los jugadores dentro de la
# pantalla y la linea de texto se lee. Termina con lo que haya encontrado y la orden para repetirlo.
import sys,os,argparse,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import mundo as m
from jugador import Atasco
from driver import turnos,mutables
from partida import linea
from personas import hace,PERSONAS
class Vigia:
    AUX=65536
    def __init__(s,j):
        s.j=j; s.t=0; s.ini=None; s.T=turnos(); L=j.L; s.lib=set()
        import re
        s.swap=None; j.mira(); j.fl(1); s.swap=j.regs()[2]; s.pila={}; s.fijo=[('almacen',s.AUX+0x1000,0x1000),('almacen',s.AUX+0x6000,0x6000),('almacen',s.AUX+0xD000,0x3000),('almacen',131072,8192),('mundo1',0x0200,496),('mundo2',0x0400,L['mvecfin']-0x400 if 'mvecfin' in L else 0x2C0)]
    def mira(s):
        j=s.j; t=j.reloj()
        if t-s.t<20 or j.regs()[2]!=s.swap: return      # solo entre dos fotogramas
        s.t=t; b=j.mem(); r=[]; modo=j.pk('fmode'); S=j.regs()[3]; s.n=getattr(s,'n',0)+1
        if s.pila.setdefault(modo,S)!=S: r.append(f'la pila estaba en {s.pila[modo]:x} y esta en {S:x}')
        if s.ini is None: s.ini=b
        for n,a,k in s.fijo:
            if b[a:a+k]!=s.ini[a:a+k]: d=[i for i in range(a,a+k) if b[i]!=s.ini[i]]; r.append(f'{n} cambiado en {len(d)} bytes desde {d[0]:x}')
        for n in ('nucleo','coche' if j.pk('fmode') else 'pie'):
            a,c=s.T[n]; d=[a+i for i in range(len(c)) if b[a+i]!=c[i]]; ref=s.lib_de(n)
            q=[i for i in d if i not in ref]
            if len(q)>0: r.append(f'{n}: {len(q)} bytes cambiados: '+' '.join(f'{i:x}' for i in q[:8]))
        x=j.w('nx'); y=j.pk('ny')
        if not j.pk('fmode') and not (5<=x<=275 and 40<=y<=165): r.append(f'jugador fuera: {x},{y}')
        if r: raise RuntimeError('; '.join(r))
    SUCIO={}
    def lib_de(s,n): return s.SUCIO.setdefault(n,mutables(s.j.L) if n=='pie' else set())
def partida(p,sem,two,tecla,n,tope,ver=False,desde=0):
    j=hace(p,two=two,tecla=tecla,semilla=sem,ver=ver); v=None; r='bien'
    try:
        if desde:          # con la partida como la deja quien elige al azar
            from pruebas_mision import fotografia
            from partida import foto,arranca,guion
            j.c('run 400'); foto(j,guion().ini[desde],k=desde,**fotografia(desde,sem&1)); arranca(j,two,False,tecla); j.mira(); j.t0=j.regs()[0]
        else: j.empieza()
        v=Vigia(j); h=[0,0.0]
        def hasta(s):
            v.mira()
            if s.mhec!=h[0]: h[0]=s.mhec; h[1]=s.reloj()
            if s.reloj()-h[1]>tope: raise Atasco(f'{tope} s en la mision {s.mhec+1}, paso {m.OPS[s.mop]} {s.marg} en {"coche" if s.fmode else m.IDS[s.scn]} ({s.x},{s.y})')
            return s.mhec>=n
        j.juega(hasta,1e9)
    except (Atasco,RuntimeError,AssertionError) as e: r='FALLO: '+str(e); 
    t=j.reloj() if r=='bien' else 0
    if r!='bien':
        try: j.shot(f'build/t/travieso_{p}_{sem}.ppm')
        except Exception: pass
    j.close(); return r,t,j,v
def main():
    a=argparse.ArgumentParser(); a.add_argument('-p',default=','.join(k for k in PERSONAS if k!='bot')); a.add_argument('-n',type=int,default=1); a.add_argument('-s',type=int,default=1); a.add_argument('-m',type=int,default=16); a.add_argument('-d',type=int,default=0,help='misiones ya hechas al empezar'); a.add_argument('-2',dest='dos',action='store_true'); a.add_argument('-t',action='store_true'); a.add_argument('-v',action='store_true'); a.add_argument('--tope',type=int,default=900); A=a.parse_args(); mal=0
    for p in A.p.split(','):
        for s in range(A.s,A.s+A.n):
            h=time.time(); r,t,j,v=partida(p,s,A.dos,A.t,A.m,A.tope,A.v,A.d); mal+=r!='bien'
            print(f'{p:10s} semilla {s:3d} {"dos" if A.dos else "tecla" if A.t else "uno"}: {t/60:5.1f} min, {j.fallos:3d} fallos, {len(j.hace):3d} travesuras, {getattr(v,'n',0):3d} vigias, {time.time()-h:.0f} s  {r}',flush=True)
            if r!='bien': print('\n'.join('      '+q for q in j.log[-10:]),flush=True)
    sys.exit(1 if mal else 0)
if __name__=='__main__': main()
