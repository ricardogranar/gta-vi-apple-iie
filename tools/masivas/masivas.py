#!/usr/bin/env python3
"""PRUEBAS MASIVAS: el juego jugado solo, muchas horas y de muchas maneras, vigilando cada instruccion. Explicado en tools/masivas/LEEME.md.

  masivas.py corre [--horas H | --semillas N] [--desde S] [--tope SEG]    juega; se puede cortar y seguir. Como mucho dos procesos
  masivas.py repite SEMILLA            la misma partida otra vez, con la misma semilla (mismo juego, mismo resultado)
  masivas.py guion FICHERO.guion       solo los mandos grabados de un fallo, sin jugador: se para en el mismo ciclo
  masivas.py resumen                   lo acumulado de esta construccion, en build/masivas/<huella>/resumen.txt
  masivas.py cobertura                 que rutinas no se han ejecutado nunca
"""
import argparse,collections,glob,hashlib,json,os,random,re,shutil,subprocess,sys,time
AQUI=os.path.dirname(os.path.abspath(__file__)); RAIZ=os.environ.get('MASIVAS_RAIZ') or os.path.abspath(AQUI+'/../..')
sys.path.insert(0,AQUI)
GANCHOS=[('static u8 rd(u16 a){','static u8 rd(u16 a){ hook_rd(a);'),('static void wr(u16 a,u8 v){','static void wr(u16 a,u8 v){ hook_wr(a,v);'),
 ('static u8 io(u16 a,int wr,u8 v){\n  u8 lo=a&0xFF;','static u8 io(u16 a,int wr,u8 v){\n  u8 lo=a&0xFF; hook_io(a,wr);'),(' u8 op=rd(PC++); cyc+=CY[op];',' hook_ex(); if(dead) return; u8 op=rd(PC++); cyc+=CY[op];'),
 ('while(fgets(l,sizeof l,stdin)){','while(fgets(l,sizeof l,stdin)){ if(vig_cmd(l)){fflush(stdout);continue;}'),('} PC=blockdev?0xC700:0xC600;','} PC=blockdev?0xC700:0xC600; vig_ini();')]
SABIDAS='ram lcb1 disk blockdev A X Y S P PC cyc ramrd ramwrt altzp page2 hires text mixed store80 intcx lcread lcbank2 lcwrite prew rui_t rui_s rui_m rui_a key held btn joy strobe phase_on halftrack dead LINES spk nspk cspk spk0 flips fliplog nfl cfl hist prof wbad watch watchon CY ea dosskew last19 gap19 gappc hpc hpar nhp pc19 rt19 rast nra trza ntr ctr trz'.split()
def huella():
    h=hashlib.sha1()
    for f in [RAIZ+'/build/'+x for x in ('golpe.po','main.lbl')]+[RAIZ+'/tools/'+x for x in ('emu.c','jugador.py','personas.py')]+[AQUI+'/'+x for x in ('vigia.c','mapa.py','jugones.py')]:
        if os.path.exists(f): h.update(open(f,'rb').read())
    return h.hexdigest()[:10]
