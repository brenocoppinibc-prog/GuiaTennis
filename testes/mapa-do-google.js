// Regra 360 (15/12/2026): "esse mapa não é muito bom, conseguimos acesso a um
// mais atualizado em SP". O mapa vem do Google (Map Tiles API) quando a
// GOOGLE_MAPS_KEY existe; sem ela, sem sessão ou com os quadros do Google
// falhando, volta ao OpenStreetMap e à CARTO, como antes (regra 280).
const { abrir, ok } = require('./harness');

const PNG = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mN8+P9/PQAI8wNPvd7POQAAAABJRU5ErkJggg==', 'base64');
const BUSCA = 'busca?q=Pinheiros&ver=mapa';

// O Google de mentira: a sessão, os quadros e o crédito do pedaço na tela.
function google(pedidos, { sessao = 200, quadros = 200 } = {}) {
  return route => {
    const u = route.request().url();
    pedidos.push({ u, corpo: route.request().postData() });
    if (u.includes('/v1/createSession')) {
      if (sessao !== 200) return route.fulfill({ status: sessao, contentType: 'application/json', body: '{"error":{"code":403}}' });
      return route.fulfill({ contentType: 'application/json', body: JSON.stringify({ session: 'sessao-teste', expiry: String(Math.floor(Date.now() / 1000) + 14 * 86400), tileWidth: 256, tileHeight: 256, imageFormat: 'png' }) });
    }
    if (u.includes('/tile/v1/viewport')) return route.fulfill({ contentType: 'application/json', body: JSON.stringify({ copyright: 'Dados cartográficos ©2026 Google', maxZoomRects: [] }) });
    if (u.includes('/v1/2dtiles/')) return quadros === 200 ? route.fulfill({ contentType: 'image/png', body: PNG }) : route.fulfill({ status: quadros, body: '' });
    return route.abort();
  };
}
const tela = page => page.evaluate(() => {
  const quadros = [...document.querySelectorAll('#map .leaflet-tile')].map(i => i.src);
  return {
    quadros: quadros.length,
    google: quadros.filter(s => s.includes('tile.googleapis.com/v1/2dtiles/')).length,
    exemplo: quadros[quadros.length - 1] || '',
    credito: document.querySelector('#map .leaflet-control-attribution')?.innerText || '',
    logo: !!document.querySelector('#map .leaflet-bottom.leaflet-left .mapa-logo-google img[alt="Google"]'),
    guardada: localStorage.getItem('gt_mapa_google'),
  };
});

