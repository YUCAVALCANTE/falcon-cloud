from origami import *
from bichos import falcao, andorinha, albatroz
import math

def ilha(k, w, h, seed=1, predios=(), extra=""):
    """Ilha flutuante de papel: platô creme + rocha em pirâmide invertida, com estratos dobrados (pregas)."""
    t = w * .22
    f = [
      ([(-w/2,0),(w*.1,t*.45),(-w*.05,h*.55),(-w*.3,h*.35)], MOSTARDA, 'l'),
      ([(w*.1,t*.45),(w/2,-t*.1),(w*.3,h*.4),(-w*.05,h*.55)], MOSTARDA, 'd'),
      ([(-w*.05,h*.55),(w*.3,h*.4),(w*.02,h)], MOSTARDA, 'D'),
      ([(-w*.3,h*.35),(-w*.05,h*.55),(w*.02,h)], MOSTARDA, 'm'),
      ([(-w/2,0),(-w*.1,-t*.5),(w*.05,-t*.05),(w*.1,t*.45)], PAPEL, 'L'),
      ([(-w*.1,-t*.5),(w/2,-t*.1),(w*.1,t*.45),(w*.05,-t*.05)], PAPEL, 'l'),
    ]
    # estratos da rocha: pregas finas paralelas à borda do platô
    estr = ""
    for i, fr in enumerate((.22,)):
        y = h * fr
        estr += (f'<path d="M{-w/2 + w*.4*fr/.35*.5:.1f} {y*.9:.1f} L{w*.1 - w*.05*fr:.1f} {t*.45 + y:.1f} L{w/2 - w*.35*fr/.35*.5:.1f} {y*.75 - t*.1:.1f}" fill="none" stroke="{tom(MOSTARDA,.55)}" stroke-opacity=".7" stroke-width="1.4"/>'
                 f'<path d="M{-w/2 + w*.4*fr/.35*.5:.1f} {y*.9 - 2:.1f} L{w*.1 - w*.05*fr:.1f} {t*.45 + y - 2:.1f} L{w/2 - w*.35*fr/.35*.5:.1f} {y*.75 - t*.1 - 2:.1f}" fill="none" stroke="#fff6dd" stroke-opacity=".7" stroke-width="1.1"/>')
    return peca(k, f, estr + vinco_velho((-w*.4,h*.1),(w*.25,h*.5),seed)) + "".join(predios) + extra

def caixa(k, x, y, w, h, p=None, cor=PAPEL, janelas=0):
    p = p if p is not None else w * .45
    f = [([(x,y),(x+w,y),(x+w,y-h),(x,y-h)], cor, 'l'),
         ([(x+w,y),(x+w+p,y-p*.5),(x+w+p,y-h-p*.5),(x+w,y-h)], cor, 'd'),
         ([(x,y-h),(x+w,y-h),(x+w+p,y-h-p*.5),(x+p,y-h-p*.5)], cor, 'L')]
    jan = "".join(f'<rect x="{x+w*.2:.1f}" y="{y-h+10+i*14:.1f}" width="{w*.6:.1f}" height="4" fill="{ARDOSIA}" opacity=".75"/>' for i in range(janelas))
    return f, jan

