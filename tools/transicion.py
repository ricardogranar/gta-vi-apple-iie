# Mide lo que dura cada cambio de turno y de pantalla, en ms de la maquina PAL: transicion.py
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from driver import G
from partida import a_pie,alvolante
from jugador import fichas
import mundo as m
def ms(a,b): return (b-a)/1015.625
def hasta(g,n,f=900): g.c(f'until {g.a(n):x} {f}'); r=g.rd(); assert r.strip()=='hit',n; return g.regs()[0]
def main():
    g=G(); t0=g.regs()[0]; a=hasta(g,0x6000,3000); b=hasta(g,'title'); c=hasta(g,'playtitle'); print(f'  cargador {ms(t0,a):.0f} ms (bloques, sin contar la tarjeta), $6000 -> title {ms(a,b):.0f}, title -> logotipo {ms(b,c):.0f}')
    g.c('run 60','btn 1 1','run 6','btn 1 0'); a=hasta(g,'footenter'); b=hasta(g,'fmain'); print(f'  portada -> calle: {ms(a,b):.0f} ms'); g.close()
    F=fichas(); g=a_pie(0,mtmr=0); g.po2('nx',2*F[0][10]); g.fl(3); g.c('btn 1 1'); a=hasta(g,'sube'); b=hasta(g,'driveinit'); g.c('btn 1 0'); q=hasta(g,'cocheentra'); c=hasta(g,'main')
    print(f'  calle -> coche: arranque sonoro {ms(a,b):.0f} ms, traer el turno {ms(b,q):.0f}, preparar la carretera {ms(q,c):.0f}; quieto {ms(b,c):.0f} ms')
    g.close(); g=alvolante(0); g.fl(5); g.po('sig',0); g.po('pst',0); g.po('spd',0); g.fl(3); g.po('robable',0); g.c('btn 1 1'); a=hasta(g,'footenter'); g.c('btn 1 0'); q=hasta(g,'pieentra'); b=hasta(g,'fmain')
    print(f'  coche -> {m.IDS[g.pk("scn")]}: traer el turno {ms(a,q):.0f} ms, escena {ms(q,b):.0f}; quieto {ms(a,b):.0f} ms')
    t={}
    for n in [*range(33)]: g.po('gon',0); g.po('grsp',255); g.po('mavt',0); g.po('chg',n); a=hasta(g,'chgscn'); b=hasta(g,'fmain'); t[n]=ms(a,b); g.fl(2)
    k=sorted(t,key=t.get); print(f'  de pantalla a pantalla: {t[k[0]]:.0f} ({m.IDS[k[0]]}) a {t[k[-1]]:.0f} ms ({m.IDS[k[-1]]}), media {sum(t.values())/33:.0f}')
    g.fl(3); g.c('key 1b','run 30','key 51'); a=hasta(g,'portada'); b=hasta(g,'title'); c=hasta(g,'playtitle'); print(f'  salir a la portada: {ms(a,b):.0f} ms y {ms(b,c):.0f} de logotipo'); g.close()
if __name__=='__main__': main()
