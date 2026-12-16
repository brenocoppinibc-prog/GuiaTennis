// Regra 360 (15/12/2026): "esse mapa não é muito bom, conseguimos acesso a um
// mais atualizado em SP". O mapa vem da TomTom quando a TOMTOM_KEY existe; sem
// ela, fica no OpenStreetMap; com os quadros da TomTom falhando (passou dos 50
// mil do dia, chave errada), vai para a CARTO, como antes (regra 280).
const { abrir, ok } = require('./harness');

const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mN8+P9/PQAI8wNPvd7POQAAAABJRU5ErkJggg==', 'base64');
const BUSCA = 'busca?q=Pinheiros&ver=mapa';

// A TomTom de mentira: os quadros, ou a recusa de quando passa do limite.
function tomtom(pedidos, { quadros = 200 } = {}) {
  return route => {
    const u = route.request().url();
    pedidos.push(u);
    if (u.includes('/maps/orbis/display/raster/tile/')) return quadros === 200 ? route.fulfill({ contentType: 'image/png', body: PNG }) : route.fulfill({ status: quadros, body: '' });
    return route.abort();
  };
}
const tela = (page, id = '#map') => page.evaluate(id => {
  const quadros = [...document.querySelectorAll(id + ' .leaflet-tile')].map(i => i.src);
  return {
    quadros: quadros.length,
    tomtom: quadros.filter(s => s.includes('api.tomtom.com/maps/orbis/display/raster/tile/')).length,
    exemplo: quadros[quadros.length - 1] || '',
    credito: document.querySelector(id + ' .leaflet-control-attribution')?.innerText || '',
    linkOsm: document.querySelector(id + ' .leaflet-control-attribution a[href="https://www.openstreetmap.org/copyright"]')?.textContent || '',
  };
}, id);

(async () => {
  // ---- sem a chave: o mapa de antes ----
  let pedidos = [];
  let { browser, page } = await abrir({ q: BUSCA, leafletDeVerdade: true, tomtom: tomtom(pedidos) });
  await page.waitForTimeout(1500);
  let r = await tela(page);
  ok(r.quadros > 0 && r.tomtom === 0 && pedidos.length === 0, 'sem a chave, nenhum pedido à TomTom e os quadros de antes — ' + r.quadros + ' quadros, ' + pedidos.length + ' pedidos');
  ok(r.credito.includes('OpenStreetMap') && !r.credito.includes('TomTom'), 'sem a chave, o crédito do OpenStreetMap — ' + r.credito);
  await browser.close();

  // ---- com a chave: os quadros já começam na TomTom ----
  pedidos = [];
  const outros = [];
  ({ browser, page } = await abrir({ q: BUSCA, leafletDeVerdade: true, chaveDoMapa: 'chave-teste-123456', tomtom: tomtom(pedidos) }));
  page.on('request', q => { if (/openstreetmap\.org\/\d|cartocdn/.test(q.url())) outros.push(q.url()); });
  await page.waitForTimeout(2000);
  r = await tela(page);
  const q = new URL(r.exemplo.replace(/^.*?(https:)/, '$1') || 'https://x/').searchParams;
  ok(r.quadros > 0 && r.tomtom === r.quadros && outros.length === 0, 'todos os quadros vêm da TomTom, sem baixar os do OpenStreetMap — ' + r.tomtom + '/' + r.quadros + ', ' + outros.length + ' de fora');
  ok(q.get('key') === 'chave-teste-123456' && q.get('apiVersion') === '2' && q.get('style') === 'street-light', 'o Orbis, com a chave e o estilo de poucos ícones — ' + r.exemplo.slice(0, 140));
  ok(q.get('tileSize') === '256', 'tela comum: o quadro de 256 pontos');
  ok(r.credito.includes('© TomTom · © colaboradores do OpenStreetMap') && !r.credito.includes('CARTO'), 'o crédito que a TomTom pede no canto — ' + r.credito);
  ok(r.linkOsm === 'colaboradores do OpenStreetMap', 'regra 361: "colaboradores do OpenStreetMap" leva à página de direitos (licença ODbL)');
  // O crédito acima do botão "Ver lista", sem nada por cima.
  const tampa = await page.evaluate(() => {
    const c = document.querySelector('#map .leaflet-control-attribution').getBoundingClientRect();
    const el = document.elementFromPoint(c.left + c.width / 2, c.top + c.height / 2);
    return !!(el && el.closest('.leaflet-control-attribution'));
  });
  ok(tampa, 'nada cobre o crédito da TomTom');
  await browser.close();

  // ---- tela de alta definição: o quadro de 512, o mesmo pedaço do mapa ----
  pedidos = [];
  ({ browser, page } = await abrir({ q: BUSCA, leafletDeVerdade: true, chaveDoMapa: 'chave-teste-123456', tomtom: tomtom(pedidos), contexto: { deviceScaleFactor: 2 } }));
  await page.waitForTimeout(2000);
  r = await tela(page);
  ok(r.tomtom > 0 && r.exemplo.includes('tileSize=512'), 'alta definição: o quadro de 512 pontos — ' + r.exemplo.slice(0, 120));
  await browser.close();

  // ---- os quadros da TomTom falhando (passou dos 50 mil do dia) ----
  pedidos = [];
  ({ browser, page } = await abrir({ q: BUSCA, leafletDeVerdade: true, chaveDoMapa: 'chave-teste-123456', tomtom: tomtom(pedidos, { quadros: 429 }) }));
  await page.waitForTimeout(2500);
  r = await tela(page);
  ok(r.quadros > 0 && r.tomtom === 0 && r.exemplo.includes('cartocdn'), 'quadros da TomTom recusados: o mapa vai para a CARTO — ' + r.exemplo.slice(0, 60));
  ok(r.credito.includes('CARTO') && !r.credito.includes('TomTom') && r.linkOsm === 'colaboradores do OpenStreetMap', 'sai o crédito da TomTom e entra o da CARTO, com o link do OpenStreetMap — ' + r.credito);
  await browser.close();
})();
