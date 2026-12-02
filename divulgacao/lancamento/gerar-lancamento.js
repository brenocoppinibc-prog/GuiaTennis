// Kit de lançamento do novo GuiaTennis no Instagram (domingo, 29/11/2026).
// Pedido do Breno em 25/11/2026: "eu preciso conversar com o meu público [...]
// apresentar o novo site um pouco, apresentar a nossa ideia [...] pra gente ter a
// conexão com o público e assim garantir mais leads". Como os lançamentos do
// Airbnb e do Nubank: primeiro a história (o porquê), depois o produto e, por
// fim, o convite. Mesmo visual dos posts do GuiaTennis (gerar-imagens.js):
// verde, dourado, creme, o nome em Poppins e o texto em Roboto.
//   NODE_PATH=$(npm root -g) node divulgacao/lancamento/gerar-lancamento.js
// Gera os PNGs nesta pasta (1080×1350 nos carrosséis, 1080×1920 nos Stories).
const { chromium } = require('playwright');
const path = require('path');
const { execFileSync } = require('child_process');
const fs = require('fs');
const { rede, NOME_CLARO, nomeSvg, FONTE, logo } = require('../gerar-imagens.js');

const VERDE = '#1F4D3D', DOURADO = '#B8933F', DOURADO_CLARO = '#D8B865', CREME = '#F7F4EC';
const check = (cor) => `<svg width="44" height="44" viewBox="0 0 24 24" style="flex:none;margin-top:4px"><circle cx="12" cy="12" r="11" fill="${cor}"/><path d="M7 12.5l3.2 3.2L17 9" fill="none" stroke="${cor === DOURADO ? CREME : VERDE}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const ponto = (cor) => `<div style="flex:none;width:20px;height:20px;border-radius:50%;background:${cor};margin:20px 12px 0"></div>`;
const numero = (n, cor, fundo) => `<div style="flex:none;width:64px;height:64px;border-radius:50%;background:${fundo};color:${cor};display:flex;align-items:center;justify-content:center;font-size:34px;font-weight:700">${n}</div>`;

// ---------- Peças da interface do site (os nomes reais dos botões e filtros) ----------
const painel = (miolo, claro) => `<div style="margin-top:54px;padding:40px;border-radius:28px;background:${claro ? '#FFFFFF' : 'rgba(247,244,236,.07)'};border:2px solid ${claro ? 'rgba(31,77,61,.12)' : 'rgba(216,184,101,.28)'}">${miolo}</div>`;
const lupa = (cor) => `<svg width="38" height="38" viewBox="0 0 24 24" fill="none" stroke="${cor}" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>`;
const mira = (cor) => `<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="${cor}" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2.4" fill="${cor}"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>`;
const UI = {
  busca: (claro) => painel(`
    <div style="display:flex;align-items:center;gap:22px;padding:28px 30px;border-radius:20px;background:${CREME};border:2px solid rgba(31,77,61,.2)">${lupa(VERDE)}<span style="font-size:40px;font-weight:500;color:${VERDE}">Moema, São Paulo</span><span style="width:3px;height:44px;background:${DOURADO}"></span></div>
    <div style="display:flex;align-items:center;gap:16px;margin-top:28px;font-size:34px;font-weight:700;color:${claro ? VERDE : DOURADO_CLARO}">${mira(claro ? VERDE : DOURADO_CLARO)} Usar minha localização</div>`, claro),
  filtros: (claro) => painel(`<div style="display:flex;flex-wrap:wrap;gap:18px">${[['Aulas', 1], ['Locação', 0], ['Coberta', 1], ['Saibro', 0], ['Rápida', 0], ['Aberto agora', 0], ['Quadras públicas', 0]].map(([n, on]) => `
    <span style="padding:16px 28px;border-radius:999px;font-size:32px;font-weight:600;${on ? `background:${claro ? VERDE : DOURADO_CLARO};color:${claro ? CREME : VERDE}` : `border:2px solid ${claro ? 'rgba(31,77,61,.35)' : 'rgba(247,244,236,.4)'};color:${claro ? VERDE : CREME}`}">${n}</span>`).join('')}</div>
    <div style="margin-top:30px;font-size:30px;font-weight:500;opacity:.8">Ordenar: <b>Mais perto</b> · Mais bem avaliadas · Menor preço</div>`, claro),
  ficha: (claro) => painel(['Opções para jogar, com os preços', 'Estrutura: piso, cobertura e comodidades', 'Avaliações de quem joga', 'Horário e como chegar'].map((x, i) => `
    <div style="display:flex;align-items:center;gap:22px;padding:${i ? '24px' : '0'} 0 24px;${i < 3 ? `border-bottom:2px solid ${claro ? 'rgba(31,77,61,.1)' : 'rgba(247,244,236,.12)'}` : 'padding-bottom:0'}">
      <span style="flex:none;width:18px;height:18px;border-radius:50%;background:${claro ? DOURADO : DOURADO_CLARO}"></span><span style="font-size:36px;font-weight:500">${x}</span></div>`).join(''), claro),
  whatsapp: (claro) => painel(`
    <div style="display:flex;align-items:center;justify-content:center;gap:20px;padding:30px;border-radius:20px;background:#1F7A4D;color:#FFFFFF;font-size:40px;font-weight:700">
      <svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.4 8.4 0 0 1-12.4 7.4L3 20.5l1.6-5.4A8.4 8.4 0 1 1 21 11.5z"/></svg>Falar no WhatsApp</div>
    <div style="margin-top:26px;text-align:center;font-size:30px;font-weight:500;opacity:.8">A conversa é diretamente com a academia</div>`, claro),
  varias: (claro) => painel(`
    <div style="font-size:38px;font-weight:700">Peça o preço a várias academias de uma vez</div>
    <div style="margin-top:18px;font-size:32px;font-weight:500;opacity:.85">Uma mensagem pronta para cada uma; você envia pelo WhatsApp.</div>`, claro),
};

