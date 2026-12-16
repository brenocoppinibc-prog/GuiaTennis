// O plano aparece ao finalizar (pedido do Breno em 03/10/2026): a academia
// preenche o cadastro do jeito dela, sem trava; ao enviar, vê o que o plano
// esconde da ficha, o que falta para vender mais e escolhe o plano — como o
// "Quase lá" do Booking e o upgrade do Google Business Profile. O pedido de
// plano pago fica anotado para o GuiaTennis; no painel, a academia no Básico
// vê o que está escondido; o admin vê quem quer mudar de plano.
const { abrir, ok, irParte, salvarFicha } = require('./harness');

const texto = (page, sel) => page.evaluate((sel) => (document.querySelector(sel)?.innerText || '').replace(/\s+/g, ' '), sel);

(async () => {
  // ---- conta de parceiro cadastra academia nova, com 5 comodidades ----
  let { browser, page } = await abrir({ q: 'parceiros/cadastro' });
  await page.evaluate(async () => {
    window.__db.academia_acessos.push({ user_id: 'u-rui', academia_id: null, usuario: 'rui@exemplo.com', nome_responsavel: 'Rui Dono', email: 'rui@exemplo.com', whatsapp: '11988881111', papel: 'principal', dados_completos_em: '2026-10-01', senha_trocada_em: '2026-10-01', termos_aceitos_em: '2026-10-01' });
    window.__senhas['rui@exemplo.com'] = 'senhaforte1';
    await sb.auth.signInWithPassword({ email: 'rui@exemplo.com', password: 'senhaforte1' });
    await recarregarConta(); state.pcConfirmarDepois = true; render();
  });
  await page.click('#pc-nova');
  await page.waitForTimeout(300);
  await page.evaluate(() => {
    Object.assign(window.__form, { name: 'Academia do Rui', address: 'Rua Rui', numero: '5', bairro: 'Lapa', cidade: 'São Paulo', phone: '11977771111', modalidades: ['aulas_proprias'], quadras: { saibro_coberta: 1 } });
    render();
  });
  await irParte(page, 'quadras');
  for (const k of ['wifi', 'vestiario', 'loja', 'agua', 'camera']) await page.click(`.reg-amenity[data-amenity="${k}"]`);
  const marcadas = await page.evaluate(() => ({ n: window.__form.amenities.length, travadas: document.querySelectorAll('.reg-amenity:disabled').length, erro: document.querySelector('#register-overlay .form-error')?.innerText || '' }));
  ok(marcadas.n === 5 && marcadas.travadas === 0 && !marcadas.erro, 'marca 5 comodidades sem trava e sem interromper — ' + JSON.stringify(marcadas));
  await irParte(page, 'contato');
  await page.fill('#f-instagram', '@academiadorui');
  ok(await page.evaluate(() => window.__form.instagram === '@academiadorui' || document.getElementById('f-instagram').value === '@academiadorui'), 'Instagram aberto no cadastro');
  await irParte(page, 'revisar');
  await page.check('#f-declaro');
  await salvarFicha(page);
  await page.waitForTimeout(300);
  const tela = await texto(page, '#register-overlay');
  ok(!(await page.evaluate(() => window.__db.academias.some(a => a.name === 'Academia do Rui'))), 'ao finalizar, a tela do plano vem antes de enviar');
  // 21/10/2026: com o que o plano esconde, a tela é um aviso, como uma página de erro.
  ok(await page.isVisible('#reg-erro .reg-erro-ic') && (await texto(page, '#reg-erro .reg-titulo')).trim() === 'Uma parte não vai aparecer na ficha' && (await texto(page, '#reg-erro .reg-porque')).includes('No plano Básico, os jogadores não veem o que você preencheu'),
    'o que o Básico esconde vem como um aviso de erro: ícone, "Uma parte não vai aparecer na ficha" — ' + await texto(page, '#reg-erro'));
  ok(tela.includes('Para mostrar tudo, mude de plano') && !tela.includes('Quase lá'), 'e os planos logo embaixo, para mostrar tudo');
  ok(!tela.includes('das 5 comodidades') && tela.includes('Instagram'), 'mostra o que o Básico esconde: o Instagram (as comodidades aparecem todas, regra 329)');
  ok(tela.includes('Nada se perde'), 'avisa que nada se perde: fica guardado');
  ok(tela.includes('Adicionar fotos') && tela.includes('Dizer o preço') && tela.includes('Informar o horário'), 'mostra o que falta para a ficha receber mais jogadores');
  const ordem = await page.evaluate(() => [...document.querySelectorAll('[data-reg-plano]')].map(b => b.dataset.regPlano + (b.closest('.destaque') ? '*' : '')).join(','));
  ok(ordem === 'premium*,completo,basico', 'Premium primeiro e em destaque, depois Completo, e o Básico por último — ' + ordem);
  ok((await texto(page, '.reg-plano-basico')).trim() === 'Continuar no Básico sem essa parte', 'continuar no Básico diz que fica sem essa parte — ' + await texto(page, '.reg-plano-basico'));
  ok(tela.includes('O Completo está grátis por tempo limitado, e o Premium tem o 1º mês grátis'), 'deixa claro o Completo grátis e o mês grátis do Premium (regra 310)');

  // "Adicionar fotos" leva até a parte, e voltar a enviar mostra a tela de novo.
  await page.click('[data-reg-plano-passo]');
  await page.waitForTimeout(200);
  ok(await page.evaluate(() => document.querySelector('#register-overlay .reg-passo')?.dataset.passo === 'fotos'), 'um toque em "Adicionar fotos" leva até a parte das fotos');
  ok(await page.isVisible('#reg-confirmar-revisao') && !(await page.$('#reg-continuar')), 'e a parte tem "Confirmar", que volta para a revisão');
  await page.click('#reg-confirmar-revisao');
  await page.waitForTimeout(200);
  ok(await page.evaluate(() => regPassoAtual().passo.id === 'revisar' && !state.regPlanoTela), '"Confirmar" volta para a revisão');
  await salvarFicha(page);
  await page.waitForTimeout(300);
  await page.click('[data-reg-plano="premium"]');
  // Regra 363: sem o ponto conferido, o envio procura a rua no mapa (um pedido por segundo).
  await page.waitForFunction(() => window.__db.academias.some(a => a.name === 'Academia do Rui'), null, { timeout: 9000 }).catch(() => {});
  await page.waitForTimeout(300);
  const fim = await page.evaluate(() => ({
    academia: window.__db.academias.find(a => a.name === 'Academia do Rui'),
    pedido: window.__db.pedidos_de_plano.map(p => p.plano + ':' + p.onde + ':' + p.user_id).join(),
    texto: document.querySelector('#register-overlay')?.innerText || '',
    wa: decodeURIComponent(document.querySelector('.reg-plano-ok a')?.getAttribute('href') || ''),
  }));
  ok(fim.academia && fim.academia.amenities.length === 5 && fim.academia.instagram === '@academiadorui' && (fim.academia.plano || 'basico') === 'basico', 'a academia vai inteira (5 comodidades e Instagram), ainda no Básico');
  ok(fim.pedido === 'premium:cadastro:u-rui', 'o pedido do Premium fica anotado — ' + fim.pedido);
  ok(fim.texto.includes('Você escolheu o plano Premium') && fim.wa.includes('plano Premium') && fim.wa.includes('Academia do Rui'), 'a tela final leva ao WhatsApp para combinar o Premium da Academia do Rui');
  await browser.close();

  // ---- admin publica sem a tela do plano ----
  ({ browser, page } = await abrir({ admin: true }));
  await page.evaluate(() => { window.__form = null; state.showRegister = true; state.registerStatus = 'idle'; render(); });
  await page.fill('#f-name', 'Do Admin');
  // Regras 349 e 350: o admin publica com o nome, a localização e uma forma de contato.
  await page.evaluate(() => Object.assign(window.__form, { address: 'Rua A', cidade: 'São Paulo', phone: '11912345678' }));
  await salvarFicha(page);
  await page.waitForTimeout(600);
  ok(!(await texto(page, '#register-overlay')).includes('escolha o plano') && await page.evaluate(() => window.__db.academias.some(a => a.name === 'Do Admin')), 'admin publica direto, sem a tela do plano');

  // ---- admin vê quem quer mudar de plano ----
  await page.evaluate(async () => {
    window.__db.academia_acessos.push({ user_id: 'u-lia', academia_id: 'a2', usuario: 'lia@exemplo.com', nome_responsavel: 'Lia Dona', email: 'lia@exemplo.com', whatsapp: '11988882222', papel: 'principal' });
    window.__db.pedidos_de_plano.push({ academia_id: 'a2', plano: 'premium', user_id: 'u-lia', onde: 'painel', created_at: '2026-10-03T12:00:00Z' });
    state.showRegister = false; await carregarAcessos(); state.showAdminPanel = true; render();
  });
  const adm = await texto(page, '#admin-overlay');
  ok(adm.includes('Querem mudar de plano') && adm.includes('Quadra Locação · quer o Premium') && adm.includes('Hoje no Básico') && adm.includes('no GuiaTennis Parceiros') && adm.includes('Lia Dona'), 'admin vê a academia, o plano pedido, onde pediu e quem');
  await page.click('[data-plano-pedido="a2"]');
  await page.waitForTimeout(500);
  const depois = await page.evaluate(() => ({ plano: window.__db.academias.find(a => a.id === 'a2').plano, lista: window.__db.pedidos_de_plano.length, tela: document.querySelector('#admin-overlay')?.innerText || '' }));
  ok(depois.plano === 'premium' && depois.lista === 0 && !depois.tela.includes('Querem mudar de plano'), 'mudar o plano atende o pedido e tira da lista');
  await browser.close();

  // ---- o plano fica num lugar só (06/10/2026): a página Plano ----
  ({ browser, page } = await abrir({ academia: 'a1', q: 'parceiros/painel' }));
  ok(!(await page.$('.pc-escondida')) && !(await page.$('.pc-oferta')), 'Atualizações sem as caixas do plano');
  await page.evaluate(() => irParceiros('plano', { mesmaAba: true }));
  await page.waitForTimeout(300);
  const painel = await texto(page, '.pc-escondida');
  ok(painel.toLowerCase().includes('o que os jogadores não veem') && painel.includes('esconde 2 coisas') && painel.includes('A regra de cancelamento') && painel.includes('Como chegar'), 'a página Plano mostra o que o Básico esconde da ficha publicada — ' + painel.slice(0, 120));
  ok(await page.isVisible('.pc-planos [data-escolher-plano="premium"]') && await page.isVisible('.pc-planos [data-escolher-plano="completo"]'), 'com o Premium e o Completo para escolher');
  page.once('dialog', d => d.accept());
  await page.click('.pc-planos [data-escolher-plano="premium"]');
  await page.waitForTimeout(500);
  ok(await page.evaluate(() => window.__db.academias.find(a => a.id === 'a1').plano === 'premium' && planoAtual() === 'premium'), '"Mudar para o Premium" na página Plano muda na hora (grátis por enquanto, 19/10/2026)');
  await browser.close();

  // ---- edição sem nada escondido: salva direto ----
  ({ browser, page } = await abrir({ academia: 'a2', q: 'parceiros/ficha', plano: 'premium' }));
  await page.evaluate(() => { window.__db.academias.find(a => a.id === 'a2').plano = 'premium'; });
  await page.evaluate(async () => { await loadEverything(); render(); });
  await page.click('#parceiros .editar-academia');
  await page.waitForTimeout(300);
  await salvarFicha(page);
  await page.waitForTimeout(800);
  ok((await texto(page, '#register-overlay')).includes('Já estão na ficha'), 'no Premium, editar salva direto, sem a tela do plano');
  await browser.close();

  // ---- Academia nova no ar com o Premium: a tela de pronto diz um plano só (22/10/2026) ----
  ({ browser, page } = await abrir({ academia: 'a1', q: 'parceiros/painel' }));
  await page.waitForTimeout(300);
  const pronto = await page.evaluate(() => {
    window.__form = { name: 'Academia Nova', quadras: {}, amenities: [], modalidades: [], photos: [], politica: {}, acesso: {}, horario: {}, __noAr: 'a9', __plano: 'basico', __planoEscolhido: 'premium', __planoMudou: true };
    state.showRegister = true; state.registerStatus = 'done'; render();
    return document.querySelector('#register-overlay .form-success')?.innerText || '';
  });
  ok(pronto.includes('Ela já aparece na busca, no plano Premium') && !pronto.includes('Básico') && !/grátis|R\$/.test(pronto),
    'no ar com o Premium: "no plano Premium", sem falar do Básico nem de preço — ' + pronto.replace(/\s+/g, ' '));
  await browser.close();
})();
