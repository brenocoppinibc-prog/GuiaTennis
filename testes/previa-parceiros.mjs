// Regra 357 (14/12/2026): a prévia do link guiatennis.com.br/parceiros (WhatsApp,
// Facebook, LinkedIn, Google) fala com as academias, com imagem própria.
// Regra 358: a dos jogadores (todo o resto do site) também, no mesmo padrão.
//   node testes/previa-parceiros.mjs
import { readFileSync, existsSync, statSync } from 'node:fs';
import { PARCEIROS, paginaDosParceiros, siteDaImagem } from '../scripts/previa-parceiros.mjs';
const ok = (c, m) => { if (!c) process.exitCode = 1; console.log((c ? 'OK    ' : 'FALHA ') + m); };
const RAIZ = new URL('..', import.meta.url).pathname;
const index = readFileSync(RAIZ + 'index.html', 'utf8');
const meta = (h, attr, nome) => (h.match(new RegExp(`<meta ${attr}="${nome}" content="([^"]*)">`)) || [])[1];

const p = paginaDosParceiros(index);
const esc = (t) => t.replace(/"/g, '&quot;');
ok(p.includes(`<title>${PARCEIROS.titulo}</title>`) && meta(p, 'property', 'og:title') === PARCEIROS.titulo && meta(p, 'name', 'twitter:title') === PARCEIROS.titulo,
  'título das academias na aba, no WhatsApp/Facebook e no X');
ok(meta(p, 'name', 'description') === PARCEIROS.descricao && meta(p, 'property', 'og:description') === PARCEIROS.descricao && meta(p, 'name', 'twitter:description') === PARCEIROS.descricao,
  'descrição das academias (Google, WhatsApp e X)');
ok(meta(p, 'property', 'og:image') === 'https://guiatennis.com.br/og-parceiros.jpg' && meta(p, 'name', 'twitter:image') === 'https://guiatennis.com.br/og-parceiros.jpg'
  && meta(p, 'property', 'og:image:type') === 'image/jpeg' && meta(p, 'property', 'og:image:width') === '1200' && meta(p, 'property', 'og:image:height') === '630' && meta(p, 'property', 'og:image:alt') === esc(PARCEIROS.alt),
  'imagem própria, com tipo, tamanho e texto alternativo');
ok(meta(p, 'property', 'og:url') === 'https://guiatennis.com.br/parceiros' && p.includes('<link rel="canonical" href="https://guiatennis.com.br/parceiros"'),
  'endereço canônico e da prévia: /parceiros');
ok(p.split('</head>')[1] === index.split('</head>')[1] && p.length - index.length < 600, 'o resto da página é o mesmo site (só o cabeçalho muda)');
const TITULO_JOG = 'GuiaTennis — quadras e academias de tênis perto de você';
const DESC_JOG = 'Compare preço, estrutura e avaliações e fale direto com a academia no WhatsApp. Grátis e sem cadastro.';
ok(index.includes(`<title>${TITULO_JOG}</title>`) && meta(index, 'property', 'og:title') === TITULO_JOG && meta(index, 'name', 'twitter:title') === TITULO_JOG
  && meta(index, 'property', 'og:description') === DESC_JOG && meta(index, 'name', 'twitter:description') === DESC_JOG,
  'jogadores (regra 358): o título da aba também no WhatsApp e no X, e a descrição do que se faz no site');
ok(meta(index, 'property', 'og:image') === 'https://guiatennis.com.br/og-image.jpg' && meta(index, 'name', 'twitter:image') === 'https://guiatennis.com.br/og-image.jpg'
  && meta(index, 'property', 'og:image:type') === 'image/jpeg' && /^GuiaTennis: aula e quadra de tênis perto de você\./.test(meta(index, 'property', 'og:image:alt') || '')
  && meta(index, 'property', 'og:site_name') === 'GuiaTennis' && meta(index, 'property', 'og:locale') === 'pt_BR' && !existsSync(RAIZ + 'og-image.png'),
  'jogadores: imagem nova em JPEG (a PNG antiga, de laterais claras, saiu), com nome do site e idioma');
const prev = 'https://deploy-preview-17--stately-salamander-652f72.netlify.app';
ok(siteDaImagem({ CONTEXT: 'production', DEPLOY_PRIME_URL: prev }) === 'https://guiatennis.com.br' && siteDaImagem({}) === 'https://guiatennis.com.br' && siteDaImagem({ CONTEXT: 'deploy-preview', DEPLOY_PRIME_URL: prev + '/' }) === prev
  && meta(paginaDosParceiros(index, prev), 'property', 'og:image') === prev + '/og-parceiros.jpg' && meta(paginaDosParceiros(index, prev), 'property', 'og:url') === 'https://guiatennis.com.br/parceiros',
  'na prévia de teste, a imagem vem da própria prévia (no ar, do guiatennis.com.br)');
let parou = false;
try { paginaDosParceiros(index.replace(/<meta property="og:image" [^>]*>/, '')); } catch { parou = true; }
ok(parou, 'se uma etiqueta sumir do index.html, a montagem para em vez de publicar a prévia errada');
ok(index.includes(`descricao: "${PARCEIROS.descricao}"`), 'a descrição que o site põe na tela dos parceiros é a mesma da prévia');
ok([PARCEIROS.titulo, PARCEIROS.descricao, PARCEIROS.alt, TITULO_JOG, DESC_JOG, meta(index, 'property', 'og:image:alt')].every(t => !/\bpra\b|\bte\b|\bclube\b|\bapp\b|\bpôr\b|São Paulo/i.test(t)),
  'textos sem "pra", "te", "clube", "app", "pôr" nem "São Paulo"');

const toml = readFileSync(RAIZ + 'netlify.toml', 'utf8');
ok(/from = "\/parceiros"\s+to = "\/parceiros\.html"\s+status = 200/.test(toml) && /from = "\/parceiros\/\*"\s+to = "\/parceiros\.html"\s+status = 200/.test(toml),
  'netlify.toml: /parceiros e /parceiros/* abrem o parceiros.html');
ok(/git diff --quiet[^\n]*og-parceiros\.jpg/.test(toml) && /git diff --quiet[^\n]* og-image\.jpg /.test(toml) && !toml.includes('og-image.png'), 'mudar uma das imagens publica o site');
const montar = readFileSync(RAIZ + 'scripts/montar.mjs', 'utf8');
ok(montar.includes('writeFileSync(join(SAIDA, "parceiros.html"), paginaDosParceiros(html, siteDaImagem()))'), 'o montar.mjs grava o parceiros.html');
ok(montar.includes('html = html.replaceAll("https://guiatennis.com.br/og-image.jpg", siteDaImagem() + "/og-image.jpg");')
  && montar.indexOf('replaceAll("https://guiatennis.com.br/og-image.jpg"') < montar.indexOf('writeFileSync(join(SAIDA, "index.html"), html)'),
  'na prévia de teste, a imagem dos jogadores também vem da própria prévia');

function tamanhoDoJpeg(arq) {
  let w = 0, h = 0;
  if (!existsSync(arq)) return [0, 0, 0];
  const b = readFileSync(arq);
  for (let i = 2; i < b.length - 9;) {
    if (b[i] !== 0xFF) { i++; continue; }
    const m = b[i + 1], len = b.readUInt16BE(i + 2);
    if (m >= 0xC0 && m <= 0xC2) { h = b.readUInt16BE(i + 5); w = b.readUInt16BE(i + 7); break; }
    i += 2 + len;
  }
  return [w, h, Math.round(statSync(arq).size / 1024)];
}
for (const nome of ['og-parceiros.jpg', 'og-image.jpg']) {
  const [w, h, kb] = tamanhoDoJpeg(RAIZ + nome);
  ok(w === 1200 && h === 630 && kb > 0 && kb < 300, `${nome} em 1200 x 630 e com menos de 300 KB (o WhatsApp não mostra imagem pesada) — ${w} x ${h}, ${kb} KB`);
}
