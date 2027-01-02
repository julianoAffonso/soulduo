#!/usr/bin/env python3
"""Testa o site inteiro neste computador, sem mandar nada para o painel nem para o e-mail de verdade.

Precisa do Playwright (pip install playwright) e do Node. Uso: python3 testes/site.py [pasta para as fotos]
"""
import http.server, json, os, pathlib, re, signal, sqlite3, subprocess, sys, tempfile, threading, time, urllib.error, urllib.parse, urllib.request
import xml.dom.minidom
from playwright.sync_api import sync_playwright

RAIZ = pathlib.Path(__file__).resolve().parent.parent; DOCS = RAIZ / "docs"; FOTOS = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
falhas = []
def confere(ok, texto):
    print("ok " if ok else "FALHOU", texto); ok or falhas.append(texto)

class Site(http.server.SimpleHTTPRequestHandler):  # serve /videos a partir de videos.html, como o GitHub Pages, dentro de uma subpasta
    def __init__(self, *a): super().__init__(*a, directory=str(DOCS))
    def translate_path(self, p):
        p = p.split("?")[0].split("#")[0]; p = p[len("/soulduo"):] if p.startswith("/soulduo") else p
        f = super().translate_path(p or "/"); return f if os.path.exists(f) else f + ".html"
    def log_message(self, *a): pass
threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", 8790), Site).serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:8790/soulduo/"

# ---------- arquivos ----------
paginas = [f for f in DOCS.glob("*.html") if f.name not in ("404.html", "inicio.html", "contrato.html")]; titulos, descs = set(), set()
for f in paginas:
    h = f.read_text(); t = re.search("<title>(.*?)</title>", h)[1]; d = re.search('name="description" content="(.*?)"', h)[1]; titulos.add(t); descs.add(d)
    confere(len(t) <= 70 and 70 <= len(d) <= 165, f"{f.name}: título com {len(t)} letras e descrição com {len(d)}")
    confere(h.count("<h1") == 1 and 'rel="canonical"' in h, f"{f.name}: um h1 e endereço oficial")
    json.loads(re.search('ld\\+json">(.*?)</script>', h, re.S)[1])
    for l in set(re.findall('(?:href|src)="([^":#?]+)[^":]*"', h)):
        if not l.startswith("http"): confere((DOCS / l).exists() or (DOCS / (l + ".html")).exists(), f"{f.name}: {l} existe") if not ((DOCS / l).exists() or (DOCS / (l + ".html")).exists()) else None
confere(len(titulos) == len(descs) == len(paginas), "títulos e descrições sem repetição")
mapa = [n.firstChild.data for n in xml.dom.minidom.parse(str(DOCS / "sitemap.xml")).getElementsByTagName("loc")]
confere(sorted(m.rsplit("/", 1)[1] or "index" for m in mapa) == sorted(f.stem for f in paginas), "mapa do site com todas as páginas")

confere("noindex" in (DOCS / "contrato.html").read_text() and "/painel" in (DOCS / "contrato.html").read_text(), "/contrato leva ao painel")

# ---------- Worker (fica no projeto privado, ao lado deste) ----------
WORKER = RAIZ.parent / "soulduo-contrato/orcamento"; TMP = tempfile.TemporaryDirectory(); CHAVE = "ab" * 32
def banco(sql):  # o banco de mentira do Worker; só existe depois do primeiro pedido
    linhas = []
    for f in pathlib.Path(TMP.name).rglob("*.sqlite"):
        if "D1" not in str(f) or f.name == "metadata.sqlite": continue
        with sqlite3.connect(f, timeout=10) as c:
            try: linhas += c.execute(sql).fetchall()
            except sqlite3.OperationalError as x:
                if "no such table" not in str(x): raise
        c.close()
    return linhas
def recebidos(): return [x for x, in banco("SELECT dados FROM orcamentos ORDER BY id")]
w = subprocess.Popen(["npx", "--yes", "wrangler@4.177.0", "dev", "--port", "8788", "--ip", "127.0.0.1", "--persist-to", TMP.name, "--var", "CHAVE:" + CHAVE, "--var", "ORIGEM_TESTE:http://127.0.0.1:8790"], cwd=WORKER, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True, env={**os.environ, "WRANGLER_SEND_METRICS": "false"})
threading.Thread(target=lambda: [None for _ in w.stdout], daemon=True).start()
def manda(d, origem="http://127.0.0.1:8790"):
    r = urllib.request.Request("http://127.0.0.1:8788/", json.dumps(d).encode(), {"Content-Type": "application/json", **({"Origin": origem} if origem else {})})
    try: return urllib.request.urlopen(r, timeout=15).status
    except urllib.error.HTTPError as x: return x.code
