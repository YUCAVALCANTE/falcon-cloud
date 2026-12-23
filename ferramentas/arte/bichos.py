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

def falcao(k, olho_id="olho-f", partes=False):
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
    if partes:
        return {"corpo": pernas + peca(k, f[:5], barras), "asa": peca(k, f[5:9]), "cabeca": peca(k, f[9:])}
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
    punho e base larga presa ao corpo; parte interna branca, ponta e borda de fuga pretas; corpo branco robusto;
    bico rosado grosso com a ponta em gancho do mesmo bico; cauda curta. Origem no centro do corpo."""
    G, C, Lr = GRAFITE, PAPEL, LARANJA
    rosa = tom(Lr, 1.42)
    f = [
      # asa de lá (direita, sobe um pouco, em perspectiva), base larga
      ([(0,-26),(130,-54),(250,-70),(140,-24),(30,8)], C, 'm'),
      ([(30,6),(140,-28),(250,-70),(150,-16),(46,14)], G, 'd'),
      ([(200,-62),(270,-78),(250,-70)], G, 'm'),
      # cauda curta
      ([(70,-6),(114,-10),(110,12),(70,14)], C, 'l'),
      # corpo robusto: peito cheio e barriga funda
      ([(-50,-34),(24,-40),(84,-14),(78,10),(-44,10)], C, 'L'),
      ([(-44,10),(78,10),(60,34),(6,42),(-30,32)], C, 'm'),
      # pescoço grosso ligando a cabeça ao peito
      ([(-62,-50),(-30,-46),(-22,-10),(-50,6)], C, 'm'),
      # cabeça grande e arredondada (testa alta, nuca cheia)
      ([(-96,-58),(-78,-76),(-50,-78),(-30,-62),(-34,-40),(-62,-30),(-90,-40)], C, 'L'),
      ([(-90,-40),(-62,-30),(-34,-40),(-50,-14),(-80,-20)], C, 'l'),
      # bico grosso rosado, maior, com a ponta em gancho do mesmo bico
      ([(-96,-58),(-90,-40),(-80,-20),(-150,-40),(-150,-50)], rosa, 'l'),
      ([(-80,-20),(-150,-40),(-140,-30),(-86,-14)], rosa, 'd'),
      ([(-150,-50),(-162,-40),(-150,-40)], tom(rosa,.8), 'm'),
      # asa de cá (esquerda, desce em direção ao observador), base larga e quebra no punho
      ([(-30,-20),(44,-8),(-90,36),(-170,48),(-80,10)], C, 'L'),
      ([(40,-6),(46,10),(-80,48),(-170,48),(-90,34)], G, 'd'),
      ([(-170,48),(-80,18),(-130,30)], C, 'l'),
      ([(-170,48),(-270,70),(-200,52),(-130,30)], G, 'm'),
      ([(-170,48),(-80,48),(-200,60),(-270,70)], G, 'D'),
    ]
    olho = f'<circle cx="-70" cy="-56" r="4.6" fill="{G}"/><circle cx="-71.2" cy="-57.4" r="1.4" fill="#fff"/>'
    return peca(k, f) + olho


def albatroz_busto(k):
    """Retrato do Capitão Brás: albatroz-errante de perfil, testa baixa que escorrega até o bico enorme, rosado,
    com o tubo do nariz e a ponta em gancho; pescoço grosso e peito brancos; atrás, a asa dobrada, escura por cima.
    Desenhado para o quadro de 60 px."""
    G, C, Lr = GRAFITE, PAPEL, LARANJA
    rosa = tom(Lr, 1.42)
    f = [
      # asa dobrada atrás do peito: borda clara na frente, dorso da asa escuro
      ([(-10,-24),(50,-30),(90,130),(30,130)], G, 'm'),
      ([(-10,-24),(20,-26),(40,130),(0,130)], C, 'd'),
      # peito e pescoço
      ([(-96,-30),(-20,-30),(0,10),(6,130),(-120,130),(-118,20)], C, 'L'),
      ([(-60,-24),(-20,-30),(0,10),(-30,30)], C, 'm'),
      # cabeça baixa e comprida
      ([(-102,-50),(-74,-66),(-42,-66),(-20,-50),(-20,-30),(-60,-24),(-96,-30)], C, 'L'),
      ([(-74,-66),(-42,-66),(-20,-50),(-56,-54)], C, 'l'),
      # bico enorme, rosado, com o tubo do nariz e o gancho na ponta
      ([(-102,-50),(-96,-30),(-102,-22),(-172,-36),(-176,-44)], rosa, 'l'),
      ([(-102,-22),(-172,-36),(-166,-28),(-104,-14)], rosa, 'd'),
      ([(-104,-50),(-146,-46),(-146,-42),(-104,-44)], tom(rosa, .82), 'm'),
      ([(-176,-44),(-186,-34),(-172,-36)], tom(rosa, .75), 'm'),
    ]
    olho = f'<circle cx="-64" cy="-50" r="4.4" fill="{G}"/><circle cx="-65.2" cy="-51.4" r="1.4" fill="#fff"/>'
    return peca(k, f) + olho

if __name__ == "__main__":
    k = "o"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 520" width="1440" height="520">{defs(k)}'
           f'<rect width="1440" height="520" fill="{CEU}" filter="url(#{k}-papel)"/>'
           f'<g transform="translate(250 440) scale(1.3)">{falcao(k)}</g>'
           f'<g transform="translate(680 240) scale(2)">{andorinha(k)}</g>'
           f'<g transform="translate(1140 250) scale(1.05)">{albatroz(k)}</g></svg>')
    open("/tmp/bichos.svg", "w").write(svg)
