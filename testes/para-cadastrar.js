// Regra 347 (01/12/2026): "preciso que funcione uma lista de academias de SP que não estão no site e não preencher
// igual". A aba "Para cadastrar" do Admin: a cidade de São Paulo inteira pelo mapa aberto, sem o que já está no Guia,
// "Cadastrar" já preenchido, "Não é academia" e o aviso de academia repetida no cadastro.
const { abrir, ok, salvarFicha } = require('./harness');

const muitas = Array.from({ length: 33 }, (_, k) => ({ type: 'node', id: 100 + k, lat: -23.4 - k * 0.01, lon: -46.5, tags: { name: `Academia Número ${k + 1}`, sport: 'tennis' } }));
const MAPA = { elements: [
  { type: 'node', id: 1, lat: -23.6, lon: -46.6, tags: { name: 'Play Tênis Vila Mariana', sport: 'tennis', 'addr:street': 'Rua Um', 'addr:housenumber': '5', 'addr:suburb': 'Vila Mariana', phone: '(11) 98888-7777' } },
  // A mesma, em outra quadra a 200 m: uma vez só.
  { type: 'way', id: 2, center: { lat: -23.6015, lon: -46.6005 }, tags: { name: 'Play Tênis Vila Mariana', sport: 'tennis' } },
  // Já está no Guia com o mesmo nome (regra 348: só o nome igual conta): fica de fora.
  { type: 'node', id: 3, lat: -23.5651, lon: -46.6901, tags: { name: 'SÓ AULA TENNIS', sport: 'tennis' } },
  { type: 'node', id: 4, lat: -23.62, lon: -46.66, tags: { name: 'Quadra de Tênis do Parque Ibirapuera', sport: 'tennis' } },
  { type: 'node', id: 5, lat: -23.63, lon: -46.62, tags: { name: 'Clube Atlético Tal', sport: 'tennis' } },
  ...muitas,
] };

