// Pedido do Breno em 08/10/2026: "quero colocar em ação que academias com
// Premium divulgue promoções" (desde 22/10/2026, também o Completo, paga com os
// créditos; por dia, em pacotes, desde a regra 342). A academia cria, muda e encerra em
// Parceiros › Promoções; a promoção aparece na ficha (atalho no topo e o
// bloco com os preços) e no cartão da busca, até vencer.
const { abrir, ok } = require('./harness');

const texto = (page, sel) => page.evaluate((s) => document.querySelector(s)?.innerText || '', sel);
const temAviso = (page) => page.evaluate(() => !!document.getElementById('aviso-sair'));
const dia = (n) => new Date(Date.now() + n * 86400000).toLocaleDateString('sv-SE', { timeZone: 'America/Sao_Paulo' });
const PROMO = { id: 'p1', academia_id: 'a1', titulo: 'Primeira aula grátis', detalhes: 'Para quem nunca fez aula aqui.', valida_ate: dia(10), avisados: 2 };

(async () => {
  // ---- Parceiros, no Básico: trancado ----
  let { browser, page } = await abrir({ academia: 'a1', q: 'parceiros/promocoes' });
  await page.waitForTimeout(400);
  let corpo = await texto(page, '#parceiros .pc-main');
  ok(corpo.includes('Promoções') && corpo.includes('Disponível no plano Completo') && !(await page.$('#pc-promo-titulo')), 'no Básico: a página mostra o que é e "Disponível no plano Completo" (22/10/2026: o Completo também publica)');
  const menu = await page.evaluate(() => PC_MENU_LOGADO.map(x => x.t).join(','));
  ok(menu.includes('Avaliações,Promoções,Desempenho'), 'Promoções no menu do Parceiros, depois de Avaliações (sem "Avisos por e-mail", 16/10/2026)');
  await browser.close();

  // ---- Premium, a 1ª promoção com 7 dias grátis (regra 342, 29/11/2026: "R$ 1,50 por dia de promoção na
  // ficha. E se vai aumentando os dias, diminui o valor"; o Premium com 15% a menos, sem arredondar) ----
  ({ browser, page } = await abrir({ academia: 'a1', q: 'parceiros/promocoes', premium: ['a1'], envios: { a1: 3 } }));
  await page.waitForTimeout(500);
  const dias = () => page.evaluate(() => [...document.querySelectorAll('[data-promo-dias]')].map(x => x.querySelector('.pc-periodo-nome').innerText.trim().toLowerCase() + (x.classList.contains('on') ? '*' : '')).join(','));
  const cartao = async (n, g) => (await texto(page, `[data-promo-dias="${n}"]${g ? '[data-promo-gratis]' : ':not([data-promo-gratis])'}`)).replace(/\s+/g, ' ');
  ok(await page.isVisible('#pc-promo-titulo') && await dias() === '7 dias*,10 dias,20 dias,30 dias,60 dias,90 dias', 'Premium: os pacotes por dia, com os 7 dias grátis da 1ª promoção de saída — ' + await dias());
  const c7 = await cartao(7, true), c10 = await cartao(10), c30 = await cartao(30), c90 = await cartao(90);
  ok(c7.includes('1ª promoção') && c7.includes('R$ 10,50') && c7.includes('Grátis') && c7.includes('Experimente sem custo'), '7 dias: "1ª promoção", o preço regular riscado e "Grátis" — ' + c7);
  ok(c10.includes('R$ 15') && c10.includes('R$ 12,75') && c10.includes('R$ 1,28 por dia') && c10.includes('Economize R$ 2,25'), 'Premium, 10 dias: R$ 15 riscado e R$ 12,75 (15% a menos, sem arredondar), R$ 1,28 por dia — ' + c10);
  ok(c30.includes('Recomendado') && c30.includes('R$ 45') && c30.includes('R$ 28,05') && c30.includes('Economize R$ 16,95'), '30 dias: "Recomendado", com o preço regular (30 dias a R$ 1,50) riscado — ' + c30);
  ok(c90.includes('Melhor preço por dia') && c90.includes('R$ 68,85') && c90.includes('R$ 0,77 por dia'), '90 dias: "Melhor preço por dia" — ' + c90);
  ok(await page.evaluate(() => getComputedStyle(document.querySelector('[data-promo-dias="10"] .pc-periodo-riscado')).textDecorationLine === 'line-through'), 'o preço regular aparece riscado');
  corpo = await texto(page, '.pc-promo-form');
  ok(corpo.includes(`Vale até ${await page.evaluate((d) => diaPorExtenso(d), dia(6))}`) && corpo.includes('No Premium, todos os pacotes têm 15% a menos.'), 'diz até quando vale e o desconto do Premium');
  ok((await texto(page, '.pc-sec-sub')).includes('(a partir de R$ 0,77 por dia)'), 'no alto, a partir de quanto sai o dia');
  await page.click('#pc-promo-revisar');
  await page.waitForTimeout(200);
  ok((await texto(page, '#parceiros .form-error')).includes('Escreva a promoção') && await page.$('#pc-promo-titulo'), 'sem o título, pede para escrever e não passa para a prévia');
  await page.fill('#pc-promo-titulo', 'Primeira aula grátis');
  // Textos curtos, com o contador (regras 176 a 178): título até 30, detalhes até 150.
  const longo = 'Para quem nunca fez aula aqui. '.repeat(20);
  await page.fill('#pc-promo-detalhes', longo);
  const limites = await page.evaluate(() => ({ t: document.getElementById('pc-promo-titulo').maxLength, d: document.getElementById('pc-promo-detalhes').maxLength, n: document.getElementById('pc-promo-detalhes').value.length }));
  ok(limites.t === 30 && limites.d === 150 && limites.n === 150 && (await texto(page, '[data-cont-promo="titulo"]')) === '20/30' && (await texto(page, '[data-cont-promo="detalhes"]')) === '150/150', 'o título vai até 30 letras e os detalhes até 150, com o contador de cada um — ' + JSON.stringify(limites));
  await page.fill('#pc-promo-detalhes', 'Para quem nunca fez aula aqui.');
  ok((await texto(page, '[data-cont-promo="detalhes"]')) === '30/150', 'o contador acompanha o que se digita');
  await page.click('[data-promo-dias="10"]');
  await page.waitForTimeout(150);
  corpo = (await texto(page, '#pc-promo-preco')).replace(/\s+/g, ' ');
  ok((await page.inputValue('#pc-promo-titulo')) === 'Primeira aula grátis' && await dias() === '7 dias,10 dias*,20 dias,30 dias,60 dias,90 dias'
    && (await texto(page, '.pc-promo-form')).includes(`Vale até ${await page.evaluate((d) => diaPorExtenso(d), dia(9))}`)
    && corpo.includes('10 dias na ficha R$ 12,75') && corpo.includes('Faltam R$ 9,75 em créditos') && corpo.includes('Com o Premium, você paga 15% a menos e economiza R$ 2,25 nestes dias.') && !corpo.includes('Ver os planos'),
    'escolher 10 dias muda a validade e o preço (com os centavos), sem apagar o que foi escrito — ' + corpo);
  await page.click('[data-promo-dias="7"][data-promo-gratis]');
  await page.waitForTimeout(150);
  corpo = (await texto(page, '#pc-promo-preco')).replace(/\s+/g, ' ');
  ok((await dias()).startsWith('7 dias*') && corpo.includes('7 dias na ficha Grátis') && !corpo.includes('Faltam'), 'de volta aos 7 dias grátis — ' + corpo);
  await page.click('#pc-promo-revisar');
  await page.waitForTimeout(150);
  corpo = await texto(page, '#pc-promo-revisao');
  ok(corpo.includes('7 dias grátis · até') && corpo.includes('Grátis') && (await texto(page, '#pc-promo-salvar')) === 'Publicar promoção grátis', 'a prévia mostra a duração e o custo — ' + corpo.replace(/\s+/g, ' ').slice(0, 200));
  await page.click('#pc-promo-salvar');
  await page.waitForTimeout(500);
  let r = await page.evaluate(() => ({
    args: (window.__rpcs.filter(x => x.nome === 'promover_por_dias').slice(-1)[0] || {}).args,
    aviso: document.querySelector('#parceiros .conta-aviso')?.innerText || '',
    lista: [...document.querySelectorAll('.pc-promo')].map(x => x.innerText.replace(/\s+/g, ' ')),
    site: promocoesDe(state.allCourts.find(c => c.id === 'a1')).map(x => x.titulo),
    db: window.__db.promocoes[0],
  }));
  ok(r.args && r.args.p_academia === 'a1' && r.args.p_id === null && r.args.p_titulo === 'Primeira aula grátis' && r.args.p_dias === 0 && r.args.p_gratis === true && r.args.p_alcance === 0
    && r.db.valida_ate === dia(6) && r.db.dias === 7 && r.db.dias_gratis === 7 && r.db.pago === 0,
    'publica a 1ª promoção com os dias grátis (a validade sai do banco)');
  ok(r.aviso.includes('Promoção publicada na ficha e na busca até') && r.aviso.includes('Os 7 dias são grátis.') && !r.aviso.includes('saíram'), 'publicar os dias grátis: nada sai dos créditos — ' + r.aviso);
  ok(r.lista.length === 1 && /valendo/i.test(r.lista[0]) && /Válida até \d+ de [a-zç]+ · 7 dias grátis/.test(r.lista[0]) && !r.lista[0].includes('Mandar por e-mail'), 'a promoção aparece na lista, valendo, com os dias — ' + r.lista[0]);
  ok(r.site.join() === 'Primeira aula grátis', 'e já aparece no site');
  await page.click('[data-promo-mudar]');
  await page.waitForTimeout(200);
  ok((await page.inputValue('#pc-promo-titulo')) === 'Primeira aula grátis' && (await texto(page, '.pc-promo-form .pc-card-t')) === 'Alterar a promoção'
    && await dias() === 'não somar*,10 dias,20 dias,30 dias,60 dias,90 dias' && (await texto(page, '.pc-promo-form')).includes('Mudar o texto não custa nada.'), '"Alterar" abre o formulário com a promoção, sem somar dias (os grátis não aparecem de novo) — ' + await dias());
  await page.fill('#pc-promo-titulo', 'Primeira aula grátis às 2ª');
  await page.click('#pc-promo-revisar');
  await page.waitForTimeout(150);
  ok((await texto(page, '#pc-promo-salvar')).includes('Salvar a alteração') && (await texto(page, '#pc-promo-previa')).includes('Primeira aula grátis às 2ª'), 'mudar também passa pela prévia');
  await page.click('#pc-promo-salvar');
  await page.waitForTimeout(500);
  r = await page.evaluate(() => ({ aviso: document.querySelector('#parceiros .conta-aviso')?.innerText || '', args: (window.__rpcs.filter(x => x.nome === 'promover_por_dias').slice(-1)[0] || {}).args, p: window.__db.promocoes[0] }));
  ok(r.aviso.includes('Promoção atualizada') && r.args.p_id === 'promo-1' && r.args.p_dias === 0 && r.args.p_gratis === false && r.p.titulo === 'Primeira aula grátis às 2ª' && r.p.valida_ate === dia(6), 'mudar salva na mesma promoção, com a mesma validade');
  // Uma promoção por vez (16/10/2026; eram 3): com uma valendo, o formulário dá lugar ao recado.
  corpo = await texto(page, '#parceiros .pc-main');
  ok(!(await page.$('#pc-promo-titulo')) && corpo.split('Uma promoção por vez').length === 2 && corpo.includes('Alterar') && corpo.includes('Encerrar'), 'com uma valendo, sem formulário e sem repetir "uma promoção por vez" (só no alto)');
  ok((await page.evaluate(() => sb.rpc('promover_por_dias', { p_academia: 'a1', p_id: null, p_titulo: 'Aula dupla', p_detalhes: '', p_dias: 10, p_alcance: 0 }))).error?.message.includes('uma promoção valendo'), 'e o banco recusa a segunda');
  page.once('dialog', d => d.accept());
  await page.click('[data-promo-encerrar]');
  await page.waitForTimeout(500);
  r = await page.evaluate(() => ({ n: window.__db.promocoes.length, aviso: document.querySelector('#parceiros .conta-aviso')?.innerText || '', form: !!document.getElementById('pc-promo-titulo') }));
  ok(r.n === 0 && r.aviso.trim() === 'Promoção encerrada.' && r.form && await dias() === '10 dias,20 dias,30 dias*,60 dias,90 dias', '"Encerrar" pergunta, tira a promoção e o formulário volta, sem os dias grátis (já usados) e com o "Recomendado" de saída — ' + await dias());
  // Se ficou mais de uma valendo de antes, o site mostra só a mais nova.
  ok(await page.evaluate(() => { state.promocoes = { a1: [{ id: 'v', titulo: 'Velha', valida_ate: hojeEmBrasilia(20), created_at: '2026-10-01T10:00:00Z' }, { id: 'n', titulo: 'Nova', valida_ate: hojeEmBrasilia(5), created_at: '2026-10-10T10:00:00Z' }] }; const l = promocoesDe(state.allCourts.find(c => c.id === 'a1')); return l.length === 1 && l[0].titulo === 'Nova'; }),
    'de antes com duas valendo: o site mostra só a mais nova');
  await browser.close();

  // ---- Completo, sem os dias grátis (já usados): o preço cheio, dos créditos, e o Premium riscado ----
  ({ browser, page } = await abrir({ academia: 'a1', q: 'parceiros/promocoes', completo: ['a1'], envios: { a1: 25 }, gratisUsados: ['a1'] }));
  await page.waitForTimeout(500);
  corpo = (await texto(page, '#pc-promo-preco')).replace(/\s+/g, ' ');
  ok(await dias() === '10 dias,20 dias,30 dias*,60 dias,90 dias' && corpo.includes('30 dias na ficha R$ 33') && corpo.includes('Total R$ 33') && corpo.includes('Créditos disponíveis R$ 25') && corpo.includes('Faltam R$ 8 em créditos')
    && corpo.includes('No Premium, os 30 dias custam R$ 33 R$ 28,05: economize R$ 4,95. Todos os pacotes e o destaque na busca têm 15% a menos. Ver os planos ›') && !corpo.includes('economiza'),
    'Completo: o "Recomendado" de saída, o total, os créditos, o que falta e o Premium com o preço riscado (regra 315) — ' + corpo);
  const d10 = await cartao(10), d30 = await cartao(30);
  ok(d30.includes('R$ 45') && d30.includes('R$ 33') && d30.includes('R$ 1,10 por dia') && d30.includes('Economize R$ 12') && d10.includes('R$ 15') && d10.includes('R$ 1,50 por dia') && !d10.includes('Economize'),
    'R$ 1,50 por dia nos 10 dias e o dia mais barato nos maiores, com a economia — ' + d10 + ' / ' + d30);
  ok(await page.evaluate(() => getComputedStyle(document.querySelector('.pc-promo-upsell .pc-preco-de')).textDecorationLine === 'line-through'), 'no convite ao Premium, o preço do Completo aparece riscado');
  await page.fill('#pc-promo-titulo', 'Aula experimental');
  await page.click('#pc-promo-revisar');
  await page.waitForTimeout(150);
  ok(await page.evaluate(() => document.getElementById('pc-promo-salvar').disabled) && (await texto(page, '#pc-promo-revisao .pc-email-bloqueio')).includes('Compre créditos ou escolha um pacote menor'),
    'sem créditos para os 30 dias, a prévia trava o botão e oferece comprar créditos');
  // Comprar créditos: a página de pagamento volta para a promoção, com o que foi escrito.
  await page.click('#pc-promo-revisao [data-comprar-creditos]');
  await page.waitForTimeout(400);
  ok(await page.evaluate(() => state.parceirosAba === 'creditos') && !(await temAviso(page)) && (await texto(page, '#pc-creditos-voltar')).includes('Voltar à promoção')
    && (await texto(page, '.pc-checkout-resumo')).includes('Créditos de promoções') && (await texto(page, '.pc-checkout-sub')).includes('na ficha'),
    '"Comprar créditos" abre o pagamento, sem perguntar, com "Voltar à promoção"');
  await page.click('#pc-creditos-voltar');
  await page.waitForTimeout(400);
  ok(await page.evaluate(() => state.parceirosAba === 'promocoes' && state.pcPromoForm && state.pcPromoForm.titulo === 'Aula experimental'), 'e volta à promoção com o que foi escrito');
  if (await page.$('#pc-promo-editar')) { await page.click('#pc-promo-editar'); await page.waitForTimeout(150); }
  await page.click('[data-promo-dias="10"]');
  await page.waitForTimeout(150);
  corpo = (await texto(page, '#pc-promo-preco')).replace(/\s+/g, ' ');
  ok(corpo.includes('10 dias na ficha R$ 15') && !corpo.includes('Faltam'), '10 dias cabem nos créditos — ' + corpo);
  await page.click('#pc-promo-revisar');
  await page.waitForTimeout(150);
  ok((await texto(page, '#pc-promo-salvar')) === 'Publicar promoção · R$ 15' && (await texto(page, '#pc-promo-revisao')).includes('R$ 15 dos créditos'), 'o botão diz o valor: "Publicar promoção · R$ 15"');
  await page.click('#pc-promo-salvar');
  await page.waitForTimeout(500);
  r = await page.evaluate(() => ({ aviso: document.querySelector('#parceiros .conta-aviso')?.innerText || '', saldo: window.__db.academias.find(a => a.id === 'a1').envios_de_aviso, lista: [...document.querySelectorAll('.pc-promo')].map(x => x.innerText.replace(/\s+/g, ' ')) }));
  ok(r.saldo === 10 && r.aviso.includes('R$ 15 saíram dos créditos') && !r.aviso.includes('Mandar por e-mail'), 'publicou: R$ 15 saem dos créditos — ' + r.aviso);
  ok(r.lista[0].includes('10 dias · R$ 15 dos créditos') && !r.lista[0].includes('Mandar por e-mail'), 'na lista, os dias e o valor; no Completo, sem "Mandar por e-mail" (o leilão é do Premium) — ' + r.lista[0]);
  await page.click('[data-promo-mudar]');
  await page.waitForTimeout(200);
  ok(await dias() === 'não somar*,10 dias,20 dias,30 dias,60 dias,90 dias', 'alterar: dá para somar os pacotes que cabem em 180 dias à frente — ' + await dias());
  await page.click('[data-promo-dias="10"]');
  await page.waitForTimeout(150);
  ok((await texto(page, '#pc-promo-preco')).includes('Faltam R$ 5 em créditos') && (await texto(page, '.pc-promo-form')).includes(`Vale até ${await page.evaluate((d) => diaPorExtenso(d), dia(19))}`), 'somar 10 dias: a nova validade e o que falta');
  await page.click('[data-promo-dias="0"]');
  await page.click('#pc-promo-cancelar');
  await page.waitForTimeout(200);
  let pergunta = '';
  page.once('dialog', d => { pergunta = d.message(); d.accept(); });
  await page.click('[data-promo-encerrar]');
  await page.waitForTimeout(500);
  r = await page.evaluate(() => ({ aviso: document.querySelector('#parceiros .conta-aviso')?.innerText || '', saldo: window.__db.academias.find(a => a.id === 'a1').envios_de_aviso }));
  ok(pergunta.includes('Os dias pagos que ainda não começaram voltam para os créditos (R$ 13,50)') && r.saldo === 23.5 && r.aviso.includes('R$ 13,50 voltaram para os créditos'), 'encerrar no 1º dia devolve 9 dos 10 dias, com os centavos — ' + pergunta + ' / ' + r.aviso);
  await browser.close();

  // Premium: 15% a menos e o destaque na busca no mesmo total.
  ({ browser, page } = await abrir({ academia: 'a1', q: 'parceiros/promocoes', premium: ['a1'], envios: { a1: 100 }, gratisUsados: ['a1'] }));
  await page.waitForTimeout(500);
  corpo = (await texto(page, '#pc-promo-preco')).replace(/\s+/g, ' ');
  ok(corpo.includes('30 dias na ficha R$ 28,05') && corpo.includes('Com o Premium, você paga 15% a menos e economiza R$ 4,95 nestes dias.') && !corpo.includes('Ver os planos') && !corpo.includes('volta para os créditos'), 'Premium: R$ 28,05 nos 30 dias e a economia em reais (regra 315) — ' + corpo);
  await page.click('[data-promo-alcance="50"]');
  await page.waitForTimeout(300);
  corpo = (await texto(page, '#pc-promo-preco')).replace(/\s+/g, ' ');
  ok(corpo.includes('Destaque na busca R$ 50') && corpo.includes('Total R$ 78,05') && corpo.includes('O valor do destaque que não for usado volta para os créditos.'), 'com alcance: o total com os centavos e a garantia de que a sobra volta — ' + corpo);
  await browser.close();

  // Banco sem o SQL da promoção por dia: a tela avisa e oferece tentar de novo, sem quebrar.
  ({ browser, page } = await abrir({ academia: 'a1', q: 'parceiros/promocoes', premium: ['a1'], envios: { a1: 100 }, semPacotes: true }));
  await page.waitForTimeout(500);
  ok((await texto(page, '.pc-promo-form')).includes('Não foi possível carregar os pacotes agora.') && await page.$('#pc-promo-pacotes-de-novo') && !(await page.$('[data-promo-dias]')), 'sem os pacotes no banco: o aviso e "Tentar de novo"');
  await browser.close();

  // O admin muda os pacotes e os dias grátis (Admin › Leilões).
  ({ browser, page } = await abrir({ admin: true, q: 'admin/leiloes', w: 1280 }));
  await page.waitForTimeout(600);
  corpo = (await texto(page, '#adm-pacotes')).replace(/\s+/g, ' ');
  ok(corpo.includes('pacotes por dia') && corpo.includes('R$ 1,50 por dia · Premium R$ 12,75') && (await page.inputValue('#adm-dias-gratis')) === '7', 'o admin vê os pacotes, o preço por dia, o do Premium e os dias grátis — ' + corpo.slice(0, 160));
  await page.fill('[data-pacote-dias="0"]', '7');
  await page.fill('[data-pacote-preco="0"]', '10.5');
  await page.fill('#adm-dias-gratis', '5');
  await page.click('#adm-pacotes-salvar');
  await page.waitForTimeout(400);
  r = await page.evaluate(() => window.__db.leilaoConfig);
  ok(r.pacotes_promocao[0].dias === 7 && r.pacotes_promocao[0].preco === 10.5 && r.dias_gratis_promocao === 5, 'e salva: 7 dias por R$ 10,50 e 5 dias grátis');
  await browser.close();

  // ---- o jogador vê: atalho no topo, bloco com os preços e o cartão da busca ----
  ({ browser, page } = await abrir({ premium: ['a1'], promocoes: [PROMO, { ...PROMO, id: 'p-velha', titulo: 'Vencida', valida_ate: dia(-1) }, { ...PROMO, id: 'p-a2', academia_id: 'a2', titulo: 'Do Básico' }] }));
  await page.evaluate(() => { state.selected = decorate(state.allCourts.find(x => x.id === 'a1')); state.page = 'court'; render(); });
  await page.waitForTimeout(200);
  r = await page.evaluate(() => ({
    atalho: document.querySelector('.ht-head #ir-promocoes')?.innerText.replace(/\s+/g, ' ') || '',
    bloco: document.querySelector('#ht-opcoes #ht-promocoes')?.innerText.replace(/\s+/g, ' ') || '',
    remover: !!document.querySelector('[data-apagar-promo]'),
  }));
  ok(r.atalho.includes('Promoção') && r.atalho.includes('Primeira aula grátis'), 'na ficha, o atalho da promoção no topo — ' + r.atalho);
  ok(r.bloco.includes('Primeira aula grátis') && r.bloco.includes('Para quem nunca fez aula aqui.') && /Válida até \d+ de [a-zç]+ ·/.test(r.bloco) && r.bloco.includes('WhatsApp') && !r.bloco.includes('Vencida'),
    'o bloco fica com os preços, com os detalhes e a validade; a vencida não aparece — ' + r.bloco);
  ok(!r.remover, 'o jogador não vê "Remover promoção"');
  await page.click('#ir-promocoes');
  await page.waitForTimeout(700);
  ok(await page.evaluate(() => { const b = document.getElementById('ht-promocoes').getBoundingClientRect(); return b.top >= 0 && b.top < innerHeight; }), 'tocar no atalho leva ao bloco da promoção');
  await page.evaluate(() => { state.page = 'search'; state.selected = null; state.view = 'list'; state.searchStatus = 'done'; render(); });
  await page.waitForTimeout(200);
  const cartoes = await page.evaluate(() => [...document.querySelectorAll('.rcard')].map(c => c.querySelector('.rcard-name').innerText.trim() + ' | ' + (c.querySelector('.rcard-promo')?.innerText.trim() || '-')));
  ok(cartoes.includes('Só Aula Tennis | Promoção: Primeira aula grátis') && cartoes.some(x => x.startsWith('Quadra Locação | -')),
    'no cartão da busca, a promoção da Premium; a do Básico não aparece — ' + cartoes.join(' / '));
  await browser.close();

  // ---- admin remove; banco sem a tabela; textos ----
  ({ browser, page } = await abrir({ admin: true, premium: ['a1'], promocoes: [PROMO] }));
  await page.evaluate(() => { state.selected = decorate(state.allCourts.find(x => x.id === 'a1')); state.page = 'court'; render(); });
  page.once('dialog', d => d.accept());
  await page.click('[data-apagar-promo="p1"]');
  await page.waitForTimeout(500);
  ok(await page.evaluate(() => !window.__db.promocoes.length && !document.getElementById('ht-promocoes')), 'o admin remove a promoção pela ficha');
  await browser.close();

  ({ browser, page } = await abrir({ premium: ['a1'], semPromocoes: true }));
  const erros = [];
  page.on('pageerror', e => erros.push(e.message));
  await page.evaluate(() => { state.selected = decorate(state.allCourts.find(x => x.id === 'a1')); state.page = 'court'; render(); });
  ok(!erros.length && !(await page.$('#ht-promocoes')) && (await page.$('.court-name')), 'banco sem a tabela: a ficha abre normal, sem promoção');
  await browser.close();

  ({ browser, page } = await abrir({ q: 'parceiros/planos' }));
  r = await page.evaluate(() => ({
    premium: [...document.querySelectorAll('.pc-plano')].pop().innerText,
    faq: perguntasParceiros().filter(f => /^Como funciona Promover/.test(f.q)).map(f => f.a).join(' '),
    termos: TERMS_HTML, privacidade: PRIVACY_HTML,
    aviso: AVISOS_JOGADOR.find(x => x.campo === 'promocoes').t,
    link: AVISOS_DO_LINK.promocoes || '',
  }));
  ok(r.premium.includes('Promoções na ficha e na busca') && !/em breve/i.test(r.premium), 'o Premium mostra as promoções, sem "Em breve"');
  ok(r.faq.includes('uma promoção por vez') && r.faq.includes('pacote de dias') && r.faq.includes('quanto mais dias, menor o preço de cada dia') && r.faq.includes('destaque na busca') && r.faq.includes('Completo e Premium') && r.faq.includes('num pagamento só'), 'a Ajuda explica Promover: os pacotes de dias e o alcance num pagamento só (regras 317 e 342)');
  ok(r.termos.includes('uma promoção por vez') && r.termos.includes('responde pelo que anuncia') && r.termos.includes('remover a promoção enganosa'), 'os Termos dizem quem responde pela promoção');
  ok(r.termos.includes('Nos planos Completo e Premium, a academia também pode divulgar uma promoção por vez') && r.termos.includes('em pacotes de dias pagos com os créditos') && r.termos.includes('devolve aos créditos os dias pagos que ainda não começaram')
    && r.termos.includes('Ao promover, a academia paga num pagamento só') && r.termos.includes('No plano Premium, o alcance também concorre ao e-mail semanal') && !r.termos.includes('20% menos no Premium'), 'os Termos: os dias e o alcance num pagamento só; o e-mail do Premium vem do alcance (regras 317 e 342)');
  ok(r.privacidade.includes('os favoritos, a cidade da conta ou das preferências, as buscas salvas e a última busca também servem para isso') && r.privacidade.includes('a academia não recebe o seu nome nem o seu e-mail'), 'a Privacidade explica o uso dos favoritos no aviso');
  ok(r.aviso === 'Promoções das academias favoritas e perto de você' && r.link.includes('perto de você') && !/aviso/i.test(r.link), 'a conta e o link do e-mail falam das promoções das favoritas e das academias perto (regras 104 e 113)');
  await browser.close();
})();
