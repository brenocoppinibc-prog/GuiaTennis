// Ficha básica (academia com dados públicos, ainda não confirmados por ela),
// link do responsável, lista do mapa aberto no painel e textos legais.
const { abrir, ok, irParte, salvarFicha } = require('./harness');

// O que o OpenStreetMap devolveria: uma academia nova, um clube (fica de
// fora pela regra do guia), uma já no guia (perto da a1) e uma repetida.
const MAPA = { elements: [
  { type: 'node', id: 1, lat: -23.55, lon: -46.70, tags: { name: 'Academia Nova de Tênis', sport: 'tennis', 'addr:street': 'Rua Nova', 'addr:housenumber': '10', 'addr:suburb': 'Butantã', 'addr:city': 'São Paulo', phone: '+55 11 3333-4444' } },
  { type: 'way', id: 2, center: { lat: -23.58, lon: -46.64 }, tags: { name: 'Clube Tal Tennis', sport: 'tennis' } },
  { type: 'node', id: 3, lat: -23.5601, lon: -46.6801, tags: { name: 'Quadras Perto da A1', sport: 'tennis' } },
  { type: 'node', id: 4, lat: -23.55, lon: -46.70, tags: { name: 'Academia Nova de Tênis', sport: 'tennis' } },
] };

const abrirFicha = (page, id) => page.evaluate((id) => {
  const c = state.allCourts.find(x => x.id === id);
  state.selected = decorate(c); state.page = 'court'; render();
  return {
    basica: document.querySelector('.ficha-basica')?.innerText || '',
    dono: document.querySelector('.ficha-dono a')?.getAttribute('href') || '',
  };
}, id);

