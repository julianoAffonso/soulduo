// Cifra o que vai para o banco: AES-256-GCM, com uma chave que fica só nos segredos dos Workers (CHAVE, 32 bytes em hexadecimal).
// "lugar" diz a que linha o dado pertence: um texto cifrado copiado para outra linha não abre.
const enc = new TextEncoder();
export const temChave = env => /^[0-9a-f]{64}$/.test(env.CHAVE || '');
const chave = (env, uso) => crypto.subtle.importKey('raw', Uint8Array.from(env.CHAVE.match(/../g), x => parseInt(x, 16)), 'AES-GCM', false, [uso]);
export async function fecha(env, lugar, valor) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData: enc.encode(lugar) }, await chave(env, 'encrypt'), enc.encode(JSON.stringify(valor))));
  let s = ''; for (const b of [...iv, ...c]) s += String.fromCharCode(b);
  return btoa(s);
}
export async function abre(env, lugar, texto) {
  const b = Uint8Array.from(atob(texto), x => x.charCodeAt(0));
  return JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b.slice(0, 12), additionalData: enc.encode(lugar) }, await chave(env, 'decrypt'), b.slice(12))));
}