// Um cartão do carrossel. tom "verde" (fundo da marca) ou "creme" (o creme do site).
function slide({ tom = 'verde', eyebrow = '', titulo = '', texto = '', itens = [], numerados = false, pontos = false, ui = '', rodape = '', quadra = 0, pagina = '', grande = false }) {
  const claro = tom === 'creme';
  const cor = claro ? VERDE : CREME, destaque = claro ? DOURADO : DOURADO_CLARO;
  const lista = itens.length ? `<div style="display:flex;flex-direction:column;gap:34px;margin-top:54px">${itens.map((t, i) => `
      <div style="display:flex;gap:26px;align-items:flex-start;text-align:left">
        ${numerados ? numero(i + 1, claro ? CREME : VERDE, claro ? VERDE : DOURADO_CLARO) : pontos ? ponto(claro ? DOURADO : DOURADO_CLARO) : check(claro ? DOURADO : DOURADO_CLARO)}
        <div style="font-size:40px;line-height:1.32;font-weight:500">${t}</div>
      </div>`).join('')}</div>` : '';
  const miolo = `
  <div style="position:absolute;left:80px;top:78px">${claro ? nomeSvg(44, VERDE, DOURADO) : NOME_CLARO(44)}</div>
  ${pagina ? `<div style="position:absolute;right:80px;top:84px;font-size:28px;font-weight:500;opacity:.7;color:${cor}">${pagina}</div>` : ''}
  <div style="position:absolute;left:80px;right:80px;top:${grande ? 300 : 250}px;color:${cor}">
    ${eyebrow ? `<div style="font-size:30px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:${destaque};margin-bottom:34px">${eyebrow}</div>` : ''}
    <h1 style="margin:0;font-size:${grande ? 86 : 66}px;line-height:1.1;font-weight:700;letter-spacing:-.5px">${titulo}</h1>
    ${texto ? `<p style="margin:40px 0 0;font-size:${grande ? 44 : 40}px;line-height:1.38;font-weight:500;color:${grande ? destaque : cor};opacity:${grande ? 1 : .92}">${texto}</p>` : ''}
    ${lista}
    ${ui ? UI[ui](claro) : ''}
  </div>
  ${rodape ? `<div style="position:absolute;left:80px;right:80px;bottom:150px;font-size:36px;font-weight:700;color:${destaque}">${rodape}</div>` : ''}
  <div class="pe" style="left:80px;bottom:70px;font-size:28px;color:${cor}">guiatennis.com.br</div>
  <div class="pe" style="right:80px;bottom:70px;font-size:28px;color:${cor}">@guiatennis</div>`;
  const html = rede(1080, 1350, miolo, quadra);
  return claro ? html.replace(/background:linear-gradient[^;]*;/, `background:${CREME};`) : html;
}
// Um Stories: o texto no meio de cima e o espaço de baixo livre para a figurinha
// (contagem regressiva, enquete, caixa de perguntas ou link).
function stories({ eyebrow = '', titulo = '', texto = '' }) {
  return rede(1080, 1920, `
  <div class="linha" style="top:220px">${NOME_CLARO(70)}</div>
  <div style="position:absolute;left:90px;right:90px;top:460px;text-align:center;color:${CREME}">
    ${eyebrow ? `<div style="font-size:34px;font-weight:700;letter-spacing:3px;text-transform:uppercase;color:${DOURADO_CLARO};margin-bottom:40px">${eyebrow}</div>` : ''}
    <h1 style="margin:0;font-size:88px;line-height:1.1;font-weight:700;letter-spacing:-.5px">${titulo}</h1>
    ${texto ? `<p style="margin:44px 0 0;font-size:46px;line-height:1.35;font-weight:500;color:${DOURADO_CLARO}">${texto}</p>` : ''}
  </div>
  <div class="linha" style="bottom:150px;font-size:38px;font-weight:500;opacity:.92">@guiatennis</div>`, 700);
}

