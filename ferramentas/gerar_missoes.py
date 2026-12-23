#!/usr/bin/env python3
"""Falcon.cloud · gerador do conteúdo do jogo (os 12 mundos do GDD, em quatro atos).

Fonte única do conteúdo: grava conteudo/mundos.json, conteudo/missoes/<id>.json e conteudo/projeto.json.
    python3 ferramentas/gerar_missoes.py            # grava os arquivos
    python3 ferramentas/gerar_missoes.py --conferir # só confere se os arquivos estão em dia (usado no CI)

As missões ficam em ferramentas/missoes_ato1.py a missoes_ato4.py.

Formato de uma etapa (lido por js/jogo/motor.js):
    pergunta   texto da personagem (pode ter **destaque**)
    previsao   { pergunta, opcoes, certa, explica }: escolher e dizer a certeza ANTES de mexer na bancada
    bancada    { tipo, ... } um dos simuladores de js/jogo/bancadas.js
    resposta   { tipo: 'meta' } (vale a meta da bancada) | { tipo: 'escolha', opcoes } | { tipo: 'numero', valor, tol, erros }
    esperarMeta  com bancada de meta e resposta de escolha: a pergunta só aparece depois da meta
    pistas     degraus; o último é sempre um exemplo resolvido
    concluir   texto depois do acerto;  regra: frase para o diário de campo
Preços, regiões e números são fictícios: servem para comparar escolhas, não para orçar contas reais.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DEST = RAIZ / "conteudo"
sys.path.insert(0, str(RAIZ / "ferramentas"))

from textos import P  # noqa: E402
from missoes_ato1 import MUNDOS_ATO1, MISSOES_ATO1  # noqa: E402
from missoes_ato2 import MUNDOS_ATO2, MISSOES_ATO2  # noqa: E402
from missoes_ato3 import MUNDOS_ATO3, MISSOES_ATO3  # noqa: E402
from missoes_ato4 import MUNDOS_ATO4, MISSOES_ATO4  # noqa: E402
from projeto_final import PROJETO  # noqa: E402

MUNDOS = MUNDOS_ATO1 + MUNDOS_ATO2 + MUNDOS_ATO3 + MUNDOS_ATO4
MISSOES = MISSOES_ATO1 + MISSOES_ATO2 + MISSOES_ATO3 + MISSOES_ATO4

ATOS = [
    {"no": P("Ato I", "Act I"), "nome": "Recognise", "sub": P("Reconhecer · modelos, computação e armazenamento", "Recognise · models, compute and storage"), "mundos": ["01", "02", "03"]},
    {"no": P("Ato II", "Act II"), "nome": "Build", "sub": P("Aplicar · zonas, escala e sistemas distribuídos", "Apply · zones, scale and distributed systems"), "mundos": ["04", "05", "06"]},
    {"no": P("Ato III", "Act III"), "nome": "Diagnose", "sub": P("Comparar e diagnosticar · confiabilidade, recuperação e incidentes", "Compare and diagnose · reliability, recovery and incidents"), "mundos": ["07", "08", "09"]},
    {"no": P("Ato IV", "Act IV"), "nome": "Defend", "sub": P("Integrar e defender · custo, segurança e arquitetura", "Integrate and defend · cost, security and architecture"), "mundos": ["10", "11", "12"]},
]


def conferir_estrutura():
    """Erros de autoria que quebrariam o jogo: missão sem mundo, id repetido, pista sem exemplo etc."""
    erros = []
    ids = [m["id"] for m in MISSOES]
    if len(ids) != len(set(ids)):
        erros.append("id de missão repetido")
    por_id = {m["id"]: m for m in MISSOES}
    for w in MUNDOS:
        for mid in w["missoes"]:
            if mid not in por_id:
                erros.append(f"mundo {w['numero']} cita a missão {mid}, que não existe")
            elif por_id[mid]["mundo"] != w["numero"]:
                erros.append(f"missão {mid} está no mundo errado")
    slugs = [m["seo"]["slug"] for m in MISSOES]
    if len(slugs) != len(set(slugs)):
        erros.append("slug de SEO repetido")
    for m in MISSOES:
        for i, e in enumerate(m["etapas"] + [m["transferencia"]]):
            if len(e.get("pistas", [])) < 2:
                erros.append(f"{m['id']} etapa {i + 1}: precisa de pelo menos 2 pistas (a última é o exemplo resolvido)")
            if "bancada" not in e and "resposta" not in e:
                erros.append(f"{m['id']} etapa {i + 1}: sem bancada nem resposta")
            r = e.get("resposta")
            if r and r["tipo"] == "escolha" and sum(1 for o in r["opcoes"] if o["ok"]) != 1:
                erros.append(f"{m['id']} etapa {i + 1}: escolha precisa de exatamente uma certa")
    return erros


def espalhar(opcoes, chave):
    """Muda a posição da opção certa de um jeito fixo (mesma chave, mesma ordem), para a resposta não morar
    sempre na letra A. As outras opções mantêm a ordem em que foram escritas."""
    if not opcoes or sum(1 for o in opcoes if o.get("ok")) != 1:
        return opcoes
    certa = next(o for o in opcoes if o.get("ok"))
    resto = [o for o in opcoes if o is not certa]
    alvo = int(hashlib.sha256(chave.encode()).hexdigest(), 16) % len(opcoes)
    return resto[:alvo] + [certa] + resto[alvo:]


def com_opcoes_espalhadas(m):
    m = copy.deepcopy(m)
    for k, et in enumerate(m["etapas"] + [m.get("transferencia") or {}]):
        r = et.get("resposta") or {}
        if r.get("tipo") == "escolha":
            r["opcoes"] = espalhar(r["opcoes"], f"{m['id']}:{k}")
    conf = (m.get("licao") or {}).get("confira")
    if conf:
        conf["opcoes"] = espalhar(conf["opcoes"], f"{m['id']}:confira")
    return m


def arquivos():
    out = {DEST / "mundos.json": {"versao": 1, "mundos": MUNDOS, "atos": ATOS}}
    for m in MISSOES:
        out[DEST / "missoes" / f"{m['id']}.json"] = com_opcoes_espalhadas(m)
    proj = copy.deepcopy(PROJETO)
    for q in proj["perguntas"]:
        if q["resposta"]["tipo"] == "escolha":
            q["resposta"]["opcoes"] = espalhar(q["resposta"]["opcoes"], f"projeto:{q['id']}")
    out[DEST / "projeto.json"] = proj
    return {p: json.dumps(d, ensure_ascii=False, indent=1) + "\n" for p, d in out.items()}


def main():
    conferir = "--conferir" in sys.argv
    ruins = conferir_estrutura()
    for p, txt in arquivos().items():
        if conferir:
            if not p.exists() or p.read_text(encoding="utf-8") != txt:
                ruins.append(str(p.relative_to(RAIZ)))
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(txt, encoding="utf-8")
    if not conferir:
        validos = {f"{m['id']}.json" for m in MISSOES}
        for velho in (DEST / "missoes").glob("*.json"):
            if velho.name not in validos:
                velho.unlink()
    esquema = (RAIZ / "supabase" / "esquema.sql").read_text(encoding="utf-8")
    # o projeto final aprovado entra em dados.missoes como mais um item concluído: mínimo = missões + 1
    if f"'missoes', 'concluida', {len(MISSOES) + 1})" not in esquema:
        ruins.append(f"supabase/esquema.sql (o mínimo do certificado deve ser {len(MISSOES) + 1}: as missões e o projeto final)")
    if ruins:
        print("Conteúdo com problema ou desatualizado (rode python3 ferramentas/gerar_missoes.py):", *ruins, sep="\n  ")
        sys.exit(1)
    print("conteúdo do jogo em dia" if conferir else f"{len(MISSOES)} missões gravadas em conteudo/")


if __name__ == "__main__":
    main()
