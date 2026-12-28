# Equilibrio del combate a pie: partidas de prueba contra el emulador con jugadores simulados. Uso: duelo.py [repeticiones]
#   quieto     no hace nada
#   reacciona  se acerca y, cuando el guardia le apunta, tarda REAC fotogramas (40 ms cada uno) en disparar; pulsa unas 4 veces por segundo
#   salta      no dispara nunca: salta la bala tras el mismo retraso y sigue su camino
#   ataca      dispara en cuanto lo tiene delante
#   punos      sin balas: se acerca y pega
import sys,os,random; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from concurrent.futures import ThreadPoolExecutor
from partida import a_pie
def duelo(modo,sig,reac,semilla,mx=600):
    R=random.Random(semilla); g=a_pie(1); g.po('sig',sig); g.po('hp',6); g.po2('nx',R.randint(30,80)); g.po('rnd',semilla*7+1|1)
    for n,v in dict(gx=R.randint(180,240),gy=148,gdir=1,gmode=0,gst=0,ghp=2,gcad=0,gcl=0,gli=0,gld=140,gtr=0,gon=1).items(): g.po(n,v)
    g.po(g.L['gx']+1,0)
    for k in range(3): g.po(g.L['cest']+k,127)     # sin cajas que ayuden
    if modo=='punos': g.po('pis',0)
    visto=0; tap=0; aire=0; r=None
    for f in range(mx):
        gm,gst=g.pk('gmode',1),g.pk('gst'); x=g.w('nx'); gx=g.w('gx'); d=gx-x; der=d>0
        visto=visto+1 if gm==2 else 0; jx,jy,b=127,127,0
        if modo!='quieto':
            mira=255 if der else 0; enc=g.pk('face')==(0 if der else 1); listo=visto>=reac
            if modo=='salta':
                bala=g.pk(g.L['blf']+2); bx=g.pk(g.L['bxl']+2)+256*g.pk(g.L['bxh']+2)
                if visto>=reac+4 or bala and abs(bx-x)<90: jy=0
            elif modo in('reacciona','ataca'):
                if not enc: jx=mira
                elif (listo or modo=='ataca' and abs(d)<150 or gm==3) and tap<=0: b=1; tap=R.choice((5,6,7))
                elif abs(d)>130 and gm!=2: jx=mira
            elif modo=='punos':
                if abs(d)>26: jx=mira; jy=0 if listo and abs(d)>45 else 127
                elif not enc: jx=mira
                elif tap<=0: b=1; tap=R.choice((5,6,7))
        tap-=1; g.joy(jx,jy); g.c(f'btn 0 {b}'); g.fl(1)
        if g.pk('gmode')==4 and g.pk('gon'): r=('gana',f,6-g.pk('hp')); break
        if g.pk('hp')==0: r=('muere',f,6); break
    r=r or ('sigue',mx,6-g.pk('hp')); g.close(); return r
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 12
    print('busqueda, jugador, reaccion    gana  muere  sigue   segundos  vida perdida')
    with ThreadPoolExecutor(2) as ex:
        for sig in (2,3,4,5):
            for modo,reac in (('quieto',0),('reacciona',6),('reacciona',9),('ataca',0),('salta',6),('punos',6)):
                q=list(ex.map(lambda k:duelo(modo,sig,reac,k),range(n))); c=lambda t:sum(x[0]==t for x in q)
                print(f'  {sig}  {modo:10s} {reac*40:4d} ms   {c("gana"):4d}  {c("muere"):4d}  {c("sigue"):4d}   {sum(x[1] for x in q)/n/25:6.1f}   {sum(x[2] for x in q)/n:6.1f}'); sys.stdout.flush()