(async () => {
  const { browser, page } = await abrir({ admin: true, q: 'admin/cadastrar', overpass: MAPA });
  await page.waitForTimeout(500);
  const aba = await page.evaluate(() => ({ titulo: document.querySelector('.mapa-bloco .adm-h2')?.innerText || '', bt: document.getElementById('mapa-cidade')?.innerText || '' }));
  ok(aba.titulo === 'Academias para cadastrar' && aba.bt.includes('Ver a cidade de São Paulo inteira'), 'a aba "Para cadastrar" abre com o botão da cidade inteira — ' + JSON.stringify(aba));
  ok(await page.evaluate(() => (ADMIN_ABAS.find(x => x.aba === 'ferramentas') || {}).sub === 'QR code do site e coordenadas do mapa.' && !document.querySelector('.adm-nav [data-adm-aba="ferramentas"].ativo')), 'a lista saiu das Ferramentas');

  await page.click('#mapa-cidade');
  await page.waitForTimeout(1500);
  let r = await page.evaluate(() => ({ resumo: document.querySelector('.mapa-resumo')?.innerText || '', nomes: [...document.querySelectorAll('.mapa-bloco .pending-name')].map(e => e.innerText.trim()), mais: document.getElementById('mapa-mais')?.innerText || '' }));
  ok(r.resumo === '35 academias para cadastrar na cidade de São Paulo · 1 do mapa já está no Guia.', 'o resumo: quantas faltam na cidade e quantas já estão no Guia — ' + r.resumo);
  ok(r.nomes.length === 30 && r.mais === 'Mostrar mais 5 (de 35)', 'mostra 30 de cada vez, com "Mostrar mais" — ' + r.mais);
  await page.click('#mapa-mais');
  await page.waitForTimeout(200);
  r.nomes = await page.evaluate(() => [...document.querySelectorAll('.mapa-bloco .pending-name')].map(e => e.innerText.trim()));
  ok(r.nomes.length === 35 && await page.evaluate(() => !document.getElementById('mapa-mais')), '"Mostrar mais" traz o resto');
  ok(r.nomes.filter(n => n === 'Play Tênis Vila Mariana').length === 1 && !r.nomes.some(n => /s[óo] aula tennis/i.test(n)) && !r.nomes.some(n => n.startsWith('Clube')), 'cada academia uma vez, sem a que já está no Guia e sem clube');

  // Quadra pública e "Não é academia".
  const parque = await page.evaluate(() => { const it = [...document.querySelectorAll('.mapa-bloco .pending-item')].find(x => x.innerText.includes('Parque Ibirapuera')); return it ? it.innerText : ''; });
  ok(parque.includes('Parece quadra pública') && parque.includes('Cadastrar como quadra pública'), 'a do parque aparece como quadra pública');
  await page.evaluate(() => [...document.querySelectorAll('.mapa-bloco .pending-item')].find(x => x.innerText.includes('Academia Número 33')).querySelector('[data-mapa-fora]').click());
  await page.waitForTimeout(300);
  r = await page.evaluate(() => ({ resumo: document.querySelector('.mapa-resumo')?.innerText || '', tem: document.body.innerText.includes('Academia Número 33'), guardado: localStorage.getItem('guiatennis_mapa_fora_v1') || '' }));
  ok(!r.tem && r.resumo.startsWith('34 academias') && r.guardado.includes('node/132'), '"Não é academia" tira da lista e lembra — ' + r.resumo);

  // "Cadastrar": já com o nome, o endereço, o WhatsApp e o ponto.
  await page.evaluate(() => [...document.querySelectorAll('.mapa-bloco .pending-item')].find(x => x.innerText.includes('Play Tênis Vila Mariana')).querySelector('[data-mapa-cadastrar]').click());
  await page.waitForTimeout(800);
  const f = await page.evaluate(() => { const f = window.__form || {}; return { nome: f.name, rua: f.address, numero: f.numero, bairro: f.bairro, cidade: f.cidade, phone: f.phone, lat: f.__lat, repetida: document.getElementById('reg-repetida')?.innerText || '' }; });
  ok(f.nome === 'Play Tênis Vila Mariana' && f.rua === 'Rua Um' && f.numero === '5' && f.bairro === 'Vila Mariana' && f.cidade === 'São Paulo' && f.phone === '11988887777' && f.lat === -23.6 && !f.repetida,
    'o cadastro abre preenchido com o que o mapa tem, sem aviso de repetida — ' + JSON.stringify(f));
  await page.evaluate(() => { state.showRegister = false; window.__form = null; render(); });

  // Não preencher igual: o nome de uma academia do Guia avisa na hora e pergunta ao salvar.
  await page.evaluate(() => {
    window.__form = { name: '', cep: '', address: '', numero: '', complemento: '', bairro: '', cidade: '', quadras: {}, amenities: [], modalidades: [], priceAula: '', priceLocacao: '', phone: '', instagram: '', site: '', photos: [], politica: {}, acesso: {}, horario: {}, tipo: 'academia', comoUsar: '' };
    state.showRegister = true; state.registerStatus = 'idle'; state.regPasso = 0; render();
  });
  await page.waitForTimeout(250);
  await page.type('#f-name', 'Só Aula Tennis');
  await page.waitForTimeout(150);
  const aviso = await page.evaluate(() => document.getElementById('reg-repetida')?.innerText.replace(/\s+/g, ' ').trim() || '');
  ok(aviso.includes('Já está no GuiaTennis: Só Aula Tennis (Pinheiros).') && aviso.includes('Confira antes de cadastrar, para não repetir.') && aviso.includes('Ver a ficha'), 'digitando o nome de uma academia do Guia, o aviso aparece na hora — ' + aviso);
  await salvarFicha(page);
  await page.waitForTimeout(400);
  const pergunta = await page.evaluate(() => document.querySelector('.gt-escolha')?.innerText.replace(/\s+/g, ' ') || '');
  ok(pergunta.includes('Só Aula Tennis já está no GuiaTennis. Cadastrar mesmo assim?') && pergunta.includes('Ver a ficha') && pergunta.includes('Cadastrar mesmo assim'), 'ao salvar, pergunta antes de cadastrar a repetida — ' + pergunta);
  ok(await page.evaluate(() => window.__db.academias.filter(a => a.name === 'Só Aula Tennis').length === 1), 'e não salva sem a confirmação');
  await page.evaluate(() => { state.showRegister = false; window.__form = null; render(); });

  // Regra 348: só o nome igual (sem contar maiúsculas, acentos e pontuação); nome parecido ou perto não conta.
  const regras = await page.evaluate(() => {
    const a1 = state.allCourts.find(x => x.id === 'a1');
    return { igual: mesmaAcademia('SO AULA tennis!', a1), parecido: mesmaAcademia('Academia Só Aula', a1), outro: mesmaAcademia('Só Aula Tennis Morumbi', a1) };
  });
  ok(regras.igual && !regras.parecido && !regras.outro, 'mesma academia só com o nome igual — ' + JSON.stringify(regras));
  await page.evaluate(() => { window.__form = { name: 'Academia Só Aula', tipo: 'academia' }; });
  ok(await page.evaluate(() => !academiasJaNoGuia(window.__form).length), 'nome parecido não avisa');
  await page.evaluate(() => { window.__form = null; });

  // A cidade inteira que não volta de uma vez: em 4 partes; uma parte sem resposta avisa.
  const partes = await page.evaluate(async () => {
    let chamadas = 0;
    pedirMapa = async (consulta) => {
      chamadas++;
      if (chamadas === 1 || chamadas === 3) throw new Error('mapa');
      return { elements: [{ type: 'node', id: 900 + chamadas, lat: -23.5, lon: -46.5, tags: { name: `Academia Parte ${chamadas}`, sport: 'tennis' } }] };
    };
    state.mapa = {};
    await carregarCidadeNoMapa();
    return { chamadas, status: state.mapa.status, n: state.mapa.itens.length, incompleta: state.mapa.incompleta, nota: document.querySelector('.mapa-bloco')?.innerText.includes('Uma parte da cidade não respondeu') };
  });
  ok(partes.chamadas === 5 && partes.status === 'ok' && partes.n === 3 && partes.incompleta && partes.nota, 'sem resposta da cidade inteira, procura em 4 partes e avisa da parte que faltou — ' + JSON.stringify(partes));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });

