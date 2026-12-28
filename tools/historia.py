# LA HISTORIA ENTERA JUGADA CON LOS MANDOS: un jugador automatico (tools/jugador.py) que no escribe nada en la memoria del juego.
#   historia.py [-m N] [-2] [-t] [-e izq|der|azar] [-s semilla] [-v] [--modo block|floppy]
#     -m N  hasta acabar N misiones (15 son la historia; a partir de ahi, encargos)     -2 dos jugadores     -t con el teclado
import sys,os,argparse,random,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from jugador import J,Atasco
import mundo as m
def main():
    a=argparse.ArgumentParser(); a.add_argument('-m',type=int,default=15); a.add_argument('-2',dest='dos',action='store_true'); a.add_argument('-t',action='store_true'); a.add_argument('-e',default='izq'); a.add_argument('-s',type=int,default=1); a.add_argument('-v',action='store_true'); a.add_argument('--modo',default='block'); a.add_argument('--tope',type=int,default=3600); A=a.parse_args(); A.dos and A.t and a.error('con dos jugadores el teclado es del segundo')
    R=random.Random(A.s); el={'izq':lambda h:0,'der':lambda h:1,'azar':lambda h:R.randrange(2)}[A.e]; T=time.time()
    j=J(A.modo,two=A.dos,tecla=A.t,elige=el,ver=A.v); j.empieza(); ult=[0,0.0,0]
    try:
        for n in range(1,A.m+1):
            j.juega(lambda s: s.mhec>=n,A.tope); t=j.reloj(); print(f'mision {n:2d} acabada a los {t/60:5.1f} min ({t-ult[1]:.0f} s, {j.fallos-ult[2]} fallos), dinero {j.v("cash",4)}, {time.time()-T:.0f} s de maquina',flush=True); ult=[n,t,j.fallos]
        j.fl(60); print(f'HISTORIA COMPLETA: {A.m} misiones en {j.reloj()/60:.1f} min de juego, {j.fallos} fallos, {len({s for s,c in j.vistas if not c})} pantallas a pie'); r=0
    except (Atasco,RuntimeError) as e:
        print('ATASCO:',e); print('\n'.join(j.log[-8:])); r=1
        try: j.shot('build/t/atasco.png')
        except Exception: pass
    j.close(); sys.exit(r)
if __name__=='__main__': main()