// Stories curto (29/11/2026: "use a regra de marketing e venda" e depois "muita informação, deixe com menos
// cara de IA"): uma frase grande, alinhada à esquerda, como um aviso escrito por gente. A urgência é a hora
// (verdadeira) e o único pedido é a figurinha de contagem regressiva, que já traz o botão "Lembrar".
function storiesCurto({ grande, linha }) {
  return rede(1080, 1920, `
  <div style="position:absolute;left:96px;top:230px">${NOME_CLARO(54)}</div>
  <div style="position:absolute;left:96px;right:96px;top:520px;color:${CREME}">
    <h1 style="margin:0;font-size:190px;line-height:.98;font-weight:700;letter-spacing:-4px">${grande}</h1>
    <p style="margin:48px 0 0;font-size:64px;line-height:1.2;font-weight:500;color:${DOURADO_CLARO}">${linha}</p>
  </div>`, 700);
}
const historiasCurtas = {
  // Domingo, 11h, com a mesma figurinha de contagem regressiva de quinta (aviso às 18h para quem tocar).
  'stories-6-domingo-e-hoje.png': { grande: 'Hoje,<br>às 18h.', linha: 'O novo GuiaTennis chega.' },
  // Domingo, 18h, com a figurinha de link para guiatennis.com.br (no mesmo estilo do Stories da manhã).
  'stories-4-domingo-no-ar.png': { grande: 'Chegou.', linha: 'O novo GuiaTennis está no ar.' },
};

