// As imagens da prévia do link (1200 x 630), o que aparece no WhatsApp, no
// Facebook e no Google quando alguém manda um link do site (regras 357 e 358).
// Fundo verde inteiro, sem as laterais claras, como as do Airbnb, do Booking e
// do Spotify: a marca no alto, a promessa grande no meio e uma linha dourada.
//   og-image.jpg      jogadores: guiatennis.com.br e todas as páginas, menos /parceiros
//   og-parceiros.jpg  academias: guiatennis.com.br/parceiros
// Rodar: NODE_PATH=$(npm root -g) node divulgacao/previas/gerar-previas.js [og-image.jpg]
// A fonte é a Inter (Inter Display no título), instalada no computador.
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const RAIZ = path.join(__dirname, '..', '..');
const uri = f => 'data:image/svg+xml;base64,' + fs.readFileSync(path.join(__dirname, f)).toString('base64');
const quadra = fs.readFileSync(path.join(__dirname, 'quadra.svg'), 'utf8').replace('stroke-opacity="0.18"', 'stroke-opacity="0.16"');

const previa = ({ selo, titulo, linha }) => `<!doctype html><html><head><meta charset="utf-8"><style>
html,body{margin:0;width:1200px;height:630px;overflow:hidden}
.f{position:relative;width:1200px;height:630px;box-sizing:border-box;background:linear-gradient(135deg,#2A5C4B 0%,#1F4D3D 45%,#163A2E 100%);
  font-family:'Inter',sans-serif;color:#F7F4EC;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.q{position:absolute;left:0;right:0;bottom:-170px;height:360px}
.q svg{width:100%;height:100%}
.marca{position:relative;display:flex;align-items:center;gap:16px}
.marca img.i{height:86px;width:auto}
.marca img.n{height:44px;width:auto}
.selo{font-weight:700;font-size:26px;letter-spacing:.01em;background:#B8933F;color:#163A2E;border-radius:999px;padding:7px 18px 8px;margin-left:4px}
h1{position:relative;margin:42px 0 0;font-family:'Inter Display','Inter',sans-serif;font-weight:800;font-size:72px;line-height:1.06;letter-spacing:-.02em;max-width:1000px}
p{position:relative;margin:30px 0 0;font-weight:600;font-size:30px;color:#D8B865;letter-spacing:.005em}
p b{color:#F7F4EC;font-weight:600;opacity:.5;margin:0 14px}
</style></head><body><div class="f">
<div class="q">${quadra}</div>
<div class="marca"><img class="i" src="${uri('icone-claro.svg')}"><img class="n" src="${uri('nome-claro.svg')}">${selo ? `<span class="selo">${selo}</span>` : ''}</div>
<h1>${titulo}</h1>
<p>${linha.join('<b>·</b>')}</p>
</div></body></html>`;

const imagens = {
  'og-image.jpg': previa({ titulo: 'Aula e quadra de tênis<br>perto de você', linha: ['Compare preço e estrutura', 'Fale direto no WhatsApp'] }),
  'og-parceiros.jpg': previa({ selo: 'Parceiros', titulo: 'Mais jogadores para<br>a sua academia de tênis', linha: ['Cadastro grátis', 'Contato direto no WhatsApp', 'Sem comissão'] }),
};

(async () => {
  const so = process.argv.slice(2);
  const b = await chromium.launch();
  for (const [nome, html] of Object.entries(imagens)) {
    if (so.length && !so.includes(nome)) continue;
    const pg = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
    await pg.setContent(html); await pg.evaluate(() => document.fonts.ready);
    const largura = await pg.evaluate(() => Math.max(...[...document.querySelectorAll('.marca,h1,p')].map(e => e.getBoundingClientRect().width)));
    if (largura > 1100) throw new Error(`${nome}: o texto passou da margem (${Math.round(largura)} px)`);
    await pg.screenshot({ path: path.join(RAIZ, nome), type: 'jpeg', quality: 90 });
    await pg.close();
    console.log('gerada', nome, Math.round(largura), 'px');
  }
  await b.close();
})();