(async () => {
  // Visitante: a2 é ficha básica, a1 (sem o campo) conta como confirmada
  let { browser, page } = await abrir();
  let f = await abrirFicha(page, 'a2');
  ok(f.basica.includes('Ficha básica') && f.basica.includes('não confirmadas pela academia'), 'ficha básica avisa que os dados não foram confirmados — ' + f.basica);
  ok(f.dono === '/parceiros/cadastro?academia=a2', 'link do responsável leva ao GuiaTennis Parceiros, já com a academia — ' + f.dono);
  // O GuiaTennis Parceiros abre na aba dele (05/10/2026), como o trivago
  // Business Studio; a ficha continua nesta aba.
  await page.evaluate(() => { window.__abas = []; window.open = (url, nome) => { window.__abas.push({ url, nome }); return {}; }; });
  await page.click('.ficha-dono a');
  await page.waitForTimeout(200);
  const aba = await page.evaluate(() => ({ ...(window.__abas[0] || {}), pagina: state.page }));
  ok(aba.url === 'http://guia.test/parceiros/cadastro?academia=a2' && aba.nome === 'guiatennis-parceiros' && aba.pagina === 'court', 'o GuiaTennis Parceiros abre na aba dele, já com a academia; a ficha continua nesta — ' + aba.url);
  const { browser: browser2, page: page2 } = await abrir({ q: 'parceiros/cadastro?academia=a2' });
  const acessoPedido = await page2.evaluate(() => ({
    t: document.querySelector('.pc-reivindicar')?.innerText || '',
    email: !!document.getElementById('pc-email'),
    link: location.pathname + location.search,
  }));
  ok(acessoPedido.t.includes('Administrar a ficha da Quadra Locação') && acessoPedido.t.includes('Comece pelo seu e-mail') && acessoPedido.email && acessoPedido.link === '/parceiros/cadastro?academia=a2', 'lá, o responsável começa pelo e-mail, já com a academia — ' + acessoPedido.link);
  await browser2.close();
  f = await abrirFicha(page, 'a1');
  ok(!f.basica && f.dono, 'ficha confirmada não mostra o aviso, mas tem o link do responsável');
  await browser.close();

  // Banco ainda sem a coluna: o site lê sem ela e ninguém vira ficha básica
  ({ browser, page } = await abrir({ semConfirmada: true, q: '?diagnostico' }));
  const n = await page.evaluate(() => state.allCourts.length);
  ok(n === 2, 'banco sem a coluna nova: academias aparecem — ' + n);
  f = await abrirFicha(page, 'a2');
  ok(!f.basica, 'banco sem a coluna nova: nenhuma ficha vira básica');
  await browser.close();

  // Admin: a caixa "confirmadas pela academia" grava a coluna
  ({ browser, page } = await abrir({ admin: true }));
  await page.evaluate(() => { state.selected = decorate(state.allCourts.find(x => x.id === 'a2')); state.page = 'court'; render(); });
  await page.click('.editar-academia');
  await irParte(page, 'revisar');
  const marcada = await page.isChecked('#f-confirmada');
  ok(marcada === false, 'edição carrega a ficha básica desmarcada');
  await page.check('#f-confirmada');
  await salvarFicha(page);
  await page.waitForTimeout(800);
  const up = await page.evaluate(() => window.__ultimoUpdate || {});
  ok(up.confirmada === true, 'marcar "confirmadas pela academia" grava confirmada — ' + up.confirmada);
  await browser.close();

  // Admin: procura por região no mapa aberto, sem clube e sem o que já está no guia.
  // Desde a regra 347 (01/12/2026), na aba "Para cadastrar", com "Cadastrar" já preenchido.
  ({ browser, page } = await abrir({ admin: true, overpass: MAPA }));
  // Sem a faixa "Modo admin" (08/10/2026): o painel abre pelo menu.
  await page.click('#menu-btn');
  await page.click('.menu-drawer [data-menu="painel-admin"]');
  await page.waitForTimeout(200);
  await page.click('#adm-menu-btn');
  await page.click('.adm-nav [data-adm-aba="cadastrar"]');
  await page.waitForTimeout(400);
  let nomes = await page.evaluate(() => [...document.querySelectorAll('.mapa-bloco .pending-name')].map(e => e.innerText.trim()));
  ok(!nomes.length && await page.isVisible('#mapa-regiao') && await page.isVisible('#mapa-cidade'), 'a aba abre sem consultar o mapa, com "Ver a cidade de São Paulo inteira" e o campo da região');
  await page.fill('#mapa-regiao', 'Pinheiros');
  await page.click('#mapa-form button[type=submit]');
  await page.waitForTimeout(1500);
  nomes = await page.evaluate(() => [...document.querySelectorAll('.mapa-bloco .pending-name')].map(e => e.innerText.trim()));
  ok(nomes.length === 2 && nomes.includes('Academia Nova de Tênis') && nomes.includes('Quadras Perto da A1'), 'região mostra cada academia uma vez, sem o clube (desde a regra 348, a de outro nome perto de uma do Guia também) — ' + nomes.join(' | '));
  const itemNova = '[...document.querySelectorAll(".mapa-bloco .pending-item")].find(x => x.innerText.includes("Academia Nova de Tênis"))';
  const acoes = await page.evaluate((sel) => {
    const item = eval(sel);
    return { texto: item.innerText, wa: item.querySelector('a[href^="https://wa.me/"]')?.getAttribute('href') || '' };
  }, itemNova);
  ok(acoes.texto.includes('Rua Nova, 10 - Butantã - São Paulo') && acoes.texto.includes('km'), 'academia do mapa mostra endereço e distância — ' + acoes.texto.split('\n').slice(0, 3).join(' · '));
  ok(acoes.wa.startsWith('https://wa.me/551133334444?text=') && decodeURIComponent(acoes.wa).includes('Quero colocar a Academia Nova de Tênis no Guia'), 'botão de WhatsApp da academia com o convite pronto');
  const credito = await page.evaluate(() => document.querySelector('.mapa-bloco')?.innerText.includes('colaboradores do OpenStreetMap'));
  ok(credito, 'lista do mapa dá o crédito ao OpenStreetMap');
  await page.evaluate((sel) => eval(sel).querySelector('[data-mapa-cadastrar]').click(), itemNova);
  await page.waitForTimeout(800);
  const form = await page.evaluate(() => { const f = window.__form || {}; return { aberto: !!state.showRegister, nome: f.name, rua: f.address, numero: f.numero, bairro: f.bairro, cidade: f.cidade, phone: f.phone, lat: f.__lat, ponto: document.getElementById('reg-ponto-s')?.innerText || '' }; });
  ok(form.aberto && form.nome === 'Academia Nova de Tênis' && form.rua === 'Rua Nova' && form.numero === '10' && form.bairro === 'Butantã' && form.cidade === 'São Paulo' && form.phone === '1133334444' && form.lat === -23.55,
    '"Cadastrar" abre o cadastro com nome, endereço, telefone e o ponto do mapa — ' + JSON.stringify(form));
  ok(form.ponto.startsWith('Ponto do mapa aberto.'), 'o ponto diz que veio do mapa aberto — ' + form.ponto);
  await salvarFicha(page);
  await page.waitForTimeout(1200);
  const nova = await page.evaluate(() => window.__db.academias.find(a => a.name === 'Academia Nova de Tênis'));
  ok(nova && nova.status === 'published' && nova.phone === '1133334444' && nova.lat === -23.55, 'o admin publica a academia do mapa, com o telefone e o ponto — ' + JSON.stringify(nova && { status: nova.status, phone: nova.phone, lat: nova.lat }));
  await page.evaluate(() => { state.showRegister = false; window.__form = null; irAdmin('cadastrar'); });
  await page.waitForTimeout(300);
  nomes = await page.evaluate(() => [...document.querySelectorAll('.mapa-bloco .pending-name')].map(e => e.innerText.trim()));
  const resumo = await page.evaluate(() => document.querySelector('.mapa-resumo')?.innerText || '');
  ok(nomes.join() === 'Quadras Perto da A1' && resumo.includes('1 academia para cadastrar') && resumo.includes('1 do mapa já está no Guia'), 'depois de cadastrar, sai da lista e entra na conta do que já está no Guia — ' + resumo);
  await browser.close();

  // Mapa sem resposta e região que não existe: mensagem clara
  ({ browser, page } = await abrir({ admin: true, q: 'admin/cadastrar' }));
  await page.fill('#mapa-regiao', 'Pinheiros');
  await page.click('#mapa-form button[type=submit]');
  await page.waitForTimeout(1500);
  let aviso = await page.evaluate(() => document.querySelector('.mapa-bloco')?.innerText || '');
  ok(aviso.includes('O mapa aberto está lento agora') && !aviso.includes('Não deu certo'), 'mapa sem resposta: pede para tentar de novo em palavras simples');
  await page.route('**/nominatim.openstreetmap.org/search**', r => r.fulfill({ contentType: 'application/json', body: '[]' }));
  await page.fill('#mapa-regiao', 'Lugar Que Não Existe');
  await page.click('#mapa-form button[type=submit]');
  await page.waitForTimeout(1200);
  aviso = await page.evaluate(() => document.querySelector('.mapa-bloco')?.innerText || '');
  ok(aviso.includes('Não achei essa região') && aviso.includes('Moema, São Paulo'), 'região não encontrada: diz como escrever');
  await browser.close();

  // Academia sem foto: nada no lugar da foto, em nenhum cartão nem na ficha
  ({ browser, page } = await abrir());
  const semFoto = await page.evaluate(() => {
    const vazio = () => document.querySelectorAll('.mini-photo, .rcard-photo, .rcard-nophoto, .hero-empty, .ht-viz-foto, .cmp-add-foto, .cmp-vaga-foto, .map-card-photo').length;
    const home = { lugares: vazio(), texto: document.body.innerText.includes('Foto em breve') };
    state.page = 'search'; render();
    const busca = { lugares: vazio(), cartoes: document.querySelectorAll('.rcard').length };
    state.selected = decorate(state.allCourts.find(x => x.id === 'a1')); state.page = 'court'; render();
    const ficha = { lugares: vazio(), texto: document.body.innerText.includes('Foto em breve'), nome: !!document.querySelector('.court-name') };
    return { home, busca, ficha };
  });
  ok(semFoto.home.lugares === 0 && !semFoto.home.texto, 'página inicial: academia sem foto não mostra área de foto');
  ok(semFoto.busca.lugares === 0 && semFoto.busca.cartoes === 2, 'busca: cartões sem área de foto — ' + semFoto.busca.cartoes + ' cartões');
  ok(semFoto.ficha.lugares === 0 && !semFoto.ficha.texto && semFoto.ficha.nome, 'ficha sem foto começa direto no nome, sem "Foto em breve"');
  await browser.close();

  // Admin publica academia com o nome, a localização e o WhatsApp (regra 349, 01/12/2026: "no admin, não deixe
  // obrigatório, além do nome, WhatsApp, localização"); quem pede pelo site ainda preenche o essencial
  const FORM_VAZIO = { name: "", cep: "", address: "", numero: "", complemento: "", bairro: "", cidade: "", quadras: {}, amenities: [], modalidades: [], priceAula: "", priceLocacao: "", phone: "", instagram: "", site: "", photos: [], politica: {}, acesso: {}, horario: {} };
  ({ browser, page } = await abrir({ admin: true }));
  await page.evaluate((f) => { window.__form = JSON.parse(JSON.stringify(f)); state.showRegister = true; state.registerStatus = 'idle'; render(); }, FORM_VAZIO);
  await irParte(page, 'contato');
  const whats = await page.evaluate(() => document.querySelector('.reg-um-contato')?.innerText || '');
  await irParte(page, 'revisar');
  const formAdmin = await page.evaluate(() => ({
    nota: document.querySelector('#register-overlay .reg-passo').innerText,
    aceite: !!document.getElementById('f-consent'),
  }));
  ok(whats === '* Pelo menos uma forma de contato: WhatsApp, telefone, Instagram, site ou link de reserva.' && !formAdmin.aceite && formAdmin.nota.includes('Só o nome, a localização e uma forma de contato são obrigatórios'), 'formulário do admin: sem aceite; obrigatórios só o nome, a localização e uma forma de contato (regra 350) — ' + whats);
  await irParte(page, 'dados');
  ok(await page.evaluate(() => document.getElementById('register-submit')?.innerText.trim() === 'Revisar e publicar'), 'admin tem o atalho em qualquer parte: "Revisar e publicar"');
  await page.fill('#f-name', 'Academia Só Nome');
  // 14/10/2026: o atalho leva à revisão; só lá publica.
  await page.click('#register-submit');
  await page.waitForTimeout(300);
  ok(await page.evaluate(() => regPassoAtual().passo.id === 'revisar' && !!document.getElementById('reg-previa') && !window.__db.academias.some(a => a.name === 'Academia Só Nome')),
    'o atalho leva à prévia da ficha, sem publicar ainda');
  await salvarFicha(page);
  await page.waitForTimeout(800);
  const cobra = await page.evaluate(() => ({ erro: document.querySelector('.form-error')?.innerText || '', gravou: window.__db.academias.some(a => a.name === 'Academia Só Nome') }));
  ok(!cobra.gravou && cobra.erro.includes('a localização (a rua e a cidade ou o ponto no mapa)') && cobra.erro.includes('uma forma de contato (WhatsApp, telefone, Instagram, site ou link de reserva)') && cobra.erro.split('uma forma de contato').length === 2, 'só com o nome, o admin não publica: falta a localização e uma forma de contato — ' + cobra.erro);
  // Regra 350: a academia que só tem reserva online entra com o link de reserva, sem WhatsApp.
  await page.evaluate(() => { Object.assign(window.__form, { address: 'Rua Nova', cidade: 'São Paulo', reserva: 'https://reservas.exemplo.com.br/academia' }); state.registerStatus = 'idle'; state.regPasso = REG_PASSOS.length - 1; render(); });
  await salvarFicha(page);
  await page.waitForTimeout(1500);
  const soNome = await page.evaluate(() => window.__db.academias.find(a => a.name === 'Academia Só Nome'));
  ok(soNome && soNome.status === 'published' && !soNome.phone && soNome.reserva_link === 'https://reservas.exemplo.com.br/academia', 'com a rua, a cidade e só o link de reserva, o admin publica o resto em branco — ' + JSON.stringify(soNome && { status: soNome.status, phone: soNome.phone, reserva: soNome.reserva_link }));
  await browser.close();
  ({ browser, page } = await abrir());
  await page.evaluate((f) => { saveVisitor({ nome: 'Visitante', contato: '11999999999' }); window.__form = JSON.parse(JSON.stringify(f)); state.showRegister = true; state.registerStatus = 'idle'; render(); }, FORM_VAZIO);
  await page.fill('#f-name', 'Pedido Só Nome');
  ok(await page.evaluate(() => !document.getElementById('register-submit')), 'pedido pelo site: o envio fica na última parte');
  await page.click('#reg-continuar');
  await page.waitForTimeout(200);
  const passo1 = await page.evaluate(() => ({ erro: document.querySelector('.form-error')?.innerText || '', passo: state.regPasso }));
  ok(passo1.passo === 0 && passo1.erro.includes('endereço completo') && !passo1.erro.includes('WhatsApp'), 'Continuar cobra o que falta na parte — ' + passo1.erro);
  await irParte(page, 'revisar');
  await salvarFicha(page);
  await page.waitForTimeout(800);
  const pedido = await page.evaluate(() => ({ erro: document.querySelector('.form-error')?.innerText || '', gravou: window.__db.academias.some(a => a.name === 'Pedido Só Nome'), passo: state.regPasso, falta: (document.getElementById('reg-falta')?.innerText || '').replace(/\s+/g, ' ') }));
  ok(!pedido.gravou && pedido.erro.includes('endereço completo') && pedido.erro.includes('WhatsApp') && pedido.passo === 0, 'pedido pelo site ainda cobra o essencial e volta para a parte que falta — ' + pedido.erro);
  ok(pedido.falta.includes('Nome e endereço*, Modalidades*, Quadras* e Contato*'), 'e diz as partes obrigatórias que faltam (desde 13/10, no lugar da lista embaixo da prévia) — ' + pedido.falta);
  await browser.close();

  // Termos e Privacidade
  ({ browser, page } = await abrir());
  const termos = await page.evaluate(() => TERMS_HTML + PRIVACY_HTML);
  ok(termos.includes('ficha básica') && termos.includes('OpenStreetMap') && termos.includes('É o responsável por esta academia?'), 'Termos explicam a ficha básica, o OpenStreetMap e o pedido de remoção');
  ok(await page.evaluate(() => TERMS_HTML.includes('Última atualização: 29 de novembro de 2026') && PRIVACY_HTML.includes('Última atualização: 29 de novembro de 2026') && !PRIVACY_HTML.includes('usuários do app')), 'a data de cada texto legal acompanha a última mudança dele');
  ok(await page.evaluate(() => TERMS_HTML.includes('Quem avaliou elogia os professores') && TERMS_HTML.includes('sem copiar a avaliação nem o nome')), 'Termos: o "Sobre" pode citar o que é elogiado nas avaliações');
  // Contato do guia em botões com ícone, no menu, no rodapé e no bloco para academias
  const contato = await page.evaluate(() => {
    state.showMenu = true; render();
    return {
      wa: [...document.querySelectorAll('a[href^="https://wa.me/5511927456457"]')].map(a => a.innerText.trim()),
      rodape: [...document.querySelectorAll('.sf-col .contato-link')].map(a => a.innerText.trim() + (a.querySelector('svg') ? '+logo' : '')),
      texto: document.body.innerText,
    };
  });
  // Desde 08/10/2026, "Fale com a gente" no menu abre a folha com os contatos.
  const folhaContato = await page.evaluate(() => {
    state.showMenu = true; render();
    document.querySelector('.menu-drawer [data-menu="contato"]').click();
    const f = document.getElementById('contato-close-overlay');
    const r = { menu: !!document.querySelector('.menu-drawer'), itens: f ? [...f.querySelectorAll('.contato-opcao strong')].map(e => e.innerText) : [], links: f ? [...f.querySelectorAll('.contato-opcao')].map(a => a.getAttribute('href') || (a.hasAttribute('data-abrir-chat') ? 'chat' : '')) : [], texto: f ? f.innerText : '' };
    state.showContato = false; render();
    return r;
  });
  ok(!folhaContato.menu && folhaContato.itens.join() === 'Perguntas frequentes,Chat de ajuda,WhatsApp,Instagram,E-mail' && folhaContato.links[1] === 'chat' && folhaContato.links[2] === 'https://wa.me/5511927456457' && folhaContato.links[4] === 'mailto:contato@guiatennis.com.br',
    'menu › "Fale com a gente" abre a folha com as perguntas (regra 315), o chat de ajuda, o WhatsApp, Instagram e E-mail — ' + folhaContato.itens.join(' | '));
  ok(!folhaContato.texto.includes('92745') && !folhaContato.texto.includes('@'), 'na folha, sem o número, o @ e o e-mail escritos');
  ok(contato.rodape.join() === 'Sobre nós+logo,Instagram+logo,WhatsApp+logo,E-mail+logo', 'rodapé: a coluna GuiaTennis com Sobre nós, Instagram, WhatsApp e E-mail, com o logo pequeno (regra 253) — ' + contato.rodape.join(' | '));
  const iguais = await page.evaluate(() => { const l = [...document.querySelectorAll('.sf-col .contato-link')].map(x => { const c = getComputedStyle(x); return [c.display, c.gap, c.paddingTop, c.fontSize, c.color].join('|'); }); return new Set(l).size === 1 ? l[0] : l.join(' / '); });
  ok(!iguais.includes(' / ') && iguais.startsWith('flex|7px'), 'regra 247: o "Chat de ajuda" com o mesmo jeito dos outros (ícone, espaço, altura e cor) — ' + iguais);
  ok(!contato.wa.some(t => t.includes('Chame o GuiaTennis no WhatsApp')), 'sem o bloco para academias na home (regra 98)');
  ok(!contato.texto.includes('92745-6457') && !contato.texto.includes('guiatennis1@gmail.com') && !contato.texto.includes('@guiatennis'), 'número, e-mail e @ não aparecem escritos na página');
  ok(termos.includes('(11) 92745-6457'), 'Termos e Privacidade têm o WhatsApp');
  await browser.close();
})();
