// Regra 368 (16/12/2026): "E se o site for um pouco inteligente e não errar
// realmente, tipo, não dar a chance de digitar o erro, porque vai buscar a
// localização." As sugestões enquanto a pessoa digita, como o Google Maps, o
// Airbnb e o Booking: os bairros e as cidades com academia no Guia, na hora,
// e os lugares da TomTom (typeahead), puxados para onde a pessoa está, cada
// um com a cidade e o estado.
const { abrir, ok } = require('./harness');

const CHAVE = 'chave-teste-123456';
const lugar = (entityType, lat, lon, address) => ({ type: 'Geography', entityType, position: { lat, lon }, address: { countryCode: 'BR', country: 'Brasil', ...address } });
const MOEMA_SP = lugar('MunicipalitySubdivision', -23.6031, -46.6616, { municipalitySubdivision: 'Moema', municipality: 'São Paulo', countrySubdivisionName: 'São Paulo', countrySubdivisionCode: 'SP', freeformAddress: 'Moema, São Paulo' });
const MOEMA_MG = lugar('Municipality', -19.8430, -45.4150, { municipality: 'Moema', countrySubdivisionName: 'Minas Gerais', countrySubdivisionCode: 'MG', freeformAddress: 'Moema' });
const VILA_OLIMPIA = lugar('Neighbourhood', -23.5955, -46.6857, { neighbourhood: 'Vila Olímpia', municipality: 'São Paulo', countrySubdivisionName: 'São Paulo', countrySubdivisionCode: 'SP', freeformAddress: 'Vila Olímpia, São Paulo' });
const ESTADO = lugar('CountrySubdivision', -22, -48, { countrySubdivisionName: 'Moemaland', countrySubdivisionCode: 'XX', freeformAddress: 'Moemaland' });

// A TomTom de mentira: as sugestões (Search, typeahead) e a busca (Geocoding do Orbis).
function tomtom(pedidos) {
  return route => {
    const u = new URL(route.request().url());
    if (route.request().method() === 'OPTIONS') return route.fulfill({ status: 204, body: '' });
    if (u.pathname.startsWith('/search/2/search/')) {
      const q = decodeURIComponent(u.pathname.split('/').pop().replace(/\.json$/, ''));
      pedidos.push({ q, p: u.searchParams });
      if (u.searchParams.get('key') !== CHAVE) return route.fulfill({ status: 403, body: '{}' });
      const results = /^moe/i.test(q) ? [MOEMA_SP, MOEMA_MG, ESTADO] : /^vila ol/i.test(q) ? [VILA_OLIMPIA] : [];
      return route.fulfill({ contentType: 'application/json', body: JSON.stringify({ results }) });
    }
    if (u.pathname.includes('/maps/orbis/places/geocode')) {
      const q = u.searchParams.get('query') || '', area = (t, lat, lng, title, mun, uf) => ({ type: 'area', areaType: t, title, position: { coordinates: [lng, lat] }, address: { municipality: mun, countrySubdivisionCodeIso: 'BR-' + uf } });
      const results = u.searchParams.get('types') !== 'area' ? []
        : /^Moema - MG$/.test(q) ? [area('municipality', -19.8430, -45.4150, 'Moema', 'Moema', 'MG')]
        : /^Moema/.test(q) ? [area('municipality', -19.8430, -45.4150, 'Moema', 'Moema', 'MG'), area('neighborhood', -23.6031, -46.6616, 'Moema, São Paulo', 'São Paulo', 'SP')] : [];
      return route.fulfill({ contentType: 'application/json', body: JSON.stringify({ results }) });
    }
    return route.fulfill({ status: 404, body: '' });
  };
}
const lista = page => page.evaluate(() => [...document.querySelectorAll('#sc-sugestoes [data-sug]')].map(b => b.innerText.replace(/\s+/g, ' ').trim()));
const aberta = page => page.evaluate(() => { const c = document.getElementById('sc-sugestoes'); return !!c && !c.hidden; });
const digitar = async (page, texto) => { await page.click('#cep-input'); await page.fill('#cep-input', texto); };
const esperarBusca = page => page.waitForFunction(() => state.searchStatus === 'done' || state.searchStatus === 'error', null, { timeout: 15000 }).catch(() => {});

