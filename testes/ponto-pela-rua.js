// Regra 362 (16/12/2026): "quando eu coloco o CEP, ele fica calculando o
// endereço pelo CEP, mas para o mesmo CEP pode ter diferentes ruas com
// diferentes números, o que mudaria o endereço. E ele não consegue achar por
// esse endereço." O ponto vem da rua e do número escritos; o CEP só escolhe o
// trecho da rua e não apaga o que a pessoa escreveu.
// Regra 363 (16/12/2026): "não está funcionando ainda a busca pelo endereço e
// ele não encontra a rua certa com o cep e número o site fica travado".
const { abrir, ok } = require('./harness');

(async () => {
  const { browser, page } = await abrir({});

  // ---- abreviação, número com letra e o trecho do CEP ----
  const r = await page.evaluate(async () => {
    const antes = window.fetch, pedidos = [];
    // A avenida longa em três trechos, cada um com o seu CEP, sem o número 770.
    const trechos = [
      { lat: '-23.7054', lon: '-46.7023', address: { road: 'Avenida do Jangadeiro', postcode: '04788-190', suburb: 'Cidade Dutra', city: 'São Paulo' } },
      { lat: '-23.7056', lon: '-46.7014', address: { road: 'Avenida do Jangadeiro', postcode: '04806-000', suburb: 'Cidade Dutra', city: 'São Paulo' } },
      { lat: '-23.7075', lon: '-46.6971', address: { road: 'Avenida do Jangadeiro', postcode: '04811-040', suburb: 'Cidade Dutra', city: 'São Paulo' } },
      { lat: '-23.7500', lon: '-46.4200', address: { road: 'Rua Jangadeiro', postcode: '09414-460', house_number: '770', town: 'Ribeirão Pires' } },
    ];
    let comPorta = false;
    window.fetch = async (u) => {
      u = String(u); pedidos.push(u);
      if (u.includes('awesomeapi')) return { ok: true, json: async () => ({ lat: '-23.6000', lng: '-46.6000' }) };
      if (u.includes('nominatim')) return { ok: true, json: async () => comPorta
        ? [trechos[0], { lat: '-23.7074', lon: '-46.6954', address: { road: 'Avenida do Jangadeiro', house_number: '770A', postcode: '04815-010' } }]
        : trechos };
      return { ok: false, json: async () => ({}) };
    };
    try {
      const f = { address: 'Av do Jangadeiro', numero: '770A', bairro: 'Jardim Satélite', cidade: 'São Paulo', cep: '04815-160' };
      const semPorta = await geocodeFormAddress(f);
      const pedidosSemPorta = pedidos.slice();
      pedidos.length = 0;
      comPorta = true;
      const daPorta = await geocodeFormAddress({ ...f, numero: '770' });
      return {
        extenso: [ruaPorExtenso('Av do Jangadeiro'), ruaPorExtenso('R. Augusta'), ruaPorExtenso('Pça da Sé'), ruaPorExtenso('Rua Augusta'), ruaPorExtenso('Alameda Santos')],
        numeros: [numeroDaPorta('770A'), numeroDaPorta('nº 770'), numeroDaPorta('770-B'), numeroDaPorta('s/n')],
        semPorta, daPorta,
        estruturada: pedidosSemPorta.find(p => p.includes('street=')) || '',
        cep: pedidosSemPorta.some(p => p.includes('awesomeapi')),
      };
    } finally { window.fetch = antes; }
  });
  ok(JSON.stringify(r.extenso) === JSON.stringify(['Avenida do Jangadeiro', 'Rua Augusta', 'Praça da Sé', 'Rua Augusta', 'Alameda Santos']), 'a abreviação do tipo da rua por extenso, como o mapa conhece — ' + r.extenso.join(' | '));
  ok(JSON.stringify(r.numeros) === JSON.stringify(['770', '770', '770', '']), 'o número da porta sem a letra; "s/n" sem número — ' + r.numeros.join(' | '));
  ok(/street=770\+Avenida\+do\+Jangadeiro/.test(r.estruturada) && /city=S%C3%A3o\+Paulo/.test(r.estruturada), 'busca a rua com o número e a cidade à parte — ' + r.estruturada.slice(0, 140));
  ok(r.semPorta.lat === -23.7075 && !r.semPorta.exato && !r.semPorta.grosso, 'sem o número no mapa: o trecho da avenida do CEP digitado, não o primeiro nem o da outra cidade — ' + JSON.stringify(r.semPorta));
  ok(!r.cep, 'achando a rua, o centro do CEP não é usado (ele pode ser de outra rua)');
  ok(r.daPorta.lat === -23.7074 && r.daPorta.exato, 'com o número no mapa ("770A" no mapa, "770" digitado), o ponto da porta — ' + JSON.stringify(r.daPorta));

  // ---- sem a rua no mapa: aí sim o CEP ----
  const soCep = await page.evaluate(async () => {
    const antes = window.fetch;
    window.fetch = async (u) => {
      u = String(u);
      if (u.includes('awesomeapi')) return { ok: true, json: async () => ({ lat: '-23.6000', lng: '-46.6000' }) };
      if (u.includes('nominatim')) return { ok: true, json: async () => (/street=|Rua\+Nova|Rua%20Nova/.test(u) ? [] : [{ lat: '-23.5', lon: '-46.5', address: {} }]) };
      return { ok: false, json: async () => ({}) };
    };
    try { return await geocodeFormAddress({ address: 'Rua Nova', numero: '10', bairro: 'Centro', cidade: 'São Paulo', cep: '01001-000' }); }
    finally { window.fetch = antes; }
  });
  ok(soCep.lat === -23.6 && !soCep.grosso, 'sem a rua no mapa, o ponto do CEP — ' + JSON.stringify(soCep));

  // ---- o CEP não apaga a rua que a pessoa escreveu ----
  const campos = await page.evaluate(async () => {
    const antes = window.fetch;
    const ceps = { '04815160': { logradouro: 'Rua Doutor Outro Nome', bairro: 'Jardim Satélite', localidade: 'São Paulo' },
                   '01310100': { logradouro: 'Avenida Paulista', bairro: 'Bela Vista', localidade: 'São Paulo' } };
    window.fetch = async (u) => { const c = String(u).match(/ws\/(\d{8})/); return { ok: true, json: async () => (c && ceps[c[1]]) || { erro: true } }; };
    try {
      window.__form = { address: '', bairro: '', cidade: '' };
      await autoFillFromCep('01310-100');
      const vazio = { ...window.__form };
      await autoFillFromCep('04815-160');
      const trocouOCep = { ...window.__form };
      window.__form.address = 'Av do Jangadeiro';
      await autoFillFromCep('04815-160');
      const escrita = { ...window.__form };
      return { vazio, trocouOCep, escrita };
    } finally { window.fetch = antes; }
  });
  ok(campos.vazio.address === 'Avenida Paulista' && campos.vazio.bairro === 'Bela Vista', 'campos vazios: o CEP completa a rua, o bairro e a cidade');
  ok(campos.trocouOCep.address === 'Rua Doutor Outro Nome' && campos.trocouOCep.bairro === 'Jardim Satélite', 'outro CEP troca o que veio do CEP de antes');
  ok(campos.escrita.address === 'Av do Jangadeiro', 'a rua que a pessoa escreveu fica, mesmo com o CEP de outra rua — ' + campos.escrita.address);

  // ---- regra 363: a rua escrita de outro jeito, sem travar e sem beco sem saída ----
  const r363 = await page.evaluate(async () => {
    const antes = window.fetch;
    const nomes = [
      mesmaRua('Av Jangadeiro', 'Avenida do Jangadeiro'), mesmaRua('R. Dr. Arnaldo', 'Rua Doutor Arnaldo'),
      mesmaRua('Pça N. Sra. Aparecida', 'Praça Nossa Senhora Aparecida'), mesmaRua('Rua Augusta', 'Avenida Paulista'),
      mesmaRua('Rua Jangadeiro', 'Avenida do Jangadeiro', true), mesmaRua('Rua Faria Lima', 'Avenida Brigadeiro Faria Lima'),
    ];
    // O nome oficial pelo CEP: "Av Jangadeiro" vira "Avenida do Jangadeiro" na busca.
    const pedidos = [];
    window.fetch = async (u, o) => {
      u = String(u); pedidos.push({ u, prazo: !!(o && o.signal), t: Date.now() });
      if (u.includes('viacep')) return { ok: true, json: async () => ({ logradouro: 'Avenida do Jangadeiro', bairro: 'Jardim Satélite', localidade: 'São Paulo' }) };
      if (u.includes('nominatim')) return { ok: true, json: async () => [{ lat: '-23.7074', lon: '-46.6954', address: { road: 'Avenida do Jangadeiro', house_number: '770', city: 'São Paulo' } }] };
      return { ok: false, json: async () => ({}) };
    };
    const oficial = await geocodeFormAddress({ address: 'Av Jangadeiro', numero: '770', bairro: '', cidade: 'São Paulo', cep: '04815-160' });
    const buscaOficial = (pedidos.find(p => p.u.includes('street=')) || {}).u || '';
    // Nada no mapa: no máximo quatro pedidos ao Nominatim, um por segundo, todos com prazo.
    pedidos.length = 0;
    window.fetch = async (u, o) => {
      u = String(u); pedidos.push({ u, prazo: !!(o && o.signal), t: Date.now() });
      if (u.includes('viacep')) return { ok: true, json: async () => ({ logradouro: 'Rua Sem Mapa', localidade: 'São Paulo' }) };
      if (u.includes('nominatim')) return { ok: true, json: async () => (/Pinheiros/.test(decodeURIComponent(u)) ? [{ lat: '-23.56', lon: '-46.69', address: { suburb: 'Pinheiros', city: 'São Paulo' } }] : []) };
      return { ok: false, json: async () => ({}) };
    };
    await new Promise(r => setTimeout(r, 1200));
    const t0 = Date.now();
    const perto = await geocodeFormAddress({ address: 'Rua Sem Mapa', numero: '10', bairro: 'Pinheiros', cidade: 'São Paulo', cep: '' });
    const doNominatim = pedidos.filter(p => p.u.includes('nominatim'));
    const intervalos = doNominatim.slice(1).map((p, i) => p.t - doNominatim[i].t);
    // O alfinete perto (bairro) abre o mapa para a pessoa tocar na entrada, sem erro.
    window.__form = { address: 'Rua Sem Mapa', numero: '10', bairro: 'Pinheiros', cidade: 'São Paulo', cep: '' };
    await buscarPontoDaFicha();
    const f = window.__form;
    const html = regPontoHtml(f);
    // Um pedido que não responde é cortado no prazo.
    window.fetch = (u, o) => new Promise((ok, nao) => { if (o && o.signal) o.signal.addEventListener('abort', () => nao(new Error('cortado'))); });
    const t1 = Date.now(); let cortado = false;
    try { await pedirComPrazo('https://nominatim.openstreetmap.org/search?q=x', {}, 300); } catch (e) { cortado = true; }
    const tempoCorte = Date.now() - t1;
    window.fetch = antes;
    return { nomes, oficial, buscaOficial, perto, n: doNominatim.length, intervalos, todosComPrazo: pedidos.every(p => p.prazo), tempo: Date.now() - t0,
      pontoPerto: f.__pontoPerto, erro: state.regPontoErro, msg: /não achou essa rua\. Toque na entrada/.test(html), cortado, tempoCorte };
  });
  ok(JSON.stringify(r363.nomes) === JSON.stringify([true, true, true, false, false, true]), 'a mesma rua escrita de outro jeito ("Av Jangadeiro", "R. Dr.", "N. Sra."); rua de outro nome ou de outro tipo no mapa não — ' + r363.nomes.join(' | '));
  ok(/street=770\+Avenida\+do\+Jangadeiro/.test(r363.buscaOficial) && r363.oficial.exato, 'com o CEP, a busca usa o nome oficial da rua ("Av Jangadeiro" → "Avenida do Jangadeiro") — ' + r363.buscaOficial.slice(60, 140));
  ok(r363.n <= 4 && r363.intervalos.every(x => x >= 1000), 'sem a rua no mapa: no máximo 4 pedidos ao Nominatim, um por segundo — ' + r363.n + ' pedidos, intervalos ' + r363.intervalos.join('/') + ' ms');
  ok(r363.todosComPrazo, 'todo pedido de fora tem prazo (não fica em "Procurando…" para sempre)');
  ok(r363.perto.grosso && r363.perto.nivel === 'bairro', 'sem a rua, o bairro abre o mapa — ' + JSON.stringify(r363.perto));
  ok(r363.pontoPerto === true && !r363.erro && r363.msg, 'o mapa abre no bairro com "Toque na entrada da academia", sem erro — ' + JSON.stringify({ perto: r363.pontoPerto, erro: r363.erro }));
  ok(r363.cortado && r363.tempoCorte < 1500, 'o pedido que não responde é cortado no prazo — ' + r363.tempoCorte + ' ms');

  await browser.close();
  console.log('\nponto-pela-rua.js: fim');
})();
