# Junta el juego: comprime los trozos (tools/trozos.py), rellena la tabla del nucleo y crea el disquete y los bloques de la cinta.
# Salidas: build/golpe.po           disquete: arranque, nucleo y tarjeta de lenguaje sin comprimir, y los bloques del almacen
#          build/almacen.bin        los bloques del almacen (4 KB cada uno)
#          build/bloques.bin, .txt  cinta: los mismos, con la lamina de la portada en medio (KLAM) y detras el nucleo y la tarjeta, comprimidos; longitud util
#          build/memoria.bin        lo que tiene que haber en memoria al saltar a $6000 (principal y auxiliar)
#          build/lamina.bin         la pagina 2 al empezar: la lamina de la portada
#          build/nucleo.bin         nucleo con su tabla, hasta la pagina en que empiezan los turnos
import subprocess,sys,os,re,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
LEJOS=32640; BL=4096; KLAM=5      # bloques del almacen que suenan antes que la lamina: mientras, se ve el logotipo
def apreta(d,ant=b'',vale=b''):     # un flujo; None si no se puede. "ant" es lo que hay en la memoria delante del destino y "vale", 1 donde se puede copiar de ahi. Guarda lo ya hecho en build/lz
    ant,vale=ant[-LEJOS:],vale[-LEJOS:]
    os.makedirs('build/lz',exist_ok=True); v=os.path.getmtime('build/tools/apreta'); f=f'build/lz/{hashlib.sha1(d+b"/"+bytes(a if v else 0 for a,v in zip(ant,vale))+vale).hexdigest()[:20]}'
    if not os.path.exists(f) or os.path.getmtime(f)<v:
        t=f'{f}.{os.getpid()}'; q=[t,t+'a',t+'v']
        for x,y in zip(q,(d,ant,vale)): open(x,'wb').write(y)
        r=subprocess.run(['build/tools/apreta',t,t+'z',*(q[1:] if any(vale) else ())],capture_output=True,text=True)
        for x in q: os.remove(x)
        if r.returncode==2: return None
        assert r.returncode==0,r.stderr
        os.rename(t+'z',f)
    os.utime(f); return open(f,'rb').read()
def comprime(d,banco=0,dst=0,ant=b'',vale=b''):   # registros {banco, destino, flujo} y $FF; se parte en dos si hay demasiados octetos sin nada repetido
    def reg(d,a,ant,vale):
        z=apreta(d,ant,vale); k=len(d)//2
        return bytes([banco,a&255,a>>8])+z if z is not None else reg(d[:k],a,ant,vale)+reg(d[k:],a+k,ant+d[:k],vale+b'\1'*k)
    return reg(bytes(d),dst,bytes(ant),bytes(vale))+b'\xff'
def descomprime(z,ant=b''):      # comprobacion independiente del compresor: devuelve [(banco, direccion, datos)] y lo que ha leido
    p=0; R=[]
    while z[p]!=255:
        bk=z[p]; a=z[p+1]|z[p+2]<<8; p+=3; o=bytearray(ant)+b''.join(x[2] for x in R); ini=len(o); B=[0,0]; dist=1; tras=False
        def bit():
            nonlocal p
            if not B[1]: B[0]=z[p]; B[1]=8; p+=1
            B[1]-=1; return B[0]>>B[1]&1
        def gam(c=None):
            v=1
            while not (bit() if c is None else c): v=2*v+bit(); c=None
            return v
        bit(); n=gam(); o+=z[p:p+n]; p+=n; tras=True
        while 1:
            if bit():
                g=gam()
                if g==256: break
                b=z[p]; p+=1; dist=(g-1)*128+128-(b>>1); n=gam(b&1)+1
            else:
                n=gam()
                if not tras: o+=z[p:p+n]; p+=n; tras=True; continue
            assert dist<=len(o)
            for _ in range(n): o.append(o[-dist])
            tras=False
        R.append((bk,a,bytes(o[ini:])))
    return R,p+1
