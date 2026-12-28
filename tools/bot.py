# Juega la historia entera con los mandos (tools/jugador.py) y saca una captura de cada pantalla que pisa: bot.py [block|floppy] [misiones]
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from jugador import J,Atasco
import mundo as m
def main():
    modo='floppy' if 'floppy' in sys.argv else 'block'; n=next((int(a) for a in sys.argv[1:] if a.isdigit()),15); fotos={}
    j=J(modo); j.empieza(); d='build/t/bot'; os.makedirs(d,exist_ok=True); r=0
    def mira(s):
        q='coche' if s.fmode else m.IDS[s.scn]
        if q not in fotos and s.mop>=m.O_IR and s.v('mavt')==0: fotos[q]=s.reloj(); s.shot(f'{d}/{len(fotos):02d}_{q}.png')
        return s.mhec>=n
    try: j.juega(mira,3600); j.fl(3); a=j.regs()[0]; print(f'HISTORIA COMPLETA ({modo}): {n} misiones en {j.reloj()/60:.1f} min de juego, {j.fallos} fallos; {len(fotos)} capturas en {d}')
    except (Atasco,RuntimeError) as e: print('ATASCO:',e); j.shot(f'{d}/atasco.png'); r=1
    j.close(); sys.exit(r)
if __name__=='__main__': main()
