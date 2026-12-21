// Regra 374 (21/12/2026): "Busque pelo tipo de quadra" mostra a soma das quadras de cada tipo, academia por academia.
const { abrir, ok } = require('./harness');
(async () => {
  const { browser, page } = await abrir();
  await page.evaluate(async () => {
    window.__db.academias.push({ id: 'q3', name: 'Arena Saibro', address: 'Rua C', numero: '3', bairro: 'Lapa', cidade: 'São Paulo', status: 'published', phone: '11999990003', lat: -23.52, lng: -46.70, pisos: ['saibro'], cobertura: ['descoberta'], quadras: { saibro_descoberta: 3 }, photos: [], amenities: [], modalidades: ['locacao'] },
      { id: 'q4', name: 'Saibro Sem Contagem', address: 'Rua D', numero: '4', bairro: 'Lapa', cidade: 'São Paulo', status: 'published', phone: '11999990004', lat: -23.52, lng: -46.70, pisos: ['saibro'], cobertura: [], quadras: {}, photos: [], amenities: [], modalidades: ['locacao'] });
    await loadEverything(); goHome();
  });
  await page.waitForTimeout(400);
  const t = await page.evaluate(() => Object.fromEntries([...document.querySelectorAll('.home-tipo')].map(b => [b.querySelector('strong').innerText.trim(), b.querySelector('span:last-child').innerText.trim()])));
  ok(t['Quadras de saibro'] === '5 quadras · 3 academias', 'saibro: 2 + 3 quadras, e a academia sem contagem só conta como academia — ' + t['Quadras de saibro']);
  ok(t['Quadras rápidas'] === '1 quadra · 1 academia', 'rápida: singular — ' + t['Quadras rápidas']);
  ok(t['Quadras cobertas'] === '2 quadras · 1 academia', 'cobertas: só as quadras cobertas — ' + t['Quadras cobertas']);
  ok(/^\d+ academias?$/.test(t['Com vestiário'] || '1 academia'), 'comodidade continua só com o número de academias');
  await browser.close();
})();
