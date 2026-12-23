"""Arte do Falcon.cloud: origami. Peças de papel dobrado (facetas claras/escuras pela luz de cima à esquerda),
vincos marcados, fibra do papel, vincos velhos que não foram usados (o defeito do material) e sombra suave
da peça sobre a folha de fundo."""
import colorsys, random

PAPEL = "#efe6d4"; CEU = "#a9c3d6"; ARDOSIA = "#4d6586"; GRAFITE = "#262a36"; LARANJA = "#d9743c"; MOSTARDA = "#e2ad3f"

def tom(hexc, f):
    """f>1 clareia, f<1 escurece (no HLS, mantendo o matiz do papel)."""
    h = hexc.lstrip('#'); r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    l = max(0, min(1, l * f if f < 1 else l + (1 - l) * (f - 1)))
    r, g, b = colorsys.hls_to_rgb(hh, l, s)
    return '#%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))

SOMBRA = {'L': 1.32, 'l': 1.14, 'm': 1.0, 'd': .80, 'D': .62}

def defs(k):
    return f'''<defs>
<filter id="{k}-papel" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">
 <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4" result="g"/>
 <feColorMatrix in="g" type="matrix" values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 .5 -.1" result="gr"/>
 <feTurbulence type="fractalNoise" baseFrequency=".012 .22" numOctaves="2" seed="9" result="f"/>
 <feColorMatrix in="f" type="matrix" values="0 0 0 0 .45  0 0 0 0 .42  0 0 0 0 .38  0 0 0 .2 -.06" result="fib"/>
 <feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="1" seed="2" result="n"/>
 <feDisplacementMap in="SourceGraphic" in2="n" scale="1.6" xChannelSelector="R" yChannelSelector="G" result="d"/>
 <feComposite in="gr" in2="d" operator="in" result="gr2"/>
 <feComposite in="fib" in2="d" operator="in" result="fib2"/>
 <feBlend in="gr2" in2="d" mode="multiply" result="a"/>
 <feBlend in="fib2" in2="a" mode="multiply"/>
</filter>
<filter id="{k}-sombra" x="-20%" y="-20%" width="140%" height="150%">
 <feGaussianBlur in="SourceAlpha" stdDeviation="7"/><feOffset dx="10" dy="16"/>
 <feColorMatrix type="matrix" values="0 0 0 0 .14  0 0 0 0 .16  0 0 0 0 .24  0 0 0 .28 0"/>
 <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
</defs>'''

def P(pts):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

def faceta(pts, cor, t='m', vinco=True):
    c = tom(cor, SOMBRA[t])
    s = f'<polygon points="{P(pts)}" fill="{c}" stroke="{c}" stroke-width=".8" stroke-linejoin="round"/>'
    return s

def vincos(facetas):
    """Desenha as dobras: aresta clara (dobra de montanha) com um fio escuro ao lado (vale)."""
    out = []
    for pts, cor, t in facetas:
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>')
    return ('<g stroke="#fffaf0" stroke-opacity=".38" stroke-width="1.1" stroke-linecap="round">' + "".join(out) + '</g>'
            '<g stroke="#1b1e28" stroke-opacity=".16" stroke-width=".7" transform="translate(.8 .9)">' + "".join(out) + '</g>')

def vinco_velho(a, b, seed=1):
    """Dobra que foi marcada e desfeita: linha fina interrompida, mais clara."""
    r = random.Random(seed)
    segs = []; n = 6
    for i in range(n):
        if r.random() < .3: continue
        t0, t1 = i / n, (i + .8) / n
        segs.append(f'<line x1="{a[0]+(b[0]-a[0])*t0:.1f}" y1="{a[1]+(b[1]-a[1])*t0:.1f}" x2="{a[0]+(b[0]-a[0])*t1:.1f}" y2="{a[1]+(b[1]-a[1])*t1:.1f}"/>')
    return '<g stroke="#ffffff" stroke-opacity=".32" stroke-width="1">' + "".join(segs) + '</g><g stroke="#000" stroke-opacity=".07" stroke-width=".8" transform="translate(1 1)">' + "".join(segs) + '</g>'

def peca(k, facetas, extra="", sombra=True, transform=""):
    """facetas: lista (pontos, cor, tom). Peça inteira com sombra na folha e textura de papel."""
    corpo = "".join(faceta(p, c, t) for p, c, t in facetas)
    f = f' filter="url(#{k}-sombra)"' if sombra else ""
    tr = f' transform="{transform}"' if transform else ""
    return f'<g{tr}><g{f}><g filter="url(#{k}-papel)">{corpo}{extra}</g></g>{vincos(facetas)}</g>'
