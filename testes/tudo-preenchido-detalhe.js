// Regra 346 (01/12/2026): "usa as regras de marketing e design para fazer o tudo preenchido e funcionar detalhe por
// detalhe, até dos formatos e fotos". Cada item pendente diz o que falta e leva à parte e ao campo certos.
const { abrir, ok } = require('./harness');

(async () => {
  const { browser, page } = await abrir({ academia: 'a1', q: 'parceiros/ficha', premium: ['a1'] });
  await page.waitForTimeout(500);
  const conferir = (cat, extra) => page.evaluate(({ cat, extra }) => {
    const c = minhaAcademia();
    Object.assign(c, { catalogo: cat, modalidades: ['aulas_proprias', 'locacao'], priceAula: '', priceLocacao: '', plano: 'premium' }, extra || {});
    if (c.integral) Object.assign(c.integral, { catalogo: c.catalogo, modalidades: c.modalidades });
    return { faltas: faltasDaFicha(c), det: detalhesDaFicha(c) };
  }, { cat, extra });
  const FOTO = 'https://exemplo.com/foto.jpg';

  // A foto vale para a opção inteira: a mensal da mesma aula não pede outra.
  let r = await conferir([
    { tipo: 'individual', cobranca: 'avulsa', preco: '150', foto: FOTO }, { tipo: 'individual', cobranca: 'mensal', preco: '520' },
    { tipo: 'locacao', cobranca: 'avulsa', preco: '130', foto: FOTO },
  ]);
  ok(!r.faltas.includes('Fotos das opções') && !r.faltas.includes('Preço') && !r.faltas.includes('Modalidades e formatos'),
    'com foto, valor e formato em tudo, nada do catálogo fica pendente (a mensal usa a foto da avulsa) — ' + r.faltas.join(', '));

  // O valor de cada opção, a foto de cada uma e os formatos, um por um.
  r = await conferir([
    { tipo: 'individual', cobranca: 'avulsa', preco: '150', foto: FOTO },
    { tipo: 'grupo', cobranca: '', preco: '' },
    { tipo: 'aula', cobranca: '', preco: '', publico: 'crianca', idadeDe: 6, idadeAte: 12 },
    { tipo: 'locacao', cobranca: 'mensal', preco: '' },
  ]);
  ok(r.det['Preço'] && r.det['Preço'].s === 'Sem valor: Aula em grupo e Locação mensal.' && r.det['Preço'].passo === 'precos' && r.det['Preço'].campo === '[data-cat-valor="adulto:grupo:avulsa"]',
    'Preço: "Sem valor: Aula em grupo e Locação mensal.", levando ao valor da aula em grupo — ' + JSON.stringify(r.det['Preço']));
  ok(r.det['Fotos das opções'] && r.det['Fotos das opções'].s === 'Sem foto: Aula em grupo e Locação mensal.' && r.det['Fotos das opções'].campo === '[data-cat-foto="adulto:grupo"]',
    'Fotos das opções: "Sem foto: Aula em grupo e Locação mensal." (a "Aula infantil" sem formato fica fora) — ' + JSON.stringify(r.det['Fotos das opções']));
  ok(r.det['Modalidades e formatos'] && r.det['Modalidades e formatos'].s === 'Escolha os formatos das aulas infantis (de 6 a 12 anos).' && r.det['Modalidades e formatos'].campo === '[data-cat-formato="f1:individual"]',
    'Modalidades e formatos: os formatos das aulas infantis, com a idade, levando aos formatos da faixa — ' + JSON.stringify(r.det['Modalidades e formatos']));

  // Aulas e locação marcadas, sem nada escolhido; e a ficha do preço de antes.
  r = await conferir([]);
  ok(r.det['Modalidades e formatos'].s === 'Escolha para quem são as aulas, os formatos e a locação avulsa ou mensal.' && r.det['Preço'].s === 'Escolha os formatos para informar os valores.',
    'nada escolhido: "Escolha para quem são as aulas, os formatos e a locação avulsa ou mensal." — ' + r.det['Modalidades e formatos'].s);
  r = await conferir([], { modalidades: ['aulas_proprias'], priceAula: '150' });
  ok(r.faltas.includes('Modalidades e formatos') && r.det['Modalidades e formatos'].s === 'Escolha para quem são as aulas e os formatos.' && !r.faltas.includes('Preço'), 'a ficha do preço de antes (sem formato) pede para quem são as aulas e os formatos, e o preço já conta');
  r = await conferir([], { modalidades: [] });
  ok(r.det['Modalidades e formatos'].s === 'Escolha as modalidades: aulas ou locação de quadra.' && r.det['Modalidades e formatos'].passo === 'modalidades', 'sem modalidade: leva às Modalidades');

  // Na lista de Minha ficha: o detalhe embaixo de cada item e o toque no campo exato.
  await conferir([
    { tipo: 'individual', cobranca: 'avulsa', preco: '150', foto: FOTO },
    { tipo: 'grupo', cobranca: 'avulsa', preco: '' },
  ], { modalidades: ['aulas_proprias'] });
  await page.evaluate(() => { const c = minhaAcademia(); c.photos = [c.photos && c.photos[0] || 'https://exemplo.com/a.jpg']; window.__form = null; state.showRegister = false; state.page = 'parceiros'; state.parceirosAba = 'ficha'; render(); });
  await page.waitForTimeout(300);
  const lista = await page.evaluate(() => [...document.querySelectorAll('.pc-check-falta')].map(b => b.innerText.replace(/\s+/g, ' ').trim()));
  ok(lista.includes('Preço Sem valor: Aula em grupo avulsa.') && lista.includes('Fotos das opções Sem foto: Aula em grupo.') && lista.includes('Fotos Adicione mais 2 (pelo menos 3)'),
    'a lista diz o que falta em cada item — ' + JSON.stringify(lista));
  ok(!lista.some(x => x.startsWith('Modalidades e formatos')), 'com os formatos escolhidos, "Modalidades e formatos" está feito');
  await page.evaluate(() => [...document.querySelectorAll('.pc-check-falta')].find(b => b.innerText.startsWith('Preço')).click());
  await page.waitForTimeout(700);
  const foco = await page.evaluate(() => ({ passo: REG_PASSOS[state.regPasso].id, campo: document.activeElement && document.activeElement.dataset.catValor }));
  ok(foco.passo === 'precos' && foco.campo === 'adulto:grupo:avulsa', 'o toque em "Preço" abre a parte Aulas com o cursor no valor da aula em grupo — ' + JSON.stringify(foco));
  // No Painel, "Completar a ficha" leva ao primeiro item que falta, no campo.
  await page.evaluate(() => { const c = minhaAcademia(); c.instagram = '@academia'; if (c.integral) c.integral.instagram = '@academia'; state.showRegister = false; window.__form = null; irParceiros('painel'); });
  await page.waitForTimeout(500);
  const bt = await page.evaluate(() => { const b = [...document.querySelectorAll('.editar-academia')].find(x => x.innerText.includes('Completar a ficha')); return b ? { passo: b.dataset.passo, campo: b.dataset.campo || '' } : null; });
  ok(bt && bt.passo === 'precos' && bt.campo === '[data-cat-valor="adulto:grupo:avulsa"]', '"Completar a ficha" do Painel leva ao primeiro que falta (o valor da aula em grupo) — ' + JSON.stringify(bt));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
