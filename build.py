#!/usr/bin/env python3
"""
Gerador estático do site institucional da Agência KWF.

Como usar:
    python3 build.py

Lê as páginas em src/pages/*.html e os artigos em src/blog/*.html,
aplica o layout (cabeçalho, rodapé, SEO) e grava o site pronto em site/.
Cada arquivo de conteúdo começa com um bloco de metadados em JSON:

    <!--meta
    {"title": "...", "description": "...", "path": "metodo/", "nav": "metodo"}
    -->

Para publicar um artigo novo: copie um arquivo de src/blog/, troque os
metadados e o conteúdo e rode o build. O índice do blog, a home e o
sitemap são atualizados sozinhos.
"""
import json, re, html, os, shutil
from pathlib import Path
from datetime import date

SITE_URL = "https://agenciakwf.com.br"        # domínio final, sem barra no fim
SITE_NAME = "Agência KWF"
DIAG_PATH = "#aplicacao"
GTM_ID = "GTM-M4LXPRRS"  # Google Tag Manager

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "site"

NAV = [
    ("clientes", "Clientes", "#clientes"),
    ("como-funciona", "Como funciona", "#como-funciona"),
    ("servicos", "Serviços", "#servicos"),
    ("ferramentas", "Ferramentas", "#ferramentas"),
    ("sobre", "Sobre", "#sobre"),
    ("blog", "Blog", "blog/"),
]


def asset_v(rel):
    """Versão do arquivo na URL, para o navegador não servir CSS/JS antigo do cache."""
    p = OUT / rel
    return str(int(p.stat().st_mtime)) if p.exists() else "0"


def minify_css():
    """Gera kwf.min.css: tira comentários e espaços. A página usa o arquivo mínimo."""
    css = (OUT / "assets/css/kwf.css").read_text(encoding="utf-8")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    css = css.replace(";}", "}")
    (OUT / "assets/css/kwf.min.css").write_text(css.strip(), encoding="utf-8")


META_RE = re.compile(r"<!--meta\s*(\{.*?\})\s*-->", re.S)


def read(p):
    txt = p.read_text(encoding="utf-8")
    m = META_RE.search(txt)
    meta = json.loads(m.group(1)) if m else {}
    body = META_RE.sub("", txt, count=1).strip()
    return meta, body


def rel_root(path):
    depth = path.strip("/").count("/") + 1 if path.strip("/") else 0
    return "../" * depth if depth else "./"


AC = ' aria-current="page"'


def header(active, r):
    links = "\n".join(
        f'        <a href="{r}{href}"{AC if key == active else ""}>{label}</a>'
        for key, label, href in NAV
    )
    mlinks = "\n".join(f'    <a href="{r}{href}">{label}</a>' for key, label, href in NAV)
    return f"""<a class="skip" href="#conteudo">Pular para o conteúdo</a>
<header class="header">
  <div class="container header__inner">
    <a class="brand" href="{r}" aria-label="Agência KWF, página inicial">
      <img src="{r}assets/img/logo-kwf.webp" alt="" width="40" height="40">
      <span class="brand__txt"><span class="brand__name">Agência KWF</span></span>
    </a>
    <nav class="nav" aria-label="Principal">
{links}
    </nav>
    <a class="btn btn--primary btn--sm header__cta" href="{r}{DIAG_PATH}">Aplicar</a>
    <button class="menu-btn" type="button" aria-label="Abrir menu" aria-expanded="false" aria-controls="menu-mobile">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
    </button>
  </div>
</header>
<nav class="mobile-nav" id="menu-mobile" aria-label="Menu">
    <a href="{r}">Início</a>
{mlinks}
    <a class="btn btn--primary btn--lg" href="{r}{DIAG_PATH}">Aplicar para conversar</a>
</nav>"""


