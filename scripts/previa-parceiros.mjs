// A prévia do GuiaTennis Parceiros (regra 357, 14/12/2026: "eu quero que a
// prévia e a escrita que aparece embaixo ao enviar guiatennis.com.br/parceiros
// seja sobre os parceiros"). O WhatsApp, o Facebook, o LinkedIn e o Google não
// rodam o JavaScript do site: leem o título, a descrição e a imagem do HTML
// que chega. Como o Booking para parceiros e o iFood para restaurantes, o
// endereço das academias tem prévia própria: o montar.mjs grava o
// parceiros.html (o mesmo site, com estes textos e a og-parceiros.jpg) e o
// netlify.toml entrega esse arquivo em /parceiros e /parceiros/*.
export const PARCEIROS = {
  titulo: "GuiaTennis Parceiros — mais jogadores para a sua academia de tênis",
  descricao: "Cadastre grátis a sua academia de tênis: apareça para quem procura aula e quadra na região e receba o contato direto no WhatsApp, sem comissão.",
  url: "https://guiatennis.com.br/parceiros",
  imagem: "/og-parceiros.jpg",
  alt: "GuiaTennis Parceiros: mais jogadores para a sua academia de tênis. Cadastro grátis, contato direto no WhatsApp e sem comissão.",
};

function esc(t) {
  return String(t).replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);
}

// O endereço da imagem tem de ser completo. No ar, é o guiatennis.com.br; na
// prévia de teste da Netlify, o endereço da própria prévia (a imagem só chega
// ao guiatennis.com.br depois de publicar): assim a foto aparece no WhatsApp
// também no teste.
export function siteDaImagem(env = process.env) {
  return env.CONTEXT && env.CONTEXT !== "production" && env.DEPLOY_PRIME_URL
    ? String(env.DEPLOY_PRIME_URL).replace(/\/+$/, "")
    : "https://guiatennis.com.br";
}

// Cada troca tem de achar a sua etiqueta: se o index.html mudar e uma delas
// sumir, a montagem para (e a Netlify mantém o site anterior no ar), em vez
// de publicar a prévia dos jogadores no endereço das academias.
export function paginaDosParceiros(html, site = "https://guiatennis.com.br") {
  const p = { ...PARCEIROS, imagem: site + PARCEIROS.imagem };
  const trocas = [
    [/<title>[^<]*<\/title>/, `<title>${esc(p.titulo)}</title>`],
    [/<meta name="description" content="[^"]*">/, `<meta name="description" content="${esc(p.descricao)}">`],
    [/<link rel="canonical" href="[^"]*"/, `<link rel="canonical" href="${p.url}"`],
    [/<meta property="og:title" content="[^"]*">/, `<meta property="og:title" content="${esc(p.titulo)}">`],
    [/<meta property="og:description" content="[^"]*">/, `<meta property="og:description" content="${esc(p.descricao)}">`],
    [/<meta property="og:image" content="[^"]*">/, `<meta property="og:image" content="${p.imagem}">`],
    [/<meta property="og:image:type" content="[^"]*">/, `<meta property="og:image:type" content="image/jpeg">`],
    [/<meta property="og:image:alt" content="[^"]*">/, `<meta property="og:image:alt" content="${esc(p.alt)}">`],
    [/<meta property="og:url" content="[^"]*">/, `<meta property="og:url" content="${p.url}">`],
    [/<meta name="twitter:title" content="[^"]*">/, `<meta name="twitter:title" content="${esc(p.titulo)}">`],
    [/<meta name="twitter:description" content="[^"]*">/, `<meta name="twitter:description" content="${esc(p.descricao)}">`],
    [/<meta name="twitter:image" content="[^"]*">/, `<meta name="twitter:image" content="${p.imagem}">`],
  ];
  for (const [re, novo] of trocas) {
    if (!re.test(html)) throw new Error(`Prévia dos parceiros: não achei ${re} no index.html.`);
    html = html.replace(re, novo);
  }
  return html;
}
