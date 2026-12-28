"""Mapa del juego construido para tools/masivas/masivas.c. No hay ninguna direccion escrita a mano: todo sale de build/main.dbg,
tools/turnos.py (que segmento es de que turno), tools/trozos.py (que se carga donde), src/ranuras.inc, build/escenas.json y el guion.
Si falta una etiqueta, la comprobacion o el conductor que la usa se queda apagado y el resumen lo dice."""
import collections,importlib,json,os,re,sys
MN=set('adc and asl bcc bcs beq bit bmi bne bpl bra brk bvc bvs clc cld cli clv cmp cpx cpy dec dex dey eor inc inx iny jmp jsr lda ldx ldy lsr nop ora pha phx phy php pla plx ply plp rol ror rti rts sbc sec sed sei sta stx sty stz tax tay trb tsb tsx txa txs tya wai stp'.split())
def largo(o):      # bytes de una instruccion del 65C02
    if o in (0x00,0x40,0x60) or o&15 in (8,10,11,3): return 1
    if o==0x20 or o&15>=12 or o&31==0x19: return 3
    return 2
LARGAS=set('jcc jcs jeq jne jmi jpl jvc jvs'.split())     # macros de longbranch: dos instrucciones en una linea
ABSX={0x1D,0x3D,0x5D,0x7D,0x9D,0xBD,0xDD,0xFD,0x1E,0x3E,0x5E,0x7E,0xDE,0xFE,0x3C,0xBC,0x9E}
ABSY={0x19,0x39,0x59,0x79,0x99,0xB9,0xD9,0xF9,0xBE}
STABS={0x8D,0x8E,0x8C,0x9C,0xEE,0xCE,0x0C,0x1C,0x0E,0x2E,0x4E,0x6E}
# Limites de las variables: (bytes, cuantas, con signo, minimo, maximo, cuando)     cuando: a siempre, f a pie, d en coche, 2 a pie con dos jugadores
LIM={'pi':(1,1,0,0,1,'a'),'np':(1,1,0,0,1,'a'),'turno':(1,1,0,1,2,'a'),'fmode':(1,1,0,0,1,'a'),'sig':(1,1,0,0,5,'a'),'cash':(1,4,0,0,9,'a'),'scn':(1,1,0,0,'n_scn-1','a'),'hero':(1,1,0,0,2,'a'),'busted':(1,1,0,0,2,'a'),'rnd':(1,1,0,1,255,'a'),
 'mop':(1,1,0,0,'n_ops-1','a'),'mreg':(1,1,0,0,3,'a'),'hora':(1,1,0,0,2,'a'),'mron':(1,1,0,0,9,'a'),'tipoc':(1,1,0,0,3,'a'),'mgv':(1,1,0,0,2,'a'),'mt':(1,1,0,0,250,'a'),'mrep':(1,1,0,0,4,'a'),'mcaj':(1,1,0,0,7,'a'),'mrec':(1,1,0,0,1,'a'),
 'moff':(1,1,0,0,1,'a'),'mtrk':(1,1,0,0,2,'a'),'emis':(1,3,0,0,2,'a'),'mlug':(1,1,0,0,2,'a'),'mpau':(1,1,0,0,1,'a'),'efw':(1,1,0,0,21,'a'),'hits':(1,1,0,0,12,'d'),'ctl':(1,1,0,0,3,'d'),'ctq':(1,1,0,0,2,'d'),'hel':(1,1,0,0,1,'d'),'turb':(1,1,0,0,1,'d'),'dhp':(1,1,1,-4,12,'d'),'campos':(1,1,0,1,5,'d'),
 'chs':(1,1,0,0,2,'a'),'mflc':(1,1,0,0,5,'a'),'lpp':(1,1,0,0,2,'a'),'entm':(1,1,0,0,5,'a'),'mavq':(1,1,0,0,9,'a'),'mcred':(1,1,0,0,1,'a'),
 'nx':(2,1,0,3,276,'f'),'ny':(1,1,0,20,175,'f'),'vy':(1,1,1,-8,9,'f'),'face':(1,1,0,0,1,'f'),'ngr':(1,1,0,0,1,'f'),'nfr':(1,1,0,0,9,'f'),'dwn':(1,1,0,0,125,'f'),'hp':(1,1,0,0,'NVIDA','a'),'arm':(1,1,0,0,2,'a'),'bal':(1,1,0,0,90,'a'),'pis':(1,1,0,0,99,'a'),
 'cad':(1,1,0,0,15,'f'),'inv':(1,1,0,0,40,'f'),'bfl':(1,1,0,0,11,'f'),'jbuf':(1,1,0,0,5,'f'),'gon':(1,1,0,0,1,'f'),'gdir':(1,1,0,0,1,'f'),'gmode':(1,1,0,0,5,'f'),'ghp':(1,1,1,-3,5,'f'),'gcl':(1,1,0,0,4,'f'),'gst':(1,1,0,0,45,'f'),'gtr':(1,1,0,0,1,'f'),
 'gx':(2,1,1,-60,340,'g'),'gy':(1,1,0,20,149,'g'),'blf':(1,4,0,0,40,'f'),'mcen':(1,1,0,0,14,'f'),'muc':(1,1,0,0,6,'f'),'sper':(1,1,0,0,5,'f'),'ccol':(1,4,0,0,37,'f'),'cfil':(1,4,0,0,156,'f'),
 'spd':(1,1,0,0,80,'d'),'px':(1,1,1,-64,64,'d'),'seg':(1,1,0,0,47,'a'),'parada':(1,1,0,0,23,'d'),'nit':(1,1,0,0,64,'d'),'pol':(1,1,0,0,1,'d'),'obj_t':(1,1,0,0,5,'d'),'pst':(1,1,0,0,5,'d'),'dis':(1,1,0,0,5,'d'),'pte':(1,1,0,0,4,'d'),'rob':(1,1,0,0,60,'d')}
