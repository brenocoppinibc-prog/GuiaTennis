// Regra 344 (01/12/2026): "No meu site como admin, não deixe algumas
// informações serem obrigatórias para ser preenchidas, porque eu posso
// preencher mais básico. E para todos, ao selecionar a aula de adulto ou
// criança, mesmo sem colocar valor, aparecer no catálogo." O admin cadastra só
// com o nome; o formato escolhido sem valor e a locação marcada sem valor
// entram "Sob consulta", sem o aviso "Sem valor" ao continuar.
const { abrir, ok, irParte, salvarFicha } = require('./harness');

const texto = (page, sel) => page.evaluate((sel) => (document.querySelector(sel)?.innerText || '').replace(/\s+/g, ' ').trim(), sel);

(async () => {
  const { browser, page } = await abrir({ admin: true });
  await page.evaluate(() => {
    window.__form = { name: "", cep: "", address: "Rua das Quadras", numero: "", complemento: "", bairro: "", cidade: "São Paulo", quadras: {}, amenities: [], modalidades: [], priceAula: "", priceLocacao: "", phone: "11912345678", instagram: "", site: "", photos: [], politica: {}, acesso: {}, horario: {}, tipo: "academia", comoUsar: "" };
    state.showRegister = true; state.registerStatus = "idle"; state.regPasso = 0;
    render();
  });
  await page.waitForTimeout(300);
  await page.fill('#f-name', 'Academia Só o Básico');
  await page.evaluate(() => { window.__form.name = 'Academia Só o Básico'; });
  await irParte(page, 'modalidades');
  await page.click('[data-reg-mod="aulas_proprias"]');
  await page.click('[data-reg-mod="locacao"]');
  await irParte(page, 'precos');
  await page.click('[data-cat-publico="adulto"]');
  await page.click('[data-cat-formato="adulto:individual"]');
  await page.click('[data-cat-formato="adulto:grupo"]');
  await page.fill('[data-cat-valor="adulto:grupo:avulsa"]', '80');
  await page.click('[data-cat-publico="crianca"]');
  await page.click('[data-cat-formato="f1:grupo"]');
  const notaAula = await texto(page, '#cat-tabela ~ .cat-notas');
  ok(notaAula.includes('sem valor nenhum, a aula aparece como "Sob consulta"') && !notaAula.includes('não aparece no catálogo'), 'a nota das aulas: sem valor nenhum, "Sob consulta" — ' + notaAula.slice(0, 160));
  ok(await page.evaluate(() => window.__form.catalogo.map(i => `${i.publico ? 'crianca:' : ''}${i.tipo}:${i.cobranca || 'sem cobrança'}=${i.preco || 'consulta'}`).join(' ')) === 'individual:sem cobrança=consulta grupo:avulsa=80 crianca:grupo:sem cobrança=consulta',
    'a aula individual e a infantil em grupo sem valor entram "Sob consulta"; a mensal do grupo em branco, com a avulsa preenchida, não entra');

  // Continuar sem valor: passa direto, sem o aviso "Sem valor".
  await page.click('#reg-continuar');
  await page.waitForTimeout(250);
  const depois = await page.evaluate(() => ({ passo: regPassoAtual().passo.id, erro: document.querySelector('#register-overlay .form-error')?.innerText || '', escolha: !!document.querySelector('.gt-escolha, .gt-push') && /Sem valor/.test(document.body.innerText) }));
  ok(depois.passo === 'locacao' && !depois.erro && !depois.escolha, 'Continuar com a aula sem valor vai para a Locação, sem aviso — ' + JSON.stringify(depois));
  await page.click('[data-cat-cobranca="avulsa"]');
  const notaLoc = await texto(page, '#cat-tabela-locacao ~ .cat-notas');
  ok(notaLoc.includes('Sob consulta: com o valor em branco, a locação aparece como "Sob consulta"'), 'a nota da locação: em branco, "Sob consulta" — ' + notaLoc.slice(0, 140));

  // O admin salva só com o nome (sem endereço, quadras nem WhatsApp).
  await irParte(page, 'revisar');
  const previa = await texto(page, '.reg-previa [data-previa="precos"]');
  ok(previa.includes('Aula individual') && previa.includes('Sob consulta') && previa.includes('Aula infantil em grupo'), 'a prévia já mostra as aulas "Sob consulta" — ' + previa.slice(0, 160));
  await salvarFicha(page);
  await page.waitForTimeout(800);
  const nova = await page.evaluate(() => {
    const a = window.__db.academias.find(x => x.name === 'Academia Só o Básico');
    return a ? a.catalogo.map(i => `${i.publico ? 'crianca:' : ''}${i.tipo}:${i.cobranca || 'sem cobrança'}=${i.preco || 'consulta'}`).join(' ') : 'não salvou: ' + (state.registerError || '');
  });
  ok(nova === 'individual:sem cobrança=consulta grupo:avulsa=80 crianca:grupo:sem cobrança=consulta locacao:avulsa=consulta', 'o admin salva só com o nome, e o banco recebe as opções sem valor "Sob consulta" — ' + nova);

  // Na ficha, cada uma aparece "Sob consulta".
  await page.evaluate(() => { const a = window.__db.academias.find(x => x.name === 'Academia Só o Básico'); a.status = 'published'; a.plano = 'completo'; });
  await page.evaluate(async () => { await loadEverything(); const a = window.__db.academias.find(x => x.name === 'Academia Só o Básico'); state.showRegister = false; state.page = 'court'; state.selected = decorate(state.allCourts.find(x => x.id === a.id)); render(); });
  await page.waitForTimeout(300);
  const cartoes = await page.evaluate(() => [...document.querySelectorAll('#ht-quartos .ht-quarto')].map(x => x.innerText.replace(/\s+/g, ' ')));
  const de = n => cartoes.find(x => x.startsWith(n)) || '';
  ok(de('Aula individual').includes('Sob consulta') && de('Aula infantil em grupo').includes('Sob consulta') && cartoes.some(x => x.includes('Aluguel da quadra') && x.includes('Sob consulta')), 'na ficha, a individual, a infantil em grupo e a locação aparecem "Sob consulta" — ' + JSON.stringify(cartoes).slice(0, 400));

  // Reabrir a ficha: o formato sem valor volta com os campos em branco (não "-").
  await page.evaluate(async () => { const a = window.__db.academias.find(x => x.name === 'Academia Só o Básico'); window.__form = null; state.showRegister = false; render(); });
  await page.evaluate(() => { const g = gradeDosItens(window.__db.academias.find(x => x.name === 'Academia Só o Básico').catalogo, ['aulas_proprias', 'locacao']); window.__g = { adulto: g.adulto.formatos.join(), ind: g.valores['adulto:individual:avulsa'] || '', loc: g.valores['locacao:avulsa'] || '' }; });
  const g = await page.evaluate(() => window.__g);
  ok(g.adulto === 'individual,grupo' && g.ind === '' && g.loc === '-', 'ao reabrir, a aula sem valor volta em branco (salvar de novo mantém igual) e a locação, "Sob consulta" — ' + JSON.stringify(g));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });

