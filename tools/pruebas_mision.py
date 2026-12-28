# PRUEBAS DE LA CIUDAD, LAS MISIONES Y LOS SERVICIOS. Uso: pruebas_mision.py [filtro]      J=2 pruebas a la vez
# Empiezan donde haga falta con la misma foto que guarda el juego al volver a la portada (tools/partida.py). Las de las misiones las juega
# tools/jugador.py con los mandos; en las de fallar solo se escribe en la memoria cuando el paso no tiene forma de perder.
#   gana_NN      la mision NN se completa, con cada una de sus dos decisiones: marcas, hora y paga
#   repite_NN    se falla en cada uno de sus pasos: se vuelve al punto de control tal como estaba y luego se completa
import sys,os,random,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import mundo as m, font
from driver import G
from partida import en,a_pie,libre,vacia,linea,pasos,guion,foto,arranca
from jugador import J,fichas,Atasco
from idioma import P
T=[]
def t(f): T.append(f); return f
LEFT,RIGHT,UP,DOWN,SPC,ESC=0x08,0x15,0x0B,0x0A,0x20,0x1B
ID={n:i for i,n in enumerate(m.IDS)}
def din(g): v=g.pk('cash',4); return v[0]*1000+v[1]*100+v[2]*10+v[3]
def visible(g): return linea(g,(g.pk('pg')^0x60)*256)
def quita(g,n=60):      # pasa los dialogos con el boton
    for _ in range(n):
        if g.pk('mavt')==0 and not m.O_TITULO<=g.pk('mop')<=m.O_HABLA: g.fl(11); return
        g.fl(6); g.btn(1,2)
    raise AssertionError('no se acaban los dialogos')
# --- las misiones ---
INI={}
def inicios(dec):
    "como queda la partida al empezar cada mision, segun la referencia, si siempre se elige dec"
    if dec in INI: return INI[dec]
    from duelo_motor import Duelo
    d=Duelo.__new__(Duelo); b=guion(); r=d.m=m.Motor(b); d.R=random.Random(1); out=[]
    while len(out)<=b.nm:
        if r.op==m.O_TITULO and len(r.hechas)==len(out): out.append(dict(marcas=r.marcas,hora=r.hora,scn=r.scn,seg=r.seg,coche=r.tipoc if r.modo=='coche' else None,cash=r.cash,arma=r.arma,bal=r.bal,pis=max(12,r.pis),ga=r.ga,gb=r.gb))
        n,*a=('elegir',dec) if r.op==m.O_ELIGE else d.util(); {'baja':r.baja,'visto':r.visto}.get(n,getattr(r,n))(*a)
    INI[dec]=out; return out
def fotografia(k,dec):
    f=dict(inicios(dec)[min(k,guion().nm)])
    if k>guion().nm: f.update(scn=ID['CEN1'],coche=None)      # un encargo suelto
    return f
def gana(k):
    b=guion()
    for dec in (0,1):
        f=fotografia(k,dec); j=en(k,clase=J,**f); j.mira(); j.t0=j.regs()[0]; j.elige=lambda h:dec; d0=din(j)
        assert j.mhec==k and j.mop==m.O_TITULO,(k,j.mhec,j.mop)
        j.juega(lambda s: s.mhec>k,900); w=inicios(dec)
        assert din(j)>=min(9999,d0-800),('se ha quedado sin dinero',k,dec,d0,din(j))
        if k<b.nm: assert (j.pk('mmar'),j.pk('hora'))==(w[k+1]['marcas'],w[k+1]['hora']),(k,dec,j.pk('mmar'),j.pk('hora'),w[k+1])
        TIEMPO[k,dec]=j.reloj(); j.close()
TIEMPO={}
def estropea(j):
    "falla el paso en curso como lo haria un jugador torpe: quieto hasta que lo maten, se acabe el reloj, se escape o lo vean. Devuelve la causa"
    j.suelta(); forzado=False; N=20 if j.mop==m.O_AGUANTAR else 100      # en AGUANTAR, antes de que se cumpla
    for n in range(500):
        if n==N: forzado=True; j.po('sig',5); j.po('hp',1); j.po('hits',5)       # no hay peligro: que vengan a por el
        if n>N and j.fmode or n==(300 if N==100 else 45): j.po('busted',1)          # detenido, o nadie en pie
        if n>N and n%25==0: j.po('sig',5); j.po('grsp',1)
        if j.mreg_sigilo() and n<100:                                              # que lo vean: se pone delante
            e=[e for e in j.enemigos() if e['m']!=4]
            if e: d=e[0]['x']-j.x; j.palo(1 if d>30 else -1 if d<-30 else 0)
        if j.fmode: j.palo(0,1)
        j.c(f'until {j.L["mrecar"]:x} 8')
        if j.rd().strip()=='hit': return j.pk('mavq'),forzado
        j.mira()
        if j.fmode: j.palo()
        if m.O_TITULO<=j.mop<=m.O_ELIGE: return None,forzado
    raise AssertionError(('no hay forma de fallar',m.OPS[j.mop],j.scn,j.fmode))
J.mreg_sigilo=lambda s: s.v('mreg')&1 and s.scn==s.v('mgl') and not s.fmode
def repite(k):
    b=guion(); L=[(pc,op) for pc,op,a,pt in pasos(k) if op>=m.O_IR]; vistos=set(); n=0
    while len(vistos)<len(L):
        dec=n%2; n+=1
        if n>2*len(L)+2: break
        f=fotografia(k,dec); j=en(k,clase=J,**f); j.mira(); j.t0=j.regs()[0]; j.elige=lambda h:dec
        falta=lambda s: s.mhec>k or s.mop>=m.O_IR and s.v('mavt')==0 and s.mpc not in vistos and s.mhec==k
        j.juega(falta,900)
        if j.mhec>k: j.close(); vistos|={pc for pc,_ in L if dec and n>2}; continue
        pc=j.mpc; vistos.add(pc); a=j.fotozeta(); causa,forz=estropea(j)
        if causa is None: j.close(); continue
        d=max(0,a['cash']-100*m.MULTA[causa]); j.c('run 12'); assert m.FALLO[causa].strip('_ ')[:6] in visible(j),(k,pc,causa,visible(j))
        j.c(f'until {j.L["mentra"]:x} 300'); assert j.rd().strip()=='hit'; j.fl(3); j.mira(); z=j.fotozeta(); a['cash']=d
        assert z['pc']==a['pc'] and all(z[q]==a[q] for q in ('hora','marcas','cash','hechas','fmode')),(k,hex(pc),a,z)
        assert j.pk('mrep')>=1 and (j.fmode or j.hp==6) and (j.fmode or j.scn==a['scn']),(k,hex(pc),j.pk('mrep'),j.hp,j.scn,a['scn'])
        if n in (1,2) or pc==L[-1][0]: j.fallos=1; j.plan=[]; j.juega(lambda s: s.mhec>k,900)          # y luego se completa
        j.close()
def fotozeta(s):      # lo que hay en la foto del ultimo punto de control
    e=s.pk('fotoa',17); z=s.pk('fotoz',10); return dict(pc=e[0]+256*e[1],hora=e[3],marcas=e[4],hechas=e[8],cash=int(''.join(map(str,e[13:17]))),fmode=z[7],scn=z[8],sig=z[0])
