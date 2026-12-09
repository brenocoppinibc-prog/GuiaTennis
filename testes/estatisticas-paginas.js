// Estatísticas com mais de 1.000 eventos (08/12/2026, "as estatísticas do
// site não estão 100% corretas, em funções específicas de tempo"): o
// Supabase entrega no máximo 1.000 linhas por pedido, e o painel lia só os
// 1.000 eventos mais recentes; 30 e 90 dias, "Tudo", a comparação com os 30
// dias antes e as 12 semanas saíam menores. Agora a leitura vai de página em
// página. E os períodos contam dias inteiros em Brasília, iguais nas
// Estatísticas, na Visão geral e no Percurso.
const { abrir, ok } = require('./harness');

const FUSO = { timeZone: 'America/Sao_Paulo' };
// A meia-noite em Brasília de N dias antes de hoje (calculada aqui, sem as funções do site).
const meiaNoite = (diasAtras) => {
  const hoje = new Date().toLocaleDateString('sv-SE', FUSO);
  return new Date(hoje + 'T00:00:00-03:00').getTime() - diasAtras * 86400000;
};

(async () => {
  const { browser, page } = await abrir({ admin: true });
  const DIA = 86400000, agora = Date.now();
  // 2.500 acessos, um a cada ~48 minutos nos últimos 84 dias; o banco
  // entrega no máximo 1.000 por pedido, como o Supabase.
  const quandos = Array.from({ length: 2500 }, (_, i) => agora - 60000 - Math.floor(i * (84 * DIA - 120000) / 2499));
  const esperado = (de, ate = Infinity) => quandos.filter(t => t >= de && t < ate).length;
  await page.evaluate(async (quandos) => {
    window.__maxLinhas = 1000;
    const c = window.__db.cliques;
    c.splice(0, c.length);
    quandos.forEach((t, i) => c.push({ id: 'p' + String(i).padStart(5, '0'), tipo: 'acesso_site', origem: 'google-pesquisa', created_at: new Date(t).toISOString() }));
    await carregarCliquesDoAdmin();
  }, quandos);

  const lidos = await page.evaluate(() => state.clicksRaw.length);
  ok(lidos === 2500, 'o painel lê os 2.500 eventos, de 1.000 em 1.000 — ' + lidos);
  const n = await page.evaluate(() => ({
    tudo: statsAgregado('all').acessos, d90: statsAgregado('90').acessos, d30: statsAgregado('30').acessos, d7: statsAgregado('7').acessos,
    kpi30: admContagem(['acesso_site'], inicioDoPeriodo('30')), kpiAntes: admContagem(['acesso_site'], inicioDoPeriodo('60'), inicioDoPeriodo('30')),
    semanas: admSerie(['acesso_site'], 'all').valores,
  }));
  ok(n.tudo === 2500, '"Tudo" conta os 2.500 — ' + n.tudo);
  ok(n.d90 === esperado(meiaNoite(89)), '90 dias: todos os do período — ' + n.d90);
  ok(n.d30 === esperado(meiaNoite(29)) && n.d30 > 800, '30 dias: hoje e os 29 dias antes, desde a meia-noite de Brasília — ' + n.d30);
  ok(n.d7 === esperado(meiaNoite(6)), '7 dias: hoje e os 6 dias antes — ' + n.d7);
  ok(n.kpi30 === n.d30, 'a Visão geral e as Estatísticas dão o mesmo número para 30 dias');
  ok(n.kpiAntes === esperado(meiaNoite(59), meiaNoite(29)) && n.kpiAntes > 800, 'a comparação "vs 30 dias antes" conta os 30 dias anteriores inteiros (antes, quase zero) — ' + n.kpiAntes);
  ok(n.semanas.length === 13 && n.semanas.reduce((a, b) => a + b, 0) === 2500 && n.semanas.slice(1).every(v => v > 150) && n.semanas[12] === n.d7, 'em "Tudo", as semanas desde o início têm todos os acessos, e a última é a dos 7 dias — ' + n.semanas.join(','));

  // A fronteira do dia: um minuto antes da meia-noite de 6 dias atrás fica
  // fora dos 7 dias; um minuto depois, dentro.
  const borda = await page.evaluate(async ({ antes, depois }) => {
    const c = window.__db.cliques;
    c.splice(0, c.length);
    c.push({ id: 'b1', tipo: 'busca', detalhe: 'Pinheiros', created_at: new Date(antes).toISOString() });
    c.push({ id: 'b2', tipo: 'busca', detalhe: 'Moema', created_at: new Date(depois).toISOString() });
    await carregarCliquesDoAdmin();
    return { d7: statsAgregado('7').regioes.map(r => r.nome).join(','), d30: statsAgregado('30').buscas };
  }, { antes: meiaNoite(6) - 60000, depois: meiaNoite(6) + 60000 });
  ok(borda.d7 === 'Moema' && borda.d30 === 2, '7 dias começa à meia-noite de Brasília de 6 dias atrás — ' + borda.d7);

  // Percurso: uma visita grava vários passos; hoje, 1.500 passos.
  const percurso = await page.evaluate(async () => {
    const p = window.__db.passos_das_visitas, base = Math.max(Date.now() - 200000, meiaNoiteEmBrasilia(0) + 1);
    p.splice(0, p.length);
    for (let i = 0; i < 1500; i++) p.push({ id: 'ps' + String(i).padStart(5, '0'), visita: 'v' + Math.floor(i / 5), site: 'jogadores', ordem: (i % 5) + 1, tipo: 'tela', tela: '/', detalhe: 'Página inicial', origem: 'google-pesquisa', meio: 'pesquisa', dispositivo: 'Celular', segundos: (i % 5) * 10, created_at: new Date(base + i * 100).toISOString() });
    state.statsPeriodo = '1';
    await carregarPercursos();
    return state.percursos.linhas.length;
  });
  ok(percurso === 1500, 'Percurso de hoje lê os 1.500 passos, não só 1.000 — ' + percurso);

  await browser.close();
})();