def footer(r):
    y = date.today().year
    return f"""<footer class="footer">
  <div class="container">
    <div class="footer__grid">
      <div>
        <a class="brand" href="{r}"><img src="{r}assets/img/logo-kwf.webp" alt="" width="40" height="40" loading="lazy"><span class="brand__txt"><span class="brand__name">Agência KWF</span><span class="brand__tag">Know What to Focus</span></span></a>
        <p class="small mt-16" style="max-width:340px">Inteligência artificial no funil de aquisição de empresas que querem crescer com previsibilidade.</p>
      </div>
      <div>
        <p class="footer__t">A KWF</p>
        <ul>
          <li><a href="{r}#clientes">Clientes</a></li>
          <li><a href="{r}#como-funciona">Como funciona</a></li>
          <li><a href="{r}#servicos">Serviços</a></li>
          <li><a href="{r}#ferramentas">Ferramentas</a></li>
          <li><a href="{r}#sobre">Sobre</a></li>
        </ul>
      </div>
      <div>
        <p class="footer__t">Conteúdo</p>
        <ul>
          <li><a href="{r}blog/">Blog</a></li>
          <li><a href="{r}{DIAG_PATH}">Aplicar para conversar</a></li>
        </ul>
      </div>
      <div>
        <p class="footer__t">Legal</p>
        <ul>
          <li><a href="{r}politica-privacidade/">Política de Privacidade</a></li>
          <li><a href="{r}termo-de-uso/">Termo de Uso</a></li>
        </ul>
      </div>
    </div>
    <div class="footer__bottom">
      <span>© {y} K.W.F Assessoria e Serviços Digitais Ltda. Itaguaí, RJ.</span>
      
    </div>
  </div>
</footer>"""


def contato_email():
    """E-mail público de contato: arquivo contato-email.txt ao lado do build, ou variável KWF_CONTATO_EMAIL."""
    arq = ROOT / "contato-email.txt"
    valor = arq.read_text(encoding="utf-8").strip() if arq.exists() else os.environ.get("KWF_CONTATO_EMAIL", "").strip()
    return valor if "@" in valor else ""


CONTATO_EMAIL = contato_email()
PERFIS = [
    "https://www.instagram.com/agenciakwf/",
    "https://www.linkedin.com/company/agenciakwf/",
]
ORG_ID = f"{SITE_URL}/#organizacao"
SERVICOS = [
    ("Sistema de Aquisição de Novos Clientes com IA",
     "Implantação do funil completo, do anúncio ao fechamento, com inteligência artificial em cada etapa: "
     "atração, atendimento no WhatsApp, qualificação e medição de cada cliente."),
    ("Ferramentas para otimizar aquisição e operação",
     "Desenvolvimento sob medida de dashboards, equipes de agentes de IA, clones de IA e controles de projeto e financeiro."),
    ("Consultoria de IA para Empresas",
     "Análise da aquisição de clientes para encontrar os gaps onde um Sistema de Aquisição com IA pode potencializar os resultados."),
]


def org_schema():
    org = {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "@id": ORG_ID,
        "name": SITE_NAME,
        "alternateName": "KWF",
        "legalName": "K.W.F Assessoria e Serviços Digitais Ltda",
        "slogan": "Know What to Focus",
        "url": SITE_URL,
        "logo": f"{SITE_URL}/icon-512.png",
        "image": f"{SITE_URL}/assets/img/og-kwf.jpg",
        "description": "Implementa sistemas de aquisição de clientes com inteligência artificial para empresas que já investem em marketing.",
        "sameAs": PERFIS,
        "address": {"@type": "PostalAddress", "addressLocality": "Itaguaí", "addressRegion": "RJ", "addressCountry": "BR"},
        "founder": {"@type": "Person", "name": "Mauricio Yudi"},
        "areaServed": {"@type": "Country", "name": "Brasil"},
        "knowsAbout": ["Aquisição de clientes", "Inteligência artificial", "Funil de vendas", "Tráfego pago",
                       "Agentes de IA", "Automação de atendimento no WhatsApp", "Dashboards de marketing"],
        "contactPoint": {"@type": "ContactPoint", "contactType": "Atendimento comercial",
                         "url": f"{SITE_URL}/#aplicacao", "availableLanguage": "Portuguese"},
        "hasOfferCatalog": {
            "@type": "OfferCatalog", "name": "Soluções da Agência KWF",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "description": d,
                                                    "provider": {"@id": ORG_ID}, "areaServed": "BR"}}
                for n, d in SERVICOS
            ],
        },
    }
    if CONTATO_EMAIL:
        org["email"] = CONTATO_EMAIL
        org["contactPoint"]["email"] = CONTATO_EMAIL
    return org


