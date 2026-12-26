# Renderiza el audio exacto del $C030 del bucle del estribillo (64 corcheas,
# 126 BPM) simulando el motor de src/foot.s: fasores p1/p2, envolventes
# env1/env2 de 48 pasos, tone de 189 iteraciones de 80 ciclos (muestra de
# 80 ciclos, con el camino sin cambio de bit igualado a 80 quitando un nop)
# y kick/snare en la primera subdivision de las corcheas mst&3==0 y ==2.
# Uso: python3 tools/render_intro.py  ->  build/revision/intro-melodia.wav
import sys, wave
sys.path.insert(0, 'tools')
import music

CLK = 1015625
SR = 44100
AMP = 12000
OUT = 'build/revision/intro-melodia.wav'

lead, bass, notes = music.data()
inc = [0] + [round(music.hz(x) * 65536 * music.CY / CLK) for x in notes[1:]]
idx = {n: i for i, n in enumerate(notes)}
ENV1 = [max(10, int(112 * .93 ** i)) for i in range(48)]
ENV2 = [max(6, int(80 * .90 ** i)) for i in range(48)]

# Estado inicial de `title`: mst=last=e1=e2=f1=f2=p1=p2=0 (rnd en ceros).
S = dict(cycle=0, last=0, e1=0, e2=0, f1=0, f2=0, p1=0, p2=0, rnd=0)
segs = [(0, 0)]  # (ciclo, bit): desde ese ciclo el $C030 vale bit
rest_lead_ok = []  # por cada corchea con lead '-': b1==0 en sus 16 subdivisiones

def toggle():
    S['last'] ^= 1
    segs.append((S['cycle'], S['last']))

def mstep(mst):
    if idx[lead[mst]]:  # indice 0 = '.': mantener nota y envolvente
        S['f1'] = inc[idx[lead[mst]]]
        S['e1'] = 0
        if S['f1'] == 0:  # '-': fasor a cero -> b1=0 (0 < d1 >= 10): silencio
            S['p1'] = 0
    if idx[bass[mst]]:
        S['f2'] = inc[idx[bass[mst]]]
        S['e2'] = 0
        if S['f2'] == 0:
            S['p2'] = 0

def kick():
    S['cycle'] += 2  # ldy #30
    for _ in range(22):  # y = 30,33,...,93
        y = 30 + 3 * _  # valor de Y al entrar en la iteracion
        S['cycle'] += 4  # bit $C030
        toggle()
        S['cycle'] += 6  # tya, asl, tax
        S['cycle'] += (2 * y - 1) * 5 + 4  # dex/bne: x = 2*y
        S['cycle'] += 6 + 2  # iny x3, cpy #96
        S['cycle'] += 3 if y < 93 else 2  # bcc @a (o caida)
    S['cycle'] += 3  # bra mnext

def snare():
    S['cycle'] += 2  # ldy #150
    for it in range(150):
        S['cycle'] += 6 + 3 + 2  # jsr random; lda rnd; asl
        carry = bool(S['rnd'] & 0x80)
        S['rnd'] = (S['rnd'] << 1) & 0xFF
        if carry:
            S['rnd'] ^= 0x1D
            S['cycle'] += 2  # eor #$1D
        S['cycle'] += 2 if carry else 3  # bcc :+ (tomado si carry == 0)
        S['cycle'] += 3 + 6  # sta rnd; rts
        if S['rnd'] & 0x80:  # bmi :+ tomado (A = nuevo rnd)
            S['cycle'] += 3
        else:
            S['cycle'] += 2  # bmi :+ no tomado
            S['cycle'] += 4  # bit $C030
            toggle()
        S['cycle'] += 2 + 69  # ldx #14; dex/bne x14
        S['cycle'] += 2  # dey
        S['cycle'] += 3 if it < 149 else 2  # bne @a
    S['cycle'] += 3  # bra mnext

def tone(d1, d2):
    for _ in range(189):  # 189 x 80 ciclos = 15120: 126 BPM
        S['p1'] = (S['p1'] + S['f1']) & 0xFFFF
        S['p2'] = (S['p2'] + S['f2']) & 0xFFFF
        b1 = (S['p1'] >> 8) >= d1
        b2 = (S['p2'] >> 8) >= d2
        if lead_rest:
            rest_lead_ok.append(not b1)  # con f1=0 y p1=0, b1 es siempre 0
        S['cycle'] += 80
        if (b1 ^ b2) != S['last']:
            S['last'] = b1 ^ b2
            segs.append((S['cycle'], S['last']))

lead_rest = False
for mst in range(64):
    mstep(mst)
    for sbk in range(16):
        d1 = ENV1[S['e1']]
        if S['e1'] < 47: S['e1'] += 1
        d2 = ENV2[S['e2']]
        if S['e2'] < 47: S['e2'] += 1
        lead_rest = lead[mst] == '-' and sbk < 16
        if sbk == 0 and mst & 3 == 0:
            kick()
        elif sbk == 0 and (mst & 3) == 2:
            snare()
        else:
            tone(d1, d2)
total_cycles = S['cycle']
dur = total_cycles / CLK
print('ciclos totales', total_cycles, 'duracion %.3f s (%.2f BPM: 32 negras)'
      % (dur, 32 * 60 / dur))
print('lead "-" siempre en silencio (b1=0):', all(rest_lead_ok),
      '(%d subdivisiones comprobadas)' % len(rest_lead_ok))

n = int(dur * SR)
data = bytearray()
si = 0
for i in range(n):
    c = i * CLK // SR
    while si + 1 < len(segs) and segs[si + 1][0] <= c:
        si += 1
    data += (AMP if segs[si][1] else -AMP).to_bytes(2, 'little', signed=True)
with wave.open(OUT, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(bytes(data))
print('escrito', OUT, n, 'muestras a', SR, 'Hz')
