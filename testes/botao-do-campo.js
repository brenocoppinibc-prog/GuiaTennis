// Regra 370 (16/12/2026): "ao digitar algo na pesquisa o botão de localização
// mudar para a lupa que confirma a busca". Com algo digitado e ainda não
// buscado, o alvo vira a lupa verde que busca; buscou, usou a localização ou
// apagou o texto, volta o alvo.
const { abrir, ok } = require('./harness');

const botao = page => page.evaluate(() => {
  const b = document.getElementById('locate-btn');
  return b ? { modo: b.dataset.modo, rotulo: b.getAttribute('aria-label'), verde: b.classList.contains('sc-locate-buscar'), lupa: !!b.querySelector('svg'), foco: document.activeElement && document.activeElement.id } : null;
});

(async () => {
  const { browser, page } = await abrir({});
  await page.waitForFunction(() => state.allCourts && state.allCourts.length > 0, null, { timeout: 10000 });
  await page.evaluate(() => { navigator.geolocation.getCurrentPosition = (ok) => ok({ coords: { latitude: -23.561, longitude: -46.687 } }); });

  let b = await botao(page);
  ok(b && b.modo === 'local' && b.rotulo === 'Usar minha localização' && !b.verde, 'campo vazio: o botão é o da localização — ' + JSON.stringify(b));

  await page.click('#cep-input');
  await page.keyboard.type('Moe');
  b = await botao(page);
  ok(b.modo === 'buscar' && b.rotulo === 'Buscar' && b.verde && b.lupa, 'digitou: o botão vira a lupa verde que busca — ' + JSON.stringify(b));
  ok(b.foco === 'cep-input', 'a troca não tira o foco do campo (dá para seguir digitando)');
  await page.keyboard.type('ma');
  ok(await page.evaluate(() => document.getElementById('cep-input').value) === 'Moema', 'continua digitando normalmente');

  // A lupa busca o que foi digitado.
  await page.click('#locate-btn');
  await page.waitForFunction(() => state.searchStatus === 'done' || state.searchStatus === 'error', null, { timeout: 15000 }).catch(() => {});
  let r = await page.evaluate(() => ({ termo: state.termoBuscado, page: state.page, status: state.searchStatus }));
  ok(r.termo === 'Moema' && r.page === 'search' && r.status === 'done', 'tocar na lupa busca "Moema" — ' + JSON.stringify(r));
  b = await botao(page);
  ok(b.modo === 'local' && !b.verde, 'depois da busca, volta o botão da localização — ' + JSON.stringify(b));

  // Apagou o texto: volta o alvo.
  await page.click('#cep-input');
  await page.keyboard.type(' x');
  ok((await botao(page)).modo === 'buscar', 'mexeu no texto de novo: lupa');
  await page.fill('#cep-input', '');
  ok((await botao(page)).modo === 'local', 'apagou tudo: volta o alvo');

  // Enter continua buscando, e o alvo volta.
  await page.fill('#cep-input', 'Pinheiros, São Paulo');
  await page.keyboard.press('Enter');
  await page.waitForFunction(() => state.termoBuscado === 'Pinheiros, São Paulo' && state.searchStatus === 'done', null, { timeout: 15000 }).catch(() => {});
  ok((await botao(page)).modo === 'local', 'Enter busca e o alvo volta');

  // Com o alvo, a localização do celular, como antes; o campo com o CEP não vira lupa.
  await page.click('#locate-btn');
  await page.waitForTimeout(900);
  r = await page.evaluate(() => ({ origem: state.origin && state.origin.bairro, campo: document.getElementById('cep-input')?.value }));
  b = await botao(page);
  ok(r.origem === 'Pinheiros' && b.modo === 'local', 'o alvo usa a localização, e o campo preenchido por ela não vira lupa — ' + JSON.stringify([r, b.modo]));
  await browser.close();
  console.log('\nbotao-do-campo.js: fim');
})();
