// A aba Planos do admin (regra 371, pedido do Breno em 17/12/2026: "eu preciso de algum lugar para configurar os
// planos, preço, vantagens de cada um"): os preços e o que cada plano inclui num lugar só, como os "entitlements" do
// Stripe. O que fica salvo vale na hora: a ficha, a página Plano, a Ajuda, o chat e os Termos.
const { abrir, ok } = require('./harness');

const PLANOS = {
  basico: { fotos: 3, pessoas: 1, contatos_extras: false, cancelamento: false, chegada: false, fotos_do_catalogo: false, sobre: 'curto', numeros: false, gratis_por_enquanto: false },
  completo: { fotos: 5, pessoas: 5, contatos_extras: true, cancelamento: true, chegada: true, fotos_do_catalogo: false, sobre: 'resumo', numeros: false, gratis_por_enquanto: true },
  premium: { fotos: 5, pessoas: 10, contatos_extras: true, cancelamento: true, chegada: true, fotos_do_catalogo: true, sobre: 'academia', numeros: true, gratis_por_enquanto: false },
};
const texto = (page, sel) => page.evaluate((s) => document.querySelector(s)?.innerText || '', sel);

(async () => {
  // ---- Sem o SQL novo: os planos de antes e o aviso na aba ----
  let { browser, page } = await abrir({ admin: true, q: 'admin/planos', w: 1280 });
  await page.waitForTimeout(500);
  ok((await texto(page, '#painel-admin')).includes('O banco ainda não tem o SQL dos planos (20261217140000)'), 'sem o SQL, a aba avisa e não deixa salvar');
  ok(await page.evaluate(() => PC_PLANOS.map(p => p.pessoas).join() === '1,5,10' && limitesDoPlano('basico').fotos === 3 && completoGratis('completo')),
    'sem o SQL, valem os planos de antes (1, 5 e 10 pessoas; 3 fotos no Básico; Completo grátis)');
  await browser.close();

  // ---- Com o SQL: a aba mostra a configuração e salva ----
  ({ browser, page } = await abrir({ admin: true, q: 'admin/planos', w: 1280, planos: PLANOS }));
  await page.waitForTimeout(600);
  let corpo = await texto(page, '#painel-admin');
  ok(corpo.includes('Planos') && corpo.includes('Grátis por enquanto') && corpo.includes('Pessoas com acesso') && corpo.includes('Fixo por enquanto') && corpo.includes('Selo Premium dourado'),
    'a aba mostra os três planos, o "grátis por enquanto", as vantagens e o que continua fixo');
  ok(await page.evaluate(() => document.querySelector('[data-adm-plano="completo"][data-campo="pessoas"]').value === '5'
    && document.querySelector('[data-adm-preco="premium_mensal"][data-tipo="valor"]').value === '49'
    && document.querySelector('[data-adm-preco="premium_mensal"][data-tipo="normal"]').value === '89'
    && document.querySelector('[data-adm-plano="premium"][data-campo="numeros"]').checked),
    'os campos vêm preenchidos com o que vale hoje (5 pessoas no Completo, Premium a R$ 49, normal R$ 89, números no Premium)');
  // Validação antes do banco.
  await page.fill('[data-adm-plano="completo"][data-campo="pessoas"]', '0');
  await page.click('#adm-planos-salvar');
  await page.waitForTimeout(200);
  ok((await texto(page, '.adm-erro')).includes('Completo: as pessoas com acesso vão de 1 a 50.') && !(await page.evaluate(() => window.__salvarPlanos)), 'pessoas fora do limite: o erro aparece e nada vai ao banco');
  await page.fill('[data-adm-plano="completo"][data-campo="pessoas"]', '7');
  await page.fill('[data-adm-preco="premium_mensal"][data-tipo="normal"]', '40');
  await page.click('#adm-planos-salvar');
  await page.waitForTimeout(200);
  ok((await texto(page, '.adm-erro')).includes('o preço normal (o riscado) não fica abaixo do preço de agora'), 'preço normal abaixo do de agora não vale');
  // Salvar: o site mostra o que muda.
  await page.fill('[data-adm-preco="premium_mensal"][data-tipo="normal"]', '99');
  await page.fill('[data-adm-preco="premium_mensal"][data-tipo="valor"]', '59');
  await page.selectOption('[data-adm-plano="basico"][data-campo="fotos"]', '4');
  await page.check('[data-adm-plano="basico"][data-campo="contatos_extras"]');
  await page.uncheck('[data-adm-plano="completo"][data-campo="gratis_por_enquanto"]');
  let pergunta = '';
  page.once('dialog', d => { pergunta = d.message(); d.accept(); });
  await page.click('#adm-planos-salvar');
  await page.waitForTimeout(800);
  ok(pergunta.includes('Básico: fotos na ficha, de 3 para 4') && pergunta.includes('Completo: pessoas com acesso, de 5 para 7') && pergunta.includes('Básico passa a ter: Instagram, site')
    && pergunta.includes('Premium mensal: de R$ 49 para R$ 59') && pergunta.includes('preço normal (riscado): de R$ 89 para R$ 99') && pergunta.includes('O Completo deixa de ser grátis'),
    'antes de salvar, a lista do que muda — ' + pergunta.split('\n').slice(2, 4).join(' | '));
  const salvo = await page.evaluate(() => ({ n: window.__salvarPlanos, b: window.__planos.basico, c: window.__planos.completo, p: window.__precosDosPlanos.precos.premium_mensal, push: document.body.innerText.includes('Planos salvos.') }));
  ok(salvo.n === 1 && salvo.b.fotos === 4 && salvo.b.contatos_extras === true && salvo.c.pessoas === 7 && salvo.c.gratis_por_enquanto === false && salvo.p === 59 && salvo.push,
    'salvo no banco (salvar_planos), com o aviso "Planos salvos." — ' + JSON.stringify(salvo).slice(0, 120));
  // O site segue a configuração nova na hora.
  const site = await page.evaluate(() => {
    const ficha = aplicarPlano({ id: 'x', name: 'X', phone: '11912345678', plano: 'basico', photos: ['1', '2', '3', '4', '5'], instagram: '@x', site: 'https://x.com.br' });
    return {
      fotos: ficha.photos.length, insta: ficha.instagram, pessoas: PC_PLANOS.map(p => p.pessoas).join(), gratis: completoGratis('completo'),
      opcao: PLANO_OPTS.find(o => o.key === 'completo').desc,
      recursos: recursosDoPlano('basico').filter(r => r.p.includes('basico')).map(r => r.t).join(' | '),
      termos: termosDeUso().replace(/<[^>]+>/g, ''),
      faq: perguntasParceiros().map(x => x.a).join(' '),
      chat: CHAT_TEMAS.find(t => t.id === 'planos').r + ' ' + CHAT_TEMAS.find(t => t.id === 'pessoas').r,
      fotosChat: fotosPorPlanoNoTexto(null),
      dores: doresDosPlanos('basico').map(d => d.plano + ':' + d.t).join(' | '),
    };
  });
  ok(site.fotos === 4 && site.insta === '@x' && site.pessoas === '1,7,10' && !site.gratis && site.opcao === 'Pago: ficha completa, 7 pessoas',
    'a ficha do Básico passa a mostrar 4 fotos e o Instagram; o Completo, 7 pessoas e pago — ' + JSON.stringify({ f: site.fotos, p: site.pessoas, o: site.opcao }));
  ok(site.recursos.includes('Até 4 fotos na ficha') && site.recursos.includes('Instagram e site na ficha, além do WhatsApp'), 'a página Plano lista o que o Básico ganhou');
  ok(site.termos.includes('no Básico, até 4 fotos, WhatsApp, Instagram, site e o botão de reserva online') && site.termos.includes('até 7 pessoas com acesso')
    && site.termos.includes('O Completo é por assinatura, sem fidelidade: R$ 49 por mês ou R$ 490 por ano') && site.termos.includes('no lançamento, R$ 59 por mês ou R$ 490 por ano (preço regular: R$ 99 por mês e R$ 890 por ano)'),
    'os Termos mostram o que cada plano inclui e os preços novos');
  ok(site.faq.includes('até 7 no Completo') && site.faq.includes('O Completo custa R$ 49 por mês') && site.faq.includes('R$ 59 por mês no lançamento (preço regular: R$ 99)') && site.faq.includes('passa sozinha para o Básico'),
    'a Ajuda do Parceiros usa as pessoas e os preços novos');
  ok(site.chat.includes('até 7 pessoas da equipe') && site.chat.includes('O Premium custa R$ 59 por mês no lançamento (preço regular: R$ 99)') && site.chat.includes('a academia vai para o Básico') && site.chat.includes('1 pessoa no Básico, até 7 no Completo e até 10 no Premium'),
    'o chat de ajuda também');
  ok(site.fotosChat === 'O Básico mostra 4 fotos; o Completo e o Premium, 5.', 'o chat das fotos — ' + site.fotosChat);
  ok(!site.dores.includes('completo:O jogador quer conhecer mais') && site.dores.includes('completo:Quatro fotos contam pouco da estrutura') && site.dores.includes('completo:Só uma pessoa cuida da ficha') && site.dores.includes('premium:A equipe passou de 7 pessoas'),
    'as dores da página Plano seguem a configuração (o Básico já tem o Instagram) — ' + site.dores.slice(0, 160));
  // Desfazer volta ao que está salvo.
  await page.fill('[data-adm-plano="premium"][data-campo="pessoas"]', '20');
  await page.click('#adm-planos-desfazer');
  await page.waitForTimeout(200);
  ok(await page.evaluate(() => document.querySelector('[data-adm-plano="premium"][data-campo="pessoas"]').value === '10'), '"Desfazer" volta ao que está salvo');
  // Sem mudança, nada vai ao banco.
  await page.click('#adm-planos-salvar');
  await page.waitForTimeout(200);
  ok(await page.evaluate(() => window.__salvarPlanos === 1 && document.body.innerText.includes('Nada mudou nos planos.')), 'sem mudança, nada vai ao banco');
  // O banco recusa tirar vantagem de quem já paga: a mensagem dele aparece.
  await page.evaluate(() => { window.__assinaturasPagas = 2; window.__recusarPlanos = 'O Premium tem 2 assinatura(s) paga(s): para tirar uma vantagem, avise as academias com 30 dias de antecedência e mude depois.'; });
  await page.uncheck('[data-adm-plano="premium"][data-campo="numeros"]');
  page.once('dialog', d => d.accept());
  await page.click('#adm-planos-salvar');
  await page.waitForTimeout(500);
  ok((await texto(page, '.adm-erro')).includes('avise as academias com 30 dias de antecedência'), 'o banco recusa tirar vantagem de quem paga, e a aba mostra o porquê');
  await browser.close();

  // ---- A academia vê a página Plano com a configuração nova ----
  const novos = JSON.parse(JSON.stringify(PLANOS));
  novos.completo.pessoas = 8; novos.completo.gratis_por_enquanto = false; novos.completo.numeros = true;
  ({ browser, page } = await abrir({ academia: 'a1', q: 'parceiros/plano', planos: novos }));
  await page.waitForTimeout(500);
  corpo = await page.evaluate(() => { const d = document.createElement('div'); d.innerHTML = pcCartoesDePlano('basico'); return d.textContent.replace(/\s+/g, ' '); });
  const dores = await texto(page, '#parceiros .pc-main');
  ok(corpo.includes('Até 8 e-mails com acesso à academia') && corpo.includes('Desempenho: visitas, contatos') && !corpo.includes('Por tempo limitado'),
    'nos cartões dos planos, o Completo com 8 e-mails, os números e sem "grátis por tempo limitado"');
  ok(dores.includes('Com o Completo, até 8 pessoas da equipe têm acesso.') && dores.includes('Com o Completo, Desempenho mostra quem chamou') && dores.includes('A equipe passou de 8 pessoas'),
    'em "O que pode melhorar", as pessoas e os números vão para o Completo');
  let pergunta2 = '';
  page.once('dialog', d => { pergunta2 = d.message(); d.dismiss(); });
  await page.click('.pc-planos [data-escolher-plano="completo"]');
  await page.waitForTimeout(500);
  ok(!pergunta2.includes('Por enquanto é grátis') && await page.evaluate(() => window.__db.academias.find(a => a.id === 'a1').plano !== 'completo'),
    'com o Completo pago, escolher o Completo vai para o pagamento, sem mudar de graça');
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
