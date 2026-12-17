// Regra 372 (17/12/2026): "na ficha qnd não tiver a informação preenchida não
// aparecer a seção vazia". O jogador não vê "Opções para jogar" sem valor nem
// promoção, "Cancelamento e reposição" sem a regra (nem as abas delas) e "O que
// tem por perto" sem lugar achado; quem edita vê as duas seções com o aviso.
const { abrir, ok } = require('./harness');

const ROW = { id: '00000000-0000-4000-8000-0000000000aa', name: 'Academia Exemplo Tênis', endereco: 'Rua Exemplo, 100 - Moema, São Paulo', bairro: 'Moema', cidade: 'São Paulo',
  lat: -23.6, lng: -46.66, phone: '(11) 91234-5678', status: 'published', plano: 'basico', pisos: ['saibro'], quadras: { saibro_descoberta: 2 }, amenities: [], photos: [] };

const ficha = (page, mexe) => page.evaluate(({ row, mexe }) => {
  state.allCourts = state.allCourts.filter(x => x.id !== row.id);
  const c = mapRow(row);
  if (mexe === 'aula') c.modalidades = ['aulas_proprias'];
  if (mexe === 'regra') c.politica = { reposicao: 'nao' };
  state.allCourts.push(c);
  if (mexe === 'perto-vazio') state.perto[c.id] = { status: 'ok', itens: [] };
  if (mexe === 'perto-cheio') state.perto[c.id] = { status: 'ok', itens: [{ c: POI_CATS[0].key, n: 'Café da Esquina', km: 0.2, lat: -23.601, lng: -46.661 }] };
  openCourt(c.id);
  const t = (sel) => (document.querySelector(sel)?.innerText || '').replace(/\s+/g, ' ').trim();
  return {
    abas: [...document.querySelectorAll('#ht-tabs button')].map(b => b.innerText.trim()).join('|'),
    opcoes: t('#ht-opcoes'), politica: t('#ht-politica'), local: t('#ht-local'),
    wa: !!document.querySelector('#ht-contato [data-track="whatsapp"]'),
    preencher: document.querySelectorAll('.ht-secao-vazia .editar-academia').length,
  };
}, { row: ROW, mexe });

(async () => {
  let { browser, page } = await abrir({});
  await page.waitForTimeout(600);

  let r = await ficha(page, '');
  ok(!r.opcoes && !r.politica && r.abas === 'Visão geral|Estrutura|Localização|Avaliações|Dúvidas',
    'sem valor nem regra, o jogador não vê "Opções para jogar", "Cancelamento" nem as abas delas — ' + r.abas);
  ok(r.wa, 'o contato pelo WhatsApp continua na ficha');

  r = await ficha(page, 'aula');
  ok(/^Opções para jogar/.test(r.opcoes) && r.abas.includes('Preços') && !r.preencher, 'com a modalidade marcada, "Opções para jogar" volta — ' + r.opcoes.slice(0, 60));

  r = await ficha(page, 'regra');
  ok(/^Cancelamento e reposição/.test(r.politica) && !/ainda não informou/.test(r.politica) && r.abas.includes('Cancelamento'),
    'com a regra preenchida, "Cancelamento e reposição" volta — ' + r.politica.slice(0, 70));

  r = await ficha(page, 'perto-vazio');
  ok(!/O que tem por perto/.test(r.local) && /Como chegar/.test(r.local), 'sem nenhum lugar achado, o jogador não vê "O que tem por perto" — ' + r.local.slice(0, 80));
  r = await ficha(page, 'perto-cheio');
  ok(/O que tem por perto/.test(r.local) && /Café da Esquina/.test(r.local), 'com lugar achado, "O que tem por perto" aparece');
  await browser.close();

  ({ browser, page } = await abrir({ admin: true }));
  await page.waitForTimeout(600);
  r = await ficha(page, 'perto-vazio');
  ok(r.opcoes === 'Opções para jogar Sem os valores, os jogadores não veem esta seção. Preencher agora'
    && r.politica === 'Cancelamento e reposição Sem a regra de cancelamento, os jogadores não veem esta seção. Preencher agora'
    && r.preencher === 2 && r.abas.includes('Preços') && r.abas.includes('Cancelamento'),
    'o admin vê as duas seções vazias, com o aviso e o "Preencher agora" — ' + JSON.stringify([r.opcoes, r.politica]));
  ok(/O que tem por perto/.test(r.local) && /Não achei restaurante/.test(r.local), 'o admin vê o "O que tem por perto" vazio, com o diagnóstico');
  await browser.close();
})();
