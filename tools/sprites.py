import numpy as np
import figuras
FR=figuras.figuras()        # 0-7 carrera de Lucia, 8-9 Lucia quieta y salto, 10-11 Jason, 12-15 carrera de Jason, 16-19 guardia, 20 chispa, 21 sin uso;
NLC=22                      # hasta aqui, en la tarjeta de lenguaje; las siguientes (22 apunta, 23 alcanzado, 24 caido, 25-28 disparos) son el trozo COMBATE, que va a $B800 cada vez que se baja a pie
# ---------------------------------------------------------------------------------------------
# Formato para el dibujo a pie (src/render.s)
#
# Imagen = fotograma*2 + sentido (1 = espejo). Una fila es un tramo de celdas de 7 puntos; una celda es UN byte:
# el indice de su pareja (mascara, borde) en un diccionario comun de 256. Al dibujar,
#     pantalla = (pantalla | mascara) ^ borde        (borde = mascara y no dibujo)
# de modo que bastan tablas desplazadas de esas dos cosas. En el diccionario la pareja 2k+1 es el espejo de la 2k.
# Por fila hay ademas dos bytes: la columna y la clase (celdas, primer punto, ultimo punto), que con el
# desplazamiento elige la variante de codigo que toca solo los bytes de pantalla necesarios.
# Solo se guardan las imagenes sin espejo, con la columna ya convertida en desfase (preparada); las otras las crea espejos (src/render.s)
# cada vez que se vuelve a ir a pie: su sitio, el final de la tarjeta de lenguaje, es codigo del coche mientras se conduce.
KY=6            # margen para que el desfase pantalla-datos sea siempre negativo (render.s lo recibe)
NCL=40          # clases de fila que se conservan (fundir las raras cuesta menos de un 1 %)
MAXN=5
IMORG=0x4EE     # donde empiezan las imagenes dentro de la tarjeta de lenguaje ($D000+IMORG); render.s lo comprueba
CBYTES=689; PF=150   # y las del combate, sin espejos
BYTES=8702      # lo que pueden ocupar las imagenes de la tarjeta con sus espejos y el relleno: SPRLC no crece
def mask(a):    # lo que tapa el fondo: lo negro del dibujo (2) y un contorno de un punto alrededor de lo blanco (1)
    return ((a==2)|figuras.vecinos(a==1)).astype(int)
def cells(a,al,m=None,e=None):  # al: puntos vacios antes del borde izquierdo (0..6) -> filas (columna, celdas, primer punto, ultimo punto)
    m=mask(a) if m is None else m; xs=np.where(m.any(0))[0]; ys=np.where(m.any(1))[0]; x0=xs[0]-al; out=[]     # e: hasta donde llega cada fila, si es mas que m
    for y in range(ys[0],ys[-1]+1):
        r=np.where((m if e is None else e)[y])[0]; assert len(r),'fila vacia'
        c0,c1=(r[0]-x0)//7,(r[-1]-x0)//7; S=[]
        for c in range(c0,c1+1):
            M=D=0
            for k in range(7):
                x=x0+c*7+k
                if 0<=x<a.shape[1]: M|=int(m[y,x])<<k; D|=int(a[y,x]==1)<<k
            S.append((M,M&~D))
        out.append((int(c0),S,int((r[0]-x0)%7),int((r[-1]-x0)%7)))
    return out
