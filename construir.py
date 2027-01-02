#!/usr/bin/env python3
"""Gera as páginas do site em docs/ (a pasta que o GitHub Pages publica). Só usa a biblioteca padrão.

python3 construir.py
"""
import datetime, html, json, pathlib, re, urllib.parse

RAIZ = pathlib.Path(__file__).parent
SAIDA = RAIZ / "docs"
SITE = "https://www.soulduo.com.br"
API = (RAIZ / "conteudo/orcamento.txt").read_text().strip()
FONE, FONE_TXT, EMAIL = "551151960156", "(11) 5196-0156", "oi@soulduo.com.br"
INSTA, CANAL = "https://www.instagram.com/_soulduo/", "https://www.youtube.com/channel/UC963UqGzeW97DLnYmkCwj5w"
LISTA = "https://open.spotify.com/playlist/4IQg83tN66cXUM7YmUhifU"
e = html.escape


def zap(texto):
    return f"https://wa.me/{FONE}?text={urllib.parse.quote(texto)}"


ZAP = zap("Olá! Vim pelo site do Soul Duo.")


# ---------- conteúdo ----------
def musicas():
    grupo, lista = "internacional", []
    for linha in (RAIZ / "conteudo/musicas.txt").read_text().splitlines():
        if linha.startswith("== "):
            grupo = linha[3:]
        elif " | " in linha and not linha.startswith("#"):
            titulo, artista = linha.split(" | ")
            lista.append((titulo.strip(), artista.strip(), grupo))
    return lista


MUSICAS = musicas()
POR_NOME = {m[0]: m for m in MUSICAS}

# código do YouTube, título, artista, data de envio, segundos
VIDEOS = [
    ("2sWIMx_riQk", "Under Pressure", "Queen e David Bowie", "2022-10-25T20:00:41-07:00", 194),
    ("VE5vjhQSRhE", "Take on Me", "a-ha", "2022-10-25T21:04:31-07:00", 105),
    ("TSQPQm8IZvk", "Losing My Religion", "R.E.M.", "2022-10-25T20:42:34-07:00", 170),
    ("0HKX_ej2rLc", "A Little Respect", "Erasure", "2022-10-25T19:43:42-07:00", 119),
    ("hWdDG2XGtJg", "Hey Tonight", "Creedence Clearwater Revival", "2022-10-25T20:19:15-07:00", 146),
    ("_LVzJoi95OQ", "Man in the Box", "Alice in Chains", "2022-10-25T20:31:43-07:00", 200),
    ("XikHn4FjsZ4", "Come As You Are", "Nirvana", "2022-10-25T20:50:21-07:00", 105),
    ("VqPQhdSgYCA", "Better Be Home Soon", "Crowded House", "2022-10-25T13:01:44-07:00", 168),
    ("RYfAx1LtwUs", "Por Onde Andei", "Nando Reis", "2022-11-04T10:33:17-07:00", 226),
    ("wfW5fkKpzIo", "I Want to Break Free", "Queen", "2022-11-04T10:17:40-07:00", 191),
    ("BK9IY5qfNW4", "Beds Are Burning", "Midnight Oil", "2022-11-04T10:05:21-07:00", 245),
]
COMPILADO = ("hBPXJa87Aso", "Compilação ao vivo", "Vários artistas", "2022-11-04T11:47:45-07:00", 105)
RESUMO = ("HtxygXbN0QM", "O melhor do pop & rock em versões acústicas", "Soul Duo", "2024-05-05T11:13:31-07:00", 379)

# em que segundo do vídeo principal começa cada música (os nomes aparecem escritos na tela)
MOMENTOS = {"Everybody Wants to Rule the World": 5, "Camila, Camila": 33, "À Sua Maneira": 97, "It's a Heartache": 127, "Sonífera Ilha": 157, "Fullgás": 222,
            "Suspicious Minds": 252, "Tempo Perdido": 282, "To Be With You": 317}
# música: (vídeo, segundo). Quem tem vídeo próprio usa o próprio.
ONDE = {**{m: (RESUMO[0], t) for m, t in MOMENTOS.items()}, **{v[1]: (v[0], 0) for v in VIDEOS}}

PERGUNTAS = {
    "duracao": ("Quanto tempo dura a apresentação?", "Até 4 horas de música ao vivo. No pedido de orçamento você escolhe 1, 2, 3 ou 4 horas, ou deixa para definir depois."),
    "regiao": ("Em quais cidades o Soul Duo toca?", "Nossa trajetória é em São Paulo e no ABC. Se o seu evento for em outra cidade, informe no pedido e confirmamos na proposta."),
    "preco": ("Quanto custa contratar o Soul Duo?", "O valor depende da data, da cidade, da duração e da estrutura do local. Preencha o pedido de orçamento e enviamos uma proposta para o seu evento."),
    "musica": ("Posso pedir uma música que não está na lista?", "Pode. Escreva o nome da música no pedido de orçamento e respondemos junto com a proposta."),
    "som": ("O local precisa ter equipamento de som?", "Não necessariamente. Levamos estrutura completa para a apresentação. Conte no pedido o que o local já tem, para planejarmos juntos."),
    "contrato": ("A contratação tem contrato?", "Sim. Todas as negociações são fechadas com contrato formal."),
    "cerimonia": ("Vocês tocam na cerimônia de casamento?", "Sim. No pedido você marca os momentos com música ao vivo: cerimônia, recepção, jantar e festa."),
}