J.fotozeta=fotozeta
for k in range(len(guion().ini)-0):
    if not any(op==m.O_FIN for _,op,_,_ in pasos(k)): continue
    nom=f'{k+1:02d}' if k<guion().nm else f'encargo{k-guion().nm+1}'
    T.append((lambda k: lambda: gana(k))(k)); T[-1].__name__='gana_'+nom; T[-1].__doc__='se completa con cada decision'
    T.append((lambda k: lambda: repite(k))(k)); T[-1].__name__='repite_'+nom; T[-1].__doc__='se falla en cada paso, se repite desde el punto de control y se completa'
# --- la ciudad ---
@t
def bordes():
    "andando se sale por los dos lados de cada pantalla a la que toca, y se vuelve por el mismo sitio; donde no hay nada, no se pasa"
    F=fichas(); g=a_pie(0)
    for n in range(33):
        for lado,x,k in ((1,14,LEFT),(2,262,RIGHT)):
            d=F[n][lado]; lleva(g,n,d=d); g.po2('nx',x); g.fl(1); g.joy(0 if lado==1 else 255); g.fl(5); g.joy(); g.fl(3)
            if d==255: assert g.pk('scn')==n and g.w('nx')==(10 if lado==1 else 269),(n,lado,g.pk('scn'),g.w('nx'))
            else:
                assert g.pk('scn')==d,(n,lado,g.pk('scn')); vacia(g); x=g.w('nx')
                if F[d][3]==n: continue             # de la azotea se baja por la escalera
                assert x<=60 if lado==2 else x>=215,(n,d,x)
                g.po2('nx',262 if lado==1 else 14); g.joy(255 if lado==1 else 0); g.fl(5); g.joy(); g.fl(3); assert g.pk('scn')==n,(n,d,'no vuelve',g.pk('scn'))
    g.close()
def limpia(g): g.fl(4); g.po('mtmr',0); g.po('mavt',0); g.po('oft',0); g.fl(10)      # sin avisos cortos: queda lo que se puede hacer (la oferta sale al sexto fotograma)
def lleva(g,n,entm=0,d=None):       # a la pantalla n; el objetivo, en otra que no sea ni esa ni d
    vacia(g); g.po('msit',next(q for q in (31,6,12,17) if q not in (n,d,g.pk('scn')))); g.po('entm',entm); g.po('sig',0); g.po('chg',n); g.fl(3); vacia(g); g.fl(1); assert g.pk('scn')==n,(n,g.pk('scn'))
@t
def puertas():
    "cada puerta dice a donde da, se abre con el boton 1 y se vuelve a salir por ella"
    F=fichas(); g=a_pie(0); textos=set()
    for n in range(33):
        for i in (4,7):
            x,y,d=F[n][i:i+3]
            if d==255 or d>=128: continue
            lleva(g,n,d=d); g.po2('nx',2*x); g.po('ny',y); g.po('ngr',1); limpia(g); a=visible(g); assert P('BOTÓN 1') in a,(n,a); textos.add(a)
            g.btn(1,2); g.fl(4); assert g.pk('scn')==d,(n,d,g.pk('scn')); vacia(g); q=next(j for j in (4,7) if F[d][j+2]==n); assert abs(g.w('nx')-2*F[d][q])<4 and g.pk('ny')==F[d][q+1],(n,d,g.w('nx'),F[d])
            limpia(g); assert P('BOTÓN 1') in visible(g),(d,visible(g)); g.btn(1,2); g.fl(4); assert g.pk('scn')==n,(n,d,'no vuelve'); vacia(g)
    assert len(textos)>=8,textos; g.close()
@t
def azotea():
    "por la escalera de CEN4 se sube a la azotea con el boton 1 o de un salto, y se baja a lo alto de la escalera"
    for salto in (0,1):
        g=a_pie(3); lleva(g,3,d=4); g.po2('nx',104); g.po('ny',64); g.po('ngr',1); limpia(g); assert P('AZOTEA') in visible(g),visible(g)
        if salto: g.joy(127,0); g.fl(12); g.joy(); g.fl(4)
        else: g.btn(1,2); g.fl(4)
        assert g.pk('scn')==4,(salto,g.pk('scn')); vacia(g); g.po2('nx',14); g.joy(0); g.fl(5); g.joy(); g.fl(4); assert g.pk('scn')==3 and g.pk('ny')==64,(g.pk('scn'),g.pk('ny')); g.close()
@t
def huecos():
    "caer al agua o al vacio quita un punto y devuelve al borde del que se salto, en suelo firme; tambien al segundo jugador"
    F=fichas(); n0=0
    for n in range(33):
        for h in (12,14):
            a,b=F[n][h],F[n][h+1]
            if not b: continue
            for izq in (0,1):
                g=a_pie(n,two=bool(izq),face=izq); [g.po(g.L['cest']+i,120) for i in range(3)]; g.po('hp',6); x=2*b-12 if izq else 2*a+8; g.po2('nx',x); g.po('ny',140); g.po('ngr',0); g.po('vy',1); v=[]
                for _ in range(30): g.fl(1); v.append((g.w('nx'),g.pk('ny'),g.pk('hp')))
                x,y,hp=v[-1]; hp=min(q[2] for q in v); assert y==148 and hp==5 and g.pk('ngr'),(n,h,izq,v[-6:]); assert (x<2*a if not izq else x>=2*b),(n,h,izq,x,2*a,2*b); n0+=1
                if izq: g.po2('nx2',2*a+20); g.po('ny2',140); g.po('ngr2',0); g.po('hp2',6); g.fl(30); assert (g.pk('hp2'),g.pk('ny2'),g.pk('hp'))==(5,148,5),(n,g.pk('hp2'),g.pk('ny2'))
                g.close()
    assert n0>=12,n0
@t
def hueco_ya_caido():
    "el que muere en el aire encima de un hueco no sigue cayendo por debajo del dibujo: queda en el borde; solo, se repite la escena; a dos, el companero lo levanta"
    F=fichas(); n0=0
    for n in range(33):
        for h in (12,14):
            a,b=F[n][h],F[n][h+1]
            if not b: continue
            for two in (False,True):
                for q in ('','2') if two else ('',):
                    g=a_pie(n,two=two); vacia(g); g.po2('nx'+q,a+b); g.po('ny'+q,130); g.po('ngr'+q,0); g.po('vy'+q,5); g.po('hp'+q,0); g.po('dwn'+q,125 if two else 22); v=[]
                    for _ in range(16): g.fl(1); v.append(g.pk('ny'+q))
                    assert max(v)<157 and v[-1]==148 and g.pk('ngr'+q),(n,h,two,q,v); x=g.w('nx'+q); assert not 2*a<=x<2*b,(n,h,x,2*a,2*b); assert 0<=x<280,x
                    g.regs(); g.close(); n0+=1
    assert n0>=18,n0
