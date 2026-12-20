// Mensagens prontas no admin (regra 373, 18/12/2026: "faz o botão para eu só clicar e ja ir"): o texto de cada
// academia, aberto no WhatsApp do Breno.
const { abrir, ok } = require('./harness');
const velho = new Date(Date.now() - 200 * 86400000).toISOString();
const agora = new Date().toISOString();
// Um dia do mês passado, ao meio-dia de Brasília.
const d = new Date(Date.now() - 3 * 3600 * 1000);
const mesPassado = new Date(Date.UTC(d.getUTCMonth() === 0 ? d.getUTCFullYear() - 1 : d.getUTCFullYear(), (d.getUTCMonth() + 11) % 12, 10, 15)).toISOString();
const ac = (id, nome, phone, extra = {}) => ({ id, name: nome, address: 'Rua A', numero: '1', bairro: 'Moema', cidade: 'São Paulo', status: 'published', phone, created_at: velho, dados_atualizados_em: velho, photos: [], quadras: {}, pisos: [], cobertura: [], lat: -23.6, lng: -46.66, ...extra });

(async () => {
  const { browser, page } = await abrir({ admin: true, q: 'admin', w: 1280 });
  await page.evaluate(({ velho, agora, mesPassado, A }) => {
    const db = window.__db;
    db.academias.push(...A);
    db.academia_acessos.push({ user_id: 'u-lu', usuario: 'lu@x.com', email: 'lu@x.com', nome_responsavel: 'Luana Prado', whatsapp: '11977776666', created_at: agora, dados_completos_em: agora });
    db.academia_vinculos.push({ user_id: 'u-lu', academia_id: 'm4', papel: 'principal' });
    db.cliques.push({ tipo: 'visualizacao', academia_id: 'm1', created_at: mesPassado }, { tipo: 'visualizacao', academia_id: 'm1', created_at: mesPassado }, { tipo: 'whatsapp', academia_id: 'm1', created_at: mesPassado }, { tipo: 'visualizacao', academia_id: 'm4', created_at: mesPassado });
  }, { velho, agora, mesPassado, A: [ac('m1', 'Arena Um', '(11) 98888-7777'), ac('m2', 'Arena Dois', '11 98888-7777'), ac('m3', 'Arena Três', '+55 11 98888-7777'), ac('m4', 'Quadra da Lu', '(11) 3333-4444', { dados_atualizados_em: agora }), ac('m5', 'Arena Nova', '(11) 95555-4444', { created_at: agora, dados_atualizados_em: agora, confirmada: false })] });
  await page.evaluate(async () => { await loadEverything(); irAdmin('mensagens'); });
  await page.waitForTimeout(300);
  const t = await page.evaluate(() => ({ h1: document.querySelector('.adm-h1')?.innerText, nav: !!document.querySelector('.adm-nav [data-adm-aba="mensagens"]'), cartoes: [...document.querySelectorAll('.msg-pronta')].map(c => ({ titulo: c.querySelector('.pending-name').innerText, texto: c.querySelector('pre').textContent, link: c.querySelector('a.msg-abrir').href })) }));
  ok(t.nav && t.h1 === 'Mensagens prontas', 'a seção Mensagens prontas no menu do admin');
  const parada = t.cartoes.find(c => c.texto.includes('não são atualizadas desde'));
  ok(parada && parada.titulo.includes('Arena Um') && parada.titulo.includes('Arena Três'), 'as três academias do mesmo número numa mensagem só: ' + (parada && parada.titulo));
  ok(parada && parada.texto.startsWith('Olá! Aqui é o Breno, do GuiaTennis 🎾') && parada.texto.includes('As fichas das suas três academias') && parada.texto.includes('administra as três com o mesmo acesso') && parada.texto.endsWith('Obrigado!'), 'o texto no tom do Breno, adaptado para três academias');
  ok(parada && parada.texto.includes('guiatennis.com.br/parceiros/cadastro?academia=') && !/pra |pôr/.test(parada.texto), 'cada academia com o link do Parceiros; "para", nunca "pra"');
  ok(parada && parada.link.startsWith('https://api.whatsapp.com/send?phone=5511988887777&text=') && decodeURIComponent(parada.link.split('text=')[1]) === parada.texto, 'o botão abre o WhatsApp do número da academia com o texto escrito');
  const resultado = t.cartoes.find(c => c.texto.includes('Segue o resumo de'));
  ok(resultado && resultado.texto.includes('Arena Um: a ficha foi aberta 2 vezes e a academia recebeu 1 contato pelo site.'), 'o resultado do mês passado, com plural certo');
  const lu = t.cartoes.find(c => c.texto.includes('Obrigado por entrar no GuiaTennis Parceiros'));
  ok(lu && lu.texto.startsWith('Olá, Luana!') && lu.texto.includes('com a Quadra da Lu') && lu.link.includes('phone=5511977776666'), 'as boas-vindas a quem entrou, no WhatsApp da conta');
  const resLu = t.cartoes.find(c => c.texto.includes('Quadra da Lu: a ficha foi aberta 1 vez.'));
  ok(resLu && resLu.link.includes('phone=5511977776666') && resLu.texto.includes('Os números de cada dia estão disponíveis no GuiaTennis Parceiros'), 'academia com responsável: o resultado vai ao WhatsApp dele, sem o convite');
  const nova = t.cartoes.find(c => c.texto.includes('A Arena Nova agora está no GuiaTennis'));
  ok(nova && nova.titulo === 'Arena Nova' && nova.texto.includes('A Arena Nova agora está no GuiaTennis') && nova.texto.includes('Poderia conferir se o endereço, o horário e os preços estão corretos?') && nova.link.includes('phone=5511955554444'), 'a academia cadastrada pelo GuiaTennis há pouco recebe a apresentação e o convite');
  ok(!t.cartoes.some(c => c.texto.includes('agora está no GuiaTennis') && c.texto.includes('Quadra da Lu')), 'a academia com responsável não entra nas cadastradas');
  await page.evaluate(() => { const a = document.querySelector('a.msg-abrir'); a.removeAttribute('target'); a.addEventListener('click', e => e.preventDefault()); a.click(); });
  await page.waitForTimeout(600);
  ok(await page.evaluate(() => document.querySelector('.msg-pronta').classList.contains('msg-aberta') && document.querySelector('.msg-pronta').innerText.includes('aberta no WhatsApp em')), 'depois de aberta, a mensagem mostra quando foi');
  await browser.close();
})();
