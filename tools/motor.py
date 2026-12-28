# Tablas del motor de dibujo de la carretera (src/motor.s y src/pista.inc)
HOR=85; N=75; NJ=38          # j = 0..37: pareja de lineas (85+2j, 84+2j); j=0 es la linea 85 sola
ANCHO=21                     # columnas de cada rutina de relleno (cabe en 128 bytes)
def adr(y): return ((y&7)<<10)+(((y>>3)&7)<<7)+(y>>6)*40
def ytab(t):                  # la misma cuenta que src/tablas.s
    k=147; P=147*32; r=[]
    for z in range(256):
        if z:
            P+=k
            while P>4800: k-=2; P-=2*(z+32)
        r.append((k+1)//2)
    r[160]-=1; assert r==t
def delta(o,n,t,i0=0):        # tabla casi lineal: valor inicial, paso y un bit por salto (src/tablas.s); antes de i0 da igual
    d=[b-a for a,b in zip(t,t[1:])]; m=min(d[i0:]); assert set(d[i0:])<={m,m+1},n
    b=[int(i>=i0 and x>m) for i,x in enumerate(d)]+[0]*(81-len(t)); v=t[i0]-m*i0
    o.write(f' .word {n}\n .byte {v&255},{m&255}'+''.join(f',{sum(b[k+i]<<i for i in range(8))}' for k in range(0,80,8))+'\n')
    q=[v]
    for x in b: q.append(q[-1]+m+x)
    assert q[i0:len(t)]==t[i0:]
ANCHOS=(205,170,155,230,164)   # kan de src/distritos.s
def medio(ka): return [4+(i*ka>>8) for i in range(N)]
def emit(by,o,col,bit,zs,BW):
    o.write('dlt:\n'); delta(o,'bw',BW,8); o.write(' .word 0\n')
    # tablas por pareja (X = j + 38*pagina)
    P=[0x20,0x40]; J=range(NJ); L1=[HOR+2*j for j in J]; L2=[HOR+2*j-1 if j else HOR for j in J]
    lo=[adr(y)&255 for y in L1]
    by('rlo',lo+lo); by('rh1',[p|adr(y)>>8 for p in P for y in L1]); by('rh2',[p|adr(y)>>8 for p in P for y in L2]); by('dosj',[2*j for j in J]*2)
    c=k=0                    # colT y bitT las calcula src/tablas.s con esta misma cuenta
    for u in range(256):
        if u<58: assert (col[u],bit[u])==(255,0); continue
        assert (col[u],bit[u])==(c,k)
        if c<40:
            k+=2
            if k>=7: k-=7; c+=1
    # tablas de la copia auxiliar
    t=open('build/pista.inc','w')
    def bt(n,b): t.write(f'{n}: .byte '+','.join('$%02X'%(int(v)&255) for v in b)+'\n')
    bt('xz4',[4*zs[2*j] for j in J]*2); bt('xlo',lo+lo); bt('xh1',[p|adr(y)>>8 for p in P for y in L1]); bt('xh2',[p|adr(y)>>8 for p in P for y in L2])
    # paginas auxiliares de las rutinas de relleno: j impar en la mitad 0, j par en la mitad $80
    libres=[*range(2,8),*range(0x20,0x22),*range(0x2E,0x39)]; pag={}; rut=[]
    def tipo(p,j): return (p|adr(L1[j])>>8, p|adr(L2[j])>>8)
    fpg=[]
    for p in P:
        for j in J:
            k=(tipo(p,j),j&1)
            if k not in pag:
                # comparte pagina con una rutina de la otra mitad
                q=next((g for g in libres if not any(x==(g,j&1) for x in pag.values())),None); assert q,'sin paginas'
                pag[k]=(q,j&1); rut.append((q,0 if j&1 else 0x80,*tipo(p,j)))
            fpg.append(pag[k][0])
    bt('xpg',fpg)
    n=lambda c: ANCHO-max(0,min(ANCHO,c))
    bt('xel',[n(b-1)*6 for b in range(41)]); bt('xer',[n(39-b)*6 for b in range(41)])
    t.write('.align 128\nxib: .res 28\nxdb: .res 28\n .res 8\nxin: .res 56\n')      # bordes con cada textura: los calcula src/distritos.s
    bt('xdm',[1<<b for b in range(7)]); bt('xdw',[(7<<b)&127 for b in range(7)])
    by('ztc',[zs[2*j] for j in range(19,NJ)]*2); by('dmw',[(7<<b)&127 for b in range(7)])
    # hasta que pareja puede haber mas de ANCHO columnas de arcen, con margen (px +-60, curva -4..5)
    g=[]
    for hw,px in [(medio(k),p) for k in ANCHOS for p in range(-min(46,medio(k)[74]-17)-1,min(46,medio(k)[74]-17)+2)]:
        for cv in range(-5,6):
            C=(128-px)*256; S=2*(3*px+(px>>1)); gg=[]
            for j in range(NJ-1,-1,-1):
                C+=S; S+=2*cv; c=(C>>8)&255; a=col[max(0,c-hw[2*j])]; b=col[min(255,c+hw[2*j])]
                if (a!=255 and a>ANCHO) or 39-b>ANCHO: g.append(j); gg.append(j)
                assert a==255 or a<2*ANCHO; assert 39-b<2*ANCHO
            assert sorted(gg)==list(range(len(gg)))   # las largas son siempre las primeras desde el horizonte
    t.write(f'ANCHO={ANCHO}\n'); t.close(); print('parejas con arcen largo: 0 a',max(g))
    print(len(rut),'rutinas de relleno en',len({r[0] for r in rut}),'paginas auxiliares')
def coche(jug,col):
    # el arcen queda debajo del coche (columnas 15..24, 36 filas desde la 122 o la 123; jug = silueta de cada tipo) solo cuando lo
    # dicen las parejas que mira cochv; si dice que si sin serlo, solo se pierde algo de tiempo
    mn={j:99 for j in range(19,NJ)}; mx={j:-1 for j in mn}
    for ex in jug:
        for j in mn:
            for r in (2*j-38,2*j-37):
                for v in (0,1):
                    if 0<=r-v<36 and ex[r-v][0]<=ex[r-v][1]: mn[j]=min(mn[j],15+ex[r-v][0]//7); mx[j]=max(mx[j],15+ex[r-v][1]//7)
    for k in ANCHOS:
        hw=medio(k); L=min(46,hw[74]-17)
        for px in range(-L,L+1):
            for cv in range(-4,5):
                C=(128-px)*256; S=2*(3*px+(px>>1)); g={}
                for j in range(NJ-1,-1,-1):
                    C+=S; S+=2*cv; u=(C>>8)&255; a=col[max(0,u-hw[2*j])]; g[j]=(-1 if a==255 else a,col[min(255,u+hw[2*j])])
                if any(g[j][0]>=mn[j] or g[j][1]<=mx[j] for j in mn): assert any(g[j][0]>=15 for j in (21,24,28)) or any(g[j][1]<=24 for j in (22,24,28)),(k,px,cv)
