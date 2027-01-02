// Tudo aqui é melhoria: sem JavaScript, os links, os vídeos (no YouTube) e o formulário continuam funcionando.
(() => {
  const $ = (s, d = document) => d.querySelector(s), $$ = (s, d = document) => [...d.querySelectorAll(s)];
  const semAcento = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

  // ---------- repertório ----------
  const busca = $('#busca');
  if (busca) {
    const itens = $$('#musicas li').map(li => [li, semAcento(li.textContent), li.dataset.g]);
    const filtra = () => {
      const t = semAcento(busca.value.trim()), g = $('[name=g]:checked').value; let n = 0;
      for (const [li, txt, grupo] of itens) { li.hidden = !(txt.includes(t) && (!g || g === grupo)); n += !li.hidden; }
      $('#nada').hidden = n > 0; $('#quantas').textContent = n === 1 ? '1 música' : n + ' músicas';
    };
    busca.addEventListener('input', filtra); $$('[name=g]').forEach(r => r.addEventListener('change', filtra)); filtra();
  }

  // ---------- vídeos e playlist: só carregam quando a pessoa pede ----------
  const janela = (src, titulo) => { const f = document.createElement('iframe'); f.src = src; f.title = titulo; f.allow = 'autoplay; encrypted-media; fullscreen; picture-in-picture'; f.referrerPolicy = 'strict-origin-when-cross-origin'; f.allowFullscreen = true; return f; };
  const troca = (sel, fn) => $$(sel).forEach(a => a.addEventListener('click', ev => { if (ev.metaKey || ev.ctrlKey || ev.shiftKey) return; ev.preventDefault(); const f = fn(a); a.replaceWith(f); f.focus(); }));
  troca('[data-video]', a => janela(`https://www.youtube-nocookie.com/embed/${a.dataset.video}?autoplay=1&rel=0`, 'Vídeo: ' + a.dataset.titulo));
  // o nome da música abre a dupla tocando, no momento certo do vídeo
  const nomes = $$('[data-toca]');
  if (nomes.length && window.HTMLDialogElement) {
    const d = document.createElement('dialog'); d.className = 'toca'; d.setAttribute('aria-labelledby', 'toca-nome'); d.innerHTML = '<header><span id="toca-nome"></span><button type="button">Fechar</button></header><div></div>'; document.body.append(d);
    const fecha = () => d.close(); $('button', d).addEventListener('click', fecha); d.addEventListener('click', ev => { if (ev.target === d) fecha(); }); d.addEventListener('close', () => $('div', d).replaceChildren());
    nomes.forEach(a => a.addEventListener('click', ev => { if (ev.metaKey || ev.ctrlKey || ev.shiftKey) return; ev.preventDefault(); $('#toca-nome').textContent = a.dataset.titulo; $('div', d).replaceChildren(janela(`https://www.youtube-nocookie.com/embed/${a.dataset.toca}?autoplay=1&rel=0&start=${a.dataset.seg}`, 'Vídeo: ' + a.dataset.titulo)); d.showModal(); }));
  }
  troca('[data-spotify]', a => janela(`https://open.spotify.com/embed/playlist/${a.dataset.spotify}`, 'Playlist do repertório no Spotify'));

  // ---------- elogios: os botões só existem com JavaScript; sem ele, a fila continua passando com o dedo ----------
  $$('.falas').forEach(f => {
    const s = document.createElement('div'), seta = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.4"/></svg>'; s.className = 'setas';
    const passo = () => f.children[1].offsetLeft - f.children[0].offsetLeft, suave = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
    const [volta, vai] = [['Elogio anterior', -1], ['Próximo elogio', 1]].map(([nome, lado]) => { const b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', nome); b.innerHTML = seta; b.addEventListener('click', () => f.scrollTo({ left: (Math.round(f.scrollLeft / passo()) + lado) * passo(), behavior: suave })); s.append(b); return b; });
    const marca = () => { volta.setAttribute('aria-disabled', f.scrollLeft < 8); vai.setAttribute('aria-disabled', f.scrollLeft + f.clientWidth > f.scrollWidth - 8); };
    f.addEventListener('scroll', marca, { passive: true }); addEventListener('resize', marca); f.previousElementSibling.append(s); marca();
  });

  // ---------- pedido de orçamento ----------
  const form = $('#pedido'); if (!form) return;
  form.noValidate = true;
  const hoje = new Date(); form.data.min = new Date(hoje - hoje.getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
  const tipo = new URLSearchParams(location.search).get('evento'); $$('[name=evento]').forEach(r => { if (r.value === tipo) r.checked = true; });

  // o telefone ganha os parênteses e o traço enquanto a pessoa digita
  const mascara = (c, formata, conta = /\d/) => {
    const arruma = ev => {
      const antes = c.value, pos = c.selectionStart ?? antes.length, novo = formata(antes, ev); if (novo === antes) return;
      c.value = novo; if (document.activeElement !== c) return;
      let i = novo.length; if (pos < antes.length) { let k = [...antes.slice(0, pos)].filter(x => conta.test(x)).length; for (i = 0; k && i < novo.length; i++) if (conta.test(novo[i])) k--; }
      c.setSelectionRange(i, i);
    };
    c.addEventListener('input', arruma); arruma();
  };
  const fone = v => { let n = v.replace(/\D/g, '').replace(/^0+/, ''); if (n.length > 11 && n.startsWith('55')) n = n.slice(2); n = n.slice(0, 11); const k = n[2] === '9' || n.length > 10 ? 7 : 6; return !n ? '' : n.length < 3 ? '(' + n : `(${n.slice(0, 2)}) ${n.slice(2, k)}${n.length > k ? '-' + n.slice(k) : ''}`; };
  mascara(form.whatsapp, fone);
  // o e-mail oferece os endereços mais usados: um toque completa
  const sugere = document.createElement('div'), PROVEDORES = ['gmail.com', 'hotmail.com', 'outlook.com', 'yahoo.com.br', 'icloud.com', 'uol.com.br', 'bol.com.br', 'terra.com.br', 'live.com', 'msn.com'];
  sugere.className = 'sugere'; sugere.setAttribute('role', 'group'); sugere.setAttribute('aria-label', 'Completar o e-mail'); sugere.hidden = true; form.email.after(sugere);
  const oferece = () => {
    const [antes, depois = '', sobra] = form.email.value.trim().toLowerCase().split('@'), l = antes && sobra === undefined ? PROVEDORES.filter(p => p.startsWith(depois) && p !== depois).slice(0, 4) : [];
    sugere.hidden = !l.length;
    sugere.replaceChildren(...l.map(p => { const b = document.createElement('button'); b.type = 'button'; b.textContent = '@' + p; b.addEventListener('pointerdown', ev => ev.preventDefault()); b.addEventListener('click', () => { form.email.value = antes + '@' + p; oferece(); mostra('email', problema('email')); form.email.focus(); }); return b; }));
  };
  form.email.addEventListener('input', oferece); form.email.addEventListener('change', () => { form.email.value = form.email.value.trim().toLowerCase(); });

  const MSG = { evento: 'Escolha o tipo de evento.', data: 'Informe a data ou marque que ainda não sabe.', duracao: 'Escolha a duração.', cidade: 'Informe a cidade e o bairro.', convidados: 'Escolha o número de convidados.', nome: 'Informe o seu nome.', whatsapp: 'Informe o WhatsApp com DDD, por exemplo (11) 91234-5678.', email: 'Informe um e-mail válido, por exemplo nome@exemplo.com.' };
  const problema = nome => {
    const c = form.elements[nome], v = (c.value || '').trim();
    if (!v && nome === 'whatsapp') return (form.email.value || '').trim() ? '' : 'Informe o WhatsApp ou o e-mail.'; // um dos dois basta
    if (!v) return nome === 'email' || nome === 'data' && form.semdata.checked ? '' : MSG[nome];
    if (nome === 'data' && v < form.data.min) return 'Escolha uma data a partir de hoje.';
    if (nome === 'whatsapp' && !/^(55)?[1-9][1-9](9\d{8}|[2-8]\d{7})$/.test(v.replace(/\D/g, ''))) return MSG[nome];
    if (nome === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) return MSG[nome];
    return '';
  };
  const mostra = (nome, m) => { $('#e-' + nome).textContent = m; const c = form.elements[nome]; if (c instanceof RadioNodeList) c[0].closest('fieldset').classList.toggle('ruim', !!m); else c.setAttribute('aria-invalid', !!m); return m; };
  for (const nome in MSG) { const c = form.elements[nome], l = c instanceof RadioNodeList ? [...c] : [c]; l.forEach(x => { x.addEventListener('change', () => mostra(nome, problema(nome))); }); }

  form.email.addEventListener('change', () => { if (!form.whatsapp.value.trim() && form.email.value) mostra('whatsapp', ''); });
  // sem data definida, o campo da data fica desligado
  const semData = () => { form.data.disabled = form.semdata.checked; if (form.semdata.checked) { form.data.value = ''; mostra('data', ''); } };
  form.semdata.addEventListener('change', semData); semData();

  const dados = () => {
    const f = new FormData(form), d = Object.fromEntries(f); d.momentos = f.getAll('momentos'); delete d.semdata; return d;
  };
  const recado = d => ['Olá! Quero um orçamento do Soul Duo.', `Evento: ${d.evento}`, `Data: ${d.data ? d.data.split('-').reverse().join('/') : 'a definir'}${d.hora ? ' às ' + d.hora : ''}`, `Duração: ${d.duracao}`, `Local: ${[d.cidade, d.local].filter(Boolean).join(', ')}`, `Convidados: ${d.convidados}`, d.obs, `Nome: ${d.nome}`].filter(Boolean).join('\n');
  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    const b = $('[type=submit]', form), r = $('#resposta'); if (b.getAttribute('aria-busy') === 'true') return;
    r.textContent = '';
    const ruins = Object.keys(MSG).filter(n => mostra(n, problema(n)));
    if (ruins.length) { const c = $$('input,textarea', form).find(x => ruins.includes(x.name)); c.focus(); c.closest('.campo').scrollIntoView({ block: 'center' }); return; }
    const d = dados(); b.setAttribute('aria-busy', 'true'); b.firstChild.textContent = 'Enviando ';
    try {
      const resp = await fetch(form.action, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(d), signal: AbortSignal.timeout ? AbortSignal.timeout(20000) : undefined });
      if (!resp.ok) throw 0;
      form.hidden = true; const p = $('#pronto'); p.hidden = false; p.focus(); p.scrollIntoView({ block: 'center' });
    } catch {
      r.textContent = 'Não conseguimos enviar o pedido agora. Tente de novo ou '; const a = document.createElement('a'); a.href = 'https://wa.me/551151960156?text=' + encodeURIComponent(recado(d)); a.textContent = 'mande estes dados pelo WhatsApp'; r.append(a, '.');
    }
    b.setAttribute('aria-busy', 'false'); b.firstChild.textContent = 'Enviar pedido ';
  });
})();
