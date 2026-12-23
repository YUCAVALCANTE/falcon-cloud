# Segurança

Encontrou uma falha? Não abra uma issue pública. Use **Security → Report a vulnerability** neste repositório no GitHub (aviso privado).

## O que a página faz para se proteger

- **Sem dados pessoais.** Não há login, cookies, formulários nem rastreamento. Só ficam no navegador a escolha de idioma e a de pausar animações (localStorage).
- **Content Security Policy** em todas as páginas: nenhum script ou estilo inline, tudo servido do próprio site, sem conexões externas.
- **Fontes locais**, sem chamadas a serviços de terceiros.
- **CI só de leitura** (`permissions: contents: read`), com a action de checkout fixada por hash e sem credenciais persistidas.
- **Branch main protegida** por ruleset (`docs/github/ruleset-finch-stat.json`): PR obrigatório, check `conteudo` verde, sem force push e sem exclusão.
