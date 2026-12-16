// Regra 364 (16/12/2026): "faça que onde procura academias seja pelo tom tom
// tbm e todas as outras opções tbm". A busca de endereço passa primeiro pela
// TomTom (Geocoding do Orbis, mesma chave do mapa); sem chave, recusada ou sem
// resultado que combine com o digitado, segue o OpenStreetMap. Os termos da
// TomTom (11.4) proíbem guardar o que ela devolve: o ponto dela nunca vai para
// o banco nem para o aparelho.
const { abrir, ok, irParte, salvarFicha } = require('./harness');

const CHAVE = 'chave-teste-123456';
const texto = (page, sel) => page.evaluate((sel) => (document.querySelector(sel)?.innerText || '').replace(/\s+/g, ' ').trim(), sel);
const res = (tipo, lat, lng, a, title) => ({ type: tipo, title: title || '', position: { type: 'Point', coordinates: [lng, lat] }, address: a });

// A TomTom de mentira: responde a busca de endereço; os quadros do mapa, vazio.
// Como a de verdade (conferido em 16/12): sem a chave no cabeçalho, 401; sem o
// "Attributes", 400.
function tomtom(pedidos, responder) {
  return route => {
    const u = route.request().url();
    if (u.includes('/maps/orbis/places/geocode')) {
      const q = new URL(u).searchParams, h = route.request().headers();
      if (route.request().method() === 'OPTIONS') return route.fulfill({ status: 204, body: '' });
      pedidos.push(q);
      if (h['tomtom-api-key'] !== CHAVE) return route.fulfill({ status: 401, contentType: 'application/json', body: '{"detailedError":{"code":"Unauthorized"}}' });
      if (h['tomtom-api-version'] !== '2' || !h['attributes']) return route.fulfill({ status: 400, contentType: 'application/json', body: '{"detailedError":{"code":"BAD_REQUEST"}}' });
      const r = responder(q.get('query') || '');
      if (typeof r === 'number') return route.fulfill({ status: r, body: '{}' });
      return route.fulfill({ contentType: 'application/json', body: JSON.stringify({ results: r || [] }) });
    }
    return route.fulfill({ status: 404, body: '' });
  };
}
const AUGUSTA = q => /Augusta/i.test(q) ? [
  res('street', -23.5550, -46.6610, { street: 'Rua Augusta', municipality: 'São Paulo' }),
  res('address', -23.5571, -46.6623, { street: 'Rua Augusta', houseNumber: '1500', municipality: 'São Paulo', postalCode: '01304-001' }),
] : [];
const buscar = async (page, termo) => {
  await page.evaluate(t => { state.cep = t; render(); }, termo);
  await page.evaluate(() => doSearch());
  await page.waitForFunction(() => state.searchStatus === 'done' || state.searchStatus === 'error', null, { timeout: 8000 }).catch(() => {});
  return page.evaluate(() => ({ origem: state.origin, status: state.searchStatus, ultima: JSON.parse(localStorage.getItem('guiatennis_ultima_busca_v1') || 'null') }));
};

