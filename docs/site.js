// Tudo aqui é melhoria: sem JavaScript, os links, os vídeos (no YouTube) e o formulário continuam funcionando.
(() => {
  const $ = (s, d = document) => d.querySelector(s), $$ = (s, d = document) => [...d.querySelectorAll(s)];
  const semAcento = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

  // ---------- músicas marcadas ----------
  const CHAVE = 'soulduo-musicas';
  let marcadas = []; try { marcadas = JSON.parse(localStorage.getItem(CHAVE)) || []; } catch { /* navegação privada */ }
  const guarda = () => { try { localStorage.setItem(CHAVE, JSON.stringify(marcadas)); } catch { /* idem */ } };
  const botoes = $$('.musica');
  if (botoes.length) {
    const barra = document.createElement('div'); barra.className = 'sacola'; barra.hidden = true;
    barra.innerHTML = '<span role="status"></span><a href="fale-conosco">Pedir orçamento</a>'; document.body.append(barra);
    const pinta = () => {
      botoes.forEach(b => b.setAttribute('aria-pressed', marcadas.includes(b.dataset.m)));
      const n = marcadas.length; barra.hidden = !n; document.body.classList.toggle('com-sacola', !!n); $('span', barra).textContent = n === 1 ? '1 música na sua lista' : n + ' músicas na sua lista';
    };
    botoes.forEach(b => b.addEventListener('click', () => { const m = b.dataset.m; marcadas = marcadas.includes(m) ? marcadas.filter(x => x !== m) : [...marcadas, m]; guarda(); pinta(); }));
    pinta();
  }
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
  troca('[data-spotify]', a => janela(`https://open.spotify.com/embed/playlist/${a.dataset.spotify}`, 'Playlist do repertório no Spotify'));

  // ---------- tambor ----------
  const tambor = $('.tambor');
  if (tambor) { const bate = () => { tambor.classList.remove('bate'); void tambor.offsetWidth; tambor.classList.add('bate'); }; tambor.addEventListener('pointerdown', bate); setTimeout(bate, 500); }

  // ---------- pedido de orçamento ----------
  const form = $('#pedido'); if (!form) return;
  form.noValidate = true;
  const hoje = new Date(); form.data.min = new Date(hoje - hoje.getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
  const tipo = new URLSearchParams(location.search).get('evento'); $$('[name=evento]').forEach(r => { if (r.value === tipo) r.checked = true; });
  if (marcadas.length) { const c = $('#escolhidas'); c.hidden = false; $('ul', c).append(...marcadas.map(m => Object.assign(document.createElement('li'), { textContent: m }))); }

  const MSG = { evento: 'Escolha o tipo de evento.', data: 'Informe a data do evento.', hora: 'Informe o horário de início.', duracao: 'Escolha a duração.', cidade: 'Informe a cidade e o bairro.', convidados: 'Escolha o número de convidados.', nome: 'Informe o seu nome.', whatsapp: 'Informe o WhatsApp com DDD, por exemplo (11) 91234-5678.', email: 'Informe um e-mail válido, por exemplo nome@exemplo.com.' };
  const problema = nome => {
    const c = form.elements[nome], v = (c.value || '').trim();
    if (!v) return MSG[nome];
    if (nome === 'data' && v < form.data.min) return 'Escolha uma data a partir de hoje.';
    if (nome === 'whatsapp' && !/^(55)?\d{10,11}$/.test(v.replace(/\D/g, ''))) return MSG[nome];
    if (nome === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) return MSG[nome];
    return '';
  };
  const mostra = (nome, m) => { $('#e-' + nome).textContent = m; const c = form.elements[nome]; if (c instanceof RadioNodeList) c[0].closest('fieldset').classList.toggle('ruim', !!m); else c.setAttribute('aria-invalid', !!m); return m; };
  for (const nome in MSG) { const c = form.elements[nome], l = c instanceof RadioNodeList ? [...c] : [c]; l.forEach(x => { x.addEventListener('change', () => mostra(nome, problema(nome))); }); }

  const dados = () => {
    const f = new FormData(form), d = Object.fromEntries(f); d.momentos = f.getAll('momentos'); d.musicas = marcadas; return d;
  };
  const recado = d => ['Olá! Quero um orçamento do Soul Duo.', `Evento: ${d.evento}`, `Data: ${d.data.split('-').reverse().join('/')} às ${d.hora}`, `Duração: ${d.duracao}`, `Local: ${[d.cidade, d.local].filter(Boolean).join(', ')}`, `Convidados: ${d.convidados}`, d.musicas.length && `Músicas: ${d.musicas.join('; ')}`, d.obs, `Nome: ${d.nome}`].filter(Boolean).join('\n');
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
      marcadas = []; guarda(); form.hidden = true; const p = $('#pronto'); p.hidden = false; p.focus(); p.scrollIntoView({ block: 'center' });
    } catch {
      r.textContent = 'Não conseguimos enviar o pedido agora. Tente de novo ou '; const a = document.createElement('a'); a.href = 'https://wa.me/551151960156?text=' + encodeURIComponent(recado(d)); a.textContent = 'mande estes dados pelo WhatsApp'; r.append(a, '.');
    }
    b.setAttribute('aria-busy', 'false'); b.firstChild.textContent = 'Enviar pedido ';
  });
})();