// ---------- Os textos (regra de marketing de 22/11/2026 e pedido de 26/11/2026: "a melhor
// estratégia para o Instagram de marketing, como aquela regra de gatilhos para venda [...]
// a gente precisa conversar com o público, trabalhamos com brasileiros e precisamos vender
// o site também"). Gatilhos só verdadeiros: a dor real de quem joga em São Paulo (preço
// escondido, trânsito, chuva), risco zero (grátis, sem cadastro, sem taxa), escassez real
// (as 15 vagas de Fundadora, contadas no site), novidade, curiosidade e reciprocidade
// (conteúdo útil para salvar). Prova social só com o que existe (academias marcadas,
// comentários e avaliações reais); nenhum número inventado.
// ---------- Carrossel 1 (quinta): o passo a passo ----------
const passoAPasso = [
  { grande: true, quadra: 560, eyebrow: 'Salve este post', titulo: 'Pare de mandar mensagem para 10 academias só para saber o preço.', texto: 'Veja como encontrar aula de tênis perto de você em 1 minuto.', rodape: 'Deslize ›' },
  { tom: 'creme', ui: 'busca', eyebrow: 'Passo 1', titulo: 'Diga onde você está.', texto: 'Em guiatennis.com.br, digite o bairro ou o CEP, ou toque em "Usar minha localização". Perto de casa ou do trabalho: menos trânsito, mais quadra.' },
  { ui: 'filtros', eyebrow: 'Passo 2', titulo: 'Filtre do seu jeito.', texto: 'Aula ou locação, piso, quadra coberta para os dias de chuva, preço e horário.' },
  { tom: 'creme', ui: 'ficha', eyebrow: 'Passo 3', titulo: 'Veja tudo antes de chamar.', texto: 'Na ficha de cada academia:' },
  { ui: 'whatsapp', eyebrow: 'Passo 4', titulo: 'Chame direto no WhatsApp.', texto: 'Sem intermediário e sem taxa: você combina o horário e o valor com a academia.' },
  { tom: 'creme', ui: 'varias', eyebrow: 'Dica de quem economiza', titulo: 'Compare antes de decidir.', texto: 'Na lista da busca, peça o preço a várias academias de uma vez e escolha com calma.' },
  { grande: true, quadra: 560, eyebrow: 'Grátis · sem cadastro · sem taxa', titulo: 'Teste agora: guiatennis.com.br', texto: 'Mande este post para quem joga com você.', rodape: 'O link está na bio' },
];
// ---------- Carrossel 2 (domingo): o lançamento ----------
const lancamento = [
  { grande: true, quadra: 560, eyebrow: 'Chegou', titulo: 'O novo GuiaTennis está no ar.', texto: 'Aula e quadra de tênis perto de você, em um só lugar.', rodape: 'Deslize e veja o que mudou ›' },
  { tom: 'creme', eyebrow: 'Busque', titulo: 'Pelo seu bairro.', texto: 'Digite o bairro ou o CEP, ou use a sua localização. As academias mais perto aparecem primeiro, na lista ou no mapa.' },
  { eyebrow: 'Compare', titulo: 'Sem surpresa na hora de pagar.', itens: [
    'Preço das aulas e da locação de quadra.',
    'Piso e se a quadra é coberta.',
    'Estacionamento, vestiário e outras comodidades.',
    'Aulas para adultos e para crianças.'] },
  { tom: 'creme', eyebrow: 'Confie', titulo: 'Veja o que dizem os jogadores.', texto: 'Só contas com e-mail confirmado avaliam, uma vez por academia. A academia pode responder, mas não pode apagar.' },
  { eyebrow: 'Choveu?', titulo: 'Filtre as quadras cobertas.', texto: 'E use "Aberto agora" para achar onde jogar hoje.' },
  { tom: 'creme', eyebrow: 'Chame', titulo: 'Direto no WhatsApp, sem taxa.', texto: 'Você combina tudo com a academia. O GuiaTennis não fica no meio e não cobra nada de quem joga.' },
  { grande: true, quadra: 560, eyebrow: 'Grátis · sem cadastro · sem taxa', titulo: 'Experimente agora.', texto: 'Comente o seu bairro: respondemos com as academias de lá.', rodape: 'guiatennis.com.br · link na bio' },
];
// ---------- Carrossel 3 (segunda): para as academias ----------
const academias = [
  { grande: true, quadra: 560, eyebrow: 'Para donos de academia de tênis', titulo: 'Os alunos procuram aula no celular. A sua academia aparece?', texto: 'No GuiaTennis, ela aparece para quem procura no bairro, e de graça.', rodape: 'Deslize ›' },
  { tom: 'creme', eyebrow: 'Quem chega já está decidido', titulo: 'O jogador chama pronto para marcar.', texto: 'Ele vê o preço, a estrutura e as avaliações antes. A conversa no WhatsApp já começa pelo horário.' },
  { eyebrow: 'GuiaTennis Parceiros, grátis', titulo: 'Tudo da academia em um só lugar.', itens: [
    'Preços, horários e todas as comodidades na ficha.',
    'Fotos da academia.',
    'Resposta pública a cada avaliação.',
    'QR code da ficha para a recepção.'], rodape: 'Nos planos Completo e Premium: mais fotos, Instagram e site e quantos chamaram' },
  { tom: 'creme', eyebrow: 'Sem risco', titulo: 'Sem comissão por aluno.', texto: 'O jogador chama direto no WhatsApp da academia. E o Premium pode ser testado por 1 mês grátis.' },
  { eyebrow: 'Só 15 vagas', titulo: 'Selo "Fundadora do GuiaTennis", para sempre.', texto: 'Para os 15 primeiros donos de academia a chegar ao GuiaTennis. Veja no site quantas vagas restam.' },
  { grande: true, quadra: 560, eyebrow: 'guiatennis.com.br/parceiros', titulo: 'Garanta a vaga da sua academia.', texto: 'Cadastre a academia ou assuma a ficha que já está no Guia.', rodape: 'Marque a academia em que você joga' },
];
// ---------- Carrossel 4 (semana que vem): funções que facilitam ----------
const funcoes = [
  { grande: true, quadra: 560, eyebrow: 'Salve para não esquecer', titulo: '5 funções do GuiaTennis que facilitam a sua vida.', texto: 'A 3ª é para quem vai viajar.', rodape: 'Deslize ›' },
  { tom: 'creme', eyebrow: '1 · Comparar academias', titulo: 'Lado a lado.', texto: 'Escolha algumas academias e veja preço, estrutura e nota uma ao lado da outra.' },
  { eyebrow: '2 · Favoritas', titulo: 'Guarde as de que você gostou.', texto: 'Toque no coração da ficha e encontre as academias depois, no menu, em "Favoritas".' },
  { tom: 'creme', eyebrow: '3 · Vou viajar', titulo: 'A raquete vai junto.', texto: 'Informe a cidade e o lugar em que você vai ficar e veja as quadras mais perto de lá.' },
  { eyebrow: '4 · Quadras públicas', titulo: 'Jogar sem pagar.', texto: 'Use o filtro "Quadras públicas" para encontrar as quadras gratuitas em parques e praças.' },
  { tom: 'creme', eyebrow: '5 · Sugerir', titulo: 'Falta alguma quadra?', texto: 'Toque em "Sugerir uma quadra ou academia", no fim da busca ou no menu. A equipe do GuiaTennis confere e coloca no site.' },
  { grande: true, quadra: 560, eyebrow: 'Responda nos comentários', titulo: 'Qual delas você vai usar primeiro?', texto: 'Comente só o número: 1, 2, 3, 4 ou 5.', rodape: 'guiatennis.com.br · link na bio' },
];
// ---------- Carrossel 5 (02/12/2026): "Quer jogar tênis, mas não sabe onde?" ----------
// Pedido do Breno: "você quer jogar tênis, mas não sabe onde? O GuiaTennis te ajuda com isso" (no post, "ajuda
// você", sem o "te") e, na revisão, "o Instagram não divulga tanto posts que são derivados da IA". Por isso, com
// cara de feito por gente: a capa com uma foto de verdade (a quadra de saibro da MesqTenis, ficha autorizada nos
// Termos, seção 5), as telas reais do site num celular (as de /lancamento, tiradas do site no ar) em vez de
// desenhos, uma ideia por cartão e pouco texto, como os carrosséis do Airbnb e do Nubank.
const imagem = (arq) => `data:image/jpeg;base64,${fs.readFileSync(path.join(__dirname, '..', '..', arq)).toString('base64')}`;
function capaComFoto({ titulo, texto, rodape, foto, credito }) {
  return rede(1080, 1350, `
  <div style="position:absolute;left:0;right:0;top:0;height:860px;background:url(${imagem(foto)}) center/cover"></div>
  <div style="position:absolute;left:0;right:0;top:0;height:862px;background:linear-gradient(180deg,rgba(18,42,34,.6) 0%,rgba(18,42,34,0) 26%,rgba(18,42,34,0) 52%,#1B4436 100%)"></div>
  <div style="position:absolute;left:80px;top:78px">${NOME_CLARO(44)}</div>
  ${credito ? `<div style="position:absolute;right:80px;top:84px;font-size:24px;font-weight:500;color:${CREME};opacity:.85">${credito}</div>` : ''}
  <div style="position:absolute;left:80px;right:80px;top:700px;color:${CREME}">
    <h1 style="margin:0;font-size:92px;line-height:1.05;font-weight:700;letter-spacing:-1px">${titulo}</h1>
    <p style="margin:34px 0 0;font-size:44px;line-height:1.3;font-weight:500;color:${DOURADO_CLARO}">${texto}</p>
  </div>
  <div style="position:absolute;left:80px;bottom:70px;font-size:34px;font-weight:700;color:${DOURADO_CLARO}">${rodape}</div>
  <div class="pe" style="right:80px;bottom:72px;font-size:28px;color:${CREME}">@guiatennis</div>`, 0);
}
// A tela de verdade num celular que sobe do pé do cartão.
function slideComTela({ tom = 'verde', titulo, texto = '', tela, pagina }) {
  const claro = tom === 'creme';
  const cor = claro ? VERDE : CREME;
  const html = rede(1080, 1350, `
  <div style="position:absolute;left:80px;top:78px">${claro ? nomeSvg(44, VERDE, DOURADO) : NOME_CLARO(44)}</div>
  <div style="position:absolute;right:80px;top:84px;font-size:28px;font-weight:500;opacity:.7;color:${cor}">${pagina}</div>
  <div style="position:absolute;left:80px;right:80px;top:200px;color:${cor}">
    <h1 style="margin:0;font-size:68px;line-height:1.08;font-weight:700;letter-spacing:-.5px">${titulo}</h1>
    ${texto ? `<p style="margin:22px 0 0;font-size:38px;line-height:1.3;font-weight:500;opacity:.9">${texto}</p>` : ''}
  </div>
  <div style="position:absolute;left:50%;transform:translateX(-50%);top:${texto ? 520 : 450}px;width:560px;height:1000px;border-radius:64px;background:#101412;padding:16px;box-sizing:border-box;box-shadow:0 30px 70px rgba(0,0,0,${claro ? '.22' : '.45'})">
    <div style="width:100%;height:100%;border-radius:50px;overflow:hidden;background:#FFFFFF"><img src="${imagem(tela)}" style="width:100%;display:block"></div>
  </div>`, 0);
  return claro ? html.replace(/background:linear-gradient[^;]*;/, `background:${CREME};`) : html;
}
// Uma frase grande, alinhada à esquerda, como um recado escrito por gente (o estilo do Stories de 29/11).
function slideFrase({ tom = 'creme', grande, linha, pagina, rodape = '' }) {
  const claro = tom === 'creme';
  const cor = claro ? VERDE : CREME;
  const html = rede(1080, 1350, `
  <div style="position:absolute;left:80px;top:78px">${claro ? nomeSvg(44, VERDE, DOURADO) : NOME_CLARO(44)}</div>
  <div style="position:absolute;right:80px;top:84px;font-size:28px;font-weight:500;opacity:.7;color:${cor}">${pagina}</div>
  <div style="position:absolute;left:80px;right:80px;top:300px;color:${cor}">
    <h1 style="margin:0;font-size:96px;line-height:1.04;font-weight:700;letter-spacing:-1.5px">${grande}</h1>
    <p style="margin:46px 0 0;font-size:46px;line-height:1.3;font-weight:500;color:${claro ? DOURADO : DOURADO_CLARO}">${linha}</p>
  </div>
  ${rodape ? `<div style="position:absolute;left:80px;right:80px;bottom:150px;font-size:36px;font-weight:700;color:${claro ? DOURADO : DOURADO_CLARO}">${rodape}</div>` : ''}
  <div class="pe" style="left:80px;bottom:70px;font-size:28px;color:${cor}">guiatennis.com.br</div>
  <div class="pe" style="right:80px;bottom:70px;font-size:28px;color:${cor}">@guiatennis</div>`, claro ? 0 : 560);
  return claro ? html.replace(/background:linear-gradient[^;]*;/, `background:${CREME};`) : html;
}
const ondeJogar = [
  () => capaComFoto({ foto: 'divulgacao/lancamento/foto-quadra-capa.jpg', credito: 'Foto: MesqTenis', titulo: 'Quer jogar tênis, mas não sabe onde?', texto: 'O GuiaTennis ajuda você a encontrar.', rodape: 'Deslize ›' }),
  (p) => slideFrase({ pagina: p, grande: 'Mensagem para cinco academias só para saber o preço?', linha: 'No GuiaTennis, o preço aparece antes de você chamar.' }),
  (p) => slideComTela({ pagina: p, titulo: 'Busque pelo bairro.', texto: 'E filtre o que importa: coberta, estacionamento, aberto agora.', tela: 'lancamento/filtros.jpg' }),
  (p) => slideComTela({ tom: 'creme', pagina: p, titulo: 'Veja a quadra antes de ir.', texto: 'Fotos, piso, cobertura e o endereço.', tela: 'lancamento/ficha.jpg' }),
  (p) => slideComTela({ pagina: p, titulo: 'Compare o preço e chame no WhatsApp.', tela: 'lancamento/ficha-opcoes.jpg' }),
  (p) => slideFrase({ tom: 'verde', pagina: p, grande: 'Encontre a sua quadra hoje.', linha: 'Grátis, sem cadastro e sem taxa. Comente o seu bairro: respondemos com as academias de lá.', rodape: 'guiatennis.com.br · link na bio' }),
];
// ---------- Stories ----------
const historias = {
  'stories-1-quinta-contagem.png': { eyebrow: 'Domingo, 18h', titulo: 'Algo novo para quem joga tênis em São Paulo.', texto: 'Toque em "Lembrar" para não perder.' },
  'stories-2-quinta-enquete.png': { eyebrow: 'Responda', titulo: 'O que mais atrapalha na hora de achar aula de tênis?' },
  'stories-3-sexta-perguntas.png': { eyebrow: 'Queremos ouvir você', titulo: 'Em que bairro você joga?', texto: 'Respondemos com as academias de lá.' },
  'stories-5-segunda-academias.png': { eyebrow: 'Só 15 vagas', titulo: 'Selo "Fundadora do GuiaTennis".', texto: 'Para os 15 primeiros donos de academia a chegar.' },
};

