# Site institucional da Agência KWF

Site estático em HTML e CSS, construído sobre o Design System KWF ("Stealth Architect").

## Estrutura

- `site/` é o site pronto para publicar. Suba o conteúdo dessa pasta na raiz do domínio.
- `src/pages/` tem o conteúdo de cada página (home única com Clientes, Serviços, Como funciona, Sobre e Aplicação, mais Blog, páginas legais e 404).
- `src/blog/` tem os artigos do blog, um arquivo por artigo.
- `build.py` junta conteúdo, cabeçalho, rodapé e SEO e gera a pasta `site/`.

## Como editar

1. Altere o arquivo em `src/pages/` ou `src/blog/`.
2. Rode `python3 build.py`.
3. Publique a pasta `site/`.

Para um artigo novo, copie um arquivo de `src/blog/`, troque o bloco `<!--meta ... -->` (título, descrição, `path`, data, categoria, capa) e o texto. O índice do blog, a home e o `sitemap.xml` se atualizam sozinhos. As capas ficam em `site/assets/img/` no tamanho 1200 × 675.

## Antes de publicar

- Conferir o domínio em `SITE_URL` no `build.py`. O formulário de aplicação é o embed do Leadscan (`leads.agenciakwf.com.br/site-agenciakwf`) e o envio dispara o evento `form_submit` no GTM.
- As páginas legais citam sede em Angra dos Reis e e-mails `@agenciakwf.com.br`, enquanto o CNPJ é de Itaguaí. Alinhar antes de subir.
- Hospedagem: qualquer host estático serve (Hostinger, Cloudflare Pages, Netlify, Vercel). Configure `404.html` como página de erro.

## Publicação

- **Site no ar:** Hostinger, domínio `agenciakwf.com.br`. Os arquivos da pasta `site/` vão para `public_html` um por um, sem apagar as pastas dos subdomínios `central/` e `kencosaude/`.
- **GitHub Actions:** cada push na `main` roda `python build.py` e publica `site/` no branch `deploy` (com o `.cpanel.yml` herdado do site antigo).

## Para ver no computador

Dentro de `site/`, rode `python -m http.server 8000` e abra `http://localhost:8000`.
