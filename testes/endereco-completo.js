// Regra 366 (16/12/2026): "se colocar o endereço completo na hora do CEP, já
// preencher inteiro". O campo do CEP aceita o endereço inteiro (escrito ou
// colado do Google Maps) e reparte em rua, número, complemento, bairro, cidade
// e CEP; o ViaCEP completa o que faltar e acha o CEP pela rua e pelo número.
const { abrir, ok, irParte } = require('./harness');

const VIACEP = {
  '04815160': { cep: '04815-160', logradouro: 'Avenida do Jangadeiro', bairro: 'Jardim Satélite', localidade: 'São Paulo', uf: 'SP' },
};
const RUA_NO_VIACEP = [
  { cep: '04815-020', logradouro: 'Avenida do Jangadeiro', complemento: 'até 600', bairro: 'Jardim Satélite', localidade: 'São Paulo', uf: 'SP' },
  { cep: '04815-160', logradouro: 'Avenida do Jangadeiro', complemento: 'de 601 a 1199 - lado par', bairro: 'Jardim Satélite', localidade: 'São Paulo', uf: 'SP' },
  { cep: '04815-161', logradouro: 'Avenida do Jangadeiro', complemento: 'de 601 a 1199 - lado ímpar', bairro: 'Jardim Satélite', localidade: 'São Paulo', uf: 'SP' },
];

(async () => {
  const pedidos = [];
  const { browser, page } = await abrir({});
  await page.route('**/viacep.com.br/**', r => {
    const u = decodeURIComponent(r.request().url());
    pedidos.push(u);
    const m = u.match(/\/ws\/(\d{8})\/json/);
    if (m) return r.fulfill({ contentType: 'application/json', body: JSON.stringify(VIACEP[m[1]] || { erro: true }) });
    if (/\/ws\/SP\/São Paulo\/do Jangadeiro\/json/.test(u)) return r.fulfill({ contentType: 'application/json', body: JSON.stringify(RUA_NO_VIACEP) });
    return r.fulfill({ contentType: 'application/json', body: '[]' });
  });

  // ---- a leitura do texto, no aparelho ----
  const ler = (t) => page.evaluate(t => { const r = lerEnderecoCompleto(t); return [r.nome, r.rua, r.numero, r.complemento, r.bairro, r.cidade, r.uf, r.cep].join(' | '); }, t);
  const casos = [
    ['Av. do Jangadeiro, 770 - Jardim Satélite, São Paulo - SP, 04815-160', ' | Avenida do Jangadeiro | 770 |  | Jardim Satélite | São Paulo | SP | 04815160', 'o formato do Google Maps'],
    ['Arena Sul Tênis - Av. do Jangadeiro, 770 - Jardim Satélite, São Paulo - SP, 04815-160, Brasil', 'Arena Sul Tênis | Avenida do Jangadeiro | 770 |  | Jardim Satélite | São Paulo | SP | 04815160', 'colado do Google Maps, com o nome do lugar na frente'],
    ['Rua Augusta 1500 São Paulo', ' | Rua Augusta | 1500 |  |  | São Paulo |  | ', 'sem vírgulas: o número no meio'],
    ['Rua 25 de Março, 100, Centro, São Paulo/SP', ' | Rua 25 de Março | 100 |  | Centro | São Paulo | SP | ', 'o número do nome da rua ("25 de Março") não vira o número da porta'],
    ['R. Dr. Arnaldo, nº 455, sala 3, Pinheiros, São Paulo', ' | Rua Dr. Arnaldo | 455 | sala 3 | Pinheiros | São Paulo |  | ', 'abreviações, "nº" e o complemento'],
    ['Endereço: Rua A, s/n, Moema, São Paulo SP, CEP 04500-000', ' | Rua A | s/n |  | Moema | São Paulo | SP | 04500000', '"s/n", "Endereço:" e "CEP" escritos'],
  ];
  for (const [texto, esperado, nome] of casos) {
    const r = await ler(texto);
    ok(r === esperado, nome + ' — ' + r);
  }

  // ---- no formulário: colou o endereço inteiro no campo do CEP ----
  const abrirCadastro = async () => {
    await page.evaluate(() => { window.__form = null; state.showRegister = true; state.registerStatus = 'idle'; state.cepStatus = 'idle'; render(); });
    await page.waitForTimeout(200);
    await irParte(page, 'dados');
  };
  const campos = () => page.evaluate(() => { const f = window.__form; return [f.name, f.address, f.numero, f.complemento || '', f.bairro, f.cidade, f.cep].join(' | '); });
  const escrever = async (t) => {
    await page.fill('#f-cep', t);
    await page.focus('#f-name');
    await page.waitForFunction(() => state.cepStatus !== 'loading', null, { timeout: 8000 }).catch(() => {});
    await page.waitForTimeout(150);
  };
  await abrirCadastro();
  ok(await page.getAttribute('#f-cep', 'placeholder') === 'CEP ou o endereço completo' && !(await page.getAttribute('#f-cep', 'inputmode')), 'o campo diz que aceita o endereço completo, com o teclado de letras');
  await escrever('Arena Sul Tênis - Av. do Jangadeiro, 770 - Jardim Satélite, São Paulo - SP, 04815-160, Brasil');
  let c = await campos();
  ok(c === 'Arena Sul Tênis | Avenida do Jangadeiro | 770 |  | Jardim Satélite | São Paulo | 04815-160', 'colou o endereço do Google Maps: preenche o nome, a rua, o número, o bairro, a cidade e o CEP — ' + c);
  ok((await page.inputValue('#f-address')) === 'Avenida do Jangadeiro' && (await page.inputValue('#f-cep')) === '04815-160', 'os campos da tela mostram o que foi preenchido');
  ok((await page.textContent('#reg-endereco-preenchido') || '').includes('Endereço preenchido. Confira'), 'avisa que preencheu e pede para conferir');

  // Sem CEP escrito: o ViaCEP acha o CEP pela rua e pelo número (770, lado par, de 601 a 1199).
  await abrirCadastro();
  await page.evaluate(() => { window.__form.name = 'Já tem nome'; });
  await escrever('Av do Jangadeiro, 770, São Paulo');
  c = await campos();
  ok(c === 'Já tem nome | Avenida do Jangadeiro | 770 |  | Jardim Satélite | São Paulo | 04815-160', 'sem CEP: acha o CEP pela rua e pelo número, e o bairro pelo CEP — ' + c);
  ok(pedidos.some(u => u.includes('/ws/SP/São Paulo/do Jangadeiro/json')), 'o CEP da rua vem do ViaCEP (base dos Correios), nunca da TomTom');

  // Um lugar só depois do número: o CEP diz que é o bairro.
  await abrirCadastro();
  await escrever('Av. do Jangadeiro, 770, Jardim Satélite, 04815-160');
  c = await campos();
  ok(c.endsWith('Avenida do Jangadeiro | 770 |  | Jardim Satélite | São Paulo | 04815-160'), 'só o bairro escrito: a cidade vem do CEP — ' + c);

  // Só o CEP: como antes (o CEP completa a rua, o bairro e a cidade).
  await abrirCadastro();
  await escrever('04815-160');
  c = await campos();
  ok(c.includes('Avenida do Jangadeiro |  |  | Jardim Satélite | São Paulo | 04815-160'), 'só o CEP: completa como antes — ' + c);

  await browser.close();
  console.log('\nendereco-completo.js: fim');
})();
