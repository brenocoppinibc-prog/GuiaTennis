// Monta o site para publicar (regra 229, "deixe o site mais rápido"), como
// fazem o Google, o Booking e o Airbnb: o código sai do HTML para um arquivo
// próprio, compactado (sem os comentários e com nomes curtos) e com um nome
// que muda a cada versão (app.<hash>.js). O celular guarda esse arquivo e, na
// próxima visita, nem baixa nem recompila; o HTML fica pequeno e aparece
// antes. O CSS sai sem os comentários. A fonte continua sendo o index.html:
// os testes e as mudanças seguem nele; só a Netlify roda isto.
//   node scripts/montar.mjs   → pasta _site (a que a Netlify publica)
import { createHash } from "node:crypto";
import { cpSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { minify } from "terser";
import { paginaDosParceiros, siteDaImagem } from "./previa-parceiros.mjs";

const RAIZ = new URL("..", import.meta.url).pathname;
const SAIDA = join(RAIZ, "_site");
const FORA = new Set([".git", ".github", "node_modules", "_site", "scripts", "testes", "historico", "package.json", "package-lock.json"]);

rmSync(SAIDA, { recursive: true, force: true });
mkdirSync(SAIDA);
for (const nome of readdirSync(RAIZ)) {
  if (!FORA.has(nome) && nome !== "index.html") cpSync(join(RAIZ, nome), join(SAIDA, nome), { recursive: true });
}

let html = readFileSync(join(RAIZ, "index.html"), "utf8");

// A chave do mapa da TomTom (regra 360): TOMTOM_KEY nas variáveis da Netlify.
// É uma chave de navegador (aparece no código do site); passando dos 50 mil
// quadros grátis do dia, a TomTom só recusa. Sem ela, o mapa segue no
// OpenStreetMap.
const MARCA_DA_CHAVE = 'const CHAVE_DO_MAPA = window.__chaveDoMapa || "";';
if (!html.includes(MARCA_DA_CHAVE)) throw new Error("Não achei a chave do mapa no index.html.");
html = html.replace(MARCA_DA_CHAVE, `const CHAVE_DO_MAPA = ${JSON.stringify((process.env.TOMTOM_KEY || "").trim())};`);

// O <script> principal (o maior sem src nem type) vira app.<hash>.js, no mesmo
// lugar da página: roda na mesma ordem de antes.
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)];
const principal = scripts.reduce((a, b) => (b[1].length > a[1].length ? b : a));
const { code } = await minify(principal[1], {
  ecma: 2020, module: false, toplevel: false,
  compress: { passes: 1, keep_fargs: true },
  mangle: { keep_fnames: true },
  keep_fnames: true, keep_classnames: true,
  format: { comments: false },
});
if (!code || code.length < 100000) throw new Error("O código compactado ficou pequeno demais: algo deu errado.");
const hash = createHash("sha256").update(code).digest("hex").slice(0, 12);
writeFileSync(join(SAIDA, `app.${hash}.js`), code);
html = html.slice(0, principal.index) + `<script src="/app.${hash}.js"></script>` + html.slice(principal.index + principal[0].length);

// CSS sem comentários e sem espaços sobrando (sem mexer nos seletores).
html = html.replace(/<style>([\s\S]*?)<\/style>/g, (_, css) => "<style>" + css
  .replace(/\/\*[\s\S]*?\*\//g, "")
  .replace(/\s+/g, " ")
  .replace(/\s*([{};])\s*/g, "$1")
  .trim() + "</style>");

// Comentários do HTML (fora dos scripts, que já saíram).
html = html.replace(/<!--(?!\[if)[\s\S]*?-->/g, "");

// Na prévia de teste, a imagem do link dos jogadores vem da própria prévia
// (regra 358), como a das academias.
html = html.replaceAll("https://guiatennis.com.br/og-image.jpg", siteDaImagem() + "/og-image.jpg");
writeFileSync(join(SAIDA, "index.html"), html);
// O mesmo site com a prévia das academias (regra 357): o netlify.toml entrega
// este arquivo em /parceiros e /parceiros/*.
writeFileSync(join(SAIDA, "parceiros.html"), paginaDosParceiros(html, siteDaImagem()));
console.log(`Site montado: index.html ${Math.round(html.length / 1024)} KB, app.${hash}.js ${Math.round(code.length / 1024)} KB.`);