P2=['nx','ny','vy','face','hero','ngr','nfr','act','btnp','b0','b0p','dwn','hp','arm','bal','pis','cad','inv','bfl','jbuf']     # tambien en p2blk
G2=['gx','gy','gdir','gon','gmode','gfr','gst','ghp','gcad','gcl','gli','gld','grf','gve','gtr']                                 # tambien en g2blk
# datos que viven entre el codigo y se cambian a proposito (lo demas que se escriba alli es un fallo)
CAMBIAN={'imok','guiones'}
# etiquetas que se leen a proposito mas alla de sus datos (el ruido de la bateria son los bytes de la pagina)
CORRIDO={'mpag0'}
# rutinas que cambian a proposito los datos residentes de un segmento: las cabezas de los enemigos (render.s)
ESCRIBANO={(n,z) for n in ('cabeza','cabpon') for z in ('SPRLC','ESPEJOS','COMBATE')}
# rutinas que guardan memoria entera y la devuelven, haya lo que haya: volver a leer la lamina de la portada (relee.s)
COPIA={'relee'}
# etiquetas en las que se deja de vigilar el dibujo hasta el siguiente fotograma: se pinta donde haga falta
TRANS='newgame title title2 portada start cocheentra pieentra escpon loadscene footenter driveinit chgscn mrecar atiende creditos caught negro cierra fscene llegada setup hudclr'.split()
# sitios que esperan a que se pulse algo o llevan su propio bucle: (clase, segundos que se le dejan, como se sale: e ESC, b boton, n nada, solo)
ESPERA={'pausa':('pausa',3,'eb'),'playtrack':('musica',4,'b '),'armeria':('armeria',9,'e'),'taller':('taller',6,''),'baile':('baile',12,'e'),'creditos':('creditos',8,'be'),'mrecar':('repetir',6,'')}
def lee(f):
    D={}
    for l in open(f):
        k,_,r=l.rstrip('\n').partition('\t'); D.setdefault(k,[]).append({a:b.strip('"') for a,b in re.findall(r'(\w+)=("[^"]*"|[^,]*)',r)})
    return D
def modulo(root,n):      # un modulo de tools/ del arbol que se prueba, no de otro
    p=root+'/tools'; sys.path.insert(0,p); s=sys.modules.pop(n,None)
    try: return importlib.import_module(n)
    finally: sys.path.remove(p)