def prepara(donde=None):
    "compila el vigia y saca el mapa del juego construido; devuelve la carpeta de esta construccion"
    import mapa
    s=open(RAIZ+'/tools/emu.c').read()
    for a,b in GANCHOS: assert s.count(a)==1,('tools/emu.c ha cambiado: no encuentro el sitio de este gancho',a); s=s.replace(a,b)
    v=set(re.findall(r'(?:^|[,;] ?)\*?(\w+)(?:\[[^\]]*\])*(?:=[^,;]*)?(?=[,;])',re.sub(r'\{[^}]*\}','',' '.join(l for l in s.split('\n') if l.startswith('static') and '(' not in l.split('=')[0]).replace('static ','').replace('unsigned ','').replace('size_t ','').replace('int ','').replace('u8 ','').replace('u16 ','').replace('u64 ','').replace('const ',''))))
    nuevas=sorted(x for x in v if x not in SABIDAS and not x.isdigit()); d=donde or f'{RAIZ}/build/masivas/{huella()}'; os.makedirs(d,exist_ok=True)
    exe=d+'/vigia'; todo=s+open(AQUI+'/vigia.c').read()
    if not os.path.exists(exe) or not os.path.exists(d+'/todo.c') or open(d+'/todo.c').read()!=todo:
        open(d+'/emu_g.c','w').write(s); shutil.copy(AQUI+'/vigia.c',d+'/vigia.c'); subprocess.check_call(['clang','-O2','-w','-o',exe+'.n',d+'/vigia.c']); os.replace(exe+'.n',exe); open(d+'/todo.c','w').write(todo)
        shutil.copy(RAIZ+'/build/golpe.po',d+'/golpe.po')
        i=mapa.genera(RAIZ,d)
        json.dump(dict(falta=i['falta'],nuevas=nuevas,sospechas=[list(x) for x in i['sus']],ini=i['ini'],equ=i['equ']),open(d+'/mapa.json','w'))
    return d
# ------------------------------------------------------------ una semilla
ORDEN='bot azar normal humano ladron teclado puertas machaca torpe dos impaciente extremo desastre pausas suicida ruido seco azar tacano parado nervioso humano caos ladron puertas palanca'.split()
def tiendas():
    "pantallas con mostrador (armeria, taller, baile...): alli empieza a menudo el que entra en todas las puertas"
    try: F={v['n']:v['ficha'] for v in json.load(open(RAIZ+'/build/escenas.json')).values()}
    except OSError: return [0]
    return [n for n,f in sorted(F.items()) if any(128<=f[i]<255 for i in (6,9))] or [0]
def plan(sem,sencillo=False):
    "todo lo que se decide por la semilla"
    r=random.Random(sem*7919+13); p=ORDEN[sem%len(ORDEN)]; n=sem//len(ORDEN)
    if sencillo and p not in ('azar','humano','teclado','palanca','dos','extremo','machaca','parado','pausas','ruido'): p=('azar','humano','chofer','chofer')[(sem+n)%4]
    two=r.random()<.35 or p=='dos'; tecla=not two and (r.random()<.3 or p=='teclado'); return dict(semilla=sem,persona=p,two=two,tecla=tecla,sinpal=tecla and r.random()<.6,jason=r.random()<.5,modo='disk' if r.random()<.12 else 'block',
        mision=None if r.random()<.12 else (sem*5+n)%17,dec=r.randrange(2),scn=r.choice(tiendas()) if p=='puertas' and r.random()<.6 else r.randrange(33) if r.random()<.25 else None,vida=r.randrange(150,420),ruido=(200000,60) if p=='ruido' or r.random()<.2 else None,saltos=r.random()<.5,r=r)
REJILLA=100000; LARGA=200000       # a partir de aqui, las semillas de la rejilla (todos los puntos de control x distritos x mandos) y las de las partidas largas
MANDOS=('palanca','teclado','sinpal','dos','ruido','dosruido')
def salidas():
    "todos los sitios donde puede empezar una partida: el titulo y los puntos de control de cada mision y de cada encargo, con lo que los pasos anteriores dejan puesto (la foto la hace el juego alli mismo: ni en otro sitio ni en otro coche)"
    import partida as pa,mundo as m; b=pa.guion(); L=[]; par=lambda n: b.parada[n]&31
    for k in range(b.nm+b.ne):
        e={}
        for pc,op,a,pt in pa.pasos(k):
            if op==m.O_TITULO or pt: L.append((k,pc,dict(e)))
            if op==m.O_HORA: e['hora']=a[0]
            if op==m.O_BUSCA: e['sig']=a[0]
            if op==m.O_REGLA: e['regla']=a[0]
            if op==m.O_GUARDIAS and a[0]&63<33: e.update(gl=a[0]&63,gv=(a[0]>>6)+1,gt=a[1])
            if op in (m.O_ELIMINAR,m.O_AGUANTAR): [e.pop(x,0) for x in ('gl','gv','gt')]
            l=None if op<m.O_IR else (22,20,11)[a[0]] if op==m.O_SERVICIO else {62:0,61:1}.get(a[0]&63,a[0]&63) if op<=m.O_PERDER else None
            if op==m.O_ROBAR or op>m.O_PERDER: e['coche']=a[0]>>6 if op==m.O_ROBAR and a[0]&63!=63 else e.get('coche') or 0; l is not None and l<33 and e.update(scn=l,seg=2*par(l))
            elif l is not None and l<33: e.update(scn=l,coche=None,seg=2*par(l))
    return L