# elogios de verdade, de outras pessoas, com as palavras delas: (texto, quem, onde, endereço)
ELOGIOS = [
    ("Eu recomendo… vcs já são cartas marcadas em nossos eventos", "Clau R.", "Instagram", "https://www.instagram.com/_soulduo/p/CmRnxIUrRr4/"),
    ("Parabéns ao Soul Duo pela música ao vivo no sábado, recomendamos!!", "André L.", "Google", "https://www.google.com/maps/search/?api=1&query=Santa+Augusta+Bar&query_place_id=ChIJA05vCTVZzpQR80hhCc3f2to"),
    ("É sempre um presente estar com vocês e ouvir o melhor da música.", "Ro S.", "Instagram", "https://www.instagram.com/_soulduo/p/CvYoVLWMAEx/"),
    ("Vcs já são família", "Andrea O.", "Instagram", "https://www.instagram.com/_soulduo/p/CmRnxIUrRr4/"),
    ("Legal! Doses boas de música de qualidade", "Ro S.", "Instagram", "https://www.instagram.com/_soulduo/reel/CvZ4__IM-a3/"),
    ("Vcs são feras", "Clau R.", "Instagram", "https://www.instagram.com/_soulduo/reel/Cpl2y2KD7BI/"),
    ("Apoio porque vcs são demais!", "Ro S.", "Instagram", "https://www.instagram.com/_soulduo/reel/Cpl2y2KD7BI/"),
    ("Vcs são toppppp", "Clau R.", "Instagram", "https://www.instagram.com/_soulduo/reel/C6mPIuyS7FS/"),
    ("sempre um super-prazer estar com vocês", "Ro S.", "Instagram", "https://www.instagram.com/_soulduo/reel/Cvav7FFMKM_/"),
]

EVENTOS = {
    "musica-para-casamento": dict(
        menu="Casamento", titulo="Música ao vivo para casamento em São Paulo e ABC | Soul Duo", h1="Música ao vivo para o seu casamento",
        desc="Voz, violão e percussão na cerimônia, na recepção, no jantar e na festa. Pop & rock acústico para casamentos em São Paulo e no ABC. Peça um orçamento.",
        chamada="Voz, violão e percussão, da cerimônia à festa.", tipo="Casamento",
        texto=["Vocês escolhem os momentos com música ao vivo e montamos o repertório com a cara do casal. O formato em dupla cabe tanto em um jantar para a família quanto em uma festa grande."],
        sub="Uma trilha para cada momento", blocos=[
            ("Cerimônia", "Versões calmas, com voz e violão em destaque.", ["Hunting High and Low", "Dust in the Wind", "O Segundo Sol"]),
            ("Recepção", "Música em volume de conversa, enquanto os convidados chegam.", ["Better Be Home Soon", "Ventura Highway", "All Star"]),
            ("Jantar", "Clássicos que todo mundo reconhece, sem disputar com a mesa.", ["Wicked Game", "Losing My Religion", "Por Onde Andei"]),
            ("Festa", "Refrões para cantar junto.", ["Suspicious Minds", "Crazy Little Thing Called Love", "Anna Júlia"])],
        faq=["cerimonia", "musica", "duracao", "som", "contrato"]),
    "musica-para-evento-corporativo": dict(
        menu="Evento corporativo", titulo="Música ao vivo para eventos corporativos em São Paulo | Soul Duo", h1="Música ao vivo para o evento da sua empresa",
        desc="Dupla de pop & rock acústico para confraternizações e eventos corporativos em São Paulo e no ABC. Contrato formal, pontualidade e estrutura completa.",
        chamada="Contrato formal, pontualidade e estrutura completa.", tipo="Evento corporativo ou confraternização",
        texto=["Confraternização, coquetel ou jantar da equipe: a dupla ocupa pouco espaço e toca sucessos que atravessam gerações, dos anos 60 a 2010."],
        sub="Como encaixar no seu evento", blocos=[
            ("Coquetel e recepção", "Som ambiente ao vivo, que recebe as pessoas sem atrapalhar a conversa.", ["Listen to the Music", "Everybody Wants to Rule the World", "À Francesa"]),
            ("Jantar", "Clássicos em versão acústica durante o serviço.", ["Every Breath You Take", "With or Without You", "Um Certo Alguém"]),
            ("Confraternização", "A hora de chamar a equipe para cantar.", ["Have You Ever Seen the Rain", "I Want to Break Free", "Meu Erro"])],
        faq=["contrato", "som", "duracao", "regiao", "preco"]),
    "musica-para-aniversario": dict(
        menu="Aniversário e festa", titulo="Música ao vivo para aniversário e festa em São Paulo e ABC | Soul Duo", h1="Música ao vivo para o seu aniversário",
        desc="Leve uma dupla de pop & rock acústico para o seu aniversário ou festa particular em São Paulo e no ABC. Até 4 horas de música ao vivo.",
        chamada="Comemore com voz, violão e percussão.", tipo="Aniversário ou festa particular",
        texto=["Em casa, no salão ou no bar de sempre: o formato em dupla se adapta ao espaço e ao orçamento. Se alguma música não pode faltar, conte para nós no pedido."],
        sub="Três caminhos para a sua festa", blocos=[
            ("Rock brasileiro", "Os refrões que a turma sabe de cor.", ["Tempo Perdido", "Sonífera Ilha", "Camila, Camila"]),
            ("Anos 60, 70 e 80", "Clássicos que todas as idades conhecem.", ["A Hard Day's Night", "Have You Ever Seen the Rain", "Billie Jean"]),
            ("Anos 90 e 2000", "Do rock alternativo ao pop das rádios.", ["What's Up?", "Use Somebody", "Vou Deixar"])],
        faq=["musica", "duracao", "som", "preco", "regiao"]),
}

