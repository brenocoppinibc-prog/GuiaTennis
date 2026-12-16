// Regra 367 (16/12/2026): "Teve provavelmente algumas pessoas que pesquisaram
// escrito Moema, só que era Moema aqui na cidade de São Paulo, e foi uma Moema
// lá em Lagoa da Prata." Um nome solto fica no lugar com esse nome perto das
// academias do Guia (e de onde a pessoa está), e a cidade com o mesmo nome
// fica a um toque: "Procurar em Moema - MG", como o "Pesquisar em vez disso"
// do Google e a lista de destinos do Booking.
const { abrir, ok } = require('./harness');

const CHAVE = 'chave-teste-123456';
const area = (areaType, lat, lng, title, municipality, uf) => ({ type: 'area', areaType, title, position: { type: 'Point', coordinates: [lng, lat] }, address: { municipality, countrySubdivisionCodeIso: 'BR-' + uf } });
const rua = (lat, lng, street, municipality) => ({ type: 'street', title: street, position: { type: 'Point', coordinates: [lng, lat] }, address: { street, municipality, countrySubdivisionCodeIso: 'BR-SP' } });
const MOEMA_MG = area('municipality', -19.8430, -45.4150, 'Moema', 'Moema', 'MG');
const MOEMA_SP = area('neighborhood', -23.6031, -46.6616, 'Moema, São Paulo', 'São Paulo', 'SP');
const VILA_MOEMA = area('neighborhood', -28.4735, -48.9963, 'Vila Moema, Tubarão', 'Tubarão', 'SC');
const CAMPINAS = area('municipality', -22.9074, -47.0629, 'Campinas', 'Campinas', 'SP');
const PINHEIROS_SP = area('neighborhood', -23.5670, -46.7019, 'Pinheiros, São Paulo', 'São Paulo', 'SP');
const PINHEIROS_ES = area('municipality', -18.4141, -40.2171, 'Pinheiros', 'Pinheiros', 'ES');

// A TomTom de mentira, como a de verdade: chave e versão no cabeçalho.
function tomtom(pedidos, responder) {
  return route => {
    const u = route.request().url();
    if (!u.includes('/maps/orbis/places/geocode')) return route.fulfill({ status: 404, body: '' });
    if (route.request().method() === 'OPTIONS') return route.fulfill({ status: 204, body: '' });
    const q = new URL(u).searchParams, h = route.request().headers();
    pedidos.push(q);
    if (h['tomtom-api-key'] !== CHAVE || h['tomtom-api-version'] !== '2' || !h['attributes']) return route.fulfill({ status: 401, body: '{}' });
    return route.fulfill({ contentType: 'application/json', body: JSON.stringify({ results: responder(q.get('query') || '', q.get('types') || '') || [] }) });
  };
}
// Em ordem de relevância, como a TomTom sem saber de onde a pessoa é: a cidade
// mineira na frente.
const NOMES = (query, tipos) => {
  if (tipos !== 'area') return /Campinas/.test(query) ? [rua(-23.5636, -46.6544, 'Alameda Campinas', 'São Paulo')] : [];
  if (/^Moema - MG$/.test(query)) return [MOEMA_MG];
  if (/^Moema/.test(query)) return [MOEMA_MG, MOEMA_SP, VILA_MOEMA];
  if (/^Campinas$/.test(query)) return [CAMPINAS];
  if (/^Pinheiros/.test(query)) return [PINHEIROS_SP, PINHEIROS_ES];
  return [];
};
const buscar = async (page, termo) => {
  await page.evaluate(t => { state.cep = t; state.page = 'search'; render(); }, termo);
  await page.evaluate(() => doSearch());
  await page.waitForFunction(() => state.searchStatus === 'done' || state.searchStatus === 'error', null, { timeout: 15000 }).catch(() => {});
  return page.evaluate(() => ({ origem: state.origin, status: state.searchStatus, ultima: localStorage.getItem('guiatennis_ultima_busca_v1') || '' }));
};
const linha = page => page.evaluate(() => (document.querySelector('.search-header .status-info')?.innerText || '').replace(/\s+/g, ' ').trim());
const perto = (a, b) => Math.abs(a - b) < 0.001;

