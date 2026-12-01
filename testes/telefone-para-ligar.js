// Regra 351 (01/12/2026): "tem uma academia que não tem WhatsApp, reserva só online… seria legal uma aba para
// telefone fixo". O admin informa o telefone para ligar; a ficha mostra o botão "Ligar" (tel:), em todos os planos.
// Sem WhatsApp nem telefone, a ficha mostra o contato que houver (regra 350).
const { abrir, ok, irParte, salvarFicha } = require('./harness');

(async () => {
  let { browser, page } = await abrir({ admin: true });
  await page.waitForTimeout(400);
  await page.evaluate(() => {
    window.__form = { name: 'Academia do Telefone', cep: '', address: 'Rua do Telefone', numero: '', complemento: '', bairro: 'Moema', cidade: 'São Paulo', quadras: {}, amenities: [], modalidades: [], priceAula: '', priceLocacao: '', phone: '', instagram: '', site: '', photos: [], politica: {}, acesso: {}, horario: {}, tipo: 'academia', comoUsar: '' };
    state.showRegister = true; state.registerStatus = 'idle'; state.regPasso = 0; render();
  });
  await irParte(page, 'contato');
  const campo = await page.evaluate(() => ({ label: document.querySelector('label[for="f-telefone"]')?.innerText || '', ph: document.getElementById('f-telefone')?.placeholder || '', nota: document.querySelector('.reg-um-contato')?.innerText || '' }));
  ok(campo.label === 'Telefone para ligar' && campo.ph === 'Telefone fixo ou celular (com DDD)' && campo.nota.includes('WhatsApp, telefone, Instagram, site ou link de reserva'), 'o admin tem o campo "Telefone para ligar", que conta como contato — ' + JSON.stringify(campo));
  await page.fill('#f-telefone', '11 3333');
  await page.evaluate(() => irParaPasso(regPassoAtual().i + 1, true));
  await page.waitForTimeout(200);
  const erro = await page.evaluate(() => document.querySelector('#register-overlay .form-error')?.innerText || '');
  ok(erro.includes('o telefone com DDD (ex.: (11) 3333-4444)'), 'telefone incompleto: pede com o DDD — ' + erro);
  await page.fill('#f-telefone', '(11) 3333-4444');
  await irParte(page, 'revisar');
  await salvarFicha(page);
  await page.waitForTimeout(1200);
  const a = await page.evaluate(() => window.__db.academias.find(x => x.name === 'Academia do Telefone'));
  ok(a && a.status === 'published' && a.telefone === '1133334444' && !a.phone, 'só com o telefone, o admin publica, gravado só com os números — ' + JSON.stringify(a && { status: a.status, telefone: a.telefone, phone: a.phone }));

  // A ficha: "Ligar" no cartão, no Contato e na barra do celular, em destaque sem o WhatsApp.
  const ficha = await page.evaluate(async () => {
    await loadEverything();
    const c = state.allCourts.find(x => x.name === 'Academia do Telefone');
    state.showRegister = false; window.__form = null; state.page = 'court'; state.selected = decorate(c); render();
    const bts = [...document.querySelectorAll('.bt-ligar')].map(b => ({ t: b.innerText.replace(/\s+/g, ' ').trim(), href: b.getAttribute('href'), prim: b.classList.contains('cta-primary') }));
    const ld = [...document.querySelectorAll('script[type="application/ld+json"]')].map(s => s.textContent).join(' ');
    return { bts, semTel: document.body.innerText.includes('O telefone não foi incluído'), ld: ld.includes('"telephone":"+551133334444"') };
  });
  ok(ficha.bts.length >= 2 && ficha.bts.every(b => b.href === 'tel:+551133334444') && ficha.bts.filter(b => b.t === 'Ligar (11) 3333-4444').every(b => b.prim) && ficha.bts.some(b => b.t === 'Ligar (11) 3333-4444') && !ficha.semTel,
    'na ficha, "Ligar (11) 3333-4444" em destaque, com o tel: — ' + JSON.stringify(ficha.bts));
  ok(ficha.ld, 'o telefone vai para o Google quando não há WhatsApp');
  await browser.close();

  // Celular: a barra de baixo com "Ligar".
  ({ browser, page } = await abrir({ w: 390 }));
  const barra = await page.evaluate(() => {
    const c = state.allCourts.find(x => x.id === 'a1');
    Object.assign(c, { phone: '', telefone: '1133334444', reserva: '' });
    state.page = 'court'; state.selected = decorate(c); render();
    const b = document.querySelector('.court-cta .bt-ligar');
    return b ? { t: b.innerText.trim(), href: b.getAttribute('href') } : null;
  });
  ok(barra && barra.t === 'Ligar' && barra.href === 'tel:+551133334444', 'no celular, a barra de baixo tem "Ligar" — ' + JSON.stringify(barra));

  // Regra 350: sem WhatsApp nem telefone, o Básico mostra o Instagram (o jogador não fica sem contato).
  const basico = await page.evaluate(() => {
    const semFone = aplicarPlano({ id: 'x', name: 'X', plano: 'basico', phone: '', telefone: '', instagram: '@academiax', site: 'academiax.com.br', reserva: '' });
    const comFone = aplicarPlano({ id: 'y', name: 'Y', plano: 'basico', phone: '11912345678', telefone: '', instagram: '@academiay', site: '', reserva: '' });
    return { semFone: semFone.instagram + '|' + semFone.site, comFone: comFone.instagram };
  });
  ok(basico.semFone === '@academiax|academiax.com.br' && basico.comFone === '', 'no Básico, sem WhatsApp nem telefone, o Instagram e o site aparecem; com o WhatsApp, continuam do Completo — ' + JSON.stringify(basico));
  await browser.close();

  // Regra 352: a academia (Parceiros) também preenche o telefone, que conta como contato.
  ({ browser, page } = await abrir({ academia: 'a1', q: 'parceiros/ficha' }));
  await page.waitForTimeout(400);
  await page.click('.editar-academia');
  await page.waitForTimeout(400);
  await irParte(page, 'contato');
  ok(await page.evaluate(() => !!document.getElementById('f-telefone') && !!document.getElementById('f-phone') && (document.querySelector('.reg-um-contato')?.innerText || '').includes('Pelo menos uma forma de contato')), 'no Parceiros, o campo do telefone aparece, com a nota da forma de contato');
  const parc = await page.evaluate(() => { const f = { ...window.__form, phone: '', telefone: '', instagram: '', site: '', reserva: '' }; const sem = regFaltas(f, 'contato'); f.telefone = '1133334444'; return { sem, com: regFaltas(f, 'contato') }; });
  ok(parc.sem.some(x => x.startsWith('uma forma de contato')) && !parc.com.length, 'no Parceiros, sem nenhum contato não passa; só com o telefone, passa — ' + JSON.stringify(parc));
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