def genera(root,out,lims={}):
    D=lee(root+'/build/main.dbg'); T=modulo(root,'turnos'); TR=modulo(root,'trozos').TROZOS; o=[]; R=lambda n: open(f'{root}/build/{n}','rb').read()
    BANCO={f+'.bin':b for _,b,_,f in TR}; TUR={'PIE':1,'AUXPIE':1,'ZPPIE':1,'COCHE':2,'AUXCOCHE':2,'ZPCOCHE':2,'PORTADA':3,'ZPTIT':3}
    seg={}; ids={}
    for s in D['seg']:
        z=int(s['size'],16); b=os.path.basename(s.get('oname',''))
        if not z: continue
        n=s['name']; tu=0 if b=='lc.bin' or n.startswith('TABL') else 3 if n=='AUXINI' else TUR.get(T.GRUPO.get(n),0); q=dict(id=len(seg)+1,n=n,a=int(s['start'],16),z=z,b=b,off=int(s.get('ooffs',0)),banco=BANCO.get(b,0),turno=tu); seg[s['id']]=q; ids[q['id']]=q
        o.append(f"S {q['id']} {n} {q['banco']} {tu} {q['a']:x} {q['a']+z:x} {int(bool(b))}")
    span={s['id']:(s['seg'],int(s['start']),int(s['size'])) for s in D['span']}; fich={f['id']:f['name'] for f in D['file']}; src={}
    def fuente(f,n):
        if f not in src: p=fich[f]; src[f]=open(p if p[0]=='/' else root+'/'+p,encoding='latin1').read().split('\n')
        return re.sub(r'\s*;.*','',src[f][n-1]).strip()
    lab=[(s['name'],int(s['val'],16),seg.get(s.get('seg'))) for s in D['sym'] if s.get('type')=='lab' and 'seg' in s and s['name'][0]!='@' and not s['name'].startswith('LOCAL')]; lab=[x for x in lab if x[2]]
    equ={s['name']:int(s['val'],16) for s in D['sym'] if s.get('type')=='equ' and 'val' in s}
    A={n:v for n,v,s in lab}; SG={n:s for n,v,s in lab}
    for n,v in equ.items(): A.setdefault(n,v)
    PORN={}
    for n,v,s in lab: PORN.setdefault(n,[]).append((s,v))
    corte={}
    for n,v,s in lab: corte.setdefault(s['id'],set()).add(v)
    corte={k:sorted(v) for k,v in corte.items()}
    def ext(v,s): c=corte.get(s['id'],[]); return max([x for x in c if x<=v] or [s['a']]),min([x for x in c if x>v] or [s['a']+s['z']])-1
    # instrucciones
    ins={}; tipo={}; sitio=[]; CR={}
    def crudo(b): return CR[b] if b in CR else CR.setdefault(b,R(b))
    PARAM={x.lower() for f in fich.values() for m in re.findall(r'(?mi)^\s*\.macro\s+\w+[ \t]+([^;\n]*)',open(f if os.path.isabs(f) else root+'/'+f,errors='replace').read()) for x in re.split(r'[,\s]+',m) if x}-MN
    for l in D['line']:
        for q in (l.get('span') or '').split('+'):
            if not q or span[q][0] not in seg: continue
            g,a,z=span[q]; s=seg[g]
            if not s['b']: continue
            t=fuente(l['file'],int(l['line'])); y=re.sub(r'^(@?\w+|\.ident\(.*?\)\)|):(?![=:])\s*','',t).strip(); m=re.match(r'\.?\w+',y); tok=m.group(0).lower() if m else ''; k=(s['id'],s['a']+a)
            if tok in MN and z<=3: ins[k]=(z,f"{os.path.basename(fich[l['file']])}:{l['line']}",y)
            elif z==1 and re.match(r'\.byte\s+\$(2C|24)$',y,re.I): ins[k]=(3 if '2C' in y.upper() else 2,f"{os.path.basename(fich[l['file']])}:{l['line']}",y)      # BIT que salta la instruccion siguiente
            elif tok in PARAM and z==largo(crudo(s['b'])[a+s['off']]): ins[k]=(z,f"{os.path.basename(fich[l['file']])}:{l['line']}",y)     # la instruccion es un parametro de la macro
            elif tok=='res' and s['turno'] or tok=='.res' and s['turno'] in (1,2): sitio.append((s['id'],s['a']+a,z))
            elif tok in LARGAS: tipo[k]=(z,f"{os.path.basename(fich[l['file']])}:{l['line']}",y)
    for (i,a),(z,w,y) in tipo.items():       # rama corta, o la contraria y un jmp
        if (i,a) not in ins: ins[i,a]=(2,w,y)
        if z==5 and (i,a+2) not in ins: ins[i,a+2]=(3,w,y)
    byte=lambda s,a: R_[s['b']][a-s['a']+s['off']]; R_={s['b']:R(s['b']) for s in seg.values() if s['b']}
    oper={}
    for (i,a),(z,w,y) in ins.items():
        for k in range(1,z): oper[i,a+k]=a
    smc=[]; sus=[]
    for (i,a),(z,w,y) in sorted(ins.items()):
        s=ids[i]; o.append(f'I {i} {a:x} {w} | {y}'); op=byte(s,a); v=byte(s,a+1)|byte(s,a+2)<<8 if z==3 else None
        if z!=3: 
            if op in (0x91,0x92): o.append(f'Z {i} {a:x}')
            continue
        cand=[q for q in ids.values() if q['a']<=v<q['a']+q['z'] and q['turno'] in (0,s['turno']) and (v>=0xC000 or v<0x200 or q['n']=='BSS' or q['banco']==s['banco'] or s['a']>=0xC000)]
        nom=[x for x in re.findall(r'(?<![\w$])[A-Za-z_]\w*',y.split(None,1)[1].split(',')[0]) if x in PORN or x in equ][:1] if ' ' in y else []
        kind=4 if op in ABSX else 8 if op in ABSY else 16 if op==0x7C else 0
        if kind and not 0xC000<=v<0xC100 and cand:
            q,w0=min(((x,y) for n2 in nom[:1] for x,y in PORN.get(n2,()) if abs(y-v)<=256),key=lambda t: abs(t[1]-v),default=(None,0))
            if q is None and nom: continue
            if q is None and re.match(r'\S+\s+(a:)?[$\d]',y): continue            # una direccion escrita a mano no dice que tabla es
            q=q or cand[0]; l,h=ext(w0 or v,q)
            if v>h: l,h=ext(v,q)            # etiqueta+$100: ya es la tabla siguiente
            if q['b'] and not CORRIDO&set(nom): o.append(f'X {i} {a:x} {kind} {l:x} {h:x}')       # las variables van en grupos que se recorren juntos: ahi el limite no lo dice la etiqueta
            if op in (0x9D,0x99,0x9E,0xFE,0xDE) and nom and q['b']:
                sus.append((w,y,'tabla que se escribe dentro del codigo: '+nom[0]))
                if nom[0] in CAMBIAN: o.append(f"W {q['id']} {l:x} {h:x}")
        if op in STABS and not 0xC000<=v<0xD000:
            for q in cand:
                if not q['b']: continue
                if (q['id'],v) in oper or (q['id'],v) in ins or v>=0xFFFA: smc.append((v,w,y))
                else: sus.append((w,y,f'escribe ${v:04X}, que no es de ninguna instruccion: {nom}'))
                if (q['id'],v) in oper or (q['id'],v) in ins or v>=0xFFFA or nom and nom[0] in CAMBIAN: o.append(f"W {q['id']} {v:x} {v:x}")
    for i,a,z in sitio: o.append(f'W {i} {a:x} {a+z-1:x} 2')        # sitio reservado dentro de un turno: lo rellena el
    for n,v,s in lab: o.append(f"L {s['id']} {v:x} {n}")
    for n,v in equ.items():
        if re.fullmatch(r'\w{1,30}',n) and 0<=v<65536: o.append(f'E {n} {v}')
    # almacen y trozos
    ran=[int(x,16) for x in re.search(r'define RANURAS (.*)',open(root+'/src/ranuras.inc').read()).group(1).replace('$','').split(',')]
    sitio_=lambda v: (0x20000 if v&2 else 0x21000) if v&1 else ((v&0xFC)<<8)+(0 if v&2 else 0x10000)       # como tools/almacen.py: bit 0, banco 1 de la tarjeta; bit 1, en la principal
    alm=[(sitio_(v),sitio_(v)+4096,f'almacen {v:02X}') for v in ran]+([(0x10100+(equ['PMINI']<<8),0x10100+(equ['PMINI']<<8)+equ['MINI'],'ranura menuda del almacen')] if 'PMINI' in equ else [])
    for a,b,_ in alm: o.append(f'R {a:x} {b:x}')
    # lo que deja puesto el cargador; lo demas esta sin escribir
    alta=0x10000 if any(s_['n']=='LCALTA' for s_ in seg.values()) else 0xF900
    for a,b in [(0x4000,0x6000),(0x6000,0x6000+len(R('nucleo.bin'))),(0xD000,alta),*((a,b) for a,b,_ in alm if b-a==4096)]: o.append(f'Y {a:x} {b:x}')
    esp=os.path.exists(root+'/build/espejos.txt') and int(open(root+'/build/espejos.txt').read().split('=')[1],16)
    fin=0x6000+len(R('main.bin')); base=(fin+255)&~255; trz=b''
    for i,(n,b,a,f) in enumerate(TR):
        d=R(f+'.bin')
        if a is None: d=d[base-fin:]; a=base
        elif a==1: a=esp
        o.append(f'T {i} {n} {b} {a:x} {len(trz):x} {len(d):x}'); trz+=d
    open(out+'/masivas.trz','wb').write(trz); o.append(f'E BASETURNO {base}')
    # de quien es cada zona (docs/MEMORIA.md): 0 libre de escribir, 1 codigo, 2 almacen, 3 fijo mientras se juega, 4 no es de nadie, 5 pantalla, 6 fondo de la escena, 7 solo las descargas, 8 pila
    P,C,V=2,4,8; Q=lambda m,a,b,c,n: o.append(f'Q {m} {a:x} {b:x} {c} {n}'); eq=lambda n,d: equ.get(n,d); byn={s['n']:s for s in seg.values()}; N=lambda a,b: o.append(f'N {a:x} {b:x}')
    Q(P|C|V,0,0x22000,4,'sin dueno')
    for s in seg.values():
        if s['n'].startswith('Z') and s['a']<0x100: Q({0:P|C|V,1:P|V,2:C,3:V}[s['turno']],s['a'],s['a']+s['z'],0,s['n'])
    Q(P|C|V,0x100,0x200,8,'pila'); Q(P|C|V,0x3F4,0x3F5,0,'vector de reset')
    Q(P|V,0x800,0x1A00,3,'tablas de a pie'); Q(C,0x800,0x1A00,0,'tablas del coche'); s=byn['BSS']; Q(P|C|V,s['a'],s['a']+s['z'],0,'BSS'); Q(P|C|V,0x2000,0x6000,5,'pantalla')
    Q(P|V,0xB800,0xC000,3,'dibujos del combate'); Q(C,0xB800,0xC000,0,'codigo generado'); Q(P|V,0xF900,0xFF00,3,'tablas de a pie (tarjeta)'); Q(C,0xF900,0xFF00,0,'tablas del coche (tarjeta)'); Q(P|C|V,0xFFFA,0x10000,3,'vectores')
    if 'PPLC' in equ: Q(P|C,0x10000,0x10200,2,'cargador de disco (pila y pagina cero auxiliares)'); Q(V,0x10000,0x10200,0,'cargador de disco'); Q(P|C|V,0x10000+equ['PPLC'],0x10002+equ['PPLC'],7,'puntero de las descargas')
    else: Q(P|C|V,0x10006,0x10008,7,'puntero de las descargas')
    if 'HFI' in equ: Q(P|V,equ['HFI'],equ['HFI']+40,0,'por donde se entra al reponer el fondo')
    Q(P|V,0x10200,0x10800,3,'trabajo del compositor'); Q(C,0x10200,0x10800,0,'rellenos del coche'); 
    x=0x10000+eq('cguarda',0xA00); Q(P,x,x+192,0,'debajo de las cajas'); x=0x10000+eq('UBUF',0xB00); Q(P|C|V,x,x+256,7,'pagina de paso'); x=0x10000+eq('afon',0xC00); Q(P|V,x,x+0x3C1,0,'reponer el fondo (se cambia a si mismo)')
    # carretera viva: cielo por columnas en la auxiliar y dibujo de los coches en las paginas de texto; si alguna coincide con otra cosa que haya que guardar, manda la otra (y sale el fallo)
    if 'SKC' in equ: x=0x10000+equ['SKC']; Q(C,x,x+0x3FF,0,'cielo por columnas'); N(x,x+0x400)
    if equ.get('pcdraw',0xD000)<0x400: x=equ['pcdraw']; Q(C,x,0x3F0,0,'dibujo del coche'); Q(C,0x400,0x800,0,'dibujo del coche'); N(x,0x3F0); N(0x400,0x800)
    if 'MVENT' in equ: x=0x10000+equ['MVENT']; Q(P|C|V,x,x+256,3,'guion de la mision')
    Q(P,0x12000,0x13900,6,'fondo de la escena'); Q(C|V,0x12000,0x13900,3,'cielo y rellenos'); 'SKC' in equ and Q(C,0x12000,0x13900,0,'horizonte que cambia'); 
    x=equ.get('afon2',0xDC00)
    if x>=0xD000: Q(P|V,0x20000,0x20FC1,3,'tablas de a pie (banco 1)'); Q(P|V,0x20000|x-0xD000,0x20FC1,0,'reponer el fondo (se cambia a si mismo)')
    else: Q(P|V,0x10000+x,0x10000+x+0x3C1,0,'reponer el fondo (se cambia a si mismo)'); Q(C,0x10000+x,(0x10000+x+0xFFF)&~0xFFF,0,'libre al volante'); N(0x10000+x,(0x10000+x+0xFFF)&~0xFFF)
    for s in seg.values():      # variables de un solo turno y sitio que se rehace al bajarse del coche
        if s['b'] or s['n'][0]=='Z' or s['n'] in ('BSS','TABLAS','TABLC'): continue
        fijo=s['n']=='ESPEJOS'; Q({0:P|C|V,1:P|V,2:C,3:V}[s['turno']],s['a'],s['a']+s['z'],3 if fijo else 0,s['n']); N(s['a'],s['a']+s['z'])
    for s in seg.values():
        if s['b']: a=s['banco']<<16|s['a']; Q({0:P|C|V,1:P|V,2:C,3:V}[s['turno']],a,a+s['z'],1,s['n']); s['n'] in ('MUNDO1','MUNDO2') and not any(f+'.bin'==s['b'] for _,_,_,f in TR) and Q(V,a,a+s['z'],0,s['n'])      # (los pone la portada, la primera vez)
    for a,b,n in alm: Q(P|C|V,a,b,2,n); b-a<4096 and Q(V,a,b,0,n)
    if 'PPLC' in equ: [Q(V,a,b,0,'lo pone en su sitio la portada') for a,b in ((0x200,0x800),(0x10000,0x10200),(0x10900,0x10B00),(0x10000+max(q['a']+q['z'] for q in seg.values() if q['banco'] and q['turno']==1),0x16000))]
    hasta=lambda n: min([v_ for n_,v_,s_ in lab if s_ is SG[n] and v_>A[n] and '@' not in n_] or [A[n]+256])
    if equ.get('pcdraw',0)>=0xD000:       # el dibujo del coche ocupa un trozo de lo que reside siempre: guardlc lo guarda en la auxiliar y devuelc lo devuelve
        x,f=equ['pcdraw'],equ['PCFIN']; o.append(f'J {x:x} {f:x}'); Q(C,x,f,0,'dibujo del coche'); q=[(0x10000+equ['SOMB'],min(f-x,0x500)),(0x10000+equ['SOMC'],f-x-0x500)]
        o.append(f"M {A['devuelc']:x} {hasta('devuelc'):x} {x:x} {f:x}")
        for y,z in q:
            if z>0: Q(C,y,y+z,3,'lo que tapa el dibujo del coche'); o.append(f"M {A['guardlc']:x} {hasta('guardlc'):x} {y:x} {y+z:x}")
    donde={**{q['n']:(q['a'],q['a']+q['z']) for q in seg.values()},**{n:(a,0xC000 if a==0xB800 else a+len(R(f+'.bin'))) for n,b,a,f in TR if a and a>1 and not b}}       # (detras de los dibujos del combate van sus espejos)
    for n,z in sorted(ESCRIBANO):
        if n in SG and z in donde: o.append(f"M {A[n]:x} {hasta(n):x} {donde[z][0]:x} {donde[z][1]:x}")
    for n in COPIA&set(SG): o.append(f'U {A[n]:x} {hasta(n):x}')
    zt=[s['a'] for s in seg.values() if s['a']<0x100 and s['turno'] in (1,2)]; o.append(f'E ZPT {min(zt) if zt else 0x94}'); o.append(f"E WBFIN {equ.get('WB1',0x14A)+74}")
    for a,b in [*modulo(root,'sin_iniciar').VALE,*(('-',n) for n in modulo(root,'sombra').INOCUAS),*(('-',n) for n,v,s in lab if 'vec' in A and A['vec']<=v<A['vec']+11 and v<256)]: o.append(f'O {a} {b}')
    # limites de las variables
    E=collections.defaultdict(int,equ); E['n_scn']=33 if 'escd' in A else 4; E['n_ops']=1+max([v for n,v in equ.items() if re.fullmatch(r'O[A-Z]{2,8}',n) and v<32 and n!='OESPERA'] or [31])
    usa=set(re.findall(r'(?<![\w@])[A-Za-z_]\w*(?!\w*:)',' '.join(re.sub(r';.*','',open(root+'/src/'+f,encoding='latin1').read()) for f in os.listdir(root+'/src') if f.endswith(('.s','.inc')))))
    falta=[]; tope=lambda x: int(eval(x,{},E)) if isinstance(x,str) else x
    for n,(w,c,sg,lo,hi,when) in LIM.items():
        if n in lims: lo,hi=lims[n]
        if n not in A: falta.append(n); continue
        if n not in usa: continue         # declarada y sin usar
        o.append(f'V {n} {A[n]:x} {w} {c} {sg} {lo} {tope(hi)} {when}')
        if n in P2 and 'p2blk' in A: o.append(f"V {n}(2) {A['p2blk']+A[n]-A['p1blk']:x} {w} {c} {sg} {lo} {tope(hi)} 2")
        if n in G2 and 'g2blk' in A: o.append(f"V {n}(g2) {A['g2blk']+A[n]-A['gblk']:x} {w} {c} {sg} {lo} {tope(hi)} {'h' if when=='g' else when}")
    if 'g2blk' in A: o.append(f"E GON2 {A['g2blk']+A['gon']-A['gblk']}")
    for n in TRANS:
        if n in SG: o.append(f'D {n}')
    for n,(q,seg_,sal) in ESPERA.items():
        if n in SG: o.append(f'B {n} {q} {seg_} {sal or "n"}')
    # la ciudad y las misiones, para el jugador automatico
    if 'escd' in A:
        fi={v['n']:v['ficha'] for v in json.load(open(root+'/build/escenas.json')).values()}
        for n in sorted(fi): o.append(f'G {n} '+' '.join(map(str,fi[n])))
        t=open(root+'/build/ciudad.inc').read(); o.append('H '+' '.join(str(int(x,16)) for x in re.findall(r'\$([0-9A-F]{2})',t[t.index('cochx:'):])[:33]))
    ini=partidas(root,A,o) if 'fotoa' in A and 'estado' in A else 0
    allsrc=' '.join(open(root+'/src/'+f,encoding='latin1').read() for f in os.listdir(root+'/src') if f.endswith('.s') and f not in ('boot.s','tape.s','graba.s'))
    ks=sorted({ord(c) for c in re.findall(r"#'(.)'",allsrc)}|{ord(c.lower()) for c in re.findall(r"#'([A-Z])'",allsrc)}|{27,9,127}); o.append('K '+' '.join('%x'%k for k in ks))
    falta+=[n for n in 'fmain main swap frestore restore trozo newgame hudpie hudline mbuf fontd msgya sfx oimg tabm ahtab afon mvtoca'.split() if n not in A and n!='mvtoca']
    open(out+'/masivas.map','w').write('\n'.join(o)+'\n')
    return dict(ins=ins,ids=ids,smc=smc,sus=sus,falta=falta,lab=sorted((v,n,s['id']) for n,v,s in lab),ini=ini,A=A,equ=equ)
def partidas(root,A,o):      # como queda la partida al empezar cada mision (tools/partida.py y tools/pruebas_mision.py), en escrituras de memoria
    aqui=os.getcwd(); os.chdir(root)
    try:
        p=modulo(root,'pruebas_mision'); pa=sys.modules['partida']; b=pa.guion(); n=0
        class Apunta:
            def __init__(s): s.L=A; s.r=[]
            def po(s,x,v): s.r.append((A[x] if isinstance(x,str) else x,v&255))
        for k in range(b.nm+b.ne):
            for dec in (0,1):
                g=Apunta(); pa.foto(g,b.ini[k],k=k,**p.fotografia(k,dec)); o.append(f'F {k} '+' '.join(f'{a:x}={v:x}' for a,v in g.r)); n+=1
        return n
    finally: os.chdir(aqui)
def cerca(info,k):
    i,a=k; b=[x for x in info['lab'] if x[2]==i and x[0]<=a]; return f'{b[-1][1]}+{a-b[-1][0]}' if b and b[-1][0]!=a else b[-1][1] if b else hex(a)
