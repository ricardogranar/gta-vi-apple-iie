#!/usr/bin/env python3
"""?Caza de verdad el banco? Mete un error a proposito en una copia del juego, la construye y la juega; tiene que salir un fallo de la clase esperada.
  autoprueba.py [numeros...] [--tope SEG]    lo que quepa en el tope (50 s); lo ya probado se guarda en build/masivas/autoprueba.json
Cada error: (nombre, cambios, clases que valen, opciones). Cambio: ('tras',etiqueta,codigo) lo mete detras de "etiqueta:"; ('re',patron,texto) cambia la
primera aparicion; ('disco',sitio) estropea un byte del disquete. Opciones: personas que juegan (por defecto, todas por orden)."""
import argparse,json,os,re,shutil,subprocess,sys,time
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.path.abspath(os.environ.get('MASIVAS_RAIZ') or AQUI+'/../..'); OUT=RAIZ+'/build/masivas/autoprueba'
si=lambda v,n,c: f' lda {v}\n cmp #{n}\n bne @fz\n{c}@fz:\n'
E=[
('escritura perdida en una tabla de sonidos',[('tras','lucha',si('nfr',3,' sta stab+3\n'))],'ESCRIBE'),
('PHA de mas en un caso raro',[('tras','fmain',si('sig',2,' pha\n'))],'PILA'),
('PHA de mas dentro de una rutina',[('tras','updnora',si('ny',100,' pha\n'))],'SALTO CPU PILA'),
('cuelgue al volante en un tramo',[('tras','drivelogic',' lda seg\n cmp #9\n@fz: beq @fz\n')],'CUELGUE'),
('la busqueda pasa de cinco',[('tras','caido',' lda #7\n sta sig\n')],'RANGO TABLA'),
('pinta en la pagina que se ve',[('tras','speedo',si('pi',1,' ldx #100\n lda pg\n pha\n eor #$60\n sta pg\n jsr laddr\n lda #$7F\n sta (dp)\n pla\n sta pg\n'))],'ESCRIBE'),
('una rutina comun se equivoca de fila de vez en cuando',[('tras','laddr',si('rnd',7,' ldx #150\n'))],'TABLA MARCADOR RESTOS ESCRIBE CUELGUE SALTO CPU'),
('escribe donde no es de nadie',[('tras','speedo',' lda pos\n and #$F0\n bne @fz\n sta $0778\n@fz:\n')],'ESCRIBE'),
('RAMRD se queda puesto',[('tras','radiocheck',si('nfr',3,' sta $C003\n'))],'CPU SALTO BANCOS CUELGUE'),
('no repone el fondo en una columna',[('re',r' stx cur\n lda ncl\n',' stx cur\n lda nx\n cmp #100\n jeq @rn\n lda ncl\n')],'RESTOS'),
('no repinta las balas',[('tras','hudbal',si('pis',9,' rts\n'))],'MARCADOR'),
('variable sin inicializar',[('tras','updnora',' lda fzv\n beq @fz\n nop\n@fz:\n'),('fin','ZEROPAGE',None)],'SININI'),
('indice sin limite',[('tras','turbohud',' ldx nit\n lda spl,x\n')],'TABLA'),
('cambia de pagina dos veces',[('tras','radiocheck',si('seg',5,' lda $C055\n'))],'PAGINA ESCRIBE'),
('un byte del disquete estropeado',[('disco',4096*5+1300)],'TROZO CPU ARRANQUE SALTO CARGA'),
('la caja en la columna 40 (fallo real)',[('re',r' cmp #38 [^\n]*\n bcc @o\n lda ccol,y\n sbc #3\n','')],'RANGO RESTOS','torpe bot normal impaciente desastre'),
('el hueco que no existe (fallo real)',[('re',r' lda escd\+15 [^\n]*\n beq @h [^\n]*\n','')],'RANGO','suicida puertas'),
('botones sin filtro de parasitos',[('re',r' and \$C062\n and \$C062\n','' ),('re',r' and \$C061\n and \$C061\n','')],'PARASITO','ruido'),
('de la pausa no se sale',[('tras','botn',' ldx fmode\n bne @fz\n lda #0\n rts\n@fz:\n'),('re',r' cmp #\$1B\n bne @s\n@o:',' cmp #$1C\n bne @s\n@o:')],'ESPERA CUELGUE'),
('una mision que no se cumple',[('tras','mhecho',si('mhec',3,' rts\n'))],'NOAVANZA ATASCO DIFICIL'),
('una pantalla de la que no se sale',[('tras','chgscn',' ldx scn\n cpx #11\n bne @fz\n ldx #$FF\n stx chg\n jmp fdib\n@fz:\n')],'ATRAPADO ATASCO NOAVANZA'),
('la linea de texto se queda a medias',[('tras','pinpen',' lda lpa\n cmp #1\n bne @fz\n lda #20\n sta lpa\n@fz:\n')],'TEXTO'),
('las notas de la musica no suenan',[('re',r': sta mns\n@sig:',': stz mns\n@sig:')],'SONIDO','parado normal pausas'),
('un sonido que no acaba',[('re',r' stz sfx\n jsr suena\n',' jsr suena\n')],'SONIDO'),
('pisa el almacen',[('tras','swapp',si('ny',92,' sta $C005\n sta $6123\n sta $C004\n'))],'ESCRIBE TROZO','dos'),
('al volante no borra lo viejo',[('tras','borra',si('px',10,' rts\n'))],'RESTOS'),
('una caja cogida solo se borra en una pagina',[('re',r' tsb cpend\+1\n','')],'RESTOS'),
('lo que tapa el dibujo del coche no vuelve a su sitio',[('tras','devuelc',' rts\n')],'PRESTADO'),
('el arcen se queda con los bordes del distrito de antes (fallo real)',[('re',r' stz txo[^\n]*\n',''),('re',r' jmp texturas[^\n]*\n',' stz txo\n jmp texturas\n')],'RESTOS','suicida'),
]
PROPIOS=26       # los de detras son de la carretera viva: en un arbol sin ella no proceden
def copia(d,cambios):
    shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
    for x in ('src','tools','docs'): shutil.copytree(f'{RAIZ}/{x}',f'{d}/{x}',ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(f'{RAIZ}/build',f'{d}/build',ignore=lambda p,n: [x for x in n if x in ('masivas','t','venv') or x.startswith(('snap','base'))]); os.makedirs(d+'/build/t'); pend=[]
    for c in cambios:
        if c[0]=='disco': pend.append(c[1]); continue
        if c[0]=='fin': open(d+'/src/main.s','a').write('.zeropage\nfzv: .res 1\n.code\n' if False else '\n.segment "ZPPIE": zeropage\nfzv: .res 1\n.code\n'); continue
        ok=False
        for f in sorted(os.listdir(d+'/src')):
            if not f.endswith('.s') or f in ('boot.s','tape.s','carga.s','graba.s'): continue
            p=f'{d}/src/{f}'; s=open(p,encoding='utf8').read()
            if c[0]=='tras': t,n=re.subn(rf'(?m)^{c[1]}:[ \t]*(.*)$',lambda m:f'{c[1]}:\n{c[2]} {m.group(1)}',s,count=1)
            else: t,n=re.subn(c[1],lambda m:c[2],s,count=1)
            if n: open(p,'w',encoding='utf8').write(t); ok=True; break
        if not ok: return f'no encuentro donde ponerlo: {c[1][:40]!r}'
    r=subprocess.run(['nice','sh','tools/build.sh'],cwd=d,capture_output=True,text=True,env=dict(os.environ,PY=sys.executable,IDIOMA=open(RAIZ+'/build/idioma').read().strip()))   # el Python copiado no arranca fuera de su sitio
    if r.returncode or not os.path.exists(d+'/build/golpe.po') or open(d+'/build/golpe.po','rb').read()==open(RAIZ+'/build/golpe.po','rb').read() and not pend: return 'no compila: '+' '.join((r.stderr+r.stdout).strip().split('\n')[-3:])
    for q in pend: b=bytearray(open(d+'/build/golpe.po','rb').read()); b[q]^=0x5A; open(d+'/build/golpe.po','wb').write(b)
def uno(i,fin,sig=0):
    e=E[i]; d=f'{OUT}/{i:02d}'; m=copia(d,e[1]); 
    if m: return dict(ok='no' if m.startswith('no encuentro') and i>=PROPIOS else False,texto=m)
    os.environ['MASIVAS_RAIZ']=d; code=f"import sys; sys.path.insert(0,{AQUI!r}); import masivas; masivas.RAIZ={d!r}; print(masivas.prepara())"
    c=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,env=os.environ)
    if c.returncode: return dict(ok=False,texto=c.stderr[-300:])
    c=c.stdout.strip(); s=c+'/partidas'; os.makedirs(s,exist_ok=True); sys.path.insert(0,AQUI); import masivas; O=masivas.ORDEN; n=0; t0=time.time(); L=[x for x in range(400) if len(e)<4 or O[x%len(O)] in e[3].split() or (e[3]=='dos' and masivas.plan(x)['two'])]
    n=sig
    for x in L[sig:]:
        if time.time()>fin: return dict(ok=None,sig=n,texto=f'sin tiempo tras {n} partidas')
        subprocess.run([sys.executable,AQUI+'/masivas.py','_tanda',c,str(time.time()+40),str(x)],env=os.environ); n+=1; F=masivas.lee(c)
        q=[(k,v) for k,v in F.items() if k[0] in e[2].split() and 'lda sm' not in v[0]['det']]
        if q: k,v=q[0]; return dict(ok=True,texto=f'{k[0]} {k[1]} en la partida {n} (semilla {x}, {v[0]["persona"]}, {v[0]["t"]:.0f} s de juego)',otros=[f'{k[0]} {k[1]}' for k in F if (k,F[k]) not in q])
        if n>=(60 if len(e)<4 else 40): return dict(ok=False,texto=f'NO CAZADO en {n} partidas; salio '+str([k for k in F][:5]))
def main():
    a=argparse.ArgumentParser(); a.add_argument('n',nargs='*',type=int); a.add_argument('--tope',type=float,default=50); a.add_argument('--otra',action='store_true'); A=a.parse_args(); f=OUT+'.json'; J=json.load(open(f)) if os.path.exists(f) and not A.otra else {}; fin=time.time()+A.tope
    for i in A.n or range(len(E)):
        if not A.n and J.get(E[i][0],{}).get('ok'): continue
        if time.time()>fin-12: break
        r=uno(i,fin,J.get(E[i][0],{}).get('sig',0)); J[E[i][0]]=r; os.makedirs(os.path.dirname(f),exist_ok=True); json.dump(J,open(f,'w'),indent=1,ensure_ascii=False); print(f"{i:2d} {'no procede' if r['ok']=='no' else 'ok ' if r['ok'] else '?? ' if r['ok'] is None else 'MAL'} {E[i][0]}: {r['texto']}",flush=True); shutil.rmtree(f'{OUT}/{i:02d}',ignore_errors=True)
    print(f"{sum(x.get('ok') is True for x in J.values())} de {sum(x.get('ok')!='no' for x in J.values())} errores cazados")
if __name__=='__main__': main()