(async () => {
  // ---- sem a chave: o mapa de antes ----
  let pedidos = [];
  let { browser, page } = await abrir({ q: BUSCA, leafletDeVerdade: true, google: google(pedidos) });
  await page.waitForTimeout(1500);
  let r = await tela(page);
  ok(r.quadros > 0 && r.google === 0 && pedidos.length === 0, 'sem a chave, nenhum pedido ao Google e os quadros de antes — ' + r.quadros + ' quadros, ' + pedidos.length + ' pedidos');
  ok(!r.logo && r.credito.includes('OpenStreetMap'), 'sem a chave, sem o logo do Google e com o crédito do OpenStreetMap — ' + r.credito);
  await browser.close();

  // ---- com a chave, primeira visita: cria a sessão e troca para o Google ----
  pedidos = [];
  ({ browser, page } = await abrir({ q: BUSCA, leafletDeVerdade: true, chaveDoMapa: 'chave-teste-123456', google: google(pedidos) }));
  await page.waitForTimeout(2000);
  r = await tela(page);
  const sessao = pedidos.find(p => p.u.includes('/v1/createSession'));
  const corpo = sessao ? JSON.parse(sessao.corpo || '{}') : {};
  ok(sessao && sessao.u.includes('key=chave-teste-123456'), 'cria a sessão do Google com a chave');
  ok(corpo.mapType === 'roadmap' && corpo.language === 'pt-BR' && corpo.region === 'BR', 'mapa de ruas, em português, do Brasil — ' + JSON.stringify(corpo));
  ok(JSON.stringify(corpo.styles || []).includes('poi.business'), 'sem os comércios do Google, só os alfinetes das academias');
  ok(r.quadros > 0 && r.google === r.quadros && r.exemplo.includes('session=sessao-teste') && r.exemplo.includes('key=chave-teste-123456'), 'todos os quadros vêm do Google, com a sessão e a chave — ' + r.google + '/' + r.quadros);
  ok(r.logo, 'o logo do Google no canto de baixo, à esquerda');
  ok(r.credito.includes('Dados cartográficos ©2026 Google') && !r.credito.includes('OpenStreetMap'), 'o crédito é o que o Google manda para o pedaço na tela — ' + r.credito);
  ok(pedidos.some(p => p.u.includes('/tile/v1/viewport') && /zoom=\d+/.test(p.u) && /north=-?\d/.test(p.u)), 'pede o crédito com o zoom e os limites do mapa');
  const guardada = JSON.parse(r.guardada || '{}');
  ok(guardada.session === 'sessao-teste' && guardada.ate > Date.now() + 10 * 86400e3 && guardada.chave === '123456', 'guarda a sessão para a próxima visita (sem guardar a chave inteira) — ' + r.guardada);
  // Mexer um pouco no mapa não repete o crédito; mudar o zoom pede de novo.
  const creditos = () => pedidos.filter(p => p.u.includes('/tile/v1/viewport')).length;
  const antes = creditos();
  await page.evaluate(() => __map.panBy([8, 8], { animate: false }));
  await page.waitForTimeout(700);
  ok(creditos() === antes, 'mexer um pouco no mapa não pede o crédito de novo — ' + antes + ' → ' + creditos());
  await page.evaluate(() => __map.setZoom(__map.getZoom() - 2, { animate: false }));
  await page.waitForTimeout(700);
  ok(creditos() === antes + 1, 'mudar o zoom pede o crédito do novo pedaço — ' + creditos());
  await browser.close();

  // ---- segunda visita: a sessão guardada, direto no Google ----
  pedidos = [];
  const outros = [];
  ({ browser, page } = await abrir({ q: BUSCA, leafletDeVerdade: true, chaveDoMapa: 'chave-teste-123456', google: google(pedidos),
    sessaoDoMapa: { session: 'sessao-antiga', ate: Date.now() + 7 * 86400e3, chave: '123456', alta: false } }));
  page.on('request', q => { if (/openstreetmap\.org\/\d|cartocdn/.test(q.url())) outros.push(q.url()); });
  await page.waitForTimeout(1500);
  r = await tela(page);
  ok(!pedidos.some(p => p.u.includes('/v1/createSession')), 'com a sessão guardada, não cria outra');
  ok(r.quadros > 0 && r.google === r.quadros && r.exemplo.includes('session=sessao-antiga') && outros.length === 0, 'os quadros já começam no Google, sem baixar os do OpenStreetMap — ' + r.google + '/' + r.quadros + ', ' + outros.length + ' de fora');
  await browser.close();

  // ---- a sessão vencida ou de outra chave não serve ----
  pedidos = [];
  ({ browser, page } = await abrir({ q: BUSCA, leafletDeVerdade: true, chaveDoMapa: 'chave-nova-654321', google: google(pedidos),
    sessaoDoMapa: { session: 'sessao-antiga', ate: Date.now() + 7 * 86400e3, chave: '123456', alta: false } }));
  await page.waitForTimeout(1500);
  r = await tela(page);
  ok(pedidos.some(p => p.u.includes('/v1/createSession')) && r.exemplo.includes('session=sessao-teste'), 'chave trocada: cria uma sessão nova');
  await browser.close();

  // ---- os quadros do Google falhando (cota do dia, chave fora do endereço) ----
  pedidos = [];
  ({ browser, page } = await abrir({ q: BUSCA, leafletDeVerdade: true, chaveDoMapa: 'chave-teste-123456', google: google(pedidos, { quadros: 429 }) }));
  await page.waitForTimeout(2500);
  r = await tela(page);
  ok(r.quadros > 0 && r.google === 0 && r.exemplo.includes('cartocdn'), 'quadros do Google falhando: o mapa vai para a CARTO — ' + r.exemplo.slice(0, 60));
  ok(!r.logo && r.credito.includes('CARTO'), 'sai o logo do Google e entra o crédito da CARTO — ' + r.credito);
  ok(r.guardada === null, 'esquece a sessão, para criar outra na próxima visita');
  await browser.close();

  // ---- o Google recusa a sessão: fica no OpenStreetMap ----
  pedidos = [];
  ({ browser, page } = await abrir({ q: BUSCA, leafletDeVerdade: true, chaveDoMapa: 'chave-teste-123456', google: google(pedidos, { sessao: 403 }) }));
  await page.waitForTimeout(1500);
  r = await tela(page);
  ok(r.quadros > 0 && r.google === 0 && !r.logo && r.guardada === null, 'sem sessão, o mapa fica no de antes, sem o logo — ' + r.exemplo.slice(0, 50));
  await browser.close();
})();