// Regra 348: o admin marca o projeto social sem o texto; a academia continua tendo que escrever o dela.
(async () => {
  await new Promise(r => setTimeout(r, 0));
  let { browser, page } = await abrir({ admin: true });
  await page.waitForTimeout(400);
  let r = await page.evaluate(() => {
    const f = { name: 'Academia do Projeto', cep: '', address: '', numero: '', complemento: '', bairro: '', cidade: '', quadras: {}, amenities: [], modalidades: ['aulas_proprias'], priceAula: '', priceLocacao: '', phone: '', instagram: '', site: '', photos: [], politica: {}, acesso: {}, horario: {}, tipo: 'academia', comoUsar: '', projetoSocialOn: true, projetoSocial: '' };
    state.showRegister = true; state.registerStatus = 'idle'; window.__form = f; render(); state.regPasso = REG_PASSOS.findIndex(x => x.id === 'projeto'); render();
    return { falta: regFaltas(f, 'projeto'), banco: toRow(f).projeto_social, rotulo: document.querySelector('label[for="f-projeto-social"]')?.innerText || '', nota: document.querySelector('#register-overlay')?.innerText.includes('Em branco, a ficha mostra') };
  });
  ok(!r.falta.length && r.banco === 'Pergunte à academia como participar.' && !r.rotulo.includes('*') && r.nota,
    'admin: o projeto social sem texto passa, sem o *, e a ficha mostra "Pergunte à academia como participar." — ' + JSON.stringify(r));
  r = await page.evaluate(() => {
    const a1 = state.allCourts.find(x => x.id === 'a1');
    a1.projetoSocial = PROJETO_SOCIAL_PADRAO;
    state.showRegister = false; window.__form = null; state.page = 'court'; state.selected = decorate(a1); render();
    const ficha = document.getElementById('ht-oferece')?.innerText.replace(/\s+/g, ' ') || '';
    abrirEdicaoDaFicha(a1);
    return { ficha, campo: window.__form && window.__form.projetoSocial, marcado: window.__form && window.__form.projetoSocialOn };
  });
  ok(r.ficha.includes('Projeto social Pergunte à academia como participar.') && r.campo === '' && r.marcado, 'na ficha, a frase; ao editar, o campo volta vazio e o projeto marcado — ' + JSON.stringify(r));
  await browser.close();
  ({ browser, page } = await abrir({ academia: 'a1', q: 'parceiros/ficha' }));
  await page.waitForTimeout(400);
  r = await page.evaluate(() => regFaltas({ projetoSocialOn: true, projetoSocial: '' }, 'projeto'));
  ok(r.includes('como funciona o projeto social'), 'a academia continua tendo que escrever como funciona o projeto social');
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
