"""Falcon.cloud: gera toda a arte do jogo a partir do código em ferramentas/arte/ (origami em SVG).

Saídas:
  img/cena.svg, cena-en.svg cena do início (Arquipélago Cirrus) sem o falcão; o falcão animado pousa por cima
  img/horizonte.svg         o arquipélago ao longe, embaixo das telas de missão
  img/ilhas/01.svg ... 12   a ilha de cada mundo (mapa, lição e celebração)
  img/papel*.svg            texturas de papel das telas
  img/icone.svg             ícone (cabeça do falcão numa folha dobrada)
  index.html                os símbolos (falcão em peças, Lina, Capitão Brás e retratos) entre
                            <!-- simbolos --> e <!-- /simbolos -->

Uso: python3 ferramentas/gerar_arte.py [--conferir]
Com --conferir, só confere se os arquivos gerados estão em dia (para o CI)."""
import os, sys, re
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, os.path.join(AQUI, "arte"))

from origami import defs, PAPEL, CEU, ARDOSIA, GRAFITE, LARANJA, MOSTARDA, tom
from bichos import falcao, andorinha, albatroz, albatroz_busto
from cena import cena, horizonte, POLEIRO_X, POLEIRO_Y
from mundos import svg_mundo
from papel_svg import textura

K = "o"  # prefixo dos filtros nos símbolos da página

def cena_svg(idioma="pt"):
    W, H = 1440, 860
    titulo = "Arquipélago Cirrus" if idioma == "pt" else "Cirrus Archipelago"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            f'<title>{titulo}</title>{defs("c")}{cena("c", W, H, com_falcao=False, idioma=idioma)}</svg>')

def icone_svg():
    """Cabeça do falcão sobre uma folha céu com o canto dobrado."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">{defs("i")}'
            f'<rect width="512" height="512" rx="64" fill="{CEU}"/>'
            f'<path d="M512 0 V150 L362 0 Z" fill="{tom(CEU, .8)}"/><path d="M362 0 L512 150 L362 150 Z" fill="{tom(CEU, 1.25)}"/>'
            f'<g transform="translate(300 940) scale(2.6)">{falcao("i")}</g></svg>')

def simbolos():
    """Bloco inline da página: filtros + peças do falcão (corpo, asa, cabeça) + Lina e Brás + retratos."""
    p = falcao(K, partes=True)
    retrato = lambda quem, fundo, corpo, vb: (
        f'<symbol id="retrato-{quem}" viewBox="0 0 120 120">'
        f'<path d="M4 4 H100 L116 20 V116 H4 Z" fill="{fundo}"/><path d="M100 4 L116 20 H100 Z" fill="{tom(fundo, .78)}"/>'
        f'<svg x="4" y="4" width="112" height="112" viewBox="{vb}">{corpo}</svg></symbol>')
    falcao_todo = f'<use href="#f-corpo"/><use href="#f-asa"/><use href="#f-cabeca"/><use href="#f-olho"/>'
    olho = (f'<g id="f-olho"><circle cx="-50" cy="-262" r="11" fill="{MOSTARDA}"/><circle cx="-50" cy="-262" r="6.5" fill="{GRAFITE}"/>'
            f'<circle cx="-52.2" cy="-264.5" r="2" fill="#fff"/></g>')
    return ('<svg class="simbolos" width="0" height="0" aria-hidden="true" focusable="false">'
            + defs(K).replace('<defs>', '<defs>\n')
            + '<defs>'
            f'<g id="f-corpo">{p["corpo"]}</g><g id="f-asa">{p["asa"]}</g><g id="f-cabeca">{p["cabeca"]}</g>{olho}'
            f'<g id="b-lina">{andorinha(K)}</g><g id="b-bras">{albatroz(K)}</g>'
            f'<symbol id="ave-falcon" viewBox="-115 -305 215 360">{falcao_todo}</symbol>'
            + retrato("falcon", tom(CEU, 1.15), falcao_todo, "-112 -300 150 150")
            + retrato("lina", tom(CEU, 1.15), '<use href="#b-lina"/>', "-74 -66 162 162")
            + retrato("bras", tom(CEU, 1.15), albatroz_busto(K), "-190 -92 168 168")
            + '</defs></svg>')

def saidas():
    out = {"img/cena.svg": cena_svg(), "img/cena-en.svg": cena_svg("en"), "img/icone.svg": icone_svg(),
           "img/horizonte.svg": f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 300" width="1440" height="300">{defs("h")}{horizonte()}</svg>'}
    for n in range(1, 13):
        out[f"img/ilhas/{n:02d}.svg"] = svg_mundo(n)
    out["img/papel.svg"] = textura(PAPEL, "papel")
    out["img/papel-ceu.svg"] = textura(CEU, "ceu")
    out["img/papel-escuro.svg"] = textura(tom(PAPEL, .9), "escuro", sem_vincos=True)
    return out

def com_simbolos(html):
    bloco = "<!-- simbolos -->\n" + simbolos() + "\n<!-- /simbolos -->"
    novo, n = re.subn(r"<!-- simbolos -->.*?<!-- /simbolos -->", lambda m: bloco, html, flags=re.S)
    if n != 1:
        raise SystemExit("index.html precisa ter os marcadores <!-- simbolos --> e <!-- /simbolos -->")
    return novo

def main():
    conferir = "--conferir" in sys.argv
    out = saidas()
    idx = os.path.join(RAIZ, "index.html")
    out["index.html"] = com_simbolos(open(idx, encoding="utf-8").read())
    velhos = []
    for nome, conteudo in out.items():
        cam = os.path.join(RAIZ, nome)
        atual = open(cam, encoding="utf-8").read() if os.path.exists(cam) else None
        if atual != conteudo:
            velhos.append(nome)
            if not conferir:
                os.makedirs(os.path.dirname(cam), exist_ok=True)
                open(cam, "w", encoding="utf-8").write(conteudo)
    if conferir and velhos:
        raise SystemExit("Arte desatualizada (rode python3 ferramentas/gerar_arte.py): " + ", ".join(velhos))
    print(f"{len(out)} arquivos de arte em dia" + (f" ({len(velhos)} atualizados)" if velhos and not conferir else ""))
    print(f"poleiro do falcão na cena: ({POLEIRO_X}, {POLEIRO_Y}) em 1440x860")

if __name__ == "__main__":
    main()
