// Um período só para todo o painel (09/12/2026, "eu quero que todas as
// estatísticas siga o tempo que está selecionado, desde de acessos ao
// contatos gerados"): a Visão geral, as Estatísticas, o Percurso e as
// Academias seguem o período escolhido, contam os contatos do mesmo jeito
// e a escolha fica guardada no aparelho.
const { abrir, ok } = require('./harness');

const FUSO = { timeZone: 'America/Sao_Paulo' };
const DIA = 86400000;
const meiaNoite = (diasAtras) => {
  const hoje = new Date().toLocaleDateString('sv-SE', FUSO);
  return new Date(hoje + 'T00:00:00-03:00').getTime() - diasAtras * DIA;
};

(async () => {
  const { browser, page } = await abrir({ admin: true, q: 'admin', w: 1280 });
  const agora = Date.now();
  const hoje = Math.min(agora - 1, Math.max(meiaNoite(0) + 1000, agora - 60000));
  const ontem = Math.min(hoje - DIA, Math.max(meiaNoite(1) + 500, agora - DIA - 60000));
  const em = (dias) => meiaNoite(dias) + 12 * 3600000;
  // Acessos: hoje 3, ontem até esta hora 1, 2 dias atrás 4, 20 dias 5, 60 dias 6, 200 dias 7.
  const eventos = [];
  const pôr = (n, quando, x) => { for (let i = 0; i < n; i++) eventos.push({ ...x, created_at: new Date(quando - i * 1000).toISOString() }); };
  pôr(3, hoje, { tipo: 'acesso_site', origem: 'google-pesquisa' });
  pôr(1, ontem, { tipo: 'acesso_site' });
  pôr(4, em(2), { tipo: 'acesso_site' });
  pôr(5, em(20), { tipo: 'acesso_site' });
  pôr(6, em(60), { tipo: 'acesso_site' });
  pôr(7, em(200), { tipo: 'acesso_site' });
  // Fichas: 2 da a1 e 1 de uma academia que já saiu do Guia, hoje; 3 da a1 há 20 dias.
  pôr(2, hoje, { tipo: 'visualizacao', academia_id: 'a1' });
  pôr(1, hoje, { tipo: 'visualizacao', academia_id: 'saiu-do-guia' });
  pôr(3, em(20), { tipo: 'visualizacao', academia_id: 'a1' });
  // Contatos: WhatsApp da a1 e Instagram da que saiu, hoje; reserva da a1 há 20 dias. Compartilhar conta à parte.
  pôr(1, hoje, { tipo: 'whatsapp', academia_id: 'a1' });
  pôr(1, hoje, { tipo: 'instagram', academia_id: 'saiu-do-guia' });
  pôr(1, em(20), { tipo: 'reserva', academia_id: 'a1' });
  pôr(2, hoje, { tipo: 'compartilhar', academia_id: 'a1' });
  // Percurso: uma visita de hoje (3 passos) e uma de 20 dias atrás (3 passos).
  const passos = [];
  [['v-hoje', hoje], ['v-antiga', em(20)]].forEach(([visita, t]) => {
    for (let i = 0; i < 3; i++) passos.push({ id: visita + i, visita, site: 'jogadores', ordem: i + 1, tipo: 'tela', tela: '/', detalhe: 'Página inicial', origem: 'google-pesquisa', meio: 'pesquisa', dispositivo: 'Celular', segundos: i * 10, created_at: new Date(t - (2 - i) * 100).toISOString() });
  });
  await page.evaluate(async ({ eventos, passos }) => {
    const c = window.__db.cliques; c.splice(0, c.length);
    eventos.forEach((x, i) => c.push({ id: 'e' + String(i).padStart(4, '0'), ...x }));
    const p = window.__db.passos_das_visitas; p.splice(0, p.length);
    passos.forEach(x => p.push(x));
    await carregarCliquesDoAdmin();
    render();
  }, { eventos, passos });

  const esperado = {
    1: { acessos: 3, fichas: 3, contatos: 2 },
    7: { acessos: 8, fichas: 3, contatos: 2 },
    30: { acessos: 13, fichas: 6, contatos: 3 },
    90: { acessos: 19, fichas: 6, contatos: 3 },
    all: { acessos: 26, fichas: 6, contatos: 3 },
  };
  const visaoGeral = () => page.evaluate(() => ({
    titulo: [...document.querySelectorAll('#painel-admin .adm-h2')].map(h => h.innerText).find(t => /^(Hoje|Últimos|Desde)/.test(t)) || '',
    kpis: [...document.querySelectorAll('.adm-kpi .adm-kpi-v')].map(x => Number(x.innerText.replace(/\D/g, ''))),
    deltas: [...document.querySelectorAll('.adm-kpi .adm-delta')].map(x => x.innerText.replace(/\s+/g, ' ')),
    nota: [...document.querySelectorAll('#painel-admin .adm-nota')].map(x => x.innerText).find(t => t.includes('A linha mostra')) || '',
  }));
  const estatisticas = () => page.evaluate(() => {
    const g = document.querySelector('#painel-admin .stats-grid');
    const n = [...g.querySelectorAll('.stat-num')].map(x => x.innerText);
    return { acessos: Number(n[0]), buscas: Number(n[1]), fichas: Number(n[2]), contatos: Number(n[3]), taxa: n[5], texto: g.innerText.replace(/\s+/g, ' ') };
  });

  for (const k of ['1', '7', '30', '90', 'all']) {
    await page.evaluate(() => irAdmin('inicio'));
    await page.waitForTimeout(150);
    await page.click(`#painel-admin [data-stats-per="${k}"]`);
    await page.waitForTimeout(150);
    const vg = await visaoGeral();
    const e = esperado[k];
    const titulo = { 1: 'Hoje', 7: 'Últimos 7 dias', 30: 'Últimos 30 dias', 90: 'Últimos 90 dias', all: 'Desde o início' }[k];
    ok(vg.titulo === titulo, `${titulo}: o título da Visão geral segue o período — ${vg.titulo}`);
    ok(vg.kpis[0] === e.acessos && vg.kpis[2] === e.fichas && vg.kpis[3] === e.contatos,
      `${titulo}: na Visão geral, acessos ${e.acessos}, fichas ${e.fichas} e contatos ${e.contatos} — ${vg.kpis.join(',')}`);
    await page.evaluate(() => irAdmin('estatisticas'));
    await page.waitForTimeout(150);
    const es = await estatisticas();
    ok(es.acessos === vg.kpis[0] && es.buscas === vg.kpis[1] && es.fichas === vg.kpis[2] && es.contatos === vg.kpis[3],
      `${titulo}: as Estatísticas dão os mesmos números da Visão geral — ${[es.acessos, es.buscas, es.fichas, es.contatos].join(',')}`);
    ok(await page.evaluate((k) => document.querySelector(`#painel-admin [data-stats-per="${k}"]`)?.classList.contains('active'), k), `${titulo}: o mesmo botão marcado nas Estatísticas`);
    if (k === '1') {
      ok(vg.deltas[0].includes('200%') && vg.deltas[0].includes('ontem até esta hora'), 'Hoje: compara com ontem até esta hora — ' + vg.deltas[0]);
      ok(vg.nota.includes('hoje, hora a hora') && vg.nota.includes('esta hora'), 'Hoje: a linha vai hora a hora');
      ok(es.texto.includes('Fora 2 compartilhamentos') && es.taxa === '67%', 'compartilhar a ficha conta à parte, fora dos contatos (2 de 3 fichas: 67%) — ' + es.taxa);
      const resumo = await page.evaluate(() => resumoTexto(state.allCourts.find(c => c.id === 'a1'), Object.assign({ whatsapp: 0, site: 0, instagram: 0, reserva: 0, compartilhar: 0, visualizacao: 0 }, statsAgregado(periodoDoPainel()).porAcademia.a1)));
      ok(resumo.includes('Período: hoje') && resumo.includes('Total de contatos (WhatsApp, Instagram, site e reserva): 1') && resumo.includes('Compartilhamentos: 2'), 'o resumo da academia segue o período e conta os contatos do mesmo jeito');
    }
    if (k === '30') {
      ok(vg.nota.includes('os últimos 30 dias, dia a dia'), '30 dias: a linha vai dia a dia');
      const serie = await page.evaluate(() => admSerie(['acesso_site'], '30'));
      ok(serie.valores.length === 30 && serie.valores.reduce((a, b) => a + b, 0) === 13 && serie.valores[29] === 3, 'a linha dos 30 dias soma os mesmos 13 acessos, e o último ponto é hoje');
    }
    if (k === 'all') {
      ok(vg.deltas[0].startsWith('desde '), '"Tudo" mostra desde quando, sem comparação — ' + vg.deltas[0]);
      ok(vg.nota.includes('semana a semana'), '"Tudo": a linha vai semana a semana');
    }
  }

  // A escolha fica guardada no aparelho.
  await page.click('#painel-admin [data-stats-per="7"]');
  await page.waitForTimeout(100);
  ok(await page.evaluate(() => localStorage.getItem('gt-periodo-do-painel') === '"7"' && (state.statsPeriodo = null, periodoDoPainel()) === '7'), 'o período escolhido fica guardado para a próxima vez');

  // Academias: os números e os títulos seguem o período.
  await page.evaluate(() => { state.statsPeriodo = '1'; irAdmin('academias'); });
  await page.waitForTimeout(150);
  const acad = await page.evaluate(() => {
    const cab = document.querySelector('[data-adm-academia="a1"]');
    const t = (p) => cab.querySelector(`span[title^="${p}"]`);
    return { fichas: t('Fichas abertas').innerText.trim(), tFichas: t('Fichas abertas').title, contatos: t('Contatos').innerText.trim(), chips: !!document.querySelector('#painel-admin [data-stats-per="1"].active') };
  });
  ok(acad.fichas === '2' && acad.contatos === '1' && acad.tFichas === 'Fichas abertas hoje' && acad.chips, 'Academias: fichas e contatos de hoje, com o mesmo seletor — ' + JSON.stringify(acad));

  // Percurso: segue o período, sem botões próprios.
  await page.evaluate(() => irAdmin('percursos'));
  await page.waitForTimeout(400);
  let perc = await page.evaluate(() => ({ periodo: state.percursos.periodo, linhas: state.percursos.linhas.length, proprios: document.querySelectorAll('[data-perc-per]').length, chips: document.querySelectorAll('#painel-admin [data-stats-per]').length }));
  ok(perc.periodo === '1' && perc.linhas === 3 && !perc.proprios && perc.chips === 5, 'Percurso de hoje: só a visita de hoje, com o seletor do painel — ' + JSON.stringify(perc));
  await page.click('#painel-admin [data-stats-per="30"]');
  await page.waitForTimeout(400);
  perc = await page.evaluate(() => ({ periodo: state.percursos.periodo, linhas: state.percursos.linhas.length }));
  ok(perc.periodo === '30' && perc.linhas === 6, 'trocar para 30 dias no Percurso lê de novo o banco — ' + JSON.stringify(perc));
  await page.evaluate(() => irAdmin('inicio'));
  await page.waitForTimeout(150);
  await page.click('#painel-admin [data-stats-per="1"]');
  await page.evaluate(() => irAdmin('percursos'));
  await page.waitForTimeout(400);
  perc = await page.evaluate(() => ({ periodo: state.percursos.periodo, linhas: state.percursos.linhas.length }));
  ok(perc.periodo === '1' && perc.linhas === 3, 'o período trocado na Visão geral vale no Percurso ao voltar — ' + JSON.stringify(perc));

  await browser.close();
})();
