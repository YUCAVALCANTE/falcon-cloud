# Falcon.cloud

**Think beyond one machine.**

Curso de computação em nuvem e sistemas distribuídos, grátis e jogando, do zero. No Arquipélago Cirrus, ilhas flutuam, caem e ficam longe umas das outras. Com o falcão-peregrino Falcon, a andorinha Lina e o Capitão Brás (um albatroz-errante), você monta sistemas que continuam de pé quando uma ilha inteira some do mapa, sem estourar o orçamento.

- Jogar: https://yucavalcante.com/falcon-cloud/
- Ementa: https://yucavalcante.com/falcon-cloud/ementa/
- Aulas em texto (para ler e para busca): https://yucavalcante.com/falcon-cloud/aulas/

Faz parte da [Code Fauna](https://yucavalcante.com/code-fauna/), trilha Infraestrutura e Segurança. Desenho do jogo: [GDD do Falcon.cloud](https://github.com/YUCAVALCANTE/code-fauna/blob/main/docs/gdd/falcon-cloud.md).

## O que tem no jogo

- 12 mundos em 4 atos (Ilhas do porto, das pontes, do farol e do conselho): modelos de serviço, VMs, containers e funções, armazenamento, rede e balanceamento, zonas e regiões, escala automática, partição e consistência, quórum, disponibilidade e SLO, orçamento de erros, backup e recuperação, observabilidade, custo e permissões.
- 24 missões com bancadas de simulação (o resultado vem da conta, não de texto pronto): classificar responsabilidades, escala com fila, ilhas que caem, cabo cortado, quórum N/W/R, noves de disponibilidade, orçamento de erros, RPO/RTO, rastreamento de um incidente, conta do mês e privilégio mínimo.
- Lição antes de cada missão, previsão antes da bancada, pistas em degraus, revisão espaçada, conquistas, diário de bordo e projeto final com rubrica (o dossiê do posto de saúde).
- Diagnóstico para quem já sabe, português e inglês, conta opcional (Google, GitHub ou Microsoft) e certificado.

## Como mexer

| O quê | Onde | Depois rode |
| --- | --- | --- |
| Missões, lições e projeto final | `ferramentas/missoes_*.py`, `ferramentas/projeto_final.py` | `python3 ferramentas/gerar_missoes.py` |
| Arte em origami (cena, ilhas, falcão, ícones) | `ferramentas/arte/` | `python3 ferramentas/gerar_arte.py` e `node ferramentas/gerar_imagens.mjs` |
| Páginas de aula em texto | lidas das missões | `python3 ferramentas/gerar_aulas.py` |
| Ementa | `ementa/conteudo/` | `cd ementa && python3 scripts/gerar.py` |
| Motor e telas | `js/jogo/`, `css/jogo.css` | |

Não edite à mão o que é gerado (`conteudo/`, `img/ilhas/`, `aulas/`, `ementa/index.html`, o bloco de símbolos do `index.html`): o CI confere com `--conferir`.

## Testes

Com o site servido como em produção (a pasta do repositório em `/falcon-cloud/` e um `code-fauna/js/medicao.js` vazio ao lado):

```
npm i --no-save playwright axe-core
node testes/bancadas.test.mjs                                   # toda bancada tem meta alcançável
node testes/jogo.mjs http://localhost:8000/falcon-cloud/          # joga as 24 missões, diagnóstico, revisão, projeto e certificado
node testes/conta.mjs http://localhost:8000/falcon-cloud/         # conta opcional com o Supabase simulado
node testes/acessibilidade.mjs http://localhost:8000/falcon-cloud/ # axe WCAG 2.2 AA no computador, celular e 320 px
```

O job `conteudo` do CI (`.github/workflows/testes.yml`) roda tudo isso em cada PR. Acessibilidade: `ACESSIBILIDADE.md`. Auditoria de UI/UX: `AUDITORIA-UIUX.md`.

## Conta na nuvem

O progresso fica no navegador. Quem entra com uma conta guarda também na tabela `progresso_cloud` do Supabase da Code Fauna (`supabase/esquema.sql`, com RLS: cada pessoa só lê e grava a própria linha).

## Licenças

Código sob AGPL-3.0 (`LICENSE`); conteúdo educacional e arte sob CC BY-NC-SA 4.0 (`LICENSE-CONTEUDO`). Fontes Red Hat sob a OFL (`fontes/LICENSE-red-hat.txt`). Nome e logo seguem a política de marca da Code Fauna.