# ---------- dados para os buscadores ----------
BANDA = {
    "@type": ["MusicGroup", "LocalBusiness"], "@id": f"{SITE}/#soulduo", "name": "Soul Duo", "url": f"{SITE}/",
    "description": "Dupla de pop & rock em versões acústicas para casamentos, aniversários, eventos corporativos e bares em São Paulo e no ABC.",
    "logo": f"{SITE}/img/icone-512.png", "image": f"{SITE}/img/dupla.jpg", "telephone": "+55-11-5196-0156", "email": EMAIL,
    "disambiguatingDescription": "Dupla paulistana formada por Marcos (voz e percussão) e Juliano (violão e voz). Não tem ligação com outros grupos de nome parecido.",
    "genre": ["Pop", "Rock", "Acústico"],
    "address": {"@type": "PostalAddress", "addressLocality": "São Paulo", "addressRegion": "SP", "addressCountry": "BR"},
    "areaServed": [{"@type": "City", "name": c} for c in ("São Paulo", "Santo André", "São Bernardo do Campo", "São Caetano do Sul")],
    "member": [{"@type": "Person", "name": "Marcos", "roleName": "Voz e percussão"}, {"@type": "Person", "name": "Juliano", "roleName": "Violão e voz"}],
    "sameAs": [INSTA, CANAL],
}
for pessoa in BANDA["member"]:  # o papel vai na forma que o schema.org aceita
    pessoa["jobTitle"] = pessoa.pop("roleName")


def pagina_ld(slug, titulo, desc):
    url = f"{SITE}/{slug}"
    g = [BANDA, {"@type": "WebSite", "@id": f"{SITE}/#site", "url": f"{SITE}/", "name": "Soul Duo", "inLanguage": "pt-BR", "publisher": {"@id": f"{SITE}/#soulduo"}},
         {"@type": "WebPage", "@id": url, "url": url, "name": titulo, "description": desc, "inLanguage": "pt-BR", "isPartOf": {"@id": f"{SITE}/#site"}, "about": {"@id": f"{SITE}/#soulduo"}}]
    return g


def migalhas_ld(slug, nome):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{SITE}/"}, {"@type": "ListItem", "position": 2, "name": nome, "item": f"{SITE}/{slug}"}]}


def video_ld(v):
    cod, titulo, artista, data, seg = v
    nome = titulo if artista == "Soul Duo" else f"{titulo} ({artista}), versão acústica do Soul Duo"
    return {"@type": "VideoObject", "name": nome, "description": f"{nome}, com voz, violão e percussão.", "thumbnailUrl": f"https://i.ytimg.com/vi/{cod}/maxresdefault.jpg",
            "uploadDate": data, "duration": f"PT{seg // 60}M{seg % 60}S", "embedUrl": f"https://www.youtube.com/embed/{cod}", "contentUrl": f"https://www.youtube.com/watch?v={cod}",
            **({"hasPart": [{"@type": "Clip", "name": m, "startOffset": t, "endOffset": f, "url": f"https://www.youtube.com/watch?v={cod}&t={t}"}
                            for (m, t), f in zip(MOMENTOS.items(), [*list(MOMENTOS.values())[1:], 347])]} if cod == RESUMO[0] else {})}


def faq_ld(chaves):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": PERGUNTAS[c][0], "acceptedAnswer": {"@type": "Answer", "text": PERGUNTAS[c][1]}} for c in chaves]}


# ---------- pedaços ----------
SETA = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4"/></svg>'
ICONE_ZAP = '<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>'
PLAY_P = '<svg class="tem" viewBox="0 0 24 24" width="16" height="16" role="img" aria-label="tem vídeo"><path d="M5 3l16 9-16 9z" fill="currentColor"/></svg>'
PLAY = '<svg viewBox="0 0 24 24" width="28" height="28" aria-hidden="true"><path d="M7 4l13 8-13 8z" fill="currentColor"/></svg>'


