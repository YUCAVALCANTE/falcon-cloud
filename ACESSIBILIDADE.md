# Acessibilidade · Falcon.cloud

Meta: WCAG 2.2 nível AA no jogo, nas aulas em texto e na ementa.

## Como é conferido

- **`testes/acessibilidade.mjs`** (roda no CI, job `conteudo`): axe-core com as regras WCAG 2.0, 2.1 e 2.2 A/AA e as boas práticas, no computador (1280 × 900), num celular emulado (iPhone 13) e numa tela de 320 px. Telas auditadas: início na primeira visita e com progresso, ficha de uma ilha do mapa, os quatro passos da lição (ideia, palavra nova, exemplo resolvido, conferência com erro e com acerto), a etapa com previsão, **uma missão de cada um dos 11 tipos de bancada** aberta na etapa em que a bancada aparece, retorno de erro e de acerto, diagnóstico (pergunta, retorno e resultado), diário de bordo, revisão espaçada, certificado, projeto final (com nota e retornos), ajustes, início em inglês, índice das aulas, duas aulas, a ementa e a página 404.
- O mesmo teste confere **rolagem horizontal** (reflow, 1.4.10), **alvos de toque menores que 24 px** (2.5.8; links no meio do texto são exceção), **foco visível** em tudo que o Tab alcança (2.4.7 e 2.4.11) e que, com **"reduzir movimento"**, o Falcon, a página que vira e a festa de papel ficam parados.
- **`ementa/scripts/acessibilidade.mjs`**: o site da ementa em português e inglês, com e sem animação, nas três larguras.
- **`testes/jogo.mjs`** joga o jogo inteiro só com o que a pessoa vê e roda o axe em cada tela que abre (início, diário, lição, as 24 missões, diagnóstico, projeto, certificado e revisão).

Resultado na última execução: **0 problemas** nas três larguras; 670 verificações certas no teste que joga.

## Decisões de acessibilidade

- Tudo funciona com teclado: as bancadas usam botões, caixas de marcar e campos de verdade (nada de arrastar sem alternativa); as escolhas são grupos de botões com `aria-pressed`/`role=radio`.
- Toda bancada tem o resultado também em texto (painel de números e frase de estado com `aria-live`), e os gráficos têm descrição; cor nunca é a única pista (alertas têm palavra e borda).
- Retornos de acerto e erro são anunciados (`role=status` e `alert`) e a página rola até eles, sem ficar atrás do topo nem do botão fixo.
- O desenho do Falcon, das ilhas e da cena é decorativo (`aria-hidden`); o que a cena conta está escrito ao lado.
- Contraste conferido pelo axe com a paleta de papel: texto laranja usa `#a24a1c` e botões laranja `#b8541f` com texto branco.
- Botão "reduzir movimento" nos ajustes, além de respeitar a preferência do sistema; texto maior e alto contraste nos ajustes.
- Português e inglês com `lang` certo em cada trecho (os nomes das ilhas são em inglês e levam `lang="en"`).

## O que o teste automático não cobre

Testes com pessoas e com leitores de tela (NVDA, VoiceOver, TalkBack) ainda são necessários antes de declarar conformidade total.