def hueco(m,al):  # por desplazamiento: filas vacias por arriba en cada una de 8 columnas de pantalla
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]; m=m[ys[0]:ys[-1]+1]; out=[]
    for s in range(7):
        t=[0]*8
        for c in range(8):
            q=[x for x in range(xs[0],xs[-1]+1) if (x-xs[0]+al+s)//7==c]
            if q and m[:,q].any(): t[c]=int(np.where(m[:,q].any(1))[0][0])
        out+=t
    return out
def rowcost(n,j,k,s):   # ciclos de una fila en src/render.s
    if s==0: return 38+25*n-5+8
    F,L=j+s<7,k+s>=7
    return 38+8+(19 if L else 0)+((20+33*(n-1)) if F else (9+(33*(n-1) if n>1 else -5)))
def fundir(FR,rows,ch,esp,tope=256):   # cambia celdas por otras casi iguales hasta que las parejas distintas caben en el diccionario
    import collections
    b=lambda v: bin(v).count('1'); dif=lambda p,q: b(p[0]^q[0])+2*b((p[0]&~p[1])^(q[0]&~q[1]))      # p, q = (mascara, borde)
    uso=collections.Counter()            # (celda, primer punto permitido, ultimo punto permitido) -> veces
    for q in rows:
        for c0,S,j,k in q:
            for i,s in enumerate(S): uso[s,j if i==0 else 0,k if i==len(S)-1 else 6]+=1
    cab=lambda q,j,k: all(not q[0]>>x&1 for x in range(7) if x<j or x>k)
    viva={min(s,esp(s)) for s,_,_ in uso}; cambio={}
    def mejor(s,j,k,sin):
        return min(((dif(s,q),q) for p in viva if p!=sin for q in (p,esp(p)) if cab(q,j,k)),default=(99,None))
    def cuesta(p):
        c=0; L=[]
        for (s,j,k),v in uso.items():
            t=cambio.get((s,j,k),s)
            if min(t,esp(t))==p: e,q=mejor(s,j,k,p); c+=e*v; L.append(((s,j,k),q))
        return c,L
    n0=2*len(viva); tot=0
    while 2*len(viva)>tope:
        c,p,L=min((*(lambda x:(x[0],p,x[1]))(cuesta(p)),) for p in viva); viva.discard(p); cambio.update(L)
    out=[[(c0,[cambio.get((s,j if i==0 else 0,k if i==len(S)-1 else 6),s) for i,s in enumerate(S)],j,k) for c0,S,j,k in q] for q in rows]
    malo=0; FIN=[]                       # dibujos definitivos (dibujo, mascara): lo que comprueba tools/test_render.py
    for a,q,al in zip(FR,out,ch):
        m0=mask(a); x0=np.where(m0.any(0))[0][0]-al; y0=np.where(m0.any(1))[0][0]; A=np.zeros_like(a); M=np.zeros_like(a)
        for y,(c0,S,_,_) in enumerate(q):
            for i,(m,e) in enumerate(S):
                for x in range(7):
                    if m>>x&1: M[y0+y,x0+(c0+i)*7+x]=1; A[y0+y,x0+(c0+i)*7+x]=1-(e>>x&1)
        tot+=int((A!=(a==1)).sum()); malo+=int((M!=m0).sum()); FIN.append((A,M))
    print(f'  diccionario: {n0} -> {2*len(viva)} parejas; {tot} puntos y {malo} de contorno retocados en {len(FR)} dibujos')
    return out,FIN
NCF=10          # filas de arriba (con el contorno) que cambian de una cabeza de enemigo a otra
def como(a,base,al,m0):  # celdas de a cortadas como las del fotograma base (mismas filas, columnas y clases)
    m=mask(a); xs=np.where(m0.any(0))[0]; ys=np.where(m0.any(1))[0]; x0=xs[0]-al; out=[]; assert (np.where(m.any(1))[0]==ys).all(),'la otra cabeza tiene otra altura'
    for y,(c0,S,j,k) in zip(range(ys[0],ys[-1]+1),base):
        q=np.where(m[y])[0]; assert q[0]>=x0+7*c0+j and q[-1]<=x0+7*(c0+len(S)-1)+k,('la otra cabeza se sale de la del policia',y-ys[0]); T=[]
        for c in range(c0,c0+len(S)):
            M=D=0
            for b in range(7):
                x=x0+c*7+b
                if 0<=x<a.shape[1]: M|=int(m[y,x])<<b; D|=int(a[y,x]==1)<<b
            T.append((M,M&~D))
        out.append((c0,T,j,k))
    return out
def build():
    import random,collections
    rv=lambda v: int(f'{v:07b}'[::-1],2); esp=lambda p:(rv(p[0]),rv(p[1])); espc=lambda c:(c[0],6-c[2],6-c[1])
    EX={i:np.maximum.reduce([mask(a) for a in (FR[i],*v)]) for i,v in figuras.OTRAS.items()}       # las filas del policia, con sitio para cualquiera de sus cabezas
    opt=[[cells(a,al,None,EX.get(i)) for al in range(7)] for i,a in enumerate(FR)]
    OT={i:[[como(a,opt[i][al],al,mask(FR[i])) for a in v] for al in range(7)] for i,v in figuras.OTRAS.items()}     # el policia con las otras cabezas
    SF=[[{min(s,esp(s)) for q in (o[al],*(OT[i][al] if i in OT else ())) for r in q for s in r[1]} for al in range(7)] for i,o in enumerate(opt)]
    CF=[[sum(rowcost(*q,s) for r in c for t in [(len(r[1]),r[2],r[3])] for q in (t,espc(t)) for s in range(7))/14
         +70*max(len(r[1]) for r in c)+9e5*(max(len(r[1]) for r in c)>MAXN) for c in o] for o in opt]      # 70: ajustar los operandos de cada celda mas de ancho
    # quien elige alineacion: cada fotograma la suya, menos los del policia, que van juntos para que su cabeza caiga siempre en las mismas celdas
    UN=[[{f:al} for al in range(7)] for f in range(len(FR)) if f not in OT]
    UN.append([{i:(g-(figuras.ANCLA[i]-int(np.where(mask(FR[i]).any(0))[0][0])))%7 for i in OT} for g in range(7)])
    SY=[[set().union(*(SF[i][al] for i,al in o.items())) for o in u] for u in UN]; CO=[[sum(CF[i][al] for i,al in o.items()) for o in u] for u in UN]
    oct=lambda i,al: sum(2+len(r[1]) for r in opt[i][al])
    OC=[[(2*sum(oct(i,al) for i,al in o.items() if i<NLC),sum(oct(i,al) for i,al in o.items() if i>=NLC)) for o in u] for u in UN]
    best=None; rnd=random.Random(7)      # pocas parejas distintas y pocos ciclos
    for lam in (.05,.03,.02,.014,.01,.007,.005,.0025):
        for _ in range(16):
            ch=[rnd.randrange(7) for _ in UN]; cnt=collections.Counter()
            for i,c in enumerate(ch): cnt.update(SY[i][c])
            imp=True
            while imp:
                imp=False
                for i in rnd.sample(range(len(UN)),len(UN)):
                    cnt.subtract(SY[i][ch[i]]); cost=lambda al: 2*sum(cnt[s]<=0 for s in SY[i][al])+lam*CO[i][al]
                    b=min(range(7),key=cost)
                    if cost(b)<cost(ch[i])-1e-9: ch[i]=b; imp=True
                    cnt.update(SY[i][ch[i]])
            n=2*sum(v>0 for v in cnt.values()); t=sum(CO[i][c] for i,c in enumerate(ch))
            t+=PF*max(0,n-256)           # las parejas que sobran se funden luego con otras casi iguales
            t+=300*max(0,sum(OC[i][c][0] for i,c in enumerate(ch))-BYTES)+300*max(0,sum(OC[i][c][1] for i,c in enumerate(ch))-CBYTES)
            if best is None or t<best[0]: best=(t,n,ch)
    al={}; [al.update(UN[i][c]) for i,c in enumerate(best[2])]; ch=[al[i] for i in range(len(FR))]; b=[oct(i,c) for i,c in enumerate(ch)]
    print(f'  imagenes: {2*sum(b[:NLC])} de {BYTES} bytes en la tarjeta, {sum(b[NLC:])} de {CBYTES} en el combate')
    rows=[opt[i][c] for i,c in enumerate(ch)]; VA=[(i,k) for i in sorted(OT) for k in range(len(figuras.OTRAS[i]))]       # detras, el policia con otra cabeza
    rows,FIN=fundir(FR+[figuras.OTRAS[i][k] for i,k in VA],rows+[OT[i][ch[i]][k] for i,k in VA],ch+[ch[i] for i,_ in VA],esp)
    np.savez('build/cabezas.npz',**{f'{n}{i}_{k+1}':x for (i,k),q in zip(VA,FIN[len(FR):]) for n,x in zip('am',q)})
    pares=[q for p in sorted({min(s,esp(s)) for q in rows for r in q for s in r[1]}) for q in (p,esp(p))]; assert len(pares)<=256
    dic={}
    for i,q in enumerate(pares): dic.setdefault(q,i)
    CB=[]                                # celdas de las NCF filas de arriba, de abajo arriba, por cabeza (policia y las otras); dos por fila, para que render.s saque el espejo
    for k in range(1+len(figuras.OTRAS[22])):
        q={i:rows[i if k==0 else len(FR)+VA.index((i,k-1))] for i in OT}; a={tuple(dic[s] for r in v[:NCF][::-1] for s in r[1]) for v in q.values()}; assert len(a)==1,('la cabeza no cae igual en todos los fotogramas',k)
        for i,v in q.items(): assert v[NCF:]==rows[i][NCF:],('las cabezas cambian algo mas abajo',i,k)
        CB.append(list(a.pop())); assert all(len(r[1])==2 for v in q.values() for r in v[:NCF]),'las filas de la cabeza van a dos celdas'
    globals()['CABS']=CB; rows=rows[:len(FR)]; FIN=FIN[:len(FR)]; use=collections.Counter()
    for r in rows:
        for q in r: c=(len(q[1]),q[2],q[3]); use[c]+=1; use[espc(c)]+=1
    cc=lambda t: sum(rowcost(*t,s) for s in range(7))/7
    cub=lambda a,b: a[0]==b[0] and a[1]<=b[1] and a[2]>=b[2]        # la clase a sirve para filas de la b
    cl=set(use)                          # funde clases por parejas simetricas: la union cubre a las dos
    def pesos():
        w=collections.Counter()
        for k,v in use.items(): w[min((c for c in cl if cub(c,k)),key=lambda c:(cc(c),c))]+=v
        return w
    while len(cl)>NCL:
        w=pesos(); ks=sorted(cl); b=None
        for x in range(len(ks)):
            for y in range(x):
                p,q=ks[x],ks[y]
                if p[0]!=q[0]: continue
                m=(p[0],min(p[1],q[1]),max(p[2],q[2])); d=(cc(m)-cc(p))*w[p]+(cc(m)-cc(q))*w[q]
                if b is None or d<b[0]: b=(d,p,q,m)
        _,p,q,m=b; cl-={p,q,espc(p),espc(q)}; cl|={m,espc(m)}
    cls=sorted(cl); num={k:cls.index(min((c for c in cls if cub(c,k)),key=lambda c:(cc(c),c))) for k in use}
    espcls=[cls.index(espc(c)) for c in cls]
    global CELDAS; CELDAS=[c[0] for c in cls]
    out=[]
    for i,(a,m) in enumerate(FIN):
        xs=np.where(mask(FR[i]).any(0))[0]; assert (np.where(m.any(0))[0][[0,-1]]==xs[[0,-1]]).all() and m.any(1).sum()==len(rows[i]); wp=int(xs[-1]-xs[0])+1; r=rows[i]; h=len(r); al=ch[i]; W=(al+wp-1)//7+1
        A=dict(al=al,xo=28+int(xs[0])-21-al,col=[q[0] for q in r],cod=[num[(len(q[1]),q[2],q[3])] for q in r],
               data=[dic[s] for q in r[::-1] for s in q[1]],hue=hueco(np.maximum(m,EX[i]) if i in EX else m,al))     # los datos van de abajo arriba
        # espejo, con las mismas operaciones que ftables y ahuecos; se comprueba contra el dibujo dado la vuelta
        al2=7*W-al-wp; assert 0<=al2<7
        B=dict(al=al2,xo=28+21-int(xs[-1])-al2,cod=[espcls[c] for c in A['cod']],col=[W-q[0]-len(q[1]) for q in r],
               data=[dic[s]^1 for q in r[::-1] for s in q[1][::-1]],hue=[0]*56)
        for t in range(7):
            for c in range(8):
                f=(W-1-c) if t==0 else (7-t)*8+W-c
                B['hue'][t*8+c]=A['hue'][f] if (0<=f<8 if t==0 else (7-t)*8<=f<(7-t)*8+8) else 0
        a2=a[:,::-1]; r2=cells(a2,al2,m[:,::-1]); h2=hueco((np.maximum(m,EX[i]) if i in EX else m)[:,::-1],al2)
        assert B['col']==[q[0] for q in r2] and [pares[s] for s in B['data']]==[s for q in r2[::-1] for s in q[1]]
        for q,c in zip(r2,B['cod']): assert cub(cls[c],(len(q[1]),q[2],q[3]))
        for t in range(7):
            for c in range((al2+t)//7,(al2+wp-1+t)//7+1): assert B['hue'][t*8+c]==h2[t*8+c]
        for z in (A,B):
            z.update(h=h,wt=z['al']+wp-1,cel=W,n=max(len(q[1]) for q in r)); y0=0
            for q in range(h-1,-1,-1): assert z['col'][q]-y0-KY<0; y0+=len(r[q][1])
            assert y0+KY+40<256 and z['n']<=MAXN and z['xo']>=0
            z['cod']=[2*c for c in z['cod']]; out.append(z)
    np.savez('build/imagenes.npz',**{f'{n}{i}':x for i,q in enumerate(FIN) for n,x in zip('am',q)})
    return out,pares,cls,[2*c for c in espcls]
def preparada(m):    # imagen tal como la usa render.s: desfases (columna - datos ya leidos - KY), clases y celdas
    t=KY; o=[0]*m['h']; n=[CELDAS[c//2] for c in m['cod']]
    for y in range(m['h']-1,-1,-1): o[y]=(m['col'][y]-t)&255; t+=n[y]
    assert t-KY==len(m['data']); return o+m['cod']+m['data']
def colocar(IM,relleno,org=IMORG):   # orden y huecos de las imagenes en memoria, desde $D000+org, para que pocas lecturas indexadas crucen de pagina
    import random
    T=[]; Q=range(6,42)    # Y inicial segun la columna de pantalla
    for m in IM:
        h,d=m['h'],len(m['data']); t=[]
        for b in range(256):
            c=max(0,b+h-256)+max(0,(b+h)%256+h-256); s=b+2*h
            c+=sum(sum(1 for i in (0,d//4,d//2,3*d//4,d-1) if (s-q)//256!=(s+i)//256) for q in Q)*d/5/len(Q); t.append(c)
        T.append((2*h+d,t))
    rnd=random.Random(5); n=len(IM)
    def coste(o,g):
        a=org&255; c=0
        for i,x in zip(o,g): a+=x; c+=T[i][1][a&255]; a+=T[i][0]
        return c
    o=list(range(n)); g=[0]*n; c=coste(o,g); best=(c,o[:],g[:]); N=30000
    for k in range(N):
        t=25*(1-k/N)+.01; o2=o[:]; g2=g[:]; z=rnd.random()
        if z<.5: i,j=rnd.randrange(n),rnd.randrange(n); o2[i],o2[j]=o2[j],o2[i]
        elif z<.8: i,j=rnd.randrange(n),rnd.randrange(n); o2.insert(j,o2.pop(i))
        else:
            i=rnd.randrange(n); g2[i]=max(0,g2[i]+rnd.choice((-16,-4,-1,1,4,16)))
            if sum(g2)>relleno: continue
        c2=coste(o2,g2)
        if c2<c or rnd.random()<2.718**((c-c2)/t):
            o,g,c=o2,g2,c2
            if c<best[0]: best=(c,o[:],g[:])
    print(f'  imagenes: {coste(list(range(n)),[0]*n)/n:.0f} -> {best[0]/n:.0f} ciclos por cruces de pagina, relleno {sum(best[2])}')
    return list(zip(best[1],best[2]))