// Regra 345 (01/12/2026): "como eu só vou preencher se tem aula para adulto ou
// para criança, mesmo não preenchendo os formatos deve aparecer… sob consulta.
// Mas avisar… Se não preencher nada, não aparece na lista."
(async () => {
  await new Promise(r => setTimeout(r, 0));
  const { browser, page } = await abrir({ admin: true });
  const nova = async (nome) => {
    await page.evaluate((nome) => {
      window.__form = { name: nome, cep: "", address: "Rua das Quadras", numero: "", complemento: "", bairro: "", cidade: "São Paulo", quadras: {}, amenities: [], modalidades: [], priceAula: "", priceLocacao: "", phone: "11912345678", instagram: "", site: "", photos: [], politica: {}, acesso: {}, horario: {}, tipo: "academia", comoUsar: "" };
      state.showRegister = true; state.registerStatus = "idle"; state.regPasso = 0; state.page = 'home';
      render();
    }, nome);
    await page.waitForTimeout(250);
    await irParte(page, 'modalidades');
    await page.click('[data-reg-mod="aulas_proprias"]');
    await page.click('[data-reg-mod="locacao"]');
  };
  const salvarEVer = async (nome) => {
    await irParte(page, 'revisar');
    await salvarFicha(page);
    await page.waitForTimeout(800);
    const banco = await page.evaluate((nome) => { const a = window.__db.academias.find(x => x.name === nome); return a ? a.catalogo.map(i => `${i.publico ? 'crianca:' : ''}${i.tipo}:${i.cobranca || 'sem cobrança'}=${i.preco || 'consulta'}${i.idadeDe ? ':' + i.idadeDe + '-' + i.idadeAte : ''}`).join(' ') : 'não salvou'; }, nome);
    await page.evaluate((nome) => { const a = window.__db.academias.find(x => x.name === nome); a.status = 'published'; a.plano = 'completo'; }, nome);
    await page.evaluate(async (nome) => { await loadEverything(); const a = window.__db.academias.find(x => x.name === nome); state.showRegister = false; state.page = 'court'; state.selected = decorate(state.allCourts.find(x => x.id === a.id)); render(); }, nome);
    await page.waitForTimeout(300);
    const cartoes = await page.evaluate(() => [...document.querySelectorAll('#ht-quartos .ht-quarto')].map(x => x.innerText.replace(/\s+/g, ' ')));
    return { banco, cartoes };
  };

  // Adultos e crianças escolhidos, sem formato.
  await nova('Academia Sem Formato');
  await irParte(page, 'precos');
  await page.click('[data-cat-publico="adulto"]');
  await page.click('[data-cat-publico="crianca"]');
  await page.selectOption('[data-cat-idade="f1:de"]', '6');
  await page.selectOption('[data-cat-idade="f1:ate"]', '12');
  await page.waitForTimeout(150);
  const nota = await texto(page, '#cat-tabela ~ .cat-notas');
  ok(nota.includes('Sob consulta: sem formato escolhido ou sem valor nenhum, a aula aparece como "Sob consulta"'), 'o aviso embaixo: sem formato escolhido, "Sob consulta" — ' + nota.slice(0, 150));
  let r = await salvarEVer('Academia Sem Formato');
  ok(r.banco === 'aula:sem cobrança=consulta crianca:aula:sem cobrança=consulta:6-12', 'adultos e crianças sem formato vão para o banco como "Aula" e "Aula infantil" "Sob consulta", com a idade — ' + r.banco);
  const de = n => r.cartoes.find(x => x.startsWith(n)) || '';
  ok(de('Aula Com professor').includes('Sob consulta') && de('Aula infantil').includes('Sob consulta') && de('Aula infantil').includes('De 6 a 12 anos'), 'na ficha, "Aula" e "Aula infantil" (de 6 a 12 anos) "Sob consulta" — ' + JSON.stringify(r.cartoes));
  const g = await page.evaluate(() => { const g = gradeDosItens(window.__db.academias.find(x => x.name === 'Academia Sem Formato').catalogo, ['aulas_proprias']); return { a: g.adulto.on, af: g.adulto.formatos.length, antiga: g.antiga, c: g.crianca.on, f: g.crianca.faixas.map(x => x.de + '-' + x.ate + ':' + x.formatos.length).join() }; });
  ok(g.a && !g.af && !g.antiga && g.c && g.f === '6-12:0', 'ao reabrir, adultos e a faixa de 6 a 12 voltam escolhidos, sem formato e sem o cartão "Aula" do preço antigo — ' + JSON.stringify(g));

  ok(await page.evaluate(() => !faltasDaFicha({ ...decorate(state.allCourts.find(x => x.name === 'Academia Sem Formato')), plano: 'premium', catalogo: [{ tipo: 'aula', cobranca: '', preco: '' }] }).includes('Fotos das opções')), 'no Premium, a "Aula" sem formato (sem cartão para a foto) não pede "Fotos das opções"');
  // Aulas marcada, sem nada escolhido ("sim, mas facilita aos parceiros"): a
  // ficha mostra a "Aula" "Sob consulta", e a parte Aulas diz que dá para completar depois.
  await nova('Academia Sem Nada');
  await irParte(page, 'precos');
  const pular = await page.evaluate(() => ({ dica: document.querySelector('.cat-pular')?.innerText || '', bt: document.getElementById('reg-continuar')?.innerText || '' }));
  ok(pular.dica === 'Se preferir, complete depois: até lá, a ficha mostra a aula como "Sob consulta".' && pular.bt === 'Pular', 'sem nada escolhido em Aulas, a dica de completar depois e o botão "Pular" — ' + JSON.stringify(pular));
  await page.click('[data-cat-publico="adulto"]');
  ok(!(await page.$('.cat-pular')), 'escolhendo Adultos, a dica sai');
  await page.click('[data-cat-publico="adulto"]');
  await irParte(page, 'locacao');
  await page.click('[data-cat-cobranca="avulsa"]');
  r = await salvarEVer('Academia Sem Nada');
  ok(r.banco === 'locacao:avulsa=consulta' && (r.cartoes.find(x => x.startsWith('Aula')) || '').includes('Sob consulta') && r.cartoes.some(x => x.startsWith('Locação')), 'sem adultos nem crianças escolhidos, a ficha mostra a "Aula" "Sob consulta" (Aulas marcada já basta) e a locação — ' + JSON.stringify(r));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