def video(v, grande=False):
    cod, titulo, artista, _, seg = v
    tag = "h3" if not grande else "p"
    return f'''<div class="video{' grande' if grande else ''}"><a href="https://www.youtube.com/watch?v={cod}" data-video="{cod}" data-titulo="{e(titulo)}">
<img src="img/videos/{cod}.webp" width="{1280 if cod == RESUMO[0] else 720}" height="{720 if cod == RESUMO[0] else 405}" alt="" loading="lazy"><span class="play">{PLAY}</span><{tag} class="nome">{e(titulo)}</{tag}><span class="de">{e(artista) if artista != "Soul Duo" else "Conheça a dupla"}</span><span class="tempo">{seg // 60}:{seg % 60:02d}</span></a></div>'''


def musica(m, artista=False):
    t, a, g = m
    nome, de = f'<span>{e(t)}</span>', f" <small>{e(a)}</small>" if artista else ""
    if t in ONDE:
        cod, seg = ONDE[t]
        nome = f'<a href="https://www.youtube.com/watch?v={cod}{f"&amp;t={seg}" if seg else ""}" data-toca="{cod}" data-seg="{seg}" data-titulo="{e(t)}, {e(a)}">{nome}{PLAY_P if artista else ""}{de}</a>'
        de = ""
    return f'<li data-g="{g}">{nome}{de}</li>'


def faq(chaves):
    return '<section class="faixa claro"><div class="largura duas"><h2>Perguntas frequentes</h2><div class="perguntas">' + "".join(
        f"<details><summary>{e(PERGUNTAS[c][0])}</summary><p>{e(PERGUNTAS[c][1])}</p></details>" for c in chaves) + "</div></div></section>"


def elogio():
    return '<section class="faixa elogio"><div class="largura"><div class="topofalas"><h2>O que dizem da dupla</h2></div><div class="falas" tabindex="0" role="region" aria-label="Elogios ao Soul Duo">' + "".join(
        f'<a href="{e(u)}" target="_blank" rel="noopener"><q>{e(t)}</q><b>{e(q)} - {e(o)}<span class="oculto"> (abre em outra aba)</span></b></a>' for t, q, o, u in ELOGIOS) + "</div></div></section>"


def final(tipo=""):
    q = f"?evento={urllib.parse.quote(tipo)}" if tipo else ""
    return f'''<section class="faixa final"><div class="largura"><div><h2>Vamos tocar no seu evento?</h2><p>Conte a data e o lugar, e enviamos uma proposta.</p>
<div class="acoes"><a class="botao preto" href="fale-conosco{q}">Solicitar orçamento {SETA}</a><a class="botao zap" href="{ZAP}">{ICONE_ZAP} Chamar no WhatsApp</a></div></div></div></section>'''


def molde(slug, titulo, desc, corpo, ld, nome=""):
    url = f"{SITE}/{slug}"
    menu = "".join(f'<a href="{s}"{" aria-current=page" if s == slug else ""}{c}>{t}</a>' for s, t, c in
                   (("videos", "Vídeos", ""), ("repertorio", "Repertório", ""), ("fale-conosco", "Orçamento", ' class="pedir"')))
    menu += f'<a class="zap" href="{ZAP}" aria-label="WhatsApp">{ICONE_ZAP}<span>WhatsApp</span></a>'
    if nome:
        ld = ld + [migalhas_ld(slug, nome)]
    dados = json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    eventos = "".join(f'<li><a href="{s}">{e(v["menu"])}</a></li>' for s, v in EVENTOS.items())
    pagina = f'''<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large, max-video-preview:-1">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Soul Duo">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/compartilhar.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Soul Duo: pop &amp; rock acústico para o seu evento">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#121212">
<link rel="icon" href="favicon.ico" sizes="48x48">
<link rel="icon" href="img/icone-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="img/icone-180.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" href="fontes/hanken-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="estilo.css">
<script src="site.js" defer></script>
<script type="application/ld+json">{dados}</script>
</head>
<body>
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header class="topo"><div class="largura">
<a class="marca" href="./"><picture><source media="(min-width: 48rem)" srcset="img/nome.svg" width="4015" height="802"><img src="img/nome-empilhado.svg" width="2085" height="1650" alt="Soul Duo, início"></picture></a>
<nav aria-label="Principal">{menu}</nav></div></header>
<main id="conteudo">
{corpo}
</main>
<footer class="faixa preto rodape"><div class="largura">
<div><img class="logo" src="img/nome.svg" width="4015" height="802" alt="Soul Duo" loading="lazy"><p>Pop &amp; rock em versões acústicas.<br>São Paulo e ABC.</p></div>
<div><h2>Contato</h2><ul><li><a href="{ZAP}">WhatsApp {FONE_TXT}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="{INSTA}">Instagram</a></li><li><a href="{CANAL}">YouTube</a></li></ul></div>
<div><h2>Eventos</h2><ul>{eventos}</ul></div>
<p class="fim">© Soul Duo</p></div></footer>
</body>
</html>
'''
    (SAIDA / f"{slug or 'index'}.html").write_text(pagina)


