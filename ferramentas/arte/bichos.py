from origami import *

def pregas(poly, cid, x0, x1, y0, y1, passo=13, cor=PAPEL):
    """Barrado do peito como PREGAS de papel: faixas finas dobradas (metade clara, metade sombra), em leve V."""
    s = []
    y = y0
    while y < y1:
        s.append(f'<path d="M{x0} {y} L{(x0+x1)/2} {y+4} L{x1} {y} L{x1} {y+3.5} L{(x0+x1)/2} {y+7.5} L{x0} {y+3.5} Z" fill="{ARDOSIA}" fill-opacity=".38"/>')
        s.append(f'<path d="M{x0} {y-1.2} L{(x0+x1)/2} {y+2.8} L{x1} {y-1.2}" stroke="#fffaf0" stroke-opacity=".6" stroke-width="1.1" fill="none"/>')
        y += passo
    return f'<clipPath id="{cid}"><polygon points="{P(poly)}"/></clipPath><g clip-path="url(#{cid})">{"".join(s)}</g>'

def falcao(k, olho_id="olho-f"):
    """Falcão-peregrino pousado, de perfil para a esquerda, corpo inclinado para a frente. Origem nos pés.
    Silhueta encorpada: cabeça grande e redonda, capuz preto com bigodeira larga, anel amarelo grosso no olho,
    bico em gancho forte, peito largo barrado, as DUAS pontas de asa cruzando sobre a cauda."""
    A, G, M, C = ARDOSIA, GRAFITE, MOSTARDA, PAPEL
    peito = [(-58,-214),(4,-226),(30,-150),(22,-70),(-6,-40),(-48,-62),(-78,-128),(-80,-180)]
    f = [
      # cauda e a ponta da asa de lá (por trás)
      ([(8,-70),(62,26),(46,42),(-8,-40)], A, 'D'),
      ([(30,-60),(84,10),(74,22),(26,-30)], G, 'm'),
      # peito (aba da frente pega luz), coxas emplumadas
      ([(-58,-214),(-18,-222),(-34,-110),(-78,-128),(-80,-180)], C, 'L'),
      ([(-18,-222),(4,-226),(30,-150),(22,-70),(-6,-40),(-48,-62),(-78,-128),(-34,-110)], C, 'l'),
      ([(-52,-66),(-10,-46),(-14,-16),(-44,-20)], C, 'm'),
      # asa de cá: ombro largo, coberteiras, primárias longas que passam da cauda
      ([(-14,-230),(36,-226),(64,-160),(4,-150)], A, 'l'),
      ([(4,-150),(64,-160),(72,-84),(6,-96)], A, 'm'),
      ([(6,-96),(72,-84),(66,-20),(20,-56)], A, 'd'),
      ([(20,-56),(66,-20),(58,44),(30,-6)], G, 'l'),
      # cabeça: capuz (topo claro, nuca escura)
      ([(-70,-262),(-36,-292),(10,-284),(-24,-256)], G, 'l'),
      ([(-24,-256),(10,-284),(34,-246),(36,-222),(-14,-230)], G, 'd'),
      # bochecha branca e bigodeira larga descendo do olho
      ([(-74,-246),(-50,-244),(-46,-214),(-58,-214),(-72,-230)], C, 'L'),
      ([(-50,-244),(-24,-256),(-14,-230),(-18,-222),(-30,-196),(-46,-214)], G, 'm'),
      ([(-70,-262),(-24,-256),(-50,-244),(-74,-246)], G, 'D'),
      # cera amarela e bico em gancho forte
      ([(-70,-262),(-74,-246),(-84,-254)], M, 'l'),
      ([(-70,-262),(-84,-254),(-102,-254),(-88,-270)], A, 'L'),
      ([(-84,-254),(-74,-246),(-90,-238),(-102,-254)], A, 'd'),
      ([(-102,-254),(-90,-238),(-100,-230)], G, 'm'),
    ]
    barras = pregas(peito, f"{k}-bp", -84, 34, -170, -40, 14)
    olho = (f'<g class="olho" id="{olho_id}"><circle cx="-50" cy="-262" r="11" fill="{M}"/><circle cx="-50" cy="-262" r="6.5" fill="{G}"/>'
            f'<circle cx="-52.2" cy="-264.5" r="2" fill="#fff"/></g>')
    pernas = (f'<g stroke="{tom(M,.9)}" stroke-width="7" stroke-linecap="round" fill="none"><path d="M-36 -20 L-38 0"/><path d="M-20 -18 L-18 0"/></g>'
              f'<g stroke="{tom(M,.78)}" stroke-width="4.5" stroke-linecap="round"><path d="M-38 0 l-14 1 M-38 0 l-4 7 M-18 0 l-14 1 M-18 0 l-1 7 M-18 0 l8 2"/></g>')
    return pernas + peca(k, f, barras) + olho

