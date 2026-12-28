# El compositor a prueba de azar: pantallas, horas y coches en cualquier orden, sobre memoria sucia, con el codigo de verdad en el emulador.
# Uso: azar_escenas.py [veces] [semilla]
# En cada dibujo mira: que no escriba fuera de sitio, que devuelva la pagina cero, que la ficha sea la suya y que salga EXACTAMENTE igual que la primera vez.
import sys,os,random,hashlib,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ver_escenas as V, escenas as E
def main():
    veces=int(sys.argv[1]) if len(sys.argv)>1 else 500; sem=int(sys.argv[2]) if len(sys.argv)>2 else 1; r=random.Random(sem)
    C=E.compila(); a=V.Apple(C); ref={}; mal=0; dis={q:d for d,l in E.DISTRITOS.items() for q in l.split()}; vistas=collections.Counter(); peor=(0,'')
    ids=[e.id for e in C.esc]; todas=[(q,h) for q in ids for h in range(3)]; cola=[]; org={}
    for e,b in zip(C.esc,C.be):                 # donde esta la orden del coche dentro de su guion
        at=len(e.cab); org[e.id]=None
        for o in e.g.o:
            if isinstance(o[0],int) and 0xF4<=o[0]<=0xF7: org[e.id]=at
            at+=len(C.cod(o))
    for i in range(veces):
        if not cola: cola=todas[:]; r.shuffle(cola)
        q,h=cola.pop(); n=E.IDS.index(q); t=r.choice((None,None,0,1,2,3)) if org[q] else None
        entera=r.random()<.5; L=bytearray(E.lista(C,E.DISTRITOS[dis[q]].split() if entera else [q]))      # la lista del distrito entera o, como hace el juego, solo su guion
        if t is not None:
            k=0
            while L[k]!=n: k+=2+L[k+1]
            assert 0xF4<=L[k+2+org[q]]<=0xF7; L[k+2+org[q]]=0xF4+t
        a.lista(L); f=E.Escena.todas[q].ficha()
        for d in range(0x200,0x800): a.c(f'pokeaux {d:x} {r.randrange(256):x}')
        im,g,cic,m=a._dibuja(n,h,r.randrange(256))
        if t is not None: f[11]=t; m=[x for x in m if not x.startswith('ficha')]+([] if g==f else ['ficha distinta con otro coche'])
        c=hashlib.md5(im.tobytes()).hexdigest(); k=(q,h,t)
        if ref.setdefault(k,c)!=c: m.append('no sale igual que la primera vez')
        vistas[k]+=1; peor=max(peor,(cic,f'{q} {V.HORAS[h]} coche {t}'))
        if m: mal+=1; print(f'  {i}: {q} {V.HORAS[h]} coche {t}: '+'; '.join(m))
    a.cierra(); print(f'  {veces} dibujos en orden al azar (semilla {sem}): {len(vistas)} combinaciones distintas, {sum(v>1 for v in vistas.values())} repetidas y comparadas; el mas lento, {peor[1]}: {peor[0]/V.CPS:.3f} s'); print('TODO IGUAL Y EN SU SITIO' if not mal else f'{mal} FALLOS'); sys.exit(mal>0)
main()