# ---------- páginas ----------
FOTOS = {  # nome: (largura, altura, descrição)
    "sofa": (1600, 955, "Juliano e Marcos sentados em um sofá, em um bar com placas antigas na parede"),
    "javari": (1600, 1497, "Marcos canta na bateria e Juliano toca guitarra em um show à noite, com luz roxa"),
    "mooca": (1600, 1497, "Marcos na percussão e Juliano no violão em um espaço com paredes de grafite"),
    "voz": (1600, 1600, "Marcos canta ao microfone, com Juliano no violão ao fundo"),
    "festa": (1600, 1530, "Marcos na percussão e Juliano no violão, tocando em uma festa"),
}


def foto(n, tam="(min-width: 60rem) 33vw, 80vw"):
    w, h, alt = FOTOS[n]
    return f'<img src="img/fotos/{n}.webp" srcset="img/fotos/{n}-640.webp 640w, img/fotos/{n}.webp {w}w" sizes="{tam}" width="{w}" height="{h}" alt="{alt}" loading="lazy">'


def inicio():
    destaque = ["Suspicious Minds", "Tempo Perdido", "Under Pressure", "Take on Me", "Camila, Camila", "Losing My Religion", "I Want to Break Free", "It's a Heartache", "Sonífera Ilha", "Everybody Wants to Rule the World",
                "Fullgás", "Hey Tonight", "À Sua Maneira", "Come As You Are", "Por Onde Andei", "A Little Respect", "To Be With You", "Man in the Box", "Better Be Home Soon", "Beds Are Burning"]
    lista = "".join(musica(POR_NOME[n]) for n in destaque)
    titulo = "Soul Duo | Pop & rock acústico para eventos em São Paulo e ABC"
    desc = "Música ao vivo para casamentos, aniversários e eventos corporativos em São Paulo e no ABC. Clássicos dos anos 60 a 2010 com voz, violão e percussão."
    molde("", titulo, desc, f'''<section class="abre preto palco"><img class="foto" src="img/dupla.webp" srcset="img/dupla-800.webp 800w, img/dupla.webp 1280w, img/dupla-2400.webp 2400w" sizes="100vw" width="1280" height="720" alt="Marcos na percussão e Juliano no violão, tocando diante de uma parede vermelha" fetchpriority="high"><div class="largura">
<div class="texto"><h1><span>Pop &amp; rock</span> em versões acústicas para o seu evento</h1>
<p class="chamada">Clássicos nacionais e internacionais dos anos 60 a 2010, com voz, violão e percussão. Em São Paulo e no ABC.</p>
<div class="acoes"><a class="botao" href="fale-conosco">Solicitar orçamento {SETA}</a><a class="botao zap" href="{ZAP}">{ICONE_ZAP} Chamar no WhatsApp</a></div>
<div class="extras"><a class="seta" href="#ouvir">Ouvir a dupla</a></div></div>
</div></section>
<section class="faixa preto" id="ouvir"><div class="largura"><h2>Assista</h2>{video(RESUMO, True)}<div class="videos tres">{"".join(map(video, VIDEOS[:3]))}</div>
<p class="depois"><a class="seta" href="videos">Ver todos os vídeos {SETA}</a></p></div></section>
<section class="faixa"><div class="largura"><h2>Casamentos, festas, empresas e bares</h2>
<p class="chamada">Até 4 horas de música ao vivo, com estrutura completa, pontualidade e contrato formal.</p>
<ul class="cartazes">{"".join(f'<li><a href="{s}">{foto(f, "(min-width: 60rem) 40vw, 100vw")}<span>{e(EVENTOS[s]["menu"])}</span></a></li>' for s, f in (("musica-para-casamento", "voz"), ("musica-para-aniversario", "festa"), ("musica-para-evento-corporativo", "mooca")))}</ul></div></section>
{elogio()}
<section class="faixa"><div class="largura ouvir quem"><div><h2>Marcos e Juliano</h2>
<p>Marcos canta e faz a percussão. Juliano toca violão e canta. Os dois têm trajetória em bares, casas noturnas e eventos de São Paulo e do ABC.</p>
<p>Juntos, fazem versões acústicas de pop &amp; rock com a qualidade de som de uma banda.</p></div><div class="par-fotos">{foto("sofa", "(min-width: 60rem) 55vw, 100vw")}{foto("javari", "(min-width: 60rem) 28vw, 60vw")}</div></div></section>
<section class="faixa preto"><div class="largura"><h2 class="oculto">Repertório</h2>
<p class="chamada">Toque em uma música para ver a nossa versão.</p>
<ul class="parede">{lista}</ul>
<p class="depois"><a class="seta" href="repertorio">Ver o repertório completo {SETA}</a></p></div></section>
{final()}''', pagina_ld("", titulo, desc) + [video_ld(RESUMO)])


