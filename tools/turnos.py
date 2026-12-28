#!/usr/bin/env python3
"""Comprueba que nadie nombre algo de un turno que puede no estar en memoria. Se ejecuta en cada tools/build.sh.

Lee build/main.dbg (ca65 -g, ld65 --dbgfile): cada etiqueta trae las lineas que la nombran y cada linea los segmentos
en los que ha generado codigo. Reglas:
  - El nucleo (CODE, LC, LCALTA, VECT) no puede nombrar nada de los grupos PIE ni COCHE. La portada si puede con lo de a pie: lo trae
    antes de nada (portada.s), y otra vez despues de grabar.
  - PIE y COCHE no pueden nombrarse entre si, ni nombrar nada de la portada (TITLE y GRABA se pierden al jugar).
  - Desde la memoria auxiliar no se puede saltar a la principal del turno (con RAMRD activo no se ve): AUXPIE no nombra
    PIE ni AUXCOCHE a COCHE. Si solo es una direccion de datos, se marca la linea.
  - La pagina cero de un turno (ZPPIE, ZPCOCHE) solo la nombra ese turno; la portada puede usar la de a pie como trabajo.
  - Por lo mismo, AUXPIE y AUXCOCHE tampoco pueden saltar al nucleo ni leer sus tablas o las variables de BSS: verian lo que
    haya en esa direccion de la auxiliar. Escribir (sta, stx, sty, stz) y tomar una direccion (#<, #>) si se puede.
  - Y al reves: desde la memoria principal no se lee ni se salta a lo que vive en AUXPIE o AUXCOCHE; solo se toma su direccion
    (#<, #>, .addr) para la puerta que lo llama con la auxiliar conectada.
  - PUERTAS (src/turnos.s) puede nombrar todo: es quien trae los turnos.
  - Una linea con el comentario "; turno:ok" queda exenta (ponla solo si has comprobado que el turno esta puesto).
Uso: tools/turnos.py [fichero.dbg]      Sale con 1 si hay alguna referencia prohibida.
"""
import re, sys
GRUPO = {'PIE': 'PIE', 'BSSPIE': 'PIE', 'BSSCOCHE': 'COCHE', 'SPRLC': 'PIE', 'ESPEJOS': 'PIE', 'AUXPIE': 'AUXPIE', 'AUXD': 'AUXPIE', 'COCHE': 'COCHE', 'COCHELC': 'COCHE', 'AUXCOCHE': 'AUXCOCHE',
         'TITLE': 'PORTADA', 'GRABA': 'PORTADA', 'GRABV': 'PORTADA', 'PUERTAS': 'PUERTAS', 'ZPPIE': 'ZPPIE', 'ZPCOCHE': 'ZPCOCHE',
         'TONO': 'PORTADA', 'ZPTIT': 'ZPTIT'}       # el resto (CODE, LC, LCALTA, VECT, BSS...): NUCLEO
PUEDE = {'NUCLEO': set(), 'PORTADA': {'PORTADA', 'ZPPIE', 'ZPTIT', 'PIE', 'AUXPIE'}, 'PIE': {'PIE', 'AUXPIE', 'ZPPIE'}, 'AUXPIE': {'AUXPIE', 'ZPPIE'}, 'COCHE': {'COCHE', 'AUXCOCHE', 'ZPCOCHE'}, 'AUXCOCHE': {'AUXCOCHE', 'ZPCOCHE'},
         'PUERTAS': {'PIE', 'AUXPIE', 'COCHE', 'AUXCOCHE', 'PORTADA'}}
RESIDE = {'SPRLC', 'ESPEJOS', 'COCHELC'}                     # en la tarjeta de lenguaje: se ven tambien con RAMRD activo
PRINCIPAL = {'CODE', 'PUERTAS', 'BSS', 'BSSPIE', 'BSSCOCHE', 'TABLAS'}      # no se ven con RAMRD activo; TITLE, GRABA, PIE y COCHE ya estan prohibidos
DESDE_NUCLEO = {'title', 'newgame', 'grabar', 'tmenu', 'tkey', 'compon'}   # la portada, que el nucleo si llama (solo con ella puesta), y el compositor (escena, en la tarjeta, que solo llama mundo.s)