def website_schema():
    return {
        "@context": "https://schema.org", "@type": "WebSite", "@id": f"{SITE_URL}/#site",
        "url": f"{SITE_URL}/", "name": SITE_NAME, "inLanguage": "pt-BR", "publisher": {"@id": ORG_ID},
    }


def breadcrumb(itens):
    """itens: lista de (nome, caminho) do início até a página atual."""
    return {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{SITE_URL}/{p}"}
            for i, (n, p) in enumerate(itens)
        ],
    }


def page(meta, body):
    path = meta.get("path", "")
    r = rel_root(path)
    url = f"{SITE_URL}/{path}"
    title = meta["title"]
    full_title = title if meta.get("raw_title") else f"{title} | {SITE_NAME}"
    desc = meta.get("description", "")
    og_img = f"{SITE_URL}/assets/img/{meta.get('og_image', 'og-kwf.jpg')}"
    schemas = [org_schema(), website_schema()] if path == "" and not meta.get("file") else []
    schemas += meta.get("schema", [])
    schema_html = "\n".join(
        f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>' for s in schemas
    )
    robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else ""
    # imagem principal da página (LCP): o navegador começa a baixar antes do CSS
    pre = meta.get("preload_img")
    if pre:
        srcset = ", ".join(f"{r}assets/img/{f} {w}" for f, w in pre["srcset"])
        robots += (f'\n<link rel="preload" as="image" href="{r}assets/img/{pre["srcset"][0][0]}" '
                   f'imagesrcset="{srcset}" imagesizes="{pre["sizes"]}" fetchpriority="high">')
    body = body.replace("{{root}}", r).replace("{{diag}}", f"{r}{DIAG_PATH}")
    return f"""<!doctype html>
<html lang="pt-BR" class="no-js">
<head>
<meta charset="utf-8">
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','{GTM_ID}');
function gtag(){{dataLayer.push(arguments);}}</script>
<!-- End Google Tag Manager -->
<script>document.documentElement.className="js"</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
{robots}
<meta property="og:type" content="{meta.get('og_type', 'website')}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:locale" content="pt_BR">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:image" content="{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0F0F0F">
<link rel="icon" href="{r}favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="{r}icon-32.png">
<link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="manifest" href="{r}site.webmanifest">
<link rel="preload" href="{r}assets/fonts/inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/css/kwf.min.css?v={asset_v('assets/css/kwf.min.css')}">
{schema_html}
</head>
<body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
{header(meta.get("nav"), r)}
<main id="conteudo">
{body}
</main>
{footer(r)}
<div class="sticky-cta"><a class="btn btn--primary btn--lg" href="{r}{DIAG_PATH}">Aplicar para conversar <span class="arrow">→</span></a></div>
<script src="{r}assets/js/site.js?v={asset_v('assets/js/site.js')}" defer></script>
</body>
</html>
"""


def post_card(p, r):
    return f"""<a class="post-card reveal" href="{r}{p['path']}">
  <div class="post-card__img"><img src="{r}assets/img/{p['cover']}" alt="{html.escape(p['cover_alt'])}" width="1200" height="675" loading="lazy"></div>
  <p class="post-card__meta">{p['category']}<span>·</span>{p['read']} de leitura</p>
  <h3 class="post-card__title">{p['title']}</h3>
  <p class="post-card__ex">{p['excerpt']}</p>
</a>"""