@t
def agua_y_caja():
    "con la regla del agua, al caer se pierde la ultima caja cogida"
    k,pc=next((k,q[0]) for k in range(guion().nm) for q in pasos(k) if q[1]==m.O_COGER and any(p[1]==m.O_REGLA and p[2][0]==m.AGUA for p in pasos(k)))
    l=next(q[2][0]&63 for q in pasos(k) if q[0]==pc); F=fichas()[l]; g=en(pc=pc,scn=l,regla=m.AGUA); quita(g); vacia(g)
    n=g.pk('mn'); g.po2('nx',2*F[42]); g.po('ny',F[43]); g.po('ngr',1); g.fl(3); assert g.pk('mn')==n-1,(n,g.pk('mn'))
    g.po2('nx',2*F[12]+10); g.po('ny',150); g.po('ngr',0); g.po('vy',5); g.fl(8); assert g.pk('mn')==n,('no se pierde la caja',g.pk('mn')); g.close()
@t
def coches_aparcados():
    "cada coche aparcado se coge, es de su tipo, sale en el tramo de esa parada y al bajar alli mismo queda donde se deja"
    F=fichas(); n0=0
    for n in range(33):
        if not F[n][10]: continue
        g=a_pie(n); g.po('mtmr',0); g.po('oft',0); g.po2('nx',2*F[n][10]); g.po('ny',148); g.po('ngr',1); g.fl(8); a=visible(g); assert P('BOTÓN 1') in a,(n,a)
        g.c('btn 1 1','run 10','btn 1 0','run 120'); g.fl(2); assert (g.pk('fmode'),g.pk('tipoc'))==(1,F[n][11]),(n,g.pk('fmode'),g.pk('tipoc'))
        p=g.pk('seg')//2; assert m.PARADA[p]==n or m.PARADA[p] in cerca(n),(n,p,m.PARADA[p]); n0+=1
        g.po('sig',0); g.po('spd',0); g.po('pst',0); g.po('seg',2*p); g.fl(2); g.c('btn 0 1','run 10','btn 0 0','run 20'); g.fl(2); g.btn(1,2); g.c('run 60'); g.fl(3)
        assert (g.pk('fmode'),g.pk('scn'))==(0,m.PARADA[p]),(n,p,g.pk('fmode'),g.pk('scn')); g.close()
    assert n0==sum(F[n][10]>0 for n in range(33))>=14,n0
def cerca(n):    # las pantallas de su misma calle
    F=fichas(); de={n}; Q=[n]
    while Q:
        for q in (F[Q[-1]][1],F[Q.pop()][2]):
            if q<33 and q not in de: de.add(q); Q.append(q)
    return de
