"""Build spatial.html: one full-bleed looping video (media/spatial.mp4, rendered by\ntools/render_spatial.py), plus the homepage ferrofluid tile.
Run from repo root: python3 tools/build.py"""
import math
import shell
N=144
def pts(f):
    return [((f(t))*math.cos(t),(f(t))*math.sin(t)) for t in (2*math.pi*i/N for i in range(N))]
def path(f):
    p=pts(f);n=len(p);d=f"M{p[0][0]:.1f} {p[0][1]:.1f}"
    for i in range(n):
        p0,p1,p2,p3=p[i-1],p[i],p[(i+1)%n],p[(i+2)%n]
        c1=(p1[0]+(p2[0]-p0[0])/6,p1[1]+(p2[1]-p0[1])/6)
        c2=(p2[0]-(p3[0]-p1[0])/6,p2[1]-(p3[1]-p1[1])/6)
        d+=f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d+"Z"
def spike(t,k,ph=0,sh=6):
    x=(t*k/(2*math.pi)+ph)%1
    return max(0,1-abs(x-.5)*2)**sh
S={
 'solid':  lambda t:100+2*math.sin(3*t),
 'solid2': lambda t:100+4*math.sin(3*t+1.5),
 'lava':   lambda t:100+22*math.sin(2*t+.6)+14*math.sin(3*t+2.1)+6*math.sin(5*t),
 'lava2':  lambda t:100+18*math.sin(2*t+2.2)+16*math.sin(3*t+.4)+8*math.sin(4*t+1),
 'ferro':  lambda t:86+56*spike(t,18),
 'ferro2': lambda t:82+74*spike(t,18,.06,8),
 'drip':   lambda t:96+38*max(0,math.cos(t-math.pi/2))**8+6*math.sin(3*t),
 'drip2':  lambda t:94+58*max(0,math.cos(t-math.pi/2))**10+8*math.sin(2*t+1),
}
P={k:path(f) for k,f in S.items()}
SPL='.45 0 .25 1'
def blob(id,seq,times,dur,light,dark,big=False):
    vals=';'.join(P[s] for s in seq)
    spl=';'.join([SPL]*(len(seq)-1))
    hl='<ellipse cx="-38" cy="-48" rx="34" ry="20" fill="url(#hl'+id+')" transform="rotate(-30 -38 -48)"/>'
    return f'''<svg class="blob{' big' if big else ''}" viewBox="-170 -170 340 340" aria-hidden="true">
<defs><radialGradient id="g{id}" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#ffffff"><animate attributeName="stop-color" values="{light}" keyTimes="{times}" dur="{dur}" repeatCount="indefinite"/></stop><stop offset=".55" stop-color="#8e8e93"><animate attributeName="stop-color" values="{dark}" keyTimes="{times}" dur="{dur}" repeatCount="indefinite"/></stop><stop offset="1" stop-color="#0b0b0c"/></radialGradient>
<radialGradient id="q{id}" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="{light.split(';')[0]}"/><stop offset=".55" stop-color="{dark.split(';')[0]}"/><stop offset="1" stop-color="#0b0b0c"/></radialGradient>
<radialGradient id="hl{id}"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>
<path class="still" fill="url(#q{id})" d="{P[seq[0]]}"/><g class="spin"><path fill="url(#g{id})" d="{P[seq[0]]}"><animate attributeName="d" values="{vals}" keyTimes="{times}" calcMode="spline" keySplines="{spl}" dur="{dur}" repeatCount="indefinite"/></path></g>{hl}</svg>'''
shell.page('spatial','DORK Spatial','The next dimension of presence.','''<section class="sv">
<h1 class="vh">DORK Spatial</h1>
<video src="media/spatial.mp4" poster="media/spatial.jpg" autoplay muted loop playsinline preload="auto" aria-hidden="true"></video>
<img src="media/spatial.jpg" alt="" aria-hidden="true">
</section>''',css=('products',),body='ether')

# homepage tile: one ferrofluid frame, turned by CSS
TILE=f'''<svg class="ferro" viewBox="-170 -170 340 340" aria-hidden="true"><defs><radialGradient id="gt" cx="38%" cy="32%" r="75%"><stop offset="0" stop-color="#d1d1d6"/><stop offset=".55" stop-color="#48484a"/><stop offset="1" stop-color="#0b0b0c"/></radialGradient><radialGradient id="ht"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><path fill="url(#gt)" d="{P['ferro']}"/><ellipse cx="-30" cy="-38" rx="30" ry="17" fill="url(#ht)" transform="rotate(-30 -30 -38)"/></svg>'''
