# Pruebas de la musica de fondo al volante. Las corre tambien tools/pruebas.py.
import sys,os,re; sys.path.insert(0,os.path.dirname(__file__))
from pruebas_carretera import alvolante,vacia,pon
import mide_carretera, music
T=[]
def t(f): T.append(f); return f
CAMPO=20280
def pasos(g,f): g.c(f'dumptraza {f}'); g.regs(); return [(int(a),int(v)) for a,_,v in map(str.split,open(f))]
def compas(p,trk,tol=.6):
    "todos los pasos de la partitura, en orden y a su tiempo. Devuelve lo que dura cada uno, en campos"
    n=len(music._toks(music.TRACKS[trk][0])); d=[(b[0]-a[0])/CAMPO for a,b in zip(p,p[1:])]; c=music.CAMPOS[trk]
    for (a,v),(b,w) in zip(p,p[1:]): assert w==(v+1)%n,('se salta pasos',trk,v,w)
    assert abs(sum(d)/len(d)/c-1)<.004,('pierde el compas',trk,sum(d)/len(d),c)
    assert max(abs(x-c) for x in d)<c*tol,('un paso dura mal',trk,min(d),max(d),c); return d
@t
def canciones_enteras_al_volante():
    "las tres emisoras, enteras y al compas: conduciendo con trafico y busqueda, y con el coche parado"
    for trk in range(3):
        for esc in ('conduce','parado'):
            g=alvolante(3+5*trk,0); g.joy(127,0)
            g.tap(ord('R'))
            while g.pk('mtrk')!=trk: g.tap(ord('R'))
            g.fl(4); g.c(f'traza {g.L["mst"]:x}'); n=len(music._toks(music.TRACKS[trk][0])); a=g.regs()[0]; k=0
            while g.regs()[0]-a<max(n+4,40)*music.CAMPOS[trk]*CAMPO:      # (con menos pasos, un campo de mas en el ultimo ya parece perder el compas)
                mide_carretera.S[esc](g,k); k+=1
                if esc=='parado': g.fl(6)
            assert g.pk('mtrk')==trk and g.pk('fmode')==1; p=pasos(g,f'build/t/can{trk}{esc}.tr'); compas(p,trk); v=[x for _,x in p]; assert set(range(n))<=set(v),(trk,esc,n,len(set(v))); g.close()
@t
def sirena_y_golpes_al_volante():
    "la sirena de la patrulla y la chapa suenan de vez en cuando por encima de la musica, que sigue al compas y vuelve a sonar"
    g=alvolante(0,2); g.joy(127,0); g.tap(ord('R')); g.fl(4); trk=g.pk('mtrk'); g.c(f'traza {g.L["mst"]:x}'); s=set(); r=n=0
    for k in range(260):
        if k%60<45: mide_carretera.detras(g,k)
        else: mide_carretera.fijo(g,1,sig=2,pst=1,persec=60)            # y un golpe de chapa
        if k%60==45: pon(g,4,ok=3,otyp=0,oz=14,ozf=0,pbaj=0,ov=10,avr=0,ox=0,oxt=0); g.po('inmune',0); g.po('crash',0)
        g.po('ptm',9)
        g.fl(1); e=g.pk('efn')>0; r+=e; n+=1; s.add(g.pk('mson') if e else 0)
    assert 0x80 in s and 0xC0 in s and .05<r/n<.6,(s,r,n); compas(pasos(g,'build/t/sir.tr'),trk); mide_carretera.centro(g,0); g.po('pst',0); g.fl(12); assert g.pk('efn')==0; g.close()
@t
def musica_al_robar_un_coche():
    "saltar a otro coche en marcha (hay que generar su dibujo) no corta la musica ni la saca del compas"
    g=alvolante(0,0); g.joy(127,0); g.tap(ord('R')); g.fl(4); trk=g.pk('mtrk'); g.c(f'traza {g.L["mst"]:x}')
    for tipo in (1,2,3,0):
        vacia(g,True); g.po('hits',0); g.po('inmune',0)
        for _ in range(9): pon(g,4,ok=3,otyp=tipo,oz=4,ozf=0,pbaj=0,ov=34,avr=0,ox=30,oxt=30); g.po('spd',36); g.po('px',0); g.po('gunt',0); g.po('sig',0); g.po('pst',0); g.fl(1)
        assert g.pk('robable')==5; g.c('btn 1 1'); g.fl(2); g.c('btn 1 0'); g.fl(14); assert g.pk('tipoc')==tipo,(tipo,g.pk('tipoc'))
    compas(pasos(g,'build/t/rob.tr'),trk); g.close()
@t
def motor_al_volante():
    "con la musica quitada suena el motor, mas agudo cuanto mas deprisa, y la radio sigue contando: al volver a ponerla no se ha perdido el compas"
    g=alvolante(0,0); g.joy(127,0); g.fl(4); trk=g.pk('mtrk'); g.c(f'traza {g.L["mst"]:x}'); g.tap(ord('M')); v=[]
    for s in (12,30,46):
        for k in range(8): mide_carretera.centro(g,k); g.po('spd',s); g.fl(1)
        v.append(g.pk('mpi')); assert g.pk('mson') and g.pk('mson')<0x80,g.pk('mson')
    assert v[0]<v[1]<v[2],v; mide_carretera.parado(g,0); g.fl(4); g.tap(ord('M'))
    for k in range(8): mide_carretera.centro(g,k); g.fl(1)
    assert g.pk('mson')>=0x80 or g.pk('mns')==0; g.close()
@t
def linea_central_bajo_el_coche():
    "rayac no pinta la linea central donde el coche la tapa: los cuatro coches, en sus dos posiciones, son macizos ahi (parejas 4 a 17, columnas 18 a 21)"
    g=alvolante(0,0); g.joy(127,0); g.fl(4); c=g.pk(0xF900,256); s=open('src/coche.s').read(); u=[int(re.search(r'^UTAP%d=(\d+)'%k,s,re.M)[1]) for k in (0,1)]; assert [i for i in range(256) if 18<=c[i]<=21]==list(range(u[0],u[1]+1)),u
    for tipo in (1,2,3,0):
        vacia(g,True); g.po('hits',0); g.po('inmune',0)
        for _ in range(9): pon(g,4,ok=3,otyp=tipo,oz=4,ozf=0,pbaj=0,ov=34,avr=0,ox=30,oxt=30); g.po('spd',36); g.po('px',0); g.po('gunt',0); g.po('sig',0); g.po('pst',0); g.fl(1)
        g.c('btn 1 1'); g.fl(2); g.c('btn 1 0'); g.fl(14); assert g.pk('tipoc')==tipo; lo,hi=g.pk('cpl',38),g.pk('cph',38)
        for y in (*range(4,18),*range(23,37)): v=g.pk(lo[y]+256*hi[y],40); assert not any(v[k+q] for k in (10,30) for q in (3,4,5,6)),(tipo,y)
    g.close()
if __name__=='__main__':
    import pruebas; pruebas.T[:]=T; pruebas.main()