@t
def paradas():
    "en las 24 paradas de la carretera se baja en la pantalla que toca cuando el paso no es de ir a ninguna, y el coche queda alli para volver a cogerlo"
    F=fichas(); g=a_pie(0); al_volante(g,0)
    for p in range(24):
        n=m.PARADA[p]; g.po('msit',255); g.po('sig',0); g.po('pst',0); g.po('spd',0); g.po('seg',2*p); g.fl(3); g.btn(1,2); g.c('run 60'); g.fl(3); vacia(g)
        assert (g.pk('fmode'),g.pk('scn'))==(0,n),(p,g.pk('fmode'),g.pk('scn')); x=2*F[n][10]
        if x or g.pk('escd',48)[10]:
            x=x or 2*g.pk('escd',48)[10]; assert abs(g.w('nx')-x)<4,(n,g.w('nx'),x)
            g.po('mgua',0); g.c('btn 1 1','run 10','btn 1 0','run 120'); g.fl(2); assert g.pk('fmode')==1 and m.PARADA[g.pk('seg')//2]==n,(n,g.pk('fmode'),g.pk('seg'))
        else: al_volante(g,0)
    g.close()
def al_volante(g,n):       # con el coche de la pantalla n
    if g.pk('scn')!=n: lleva(g,n)
    g.po2('nx',2*fichas()[n][10]); g.po('ny',148); g.po('ngr',1); g.fl(2); g.c('btn 1 1','run 10','btn 1 0','run 110'); g.c('btn 0 1','run 10','btn 0 0','run 10'); g.fl(3); assert g.pk('fmode')==1
@t
def progreso():
    "al volver a la portada la partida sigue donde estaba, a pie y al volante; N empieza otra"
    for k,volante in ((4,0),(9,1)):
        g=G(); g.c('run 400'); q=linea(g,0x4000,184,0,40); assert P('JUGAR') in q and P('NUEVA') not in q,q; g.close()
        f=fotografia(k,0); f.update(coche=None,scn=0); g=en(k,clase=G,**f); quita(g); vacia(g)
        if volante: al_volante(g,0)
        d=din(g); pc=g.w('mpc'); g.c(f'key {ESC:x}','run 30','key 51','run 400'); assert g.pk('fval')==0xA5; q=linea(g,0x4000,184,0,40); assert P('SEGUIR') in q and P('N:NUEVA') in q,q
        arranca(g); e=(g.pk('mhec'),din(g),g.w('mpc'),g.pk('mmar')); assert e==(k,d,pc,f['marcas']) or e[0]==k and e[2]<=pc,(e,k,d,pc)
        g.c(f'key {ESC:x}','run 30','key 51','run 400','key 4e','run 30'); arranca(g); assert (g.pk('mhec'),din(g),g.pk('mmar'),g.w('mpc'))==(0,350,0,0),(g.pk('mhec'),din(g),g.w('mpc')); g.close()
# --- los servicios ---
ARMAS=ID['ARMAS']; HAB3=ID['HAB3']; CLUB=ID['CLUB']
def tienda(two=False,modo='palanca',**f):
    g=a_pie(ARMAS,two=two,foto_=f); F=fichas()[ARMAS]; i=next(i for i in (4,7) if F[i+2]==0x80); g.po('mtmr',0); g.po('oft',0); g.po2('nx2' if modo=='dos' else 'nx',2*F[i]); g.po2('nx' if modo=='dos' else 'nx2',2*F[i]-100); g.fl(8); assert P('BOTÓN 1') in visible(g),visible(g)
    g.c('hold 20' if modo!='palanca' else 'btn 1 1','run 8','hold 0','btn 1 0','run 20'); return g
def baja(g,modo):
    if modo=='palanca': g.joy(127,255); g.c('run 5'); g.joy(); g.c('run 5')
    else: g.c('hold a','run 5','hold 0','run 5')
def compra(g,modo): g.c('btn 1 1' if modo=='palanca' else 'hold 20','run 5','btn 1 0','hold 0','run 25')
@t
def armeria():
    "las cuatro cosas, con la palanca, con el teclado y desde el segundo jugador: cobra lo que dice, da lo que dice, y sin dinero no da nada"
    for modo in ('palanca','teclado','dos'):
        g=tienda(two=modo=='dos',modo=modo,cash=2400,pis=20); g.po('hp',2); d=2400; assert g.pk('vop')==0,modo
        for i,(precio,q,_) in enumerate(m.TIENDA):
            assert g.pk('vop')==i,(modo,i,g.pk('vop')); compra(g,modo); d-=100*precio; assert din(g)==d,(modo,i,din(g),d)
            if i==0: assert g.pk('pis')==44,g.pk('pis')
            elif i<3: assert (g.pk('arm'),g.pk('bal'))==(i,(50,20)[i-1]),(modo,i,g.pk('arm'),g.pk('bal'))
            else: assert g.pk('hp')==6
            baja(g,modo)
        compra(g,modo); g.fl(4); assert g.regs()[1] and g.pk('scn')==ARMAS; f=g.regs()[1]; g.c('run 20'); assert g.regs()[1]>f+5,'no sale'; g.close()
        g=tienda(two=modo=='dos',modo=modo,cash=50,pis=20)
        for i in range(4): compra(g,modo); assert din(g)==50 and (g.pk('arm'),g.pk('pis'))==(0,20),(modo,i); baja(g,modo)
        g.c(f'key {ESC:x}','run 30'); f=g.regs()[1]; g.c('run 20'); assert g.regs()[1]>f+5,'ESC no sale'; g.close()
@t
def botiquin_sin_falta():
    "con la vida entera el botiquin no se cobra y se dice por que; con dos jugadores, basta con que le falte a uno"
    for two in (False,True):
        g=tienda(two=two,cash=900); [baja(g,'palanca') for _ in range(3)]; assert g.pk('vop')==3; compra(g,'palanca'); assert din(g)==900 and P('YA TIENES TODA LA VIDA') in visible(g),(din(g),visible(g))
        g.po('hp2' if two else 'hp',3); g.c('run 60'); compra(g,'palanca'); assert din(g)==600 and g.pk('hp')==6 and (g.pk('hp2')==6 or not two),(din(g),g.pk('hp'),g.pk('hp2')); g.close()
@t
def radio_contesta():
    "M y R sacan enseguida el nombre de la emisora, tambien delante de una puerta, de un coche o en una parada; luego vuelve la oferta"
    n=ID['CEN1']; g=a_pie(n); limpia(g)
    for q in (4,10): g.po2('nx',2*fichas()[n][q]); g.po('mtmr',0); g.fl(30); assert P('BOTÓN 1') in visible(g) or P('VE A') in visible(g),visible(g); [(g.tap(ord(k)),g.fl(8),mira_radio(g,k)) for k in 'RMMR']; g.fl(90); assert 'VICE RADIO:' not in visible(g) and P('EN BUCLE:') not in visible(g),visible(g)
    al_volante(g,n); g.fl(20); [(g.tap(ord(k)),g.fl(14),mira_radio(g,k)) for k in 'RMMR']; g.fl(90); assert 'VICE RADIO:' not in visible(g) and P('EN BUCLE:') not in visible(g),visible(g); g.close()      # (al volante cada linea se queda al menos MMIN fotogramas)
def mira_radio(g,k):
    n='VICE RADIO: APAGADA' if g.pk('moff') else ('EN BUCLE: ' if g.pk('mbuc') else 'VICE RADIO: ')+('FLOWER','AMANECE','EOO')[g.pk('mtrk')]; assert visible(g).startswith(P(n)),(k,n,visible(g))
@t
def musica_en_servicios():
    "M y R tambien valen en la armeria y en los creditos del final, y M en el baile; al seguir una partida desde la portada, el bucle y el silencio siguen como estaban"
    e=lambda g: (g.pk('moff'),g.pk('mbuc'))
    def toca(g,k): g.c(f'hold {ord(k):x}','run 5','hold 0','run 8')
    for two in (False,True):
        g=tienda(two=two); toca(g,'R'); assert e(g)==(0,1); toca(g,'M'); assert e(g)==(1,0); toca(g,'M'); assert e(g)==(0,0); toca(g,'R'); g.c('key 1b','run 60'); g.fl(3); assert e(g)==(0,1) and g.pk('scn')==ARMAS; g.close()
    for k in ('','M','MM'):      # (bailando, M solo la quita: vuelve al acabar, con otra M)
        g=pista(); g.fl(6); [toca(g,x) for x in k]; q=int('M' in k); assert e(g)==(q,1),(k,e(g)); g.c(f'key {ESC:x}','run 60'); g.fl(3); assert e(g)==(q,0),(k,e(g)); g.tap(ord('M')); g.fl(2); assert e(g)==(1-q,0); g.close()
    for k,q in (('R',(0,1)),('RRR',(0,1)),('M',(1,0))):
        g=a_pie(0); [(g.tap(ord(x)),g.fl(6)) for x in k]; r=g.pk('emis',3); assert r[0]==(2 if k=='RRR' else 0); g.c(f'key {ESC:x}','run 30','key 51','run 400','btn 1 1','run 6','btn 1 0','run 100'); g.fl(3); assert g.pk('fmode')==0 and e(g)==q and g.pk('emis',3)==r and g.pk('mtrk')==r[0],(k,e(g),r); g.close()
    g=a_pie(0); g.tap(ord('R')); g.fl(6); g.c(f'key {ESC:x}','run 30','key 51','run 400','key 4d','run 30','btn 1 1','run 6','btn 1 0','run 100'); g.fl(3); assert e(g)==(1,0),'la M de la portada tambien acaba el bucle'
    g.tap(ord('R')); g.fl(3); assert e(g)==(0,1) and g.pk('mtrk')==0,'R tras el silencio pone la cancion del sitio, no la siguiente'; g.close()
@t
def bombo_al_paso():
    "si se quita la musica bailando, o antes, el bombo sigue cayendo con las flechas"
    for antes in (False,True):
        if antes: g=pista(moff=1); assert (g.pk('moff'),g.pk('bpe'))==(1,0)
        else: g=pista(); g.fl(3); g.tap(ord('M')); assert (g.pk('moff'),g.pk('bpe'))==(1,1)
        T=[59*i/4 if g.pk('bpe') else 12*i for i in range(17)]; v=[]
        while len(v)<9: g.c(f'until {g.L["suena"]:x} 60'); assert g.rd().startswith('hit'); v.append(g.pk('bfr')); g.c('run 2')
        assert all(min(abs(b-t) for t in T)<=1 for b in v) and all(10<=y-x<=16 for x,y in zip(v,v[1:])),(antes,v); g.close()
@t
def tecla_mantenida():
    "con la autorrepeticion del teclado de verdad, M y R mantenidas en la armeria y M en los creditos del final valen una sola vez"
    if not os.path.exists('build/hw/emuhw'): return
    def cambios(g,k,n):
        v=[g.pk(n)]; g.c(f'hold {ord(k):x}')
        for _ in range(60): g.c('run 2'); v.append(g.pk(n))
        g.c('hold 0'); g.close(); return sum(a!=b for a,b in zip(v,v[1:]))
    ant=os.environ.get('EMU'); os.environ['EMU']='build/hw/emuhw'
    try:
        assert cambios(tienda(),'M','moff')==1; assert cambios(tienda(),'R','mbuc')==1; g=tienda(); g.c('hold 52','run 6','hold 0','run 10'); assert g.pk('mbuc')==1; assert cambios(g,'R','mtrk')==1
        assert cambios(en_creditos(),'M','moff')==1
    finally: os.environ.pop('EMU') if ant is None else os.environ.update(EMU=ant)
@t
def compra_no_se_pierde():
    "lo comprado se conserva si luego se falla"
    g=tienda(cash=1500); baja(g,'palanca'); compra(g,'palanca'); assert (g.pk('arm'),din(g))==(1,700); g.c(f'key {ESC:x}','run 30'); g.fl(3); g.po('hp',0); g.po('busted',1); g.c('run 200'); g.fl(3); assert (g.pk('arm'),g.pk('bal'),din(g),g.pk('hp'))==(1,50,400,6),(g.pk('arm'),g.pk('bal'),din(g),g.pk('hp')); g.close()
@t
def taller():
    "pintar el coche quita la busqueda y cuesta $400; sin dinero, lo que lleves; si no te buscan no cobra"
    F=fichas()[HAB3]; i=next(i for i in (4,7) if F[i+2]==0x81)
    for sig,d0,sig1,d1 in ((4,500,0,100),(3,100,0,0),(0,500,0,500)):
        g=a_pie(HAB3,foto_=dict(cash=d0)); g.po('sig',sig); vacia(g); g.po('mtmr',0); g.po2('nx',2*F[i]); g.fl(8); assert P('BOTÓN 1') in visible(g); g.btn(1,2); g.c('run 200'); g.fl(6); assert (g.pk('sig'),din(g))==(sig1,d1),(sig,d0,g.pk('sig'),din(g)); g.close()
def pista(two=False,tecla=False,**v):
    g=a_pie(CLUB,two=two,**v); g.po('mtmr',0); g.po('oft',0); g.po2('nx',196); g.po('sig',5); vacia(g); g.fl(8); assert P('BOTÓN 1') in visible(g),visible(g); g.c('hold 20' if tecla else 'btn 1 1','run 5','hold 0','btn 1 0','run 4'); return g
@t
def baile():
    "16 flechas: bien bailadas quitan hasta cinco barras; sin hacer nada, ninguna; ESC sale; con la palanca, el teclado y el segundo jugador"
    for modo in ('palanca','teclado','dos','quieto','mal'):
        g=pista(two=modo=='dos',tecla=modo=='teclado'); ult=-1
        for _ in range(500):
            i=g.pk('bpa')
            if i>=16 or g.pk('curm')==255: break
            q=g.pk('bdi',16)[i]; q=q^1 if modo=='mal' else q
            if modo!='quieto' and i!=ult and (12*i+(2*i+3*i//4+8 if g.pk('bpe') else 0)+36-g.pk('bfr'))&255<=2:
                ult=i
                if modo in ('palanca','mal'): g.joy(*((0,127),(255,127),(127,0),(127,255))[q]); g.fl(2); g.joy(); g.fl(1)
                else: g.c(f'hold {(LEFT,RIGHT,UP,DOWN)[q]:x}'); g.fl(2); g.c('hold 0'); g.fl(1)
            else: g.fl(1)
        bien=g.pk('bac'); g.c('run 40'); g.fl(4); s=g.pk('sig')
        if modo in ('quieto','mal'): assert bien<=1 and s==5,(modo,bien,s)
        else: assert bien>=15 and s==0,(modo,bien,s)
        f=g.regs()[1]; g.c('run 30'); assert g.regs()[1]>f+8,'no vuelve'; assert g.pk('ny')==148 and g.pk('scn')==CLUB; g.close()
    g=pista(); g.fl(30); g.c(f'key {ESC:x}','run 30'); vacia(g); g.fl(4); g.joy(0); x=g.w('nx'); g.fl(6); assert g.w('nx')<x,'ESC no sale'; g.close()
@t
def contactos():
    "cada personaje dice algo suyo cuando no hay nada con el"
    F=fichas(); r=set()
    for n in range(33):
        if not F[n][46]: continue
        g=a_pie(n); g.po('mtmr',0); g.po('oft',0); g.po2('nx',2*F[n][46]); g.po('ny',148); g.po('ngr',1); g.fl(8); a=visible(g)
        if P('BOTÓN 1') in a and P('ENTRAR') not in a and P('SALIR') not in a: g.btn(1,2); g.fl(6); r.add(visible(g).strip())
        g.close()
    assert len(r)>=3 and all(':' in x and P('BOT') not in x for x in r) and not any('~' in x for x in r),r
def en_creditos():
    k=guion().nm-1; pc=next(p for p,op,a,_ in pasos(k) if op==m.O_FIN); ant=[p for p,op,a,_ in pasos(k) if p<pc and op>=m.O_TITULO][-1]
    g=en(pc=ant,scn=ID['SALON'],marcas=255)
    for _ in range(40):
        if g.pk('mhec')>k: break       # y no se toca nada mas: el boton quitaria los creditos
        g.btn(1,2); g.fl(6)
    return g
@t
def creditos():
    "tras la ultima mision salen los creditos, se quitan con el boton y siguen los encargos"
    k=guion().nm-1; g=en_creditos()
    assert g.pk('mhec')==k+1,(g.pk('mhec'),g.pk('mop')); v=[(g.c('run 3'),g.pk('mns'))[1] for _ in range(66)]; assert 0x80 in v[20:],'sin musica'; f=g.regs()[1]; g.c('run 40'); assert g.regs()[1]==f,'no salen los creditos'; g.shot('build/t/creditos.ppm')
    for x,q in (('M',1),('M',0),('R',0)): g.c(f'hold {ord(x):x}','run 5','hold 0','run 10'); assert g.regs()[1]==f and g.pk('moff')==q,(x,'M y R no quitan los creditos')
    g.c('btn 1 1','run 10','btn 1 0','run 60'); quita(g); assert g.pk('mhec')==k+1 and g.pk('mop')>=m.O_IR; g.close()
# --- fallos encontrados al revisar (27-12-2026) ---
def pasos_de(op,k): return next(q[0] for q in pasos(k) if q[1]==op)
@t
def distancia_al_volante():
    "la distancia de la pista baja al conducir; en la parada pone FRENA, y tambien si se ha pasado sin salir del distrito: al bajar se vuelve a ella"
    pc=pasos_de(m.O_LLEVAR,0); d=ID['PLA2']; p=m.PARADA.index(d); g=en(pc=pc,scn=d,coche=0,seg=2); g.po('mtmr',0)
    for seg in range(2,16):
        g.po('sig',0); g.po('pst',0); g.po('spd',30); g.po('seg',seg); g.fl(3); a=visible(g)[26:34].strip()
        assert a in {P('¡FRENA!') if q//2>=p else f'{2*p-q} KM' for q in (seg,g.pk('seg'))},(seg,g.pk('seg'),a)
    g.po('spd',0); g.fl(4); g.po('spd',0); g.fl(4); assert g.pk('seg')//2>p and P('BAJAR AL CLUB') in visible(g),(g.pk('seg'),visible(g))
    g.btn(1,2); g.c('run 150'); g.fl(3); assert (g.pk('fmode'),g.pk('scn'),g.pk('ctuy'))==(0,d,d) and g.w('mpc')!=pc,(g.pk('fmode'),g.pk('scn'),hex(g.w('mpc'))); g.close()
@t
def corazones_de_uno():
    "con un jugador, una caida al agua no pinta los corazones del segundo encima de la ayuda"
    n=ID['PUE2']; g=a_pie(n); g.fl(3); a=linea(g,y0=184); assert P('ESPACIO') in a,a
    g.po2('nx',2*fichas()[n][12]+8); g.po('ny',140); g.po('ngr',0); g.po('vy',1); g.fl(12); assert g.pk('hp')==5,g.pk('hp'); b=linea(g,y0=184); assert a==b,(a,b); g.close()
@t
def charla_no_se_alarga():
    "los golpes a un coche (el contador de la linea) no hacen empezar otra vez la charla que tapa el objetivo"
    pc=next(q[0] for q in pasos(5) if q[1]==m.O_SEGUIR); v=[]
    for toca in (0,1):
        g=en(pc=pc,scn=0,coche=0,seg=2); g.po('mn',0); n=0
        for i in range(150):
            g.fl(1); g.po('sig',0); g.po('mfue',0); g.po('spd',30)
            if P('BECARIO') in visible(g):
                n+=1
                if toca and i%12==0: g.po(g.L['mdir'],1)       # lo que hace mfalta
        v.append(n); g.close()
    assert v[0]>20 and abs(v[0]-v[1])<=2,v
@t
def arma_que_no_se_pierde():
    "una caja con otra arma no quita la que se lleva si tiene mas balas que una caja; si tiene pocas, si"
    for bal,queda in ((50,1),(12,2)):
        g=a_pie(1); g.po('arm',1); g.po('bal',bal); F=fichas()[1]; x,y=2*F[40],F[41]; g.po('cest',0); g.fl(2); g.po('ctip',2); g.po('cest',0x80); g.po2('nx',x); g.po('ny',y); g.po('ngr',1); g.fl(6); assert g.pk('arm')==queda,(bal,g.pk('arm'),g.pk('bal')); g.close()
@t
def primero_el_objetivo():
    "al entrar en una pantalla se lee el objetivo, y luego la oferta de la puerta que se tiene delante"
    n=ID['CEN1']; g=a_pie(n); g.po2('nx',2*fichas()[n][4]); limpia(g); g.btn(1,2); g.c('run 60'); assert g.pk('scn')==ID['RADIO'],g.pk('scn'); vacia(g); g.po('mtmr',0); g.fl(6); a=visible(g); g.fl(30); b=visible(g)
    assert P('BOTÓN 1') not in a and a.strip() and b.strip()==P('BOTÓN 1: SALIR A LA CALLE'),(a,b); g.close()
@t
def ganar_cayendo():
    "si se cumple el paso a la vez que uno cae, se levanta: no se repite lo que ya estaba ganado"
    pc=pasos_de(m.O_ELIMINAR,2); f=fotografia(2,0); f.update(scn=ID['HAB4'],coche=None); g=en(pc=pc,**f); g.fl(3); vacia(g); g.po('hp',0); g.po('dwn',20); g.po('mn',0); g.fl(12); assert m.O_TITULO<=g.pk('mop')<=m.O_ELIGE and g.pk('dwn')==0 and g.pk('hp')==2,(g.pk('mop'),g.pk('dwn'),g.pk('hp')); g.close()
@t
def fallar_no_castiga():
    "cada intento fallido de aguantar o de seguir pide menos segundos, nunca mas; y un reloj da mas"
    for op,k,v,f in ((m.O_AGUANTAR,6,'mt',{}),(m.O_SEGUIR,5,'mn',dict(coche=0,scn=0,seg=2)),(m.O_EMBESTIR,5,'mt',dict(coche=0,scn=0,seg=2))):
        pc=pasos_de(op,k); g=en(pc=pc,**{**fotografia(k,0),'coche':None,**f}); g.fl(4); r=[]
        for i in range(6):
            assert (g.pk('mop'),g.pk('mrep'))==(op,min(4,i)),(k,i,m.OPS[g.pk('mop')],g.pk('mrep')); r.append(g.pk(v)); g.po('busted',1); g.c('run 200'); g.fl(3); vacia(g)
        q=r[0]; e=[q+10*min(4,i) for i in range(6)] if op==m.O_EMBESTIR else [max(8,q-3*min(4,i)) for i in range(6)]
        assert all(0<=b-a<=(3 if op==m.O_EMBESTIR else 1) for a,b in zip(r,e)),(m.OPS[op],r,e); g.close()      # al leerlo han corrido un par de segundos
@t
def sigilo_se_afloja():
    "si te ven en una de sigilo, al repetir hay un guardia menos, y siempre queda uno"
    q=[x for x in pasos(1) if x[1]==m.O_IR and x[2][0]&63==ID['NAVE']][0]
    f=fotografia(1,0); f.update(scn=ID['PUE3'],coche=None); g=en(pc=q[0],**f); g.po('mreg',m.SIGILO); r=[]
    a=g.L['fotoa']-g.L['estado']
    for v in ('mreg','mgl','mgt'): x={'mreg':m.SIGILO,'mgl':ID['NAVE'],'mgt':m.GUARDIA<<4|2}[v]; g.po(v,x); g.po(g.L[v]+a,x)
    for i in range(3): r.append(g.pk('mgt')&15); g.po('busted',1); g.c('run 200'); g.fl(3); vacia(g)
    assert r==[2,1,1],r; g.close()
@t
def sigilo_avisa():
    "en sigilo, desde que el guardia te ve (se para y suena) hasta que da la alarma hay 0,64 s para quitarse de delante, y mas cada vez que se repite"
    q=[x for x in pasos(1) if x[1]==m.O_USAR][0]; r=[]
    for rep in (0,2,4):
        g=en(1,pc=q[0],scn=ID['NAVE'],regla=m.SIGILO,gl=ID['NAVE'],gt=m.GUARDIA<<4|1,gv=1); n=0
        for _ in range(300):
            g.fl(1)
            if g.pk('gon'): break
        g.fl(40); g.po2('nx',max(20,g.w('gx')-50) if g.pk('gdir') else min(260,g.w('gx')+50)); g.po('mrep',rep)
        for _ in range(12):
            g.fl(1)
            if g.pk('gve'): break
        while g.pk('gmode')==0 and g.pk('gve') and n<60: g.fl(1); n+=1
        r.append(n); g.close()
    assert 15<=r[0]<=18 and r[1]-r[0]==8 and r[2]-r[1]==8,r
@t
def patrullas_se_aflojan():
    "si te destrozan el coche tumbando patrullas, al repetir hay que tumbar una menos, y siempre queda una"
    pc=pasos_de(m.O_DERRIBAR,14); g=en(pc=pc,scn=0,coche=0,seg=2); g.fl(2); r=[]
    for i in range(4): r.append(g.pk('mn')); g.po('busted',1); g.c('run 200'); g.fl(3); vacia(g)
    assert r==[3,2,1,1],r; g.close()
@t
def avisos_que_no_tapan():
    "recoger balas para el arma que ya se lleva no tapa el objetivo; un arma nueva, el botiquin y el dinero si se anuncian"
    F=fichas()[1]
    for arm,bal,tipo,hp,sale in ((2,3,2,6,0),(1,20,1,6,0),(0,0,2,6,1),(0,0,1,6,1),(2,3,1,6,1),(2,3,3,2,1),(2,3,4,6,1)):
        g=a_pie(1); g.po('hp',hp); g.po('arm',arm); g.po('bal',bal); g.po('cest',0); g.fl(2); g.po('mtmr',0); g.po('ctip',tipo); g.po('cest',0x80); g.po2('nx',2*F[40]); g.po('ny',F[41]); g.po('ngr',1); g.fl(3)
        assert g.pk('cest')&0x80==0,(arm,tipo,'no la coge'); assert (g.pk('mtmr')>0)==bool(sale),(arm,bal,tipo,g.pk('mtmr'),visible(g)); g.close()
@t
def en_la_pelea_no_se_habla():
    "donde espera la cuadrilla no se ofrece hablar; cuando se acaba, si"
    n=ID['SALON']; g=a_pie(n); limpia(g); g.po2('nx',2*fichas()[n][46]); g.po('ny',148); g.po('ngr',1); limpia(g); assert P('HABLAR') in visible(g),visible(g)
    g.po('mgl',n); limpia(g); assert P('HABLAR') not in visible(g),visible(g); g.close()
@t
def en_el_asedio_no_hay_coche():
    "mientras hay que aguantar sin salir, el coche de esa pantalla no se ofrece ni se coge con el boton 1; al acabar, si"
    pc=pasos_de(m.O_AGUANTAR,6); F=fichas()[ID['CEN2']]; assert F[10]
    g=en(pc=pc,**{**fotografia(6,0),'scn':ID['CEN2'],'coche':None}); g.fl(4); g.po2('nx',2*F[10]); g.po('ny',148); g.po('ngr',1); limpia(g); assert P('COCHE') not in visible(g) and P('AGUANTA') in visible(g),visible(g)
    g.c('btn 1 1','run 10','btn 1 0','run 60'); assert g.pk('fmode')==0 and g.pk('mop')==m.O_AGUANTAR; g.close()
    g=a_pie(ID['CEN2']); g.po2('nx',2*F[10]); limpia(g); assert P('ROBAR EL COCHE') in visible(g),visible(g); g.close()
@t
def el_asedio_empieza_enseguida():
    "al llegar en coche sin nadie detras y elegir, la cuadrilla no se hace esperar (se quedaba 40 s sin venir): banco, mansion y azotea"
    for k,op,s in ((6,m.O_AGUANTAR,'CEN2'),(14,m.O_ELIMINAR,'FAR4')):
        n=ID[s]; pc=next(pc for pc,o,a,pt in pasos(k) if o==m.O_IR and a[0]==n); f={**fotografia(k,0),'scn':n,'coche':0,'seg':2*m.PARADA.index(n),'sig':0}
        j=en(pc=pc,k=k,clase=J,**f); j.mira(); j.t0=j.regs()[0]; j.elige=lambda h:0; j.juega(lambda q: q.mop==op and not q.fmode,200); assert j.scn==n; j.suelta(); a=j.reloj()
        while not j.enemigos(): j.f1(); assert j.reloj()-a<4,(s,'no viene nadie en 4 s',j.pk('grsp'))
        j.close()
# --- texto, mandos y ritmo ---
@t
def arma_en_la_decision():
    "si el ultimo tiro deja sin cartuchos y acto seguido hay que decidir, el marcador ya no dice ESCOPETA mientras se piensa"
    from pruebas import texto
    pc=next(q[0] for k in range(guion().nm) for q in pasos(k) if q[1]==m.O_ELIGE); g=en(pc=pc,arma=2,bal=1,pis=30); g.fl(6)
    q=lambda: texto(g,22,1,38); assert g.pk('mop')==m.O_ELIGE and P('ESCOPETA') in q(),q()
    g.po('arm',0); g.po('bal',0); g.po('hudn',1); g.po('mlib',0x80); g.fl(6); assert P('ESCOPETA') not in q() and P('PISTOLA') in q(),q(); g.close()
@t
def texto_entero():
    "la linea que se ve es siempre un texto entero, nunca mitad de uno y mitad de otro: se compara cada fotograma con lo que hay para pintar"
    radio={'%-38s'%x for x in re.findall(r"'(VICE RADIO: [^']*)'",open('tools/assets.py').read())}; assert len(radio)==4      # el rotulo de la emisora, mientras suena
    for two in (0,1):
        L=font.ORDER; buenos={' '*38}|radio; vistas=set(); class_=[0]
        class K(J):
            def fl(s,k):
                for _ in range(k):
                    f=s.regs()[1]; G.fl(s,1)
                    if s.regs()[1]==f: continue        # cargando
                    buenos.add(''.join(L[x] if x<len(L) else '~' for x in s.pk('mbuf',38))); vistas.add(visible(s)); class_[0]+=1
        j=K(two=bool(two)); j.empieza(); j.juega(lambda s: s.mhec>=2,900); assert len(vistas)>40 and class_[0]>1500,(len(vistas),class_); assert not vistas-buenos,vistas-buenos; j.close()
@t
def dialogos():
    "el boton pasa los dialogos sin disparar ni abrir puertas, y quieto pasan solos; la decision pide mover la palanca y volver al centro"
    g=en(1,scn=3); b=g.pk('pis'); v=[]
    for _ in range(14):
        v.append(visible(g)); g.btn(0,2); g.fl(8)
        if g.pk('mop')>=m.O_IR: break
    assert g.pk('pis')==b and g.pk('scn')==3 and len(set(v))>=3,(b,g.pk('pis'),set(v)); g.close()
    g=en(1); g.fl(700); assert g.pk('mop')==m.O_IR,('no pasan solos',g.pk('mop')); g.close()
    k,pc,a=next((k,p,a) for k in range(9) for p0,p in zip(pasos(k),pasos(k)[1:]) for p,op,a,_ in (p,) if op==m.O_ELIGE and a[0]==0 and p0[1]==m.O_HABLA); ant=[p for p,op,_,pt in pasos(k) if p<pc][-1]; assert m.lee(guion(),ant)[0]==m.O_HABLA
    for lado in (0,1):
        g=en(pc=ant,scn=0,marcas=0); g.joy(255 if lado else 0); g.fl(10); g.btn(1,2); g.fl(40); assert g.pk('mop')==m.O_ELIGE,'decide sin pasar por el centro'; g.joy(); g.fl(3); g.joy(255 if lado else 0); g.fl(5); assert g.pk('mop')==m.O_ELIGE,'decide de un toque'; g.joy(); g.fl(3); assert g.pk('mop')==m.O_ELIGE
        g.joy(255 if lado else 0); g.fl(20); g.joy(); g.fl(2); p2=g.w('mpc'); assert (p2>=pc+2+a[1])==bool(lado),(lado,hex(p2),hex(pc)); g.close()
@t
def objetivo_a_la_vista():
    "parado delante de una puerta o de un coche, la oferta sale en seguida y luego se turna con el objetivo: nunca pasan mas de 3 s sin verlo"
    F=fichas(); g=en(pc=libre(0),scn=0); vacia(g); [g.po(g.L['cest']+i,127) for i in range(3)]; g.fl(4)
    while g.pk('mtmr') or g.pk('mavt'): g.fl(2)
    for x in (2*F[0][10],2*F[0][4]):
        if not x: continue
        [g.po(g.L['cest']+i,127) for i in range(3)]; g.fl(2)      # sin cajas por medio: vuelven solas
        g.po2('nx',140 if abs(x-140)>40 else 60); g.fl(6); obj=visible(g); assert P('BOT') not in obj and obj.strip(),obj
        g.po2('nx',x); g.fl(10); assert P('BOTÓN 1: ') in visible(g),visible(g); v=[]
        for _ in range(260): g.fl(1); v.append(visible(g))
        assert set(v)=={v[0],obj},(set(v),obj); q=''.join('o' if u==obj else '.' for u in v); assert max(len(r) for r in q.split('o'))<=75 and q.count('.o')>=2 and v[0]!=obj,q
    g.close()
@t
def sigilo_en_la_puerta():
    "en las misiones de sigilo se puede esperar donde se entra, con uno y con dos jugadores: la ronda no llega hasta alli; y si se le pone delante, lo ve"
    n=0
    for k in range(guion().nm):
        reg=0; gl=None
        for p,op,a,pt in pasos(k):
            if op==m.O_REGLA: reg=a[0]
            if op==m.O_GUARDIAS: gl=a
            if not(reg&1 and op==m.O_USAR and gl and gl[0]<33): continue
            for two in (0,1):
                g=en(k,pc=p,two=bool(two),scn=gl[0],regla=1,gl=gl[0],gt=gl[1],gv=1); v=[]
                for _ in range(60): g.fl(15); v.append(g.w('gx')); assert not g.pk('mrep') and g.pk('gmode')==0,(k,hex(p),two,v)
                assert max(v)-min(v)>90,('no hace la ronda',k,v); g.po2('nx',max(20,g.w('gx')-40) if g.pk('gdir') else min(260,g.w('gx')+40)); g.fl(30); assert g.pk('mrep')==1,('no lo ve',k,hex(p)); g.close(); n+=1
    assert n>=4,n
@t
def ronda_sin_saltos():
    "los enemigos, en el suelo y en cada plataforma de las 33 pantallas, dan la vuelta en los bordes sin dar saltos ni salirse"
    g=a_pie(0); F=fichas(); q=0; B=g.L['gblk']
    for n in range(33):
        for i in [None,*range(6)]:
            f=F[n]; pl=(0,140) if i is None else (f[17+3*i],f[18+3*i]); y=148 if i is None else f[16+3*i]
            if not y or pl[1]-pl[0]<16: continue
            lleva(g,n); vacia(g); g.po2('nx',20 if pl[0]>70 else 262); g.po('sig',0); x=pl[0]+pl[1]
            if i is None and any(f[13+2*h] and f[12+2*h]<=x//2<f[13+2*h] for h in range(2)): continue
            for a,v in dict(gx=x&255,gy=y,gdir=1,gmode=0,gst=0,ghp=5,gcad=0,gcl=0,gli=pl[0],gld=pl[1],gtr=0,gon=1).items(): g.po(a,v)
            g.po(g.L['gx']+1,x>>8); u=x
            for _ in range(60):
                g.fl(1); w=g.w('gx'); w-=65536*(w>32767)
                if not g.pk('gon') or g.pk('scn')!=n: break
                assert abs(w-u)<=6 and -8<=w<=284,(n,i,u,w); u=w
            q+=1
    assert q>70,q; g.close()
@t
def sin_joystick():
    "sin palanca conectada nada se mueve solo y el primer dialogo, la decision y el objetivo van con el teclado"
    g=G(); g.joy(255,255); g.c('run 400','key 20','run 80'); g.fl(20); assert g.pk('njoy')==1; x=g.w('nx')
    for _ in range(12):
        if g.pk('mop')>=m.O_IR: break
        g.fl(6); g.c('hold 20'); g.fl(2); g.c('hold 0'); g.fl(2)
    assert g.pk('mop')==m.O_ROBAR and g.w('nx')==x,(g.pk('mop'),x,g.w('nx')); g.c(f'hold {RIGHT:x}'); g.fl(6); g.c('hold 0'); assert g.w('nx')>x; g.close()
def ritmo(two,tope):
    from personas import Normal
    H={}; X=[]
    class K(Normal):
        def __init__(s,*a,**k): s.cta={}; X.append(s.cta); super().__init__(*a,**k)
        def f1(s,n=1):
            if n==1 and getattr(s,'mop',0)>=m.O_IR and not s.fmode:
                a=s.regs(); super().f1(1); b=s.regs()
                if b[1]==a[1]+1 and not s.fmode: q=round((b[0]-a[0])/20280); s.cta[q]=s.cta.get(q,0)+1
                return s
            return super().f1(n)
    def una(sem): j=K(two=two,semilla=sem); j.empieza(); j.juega(lambda s: s.mhec>=7,3000); j.close()
    from concurrent.futures import ThreadPoolExecutor      # las cuatro a la vez: cada una lleva su emulador
    with ThreadPoolExecutor(4) as ex: list(ex.map(una,range(1,5)))
    for c in X:
        for k,v in c.items(): H[k]=H.get(k,0)+v
    n=sum(v for k,v in H.items() if k<=6); mal=n-H[2]      # de 7 en adelante son cambios de pantalla
    assert n>6000 and mal<=n*tope,(round(100*mal/n,2),H)
@t
def ritmo_jugando():
    "25 fotogramas por segundo a pie en siete misiones jugadas con los mandos, en cuatro partidas distintas: como mucho se retrasa el 1,5 %"
    ritmo(False,.015)
@t
def ritmo_jugando_dos():
    "lo mismo con dos jugadores: como mucho, el 5 %"
    ritmo(True,.05)
@t
def ritmo_peor_caso():
    "disparando sin parar contra dos enemigos en las 33 pantallas, con uno y con dos jugadores, ningun fotograma pasa de tres campos"
    mal=[]
    for n in range(33):
        g=a_pie(n,two=bool(n&1),arm=1,bal=90); g.po('sig',4); b=g.L['g2blk']-g.L['gblk']
        for d,x in ((0,200),(b,90)):
            for q,v in dict(gy=148,gdir=1,gmode=1,gst=0,ghp=5,gcad=0,gcl=0,gli=0,gld=140,gtr=0,gon=1).items(): g.po(g.L[q]+d,v)
            g.po(g.L['gx']+d,x); g.po(g.L['gx']+1+d,0)
        g.po('hp',6); g.po2('nx',60); g.joy(255); g.c('btn 0 1'); a=g.regs()[0]
        for k in range(26):
            g.fl(1); b=g.regs()[0]; q=round((b-a)/20280); a=b
            if g.pk('scn')!=n: break
            if q>3: mal.append((m.IDS[n],k,q))
        g.close()
    assert not mal,mal
@t
def historia_disquete():
    "las dos primeras misiones, desde la portada y con los mandos, arrancando del Disk II"
    j=J('floppy'); j.c('run 700'); j.empieza(); j.juega(lambda s: s.mhec>=2,600); j.close()
def corre(f):
    try: f(); return f,None
    except Exception as e: return f,f'{type(e).__name__} {str(e)[:400]}'
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    import time; q=[i for i,f in enumerate(T) if len(sys.argv)<2 or any(a in f.__name__ for a in sys.argv[1:])]; bad=0
    if not q: sys.exit('ninguna prueba se llama asi')
def uno(i): a=__import__('time').time(); r=corre(T[i])[1]; return i,r,__import__('time').time()-a,dict(TIEMPO)
if __name__=='__main__':
    dur={}
    with ProcessPoolExecutor(int(os.environ.get('J',2))) as ex:
        for i,e,s,d in ex.map(uno,q): f=T[i]; dur|=d; bad+=e is not None; print('  ok   ' if e is None else '  FALLO',f.__name__,'-',f.__doc__,f'({s:.0f} s)',*(['\n        '+e] if e else [])); sys.stdout.flush()
    if dur: print('segundos de juego por mision (del jugador automatico), con cada decision:',' '.join(f'{k+1}:{v:.0f}' if d==0 else f'/{v:.0f}' for (k,d),v in sorted(dur.items())))
    print('TODO CORRECTO' if not bad else f'{bad} FALLOS'); sys.exit(bad>0)
