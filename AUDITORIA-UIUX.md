# Auditoria de UI/UX · Falcon.cloud

Feita antes do PR do jogo completo (23/12/2026), seguindo o passo 7 do roteiro de jogo novo da Code Fauna.

## Como foi feita

- Capturas de todas as telas no computador (1280 × 900 e 1366 × 860), num celular (390 × 844) e em 320 px, em português e inglês, com e sem "reduzir movimento". São as mesmas telas do teste de acessibilidade (variável `PRINTS`) e do teste que joga o jogo inteiro.
- Três rodadas de **crítica cega**: um revisor que não fez o jogo olhou só as imagens e a direção de arte do GDD ("ilhas flutuantes, arquitetura futurista e diagramas de dependências", em origami) e respondeu o que estava feio, estranho, quebrado ou confuso. A cada rodada, tudo de gravidade alta e média foi corrigido antes da seguinte.
- Heurísticas de Nielsen, hierarquia, consistência, estados dos componentes, toque, fluxos completos e textos, tela por tela.
- Prints finais em `docs/auditoria/`.

## Rodada 1 · reprovado

| Problema | Gravidade | O que foi feito |
| --- | --- | --- |
| O retorno ("Certo!", "Ainda não") e o botão de pista ficavam escondidos atrás do botão fixo; o texto passava por baixo da barra de progresso | Alta | A barra mora dentro do topo; o conteúdo tem folga embaixo e a página rola até cada retorno novo |
| Caixa vazia de borda preta nas etapas sem bancada | Alta | O bloco da bancada some quando está vazio |
| Albatroz (Capitão Brás) fraco: corpo fino, cabeça sem pescoço; retrato mostrava só bico e asa | Alta | Albatroz redesenhado (cabeça grande, pescoço, peito fundo) e retrato próprio em busto |
| A ilha ao lado da lição e da missão era um adesivo parado | Alta | O Falcon fica pousado na ilha do mundo e reage: comemora no acerto, pensa no erro |
| Certificado bloqueado era uma tela vazia | Alta | Prévia com as 12 ilhas, que acendem a cada mundo concluído |
| Projeto final sem cena | Alta | A cena do arquipélago abre o projeto; o erro crítico diz em qual pergunta está |
| A resposta certa estava na letra A em 40 de 51 perguntas, e quase sempre era a mais longa | Alta (pedagógica) | A posição da certa varia (sorteio fixo por pergunta no gerador) e 42 alternativas erradas foram reescritas com o mesmo tamanho e um raciocínio plausível |
| Título "Nível" com contorno de foco; falcão do resultado de pé sobre confete | Média | Foco do título sem contorno (ele recebe o foco só para o leitor de tela); o Falcon pousa na ilha do mundo |
| Barra de proporção do diário cheia com 0% | Média | Barra com trilho visível e preenchimento mostarda |
| Conquistas com cara de painel administrativo | Média | Selos de papel dobrado em seis facetas e etiquetas com canto dobrado |
| Retratos com fundos diferentes | Média | Os três retratos com o mesmo céu e o mesmo enquadramento |

## Rodada 2 · "reprovado por pouco"

| Problema | Gravidade | O que foi feito |
| --- | --- | --- |
| A cabeça do falcão do resultado invadia o título; dois falcões na tela | Alta | Falcão menor e mais baixo; o da lateral sai durante o resultado |
| Retratos de Lina e Brás eram recortes da arte de corpo inteiro | Alta | Brás ganhou um busto desenhado para 60 px; Lina aparece inteira, com a cauda bifurcada |
| Pontes do mapa terminavam no ar | Média | Pontes calculadas a partir do convés de cada ilha (unidades de contêiner), encostando nas duas |
| Botão de pista continuava depois do acerto | Média | Some quando a pessoa acerta sem pista |
| Falcão do retorno flutuando sobre uma sombra | Média | Pousa num poleiro de papel |
| Cabeçalho do celular ocupando 150 px fixos; título cortado em 320 px | Média | Topo do celular rola com a página; nas telas focadas, o contador fica e a trilha vai para o leitor de tela |
| Botão primário com cara de desativado no hover | Média | Hover mais escuro, não mais claro |

## Rodada 3 · aprovado com ajustes menores

| Problema | Gravidade | O que foi feito |
| --- | --- | --- |
| Retrato do Brás sem olho legível | Alta | Olho maior e recorte mais perto da cabeça e do bico |
| Barra de progresso cheia com "Missão 1/24" ao lado | Média | O contador diz "Missão 11/24 · passo 8 de 11", e a barra se chama "Andamento desta missão" |
| "Nível: Transferir" era jargão | Média | "Você leva a ideia a um caso novo" (e os outros dois níveis no mesmo tom) |
| "‹" e "×" lado a lado sem rótulo no celular | Média | Nas telas focadas do celular fica só o "×" (fechar); a volta à Code Fauna está no início |
| Mastro da bandeira na ilha parecia um palito | Média | Removido; o andamento fica na barra e no contador |
| "Erro crítico na pergunta 3 e 6" | Baixa | Concordância certa no plural |

## Ficou para depois, e por quê

- **Nomes dos atos e das ilhas em inglês** ("Recognise", "Cloud", "Compute"): é a identidade bilíngue da Code Fauna (os mundos têm nome em inglês em todos os jogos) e cada um vem acompanhado da explicação em português.
- **Coluna lateral vazia abaixo da ilha em telas altas**: a ilha acompanha a rolagem (fica fixa no topo da coluna), então o vazio só aparece com a página parada no começo. Encher a coluna com outra coisa competiria com a pergunta.
- **Tabelas do diário e da rubrica com meia largura**: são tabelas curtas de números; esticar piora a leitura.
- **Exemplo resolvido sem diagrama**: as bancadas logo depois mostram o diagrama vivo; um desenho fixo repetiria a bancada.

## Pronto quando

Sem pendência alta ou média, 0 problemas no axe nas três larguras e o jogo inteiro jogado pelo teste. Prints em `docs/auditoria/`.
