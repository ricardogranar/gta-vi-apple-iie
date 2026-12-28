# Conductor automatico para las pruebas: mira lo mismo que un jugador (coches, vallas, patrullas) y esquiva.
def sg(v): return v-256*(v>127)
def piloto(g,vmax=99,busca=None,turbo=False,lejos=110):
    "un fotograma: esquiva y acelera hasta vmax. busca = ranura a la que hay que ir (pancartas, embestir, saltar)"
    ok,ty,oz,ox,pb=(g.pk(n,8) for n in ('ok','otyp','oz','ox','pbaj')); px=g.sg('px'); hw=g.pk(0xD30+74); lim=g.pk('pxl')-4; mal=[]; meta=0
    for i in (4,7):
        if ok[i]!=3: continue
        u=sg(ox[i])*hw/64
        if i==busca or (ty[i]==5 and busca is None): meta=u; continue
        if ty[i]==5: continue
        if oz[i]<(170 if ty[i]==4 else lejos) and pb[i]<14: mal.append((u,38 if ty[i]==4 else 29))
    c=[t for t in range(-lim,lim+1,3) if all(abs(t-u)>m for u,m in mal)] or [max(range(-lim,lim+1,3),key=lambda t:min(abs(t-u) for u,_ in mal))]
    t=min(c,key=lambda t:abs(t-meta)*.6+abs(t-px))
    s=g.pk('spd'); g.joy(255 if px<t-3 else 0 if px>t+3 else 127,0 if s<vmax else 255 if s>vmax+4 else 127)
    if turbo is not None: g.c(f'btn 0 {int(turbo and g.pk("nit")>6)}')
    g.fl(1)