def lee(f):
    D = {}
    for l in open(f):
        k, _, r = l.rstrip('\n').partition('\t')
        D.setdefault(k, []).append({a: b.strip('"') for a, b in re.findall(r'(\w+)=("[^"]*"|[^,]*)', r)})
    return D

def repasa(f):
    D = lee(f); seg = {s['id']: s['name'] for s in D['seg']}; tram = {s['id']: seg[s['seg']] for s in D['span']}
    fich = {x['id']: x['name'] for x in D['file']}; lin = {x['id']: x for x in D['line']}
    texto = {}
    def fuente(x):
        n = fich[x['file']]
        if n not in texto: texto[n] = open(n, encoding='utf-8', errors='replace').read().split('\n')
        return texto[n][int(x['line']) - 1]
    alias = {}                                               # "nombre=etiqueta+n": la linea no genera codigo
    for s in D['sym']:
        if s.get('type') == 'equ':
            for d in s.get('def', '').split('+'): alias.setdefault(d, []).append(s)
    mal = []; n = 0
    def mira(nombre, gs, sg, refs, visto=()):
        nonlocal n
        for r in refs:
            if not r: continue
            x = lin[r]; desde = {tram[t] for t in x.get('span', '').split('+') if t}
            if not desde:
                for e in alias.get(r, ()):
                    if e['id'] not in visto and e.get('ref'): mira(e['name'] + ' (=' + nombre + ')', gs, sg, e['ref'].split('+'), visto + (e['id'],))
                continue
            for d in desde:
                n += 1; g = GRUPO.get(d, 'NUCLEO')
                if gs in PUEDE[g] or g == gs or (sg in RESIDE and g == 'AUX' + gs) or (g == 'NUCLEO' and nombre in DESDE_NUCLEO) or 'turno:ok' in fuente(x): continue
                mal.append((fich[x['file']], int(x['line']), d, nombre, sg, fuente(x).strip()[:60]))
    def mira_aux(nombre, sg, refs, visto=()):
        nonlocal n
        for r in refs:
            if not r: continue
            x = lin[r]; desde = {tram[t] for t in x.get('span', '').split('+') if t}
            if not desde:
                for e in alias.get(r, ()):
                    if e['id'] not in visto and e.get('ref'): mira_aux(e['name'] + ' (=' + nombre + ')', sg, e['ref'].split('+'), visto + (e['id'],))
            for d in desde & {'AUXPIE', 'AUXCOCHE'}:
                n += 1; t = fuente(x)
                if not re.search(r'\bst[axyz]\b|#\s*[<>]|turno:ok', t, re.I): mal.append((fich[x['file']], int(x['line']), d, nombre, sg, t.strip()[:60]))
    def mira_pral(nombre, sg, refs):
        nonlocal n
        for r in refs:
            if not r: continue
            x = lin[r]; desde = {tram[t] for t in x.get('span', '').split('+') if t}
            for d in desde - {'AUXPIE', 'AUXCOCHE'} - RESIDE:
                n += 1; t = fuente(x)
                if not re.search(r'(#|\.byte)\s*[<>]|\.addr|\.word|turno:ok', t, re.I): mal.append((fich[x['file']], int(x['line']), d, nombre, sg, t.strip()[:60]))
    for s in D['sym']:
        if s.get('type') != 'lab' or 'seg' not in s: continue
        sg = seg[s['seg']]; gs = GRUPO.get(sg)
        if sg in PRINCIPAL: mira_aux(s['name'], sg, s.get('ref', '').split('+'))
        if sg in ('AUXPIE', 'AUXCOCHE'): mira_pral(s['name'], sg, s.get('ref', '').split('+'))
        if gs and gs != 'PUERTAS': mira(s['name'], gs, sg, s.get('ref', '').split('+'))
    return sorted(set(mal)), n

if __name__ == '__main__':
    mal, n = repasa(sys.argv[1] if len(sys.argv) > 1 else 'build/main.dbg')
    for f, l, d, nom, sg, t in mal: print(f'{f}:{l}: desde {d} se nombra "{nom}", que es de {sg}:  {t}')
    if mal: sys.exit(f'REFERENCIAS ENTRE TURNOS: {len(mal)} prohibidas. Pasa por una puerta de src/turnos.s o cambia el segmento (docs/MEMORIA.md)')
    print(f'  turnos: {n} referencias comprobadas, ninguna prohibida')