def videos():
    titulo, desc = "Vídeos do Soul Duo: covers acústicos de pop & rock", "Assista ao Soul Duo tocando Queen, a-ha, R.E.M., Nirvana, Creedence e outros clássicos em versões acústicas, com voz, violão e percussão."
    molde("videos", titulo, desc, f'''<section class="titulo preto palco"><div class="largura"><div><h1>Vídeos</h1><p class="chamada">Gravações de estúdio e ao vivo, com voz, violão e percussão.</p></div>{foto("voz", "38vw")}</div></section>
<section class="faixa curta"><div class="largura">{video(RESUMO, True)}<h2 class="espaco">Covers acústicos</h2><div class="videos">{"".join(map(video, VIDEOS + [COMPILADO]))}</div>
<p class="depois"><a class="seta" href="{CANAL}">Ver o canal no YouTube {SETA}</a></p></div></section>{final()}''', pagina_ld("videos", titulo, desc) + [video_ld(v) for v in [RESUMO] + VIDEOS + [COMPILADO]], "Vídeos")


def repertorio():
    titulo = f"Repertório do Soul Duo: {len(MUSICAS)} clássicos do pop & rock"
    desc = "Beatles, Queen, a-ha, U2, Legião Urbana, Cássia Eller, Titãs e mais. Veja o repertório de pop & rock do Soul Duo, em versões com voz, violão e percussão."
    n = sum(m[2] == "nacional" for m in MUSICAS)
    ordem = sorted(MUSICAS, key=lambda m: re.sub(r"\W", "", __import__("unicodedata").normalize("NFD", m[0]).encode("ascii", "ignore").decode()).lower())
    itens = {"@type": "ItemList", "name": "Repertório do Soul Duo", "numberOfItems": len(ordem), "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {"@type": "MusicComposition", "name": m[0]}} for i, m in enumerate(ordem)]}
    molde("repertorio", titulo, desc, f'''<section class="titulo preto palco"><div class="largura"><div><h1>Repertório</h1><p class="chamada">Pop &amp; rock nacional e internacional, dos anos 60 a 2010. Onde tem o sinal de tocar, você assiste à nossa versão.</p></div>{foto("mooca", "38vw")}</div></section>
<section class="faixa preto"><div class="largura">
<div class="filtros"><div class="busca"><label for="busca">Buscar música ou artista</label><input id="busca" type="search" autocomplete="off"></div>
<fieldset><legend class="oculto">Mostrar</legend><label><input type="radio" name="g" value="" checked><span>Todas ({len(ordem)})</span></label><label><input type="radio" name="g" value="nacional"><span>Nacionais ({n})</span></label><label><input type="radio" name="g" value="internacional"><span>Internacionais ({len(ordem) - n})</span></label></fieldset></div>
<p id="quantas" class="oculto" role="status"></p><ul class="lista" id="musicas">{"".join(musica(m, True) for m in ordem)}</ul>
<p id="nada" hidden>Nenhuma música encontrada. Você pode pedir essa música no <a href="fale-conosco">formulário de orçamento</a>.</p></div></section>
<section class="faixa"><div class="largura ouvir"><div><h2>Ouça as versões originais</h2><p>Reunimos o repertório em uma playlist no Spotify, com as gravações dos artistas.</p></div>
<div class="spotify"><a class="botao contorno" href="{LISTA}" data-spotify="4IQg83tN66cXUM7YmUhifU">Abrir a playlist {SETA}</a></div></div></section>{final()}''',
          pagina_ld("repertorio", titulo, desc) + [itens], "Repertório")


def evento(slug, v):
    blocos = "".join(f'<li><h3>{e(t)}</h3><p>{e(d)}</p><ul class="exemplos">{"".join(f"<li>{e(POR_NOME[m][0])} <small>{e(POR_NOME[m][1])}</small></li>" for m in ms)}</ul></li>' for t, d, ms in v["blocos"])
    q = urllib.parse.quote(v["tipo"])
    serv = {"@type": "Service", "name": v["h1"], "serviceType": "Música ao vivo", "description": v["desc"], "provider": {"@id": f"{SITE}/#soulduo"}, "areaServed": BANDA["areaServed"], "url": f"{SITE}/{slug}"}
    molde(slug, v["titulo"], v["desc"], f'''<section class="titulo preto palco comfoto"><div class="largura"><div><h1>{e(v["h1"])}</h1><p class="chamada">{e(v["chamada"])}</p>
<div class="acoes"><a class="botao" href="fale-conosco?evento={q}">Solicitar orçamento {SETA}</a><a class="botao contorno" href="videos">Ver vídeos</a></div></div>{foto("javari", "38vw")}</div></section>
<section class="faixa preto"><div class="largura"><div class="cabeca"><h2>{e(v["sub"])}</h2>{"".join(f"<p>{e(t)}</p>" for t in v["texto"])}</div><ul class="momentos">{blocos}</ul>
<p class="depois"><a class="seta" href="repertorio">Ver o repertório completo {SETA}</a></p></div></section>
<section class="faixa"><div class="largura"><h2>Assista</h2>{video(RESUMO, True)}</div></section>
{elogio()}
<section class="faixa"><div class="largura ouvir"><div><h2>Como contratar</h2><ol class="passos"><li>Conte a data, o local e a duração no pedido de orçamento.</li><li>Receba uma proposta feita para o seu evento.</li><li>Feche com contrato formal.</li></ol></div>{foto({"Casamento": "voz", "Aniversário ou festa particular": "festa"}.get(v["tipo"], "mooca"), "(min-width: 60rem) 55vw, 100vw")}</div></section>
{faq(v["faq"])}{final(v["tipo"])}''', pagina_ld(slug, v["titulo"], v["desc"]) + [serv, faq_ld(v["faq"])], v["menu"])


ESTRELA = ' <b aria-hidden="true">*</b>'  # obrigatório; o leitor de tela já avisa pelo required


def campo(nome, rotulo, tipo="text", obrig=True, dica="", extra=""):
    d = f'<small id="d-{nome}">{e(dica)}</small>' if dica else ""
    return f'''<div class="campo"><label for="{nome}">{e(rotulo)}{ESTRELA if obrig else " <i>(opcional)</i>"}</label>{d}<input id="{nome}" name="{nome}" type="{tipo}" aria-describedby="{f"d-{nome} " if dica else ""}e-{nome}"{" required" if obrig else ""} {extra}><p class="erro" id="e-{nome}"></p></div>'''


def opcoes(nome, rotulo, itens, tipo="radio", obrig=True, dica=""):
    ls = "".join(f'<label><input type="{tipo}" name="{nome}" value="{e(i)}"{" required" if obrig else ""} aria-describedby="e-{nome}"><span>{e(i)}</span></label>' for i in itens)
    return f'<fieldset class="campo opcoes"><legend>{e(rotulo)}{ESTRELA if obrig else " <i>(opcional)</i>"}</legend>{f"<small>{e(dica)}</small>" if dica else ""}<div>{ls}</div><p class="erro" id="e-{nome}"></p></fieldset>'


def orcamento():
    titulo, desc = "Orçamento de música ao vivo para evento | Soul Duo", "Peça um orçamento ao Soul Duo: conte a data, o local e o tipo do evento e receba uma proposta personalizada. Casamentos, festas e empresas em São Paulo e no ABC."
    perguntas = ["preco", "duracao", "regiao", "musica", "som", "contrato"]
    molde("fale-conosco", titulo, desc, f'''<section class="titulo preto palco"><div class="largura"><div><h1>Solicite um orçamento</h1><p class="chamada">Conte como vai ser o evento e enviaremos uma proposta personalizada. Se preferir, <a href="{ZAP}">fale pelo WhatsApp</a>.</p></div>{foto("festa", "38vw")}</div></section>
<section class="faixa curta"><div class="largura pedido"><div class="estreita"><form id="pedido" action="{API}" method="post">
<p class="obrig">Os campos com <b>*</b> são obrigatórios.</p>
<h2>O evento</h2>
{opcoes("evento", "Tipo de evento", ["Aniversário ou festa particular", "Casamento", "Evento corporativo ou confraternização", "Bar, restaurante ou casa de shows", "Outro"])}
<div class="par alto"><div>{campo("data", "Data do evento", "date").replace(" required", "")}<label class="marca-sim"><input type="checkbox" name="semdata" value="sim"><span>Ainda não sei a data</span></label></div>{campo("hora", "Início da apresentação", "time", obrig=False)}</div>
{opcoes("duracao", "Duração da apresentação", ["1 hora", "2 horas", "3 horas", "4 horas", "A definir"])}
{campo("cidade", "Cidade e bairro", dica="Exemplo: São Paulo, Pinheiros.", extra='maxlength="120"')}
{opcoes("convidados", "Número aproximado de convidados", ["Até 50", "De 51 a 100", "De 101 a 200", "Mais de 200"])}
<h2>Seu contato</h2>
{campo("nome", "Nome completo", extra='autocomplete="name" maxlength="120"')}
<p class="obrig" id="contato">WhatsApp ou e-mail: preencha pelo menos um.</p>
<div class="par alto">{campo("whatsapp", "WhatsApp com DDD", "tel", obrig=False, extra='autocomplete="tel-national" maxlength="25"').replace(" <i>(opcional)</i>", "")}{campo("email", "E-mail", "email", obrig=False, extra='autocomplete="email" maxlength="160"').replace(" <i>(opcional)</i>", "")}</div>
<details class="mais"><summary><span>Mais detalhes <i>(opcional)</i></span><small>Nome do local, som, momentos do evento e músicas especiais.</small></summary>
{campo("local", "Nome do local", obrig=False, extra='maxlength="120"')}
{opcoes("ambiente", "Ambiente", ["Local fechado", "Ao ar livre", "A definir"], obrig=False)}
{opcoes("momentos", "Momentos com música ao vivo", ["Recepção", "Cerimônia", "Jantar", "Festa"], "checkbox", False, "Marque quantos quiser.")}
{opcoes("som", "O local tem equipamento de som?", ["Sim", "Não", "Não sei informar"], obrig=False)}
{campo("empresa", "Empresa ou organização", obrig=False, dica="Para evento corporativo, ou se você for cerimonialista ou produtor.", extra='autocomplete="organization" maxlength="120"')}
<div class="campo"><label for="obs">Observações <i>(opcional)</i></label><small id="d-obs">Músicas especiais, horários ou outras informações importantes.</small><textarea id="obs" name="obs" rows="4" maxlength="2000" aria-describedby="d-obs"></textarea></div>
</details>
<div class="mel" aria-hidden="true"><label for="site">Não preencha</label><input id="site" name="site" tabindex="-1" autocomplete="off"></div>
<p class="miudo">Usamos estes dados para preparar a proposta e falar com você sobre o evento.</p>
<button class="botao" type="submit">Enviar pedido {SETA}</button><p id="resposta" role="alert"></p>
</form><div id="pronto" hidden tabindex="-1"><h2>Pedido enviado</h2><p>Obrigado! Entraremos em contato em breve com a proposta para o seu evento.</p><p><a class="seta" href="videos">Ver vídeos enquanto isso {SETA}</a></p></div></div>
<aside class="como"><h2>Como funciona</h2><ol class="passos"><li>Você conta como vai ser o evento.</li><li>Respondemos com a proposta no seu WhatsApp ou e-mail.</li><li>Se fechar, você preenche e aceita o contrato pelo celular.</li></ol><a class="botao zap" href="{ZAP}">{ICONE_ZAP} Chamar no WhatsApp</a></aside></div></section>{faq(perguntas)}''',
          pagina_ld("fale-conosco", titulo, desc) + [faq_ld(perguntas)], "Orçamento")


def avulsos():
    slugs = [("", "index")] + [(s, s) for s in ("videos", "repertorio", "fale-conosco", *EVENTOS)]
    hoje = datetime.date.today().isoformat()
    (SAIDA / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"<url><loc>{SITE}/{s}</loc><lastmod>{hoje}</lastmod></url>\n" for s, _ in slugs) + "</urlset>\n")
    (SAIDA / "CNAME").write_text(SITE.split("//")[1] + "\n")  # o domínio no GitHub Pages
    (SAIDA / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    # resumo em texto puro para assistentes de IA; sai dos mesmos dados das páginas
    eventos = "\n".join(f"- [{v['menu']}]({SITE}/{k}): {v['desc']}" for k, v in EVENTOS.items())
    respostas = "\n\n".join(f"### {p}\n\n{r}" for p, r in PERGUNTAS.values())
    (SAIDA / "llms.txt").write_text(f"""# Soul Duo

> {BANDA["description"]}

{BANDA["disambiguatingDescription"]}

- Formação: voz, violão e percussão
- Onde toca: {", ".join(c["name"] for c in BANDA["areaServed"])}
- Repertório: {len(MUSICAS)} músicas nacionais e internacionais, dos anos 60 a 2010
- Pedido de orçamento: {SITE}/fale-conosco
- Instagram: {INSTA}
- YouTube: {CANAL}

## Eventos

{eventos}

## Mais páginas

- [Repertório completo]({SITE}/repertorio)
- [Vídeos]({SITE}/videos)

## Perguntas frequentes

{respostas}
""")
    (SAIDA / "site.webmanifest").write_text(json.dumps({"name": "Soul Duo", "short_name": "Soul Duo", "lang": "pt-BR", "start_url": "./", "display": "browser", "background_color": "#121212", "theme_color": "#121212",
        "icons": [{"src": f"img/icone-{n}.png", "sizes": f"{n}x{n}", "type": "image/png"} for n in (192, 512)]}, ensure_ascii=False, indent=1) + "\n")
    # endereço antigo do Google Sites
    (SAIDA / "inicio.html").write_text(f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Soul Duo</title><link rel="canonical" href="{SITE}/"><meta http-equiv="refresh" content="0; url=./"></head><body><a href="./">Ir para o início</a></body></html>\n')
    # atalho da dupla para o painel de contratos, que pede a conta do Google
    painel = "https://contrato.soulduo.com.br/painel"
    (SAIDA / "contrato.html").write_text(f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Contratos | Soul Duo</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={painel}"></head><body><a href="{painel}">Abrir os contratos</a></body></html>\n')
    # a 404 pode aparecer em qualquer endereço, por isso não depende de outros arquivos
    (SAIDA / "404.html").write_text(f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Página não encontrada | Soul Duo</title>
<style>body{{margin:0;min-height:100vh;display:grid;place-content:center;padding:2rem;background:#121212;color:#fff;font:1.125rem/1.6 system-ui,sans-serif}}h1{{font-size:clamp(2rem,8vw,4rem);line-height:1;margin:0 0 1rem}}a{{color:#ff6257}}</style></head>
<body><h1>Essa não está no repertório</h1><p>A página não existe ou mudou de endereço.</p><p><a href="{SITE}/">Ir para o início</a></p></body></html>\n''')
    (SAIDA / ".nojekyll").write_text("")


inicio(); videos(); repertorio(); orcamento(); avulsos()
for s, v in EVENTOS.items():
    evento(s, v)
print(f"{len(MUSICAS)} músicas, {len(list(SAIDA.glob('*.html')))} páginas em docs/")
