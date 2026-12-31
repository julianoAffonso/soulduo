// Recebe o pedido de orçamento, confere e grava no Google Forms do Soul Duo.
// Não guarda nada: nenhum dado de cliente fica no Cloudflare nem neste repositório.
const FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSea9B1My4PMsmoohNr9NUL6ZAatJfoq2lklDtblC3oDUaUZhQ/formResponse';
const SITES = ['https://www.soulduo.com.br', 'https://soulduo.com.br', 'https://julianoaffonso.github.io'];

// campo do site: [código no Google Forms, tamanho máximo ou lista de respostas aceitas, obrigatório]
export const CAMPOS = {
  nome: [2005620554, 120, 1], whatsapp: [2117917954, 25, 1], email: [2026026861, 160, 1], empresa: [253441342, 120],
  evento: [231860065, ['Aniversário ou festa particular', 'Casamento', 'Evento corporativo ou confraternização', 'Bar, restaurante ou casa de shows', 'Outro'], 1],
  data: [962179176, 10, 1], hora: [1286111646, 5, 1],
  duracao: [305211028, ['1 hora', '2 horas', '3 horas', '4 horas', 'A definir'], 1],
  cidade: [2098258046, 120, 1], local: [1915838664, 120],
  convidados: [2122913628, ['Até 50', 'De 51 a 100', 'De 101 a 200', 'Mais de 200'], 1],
  ambiente: [1282715443, ['Local fechado', 'Ao ar livre', 'A definir']],
  momentos: [341445365, ['Recepção', 'Cerimônia', 'Jantar', 'Festa']],
  som: [19907213, ['Sim', 'Não', 'Não sei informar']],
  obs: [1967820590, 2000],
};

/** Transforma o pedido no que o Google Forms espera, ou devolve { erro: campo }. */
export function monta(d) {
  const p = new URLSearchParams();
  for (const [nome, [codigo, regra, obrig]] of Object.entries(CAMPOS)) {
    const valores = [d[nome]].flat().filter(v => typeof v === 'string').map(v => v.trim()).filter(Boolean);
    if (!valores.length) { if (obrig) return { erro: nome }; if (nome !== 'obs') continue; }
    if (Array.isArray(regra) ? valores.some(v => !regra.includes(v)) : valores.some(v => v.length > regra)) return { erro: nome };
    if (nome !== 'momentos' && valores.length > 1) return { erro: nome };
    const v = valores[0], chave = 'entry.' + codigo;
    if (nome === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v)) return { erro: nome };
    if (nome === 'whatsapp' && !/^(55)?\d{10,11}$/.test(v.replace(/\D/g, ''))) return { erro: nome };
    if (nome === 'data') {
      const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v), dia = m && new Date(v + 'T12:00:00Z');
      if (!m || isNaN(dia) || dia.toISOString().slice(0, 10) !== v || dia < Date.now() - 864e5 * 1.5) return { erro: nome };
      p.set(chave + '_year', m[1]); p.set(chave + '_month', +m[2]); p.set(chave + '_day', +m[3]);
    } else if (nome === 'hora') {
      const m = /^([01]\d|2[0-3]):([0-5]\d)$/.exec(v); if (!m) return { erro: nome };
      p.set(chave + '_hour', m[1]); p.set(chave + '_minute', m[2]);
    } else if (nome === 'obs') {
      const musicas = (Array.isArray(d.musicas) ? d.musicas : []).filter(m => typeof m === 'string').slice(0, 100).map(m => m.slice(0, 90));
      const texto = [v, musicas.length && 'Músicas marcadas no site:\n' + musicas.join('\n')].filter(Boolean).join('\n\n'); if (texto) p.set(chave, texto);
    } else valores.forEach(x => p.append(chave, x));
  }
  p.set('fvv', '1'); p.set('pageHistory', '0,1,2,3');
  return { p };
}

export default {
  async fetch(req, env) {
    const origem = req.headers.get('Origin'), daqui = SITES.includes(origem) || !!origem && origem === env.ORIGEM_TESTE;
    const cab = { 'Vary': 'Origin', 'Cache-Control': 'no-store', ...(daqui && { 'Access-Control-Allow-Origin': origem, 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400' }) };
    const diz = (status, corpo) => Response.json(corpo, { status, headers: cab });
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cab });
    if (req.method !== 'POST') return diz(405, { erro: 'metodo' });
    if (!daqui) return diz(403, { erro: 'origem' });
    if (env.LIMITE && !(await env.LIMITE.limit({ key: req.headers.get('CF-Connecting-IP') || '?' })).success) return diz(429, { erro: 'muitos' });

    const json = (req.headers.get('Content-Type') || '').includes('json');
    let d;
    try {
      const t = await req.text(); if (t.length > 20000) return diz(413, { erro: 'tamanho' });
      if (json) d = JSON.parse(t); else { const q = new URLSearchParams(t); d = Object.fromEntries(q); d.momentos = q.getAll('momentos'); }
      if (!d || typeof d !== 'object') throw 0;
    } catch { return diz(400, { erro: 'formato' }); }
    // sem JavaScript o navegador sai do site: responde com uma página simples
    const fim = (status, corpo) => json ? diz(status, corpo) : new Response(`<!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Soul Duo</title><body style="font:1.2rem/1.6 system-ui;max-width:34rem;margin:15vh auto;padding:0 1.5rem"><h1>${corpo.ok ? 'Pedido enviado' : 'Não conseguimos enviar'}</h1><p>${corpo.ok ? 'Obrigado! Entraremos em contato em breve com a proposta.' : 'Volte e confira os campos, ou escreva para oi@soulduo.com.br.'}</p><p><a href="${origem}">Voltar ao site</a></p>`, { status, headers: { ...cab, 'Content-Type': 'text/html; charset=utf-8' } });

    if (d.site) return fim(200, { ok: true }); // campo escondido: só robô preenche
    const { erro, p } = monta(d); if (erro) return fim(422, { erro });
    try {
      const r = await fetch(env.FORM || FORM, { method: 'POST', body: p, signal: AbortSignal.timeout(12000) });
      const t = await r.text();
      if (r.ok && t.includes('Recebemos sua solicita')) return fim(200, { ok: true });
      console.error('o Google Forms recusou', r.status);
    } catch (e) { console.error('sem resposta do Google Forms', e.name); }
    return fim(502, { erro: 'envio' });
  },
};
