#!/usr/bin/env python3
"""EL DIA DE LA PRUEBA, ENTERO, en el emulador fiel (tools/hw, con la ROM real): LOAD y audio, jugar la historia con los mandos, volver a la portada,
grabar un disquete con G, apagar, arrancar de ese disquete y volver a jugar. Uso: ciclo.py [-m minutos] [-2] [-t] [-s semilla] [-r N] [-w AUDIO] [-g]
  -r N  N Ctrl-Reset por el camino, a la portada sin cargar otra vez      -g  graba tambien antes de jugar (con la lamina)      -2, -t  como en historia.py"""
import argparse,os,random,re,subprocess,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from jugador import J,Atasco
from driver import disco
from pruebas import hasta,codigo,HW
from idioma import web
a=argparse.ArgumentParser(); a.add_argument('-m',type=float,default=20); a.add_argument('-2',dest='dos',action='store_true'); a.add_argument('-t',action='store_true'); a.add_argument('-s',type=int,default=1); a.add_argument('-r',type=int,default=0); a.add_argument('-g',action='store_true'); a.add_argument('-w',default=web('rapido')); a.add_argument('-p',default='',help='deformacion del audio (tools/hw/README.md)'); A=a.parse_args()
R=random.Random(A.s); D=f'build/t/ciclo{os.getpid()}.po'
def juega(j,minutos,resets=0):
    t0=j.reloj(); fin=t0+60*minutos; cortes=sorted(R.uniform(t0+20,fin) for _ in range(resets))
    while j.reloj()<fin:
        t=min(cortes[0] if cortes else fin,fin)
        try: j.juega(lambda s: s.reloj()>=t,60*minutos+900)
        except Atasco as e: print('  atasco del jugador automatico:',str(e)[:90]); return False
        if cortes and j.reloj()>=cortes[0]:
            cortes.pop(0); j.suelta(); j.c(f'cyc {R.randrange(900000)}','reset'); hasta(j,'playtitle',400); pulsa(j); j.plan=[]; j.pl=None; print(f'  Ctrl-Reset a los {j.reloj()/60:.1f} min y a seguir la partida, mision {j.mhec+1}')
    return True
def pulsa(j): j.c('run 60'); j.two and j.c('key 32','run 30'); j.c('btn 1 1','run 6','btn 1 0','run 60'); j.fl(3); j.mira()
def empieza(j): pulsa(j); j.t0=j.regs()[0]
def portada(j):
    j.suelta(); j.c('hold 0'); j.fl(2)
    for _ in range(20):
        j.c('key 1b','run 30','key 51','run 20')
        try: hasta(j,'playtitle',400); break
        except AssertionError: j.fl(20)
    j.c('run 30')
def graba(j,jugado):
    j.c('disk blank','run 30','key 47','run 60','key 47','run 2900','disk save '+D); o=''
    while 'sectores' not in o: o=j.rd()
    d=disco(D,jugado); j.c('key 1b','run 60'); assert '560/560' in o and not d,(o,len(d),d[:3]); print(f'  grabado: {o.strip()[:60]}; diferencias con el original: {len(d)}')
def jugador(modo,img): return J(modo,two=A.dos,tecla=A.t,emu=HW,img=img)
j=jugador('dram','--ram'); n=os.path.getsize(A.w)-44; sr=int.from_bytes(open(A.w,'rb').read(28)[24:],'little')
j.c('run 100','reset','run 20','type LOAD\\n','run 25',f'tape {A.w} {A.p}'); hasta(j,'frio',int(n/sr*51)+200); print(f'cargado de {os.path.basename(A.w)} {A.p}'); hasta(j,'playtitle',400)
if A.g: j.c('run 60'); graba(j,False); j.c('disk eject')
empieza(j); ok=juega(j,A.m,A.r); print(f'jugado {j.reloj()/60:.1f} min: misiones acabadas {j.mhec}, {j.fallos} fallos, al volante {j.fmode}'); assert not codigo(j)
portada(j); graba(j,True); j.close()
j=jugador('floppy',D); hasta(j,'playtitle',4000); print('arranca de ese disquete'); empieza(j); ok&=juega(j,3); print(f'  y se juega {j.reloj()/60:.1f} min: misiones {j.mhec}'); assert not codigo(j); j.close(); os.remove(D)
print('CICLO COMPLETO' if ok else 'CICLO CON ATASCOS'); sys.exit(not ok)
