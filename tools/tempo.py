# Comprueba en el emulador que el motor de musica (foot.s, segmento TONO) es exacto al ciclo: entre dos pulsos pasan
# justo los ciclos que dice su cuenta, sea cual sea el camino (fusion, tareas, bateria, teclas o botones mantenidos).
# Uso: tempo.py [corcheas]
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from driver import G
from collections import Counter
import music
def mira(trk,cor=16,modo='portada'):
    g=G()
    if modo=='portada':
        g.c('run 300')
        for _ in range(trk): g.c('key 52','run 4')
    else:   # radio del juego: con R mantenida, con flecha mantenida durante la sintonia o con el boton del robo sin soltar
        g.boot()
        if modo=='R': g.c('hold 52','run 20')
        elif modo=='flecha': g.po('mis',1); g.po('chg',1); g.c('hold 15'); g.c('run 30')
        elif modo=='boton': g.po2('nx',214); g.fl(2); g.c('btn 1 1','run 30')
    a=g.a('mbusca'); c0=None; mal=Counter(); tot=0; m0=g.pk('mst'); vistas=0
    while vistas<=cor:      # mbusca se pasa una vez por pulso (y otra por cada fusion, con otra Y)
        g.c(f'until {a:x} 60','regs',f'peek {g.a("mct"):x} 2',f'peek {g.a("mst"):x} 1')
        if 'hit' not in g.rd(): break
        r=dict(x.split('=') for x in g.rd().split()); v=g.rd().split(); ct=int(v[0],16)+256*int(v[1],16); m=int(g.rd(),16); y=int(r['Y'],16)
        if y not in (0,music.RUTA): continue
        c=int(r['cyc'])-(music.DB if y else 0); t=g.pk('mtrk'); tk=round(music.CLK*60/music.TRACKS[t][2]/32)
        if c0 is not None:  # ct baja lo mismo que el reloj, mas un tick entero cada vez que vence
            e=[(c-c0+ct-ct0-k*tk+32768)%65536-32768 for k in range(5)]; tot+=1
            if 0 not in e: mal[min(e,key=abs)]+=1
        c0=c; ct0=ct
        if m!=m0: m0=m; vistas+=1
    g.close(); return tot,mal
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 16; bad=0
    from concurrent.futures import ThreadPoolExecutor as E
    g=G(); J=[(0,n),(1,n),(2,n)]+[(0,6,x) for x in ('R','flecha','boton') if 'radiocheck' in g.L]; g.close()   # con la musica de fondo no hay radio que pare el juego
    with E(6) as e:
        for j,(tot,mal) in zip(J,e.map(lambda j:mira(*j),J)): bad+=sum(mal.values()) or tot<50; print(j[2] if len(j)>2 else f'pista {j[0]}',': pulsos',tot,'inexactos',sum(mal.values()),dict(mal.most_common(6)),'' if tot>=50 else '<- NO SUENA')
    sys.exit(bad>0)
