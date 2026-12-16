// Regra 362 (16/12/2026): "quando eu coloco o CEP, ele fica calculando o
// endereço pelo CEP, mas para o mesmo CEP pode ter diferentes ruas com
// diferentes números, o que mudaria o endereço. E ele não consegue achar por
// esse endereço." O ponto vem da rua e do número escritos; o CEP só escolhe o
// trecho da rua e não apaga o que a pessoa escreveu.
const { abrir, ok } = require('./harness');

(async () => {
  const { browser, page } = await abrir({});

  // ---- abreviação, número com letra e o trecho do CEP ----
  const r = await page.evaluate(async () => {
    const antes = window.fetch, pedidos = [];
    // A avenida longa em três trechos, cada um com o seu CEP, sem o número 770.
    const trechos = [
      { lat: '-23.7054', lon: '-46.7023', address: { road: 'Avenida do Jangadeiro', postcode: '04788-190', suburb: 'Cidade Dutra' } },
      { lat: '-23.7056', lon: '-46.7014', address: { road: 'Avenida do Jangadeiro', postcode: '04806-000', suburb: 'Cidade Dutra' } },
      { lat: '-23.7075', lon: '-46.6971', address: { road: 'Avenida do Jangadeiro', postcode: '04811-040', suburb: 'Cidade Dutra' } },
      { lat: '-23.7500', lon: '-46.4200', address: { road: 'Rua Jangadeiro', postcode: '09414-460', house_number: '770' } },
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

  await browser.close();
  console.log('\nponto-pela-rua.js: fim');
})();