(async () => {
  // ---- com a chave: o endereço pela TomTom, com o número da porta ----
  let pedidos = [], nominatim = [];
  let { browser, page } = await abrir({ chaveDoMapa: CHAVE, tomtom: tomtom(pedidos, AUGUSTA) });
  page.on('request', q => { if (q.url().includes('nominatim')) nominatim.push(q.url()); });
  let r = await buscar(page, 'Rua Augusta, 1500, São Paulo');
  const q = pedidos[0];
  ok(r.status === 'done' && r.origem.lat === -23.5571 && r.origem.lng === -46.6623, 'a busca acha o endereço pela TomTom, na porta do número — ' + JSON.stringify(r.origem && [r.origem.lat, r.origem.lng]));
  ok(q && !q.get('key') && q.get('countryCodesIso2') === 'BR', 'o Geocoding do Orbis (versão 2), com a chave do mapa no cabeçalho, fora do endereço, e só o Brasil');
  ok(!nominatim.some(u => u.includes('/search')), 'achou na TomTom: nenhuma busca no OpenStreetMap (só o bairro pelo ponto)');
  ok(r.origem.bairro === 'Pinheiros' && r.origem.cidade === 'São Paulo', 'o bairro e a cidade vêm do OpenStreetMap — ' + r.origem.bairro + ', ' + r.origem.cidade);
  ok(r.ultima && r.ultima.lat === -23.56 && r.ultima.lng === -46.68, 'a última busca guarda o ponto do OpenStreetMap, nunca o da TomTom — ' + JSON.stringify(r.ultima && [r.ultima.lat, r.ultima.lng]));

  // Lugar (shopping, escola): a TomTom só acha rua com o mesmo nome; vale o OpenStreetMap.
  await browser.close();
  pedidos = []; nominatim = [];
  ({ browser, page } = await abrir({ chaveDoMapa: CHAVE, tomtom: tomtom(pedidos, () => [res('street', -23.6100, -46.7200, { street: 'Rua Morumbi', municipality: 'São Paulo' })]) }));
  page.on('request', q => { if (q.url().includes('nominatim')) nominatim.push(q.url()); });
  r = await buscar(page, 'Shopping Morumbi');
  // Regra 367: um nome solto procura também os bairros e as cidades (dois pedidos juntos).
  ok(pedidos.length === 2 && pedidos.some(q => q.get('types') === 'area') && r.origem.lat === -23.56 && nominatim.some(u => u.includes('/search')), '"Shopping Morumbi" não vira a Rua Morumbi: segue o OpenStreetMap — ' + (r.origem && r.origem.lat));
  await browser.close();

  // Passou da cota grátis (a TomTom recusa): segue o OpenStreetMap, sem erro.
  pedidos = [];
  ({ browser, page } = await abrir({ chaveDoMapa: CHAVE, tomtom: tomtom(pedidos, () => 429) }));
  r = await buscar(page, 'Rua Augusta, 1500, São Paulo');
  ok(pedidos.length === 1 && r.status === 'done' && r.origem.lat === -23.56, 'TomTom recusou (429): a busca segue pelo OpenStreetMap — ' + r.status);
  await browser.close();

  // Sem a chave: nenhum pedido à TomTom, como antes.
  pedidos = [];
  ({ browser, page } = await abrir({ tomtom: tomtom(pedidos, AUGUSTA) }));
  r = await buscar(page, 'Rua Augusta, 1500, São Paulo');
  ok(pedidos.length === 0 && r.status === 'done', 'sem a chave, nenhum pedido à TomTom');
  await browser.close();

  // ---- cadastro: o ponto da TomTom abre o mapa, mas só o toque da pessoa grava ----
  const cadastro = async (responder) => {
    pedidos = [];
    ({ browser, page } = await abrir({ chaveDoMapa: CHAVE, tomtom: tomtom(pedidos, responder) }));
    await page.evaluate(() => { window.__form = null; state.showRegister = true; state.registerStatus = 'idle'; render(); });
    await page.waitForTimeout(200);
    await page.evaluate(() => { Object.assign(window.__form, { name: 'Arena TomTom', phone: '11999990000', consent: true, modalidades: ['locacao'], quadras: { saibro_coberta: 1 }, address: 'Rua Nova', numero: '10', bairro: 'Pinheiros', cidade: 'São Paulo' }); render(); });
    await irParte(page, 'dados');
    await page.click('#reg-ponto-buscar');
    await page.waitForSelector('#reg-ponto-mapa', { timeout: 6000 }).catch(() => {});
    return page.evaluate(() => { const f = window.__form; return { lat: f.__lat, lng: f.__lng, tomtom: !!f.__pontoTomTom, guardavel: f.__pontoGuardavel }; });
  };
  const enviar = async () => {
    await irParte(page, 'revisar');
    await page.evaluate(() => { saveVisitor({ nome: 'Rita Teste', contato: '11988887777' }); window.__form.__planoEscolhido = 'basico'; });
    await salvarFicha(page);
    await page.waitForFunction(() => window.__db.academias.some(a => a.name === 'Arena TomTom'), null, { timeout: 9000 }).catch(() => {});
    return page.evaluate(() => { const a = window.__db.academias.find(a => a.name === 'Arena TomTom'); return a ? [a.lat, a.lng] : 'sem academia'; });
  };
  // A TomTom acha a porta longe do trecho do OpenStreetMap (1,4 km).
  const longe = () => [res('address', -23.5700, -46.6900, { street: 'Rua Nova', houseNumber: '10', municipality: 'São Paulo' })];
  let p = await cadastro(longe);
  ok(p.tomtom && p.lat === -23.57 && p.lng === -46.69 && !p.guardavel, 'cadastro: o mapa abre na porta achada pela TomTom — ' + JSON.stringify(p));
  ok((await texto(page, '#reg-ponto-s')).includes('Toque na entrada da academia para confirmar o ponto'), 'e pede o toque na entrada para confirmar');
  let salvo = await enviar();
  ok(Array.isArray(salvo) && salvo[0] === null && salvo[1] === null, 'sem o toque, o ponto da TomTom não vai para o banco — ' + JSON.stringify(salvo));
  await browser.close();
  p = await cadastro(longe);
  await page.evaluate(() => guardarRascunho());
  const rascunho = await page.evaluate(() => sessionStorage.getItem('guiatennis_rascunho_v1') || Object.keys(sessionStorage).map(k => sessionStorage.getItem(k)).join(' '));
  ok(p.tomtom && !rascunho.includes('-23.57') && !rascunho.includes('-46.69'), 'o rascunho da aba não guarda o ponto da TomTom');
  await browser.close();

  p = await cadastro(longe);
  await page.evaluate(() => moverPontoDaFicha(-23.57005, -46.69004));
  salvo = await enviar();
  ok(salvo[0] === -23.57005 && salvo[1] === -46.69004, 'com o toque na entrada, vai o ponto da pessoa — ' + JSON.stringify(salvo));
  await browser.close();

  // Regra 365: a porta do número na TomTom vence o trecho da rua do OpenStreetMap, mesmo perto (70 m).
  p = await cadastro(() => [res('address', -23.5605, -46.6805, { street: 'Rua Nova', houseNumber: '10', municipality: 'São Paulo' })]);
  ok(p.tomtom && p.lat === -23.5605 && p.guardavel && p.guardavel.lat === -23.56, 'a porta da TomTom vence o trecho da rua do OpenStreetMap, mesmo perto — ' + JSON.stringify(p));
  salvo = await enviar();
  ok(salvo[0] === -23.56 && salvo[1] === -46.68, 'sem o toque, vai o trecho do OpenStreetMap (a até 500 m), nunca o ponto da TomTom — ' + JSON.stringify(salvo));
  await browser.close();
  // Os dois só acham a rua, no mesmo lugar (até 150 m): vale o ponto do OpenStreetMap, que pode ser gravado.
  p = await cadastro(() => [res('street', -23.5605, -46.6805, { street: 'Rua Nova', municipality: 'São Paulo' })]);
  ok(!p.tomtom && p.lat === -23.56 && p.lng === -46.68, 'só a rua nos dois, no mesmo lugar: fica o ponto do OpenStreetMap — ' + JSON.stringify(p));
  salvo = await enviar();
  ok(salvo[0] === -23.56 && salvo[1] === -46.68, 'e ele vai para o banco sem precisar do toque — ' + JSON.stringify(salvo));
  await browser.close();

  // Rua de outra cidade, na TomTom, não vale.
  p = await cadastro(() => [res('address', -22.9000, -47.0600, { street: 'Rua Nova', houseNumber: '10', municipality: 'Campinas' })]);
  ok(!p.tomtom && p.lat === -23.56, 'a Rua Nova de Campinas não vale para São Paulo — ' + JSON.stringify(p));
  await browser.close();

  // ---- regra 365: na ficha, o alfinete na porta achada pela TomTom (sem gravar) ----
  const ficha = async (responder, extra = {}) => {
    pedidos = [];
    ({ browser, page } = await abrir({ chaveDoMapa: CHAVE, leafletDeVerdade: true, tomtom: tomtom(pedidos, responder), ...extra }));
    await page.evaluate(() => openCourt('a1'));
    await page.waitForTimeout(1500);
    return page.evaluate(() => {
      let pino = null;
      if (typeof __miniMap !== 'undefined' && __miniMap) __miniMap.eachLayer(l => { if (l instanceof L.Marker) pino = l.getLatLng(); });
      const a = window.__db.academias.find(x => x.id === 'a1');
      return { pino: pino && [pino.lat, pino.lng], zoom: __miniMap && __miniMap.getZoom(), banco: [a.lat, a.lng] };
    });
  };
  const porta = q => /Rua A/.test(q) ? [res('street', -23.5590, -46.6790, { street: 'Rua A', municipality: 'São Paulo' }), res('address', -23.5612, -46.6815, { street: 'Rua A', houseNumber: '1', municipality: 'São Paulo' })] : [];
  let f = await ficha(porta);
  ok(f.pino && f.pino[0] === -23.5612 && f.pino[1] === -46.6815 && f.zoom === 17, 'na ficha, o alfinete vai para a porta do número achada pela TomTom — ' + JSON.stringify(f));
  ok(f.banco[0] === -23.56 && f.banco[1] === -46.68 && pedidos.length === 1, 'e o ponto do banco continua o mesmo (não grava o da TomTom), com uma busca só');
  await page.evaluate(() => { render(); render(); });
  await page.waitForTimeout(300);
  ok(pedidos.length === 1, 'redesenhar a ficha não busca de novo — ' + pedidos.length);
  await page.evaluate(() => { state.page = 'home'; state.selected = null; render(); });
  await page.evaluate(() => openCourt('a1'));
  await page.waitForTimeout(1200);
  ok(pedidos.length === 2, 'sair da ficha apaga o ponto da TomTom; abrir de novo busca de novo — ' + pedidos.length);
  await browser.close();
  f = await ficha(q => [res('street', -23.5590, -46.6790, { street: 'Rua A', municipality: 'São Paulo' })]);
  ok(f.pino && f.pino[0] === -23.56 && f.zoom === 15, 'sem a porta do número na TomTom, fica o ponto guardado — ' + JSON.stringify(f));
  await browser.close();
  f = await ficha(q => [res('address', -22.9000, -47.0600, { street: 'Rua A', houseNumber: '1', municipality: 'São Paulo' })]);
  ok(f.pino && f.pino[0] === -23.56, 'porta a mais de 2 km do ponto guardado não vale — ' + JSON.stringify(f));
  await browser.close();

  console.log('\nbusca-pela-tomtom.js: fim');
})();
