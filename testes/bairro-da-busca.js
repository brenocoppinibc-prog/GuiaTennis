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
    window.trackClick = (id, tipo, detalhe, extras) => { if (tipo === 'busca') gravados.push(detalhe + '|' + ((extras && extras.cep) || '')); };
    await registrarBusca({ bairro: 'São Paulo', cidade: 'São Paulo', lat: -23.6, lng: -46.66 }, '04077000');
    await registrarBusca({ bairro: 'sua região', cidade: 'São Paulo', lat: -23.6, lng: -46.66 });
    await registrarBusca({ bairro: 'Pinheiros', cidade: 'São Paulo', lat: -23.56, lng: -46.68 });
    await registrarBusca({ bairro: '', cidade: 'São Paulo' });
    window.trackClick = original;
    return gravados;
  });
  ok(r[0] === 'Moema, São Paulo|04077', 'CEP sem o bairro: o bairro vem pelo ponto, com o CEP — ' + r[0]);
  ok(r[1] === 'Moema, São Paulo|04077', '"sua região" e sem CEP: o bairro e o CEP vêm pelo ponto — ' + r[1]);
  ok(r[2].startsWith('Pinheiros, São Paulo|'), 'com o bairro: grava como veio — ' + r[2]);
  ok(r[3] === 'São Paulo|', 'página da cidade (sem ponto): só a cidade — ' + r[3]);
  await browser.close();
  console.log('\nbairro-da-busca.js: fim');
})();