// ---------- Destaques do perfil (26/11/2026: "quais capas eu coloco nos destaques e o que
// colocar?"): a capa é um Stories de 1080×1920 e o Instagram mostra só o círculo do meio;
// fundo verde e o ícone dourado no centro, sem texto (o nome vai embaixo do círculo).
const tracoDourado = (d, extra = '') => `<svg width="420" height="420" viewBox="0 0 24 24" fill="none" stroke="${DOURADO_CLARO}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">${d}${extra}</svg>`;
const ICONES = {
  'destaque-1-como-usar.png': tracoDourado('<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/>'),
  'destaque-2-bairros.png': tracoDourado('<path d="M12 21.5s-7-6.3-7-11.7a7 7 0 0 1 14 0c0 5.4-7 11.7-7 11.7z"/><circle cx="12" cy="9.8" r="2.6"/>'),
  'destaque-3-duvidas.png': tracoDourado('<circle cx="12" cy="12" r="9.5"/><path d="M9.4 9.3a2.7 2.7 0 1 1 3.9 2.4c-.8.4-1.3 1-1.3 1.8v.6"/><circle cx="12" cy="17.2" r=".6" fill="' + DOURADO_CLARO + '"/>'),
  'destaque-4-academias.png': tracoDourado('<rect x="5" y="3" width="14" height="18" rx="1.2"/><path d="M9 7h1.5M13.5 7H15M9 10.5h1.5M13.5 10.5H15M9 14h1.5M13.5 14H15M10.5 21v-3h3v3"/>'),
  'destaque-5-novidades.png': tracoDourado('<path d="M11 3.5l1.7 4.8 4.8 1.7-4.8 1.7L11 16.5l-1.7-4.8L4.5 10l4.8-1.7z"/><path d="M18 14.5l.8 2.2 2.2.8-2.2.8-.8 2.2-.8-2.2-2.2-.8 2.2-.8z"/>'),
  'destaque-6-o-guia.png': logo(1080, { quadrado: true }),
};
const capaDeDestaque = (icone) => rede(1080, 1920, `<div style="position:absolute;left:0;right:0;top:0;bottom:0;display:flex;align-items:center;justify-content:center">${icone}</div>`, 0);
// ---------- Stories de "Dúvidas" (o destaque com as perguntas de sempre) ----------
const duvidas = {
  'duvidas-1-gratis.png': { eyebrow: 'Dúvidas', titulo: 'O GuiaTennis é grátis?', texto: 'Sim. Para quem joga, buscar, comparar e chamar a academia é grátis.' },
  'duvidas-2-cadastro.png': { eyebrow: 'Dúvidas', titulo: 'Preciso criar uma conta?', texto: 'Não para buscar e chamar. A conta, também grátis, serve para avaliar as academias e salvar as buscas.' },
  'duvidas-3-taxa.png': { eyebrow: 'Dúvidas', titulo: 'O GuiaTennis cobra taxa ou fica no meio?', texto: 'Não. Você combina o horário e o valor direto com a academia, pelo WhatsApp.' },
  'duvidas-4-avaliacoes.png': { eyebrow: 'Dúvidas', titulo: 'As avaliações são de verdade?', texto: 'Só contas com e-mail confirmado avaliam, uma vez por academia. A academia responde, mas não apaga.' },
  'duvidas-5-academia.png': { eyebrow: 'Dúvidas', titulo: 'Tenho uma academia. Como entro?', texto: 'Em guiatennis.com.br/parceiros: cadastre a academia ou assuma a ficha que já está no Guia. É grátis.' },
};

