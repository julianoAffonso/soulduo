# Site do Soul Duo

Site da dupla Soul Duo (pop e rock acústico): páginas prontas no GitHub Pages e o pedido de orçamento em um Worker do Cloudflare.

## Como mudar

- **Músicas:** `conteudo/musicas.txt`, uma por linha (`título | artista`).
- **Textos, vídeos e perguntas:** `construir.py`.
- **Aparência:** `docs/estilo.css`. **Lista de músicas, vídeos e formulário:** `docs/site.js`.

Depois rode `python3 construir.py`, confira com `python3 testes/site.py` (precisa do Playwright e do Node) e envie. O GitHub publica a pasta `docs/` sozinho. Não edite os `.html` à mão: eles são gerados.

## Pedido de orçamento

O formulário envia para um Worker do Cloudflare, mantido em um repositório privado; o endereço dele fica em `conteudo/orcamento.txt`. Nenhum dado de cliente fica aqui. O teste do site usa esse Worker e só roda com os dois projetos lado a lado.

## Créditos

Fontes [Big Shoulders](https://github.com/xotypeco/big_shoulders) e [Hanken Grotesk](https://github.com/marcologous/hanken-grotesk), com licença OFL. O nome e o logotipo são do Soul Duo.
