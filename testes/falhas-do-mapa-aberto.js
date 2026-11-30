// 30/11/2026 (print do Breno em Admin › Falhas: "maps.mail.ru respondeu com erro 504", "Mapa aberto (Overpass)
// respondeu com erro 502", "Sem resposta de overpass.kumi.systems"): o "O que tem por perto" chama os espelhos do
// mapa aberto juntos e vale o primeiro que responde. Um espelho fora do ar não é falha do site; só quando nenhum
// responde (nem na 2ª tentativa) vai uma falha, uma só, com o motivo de cada espelho no detalhe.
const { abrir, ok } = require('./harness');

const falhas = (page) => page.evaluate(() => JSON.parse(JSON.stringify(window.__db.falhas_do_site)));
const ESPELHOS = /overpass|maps\.mail\.ru/;
const LUGAR = { elements: [{ type: 'node', id: 1, lat: -23.5605, lon: -46.6805, tags: { amenity: 'cafe', name: 'Café da Esquina' } }] };

async function abrirFicha(page) {
  await page.evaluate(() => { localStorage.removeItem('guiatennis_perto_v1'); state.perto = {}; state.selected = decorate(state.allCourts.find(x => x.id === 'a1')); state.page = 'court'; render(); });
}

(async () => {
  // ---- dois espelhos fora do ar e um que responde: o bloco aparece e nada vai para Falhas ----
  let { browser, page } = await abrir({});
  await page.route(ESPELHOS, (route) => {
    const u = route.request().url();
    if (u.includes('overpass-api.de')) return route.fulfill({ contentType: 'application/json', body: JSON.stringify(LUGAR) });
    if (u.includes('kumi')) return route.abort('failed');
    return route.fulfill({ status: /mail\.ru/.test(u) ? 504 : 502, body: 'Gateway Timeout' });
  });
  await abrirFicha(page);
  await page.waitForTimeout(7500);
  let r = await page.evaluate(() => ({ perto: state.perto.a1 && state.perto.a1.status, bloco: document.getElementById('ht-poi-slot')?.innerText || '' }));
  let lista = await falhas(page);
  ok(r.perto === 'ok' && r.bloco.includes('Café da Esquina'), 'com um espelho respondendo, "O que tem por perto" aparece — ' + r.perto);
  ok(lista.length === 0, 'e os espelhos fora do ar (502, 504, sem resposta) não viram falha do site — ' + JSON.stringify(lista.map(f => f.mensagem)));
  await browser.close();

  // ---- nenhum espelho responde, nem na 2ª tentativa: uma falha só, com o aviso na tela ----
  ({ browser, page } = await abrir({}));
  await page.route(ESPELHOS, (route) => route.fulfill({ status: 504, body: 'Gateway Timeout' }));
  await abrirFicha(page);
  await page.waitForTimeout(9000);
  r = await page.evaluate(() => ({ perto: state.perto.a1 && state.perto.a1.status, bloco: document.getElementById('ht-poi-slot')?.innerText || '' }));
  lista = await falhas(page);
  ok(r.perto === 'erro' && !!(await page.$('[data-poi-retry]')), 'sem nenhum espelho, a ficha mostra o aviso e "Tentar de novo" — ' + r.bloco.replace(/\s+/g, ' ').slice(0, 120));
  ok(lista.length === 1 && lista[0].acao === 'O que tem por perto' && lista[0].tipo === 'servico' && lista[0].mensagem === 'Nenhum servidor do mapa aberto respondeu.'
    && lista[0].aviso_na_tela === true && lista[0].academia_id === 'a1' && /respondeu 504/.test(lista[0].detalhe || ''),
    'vai uma falha só, "O que tem por perto", com a academia e o motivo dos espelhos no detalhe — ' + JSON.stringify(lista.map(f => [f.acao, f.mensagem, (f.detalhe || '').slice(0, 60)])));
  await browser.close();

  // ---- o admin logado não grava falha ----
  ({ browser, page } = await abrir({ admin: true }));
  await page.route(ESPELHOS, (route) => route.fulfill({ status: 504, body: 'Gateway Timeout' }));
  await abrirFicha(page);
  await page.waitForTimeout(9000);
  lista = await falhas(page);
  ok(!lista.some(f => f.acao === 'O que tem por perto'), 'logado como admin, a falha do mapa aberto não é gravada');
  await browser.close();
})();
