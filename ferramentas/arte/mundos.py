"""As 12 ilhas do mapa: cada mundo é uma ilha de papel com o que o mundo ensina construído em cima dela.
Mesma técnica da cena (origami: facetas com luz de cima à esquerda, vincos, fibra, vincos velhos)."""
import math
from origami import *
from cena import ilha, caixa, torre, cupula, passarela, ponte, cabo

def bloco(k, x, y, w, h, cor=PAPEL, p=None, janelas=0):
    f, jan = caixa(k, x, y, w, h, p=p, cor=cor, janelas=janelas)
    return peca(k, f, jan, sombra=False)

def pilha(k, x, y, cores, w=34, h=18):
    """Contêineres empilhados (caixas baixas, cada uma de uma cor)."""
    return "".join(bloco(k, x + (i % 2) * 4, y - i * h, w, h, cor=c, p=w*.4) for i, c in enumerate(cores))

def farol(k, x, y, h=150, r=26):
    """Farol de papel: tronco afunilado com faixas, lanterna de vidro e facho de luz."""
    f = [([(x-r, y), (x, y+6), (x-r*.55, y-h), (x-r*.55-4, y-h)], PAPEL, 'l'),
         ([(x, y+6), (x+r, y), (x+r*.55, y-h), (x, y-h+2)], PAPEL, 'd'),
         ([(x-r*.55, y-h), (x+r*.55, y-h), (x+r*.4, y-h-34), (x-r*.4, y-h-34)], tom(CEU, 1.1), 'L'),
         ([(x-r*.7, y-h-34), (x+r*.7, y-h-34), (x, y-h-62)], LARANJA, 'm'),
         ([(x, y-h-34), (x+r*.7, y-h-34), (x, y-h-62)], LARANJA, 'D')]
    faixas = "".join(f'<path d="M{x-r*(1-.45*t):.1f} {y-h*t:.1f} L{x+r*(1-.45*t):.1f} {y-h*t:.1f} L{x+r*(1-.45*(t+.12)):.1f} {y-h*(t+.12):.1f} L{x-r*(1-.45*(t+.12)):.1f} {y-h*(t+.12):.1f}Z" fill="{LARANJA}" opacity=".9"/>' for t in (.18, .55))
    facho = f'<path d="M{x+6:.1f} {y-h-18:.1f} L{x+150:.1f} {y-h-70:.1f} L{x+150:.1f} {y-h+20:.1f} Z" fill="{MOSTARDA}" opacity=".32"/>'
    return facho + peca(k, f, faixas, sombra=False)

def bandeira(k, x, y, cor, h=70):
    """Mastro com flâmula de papel dobrada ao meio."""
    f = [([(x, y-h), (x+44, y-h+10), (x, y-h+22)], cor, 'l'), ([(x, y-h+22), (x+44, y-h+10), (x+34, y-h+26)], cor, 'D')]
    return f'<path d="M{x} {y} V{y-h-4}" stroke="{GRAFITE}" stroke-width="3"/>' + peca(k, f, sombra=False)