try:
    for _ in range(60):
        try: urllib.request.urlopen("http://127.0.0.1:8788/", timeout=2)
        except urllib.error.HTTPError: break
        except Exception: time.sleep(.5)
    bom = {"evento": "Casamento", "data": "2027-05-15", "hora": "19:30", "duracao": "3 horas", "cidade": "SP", "convidados": "Até 50", "nome": "T", "whatsapp": "11912345678", "email": "a@b.co"}
    confere([manda(bom, None), manda(bom, "https://outro.com")] == [403, 403], "Worker recusa outros sites")
    confere(manda({**bom, "site": "spam"}) == 200 and not recebidos(), "robô que preenche o campo escondido é ignorado")
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome"); erros = []
        def aba(larg, alt, **k):
            c = b.new_context(viewport={"width": larg, "height": alt}, **k); pg = c.new_page(); pg.add_init_script("addEventListener('DOMContentLoaded', () => { const f = document.querySelector('#pedido'); if (f) f.action = 'http://127.0.0.1:8788/'; })"); pg.on("pageerror", lambda e: erros.append(str(e))); pg.on("response", lambda r: erros.append(f"{r.status} {r.url}") if r.status >= 400 and "8790" in r.url else None); return pg
        for larg, alt in ((320, 640), (390, 844), (820, 1180), (1440, 900)):
            pg = aba(larg, alt, reduced_motion="reduce"); sobra = []
            for f in paginas:
                pg.goto(BASE + ("" if f.stem == "index" else f.stem)); pg.evaluate("Promise.all([document.fonts.ready, ...[...document.images].map(i => { i.loading = 'eager'; return i.decode().catch(() => 0) })]).then(() => 0)")
                if pg.evaluate("document.documentElement.scrollWidth > innerWidth"): sobra.append(f.stem)
                if FOTOS and larg in (390, 1440): pg.screenshot(path=str(FOTOS / f"{f.stem}-{larg}.png"), full_page=True)
            confere(not sobra, f"{larg}px: nada passa da largura {sobra or ''}")
            if larg == 390:
                peq = pg.evaluate("[...document.querySelectorAll('a,button,summary')].filter(a=>a.offsetParent&&!a.closest('p')&&a.getBoundingClientRect().height<43).map(a=>a.innerText)"); confere(not peq, f"alvos de toque com 44px {peq or ''}")
        pg.goto(BASE + "videos"); confere("wa.me/551151960156" in pg.locator(".topo .zap").get_attribute("href") and pg.locator(".topo .zap").is_visible(), "WhatsApp no topo")
        # busca no repertório e faz um pedido
        pg = aba(390, 844); pg.goto(BASE + "repertorio"); pg.fill("#busca", "legiao"); n = pg.locator("#musicas li:visible").count(); confere(n == 5, f"busca sem acento acha Legião Urbana ({n})")
        pg.fill("#busca", "xyz"); confere(pg.locator("#nada").is_visible(), "busca vazia oferece o formulário"); pg.fill("#busca", "")
        pg.locator("[name=g][value=nacional]").check(); confere(pg.locator("#musicas li:visible").count() == 43, "filtro de nacionais"); pg.goto(BASE + "fale-conosco")
        pg.click("[type=submit]"); confere(pg.locator(".erro:not(:empty)").count() == 7 and pg.evaluate("document.activeElement.name") == "evento", "pedido vazio aponta os 7 campos e volta ao primeiro")
        pg.check("[name=semdata]"); confere(pg.locator("#e-data").inner_text() == "" and pg.locator("#data").is_disabled(), "dá para não saber a data"); pg.uncheck("[name=semdata]"); confere(not pg.locator("#obs").is_visible(), "detalhes começam fechados"); pg.click(".mais summary")
        for t in ("Casamento", "3 horas", "De 51 a 100", "Cerimônia", "Festa"): pg.locator(".opcoes label", has_text=re.compile(f"^{t}$")).click()
        pg.fill("#data", "2027-05-15"); pg.fill("#hora", "19:30"); pg.fill("#cidade", "São Paulo, Pinheiros"); pg.fill("#nome", "Pessoa de Teste"); pg.type("#whatsapp", "11912345678"); confere(pg.input_value("#whatsapp") == "(11) 91234-5678", "máscara do WhatsApp"); pg.evaluate("document.querySelector('#whatsapp').setSelectionRange(3, 3)"); pg.keyboard.press("Backspace"); pg.keyboard.type("9"); confere(pg.input_value("#whatsapp") == "(19) 91234-5678", "corrigir no meio não perde o lugar"); pg.fill("#whatsapp", "(11) 91234-5678"); pg.type("#email", "Teste"); chips = pg.locator(".sugere button"); confere(chips.all_inner_texts() == ["@gmail.com", "@hotmail.com", "@outlook.com", "@yahoo.com.br"], "e-mail sugere os mais usados"); FOTOS and pg.locator("#email").evaluate("e => e.scrollIntoView({block: 'center', behavior: 'instant'})"); FOTOS and pg.wait_for_timeout(300); FOTOS and pg.screenshot(path=str(FOTOS / "email.png")); pg.type("#email", "@y"); confere(chips.count() == 1, "sugestão acompanha o que se digita"); chips.first.click(); confere(pg.input_value("#email") == "teste@yahoo.com.br" and chips.count() == 0, "um toque completa o e-mail"); pg.fill("#email", "errado"); pg.fill("#obs", "Só um teste"); pg.click("[type=submit]")
        confere(pg.evaluate("document.activeElement.id") == "email" and not recebidos(), "e-mail errado não é enviado"); pg.fill("#email", "teste@example.com")
        pg.click("[type=submit]"); pg.wait_for_selector("#resposta a"); confere("wa.me" in pg.get_attribute("#resposta a", "href") and "15/05/2027" in urllib.parse.unquote(pg.get_attribute("#resposta a", "href")), "se o envio falha, oferece o WhatsApp com os dados"); banco((WORKER.parent / "esquema.sql").read_text().split(";")[1])  # até aqui não havia onde guardar
        pg.click("[type=submit]"); pg.wait_for_selector("#pronto:not([hidden])"); r = recebidos()
        confere(len(r) == 1 and "Casamento" not in r[0] and "example.com" not in r[0], "o pedido é guardado cifrado")
        js = f"import {{ abre }} from {json.dumps(str(WORKER.parent / 'src/cofre.js'))}; import {{ carta }} from {json.dumps(str(WORKER / 'orcamento.js'))}; const q = await abre({{ CHAVE: '{CHAVE}' }}, 'orcamento', {json.dumps(r[0])}); console.log(JSON.stringify([q, carta(q)]))"
        r, aviso = json.loads(subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, check=True).stdout)
        confere([r[k] for k in ("evento", "momentos", "data", "hora", "obs", "email")] == ["Casamento", ["Cerimônia", "Festa"], "2027-05-15", "19:30", "Só um teste", "teste@example.com"], "o pedido chega completo ao painel")
        confere("Casamento, 15/05/2027" in aviso["subject"] and all(x in aviso["text"] for x in ("Cerimônia, Festa", "19:30", "Só um teste", "wa.me/55")), "o aviso por e-mail leva o pedido completo")
        # o pedido mais curto possível: sem data, sem horário e sem e-mail
        pg.goto(BASE + "fale-conosco"); [pg.locator(".opcoes label", has_text=re.compile(f"^{t}$")).click() for t in ("Casamento", "2 horas", "Até 50")]; pg.check("[name=semdata]"); pg.fill("#cidade", "Santo André"); pg.fill("#nome", "Curto"); pg.fill("#whatsapp", "(11) 91234-5678"); pg.click("[type=submit]"); pg.wait_for_selector("#pronto:not([hidden])"); confere(len(recebidos()) == 2, "pedido só com o essencial é aceito")
        pg.goto(BASE + "fale-conosco"); [pg.locator(".opcoes label", has_text=re.compile(f"^{t}$")).click() for t in ("Casamento", "2 horas", "Até 50")]; pg.check("[name=semdata]"); pg.fill("#cidade", "Santo André"); pg.fill("#nome", "Sem Zap"); pg.click("[type=submit]"); confere("WhatsApp ou o e-mail" in pg.inner_text("#e-whatsapp") and len(recebidos()) == 2, "sem nenhum contato não envia"); pg.fill("#email", "sem@zap.com"); pg.click("h1"); confere(pg.inner_text("#e-whatsapp") == "", "o e-mail basta"); pg.click("[type=submit]"); pg.wait_for_selector("#pronto:not([hidden])"); confere(len(recebidos()) == 3, "quem não tem WhatsApp consegue pedir")
        pg.goto(BASE + "musica-para-casamento"); pg.locator(".final a").first.click(); confere(pg.locator("[value=Casamento]").is_checked(), "página de casamento já marca o tipo de evento")
        pg.goto(BASE); pg.get_by_role("link", name="Tempo Perdido").click(); q = pg.locator("dialog iframe").get_attribute("src"); confere("HtxygXbN0QM" in q and "start=282" in q, "nome da música abre o vídeo no momento certo"); pg.get_by_text("Fechar").click(); pg.wait_for_timeout(300); confere(pg.locator("dialog iframe").count() == 0, "fechar para o vídeo")
        pg.goto(BASE); vai = pg.get_by_label("Próximo elogio"); volta = pg.get_by_label("Elogio anterior"); x = lambda: pg.evaluate("document.querySelector('.falas').scrollLeft"); a0 = volta.get_attribute("aria-disabled"); vai.click(); pg.wait_for_timeout(900); x1 = x()
        for _ in range(12):
            if vai.get_attribute("aria-disabled") == "true": break
            vai.click(); pg.wait_for_timeout(450)
        confere(a0 == "true" and x1 > 100 and vai.get_attribute("aria-disabled") == "true" and volta.get_attribute("aria-disabled") == "false" and x() > x1, "elogios passam até o último"); confere(all(l.startswith("https://www.") for l in pg.locator(".falas a").evaluate_all("e => e.map(a => a.href)")) and pg.locator(".falas > a[target=_blank]").count() == pg.locator(".falas q").count() == 9, "todo elogio tem o link de origem")
        pg.goto(BASE + "videos"); pg.locator("[data-video]").nth(1).click(); confere("youtube-nocookie" in pg.locator(".video iframe").first.get_attribute("src"), "vídeo abre na página")
        confere(not erros, f"sem erros nas páginas {erros[:4] or ''}"); b.close()
    # o limite de 5 por minuto vale para tudo o que vem deste computador, então os dados inválidos são testados direto na função
    casos = [{**bom, "evento": "x"}, {**bom, "data": "2020-01-01"}, {**bom, "data": "2027-02-31"}, {**bom, "hora": "25:00"}, {**bom, "nome": ["a", "b"]}, {**bom, "whatsapp": "123"}, {**bom, "obs": "x" * 2001}, {**bom, "email": "errado"}, bom, {k: v for k, v in bom.items() if k not in ("data", "hora", "email")}, {**bom, "data": "", "hora": "", "email": ""}, {**bom, "whatsapp": "", "email": ""}, {**bom, "data": "", "whatsapp": ""}, {**{k: v for k, v in bom.items() if k != "whatsapp"}, "data": ""}]
    js = f"import {{ problema, carta }} from {json.dumps(str(WORKER / 'orcamento.js'))}; const cs = {json.dumps(casos)}; console.log(JSON.stringify([...cs.map(c => problema(c) || 'ok'), ...cs.slice(-2).map(c => carta(c).subject)]))"
    r = json.loads(subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True).stdout)
    confere(r == ["evento", "data", "data", "hora", "nome", "whatsapp", "obs", "email", "ok", "ok", "ok", "whatsapp", "ok", "ok"] + ["Orçamento: Casamento, data a definir, T"] * 2, f"Worker recusa dados inválidos {r}")
    confere(429 in [manda({**bom, "evento": "x"}) for _ in range(9)], "Worker limita pedidos em sequência")
finally: os.killpg(w.pid, signal.SIGTERM)
print("FALHOU: " + "; ".join(falhas) if falhas else "tudo certo"); sys.exit(bool(falhas))
