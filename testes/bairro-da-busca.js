// Regra 378 (22/12/2026): "no painel… da onde está vindo a pesquisa sobre o bairro; antes o site fazia isso".
// A busca sem o bairro (o serviço do CEP devolve só a cidade) pega o bairro pelo ponto antes de gravar; a página da
// cidade, sem ponto, grava só a cidade.
const { abrir, ok } = require('./harness');

(async () => {
  const { browser, page } = await abrir({});
  await page.waitForFunction(() => state.allCourts && state.allCourts.length > 1, null, { timeout: 10000 });
  const r = await page.evaluate(async () => {
    window.reverseGeocode = async () => ({ bairro: 'Moema', cidade: 'São Paulo', cep: '04077000' });
    const gravados = [];
    const original = window.trackClick;
    window.trackClick = (id, tipo, detalhe) => { if (tipo === 'busca') gravados.push(detalhe); };
    await registrarBusca({ bairro: 'São Paulo', cidade: 'São Paulo', lat: -23.6, lng: -46.66 }, '04077000');
    await registrarBusca({ bairro: 'sua região', cidade: 'São Paulo', lat: -23.6, lng: -46.66 });
    await registrarBusca({ bairro: 'Pinheiros', cidade: 'São Paulo', lat: -23.56, lng: -46.68 });
    await registrarBusca({ bairro: '', cidade: 'São Paulo' });
    window.trackClick = original;
    return gravados;
  });
  ok(r[0] === 'Moema, São Paulo', 'CEP sem o bairro: o bairro vem pelo ponto — ' + r[0]);
  ok(r[1] === 'Moema, São Paulo', '"sua região": o bairro vem pelo ponto — ' + r[1]);
  ok(r[2] === 'Pinheiros, São Paulo', 'com o bairro: grava como veio — ' + r[2]);
  ok(r[3] === 'São Paulo', 'página da cidade (sem ponto): só a cidade — ' + r[3]);
  // Regra 379: a página da cidade pergunta o bairro; o toque abre a página do bairro, que conta como busca do bairro.
  await page.evaluate(() => abrirRegiao({ cidade: 'São Paulo' }));
  await page.waitForFunction(() => state.cidadeDaPagina && state.searchStatus === 'done', null, { timeout: 8000 }).catch(() => {});
  const bloco = await page.evaluate(() => { const b = document.querySelector('.bairros-da-cidade'); return b ? b.innerText.replace(/\s+/g, ' ') : ''; });
  ok(/Em qual bairro você quer jogar\?/.test(bloco) && /Pinheiros/.test(bloco) && /Moema/.test(bloco), 'regra 379: a página da cidade pergunta o bairro — ' + bloco);
  await page.click('.bairros-da-cidade [data-bairro="Moema"]');
  await page.waitForFunction(() => state.bairroDaPagina && state.searchStatus === 'done', null, { timeout: 8000 }).catch(() => {});
  ok(await page.evaluate(() => !!state.bairroDaPagina && state.bairroDaPagina.bairro === 'Moema'), 'tocar no bairro abre a página do bairro');
  await browser.close();
  console.log('\nbairro-da-busca.js: fim');
})();