(async () => {
  // ---- TomTom: "Moema" fica em São Paulo, e Moema (MG) a um toque ----
  let pedidos = [];
  let { browser, page } = await abrir({ chaveDoMapa: CHAVE, tomtom: tomtom(pedidos, NOMES) });
  await page.waitForFunction(() => state.allCourts && state.allCourts.length > 0, null, { timeout: 10000 });
  let r = await buscar(page, 'Moema');
  const qArea = pedidos.find(q => q.get('types') === 'area');
  ok(r.status === 'done' && perto(r.origem.lat, -23.6031), '"Moema" fica no bairro de São Paulo, perto das academias, e não na cidade de Minas — ' + (r.origem && r.origem.lat));
  ok(qArea && qArea.get('position') === '-46.6333,-23.5505' && qArea.get('maxResults') === '10', 'a busca vai à TomTom puxada para São Paulo (position), com os bairros e as cidades — ' + (qArea && qArea.get('position')));
  ok(r.origem.outro === 'Moema - MG', 'a cidade com o mesmo nome fica guardada para o "Procurar em" — ' + r.origem.outro);
  ok(!r.ultima.includes('outro') && !r.ultima.includes('-19.84') && !r.ultima.includes('-23.603'), 'nada da TomTom vai para a última busca do aparelho');
  let t = await linha(page);
  // Regra 369: o "Procurar em" não aparece de cara; é ajuda para quem repete a busca.
  ok(/A partir de Pinheiros, São Paulo/.test(t) && !/Procurar em/.test(t) && !(await page.$('#push-mesmo-lugar')), 'na primeira busca, só "A partir de…": nada de "Procurar em" de cara — ' + t);
  // A mesma busca de novo: o push de ajuda, com a outra Moema.
  r = await buscar(page, 'Moema');
  const push = await page.evaluate(() => (document.getElementById('push-mesmo-lugar')?.innerText || '').replace(/\s+/g, ' ').trim());
  ok(/Está com dificuldade para achar o lugar\? A busca está em Pinheiros, São Paulo\. Existe também Moema - MG\. Procurar em Moema - MG Usar minha localização/.test(push), 'buscou "Moema" de novo: o push pergunta se está com dificuldade e oferece Moema - MG — ' + push);
  ok(!/Tubarão|Vila Moema/.test(push), 'só o nome igual conta: a Vila Moema, de Tubarão, fica de fora');

  // O toque em "Procurar em Moema - MG" busca a cidade mineira.
  pedidos.length = 0;
  await page.click('#buscar-outro-lugar');
  await page.waitForFunction(() => state.searchStatus === 'done' && state.cep === 'Moema - MG' && state.origin && state.origin.lat < -19 && state.origin.lat > -20.5, null, { timeout: 15000 }).catch(() => {});
  r = await page.evaluate(() => ({ origem: state.origin, cep: state.cep, caixa: document.getElementById('cep-input')?.value }));
  ok(r.cep === 'Moema - MG' && r.caixa === 'Moema - MG' && perto(r.origem.lat, -19.8430), 'o toque busca "Moema - MG" e a busca fica na cidade de Minas — ' + JSON.stringify([r.cep, r.origem && r.origem.lat]));
  ok(pedidos.some(q => q.get('query') === 'Moema - MG'), 'a nova busca leva o estado para a TomTom');
  ok(!r.origem.outro && !(await page.$('#buscar-outro-lugar')) && !(await page.$('#push-mesmo-lugar')), 'com o estado digitado, nenhum outro lugar é oferecido, e o push fechou');
  r = await buscar(page, 'Moema - MG');
  ok(!(await page.$('#push-mesmo-lugar')), 'usado uma vez, o push não volta nesta aba');
  // "Moema MG", com o estado em maiúsculas depois de um espaço, também vale.
  r = await buscar(page, 'Moema MG');
  ok(perto(r.origem.lat, -19.8430), '"Moema MG" (sem traço) também fica em Minas — ' + (r.origem && r.origem.lat));

  // "Campinas": a cidade, não a Alameda Campinas, em São Paulo.
  r = await buscar(page, 'Campinas');
  ok(perto(r.origem.lat, -22.9074) && !r.origem.outro, '"Campinas" é a cidade, não a Alameda Campinas — ' + (r.origem && r.origem.lat));

  // A TomTom recusa só o pedido dos bairros e das cidades (passou de 5 por
  // segundo): a rua não decide, segue o OpenStreetMap.
  await browser.close();
  pedidos = [];
  ({ browser, page } = await abrir({ chaveDoMapa: CHAVE, tomtom: route => {
    const u = route.request().url();
    if (u.includes('geocode') && new URL(u).searchParams.get('types') === 'area') return route.fulfill({ status: 429, body: '{}' });
    return tomtom(pedidos, NOMES)(route);
  } }));
  await page.waitForFunction(() => state.allCourts && state.allCourts.length > 0, null, { timeout: 10000 });
  r = await buscar(page, 'Campinas');
  ok(r.status === 'done' && r.origem.lat === -23.56 && !r.origem.daTomTom, 'a TomTom recusou os bairros e as cidades (429): "Campinas" não vira a Alameda Campinas, segue o OpenStreetMap — ' + (r.origem && r.origem.lat));
  await browser.close();
  pedidos = [];
  ({ browser, page } = await abrir({ chaveDoMapa: CHAVE, tomtom: tomtom(pedidos, NOMES) }));
  await page.waitForFunction(() => state.allCourts && state.allCourts.length > 0, null, { timeout: 10000 });

  // "Pinheiros - ES" com o estado: a cidade do Espírito Santo, mesmo longe das academias.
  r = await buscar(page, 'Pinheiros - ES');
  ok(perto(r.origem.lat, -18.4141), '"Pinheiros - ES" fica no Espírito Santo — ' + (r.origem && r.origem.lat));
  // "Pinheiros" solto: São Paulo, com Pinheiros (ES) a um toque.
  r = await buscar(page, 'Pinheiros');
  ok(perto(r.origem.lat, -23.5670) && r.origem.outro === 'Pinheiros - ES', '"Pinheiros" fica em São Paulo e oferece Pinheiros - ES — ' + r.origem.outro);
  // Com a cidade digitada, nada a oferecer.
  r = await buscar(page, 'Moema, São Paulo');
  ok(perto(r.origem.lat, -23.6031) && !r.origem.outro && !(await page.$('#buscar-outro-lugar')), '"Moema, São Paulo": a cidade digitada resolve, sem "Procurar em"');
  await browser.close();

  // ---- Regra 368: de onde a pessoa busca (a cidade aproximada da conexão) ----
  // "Se alguém tá buscando quadra em Moema, quer dizer que é de São Paulo, se
  // tá em São Paulo. Se tá no Rio, é Moema do Rio."
  for (const [onde, posicao, lat, outro, nome] of [
    [{ cidade: 'Osasco', uf: 'SP', lat: -23.5329, lng: -46.7916 }, '-46.7916,-23.5329', -23.6031, 'Moema - MG', 'em Osasco: Moema de São Paulo, com Moema - MG a um toque'],
    [{ cidade: 'Lagoa da Prata', uf: 'MG', lat: -20.0228, lng: -45.5436 }, '-45.5436,-20.0228', -19.8430, 'Moema, São Paulo - SP', 'em Lagoa da Prata: Moema de Minas, com a de São Paulo a um toque'],
    [{ cidade: 'Rio de Janeiro', uf: 'RJ', lat: -22.9068, lng: -43.1729 }, '-43.1729,-22.9068', -23.6031, 'Moema - MG', 'no Rio, sem Moema por perto: a de São Paulo, onde tem academia'],
  ]) {
    pedidos = [];
    ({ browser, page } = await abrir({ chaveDoMapa: CHAVE, tomtom: tomtom(pedidos, NOMES) }));
    await page.evaluate(o => sessionStorage.setItem('guiatennis_onde_v1', JSON.stringify(o)), onde);
    await page.waitForFunction(() => state.allCourts && state.allCourts.length > 0, null, { timeout: 10000 });
    r = await buscar(page, 'Moema');
    const q = pedidos.find(x => x.get('types') === 'area');
    ok(q && q.get('position') === posicao && perto(r.origem.lat, lat) && r.origem.outro === outro, nome + ' — ' + JSON.stringify([q && q.get('position'), r.origem && r.origem.lat, r.origem && r.origem.outro]));
    await browser.close();
  }
  // Sem a cidade da conexão, a cidade das preferências.
  pedidos = [];
  ({ browser, page } = await abrir({ chaveDoMapa: CHAVE, jogador: true, tomtom: tomtom(pedidos, NOMES) }));
  await page.waitForFunction(() => state.allCourts && state.allCourts.length > 0 && typeof jogador !== 'undefined' && jogador, null, { timeout: 10000 });
  await page.evaluate(() => { jogador.guardados = { ...(jogador.guardados || {}), preferencias: { cidade: 'Lagoa da Prata', uf: 'MG', lat: -20.0228, lng: -45.5436 } }; });
  const pref = await page.evaluate(() => JSON.stringify(lerPreferencias()));
  r = await buscar(page, 'Moema');
  ok(perto(r.origem.lat, -19.8430), 'sem a cidade da conexão, vale a cidade das preferências (Lagoa da Prata): Moema de Minas — ' + pref);
  await browser.close();

  // ---- Sem a TomTom (sem chave): o OpenStreetMap, com a mesma escolha ----
  const nominatim = [];
  ({ browser, page } = await abrir({}));
  await page.route('**/nominatim**', route => {
    const u = route.request().url();
    if (u.includes('reverse')) return route.fulfill({ contentType: 'application/json', body: JSON.stringify({ lat: '-23.56', lon: '-46.68', address: { suburb: 'Moema', city: 'São Paulo' } }) });
    const q = new URL(u).searchParams.get('q') || '';
    nominatim.push(q);
    const mg = { lat: '-19.8430', lon: '-45.4150', name: 'Moema', addresstype: 'town', display_name: 'Moema, Minas Gerais, Brasil', address: { town: 'Moema', state: 'Minas Gerais', 'ISO3166-2-lvl4': 'BR-MG' } };
    const sp = { lat: '-23.6031', lon: '-46.6616', name: 'Moema', addresstype: 'suburb', display_name: 'Moema, São Paulo, Brasil', address: { suburb: 'Moema', city: 'São Paulo', 'ISO3166-2-lvl4': 'BR-SP' } };
    return route.fulfill({ contentType: 'application/json', body: JSON.stringify(/MG/.test(q) ? [mg] : /Moema/.test(q) ? [mg, sp] : []) });
  });
  await page.waitForFunction(() => state.allCourts && state.allCourts.length > 0, null, { timeout: 10000 });
  r = await buscar(page, 'Moema');
  ok(perto(r.origem.lat, -23.6031) && r.origem.outro === 'Moema - MG', 'sem a TomTom, "Moema" também fica em São Paulo e oferece Moema - MG — ' + JSON.stringify([r.origem && r.origem.lat, r.origem && r.origem.outro]));
  ok(r.ultima.includes('-23.6') && !r.ultima.includes('outro'), 'a última busca guarda o ponto do OpenStreetMap (arredondado), sem o "Procurar em"');
  r = await buscar(page, 'Moema');
  await page.click('#buscar-outro-lugar');
  await page.waitForFunction(() => state.searchStatus === 'done' && state.cep === 'Moema - MG' && state.origin && state.origin.lat > -20.5, null, { timeout: 15000 }).catch(() => {});
  r = await page.evaluate(() => state.origin);
  ok(perto(r.lat, -19.8430) && nominatim.includes('Moema, MG, Brasil'), 'o toque busca "Moema, MG" no OpenStreetMap e fica em Minas — ' + nominatim.slice(-1));
  await browser.close();

  // ---- Regra 369: quando o push de ajuda não aparece ----
  pedidos = [];
  ({ browser, page } = await abrir({ chaveDoMapa: CHAVE, tomtom: tomtom(pedidos, NOMES) }));
  await page.waitForFunction(() => state.allCourts && state.allCourts.length > 0, null, { timeout: 10000 });
  const temPush = () => page.$('#push-mesmo-lugar').then(x => !!x);
  await buscar(page, 'Moema');
  await page.evaluate(() => { state.modalidadeFilters = ['aula']; });
  await buscar(page, 'Moema');
  ok(!(await temPush()), 'mudou o filtro e buscou de novo: é refinar, não dificuldade — sem push');
  await buscar(page, 'Campinas');
  ok(!(await temPush()), 'buscou outro lugar: sem push');
  await buscar(page, 'Campinas');
  await page.evaluate(() => { state.page = 'perfil'; render(); state.page = 'search'; render(); });
  ok(!(await temPush()), 'saiu da busca (ficha ou outra página): o push some');
  await buscar(page, 'Campinas');
  ok(!(await temPush()), 'depois de sair, a próxima busca igual começa a conta de novo');
  // Sem outro lugar com o mesmo nome: a localização do celular e o chat.
  await buscar(page, 'Campinas');
  let txt = await page.evaluate(() => (document.getElementById('push-mesmo-lugar')?.innerText || '').replace(/\s+/g, ' ').trim());
  ok(/A busca está em Pinheiros, São Paulo\. Use a localização do celular ou escreva o bairro com a cidade\. Usar minha localização Falar com o chat de ajuda/.test(txt), 'sem outro lugar com o nome, o push oferece a localização do celular e o chat — ' + txt);
  await page.click('#push-mesmo-x');
  await buscar(page, 'Campinas');
  await buscar(page, 'Campinas');
  ok(!(await temPush()), 'fechado no ✕, não volta nesta aba');
  await browser.close();
  console.log('\nmesmo-nome.js: fim');
})();
