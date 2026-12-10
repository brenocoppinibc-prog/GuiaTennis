// Regra 356 (10/12/2026: "eu quero que o meu celular não conte como acesso
// nas estatísticas"): o aparelho em que o admin entra fica fora das
// estatísticas mesmo depois de sair da conta; em Ferramentas, ele vê e desfaz.
const { abrir, ok } = require('./harness');
const banco = (page) => page.evaluate(() => ({ cliques: (window.__db.cliques || []).length, passos: (window.__db.passos_das_visitas || []).length }));
const sair = (page) => page.evaluate(async () => { await sb.auth.signOut(); await carregarConta(null); render(); });
const visitar = (page) => page.evaluate(async () => {
  trackClick(null, 'acesso_site'); trackClick('a1', 'visualizacao'); trackClick('a1', 'whatsapp');
  registrarPasso('tela', { detalhe: 'Página inicial' });
  await new Promise(r => setTimeout(r, 300));
});

(async () => {
  // Visitante num aparelho novo: conta, como sempre.
  let { browser, page } = await abrir();
  await visitar(page);
  let b = await banco(page);
  ok(b.cliques >= 3 && b.passos >= 1 && await page.evaluate(() => localStorage.getItem(APARELHO_FORA_KEY) === null), 'aparelho novo, sem conta: conta nas estatísticas — ' + JSON.stringify(b));
  await browser.close();

  // O admin entra: o aparelho fica marcado e continua fora depois de sair.
  ({ browser, page } = await abrir({ admin: true, q: '/admin/ferramentas', cookies: true }));
  await page.waitForTimeout(300);
  ok(await page.evaluate(() => localStorage.getItem(APARELHO_FORA_KEY) === '1'), 'o admin entrou: o aparelho fica fora das estatísticas');
  let t = await page.evaluate(() => (document.getElementById('painel-admin')?.innerText || '').replace(/\s+/g, ' '));
  ok(t.includes('Este aparelho nas estatísticas') && t.includes('Este aparelho não conta nas estatísticas, mesmo depois de sair da conta.') && t.includes('Voltar a contar este aparelho'), 'Ferramentas mostra que o aparelho está fora');
  await sair(page);
  await page.evaluate(() => { window.__db.cliques = []; window.__db.passos_das_visitas = []; });
  await visitar(page);
  await page.evaluate(async () => { state.cep = 'Pinheiros'; await doSearch(); });
  await page.waitForTimeout(400);
  b = await banco(page);
  ok(!(await page.evaluate(() => isAdmin)) && b.cliques === 0 && b.passos === 0, 'saiu da conta: nem acesso, nem busca, nem ficha, nem contato, nem percurso — ' + JSON.stringify(b));
  ok(await page.evaluate(() => !document.querySelector('.gt-cookies') && !precisaDoAvisoDeCookies()), 'sem o aviso de cookies no aparelho que não conta');

  // "Voltar a contar": vale mesmo com o admin entrando de novo.
  await page.evaluate(() => { window.__admin = true; });
  await page.reload();
  await page.waitForTimeout(400);
  await page.click('[data-aparelho-contar="1"]');
  await page.waitForTimeout(150);
  t = await page.evaluate(() => (document.getElementById('painel-admin')?.innerText || '').replace(/\s+/g, ' '));
  ok(await page.evaluate(() => localStorage.getItem(APARELHO_FORA_KEY) === '0') && t.includes('Tirar este aparelho das estatísticas'), '"Voltar a contar este aparelho" desfaz');
  await page.reload();
  await page.waitForTimeout(400);
  ok(await page.evaluate(() => isAdmin && localStorage.getItem(APARELHO_FORA_KEY) === '0'), 'o admin entrando de novo não marca outra vez o aparelho que ele pediu para contar');
  await sair(page);
  await page.evaluate(() => { window.__db.cliques = []; window.__db.passos_das_visitas = []; });
  await visitar(page);
  b = await banco(page);
  ok(b.cliques >= 3 && b.passos >= 1, 'fora da conta, volta a contar — ' + JSON.stringify(b));
  await browser.close();
  process.exit(0);
})().catch(e => { console.log('FALHA', e.message); process.exit(1); });
