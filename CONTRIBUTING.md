# Como contribuir

1. Abra uma issue contando o que quer mudar (erro de conteúdo, tradução, acessibilidade, ideia de missão).
2. Faça um fork, crie uma branch com nome descritivo e mande um pull request para a `main`.
3. Textos da ementa ficam em `ferramentas/conteudo.py`: edite lá e rode `python3 ferramentas/gerar_pagina.py` para regravar o `index.html`.
4. Rode `node testes/e2e.js` com a página servida localmente. O check `conteudo` do CI precisa passar.

Regras de conteúdo: todo texto em português e inglês (`data-pt` e `data-en`); rigor estatístico acima de efeito visual; números de missões sempre rotulados como cenários simulados; todo gráfico com título, unidades e alternativa em texto ou tabela; cor nunca como único sinal; linguagem simples, pensada para quem só tem a aritmética da escola. O currículo segue o GDD do Finch.stat no hub da Code Fauna: mudanças de currículo começam lá.

Ao contribuir, você concorda em licenciar o código sob AGPL-3.0 e o conteúdo sob CC BY-NC-SA 4.0.