def main():
    # limpa HTML antigo, preserva assets
    for d in OUT.iterdir():
        if d.name not in ("assets", "favicon.ico", ".htaccess"):
            shutil.rmtree(d) if d.is_dir() else d.unlink()

    # arquivos fixos da raiz (llms.txt, ícones, manifest, .well-known); {{CONTATO_EMAIL}} vira o e-mail público
    estatico = SRC / "static"
    if estatico.exists():
        for f in estatico.rglob("*"):
            if f.is_dir():
                continue
            destino = OUT / f.relative_to(estatico)
            destino.parent.mkdir(parents=True, exist_ok=True)
            if f.suffix in (".txt", ".webmanifest"):
                texto = f.read_text(encoding="utf-8")
                if "{{CONTATO_EMAIL}}" in texto:
                    if CONTATO_EMAIL:
                        texto = texto.replace("{{CONTATO_EMAIL}}", CONTATO_EMAIL)
                    else:
                        texto = "\n".join(l for l in texto.splitlines() if "{{CONTATO_EMAIL}}" not in l) + "\n"
                if f.name == "security.txt" and "Contact:" not in texto:
                    continue  # sem contato o security.txt não vale; não publica
                destino.write_text(texto, encoding="utf-8", newline="\n")
            else:
                shutil.copyfile(f, destino)

    minify_css()
    posts = []
    for f in sorted((SRC / "blog").glob("*.html")):
        meta, body = read(f)
        meta["_body"] = body
        posts.append(meta)
    posts.sort(key=lambda m: m["date"], reverse=True)

    pages = []
    for f in sorted((SRC / "pages").glob("*.html")):
        meta, body = read(f)
        pages.append((meta, body))

    def write(meta, body):
        path = meta.get("path", "")
        if meta.get("file"):
            target = OUT / meta["file"]
        else:
            target = OUT / path / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page(meta, body), encoding="utf-8")

    for meta, body in pages:
        r = rel_root(meta.get("path", ""))
        if meta.get("path") == "blog/":
            meta.setdefault("schema", [])
            meta["schema"] += [
                {"@context": "https://schema.org", "@type": "Blog", "name": meta["title"], "url": f"{SITE_URL}/blog/",
                 "description": meta.get("description", ""), "inLanguage": "pt-BR", "publisher": {"@id": ORG_ID},
                 "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": f"{SITE_URL}/{p['path']}",
                               "datePublished": p["date"]} for p in posts]},
                breadcrumb([("Início", ""), ("Blog", "blog/")]),
            ]
        if "{{posts_all}}" in body:
            body = body.replace("{{posts_all}}", "\n".join(post_card(p, r) for p in posts))
        if "{{posts_recent}}" in body:
            body = body.replace("{{posts_recent}}", "\n".join(post_card(p, r) for p in posts[:3]))
        write(meta, body)

    for p in posts:
        r = rel_root(p["path"])
        others = [o for o in posts if o is not p][:2]
        more = "\n".join(post_card(o, r) for o in others)
        url = f"{SITE_URL}/{p['path']}"
        p.setdefault("schema", [])
        p["schema"].insert(0, {
            "@context": "https://schema.org", "@type": "BlogPosting",
            "headline": p["title"], "description": p["description"],
            "datePublished": p["date"], "dateModified": p.get("updated", p["date"]),
            "author": {"@type": "Person", "name": "Mauricio Yudi", "jobTitle": "Fundador da Agência KWF"},
            "publisher": {"@type": "Organization", "@id": ORG_ID, "name": SITE_NAME, "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/icon-512.png"}},
            "image": f"{SITE_URL}/assets/img/{p['cover']}", "mainEntityOfPage": url, "inLanguage": "pt-BR",
        })
        p["schema"].append(breadcrumb([("Início", ""), ("Blog", "blog/"), (p["title"], p["path"])]))
        p["og_type"] = "article"
        p["og_image"] = p["cover"]
        body = p["_body"].replace("{{more_posts}}", more)
        write(p, body)

    # sitemap + robots
    urls = [m.get("path", "") for m, _ in pages if not m.get("noindex") and not m.get("file")]
    urls += [p["path"] for p in posts]
    today = date.today().isoformat()
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        sm.append(f"  <url><loc>{SITE_URL}/{u}</loc><lastmod>{today}</lastmod></url>")
    sm.append("</urlset>")
    (OUT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")
    robos_ia = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
                "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot"]
    linhas = ["# Buscadores e assistentes de IA podem ler o site inteiro.", "User-agent: *", "Allow: /", ""]
    for bot in robos_ia:
        linhas += [f"User-agent: {bot}", "Allow: /", ""]
    linhas += [f"Sitemap: {SITE_URL}/sitemap.xml", f"# Resumo para IA: {SITE_URL}/llms.txt"]
    (OUT / "robots.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"ok: {len(pages)} páginas, {len(posts)} artigos, {len(urls)} URLs no sitemap")


if __name__ == "__main__":
    main()