(async () => {
  // ---- Sem a chave: as sugestões do próprio Guia, na hora ----
  let { browser, page } = await abrir({});
  await page.waitForFunction(() => state.allCourts && state.allCourts.length > 1, null, { timeout: 10000 });
  await digitar(page, 'Moe');
  let l = await lista(page);
  ok(l.length === 1 && /^Moema São Paulo · 1 academia no Guia$/.test(l[0]), 'digitando "Moe": Moema, São Paulo, com as academias do Guia — ' + JSON.stringify(l));
  ok(await page.evaluate(() => document.getElementById('cep-input').getAttribute('aria-expanded') === 'true' && document.getElementById('cep-input').getAttribute('role') === 'combobox'), 'o campo avisa o leitor de tela que a lista abriu');
  await digitar(page, 'paulo');
  l = await lista(page);
  ok(l[0] && /^São Paulo 2 academias no Guia$/.test(l[0]), 'uma palavra do meio também acha ("paulo": São Paulo) — ' + JSON.stringify(l));
  await digitar(page, 'Rua A, 1');
  ok(!(await aberta(page)), 'endereço com número (ou CEP): sem sugestão, a busca de sempre');
  await digitar(page, 'xyz');
  ok(!(await aberta(page)), 'nada parecido: a lista não aparece');

  // Regra 376: o nome da academia também sugere; tocar abre a ficha.
  await digitar(page, 'Só Au');
  l = await lista(page);
  ok(l.some(x => /^Só Aula Tennis Pinheiros, São Paulo$/.test(x)), 'digitando o nome: a academia aparece nas sugestões, com o bairro e a cidade — ' + JSON.stringify(l));
  const iAcad = l.findIndex(x => /^Só Aula Tennis/.test(x));
  await page.click(`#sc-sugestoes [data-sug="${iAcad}"]`);
  await page.waitForTimeout(300);
  ok(await page.evaluate(() => state.page === 'court' && state.selected && state.selected.id === 'a1'), 'tocar na academia abre a ficha dela');
  await page.evaluate(() => goHome());
  await page.waitForTimeout(300);
  await digitar(page, 'quadra locacao');
  await page.press('#cep-input', 'Enter');
  await page.waitForTimeout(300);
  ok(await page.evaluate(() => state.page === 'court' && state.selected && state.selected.id === 'a2'), 'o nome inteiro (sem acento) e buscar: abre a ficha direto');
  await page.evaluate(() => goHome());
  await page.waitForTimeout(300);

  // Tocar no bairro: busca "Moema, São Paulo", sem dúvida de qual Moema.
  await digitar(page, 'Moe');
  await page.click('#sc-sugestoes [data-sug="0"]');
  await esperarBusca(page);
  let r = await page.evaluate(() => ({ cep: state.cep, page: state.page, status: state.searchStatus, aberta: !document.getElementById('sc-sugestoes') || document.getElementById('sc-sugestoes').hidden }));
  ok(r.cep === 'Moema, São Paulo' && r.page === 'search' && r.status === 'done' && r.aberta, 'tocar em Moema busca "Moema, São Paulo" e fecha a lista — ' + JSON.stringify(r));

  // A cidade com academia: a página da cidade.
  await digitar(page, 'São P');
  await page.click('#sc-sugestoes [data-sug="0"]');
  await page.waitForFunction(() => state.cidadeDaPagina === 'São Paulo', null, { timeout: 8000 }).catch(() => {});
  ok(await page.evaluate(() => state.cidadeDaPagina === 'São Paulo'), 'tocar em São Paulo abre as academias da cidade');

  // Teclado: seta para baixo e Enter escolhem; Esc fecha.
  await digitar(page, 'Pin');
  await page.keyboard.press('ArrowDown');
  ok(await page.evaluate(() => document.querySelector('#sc-sugestoes .marcada')?.innerText.includes('Pinheiros') && document.getElementById('cep-input').getAttribute('aria-activedescendant') === 'sc-sug-0'), 'a seta para baixo marca a primeira sugestão');
  await page.keyboard.press('Enter');
  await esperarBusca(page);
  ok(await page.evaluate(() => state.cep === 'Pinheiros, São Paulo'), 'Enter escolhe a sugestão marcada');
  await digitar(page, 'Pin');
  await page.keyboard.press('Escape');
  ok(!(await aberta(page)), 'Esc fecha a lista');
  await browser.close();

  // ---- Com a chave: também os lugares da TomTom, puxados para onde a pessoa está ----
  const pedidos = [];
  ({ browser, page } = await abrir({ chaveDoMapa: CHAVE, tomtom: tomtom(pedidos) }));
  await page.evaluate(() => sessionStorage.setItem('guiatennis_onde_v1', JSON.stringify({ cidade: 'Osasco', uf: 'SP', lat: -23.5329, lng: -46.7916 })));
  await page.waitForFunction(() => state.allCourts && state.allCourts.length > 1, null, { timeout: 10000 });
  await digitar(page, 'Moema');
  await page.waitForFunction(() => document.querySelectorAll('#sc-sugestoes [data-sug]').length >= 2, null, { timeout: 5000 }).catch(() => {});
  l = await lista(page);
  ok(l.length === 2 && /^Moema São Paulo · 1 academia no Guia$/.test(l[0]) && /^Moema Minas Gerais$/.test(l[1]), 'digitando "Moema": a do Guia (São Paulo) e a de Minas, cada uma com o lugar — ' + JSON.stringify(l));
  const p = pedidos[pedidos.length - 1];
  ok(p && p.p.get('typeahead') === 'true' && p.p.get('idxSet') === 'Geo' && p.p.get('countrySet') === 'BR' && p.p.get('lat') === '-23.5329' && p.p.get('lon') === '-46.7916', 'a TomTom procura só bairros e cidades do Brasil, a partir de onde a pessoa está — ' + (p && p.p.toString().replace(/key=[^&]*/, 'key=…')));
  ok(!l.some(x => /Moemaland/.test(x)), 'estado inteiro não vira sugestão');
  ok(pedidos.length === 1, 'um pedido à TomTom para a palavra digitada (espera a pessoa parar de digitar) — ' + pedidos.length);

  // Tocar em Moema (MG): busca "Moema - MG" e fica em Minas; o texto da TomTom não vai para o aparelho.
  await page.click('#sc-sugestoes [data-sug="1"]');
  await page.waitForFunction(() => state.searchStatus === 'done' && state.origin && state.origin.lat > -20.5 && state.origin.lat < -19, null, { timeout: 15000 }).catch(() => {});
  r = await page.evaluate(() => ({ cep: state.cep, lat: state.origin && state.origin.lat, ultima: JSON.parse(localStorage.getItem('guiatennis_ultima_busca_v1') || 'null') }));
  ok(r.cep === 'Moema - MG' && r.lat > -20 && r.lat < -19.5, 'tocar em Moema (Minas Gerais) busca "Moema - MG" — ' + JSON.stringify([r.cep, r.lat]));
  ok(r.ultima && r.ultima.termo === 'Pinheiros, São Paulo', 'na última busca vai o bairro e a cidade do OpenStreetMap, não o texto da TomTom — ' + (r.ultima && r.ultima.termo));
  const salvar = await page.evaluate(() => { const b = buscaAtualParaSalvar(); return b && [b.termo, b.link]; });
  ok(salvar && salvar[0] === 'Pinheiros, São Paulo' && !/Moema/.test(salvar[1]), 'salvando a busca, também vai o bairro e a cidade do OpenStreetMap — ' + JSON.stringify(salvar));

  // Um bairro sem academia no Guia também aparece, com a cidade.
  await digitar(page, 'Vila Ol');
  await page.waitForFunction(() => document.querySelectorAll('#sc-sugestoes [data-sug]').length >= 1, null, { timeout: 5000 }).catch(() => {});
  l = await lista(page);
  ok(l.length === 1 && /^Vila Olímpia São Paulo - SP$/.test(l[0]), 'bairro sem academia: a sugestão da TomTom, com a cidade e o estado — ' + JSON.stringify(l));
  await page.click('#sc-sugestoes [data-sug="0"]');
  await esperarBusca(page);
  ok(await page.evaluate(() => state.cep === 'Vila Olímpia, São Paulo - SP'), 'tocar busca "Vila Olímpia, São Paulo - SP"');

  // Digitou outra coisa antes de a TomTom responder: a resposta velha não aparece.
  const lentos = [];
  await page.route('**/search/2/search/**', async route => { lentos.push(1); await new Promise(res => setTimeout(res, 900)); return tomtom([])(route); });
  await digitar(page, 'Moema');
  await page.waitForTimeout(400);
  await digitar(page, 'Pin');
  await page.waitForTimeout(1500);
  l = await lista(page);
  ok(l.length === 1 && /^Pinheiros/.test(l[0]), 'a resposta atrasada de "Moema" não toma o lugar das sugestões de "Pin" — ' + JSON.stringify(l));
  await browser.close();
  console.log('\nsugestoes-da-busca.js: fim');
})();