def muralha(k, x, y, w, h=40, cor=PAPEL):
    """Muro com ameias e portão: caixa longa, ameias recortadas e porta escura."""
    f, _ = caixa(k, x, y, w, h, p=14, cor=cor)
    amei = []
    n = int(w // 22)
    for i in range(n):
        ax = x + 3 + i * (w - 6) / n
        amei.append(([(ax, y-h), (ax+10, y-h), (ax+10, y-h-12), (ax, y-h-12)], cor, 'L'))
    porta = f'<path d="M{x+w/2-11:.1f} {y} V{y-22} Q{x+w/2:.1f} {y-34} {x+w/2+11:.1f} {y-22} V{y} Z" fill="{GRAFITE}"/>'
    return peca(k, f + amei, porta, sombra=False)

def moedas(k, x, y, n, r=16, cor=MOSTARDA):
    """Pilha de fichas sextavadas (prismas baixos)."""
    out = []
    for i in range(n):
        yy = y - i * 9
        top = [(x + r*math.cos(a), yy - 9 + r*.42*math.sin(a)) for a in [j*math.pi/3 + math.pi/6 for j in range(6)]]
        frente = [(x - r*math.cos(math.pi/6), yy - 9 + r*.21), (x, yy - 9 + r*.42), (x, yy + r*.42), (x - r*math.cos(math.pi/6), yy + r*.21)]
        lado = [(x, yy - 9 + r*.42), (x + r*math.cos(math.pi/6), yy - 9 + r*.21), (x + r*math.cos(math.pi/6), yy + r*.21), (x, yy + r*.42)]
        out.append(peca(k, [(frente, cor, 'l'), (lado, cor, 'D'), (top, cor, 'L')], sombra=False))
    return "".join(out)

def radar(k, x, y):
    """Torre de observação com prato de radar e ondas."""
    t = torre(k, x, y, 36, 96, antena=False, coroa=False)
    prato = peca(k, [([(x+8, y-118), (x+44, y-140), (x+40, y-108)], tom(CEU, 1.2), 'L'), ([(x+8, y-118), (x+40, y-108), (x+30, y-102)], tom(CEU, 1.2), 'd')], sombra=False)
    haste = f'<path d="M{x+24} {y-100} L{x+30} {y-112}" stroke="{GRAFITE}" stroke-width="3"/>'
    ondas = "".join(f'<path d="M{x+52+i*14:.1f} {y-150-i*8:.1f} q{10+i*4} {14+i*4} {4+i*2} {34+i*10}" fill="none" stroke="{LARANJA}" stroke-width="3" stroke-linecap="round" opacity="{.9-i*.25:.2f}"/>' for i in range(3))
    return t + haste + prato + ondas

def cofre(k, x, y, w=70, h=58):
    """Cofre: caixa ardósia com porta e trinco."""
    f, _ = caixa(k, x, y, w, h, p=24, cor=ARDOSIA)
    porta = (f'<rect x="{x+10}" y="{y-h+10}" width="{w-20}" height="{h-20}" fill="none" stroke="{PAPEL}" stroke-width="2.4" opacity=".75"/>'
             f'<path d="M{x+w/2-10} {y-h/2} h20 M{x+w/2} {y-h/2-10} v20" stroke="{MOSTARDA}" stroke-width="3.4" stroke-linecap="round"/>')
    return peca(k, f, porta, sombra=False)

def pavilhao(k, x, y, w=120, h=58):
    """Salão do conselho: colunas, frontão triangular de papel e degrau."""
    f, _ = caixa(k, x, y, w, 10, p=30, cor=PAPEL)
    col = []
    for i in range(5):
        cx = x + 8 + i * (w - 24) / 4
        col.append(([(cx, y-10), (cx+8, y-10), (cx+8, y-10-h), (cx, y-10-h)], PAPEL, 'l'))
    teto, _ = caixa(k, x - 6, y - 10 - h, w + 12, 10, p=30, cor=ARDOSIA)
    frontao = [([(x-6, y-20-h), (x+w+6, y-20-h), (x+w/2+15, y-20-h-44)], PAPEL, 'L'),
               ([(x+w+6, y-20-h), (x+w+36, y-35-h), (x+w/2+15, y-20-h-44)], PAPEL, 'D')]
    return peca(k, f + col + teto + frontao, sombra=False)

def casa_dividida(k, x, y, w=96, h=120):
    """Responsabilidade compartilhada: um prédio só, metade de baixo do provedor (ardósia) e de cima seu (papel),
    com a linha tracejada que divide."""
    p = w * .45
    fb, _ = caixa(k, x, y, w, h * .5, p=p, cor=ARDOSIA)
    ft, jan = caixa(k, x, y - h * .5, w, h * .5, p=p, cor=PAPEL, janelas=2)
    topo = (x + w/2 + p/2, y - h - p*.25 - w*.5)
    ft += [([(x, y-h), (x+w, y-h), topo], PAPEL, 'm'), ([(x+w, y-h), (x+w+p, y-h-p*.5), topo], PAPEL, 'D')]
    linha = f'<path d="M{x-14} {y-h*.5} H{x+w} L{x+w+p} {y-h*.5-p*.5} H{x+w+p+16}" stroke="{LARANJA}" stroke-width="3" stroke-dasharray="7 5" fill="none"/>'
    return peca(k, fb + ft, jan, sombra=False) + linha

def mini_ilha(k, x, y, s, predios, seed):
    return f'<g transform="translate({x} {y}) scale({s})">{ilha(k, 160, 100, seed, predios)}</g>'

def raio(x, y):
    return f'<path d="M{x} {y} l-10 18 h9 l-6 16 l16 -22 h-9 l6 -12 Z" fill="{LARANJA}" stroke="{tom(LARANJA,.6)}" stroke-width="1"/>'

def mundo(k, n):
    """Desenho da ilha do mundo n (1..12). viewBox 0 0 400 390; ilha centrada em (200, 214)."""
    W, Hh = 300, 150
    if n == 1:
        p = [casa_dividida(k, -76, -4, 92, 104), torre(k, 54, -10, 34, 70, antena=False)]
    elif n == 2:
        p = [bloco(k, -116, -2, 70, 66, cor=ARDOSIA, janelas=0), pilha(k, -8, -6, [LARANJA, MOSTARDA, tom(CEU, .9)]),
             torre(k, 68, -14, 24, 74, antena=False, vidro=False), raio(96, -116)]
    elif n == 3:
        p = [cupula(k, -60, -4, 50), bloco(k, 10, -6, 52, 16, cor=ARDOSIA) + bloco(k, 10, -22, 52, 16, cor=ARDOSIA) + bloco(k, 10, -38, 52, 16, cor=ARDOSIA),
             bloco(k, 86, -14, 40, 70, cor=PAPEL, janelas=2)]
    elif n == 4:
        p = [torre(k, -40, -6, 40, 96)]
        extra = mini_ilha(k, -150, 40, .62, [torre(k, -16, -4, 30, 60, antena=False)], 11) + mini_ilha(k, 150, 46, .62, [cupula(k, 6, -4, 30)], 12)
        corpo = ilha(k, W * .72, Hh, n, p)
        return (ponte(k, (-150, 40), (-90, 6)) + ponte(k, (90, 6), (150, 46)) + extra + corpo)
    elif n == 5:
        p = [torre(k, -110, -4, 30, 54, antena=False), torre(k, -66, -4, 30, 80, antena=False), torre(k, -22, -4, 30, 112),
             pilha(k, 52, -8, [MOSTARDA], w=22, h=14), pilha(k, 82, -14, [MOSTARDA], w=22, h=14), pilha(k, 112, -20, [MOSTARDA], w=22, h=14)]
    elif n == 6:
        p = [cupula(k, -90, -2, 34), cupula(k, 10, -18, 34), cupula(k, 92, 4, 34),
             cabo((-90, -36), (10, -52), 16), cabo((10, -52), (92, -30), 16, cortado=True)]
    elif n == 7:
        p = [farol(k, -30, -4), bloco(k, 40, -8, 50, 34, cor=PAPEL, janelas=1)]
    elif n == 8:
        p = [cofre(k, -100, -2), torre(k, 10, -8, 36, 84, antena=False)]
        corpo = ilha(k, W, Hh, n, p)
        backup = mini_ilha(k, 150, -96, .45, [cofre(k, -30, -4, 56, 44)], 13)
        corda = f'<path d="M{-30} {-40} Q{70} {-40} {140} {-104}" stroke="{GRAFITE}" stroke-width="2.4" stroke-dasharray="2 5" stroke-linecap="round" fill="none"/>'
        return corpo + corda + backup
    elif n == 9:
        p = [radar(k, -70, -4), bloco(k, 40, -10, 56, 40, cor=PAPEL, janelas=1)]
    elif n == 10:
        p = [moedas(k, -84, -2, 5), moedas(k, -44, 6, 3), moedas(k, -60, 18, 2),
             bloco(k, 24, -8, 70, 44, cor=PAPEL), peca(k, [([(14, -52), (104, -52), (128, -66), (38, -66)], LARANJA, 'l'), ([(14, -52), (104, -52), (98, -40), (20, -40)], LARANJA, 'D')], sombra=False)]
    elif n == 11:
        p = [muralha(k, -120, 8, 150), torre(k, 46, -12, 44, 112, luz=LARANJA)]
    else:
        p = [pavilhao(k, -80, -2), bandeira(k, -120, 0, LARANJA), bandeira(k, 92, -6, ARDOSIA), bandeira(k, 122, -12, MOSTARDA)]
    return ilha(k, W, Hh, n, p)

def svg_mundo(n, k="m"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 390" width="400" height="390">{defs(k)}'
            f'<g transform="translate(200 214)">{mundo(k, n)}</g></svg>')
