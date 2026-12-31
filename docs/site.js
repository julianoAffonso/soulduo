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

  // ---------- som: só depois que a pessoa pede ----------
  let ac, saida, ligado = false;
  const NOTAS = [98, 123.47, 146.83, 196, 246.94, 392]; // sol maior, da corda grossa para a fina
  const acorda = () => { if (!ac) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return false; ac = new A(); saida = ac.createDynamicsCompressor(); saida.connect(ac.destination); } if (ac.state === 'suspended') ac.resume(); return true; };
  const sons = {};
  // corda dedilhada (Karplus-Strong): um ruído curto que se repete e vai amaciando
  const amostra = i => {
    if (sons[i]) return sons[i];
    const sr = ac.sampleRate, n = Math.round(sr / NOTAS[i]), b = ac.createBuffer(1, sr * 2.4, sr), d = b.getChannelData(0); let u = 0;
    for (let k = 0; k < n; k++) d[k] = u = u * .45 + (Math.random() * 2 - 1) * .55;
    for (let k = n; k < d.length; k++) d[k] = (d[k - n] + d[k - n + 1]) * .4985;
    return sons[i] = b;
  };
  const nota = (i, forca = .5, espera = 0) => { if (!ligado || !ac) return; const s = ac.createBufferSource(), g = ac.createGain(); s.buffer = amostra(i); g.gain.value = .18 + forca * .3; s.connect(g).connect(saida); s.start(ac.currentTime + espera); };
  const bumbo = () => { if (!acorda()) return; const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime; o.frequency.setValueAtTime(150, t); o.frequency.exponentialRampToValueAtTime(45, t + .12); g.gain.setValueAtTime(.8, t); g.gain.exponentialRampToValueAtTime(.001, t + .35); o.connect(g).connect(saida); o.start(t); o.stop(t + .36); };

  // ---------- cordas: vibram quando o cursor ou o dedo passa por elas ----------
  const calmo = matchMedia('(prefers-reduced-motion: reduce)'); let rasgueia = () => { };
  const tela = $('.cordas');
  if (tela) {
    const palco = tela.parentElement, x = tela.getContext('2d'), cordas = NOTAS.map((_, i) => ({ amp: 0, t: 0, p: .3, i })); let L = 0, A = 0, rodando = false, ant = null;
    // descem um pouco para a direita, passando por trás do tambor
    const base = (c, px) => A * (.2 + c.i * .115) + (px / L - .5) * A * -.14;
    const desenha = agora => {
      x.clearRect(0, 0, L, A); let viva = false;
      for (const c of cordas) {
        const s = (agora - c.t) / 1000, a = c.amp * Math.exp(-s * (1.9 + c.i * .25)), mexe = a > .25 && !calmo.matches; viva = viva || mexe;
        x.beginPath(); x.lineWidth = 4.2 - c.i * .55; const f = Math.min(1, a / 9); x.strokeStyle = `rgb(${58 + 158 * f}, ${58 - 24 * f}, ${58 - 24 * f})`;
        if (!mexe) { x.moveTo(0, base(c, 0)); x.lineTo(L, base(c, L)); } else for (let px = 0; px <= L + 10; px += 10) {
          const u = Math.PI * px / L, w = s * (34 + c.i * 7), y = base(c, px) + a * (Math.sin(u) * Math.sin(Math.PI * c.p) * Math.cos(w) + .5 * Math.sin(2 * u) * Math.sin(2 * Math.PI * c.p) * Math.cos(2 * w) + .33 * Math.sin(3 * u) * Math.sin(3 * Math.PI * c.p) * Math.cos(3 * w));
          px ? x.lineTo(px, y) : x.moveTo(px, y);
        }
        x.stroke();
      }
      rodando = viva; if (viva) requestAnimationFrame(desenha);
    };
    const anda = () => { if (!rodando) { rodando = true; requestAnimationFrame(desenha); } };
    const toca = (c, p, forca, espera = 0) => { const vai = () => { c.amp = 5 + forca * 15; c.t = performance.now(); c.p = Math.max(.08, Math.min(.92, p)); anda(); }; espera ? setTimeout(vai, espera * 1000) : vai(); nota(c.i, forca, espera); };
    rasgueia = (forca = .7) => cordas.forEach((c, k) => toca(c, .3, forca, k * .055));
    const mede = () => { const r = palco.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); L = r.width; A = r.height; tela.width = L * d; tela.height = A * d; x.setTransform(d, 0, 0, d, 0, 0); anda(); };
    new ResizeObserver(mede).observe(palco);
    const onde = ev => { const r = palco.getBoundingClientRect(); return [ev.clientX - r.left, ev.clientY - r.top]; };
    palco.addEventListener('pointermove', ev => { const q = onde(ev); if (ant) for (const c of cordas) if ((ant[1] - base(c, ant[0])) * (q[1] - base(c, q[0])) < 0) toca(c, q[0] / L, Math.min(1, Math.hypot(q[0] - ant[0], q[1] - ant[1]) / 60)); ant = q; });
    palco.addEventListener('pointerleave', () => { ant = null; });
    palco.addEventListener('pointerdown', ev => { ant = onde(ev); if (ev.target.closest('a,button,.tambor')) return; const c = cordas.find(c => Math.abs(ant[1] - base(c, ant[0])) < 16); if (c) toca(c, ant[0] / L, .6); });
    setTimeout(() => rasgueia(.45), 450);
  }
  const som = $('.som');
  if (som && (window.AudioContext || window.webkitAudioContext)) {
    som.hidden = false;
    som.addEventListener('click', () => { ligado = !ligado && acorda(); som.setAttribute('aria-pressed', ligado); $('span', som).textContent = ligado ? 'Som ligado: passe pelas cordas' : 'Tocar as cordas'; if (ligado) rasgueia(.8); });
  }

  // ---------- tambor ----------
  const tambor = $('.tambor');
  if (tambor) { const bate = () => { tambor.classList.remove('bate'); void tambor.offsetWidth; tambor.classList.add('bate'); }; tambor.addEventListener('click', () => { bate(); bumbo(); rasgueia(.2); }); }

  // ---------- músicas da abertura: a letra engrossa perto do cursor; no celular, perto do meio da tela ----------
  const parede = $('.parede:not(.lista)');
  if (parede && !calmo.matches) {
    parede.classList.add('viva'); let alvo = null, pedido = 0; const dedo = matchMedia('(hover: none)').matches;
    const pesa = () => {
      pedido = 0; const rs = botoes.map(b => b.getBoundingClientRect());
      botoes.forEach((b, i) => { const r = rs[i]; let d = 1e4; if (dedo) d = Math.abs(r.top + r.height / 2 - innerHeight * .45) * 1.1; else if (alvo) d = Math.hypot(Math.max(r.left - alvo[0], 0, alvo[0] - r.right), Math.max(r.top - alvo[1], 0, alvo[1] - r.bottom)); b.style.setProperty('--peso', Math.round(300 + 600 * Math.max(0, 1 - d / 260) ** 1.5)); });
    };
    const pede = () => { pedido = pedido || requestAnimationFrame(pesa); };
    if (dedo) addEventListener('scroll', pede, { passive: true }); else { parede.addEventListener('pointermove', ev => { alvo = [ev.clientX, ev.clientY]; pede(); }); parede.addEventListener('pointerleave', () => { alvo = null; pede(); }); }
    pesa();
  }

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