def torre(k, x, y, w=46, h=120, cor=PAPEL, antena=True, luz=MOSTARDA):
    """Torre futurista de papel: prisma alto com coroa em ponta (pirâmide dobrada) e antena."""
    f, jan = caixa(k, x, y, w, h, cor=cor, janelas=int(h // 26))
    p = w * .45
    topo = (x + w/2 + p/2, y - h - p*.25 - w*.9)
    f += [([(x,y-h),(x+w,y-h),topo], cor, 'm'), ([(x+w,y-h),(x+w+p,y-h-p*.5),topo], cor, 'D')]
    ant = (f'<path d="M{topo[0]:.1f} {topo[1]:.1f} v-26" stroke="{GRAFITE}" stroke-width="2.4"/><circle cx="{topo[0]:.1f}" cy="{topo[1]-28:.1f}" r="4" fill="{luz}"/>' if antena else "")
    return peca(k, f, jan, sombra=False) + ant

def cupula(k, x, y, r=40, cor=None):
    """Cúpula de dados (banco): meia-esfera dobrada em gomos, sobre base em anel."""
    cor = cor or tom(CEU, 1.3)
    f = []
    n = 6
    for i in range(n):
        a0, a1 = math.pi + i*math.pi/n, math.pi + (i+1)*math.pi/n
        t = 'L' if i < 2 else ('l' if i < 4 else 'd')
        f.append(([(x, y), (x + r*math.cos(a0), y + r*math.sin(a0)*.95), (x + r*math.cos(a1), y + r*math.sin(a1)*.95)], cor, t))
    f.append(([(x-r-6, y), (x+r+6, y), (x+r, y+12), (x-r, y+12)], ARDOSIA, 'm'))
    disco = "".join(f'<path d="M{x-r*.7:.1f} {y-8-i*12:.1f} q{r*.7:.1f} 8 {r*1.4:.1f} 0" stroke="{ARDOSIA}" stroke-opacity=".45" stroke-width="2" fill="none"/>' for i in range(2))
    return peca(k, f, disco, sombra=False)

def passarela(k, a, b, alt=10):
    """Passarela suspensa entre torres: tira de papel dobrada em sanfona."""
    n = 4; f = []
    for i in range(n):
        x0 = a[0] + (b[0]-a[0])*i/n; y0 = a[1] + (b[1]-a[1])*i/n
        x1 = a[0] + (b[0]-a[0])*(i+1)/n; y1 = a[1] + (b[1]-a[1])*(i+1)/n
        f.append(([(x0,y0),(x1,y1),(x1,y1+alt),(x0,y0+alt)], tom(CEU,1.25), 'l' if i % 2 else 'd'))
    return peca(k, f, sombra=False)

def ponte(k, a, b):
    """Passarela dobrada (sanfona) entre duas ilhas."""
    n = 8; s = []
    for i in range(n):
        x0 = a[0] + (b[0]-a[0])*i/n; y0 = a[1] + (b[1]-a[1])*i/n
        x1 = a[0] + (b[0]-a[0])*(i+1)/n; y1 = a[1] + (b[1]-a[1])*(i+1)/n
        s.append(([(x0,y0),(x1,y1),(x1,y1+10),(x0,y0+10)], PAPEL, 'l' if i % 2 else 'd'))
    return peca(k, s, sombra=False)

def etiqueta(x, y, txt, cor=PAPEL, tinta=GRAFITE, ang=0, w=None, fio=None, tam=16):
    """Etiqueta de papel com furo; 'fio' = ponto (absoluto) onde ela está amarrada."""
    w = w or 16 + len(txt) * tam * .6
    linha = ""
    if fio:
        linha = f'<path d="M{fio[0]} {fio[1]} Q{(fio[0]+x)/2} {max(fio[1], y)+20} {x+w+4} {y}" fill="none" stroke="{GRAFITE}" stroke-width="1.6"/>'
    return (linha + f'<g transform="translate({x} {y}) rotate({ang})"><path d="M0 -15 H{w} l10 15 l-10 15 H0 Z" fill="{cor}" stroke="{tom(cor,.72)}" stroke-width="1"/>'
            f'<path d="M0 0 H{w+10}" stroke="#fff" stroke-opacity=".25"/>'
            f'<circle cx="{w+2}" cy="0" r="3" fill="{tom(cor,.55)}"/>'
            f'<text x="9" y="{tam*.34:.1f}" font-family="Red Hat Mono, monospace" font-size="{tam}" font-weight="600" fill="{tinta}">{txt}</text></g>')

def seta(a, b, curva=0, cor=GRAFITE, tracejada=False, larg=2.6):
    mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2 + curva
    ang = math.atan2(b[1]-my, b[0]-mx)
    hx, hy = b[0] - 14*math.cos(ang), b[1] - 14*math.sin(ang)
    l1 = (hx + 7*math.sin(ang), hy - 7*math.cos(ang)); l2 = (hx - 7*math.sin(ang), hy + 7*math.cos(ang))
    d = ' stroke-dasharray="9 7"' if tracejada else ''
    return (f'<path d="M{a[0]} {a[1]} Q{mx} {my} {hx:.1f} {hy:.1f}" fill="none" stroke="{cor}" stroke-width="{larg}" stroke-linecap="round"{d}/>'
            f'<polygon points="{b[0]},{b[1]} {l1[0]:.1f},{l1[1]:.1f} {l2[0]:.1f},{l2[1]:.1f}" fill="{cor}"/><circle cx="{a[0]}" cy="{a[1]}" r="4.5" fill="{cor}"/>')

def nuvem(k, x, y, s=1):
    """Nuvem de papel: três bolhas poligonais (luz no alto à esquerda) sobre uma base dobrada para baixo."""
    def bolha(cx, r, tons):
        out = []
        n = 5
        for i in range(n):
            a0, a1 = math.pi + i*math.pi/n, math.pi + (i+1)*math.pi/n
            out.append(([(cx, 0), (cx + r*math.cos(a0), r*math.sin(a0)), (cx + r*math.cos(a1), r*math.sin(a1))], PAPEL, tons[i]))
        return out
    f = bolha(46, 44, 'LLllm') + bolha(156, 40, 'Llmmd') + bolha(100, 62, 'LLlmm')
    f.append(([(0,0),(200,0),(190,12),(12,12)], PAPEL, 'd'))
    return peca(k, f, transform=f"translate({x} {y}) scale({s})")

def sol(k, x, y, r=64):
    f = []
    n = 16
    for i in range(n):
        a0, a1 = i*2*math.pi/n, (i+1)*2*math.pi/n
        am = (a0 + a1) / 2
        luz = -math.cos(am - math.radians(225))  # face voltada para cima/esquerda clareia
        t = 'L' if luz < -.6 else 'l' if luz < -.1 else 'm' if luz < .4 else 'd'
        f.append(([(0,0), (r*math.cos(a0), r*math.sin(a0)), (r*math.cos(a1), r*math.sin(a1))], LARANJA if i % 2 else tom(LARANJA, 1.12), t))
    return peca(k, f, transform=f"translate({x} {y})")

def fundo_ceu(k, W, H):
    """Céu: uma folha azul que foi dobrada em quatro e aberta (dois vincos velhos que cruzam a folha)."""
    vel = (f'<g opacity="1"><path d="M0 {H*.48:.0f} L{W} {H*.52:.0f}" stroke="#fff" stroke-opacity=".45" stroke-width="1.6"/><path d="M0 {H*.48+1.5:.0f} L{W} {H*.52+1.5:.0f}" stroke="#1c2340" stroke-opacity=".10" stroke-width="1.4"/>'
           f'<path d="M{W*.52:.0f} 0 L{W*.49:.0f} {H}" stroke="#fff" stroke-opacity=".45" stroke-width="1.6"/><path d="M{W*.52+1.5:.0f} 0 L{W*.49+1.5:.0f} {H}" stroke="#1c2340" stroke-opacity=".10" stroke-width="1.4"/></g>')
    return (f'<rect width="{W}" height="{H}" fill="{CEU}" filter="url(#{k}-papel)"/>'
            f'<linearGradient id="{k}-luz" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#1c2340" stop-opacity=".08"/></linearGradient>'
            f'<rect width="{W}" height="{H}" fill="url(#{k}-luz)"/>' + vel)

def ilha_partida(k, w, h, predios, ang=11, dx=64, dy=74):
    """Ilha rachada ao meio: a metade direita se solta e despenca, com borda de papel rasgado."""
    corte = [(-30,-80),(-8,-20),(-26,30),(4,90),(-12,150),(8,h)]
    rasgo = " ".join(f"{x},{y}" for x, y in corte)
    esq = f'-{w},-400 ' + rasgo + f' 8,{h+40} -{w},{h+40}'
    dir_ = f'{w},-400 ' + rasgo + f' 8,{h+40} {w},{h+40}'
    corpo = ilha(k, w, h, 3, predios)
    borda = (f'<polyline points="{rasgo}" fill="none" stroke="#fffaf0" stroke-width="4" stroke-linejoin="round" stroke-opacity=".85"/>'
             f'<polyline points="{rasgo}" fill="none" stroke="{tom(MOSTARDA,.55)}" stroke-width="1.2" stroke-dasharray="1 3" stroke-opacity=".8" transform="translate(2 0)"/>')
    return (f'<clipPath id="{k}-esq"><polygon points="{esq}"/></clipPath><clipPath id="{k}-dir"><polygon points="{dir_}"/></clipPath>'
            f'<g clip-path="url(#{k}-esq)">{corpo}</g>{borda}'
            f'<g transform="translate({dx} {dy}) rotate({ang} 0 0)"><g clip-path="url(#{k}-dir)">{corpo}</g>'
            f'<g transform="translate(3 0)">{borda}</g></g>')

def cena(k="c", W=1440, H=860):
    s = [fundo_ceu(k, W, H), sol(k, 1290, 120), nuvem(k, 110, 170, 1.0), nuvem(k, 560, 100, .7), nuvem(k, 1150, 770, 1.1), nuvem(k, 40, 800, .8)]
    s.append(f'<g class="albatroz" transform="translate(700 120) scale(.6) rotate(-4)">{albatroz(k)}</g>')
    # ilha B (zona B, firme): app em torre + banco em cúpula; o falcão pousa na antena-poleiro
    pB = [torre(k, -150, -8, 50, 130), torre(k, -60, 6, 34, 70, antena=False), passarela(k, (-100, -80), (-60, -50)), cupula(k, 60, -4, 54)]
    s.append(f'<g class="ilha i2" transform="translate(990 470)">{ilha(k, 440, 270, 5, pB)}</g>')
    # ilha C, ao fundo, só com uma torre baixa
    s.append(f'<g class="ilha i3" transform="translate(640 700) scale(.8)">{ilha(k, 220, 140, 7, [torre(k, -24, -2, 40, 64)])}</g>')
    s.append(ponte(k, (1080, 470), (1290, 470)) if False else "")
    # ilha A (zona A): as duas apps moravam aqui e a ilha racha
    pA = [torre(k, -150, -6, 48, 120, luz=LARANJA), torre(k, -66, 0, 48, 120, luz=LARANJA), torre(k, 60, -10, 40, 80, antena=False)]
    s.append(f'<g class="ilha i1 caindo" transform="translate(330 480) rotate(-6)">{ilha_partida(k, 440, 280, pA)}</g>')
    # diagrama de dependências: app A → banco (quebrado), app B → banco (ok), réplica
    s.append(seta((260, 360), (990, 432), -150, cor=tom(LARANJA,.85), tracejada=True))
    s.append(seta((866, 370), (980, 420), -20))
    s.append(etiqueta(70, 250, "zona A · app 1, app 2", cor=LARANJA, tinta="#fff", fio=(214, 400), tam=17))
    s.append(etiqueta(1140, 610, "zona B · banco", fio=(1080, 470), tam=17))
    s.append(etiqueta(470, 820, "zona C · vazia", fio=(640, 720), tam=15))
    s.append(f'<g class="falcao" transform="translate(888 328) scale(.5)">{falcao(k)}</g>')
    s.append(f'<g class="andorinha" transform="translate(560 330) scale(.85) rotate(-8)">{andorinha(k)}</g>')
    return "".join(s)

if __name__ == "__main__":
    W, H = 1440, 860
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{defs("c")}{cena()}</svg>'
    open("/tmp/cena.svg", "w").write(svg)