def andorinha(k):
    """Andorinha-azul-e-branca em voo, de lado: corpo compacto, as duas asas saem do MESMO ombro (uma erguida,
    outra abaixada), cada uma ~1,8x o corpo; cauda com bifurcação curta; dorso azul-escuro, garganta e barriga
    brancas bem separadas, coberteiras escuras sob a cauda. Origem no ombro."""
    A, G, C = ARDOSIA, GRAFITE, PAPEL
    f = [
      # asa erguida (atrás), presa ao ombro
      ([(-8,-6),(18,-48),(96,-92),(40,-36),(14,-6)], G, 'm'),
      ([(14,-6),(40,-36),(96,-92),(46,-18),(26,-2)], G, 'D'),
      # cauda curta bifurcada
      ([(50,2),(84,-8),(70,6)], G, 'd'),
      ([(50,6),(70,6),(82,20),(56,14)], G, 'D'),
      # corpo: dorso azul / barriga branca
      ([(-38,-10),(-6,-16),(40,-6),(54,4)], A, 'l'),
      ([(-38,-10),(54,4),(52,12),(10,16),(-28,6)], C, 'L'),
      ([(10,16),(52,12),(40,18)], G, 'm'),
      # cabeça e bico
      ([(-60,-14),(-44,-24),(-26,-18),(-38,-10)], A, 'm'),
      ([(-60,-14),(-38,-10),(-28,6),(-50,-2)], C, 'l'),
      ([(-60,-14),(-70,-10),(-58,-8)], G, 'm'),
      # asa abaixada (frente), presa ao mesmo ombro
      ([(-14,-4),(18,-2),(4,40),(-34,98),(-26,36)], A, 'm'),
      ([(-26,36),(4,40),(-34,98)], A, 'D'),
    ]
    olho = f'<circle cx="-47" cy="-14" r="2.8" fill="{G}"/><circle cx="-47.8" cy="-14.8" r=".9" fill="#fff"/>'
    return peca(k, f) + olho

def albatroz(k):
    """Albatroz-errante planando em 3/4: asas muito longas e estreitas, afinando até a ponta, com leve quebra no
    punho; parte interna branca, ponta e borda de fuga pretas; corpo branco robusto; bico rosado grosso com ponta
    curva amarelada; cauda curta. Origem no centro do corpo."""
    G, C, Lr = GRAFITE, PAPEL, LARANJA
    rosa = tom(Lr, 1.42)
    f = [
      # asa de lá (direita, sobe um pouco, em perspectiva)
      ([(10,-20),(130,-52),(250,-70),(140,-26),(40,4)], C, 'm'),
      ([(40,2),(140,-30),(250,-70),(150,-18),(50,10)], G, 'd'),
      ([(200,-62),(270,-78),(250,-70)], G, 'm'),
      # cauda curta
      ([(64,-4),(104,-8),(100,10),(64,10)], C, 'l'),
      # corpo robusto
      ([(-40,-22),(20,-30),(70,-10),(66,6),(-34,4)], C, 'L'),
      ([(-34,4),(66,6),(54,22),(-20,22)], C, 'm'),
      # cabeça
      ([(-70,-30),(-40,-38),(-26,-18),(-34,4),(-62,-6)], C, 'L'),
      # bico grosso rosado com ponta curva
      ([(-70,-30),(-62,-6),(-122,-16),(-120,-26)], rosa, 'l'),
      ([(-62,-6),(-122,-16),(-112,-6),(-66,2)], rosa, 'd'),
      ([(-120,-26),(-132,-16),(-122,-16)], MOSTARDA, 'm'),
      # asa de cá (esquerda, desce em direção ao observador), quebra no punho
      ([(-16,-14),(34,-6),(-90,36),(-170,48),(-80,12)], C, 'L'),
      ([(30,-4),(36,8),(-80,48),(-170,48),(-90,34)], G, 'd'),
      ([(-170,48),(-80,18),(-130,30)], C, 'l'),
      ([(-170,48),(-270,70),(-200,52),(-130,30)], G, 'm'),
      ([(-170,48),(-80,48),(-200,60),(-270,70)], G, 'D'),
    ]
    olho = (f'<path d="M-62 -28 q6 -2 12 1" stroke="{tom(C,.7)}" stroke-width="2" fill="none" stroke-linecap="round"/>'
            f'<circle cx="-56" cy="-24" r="3.4" fill="{G}"/><circle cx="-56.8" cy="-25" r="1" fill="#fff"/>')
    return peca(k, f) + olho

if __name__ == "__main__":
    k = "o"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 520" width="1440" height="520">{defs(k)}'
           f'<rect width="1440" height="520" fill="{CEU}" filter="url(#{k}-papel)"/>'
           f'<g transform="translate(250 440) scale(1.3)">{falcao(k)}</g>'
           f'<g transform="translate(680 240) scale(2)">{andorinha(k)}</g>'
           f'<g transform="translate(1140 250) scale(1.05)">{albatroz(k)}</g></svg>')
    open("/tmp/bichos.svg", "w").write(svg)