def main():
    from trozos import TROZOS
    from almacen import ranuras,sitio,quita,mini
    from driver import mutables
    R=lambda n: open(f'build/{n}.bin','rb').read()
    sh=lambda c: subprocess.check_call(c,shell=True)
    RAN=ranuras()
    L={n:int(a,16) for a,n in re.findall(r'al ([0-9A-F]{6}) \.(\w+)',open('build/main.lbl').read())}
    nuc=bytearray(R('main')); fin=len(nuc); base=(0x6000+fin+255)&~255; nuc=nuc.ljust(base-0x6000,b'\0')   # los turnos empiezan en pagina justa
    # tarjeta de lenguaje: lo que reside, los espejos (los crea el juego), MUNDO1 y MUNDO2 de paso en el sitio de las tablas ($F900-$FEFF; la portada
    # los lleva a $0200-$07FF), y la ultima pagina con sus vectores. En las dos primeras de los espejos viaja el cargador de disco, que la portada guarda
    # en la pila y la pagina cero auxiliares: se pone al final, porque depende del numero de bloques
    esp=len(R('lc')); lc=R('lc').ljust(0x2900,b'\0')+(R('t_mun1').ljust(0x200,b'\0')+R('t_mun2')).ljust(0x600,b'\0')+R('lcalta').ljust(0xFA,b'\0')+R('vect')
    fir=hashlib.sha1(nuc+lc+b''.join(R(x[3]) for x in TROZOS)).digest()[:8]; lc=lc[:0x2AF8]+fir+lc[0x2B00:]      # firma de esta version, en $03F8 y al final de la lamina (relee.s)
    nnuc=-(-len(nuc)//BL); assert nnuc<=2 and len(lc)==0x3000 and L['__ESPEJOS__']>=0xE000 and 0xD000+esp<=L['__ESPEJOS__']
    import numpy as np
    E=np.load('build/espejos.npz'); lcp=bytearray(lc)      # como esta en la memoria con el turno de a pie, que es lo que graba la tecla G
    for n in E.files:
        a=L.get(n)
        if a and a>=L['__ESPEJOS__']: lcp[a-0xD000:a-0xD000+len(E[n])]=bytes(E[n].tolist())
    def turno(n):    # el relleno hasta la pagina justa no se guarda
        d=R(n); assert not any(d[:base-0x6000-fin]); return d[base-0x6000-fin:]
    # de donde pueden copiar los trozos que van detras de algo que esta igual en todas las partidas (tools/sombra.py lo vigila): el nucleo, menos los
    # numeros que se rellenan aqui abajo; y, segun el orden en que se traen, el turno que se acaba de traer y lo fijo de la tarjeta de lenguaje
    def delante(n,a):
        m=bytearray(0x10000); v=bytearray(0x10000)
        def pon(x,d,no=()):
            m[x:x+len(d)]=d; v[x:x+len(d)]=b'\1'*len(d)
            for y in no: v[y]=0
        if n in ('PIE','COCHE','COMBATE','COCHELC'): pon(0x6000,nuc,[*range(L['tzl'],L['tzh']+len(TROZOS)),*(L[q] for q in ('nucn','nalm','nucp'))])
        if n=='COMBATE': pon(base,turno('pie'),mutables(L))
        if n=='COCHELC': pon(base,turno('coche')); pon(0xE000,lc[0x1000:esp])
        return m[0x6000:a],v[0x6000:a]
    nalm=8; sube=False; NMEN,DMEN,MMAX=mini()
    while 1:         # el cargador de disco viaja dentro del almacen y necesita saber cuantos bloques hay
        open('build/nblk.inc','w').write(f'NNUC={nnuc}\nNALM={nalm}\nNRES=2\n'); sh('ca65 -I src -I build -o build/boot.o src/boot.s && ld65 -C src/boot.cfg -o build/boot.bin build/boot.o')
        Z=[]; log=[]
        for n,bk,a,f in TROZOS:
            d=turno(f) if a is None else R(f); a=a or base; a=L['__ESPEJOS__'] if a==1 else a; av=delante(n,a) if a>0x6000 and not bk else (b'',b''); z=comprime(d,bk,a,*av); Z.append(z); log.append((n,bk,a,len(d),len(z)))
            assert b''.join(x[2] for x in descomprime(z,bytes(x if y else 0xDB for x,y in zip(*av)))[0])==d,n
            assert bk or not (a<0xE000 and a+len(d)>0xD000),'la ultima ranura del almacen se lee con el banco 1 de $D000 puesto'
        # a la ranura menuda, los trozos pequenos que mejor la llenen; los demas, seguidos en los bloques
        S={0:()}
        for i,z in enumerate(Z):
            if len(z)<=MMAX and TROZOS[i][0][:3]=='MIS':
                for s,q in list(S.items()):
                    if s+len(z)<=MMAX: S.setdefault(s+len(z),q+(i,))
        cu=S[max(S)]; men=b''; alm=b''; dic=[]
        for i,z in enumerate(Z):
            if i in cu: dic.append(NMEN*BL+256+len(men)); men+=z
            else: dic.append(len(alm)); alm+=z
        k=-(-len(alm)//BL)
        if k<nalm and sube: alm=alm.ljust((nalm-1)*BL+1,b'\xff'); k=nalm    # justo en la frontera: el cargador comprime distinto con cada numero y no acabaria nunca
        if k==nalm: break
        sube=k>nalm; nalm=k; assert nalm<=len(RAN),f'el almacen no cabe: {len(alm)} de {len(RAN)*BL} bytes (docs/MEMORIA.md)'      # (con uno de mas, ni el cargador se deja ensamblar)
    assert dic[1]<=BL,'el logotipo tiene que caber en el primer bloque'
    boot=R('boot'); assert len(boot)==768 and not any(a and b for a,b in zip(boot[256:512],boot[512:])); boot=boot[:256]+bytes(a|b for a,b in zip(boot[256:512],boot[512:])); assert boot[-2:]==b'\0\0'     # PPLC
    e=L['__ESPEJOS__']-0xD000; assert e&255==0; boot+=men.ljust(512,b'\0'); lcp[e:e+1024]=boot; lc=lc[:e]+boot+lc[e+1024:]; open('build/lcprep.bin','wb').write(lcp)
    for i,p in enumerate(dic): nuc[L['tzl']-0x6000+i]=p&255; nuc[L['tzh']-0x6000+i]=p>>8
    for q,v in (('nucn',nnuc),('nalm',nalm),('nucp',base>>8)): nuc[L[q]-0x6000]=v
    nuc=bytes(nuc); open('build/nucleo.bin','wb').write(nuc)
    # cinta: ademas del almacen, los bloques que esperan en $8000-$BFFF. Primero la lamina de la portada, que se descomprime en cuanto llega, y detras el nucleo y la tarjeta
    lam=quita(R('t_dibujo'))[:-8]+fir; open('build/lamina.bin','wb').write(lam)     # las filas del menu en negro, y la firma (relee.s)
    z0=comprime(lam,0,0x4000); z1=comprime(nuc,0,0x6000); z2=comprime(lc,0,0xD000); res=z0+z1[:-1]+z2; assert [x[2] for x in descomprime(res[len(z0):])[0]]==[nuc,lc]
    nres=-(-len(res)//BL); assert nres<=4,f'la portada, el nucleo y la tarjeta comprimidos no caben en $8000-$BFFF mientras se carga la cinta: {len(res)} de {4*BL}'
    nlam=-(-len(z0)//BL); klam=min(nalm,KLAM)
    open('build/nblk.inc','w').write(f'NNUC={nnuc}\nNALM={nalm}\nNRES={nres}\nNLAM={nlam}\nKLAM={klam}\nZNUC={0x8000+len(z0)}\n')
    A,S=([x[i:i+BL] for i in range(0,len(x),BL)] for x in (alm,res)); B=A[:klam]+S[:nlam]+A[klam:]+S[nlam:]       # en el orden en que suenan
    open('build/almacen.bin','wb').write(alm.ljust(nalm*BL,b'\0'))
    open('build/bloques.bin','wb').write(b''.join(x.ljust(BL,b'\0') for x in B)); open('build/bloques.txt','w').write(' '.join(str(len(x)) for x in B))
    po=bytearray(143360); po[:512]=boot[:512]; po[2048:2304]=boot[256:512]       # disquete. Sector fisico 1 = bloque 4
    q=nuc.ljust(nnuc*BL,b'\0')+lcp+alm.ljust(nalm*BL,b'\0')+lam; po[BL:BL+len(q)]=q; open('build/golpe.po','wb').write(po)
    m=bytearray(0x22000); m[0x6000:0x6000+len(nuc)]=nuc; m[0xD000:0x10000]=lc; m[0x4000:0x6000]=lam      # memoria al saltar a $6000 desde la cinta
    for i in range(nalm): m[sitio(RAN[i]):sitio(RAN[i])+BL]=alm[i*BL:i*BL+BL].ljust(BL,b'\0')
    open('build/memoria.bin','wb').write(m)
    for n,bk,a,x,z in log: print(f'  {n:9s} {"aux" if bk else "   "} ${a:04X}-${a+x-1:04X} {x:6d} -> {z:5d}  {100*z/x:3.0f}%')
    print(f'  almacen: {len(alm)} de {len(RAN)*BL} bytes, {nalm} bloques de {len(RAN)}; libres {len(RAN)*BL-len(alm)}; en la ranura menuda, {len(men)} de {MMAX} ('+', '.join(TROZOS[i][0] for i in cu)+')')
    print(f'  nucleo ${base-1:04X}: {len(nuc)} -> {len(z1)-1}, tarjeta: {len(lc)} -> {len(z2)}, lamina: {len(z0)}: {nres} bloques mas en la cinta ({len(res)} de {4*BL}), {len(B)} en total; disquete: {1+nnuc+3+nalm+2} pistas')
    for n,cap in (('title',0x2000),('main',None),('pie',0xB800-0x6000-fin),('coche',0xB800-0x6000-fin),('cochelc',0xF900-L['__ESPEJOS__']),('auxpie',0x2700),('auxcoche',0x2200),('lc',L['__ESPEJOS__']-0xD000),('lcalta',0xFA)): print(f'  {n:8s} {len(R(n)):6d}'+(f' de {cap:6d}  libres {cap-len(R(n))}' if cap else '  (nucleo; lo que crezca se lo quita a los dos turnos)'))
if __name__=='__main__': main()