(async () => {
  const browser = await chromium.launch();
  const lista = [];
  const carrossel = (nome, cartoes) => cartoes.forEach((c, i) => lista.push([`${nome}-${i + 1}.png`, slide({ ...c, pagina: `${i + 1}/${cartoes.length}` }), 1080, 1350]));
  carrossel('carrossel-1-quinta-passo-a-passo', passoAPasso);
  carrossel('carrossel-2-domingo-lancamento', lancamento);
  carrossel('carrossel-3-segunda-academias', academias);
  carrossel('carrossel-4-semana-que-vem-funcoes', funcoes);
  ondeJogar.forEach((fazer, i) => lista.push([`carrossel-5-onde-jogar-${i + 1}.png`, fazer(`${i + 1}/${ondeJogar.length}`), 1080, 1350]));
  Object.entries(historias).forEach(([nome, s]) => lista.push([nome, stories(s), 1080, 1920]));
  Object.entries(historiasCurtas).forEach(([nome, s]) => lista.push([nome, storiesCurto(s), 1080, 1920]));
  Object.entries(ICONES).forEach(([nome, icone]) => lista.push([nome, capaDeDestaque(icone), 1080, 1920]));
  Object.entries(duvidas).forEach(([nome, s]) => lista.push([nome, stories(s), 1080, 1920]));
  const so = process.argv.slice(2);
  for (const [nome, html, w, h] of lista) {
    if (so.length && !so.some(x => nome.includes(x))) continue;
    const page = await browser.newPage({ viewport: { width: w, height: h } });
    await page.route(/fonts\.(googleapis|gstatic)\.com/, async route => {
      const url = route.request().url();
      const corpo = execFileSync('curl', ['-sS', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36', url]);
      await route.fulfill({ body: corpo, contentType: url.includes('googleapis') ? 'text/css' : 'font/woff2' });
    });
    await page.setContent(html.replace(FONTE, FONTE.replace('wght@500;700', 'wght@400;500;700')), { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    if (!(await page.evaluate(() => document.fonts.check("700 40px 'Roboto'")))) console.warn('ATENÇÃO: a fonte Roboto não carregou em', nome);
    await page.screenshot({ path: path.join(__dirname, nome) });
    await page.close();
    console.log('gerada', nome);
  }
  await browser.close();
})();