def plan2(sem,q):
    "la rejilla: seis vueltas a todas las salidas; en cada una, otros mandos y otro distrito, a pie o al volante. Y las partidas largas, que cambian de jugador sin volver a empezar"
    r=q['r']; i=sem%REJILLA; larga=sem>=LARGA; S=salidas(); N=len(S); v=i//N; k,pc,e=S[i%N] if not larga else S[i*23%N]; mueve=r.random()<.7; c=MANDOS[(v+i%N)%6]; dis=(v*5+i%N//6+i)%6; par=4*dis+r.randrange(4)
    q.update(two=c.startswith('dos'),tecla=c in ('teclado','sinpal'),sinpal=c=='sinpal',ruido=(200000,60) if 'ruido' in c else None,mision=k,pc=pc,foto=e,par=par,mueve=mueve and not larga,scn=r.randrange(33) if r.random()<.35 else m_().PARADA[par],vida=r.randrange(70,170),saltos=False)
    if larga: q.update(persona='larga',vida=2400,saltos=True)
    elif q['persona'] in ('dos','teclado','palanca','ruido','parado'): q['persona']=r.choice(('humano','normal','bot','torpe'))
    return q
def una(sem,d,salida,guarda=1,ver=False,extra=()):
    os.chdir(RAIZ); sys.path.insert(0,RAIZ+'/tools') if RAIZ+'/tools' not in sys.path else None
    import jugones as Q
    q=plan(sem,not Q.m); q=plan2(sem,q) if sem>=REJILLA and Q.m else q; r=q['r']; azar=q['persona'] in Q.AZAR or q['persona']=='ruido'; C=Q.CLASES['bot' if (azar or q['persona']=='larga') and Q.m else 'sencillo' if not Q.m else q['persona']]; inf={k:v for k,v in q.items() if k!='r'}; t0=time.time()
    k=dict(img=f'{d}/golpe.po',emu=f'{d}/vigia',args=(f'{d}/masivas.map',salida,str(sem),f'guarda={guarda}',*extra))
    if Q.m:
        if issubclass(C,Q.Normal): k['semilla']=sem
        j=C(q['modo'],two=q['two'],jason=q['jason'],tecla=q['tecla'],ver=ver,**k)
    else: j=C(q['modo'],**k); j.two=q['two']; j.tecla=q['tecla']
    j.L={**{n:v for n,v in json.load(open(d+'/mapa.json'))['equ'].items() if v<0x10000},**j.L}; j.sinpal=q['sinpal']; fin='bien'; rel=None
    try:
        j.c('persona '+q['persona']+(' dos' if q['two'] else ' tecla' if q['tecla'] else '')+(' sin palanca' if q['sinpal'] else '')); j.sinpal and j.c('joy 100000 100000')
        j.c('run 400' if q['modo']=='block' else 'run 900'); j.regs()
        for _ in range(30):               # hasta que la portada este esperando: antes, el arranque borraria la partida que se le va a poner (pasaba con el disquete)
            j.c('fase'); f,e=j.rd().split()[:2]
            if f=='1' and e=='1' or not Q.m: break
            j.c('run 50')
        if Q.m and q['mision'] is not None:
            import partida,pruebas_mision; b=partida.guion(); f=pruebas_mision.fotografia(q['mision'],q['dec'])
            if q['scn'] is not None: f.update(scn=q['scn'],coche=None)
            if 'pc' in q:
                f.update({n:x for n,x in q['foto'].items() if n not in ('gt',)}); g=q['foto'].get('gt')
                if g is not None: n=g&15; n=2 if n==15 else n; n=min(14,n+n//2) if q['two'] and g>>4!=4 else n; f['gt']=g&0xF0|n
                partida.foto(j,q['pc'],k=q['mision'],**f)
            else: partida.foto(j,b.ini[q['mision']] if q['mision']<=b.nm else b.ini[-1],k=q['mision'],**f)
        for a,t in ((q['two'],'32'),(q['jason'],'15')): a and j.c(f'key {t}','run 30')
        if q['ruido']: j.c('ruido %d %d'%q['ruido'])
        j.c(*(('hold 20','run 8','hold 0') if q['tecla'] else ('btn 1 1','run 8','btn 1 0')),'run 60'); j.fl(3); Q.m and j.mira(); j.t0=j.regs()[0]; vida=q['vida']
        if q.get('mueve'):                # y de ahi, a otro distrito, como si hubiera ido el
            m=m_(); j.juega(lambda s:s.mop>=m.O_IR and not s.v('mavt') and not s.dwn and not s.v('busted') or s.reloj()>60,1e9); j.suelta(); j.fl(2); j.mira()
            if j.fmode: j.po('seg',2*q['par'])
            elif j.mop>=m.O_IR and not j.dwn and not j.pk('dwn2') and j.v('chg')==255: j.po('chg',q['scn']); j.c('run 60'); j.fl(2)
            j.mira(); j.t0=j.regs()[0]
        if q['persona']=='larga': Q.larga(j,q,r,vida,juega_azar)
        elif q['persona']=='chofer': Q.chofer(j,q,r,vida)
        elif azar or not Q.m: juega_azar(j,q,r,Q,vida)
        else:
            try: j.juega(lambda s:s.reloj()>vida,1e9)
            except Q.Atasco as e: j.c(f"mal 0 ATASCO {q['persona']} mision {j.mhec+1}|{str(e)[:160]}")
        inf['mhec']=j.pk('mhec') if Q.m else None
        if Q.m: rel=Q.relevo(j,r)
    except Exception as e: fin=f'{type(e).__name__}: {str(e)[:200]}'; isinstance(e,(Q.Muerta,RuntimeError,IndexError,ValueError,BrokenPipeError)) or __import__('traceback').print_exc()
    try: j.c('fin'); [None for _ in iter(j.p.stdout.readline,'') if _.strip()=='fin' and j.p.stdin.close()] ; j.p.wait(5)
    except Exception as e: fin+=f' / {type(e).__name__}'
    j.p.poll() is None and j.p.kill(); inf.update(fin=fin,relevo=rel,real=round(time.time()-t0,2))
    f=f'{salida}/{sem}.json'
    if os.path.exists(f): x=json.load(open(f)); x['partida']=inf; json.dump(x,open(f,'w'))
    else: x=dict(semilla=sem,partida=inf,fallos=[['SIN RESULTADO|'+fin,1,1]],horas=0); json.dump(x,open(f,'w'))
    return x
def juega_azar(j,q,r,Q,vida):
    p='parado' if q['persona']=='ruido' and r.random()<.5 else 'humano' if q['persona']=='ruido' else q['persona']; t=0
    while t<vida:
        k=r.randrange(300,1500); j.c(f'azar {Q.AZAR[p]} {k}'); t+=k/50; j.regs()
        if not q['saltos'] or p=='parado': continue
        j.c('fase'); f,e=(int(x) for x in j.rd().split()[:2])           # de pantalla en pantalla (o a otro tramo), por la variable que usan las puertas
        if f!=2 or e: continue
        if Q.m:
            j.fl(1); j.mira()
            if j.fmode: r.random()<.4 and j.po('seg',2*r.randrange(24))
            elif not j.dwn and not j.pk('dwn2') and j.mop>=Q.m.O_IR and j.v('chg')==255 and r.random()<.6: j.po('chg',r.randrange(33)); j.c('run 60')
        elif 'fmode' in j.L and r.random()<.3 and not j.pk('dwn') and not ('dwn2' in j.L and j.pk('dwn2')): j.fl(1); j.pk('fmode') or j.c(f'poke {j.L["chg"]:x} 80') if 'chg' in j.L else None
def m_(): import mundo; return mundo
def frases(d):
    "lineas de texto que se han visto quietas en pantalla y no son ninguna de las del juego (vigia.c apunta en <semilla>.txt cada linea distinta): textos mezclados o a medias"
    import font,mundo as m; from partida import guion; from idioma import P
    b=guion(); G={n:g for n,_,g in b.grupos}; e=re.escape; nom='(?:'+'|'.join(e(x) for x in G['mnom'])+')'; tip='(?:'+'|'.join(e(x) for x in G['mtip'])+')'; num=r'\d+'
    def t(x): return ''.join(nom if c=='_' else num if c=='#' else tip if c=='*' else '\\$?'+num if c=='$' else ' +' if c==' ' else num if c.isdigit() else e(c) for c in re.sub(r'\$?\d+(?:[.,]\d+)?',lambda q:'$' if q.group(0)[0]=='$' else '#',re.sub(' +',' ',x)))
    a=open('tools/assets.py',encoding='utf8').read(); a=a[a.index('AMBOS=['):a.index('MS=[t for')]; ms=[P(x) for _,x in re.findall(r"\('(\w*)','([^']*)'\)",a)]
    pasos=[p for _,_,p in b.lista if p.texto is not None]; ob=G['mobj']+[p.texto for p in pasos if p.op>=m.O_IR]; li=[p.texto for p in pasos if p.op in (m.O_HABLA,m.O_CHARLA)]+ms+G['mavi']+G['mfal']+[x+' #' for x in ms]+[x+' $#' for x in G['mavi']]
    pi=r'(?:(?:<\s*)?(?:'+'|'.join(e(P(x)) for x in ('COCHE','SAL','SUBE','BAJA','PUERTA','BOTÓN 1','¡FRENA!','¡CORRE!'))+r'|\d+ KM|\d+)?(?:\s*>)?)?'; X=[t(x) for x in li]+[r'\s*(?:'+num+r'\. |'+P('ENCARGO:')+' )?'+t(n)+(r'(?: '+num+')?') for n in b.nombres]+[r'<\s*'+t(p.texto.split('|')[0]) for p in pasos if p.op==m.O_ELIGE and '|' in p.texto]
    X+=[t(p.texto) for p in pasos if p.op==m.O_ELIGE]+[e(P('BOTÓN 1: '))+x for x in ('(?:'+'|'.join(e(P(v)) for v in ('BAJAR ','SALIR ','SUBIR ','ENTRAR '))+')'+nom,'(?:'+'|'.join(e(P(v)) for v in ('VER LAS ARMAS','PINTURA NUEVA, $400','BAILAR','HABLAR','ROBAR EL COCHE','SUBIR A TU COCHE','SALIR A LA CALLE'))+')')]+['']
    R=re.compile('(?:'+'|'.join(f'(?:{x})' for x in X)+r')\s*\Z'); O=re.compile('(?:'+'|'.join(f'(?:{t(x)})' for x in ob)+r')\s*'+pi+r'\s*\d{0,3}\s*\Z'); O26=[re.compile(t(x)) for x in ob]; M={}
    for f in glob.glob(d+'/partidas/*.txt'):
        for l in open(f):
            q=l.split(); s=''.join(font.ORDER[c] if c<len(font.ORDER) else '~' for c in bytes.fromhex(q[4])) if len(q)==5 else ''
            if R.match(s) or O.match(s): continue
            M.setdefault(re.sub(r'\d+','#',s).rstrip(),(int(os.path.basename(f)[:-4]),'coche' if q[0]=='1' else 'pie',int(q[1])+1,float(q[3]),s))
    return M
# ------------------------------------------------------------ resultados
def conocidos():
    L=[]
    for l in open(AQUI+'/conocidos.txt',encoding='utf-8'):
        l=l.strip()
        if l and l[0]!='#': a,_,b=l.partition('  ;  '); L.append((re.compile(a),b))
    return L
def lee(d):
    F=collections.OrderedDict()
    for f in sorted(glob.glob(d+'/partidas/*/fallos.tsv')+glob.glob(d+'/partidas/fallos.tsv')):
        for l in open(f,encoding='utf-8',errors='replace'):
            c=l.rstrip('\n').split('\t')
            if len(c)>=8: F.setdefault((c[0],c[1]),[]).append(dict(grave=int(c[2]),semilla=int(c[3]),persona=c[4],t=float(c[5]),det=c[6],base=c[7]))
    return F
def resumen(d,imprime=True):
    RAIZ+'/tools' in sys.path or sys.path.insert(1,RAIZ+'/tools'); os.chdir(RAIZ)
    P=[]
    for f in glob.glob(d+'/partidas/*.json'):
        try: x=json.load(open(f)); P+=[x] if 'partida' in x else []
        except ValueError: pass
    F=lee(d); K=conocidos(); o=[]; H=sum(p['horas'] for p in P); real=sum(p['partida'].get('real',0) for p in P); mj=json.load(open(d+'/mapa.json')); por=collections.Counter(); ve=collections.Counter()
    for p in P: por[p['partida']['persona']]+=p['horas']; ve[p['partida']['persona']]+=1
    o.append(f"PRUEBAS MASIVAS de {os.path.basename(d)} ({RAIZ}): {len(P)} partidas, {H:.2f} h de juego en {real/60:.1f} min de un procesador ({H*3600/max(real,1):.0f} veces mas deprisa)")
    g=lambda c: sum(p.get(c,0) for p in P); o.append(f"  fotogramas: {g('pie')} a pie, {g('coche')} al volante; {g('trozos')} trozos descomprimidos y comprobados; repintados completos comparados: {g('fantasmas')} de escena, {g('marcadores')} del marcador, {g('lineas')} de la linea de texto; {g('esperas')} esperas")
    if P: o.append(f"  pila mas baja: a pie ${min((p['pila'][0] for p in P if 'pila' in p),default=255):02X}, al volante ${min((p['pila'][1] for p in P if 'pila' in p),default=255):02X}, portada ${min((p['pila'][2] for p in P if 'pila' in p),default=255):02X}; cambio de pantalla mas largo {max((p.get('hueco',0) for p in P),default=0):.2f} s; bucle con S=${max((p.get('bucleS',0) for p in P),default=0):02X}")
    for n in ('pie','coche'):
        h=[sum(p.get('campos_'+n,[0]*16)[i] for p in P) for i in range(16)]; t=sum(h) or 1; o.append(f"  campos por fotograma {n}: "+' '.join(f'{i}:{100*x/t:.2f}%' for i,x in enumerate(h) if x))
    o.append('  horas por jugador: '+' '.join(f'{k}:{v:.2f}({ve[k]})' for k,v in por.most_common())); R=[p['partida'].get('relevo') for p in P]; R=[r for r in R if r]; av=[r['avanza'] for r in R if r.get('avanza') is not None]
    if av: o.append(f"  relevos: {len(R)}; el paso avanza en {sorted(av)[len(av)//2]} s (mediana), {max(av)} s (el peor); salir de la pantalla, como mucho {max([r['sale'] for r in R if r.get('sale')] or [0]):.0f} s; el segundo jugador anda en {sum(bool(r.get('segundo')) for r in R)}")
    X=[p['partida'] for p in P if 'pc' in p['partida']]
    if X:
        S=len(salidas()) if RAIZ+'/tools' in sys.path else 0; ce=lambda f: len({f(x) for x in X}); o.append(f"  rejilla y largas: {len(X)} partidas; {ce(lambda x:x['pc'])} de {S or '?'} salidas distintas de {ce(lambda x:x['mision'])} misiones y encargos; parejas salida-distrito {ce(lambda x:(x['pc'],x['par']//4))}, salida-mandos {ce(lambda x:(x['pc'],x['two'],x['tecla'],x['sinpal'],bool(x['ruido'])))}, mision-distrito {ce(lambda x:(x['mision'],x['par']//4))}")
    if mj['falta']: o.append('  etiquetas que no estan en este juego (su comprobacion no se hace): '+' '.join(mj['falta']))
    if mj['nuevas']: o.append('  ATENCION: tools/emu.c tiene variables que vigia.c no guarda en sus copias: '+' '.join(mj['nuevas']))
    nue=[];con=[]
    for k,v in F.items():
        t=f'{k[0]} {k[1]} {v[0]["det"]}'; q=next((b for a,b in K if a.search(t)),None); n=sum(x[1] for p in P for x in p['fallos'] if x[0]==f'{k[0]}|{k[1]}'); (con if q else nue).append((k,v,q,n))
    sr=[p for p in P if any('SIN RESULTADO' in x[0] for x in p['fallos'])]
    raras=[p for p in P if p['partida']['fin']!='bien' and not p.get('graves') and p not in sr]
    o.append(f"  fallos distintos: {len(nue)} por mirar, {len(con)} conocidos"); nue.sort(key=lambda x:(-max(y['grave'] for y in x[1]),-len(x[1])))
    for k,v,q,n in nue: o.append(f"\n* {'GRAVE ' if v[0]['grave'] else ''}{k[0]}: {k[1]}   ({len(v)} partidas, {n} veces)\n    {v[0]['det'][:420]}\n    jugadores: {' '.join(sorted({x['persona'].split()[0] for x in v}))}; semillas {' '.join(str(x['semilla']) for x in v[:12])}\n    repetir:  tools/masivas/masivas.py repite {v[0]['semilla']}")
    for p in raras: o.append(f"\n* PARTIDA CORTADA semilla {p['semilla']} ({p['partida']['persona']}): {p['partida']['fin']}")
    for p in sr: o.append(f"\n* SIN RESULTADO semilla {p['semilla']}: {p['partida']['fin']}")
    if con: o.append('\nConocidos (tools/masivas/conocidos.txt):')
    for k,v,q,n in con: o.append(f'  {k[0]} {k[1]}: {n} veces en {len(v)} partidas - {q}')
    if 'partida' in sys.modules or os.path.exists(RAIZ+'/tools/partida.py'):
        FR=frases(d); o.append(f"\n{len(FR)} lineas de texto que no son ninguna frase del juego"); [o.append(f"  |{v[4]}| semilla {v[0]}, {v[1]}, mision {v[2]}, a los {v[3]:.1f} s") for v in FR.values()]
    t='\n'.join(o)+'\n'; open(d+'/resumen.txt','w').write(t); shutil.copy(d+'/resumen.txt',RAIZ+'/build/masivas/resumen.txt')
    if imprime: print(t)
    return nue,P
def corre(A):
    d=prepara(); s=d+'/partidas'; os.makedirs(s,exist_ok=True); fin=time.time()+A.tope; hechas=lambda: {int(os.path.basename(f)[:-5]) for f in glob.glob(s+'/*.json')}
    H=lambda: sum(json.load(open(f)).get('horas',0) for f in glob.glob(s+'/*.json'))
    ya=hechas(); sem=A.desde; pr=[]; h0=H(); n0=len(ya)
    while True:
        pr=[p for p in pr if p.poll() is None]
        if time.time()>fin-4 and pr: time.sleep(.2); 
        if time.time()>fin: break
        if len(pr)>=A.procesos or time.time()>fin-(46 if A.desde>=LARGA else 12): 
            if not pr: break
            time.sleep(.1); continue
        L=[]
        while len(L)<A.tanda: 
            if sem not in ya: L.append(sem)
            sem+=1
            if A.semillas and sem>=A.desde+A.semillas: break
        if not L: 
            if not pr: break
            time.sleep(.1); continue
        pr.append(subprocess.Popen([sys.executable,os.path.abspath(__file__),'_tanda',d,str(fin-6),*map(str,L)]))
        if A.horas and H()>=A.horas: break
    for p in pr:
        try: p.wait(max(.1,fin+6-time.time()))
        except subprocess.TimeoutExpired: p.kill()
    h=H(); print(f'{len(hechas())-n0} partidas y {h-h0:.2f} h nuevas; en total {h:.2f} h'); n,_=resumen(d,False); [print(f"  {'GRAVE ' if v[0]['grave'] else ''}{k[0]}: {k[1]} ({len(v)} partidas) semilla {v[0]['semilla']}") for k,v,q,c in n[:A.muestra]]
def cobertura(d):
    import mapa; N=0x22000; c=bytearray(N)
    for f in glob.glob(d+'/partidas/*.cov'):
        for i,b in enumerate(open(f,'rb').read()): c[i]|=b
    open(d+'/cobertura.bin','wb').write(c); [os.remove(f) for f in glob.glob(d+'/partidas/*.cov')]; i=mapa.genera(RAIZ,d); X=collections.OrderedDict()
    for k,(z,w,y) in sorted(i['ins'].items()):
        s=i['ids'][k[0]]; f=(s['banco']<<16|k[1]); q=X.setdefault((s['n'],mapa.cerca(i,k).split('+')[0]),[0,0]); q[0]+=1; q[1]+=bool(c[f]>>(s['turno'] or 0)&1 if s['turno'] else c[f])
    t=sum(q[0] for q in X.values()); e=sum(q[1] for q in X.values()); print(f'{e} de {t} instrucciones ejecutadas ({100*e/t:.1f} %)'); [print(f'  {n[0]:9s} {n[1]:12s} {q[0]-q[1]} de {q[0]} sin ejecutar') for n,q in X.items() if q[1]<q[0] and n[0] not in ('GRABA','GRABV') and q[0]-q[1]>3]
def main():
    a=argparse.ArgumentParser(); a.add_argument('que'); a.add_argument('arg',nargs='*'); a.add_argument('--horas',type=float,default=0); a.add_argument('--semillas',type=int,default=0); a.add_argument('--desde',type=int,default=0); a.add_argument('--tope',type=float,default=50); a.add_argument('--procesos',type=int,default=2); a.add_argument('--tanda',type=int,default=3); a.add_argument('--muestra',type=int,default=25); a.add_argument('-v',action='store_true'); A=a.parse_args()
    if A.que=='_tanda':
        for s in map(int,A.arg[2:]):
            if time.time()>float(A.arg[1])-6: break
            una(s,A.arg[0],A.arg[0]+'/partidas')
        return
    if A.que=='corre': return corre(A)
    d=prepara()
    if A.que=='resumen': resumen(d)
    elif A.que=='cobertura': cobertura(d)
    elif A.que=='repite':
        s=d+'/repetidas'; os.makedirs(s,exist_ok=True)
        for q in map(int,A.arg):
            if os.path.exists(s+'/fallos.tsv'): os.remove(s+'/fallos.tsv')
            x=una(q,d,s,ver=A.v,extra=('guarda=2',)); print(json.dumps(x['partida'],ensure_ascii=False)); print('\n'.join('  '+c[0]+(' GRAVE' if c[2] else '')+f' x{c[1]}' for c in x['fallos']) or '  sin fallos'); print(open(s+'/fallos.tsv').read() if os.path.exists(s+'/fallos.tsv') else '')
    elif A.que=='guion':
        g=A.arg[0]; s=d+'/repetidas'; os.makedirs(s,exist_ok=True); n=re.match(r'(\d+)_',os.path.basename(g)).group(1); b='disk' if plan(int(n))['modo']=='disk' else 'block'
        if os.path.exists(s+'/fallos.tsv'): os.remove(s+'/fallos.tsv')
        print(subprocess.run([d+'/vigia',d+'/golpe.po',b,d+'/masivas.map',s,n],stdin=open(g),capture_output=True,text=True).stdout); print(open(s+'/fallos.tsv').read() if os.path.exists(s+'/fallos.tsv') else 'sin fallos')
if __name__=='__main__': main()
