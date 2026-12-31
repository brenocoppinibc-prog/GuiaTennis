# GuiaTennis — contexto do projeto

Basta ler este arquivo para continuar. Detalhes antigos ficam em `historico/` (procurar com `grep`, nunca ler
inteiro): `CONTEXTO-completo-ate-17-12-2026.md` (tudo até 17/12: estado por data, regras 290 a 372 por extenso,
anúncios, nota fiscal, Meta, WhatsApp), `CONTEXTO-completo-ate-23-11-2026.md` (regras 156 a 331) e
`CONTEXTO-completo-ate-28-10-2026.md` (regras 1 a 167). "Regra N" nos comentários do código aponta para eles.

**Atualizado em:** 31/12/2026 (troca de chat; contexto compactado em 17/12)

| | |
|---|---|
| Dono | Breno (brenocoppini.bc@gmail.com) |
| Repositório | `brenocoppinibc-prog/GuiaTennis` (público) |
| No ar | guiatennis.com.br (Netlify publica a `main` sozinho) |
| PR aberto | **#25** (`claude/guiatennis-chat-21dez`): SQL `20261228120000_academias_dos_bairros_buscados` (4 em Ribeirão Preto, cidade nova, e 2 em Cotia), os Stories de Natal e o contexto. #24 na `main` em 24/12 (squash `b99e566`) |
| Prévia do PR | https://deploy-preview-<número do PR>--stately-salamander-652f72.netlify.app (banco de teste) |
| Banco de verdade | Supabase `eultezheqwmxyakvgyjy` |
| Banco de teste | Supabase `ohvbengbujdioxdtewsy` (projeto `guiatennis-teste`) |
| Admin | entra com o e-mail `guiatennis1@gmail.com` (`isAdmin` é pelo e-mail) |
| CNPJ | 70.120.796/0001-00, BRENO COPPINI MARINHO LTDA, Rua José de Jesus, 66, 44B, São Paulo, SP, CEP 05630-090 (constantes `CNPJ_DO_GUIA`, `RAZAO_SOCIAL_DO_GUIA`, `ENDERECO_DO_GUIA`); Simples Nacional, CNAE 6319-4/00, serviço 17.25 |
| Contatos | WhatsApp Business (11) 92745-6457 (`WHATSAPP_GUIA`), Instagram @guiatennis, contato@guiatennis.com.br |

## 0. Chat novo: por onde começar

1. `git fetch`; com um PR aberto, começar a branch a partir da branch dele; sem PR aberto, de `origin/main`.
   Juntar vários pedidos num PR só (cada publicação na `main` gasta 15 créditos da Netlify).
2. Acompanhar o PR aberto (inscrição nos eventos do PR).
3. `bash testes/check-js.sh` antes de qualquer outra coisa.
4. Ler a seção 9.

## 1. Como o Breno trabalha (importante)

- Pelo celular, manda print. **Respostas curtas**, em português formal, sem jargão e **sem narrar**: dizer o que
  foi feito e o que depende dele. **Economizar o limite de uso**: ler só o trecho necessário, rodar só os testes
  afetados, sem ferramenta extra sem pedido.
- **Comparar com referências internacionais grandes** (Google, Booking, Airbnb, Instagram, Nubank, Shopify…) nas
  decisões de site, Instagram e marketing, **na conversa**. No site, nenhuma comparação com outros sites.
- **O site sempre vende, para todos** (jogador e academia), sem empurrar e sem enfeite; gatilhos de venda bem
  usados (preço riscado, economia em reais, "Mais escolhido", risco zero), acabamento dos melhores sites e texto
  formal ("Receba…", "Preço regular", "Economize…"; nunca "vira R$", "sai por").
- **Sempre leva à tela e ao campo exatos** (botão, push, link, e-mail). **Sempre facilita e acelera** (sem passo a
  mais, sem teclado à toa; não dizer isso no site).
- **Português formal (regra 252):** "para" (nunca "pra"), "você" sem "te", regência certa, "Ex.:". **Nunca a
  palavra "pôr"** nem as formas dela. Texto novo passa pelo verificador (`testes/gramatica/`).
- **Merge só com "pode subir"** dele, na hora, depois de ver a prévia. **Não lembrar disso no fim das respostas.**
- **Senha e endereço do banco nunca pelo chat** (segredos do GitHub). No código, só chaves públicas.
- **Pesquisa é sempre de quadras de tênis** (21/12): "quadra" para todos é quadra poliesportiva, e isso não entra no
  site; ao procurar academias e quadras públicas, buscar "quadra de tênis" (beach tennis, padel e poliesportiva não
  entram). O texto do site continua "quadras" ("48 quadras" nos quadros de tipo).
- Só coisa certa e legal. Sem mensagem automática no WhatsApp, sem botão em pílula para contato.
- SQL entra sozinho pelo GitHub; contar na conversa o que o SQL novo muda.
- Testa logado como admin (admin e o aparelho dele não gravam estatística; visitante = aba anônima).
- Prints só quando o pedido é visual. Erro simples, dizendo o que fazer; o técnico vai para o `?diagnostico`.
- **Contas de anúncio e redes (Supermetrics):** nada muda (verba, campanha, anúncio, post) sem o Breno aprovar; a
  mudança vai por link de aprovação, que vale ~30 minutos e só ele abre. Nunca publicar nem agendar sem a
  aprovação do conteúdo final e do horário.

## 2. Como entregar cada pedido (checklist)

1. Código no `index.html` (SQL novo em `supabase/migrations/`, seção 5).
2. Texto novo: verificador de gramática e as regras da seção 1.
3. Teste em `testes/<tema>.js`; rodar os afetados; no fim, `bash testes/rodar-todos.sh`. SQL novo: seção nova
   no `testes/banco-emails.py`.
4. Termos e Privacidade quando o pedido toca no que dizem (com a "Última atualização"; `ficha-basica.js` e
   `regras-de-conteudo.js` conferem a data). Chat de ajuda (`CHAT_TEMAS`, `CHAT_DETALHES*`) quando for o caso.
5. **Este arquivo:** trocar o parágrafo da seção 9 (não acumular) e acrescentar uma linha curta na seção 10
   (o detalhe vai na descrição do PR).
6. Descrição do PR curta: uma linha por regra nova, o SQL novo e um passo em "Para testar".
7. Commit em português com as linhas de autoria da sessão; push; conferir o "Banco de dados" (Actions) e a
   prévia. Sem identificador de modelo em commit, PR ou código.
8. Resposta curta ao Breno: o que mudou e o link da prévia.

## 3. O que é e regras que valem sempre

Guia de **quadras e academias de tênis**: a pessoa diz onde está, vê as
academias mais perto, compara preço, estrutura e nota e fala direto com a
academia pelo WhatsApp. O GuiaTennis **não reserva, não cobra taxa e não
fica no meio**. Dois sites no mesmo `index.html`: o dos **jogadores** e o
**GuiaTennis Parceiros** (`/parceiros`, das academias), mais o **painel do
admin** (`/admin`, só o admin vê).

Texto e visual
- Só quadra e academia, **nunca clube**. "Guia" com G maiúsculo. O
  GuiaTennis é **site, não app**.
- **O lugar é "academia"** (18/11/2026: "pode deixar escrito academias no site, mas quando
  for em relação à estrutura da quadra nós chamamos de academia"): "quadra" é a quadra em
  si (piso, coberta, aluguel da quadra) e a quadra pública; não repetir "academias e
  quadras" para o mesmo lugar sem precisar. **"Quadra" fica onde a pessoa procura** ("muita
  gente também procura como quadra"): "Buscar quadra" no menu e no chat, os títulos e textos
  para o Google ("quadras e academias de tênis"), "Aula e quadra de tênis perto de você"
  (regra 298).
- O site **não narra o que faz**; opção pequena não se explica; o
  complexo vai para a Ajuda ("Saiba mais"); dica que facilita fica.
- Sem preço = **"Sob consulta"** + "fale com a academia" (`SEM_PRECO`).
- Botão que desconecta diz **"Sair da conta"**.
- Visual limpo e espaçado: **a fonte do aparelho** no texto e nos títulos
  (`--fonte-texto` e `--fonte-titulo`: San Francisco, Roboto, Segoe UI; regra
  259); o nome "GuiaTennis" no logo é **desenho em Poppins Bold** (`nomeDoLogo()`,
  classe `logo-nome`, regra 260): "Guia" na cor do texto em volta (verde no claro,
  branco no verde) e "Tennis" dourado; nos e-mails, a faixa verde com o nome em imagem (regra
  286); creme, verde e
  dourado (o Breno quer manter essas cores, 13/11); nada abaixo de
  12px, campos com 16px, botões com 48px; sem caixa dentro de caixa. Regra
  nova de visual vai na camada "Acabamento limpo", no fim do `<style>`.
- **Telas novas sem desenho decorativo e sem animação** de entrada ou de
  progresso ("cara de IA"), com a cara do GuiaTennis. Exceção pedida: a
  barra do tempo do aviso rápido (regra 202).
- **Avisos flutuantes (regra 202):** a confirmação rápida (`mostrarPush`:
  troca de academia, comparação, "Conta criada!"…) fica 5 segundos, com a
  barra dourada embaixo; a dica de ajuda ou de venda (`mostrarDica`), o balão
  da conta e o convite das academias chamadas só saem pelo ✕ (ou pelo toque
  no atalho). Nenhum cobre outro (`empilharAvisos`, regra 203).
- Campo vazio não desenha bloco; academia sem foto não mostra nada no
  lugar da foto.
- Filtros e listas sempre na mesma ordem (`naOrdem`, constantes `*_OPTS`).
- Números públicos arredondados para baixo (`numeroRedondo`), totais desde
  o começo.
- O logo é um desenho só (`logoDesenho`, com o nome em Poppins `NOME_DO_LOGO`,
  os dois entre `LOGO-INICIO` e `LOGO-FIM`); as imagens saem dele por
  `divulgacao/gerar-imagens.js` (ícones, imagem de compartilhar, 404, assinatura de
  e-mail, capa do WhatsApp e, na regra 287, os fundos do Instagram, a capa do Facebook e o
  logo deitado em PNG e SVG). Nos e-mails, uma faixa verde no alto com a raquete
  e o nome em imagem (`email-nome.png`, "Guia" branco e "Tennis" dourado, regra 286).
- No celular, janela aberta ocupa a tela toda. O que se digita vai calado
  para o rascunho da aba (sem "Rascunho salvo") e sair com algo não salvo
  pergunta "Sair sem salvar?" (`data-aviso-sair`, `data-rascunho-de`).

Técnica
- **Um arquivo, sem build, sem framework, sem dependência nova e sem IA**
  (o site entende textos por palavras-chave). De fora só Supabase,
  Leaflet/OpenStreetMap, TomTom, Nominatim, Overpass e ViaCEP/awesomeapi
  (nenhuma fonte de letra é baixada).
- Coluna nova no banco **degrada com elegância** (o site funciona com o
  banco antigo: `lerPublico` com a lista de colunas novas, `faltaColunaNova`).
- **TomTom** (regras 360 a 368): mapa, busca de endereço e sugestões com a `TOMTOM_KEY` (cota grátis por mês,
  sem cartão; passando, só recusa). **Nunca guardar no banco o que a TomTom devolve** (cláusula 11.4): o ponto
  gravado vem do OpenStreetMap ou do toque da pessoa. Nunca mostrar a chave no chat.
- Commits, comentários e nomes de função em português.
- **Privacidade:** de uma busca, a estatística guarda só a região (bairro, cidade, os 5
  primeiros números do CEP e o ponto arredondado em ~1 km, regra 336); de cada acesso, origem e aparelho; nunca IP,
  endereço digitado ou identificador do aparelho. Admin não grava nada, nem o
  aparelho em que ele entrou (regra 356, marca só no próprio aparelho).
  Mudou isso, muda a Política de Privacidade.

Produto (o que já foi decidido)
- **Contas:** uma conta só para jogador e Parceiros (o mesmo e-mail e
  senha); e-mail confirmado por código de 6 números; nome e sobrenome em
  **dois campos obrigatórios**; excluir num lado exclui nos dois. **Conta
  nova pelo Parceiros (regra 212):** e-mail novo abre o cadastro normal (a
  tela do site dos jogadores) e o código; depois o Parceiros pede só
  tratamento, cargo e WhatsApp e mostra o pedido da academia. O
  `criar_minha_conta` do banco ficou sem uso no site.
- **Pessoas da academia (regra 180):** pode haver **vários responsáveis
  principais** (podem tudo; o principal torna alguém da equipe principal;
  só o GuiaTennis tira um principal, ou ele mesmo deixa de ser, havendo
  outro). A **equipe** faz só as **funções** que o principal liga em Acessos
  (`academia_vinculos.funcoes`, `posso()` no site e no banco; o que não
  está liberado **não aparece**, regra 213): Editar a
  ficha, Responder avaliações, Promoções e leilão, Pagamentos (quem entra
  começa com as três primeiras). Aba **Pagamentos**: saldo, compra e cada
  compra com quem comprou; a cada compra paga, e-mail aos principais.
  **Acesso por convite (regra 187):** sem senha provisória; o admin
  (painel, "Convidar pelo e-mail") ou o principal (Acessos) convida pelo
  e-mail (`convites_de_acesso`); a pessoa cria a conta com esse e-mail e a
  própria senha e, ao confirmar o e-mail, o gatilho `convites_ao_confirmar`
  liga a academia. O convite conta no limite do plano e pode ser cancelado.
  Na lista de Acessos, o que cada pessoa pode fazer (funções, "Remover",
  "Tornar responsável principal", "Cancelar convite") só aparece ao tocar
  nela (regra 188, `pessoaNaLista`).
  Buscar, ver e chamar não pedem login; depois da segunda academia chamada
  sem conta, o convite para criar conta.
- **Avaliações:** só com conta de e-mail confirmado, **uma por academia,
  editável** (mostra "editada"); aceite "Minha avaliação é verídica e
  segue os Termos de Uso."; qualquer conta denuncia; quem administra a
  academia não avalia ela (o banco garante); a academia responde (uma
  resposta por avaliação, editável, "editada") e pede análise, mas não
  apaga. Conta excluída ou nome suspenso: "Usuário do GuiaTennis".
- **Nome que desrespeita os Termos:** o admin suspende por 15 dias
  (e-mails, lembrete a 3 dias); sem troca, a conta é excluída sozinha.
  Racismo, homofobia, xenofobia e qualquer discriminação não são tolerados.
- **Planos** (todos grátis por enquanto; a academia é avisada antes de
  cobrar): **Básico** (todas as comodidades desde a regra 329, 3 fotos, só WhatsApp, 1 pessoa, o resumo curto no Sobre),
  **Completo** (ficha inteira, 5 fotos, 5 pessoas, promoção na ficha paga
  por semana, **quantos chamaram nos últimos 30 dias**, regra 196), **Premium** (10 pessoas, foto de cada opção do catálogo,
  números da ficha, selo dourado, até 2 "Patrocinado" no topo da busca a
  até 10 km e de novo no lugar delas sem a marcação, primeiro nas
  recomendadas, leilão de promoções por e-mail, a semana da promoção 20%
  menos). Textos das promoções **curtos e resumidos** (`PROMO_*_MAX`,
  `LANCE_MENSAGEM_MAX`): título até 30 letras; detalhes da ficha até 150;
  mensagem do e-mail do leilão até 300, com contador. O plano aparece num lugar só (página Plano); fora dela,
  "Disponível no plano …". Posição paga sempre escrita "Patrocinado"
  (CDC, art. 36). "Melhores avaliadas" seguem só a nota.
- **Quem administra a academia:** academia nova de conta com e-mail
  confirmado entra no ar na hora; academia do Guia sem responsável passa à
  conta na hora (com a declaração); com responsável, o pedido vai a ele;
  "Contestar" vira disputa com código ao WhatsApp antigo da academia (à
  mão pelo admin, em até 1 dia útil, até a Meta liberar o envio
  automático). **O WhatsApp precisa receber o código; senão, não
  finaliza** (regra 186: sem "Sem como receber?" nem documento no site).
- **Veracidade:** o WhatsApp novo da ficha só entra depois do código **e**
  da aprovação do admin; a ficha pública nunca diz "em confirmação" (a
  academia vê "precisa de confirmação"). "Informar um problema" na ficha;
  2 contas dizendo que o WhatsApp não é da academia tiram o botão. A
  academia que avisa que fechou sai do site na hora; "Fechou" guarda como
  cadastro inativo, que pode reabrir.
- **Ficha** (ordem da regra 189): capa (sem os pontinhos), nome no meio,
  destaques, Estrutura, **Sobre** (Premium: o texto da própria academia,
  até 750 letras, sem telefone, link ou preço, `academias.sobre`; Completo: o
  resumo do site com o que dizem as avaliações, até 400, regra 330; Básico: o resumo curto; regra 204), Opções para jogar, **Explore a região**,
  Contato, Avaliações, Outras academias por perto, Horário, Cancelamento,
  Perguntas, e no fim "Confirmada pela academia", "É o responsável?" e
  "Algo errado nesta ficha?"). Fotos só na capa e nos cartões das opções.
  Os cartões das opções ficam **em grade que desce**, dois por linha no
  celular, como os quartos do hoteis.com (três no computador), na ficha e
  na prévia do cadastro; sem rolar para o lado. No alto de "Opções para
  jogar" (regra 189, `escolhaDaFicha`), um **cartão por modalidade**
  (Aulas para adultos, Aulas para crianças, Locação de quadra; só o que a
  academia tem, com o resumo; tocar de novo volta a todas) e, embaixo, os
  **formatos sublinhados** como as abas da ficha (aulas: individual, dupla,
  grupo; locação: avulsa, mensal). A aula avulsa e a mensal **aparecem nos
  cartões** (cada uma com o seu valor), mas **não se escolhem** (regra 190).
  Nenhuma escolha leva a lista vazia; nada fala de quantidade.
  **Catálogo** só com modalidade e valor. No cadastro, a parte
  **Modalidades** (Aulas e/ou Locação de quadra; pelo menos uma, obrigatória
  também na edição; o admin segue só com o nome) abre as partes de cada uma, que só aparecem se escolhidas
  (`passoVisivel`; os índices continuam os de `REG_PASSOS`): **Aulas** (para
  quem: adultos e/ou crianças, as crianças em faixas de idade de 3 a 17
  anos, uma para cada turma, com "Adicionar faixa de idade" > formatos
  individual, dupla, grupo > um cartão por formato com os valores **avulso
  e mensal, os dois por aula** (a mensal é o valor de cada aula no plano;
  regra 190 desfez o "um valor só" da 189; a aula gravada com `cobranca: ""`
  e valor vale como avulsa) e a foto; em branco não entra no catálogo, 0 ou - = "Sob consulta", regra 206) e **Locação** (avulsa e/ou
  mensal, cada uma com o valor e a foto; **as duas por hora**, a mensal é o
  valor de cada hora no plano). Nada no catálogo é "por mês". Cada valor é um número ou um
  intervalo ("150 a 200", gravado "150-200", `precoDoCatalogo`), com centavos
na vírgula ("150,50", regra 213: `numerosDoValor`, `numeroDoPreco`; espaço
sozinho vira "-", "Sob consulta"), numa linha
  com o nome à esquerda; o exemplo fica **só dentro do campo**, em intervalo
  ("ex.: 150 a 200", `EXEMPLOS_DE_VALOR`), nada escrito embaixo. Foto no Premium. Na ficha, as
  aulas das crianças são "Aula infantil …", com a idade, e têm o filtro
  "Crianças". Corte das fotos como o "Cortar" do Instagram.
- **Lista e mapa da busca:** no cartão da lista, o "a partir de" fica em
  cima da modalidade e do preço (regra 191). No mapa (regra 192), os
  **cartões deitados no rodapé, em carrossel**, como trivago, hoteis.com e
  Booking. O cartão (`cartaoDoMapa`, regra 195, no jeito do hoteis.com):
  à esquerda, **uma foto só** ("Patrocinado" em cima dela); à direita,
  nome, endereço, as comodidades com o ✓ da lista (`selos`), a nota, o "a
  partir de" com os preços, "Ver academia" e, logo embaixo, "Falar no
  WhatsApp" (sem diferencial: "tire isso"). Deslizar
  para o lado acende o pino da seguinte, tocar no pino leva ao cartão dela,
  tocar no mapa fecha. Sem o "Como chegar" no mapa (fica na ficha).
- **Acompanhamento do jogador (regra 193):** a conta com o e-mail
  confirmado que chama uma academia pelo WhatsApp (`registrar_chamada`) recebe
  no dia seguinte, das 10h às 21h, o e-mail "Você marcou na …?" (Marquei
  aula, Marquei locação, Ainda não). O link `/?marquei=<chave>&r=…` abre a
  folha `renderMarquei` sem entrar: o dia e a hora e o **WhatsApp opcional**
  com o aceite (por enquanto, só e-mail; o WhatsApp entra quando a Meta
  liberar). O site guarda junto o texto da ficha (endereço, chegada,
  estacionamento, cancelamento e reposição, `instrucoesDoAcompanhamento`; no
  Básico, sem o que a ficha não mostra). Duas horas antes, o e-mail com tudo
  isso, "Como chegar", o WhatsApp da academia e "Tirar o lembrete"; três
  horas depois, "Como foi?" (não sai para quem já avaliou). Minha conta:
  "Seus horários" (com "Não vou mais"), o WhatsApp opcional e o aviso
  "Depois de chamar uma academia…" (começa ligado). Tudo apagado em 60
  dias. Relógio `guiatennis-acompanhamento` a cada 10 minutos
  (`rodar_acompanhamentos`).
- **"Ver no mapa"** da ficha abre o mapa da busca do GuiaTennis já na
  academia (`verNoMapaDoGuia`); o **"Como chegar"** fica no cartão do mapa
  e na localização da ficha, como link direto, sem tela de opções
  (`linkComoChegar`): no Android, "geo:" (o celular pergunta com qual
  aplicativo abrir); no iPhone, o Mapas; no computador, a rota no Google
  Maps numa aba nova.
- **Busca** "bairro, cidade" fica na cidade digitada. Cinco buscas
  seguidas na mesma aba sem abrir ficha nem ir a outra página: aviso "Está
  precisando de ajuda para encontrar as quadras mais perto?", com "Usar minha
  localização" e o chat de ajuda (conta no `sessionStorage`, nunca IP;
  usado ou fechado, não volta na aba). Telas de código com
  uma caixa por número e "Confirmar" só com todas preenchidas.

## 4. Como é feito

- **`index.html`** (~26.700 linhas, ~1,7 MB): HTML, CSS e JS. `render()`
  reescreve `#app` inteiro e chama `attachEvents()`; estado no objeto
  global `state`; `isAdmin`, `contaAcademia` e `jogador` fora dele.
  Rotas com endereços de verdade (`/academia/<nome>-<id>`, `/quadras/…`,
  `/busca?…`, `/comparar`, `/perfil`, `/parceiros/…`, `/admin/…`), lidas
  por `lerLink`/`aplicarLink` e escritas por `syncUrl`.
- **Achar código:** `grep -n "function nome"` (as linhas mudam muito). Os
  blocos novos começam com um comentário `// ---------- … (regra N) ----------`
  e trazem o pedido do Breno entre aspas.
- **O que fica no aparelho:** quase tudo da conta vai para o banco
  (`lerDaConta`/`gravarNaConta`); no navegador, só o que é da aba ou de
  conveniência (vistas recentes, última busca, hora das dicas).
- **Funções da Netlify** (`netlify/functions/`): `onde.mjs` (cidade da
  conexão), `pagamento.mjs` (Mercado Pago e o pagamento de teste da
  prévia), `nota-fiscal.mjs` e `nota-fiscal-relogio.mjs` (a NFS-e pela **NFS-e
  Nacional**, Sefin Nacional, regras 331 e 333; usa o `node-forge` só para abrir o .pfx: a
  única dependência de função), `cnpj.mjs` (Receita, para o "Conferir" do admin),
  `receber-email.mjs` (encaminha os e-mails do domínio, pelo Resend).
- **E-mails** saem do banco pela fila `emails_a_enviar` (Resend, pg_net e
  pg_cron).

## 5. Banco (Supabase)

- **SQL novo** = arquivo `supabase/migrations/AAAAMMDDhhmmss_nome.sql`,
  que pode rodar de novo sem estragar (`if not exists`, `create or
  replace`, `drop … if exists`). `.github/workflows/banco.yml` roda
  `supabase/aplicar.sh`: PR para a `main` → banco de **teste**; merge →
  banco de **verdade**. Depois, `supabase/conferir.sh` testa pela API o que
  o site lê. Resultado: Actions → "Banco de dados".
- **Último SQL:** `20261221170000_quadras_publicas_fora_do_centro` (Parque Ibirapuera e Parque Mundo das Crianças, Jundiaí).
  Antes, `20261221150000_academias_de_cotia` (Saibro 21 - Gueiros Tennis e Academia Santana Tênis). Antes,
  `20261221140000_gdc_e_slice_tennis`. Depois, `20261221160000_quadras_de_cotia_descobertas` (3 e 2 quadras de saibro
  descobertas) (GDC Tennis Center, Taboão da Serra; Slice Tennis, Santana de
  Parnaíba). Antes, `20261221130000_academias_em_volta_de_sp` (pino oficial das Fast Tennis sem ponto; Fast Alphaville, Centro
  Osasco e Lago dos Patos, SM Tênis, Q9 Tennis, Arena TN e Vila do Tennis). Antes, `20261221120000_academias_abc_embu_jundiai` (6 Fast Tennis do ABC e de Jundiaí, Malheiro Tênis São
  Bernardo, Pro Team Tennis, Arena Embu e Vtennisteam). Antes, `20261220120000_ficha_de_teste_das_mensagens` (só na prévia). Antes, `20261218120000_academias_pedidas` (17 Fast Tennis, 3 delas em Campinas, e a B.Sports). A lista completa dos anteriores está em
  `historico/CONTEXTO-completo-ate-17-12-2026.md` (seção 5) e na própria pasta.
- **Coluna nova que o site lê:** `grant select (coluna) … to anon,
  authenticated` (a leitura é liberada coluna por coluna) e a coluna na
  lista de colunas novas do `lerPublico`. Função chamada pelo visitante
  nunca usa `select *` em `academias`/`avaliacoes`. Em função
  `returns table` de plpgsql, usar apelido nas tabelas (o nome da coluna de
  saída vira variável e fica ambíguo).
- **E-mails no SQL:** `por_na_fila(chave, tipo, para, assunto, html,
  texto)` (a chave evita repetir), `email_montado`, `email_p`,
  `html_texto`, `aviso_ao_admin`, `quem_recebe_da_academia`,
  `link_parar_avisos`, `hoje_em_brasilia()`. pg_cron só se a extensão
  existir.
- **Tabelas principais:** `academias` (ficha; `plano`, `status`
  published/pending/fechada, `catalogo`, `politica`, `acesso`, `horario`,
  colunas do WhatsApp a confirmar), `avaliacoes` (`user_id`, `autor_oculto`,
  `editada_em`; `user_id` não é público: a conta lê as dela por
  `minhas_avaliacoes()`), `respostas` (uma por avaliação, `editada_em`),
  `jogadores`, `academia_acessos` e `academia_vinculos` (contas do
  Parceiros e as academias de cada uma), `pedidos_de_acesso`, `cliques`
  (estatísticas; tipo novo entra na trava `cliques_tipo_valido`),
  `passos_das_visitas`, `buscas_salvas`, `promocoes`, `lances` e
  `leilao_config` (leilão), `compras_de_creditos`, `precos_dos_planos`,
  `pedidos_de_plano`, `pedidos_para_sair`, `pedidos_de_reabertura`,
  `codigos_do_whatsapp`, `denuncias_de_avaliacao`, `problemas_na_ficha`,
  `nomes_suspensos`, `contas_excluidas`, `lembretes_de_ficha`,
  `falhas_do_site`, `conversas_de_ajuda`, `emails_a_enviar` e
  `whatsapp_a_enviar`.
- **Segredos do GitHub** (só os nomes): `BANCO_TESTE_URL`,
  `BANCO_REAL_URL` (endereço Session pooler), `RESEND_API_KEY`,
  `SUPABASE_ACCESS_TOKEN`. Na Netlify (ainda por ligar):
  `MERCADOPAGO_ACCESS_TOKEN`, `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`.
  `TOMTOM_KEY` (regra 360): a chave de navegador do mapa da TomTom (conta
  grátis do guiatennis1@gmail.com; cotas por mês: 20 mil buscas e 200 mil quadros).

## 6. Testes

- `bash testes/check-js.sh` (sintaxe do `<script>`): sempre primeiro.
- Navegador: `cd testes && NODE_PATH=$(npm root -g) node <tema>.js`. O
  `harness.js` abre o `index.html` no Chromium com o Supabase trocado pelo
  `mock.js` (sem internet). `abrir({ jogador, jogadorConfirmado, admin,
  academia, avaliacoes, respostas, … })` monta o cenário; `sem*` finge o
  banco antigo. Mudou o banco? Ensinar o mesmo ao `mock.js`.
- **Bateria completa:** `bash testes/rodar-todos.sh` (~15 minutos; em segundo plano). Último
  resultado (17/12/2026, PR #20): **3.194 verificações, nenhuma falha**. Contêiner novo: `npm install` na raiz
  (`leaflet` e `node-forge`) e depois `git checkout package-lock.json`. O `falhas.txt`
  sempre aparece na lista (força erros de propósito).
- **Gramática:** `testes/gramatica/` (LanguageTool pt-BR pelo Maven; o passo a passo no `LEIA.md`).
- **Banco local** para o `testes/banco-emails.py` (**1.110 conferências**, 25/11/2026, regra 333,
  nenhuma falha; o teste roda de novo SQLs antigos, e o
  `20261105130000` recoloca a trava dos cliques de antes: SQL que mexe em
  `cliques_tipo_valido` ou em `numeros_da_academia` é rodado de novo no começo
  da seção dele): Postgres 16 em `/var/lib/postgresql/gt`. Ele cai entre um
  pedido e outro; para subir:
  `D=/var/lib/postgresql/gt; su postgres -c "/usr/lib/postgresql/16/bin/pg_ctl -D $D/data -o '-p 5433 -k $D/sock' -l $D/log start"`.
  Aplicar o SQL novo: `psql postgresql://postgres@127.0.0.1:5433/postgres -f <arquivo>`.
  Rodar: `BANCO_URL=postgresql://postgres@127.0.0.1:5433/postgres python3 testes/banco-emails.py`.
  Contêiner novo sem o banco: montar do zero como diz
  `testes/banco-local-base.sql` e aplicar `supabase/aplicar.sh teste`.
- `testes/banco-acesso.py` precisa do GoTrue; tem 11 falhas antigas
  conhecidas.
- **Prints com a letra de verdade:** `abrir({ fontes: <pasta> })`, com o
  CSS do Google Fonts baixado por `curl` e os `.woff2` anotados em
  `mapa.txt`; sem isso, a letra sai trocada.
- A rede deste ambiente não alcança o Supabase nem o Nominatim (403): a
  produção se confere pelos registros do Actions e pela prévia.

## 7. Publicação

- Vão para o ar: `index.html`, `404.html`, `netlify.toml`, `robots.txt`,
  `sitemap.xml`, os `.png`, `google7b66589ffc303f37.html` e
  `netlify/functions/`. O resto (este arquivo, `historico/`, `testes/`,
  `supabase/`, `divulgacao/`, `SQL-*.sql`, `.github/`) devolve 404 pelo
  `netlify.toml` (sem `force`, então arquivo que existe continua no ar: o "Divulgue seu desempenho"
  usa `/divulgacao/instagram-post-fundo.png` e `instagram-stories-fundo.png`; não colocar `force` na
  regra da `divulgacao`). **Arquivo ou pasta nova na raiz vai para o ar sozinho**:
  se não for do site, ganha uma regra de 404.
- Netlify grátis: 300 créditos por mês, **15 por publicação na `main`**,
  prévia de PR não gasta. O `ignore` do `netlify.toml` pula a publicação
  quando o merge não mexe em arquivo do site. Por isso, juntar mudanças
  num PR só. Não arrastar zip.
- Merge só com "pode subir" (pela ferramenta do GitHub). Depois: conferir a
  execução do "Banco de dados" da `main` e pedir ao Breno para abrir o
  site em aba anônima.

## 8. Armadilhas já pisadas

- `render()` a cada tecla tira o foco: campos gravam no estado em
  `oninput` sem redesenhar. Re-render mata o scroll de pedaços que
  carregam sozinhos: atualizar só o pedaço.
- Logado e visitante não leem `select('*')` em `academias`/`avaliacoes`;
  coluna nova sem `grant select` deixa o site vazio para o visitante (a
  esteira fica vermelha no `conferir.sh`).
- Links e arquivos sempre com caminho absoluto (`/academia/…`): a página
  roda em caminhos.
- Nominatim: uma busca por segundo. Overpass: consulta pequena, 3 espelhos
  em paralelo, tempo curto.
- A biblioteca do Supabase tem **versão fixa** (`supabase-js@2.118.0`, regra
  217): o "@2" sem versão custava um redirecionamento a cada abertura. Subir de
  versão só de propósito, testando na prévia.
- `lat`/`lng` às vezes vêm como texto (`numeroOuNulo`). Localizar academia
  nunca grava o centro da cidade (resultado "grosso" não é gravado).
- `innerText` respeita `text-transform` (testes comparam com o texto da
  tela). Teste que lê opacidade logo depois de mexer pega a transição no
  meio: esperar ~250 ms.
- No `banco-emails.py`, `um()` devolve a última linha da saída: texto com
  quebra de linha precisa de `replace(texto, E'\n', ' ')`; `strip()` come
  espaços nas pontas. Academia de teste tem mais de um responsável.
- Gatilho `before update` reescreve datas: um `update` de correção de
  dados em migração precisa de `alter table … disable trigger` em volta.
- `create or replace function` com outro `returns table` exige `drop`
  antes; `create or replace view` só aceita coluna nova no fim.
- Login do Supabase quebra com token nulo em `auth.users` (gravar `''`).
- Android força modo escuro: `color-scheme: light` no site.
- `pkill -f` com texto do próprio comando mata o terminal.
- O "Banco de dados" do PR às vezes não roda sozinho depois de um push com
  SQL novo (05/11: o da regra 209 não rodou). Conferir em Actions e, se faltar,
  rodar à mão no banco de teste (`banco.yml`, `destino: teste`, na branch do PR).
- O Supabase entrega **no máximo 1.000 linhas por pedido** ("Max rows" da API),
  mesmo com `.limit(20000)`: leitura grande vai por `lerEmPaginas` (regra 354).
- Painel do admin: **um período só** (`periodoDoPainel`, `chipsDoPeriodo`,
  guardado no aparelho). Número novo de estatística usa esse período, e
  contato é sempre `TIPOS_DE_CONTATO` (compartilhar conta à parte) (regra 355).

## 9. Estado atual e pendências (17/12/2026)

**31/12, troca de chat (vale antes do resto desta seção e do parágrafo de 21/12).** O **PR #25** (`claude/guiatennis-chat-21dez`) está aberto, verde, e aguarda o "pode subir": SQL `20261228120000_academias_dos_bairros_buscados` (Strang Tennis Camp, AF Sports, Naufel Tennis e Fast Tennis Nova Aliança Sul em Ribeirão Preto, cidade nova; Top Tênis Granja Viana e Escola Dinho Tennis em Cotia; já no banco de teste), os Stories de Natal (`divulgacao/stories-natal-2026.png`) e este contexto. O chat novo começa a branch a partir da do #25 (`git checkout -B <branch> origin/claude/guiatennis-chat-21dez`) enquanto ele não entrar, e se inscreve no #25. No ar desde 21/12: PR #22, #23 (regra 377, eventos também no conjunto de dados 2140888500153354 da conta 1443) e #24 (regra 378, a busca volta a gravar o bairro e o CEP; o seletor de bairro na página da cidade foi tirado a pedido do Breno). Anúncios: Meta só na conta 1443 (a "Coppini Marinho" pausada), campanha do Reel até 31/12 com Instagram R$ 12/dia e Facebook+Instagram R$ 6/dia; Google com crédito de novo desde 28/12, só a Pesquisa a R$ 5/dia (Performance Max pausada), anúncio com sitelinks, destaques e imagens. Relatório de 21 a 28/12: 889 acessos, 13 contatos (Google Pesquisa 9 em 37 acessos; Meta só Instagram 3 em 36; Facebook e Performance Max nenhum). Pendente com o Breno (nada sem o "sim"): o Meta depois de 31/12 (proposta: R$ 10/dia só no Instagram em janeiro); no computador, na volta (16/01): desativar a "Coppini Marinho", corrigir "COPPNI" e verificar a empresa na Meta, nome e logotipo no Google Ads › Recursos, ligar de novo a aprovação da conta 1443 no Supermetrics (hoje aplica direto: sempre perguntar antes). A partir de ~10/01 o Breno visita academias e manda fotos, preços e WhatsApp para completar as fichas (só 9 de 144 têm foto e preço). Em dúvida para incluir: Nortennis, Zuquim Tênis, Tennis Hill, Polisport, Tennis Ranch, Quadra ETEC, Jacaré Tennis.

**21/12, troca de chat (vale antes do resto desta seção).** O **PR #22** (`claude/guiatennis-chat-novo`) está aberto,
verde, e aguarda o "pode subir": regra 374 (os quadros "Busque pelo tipo de quadra" com a soma das quadras, texto
"48 quadras") e 21 academias e 2 quadras públicas novas em volta de SP (SQL `20261221120000` a `20261221170000`, já no
banco de teste) e, no mesmo PR, o SQL `20261221180000_academias_nas_cidades_do_guia` (Pavão Tennis, WBT Team Competition, Grand Slam SPAC e Tennis Lab; a lista de dúvidas, no comentário do SQL, foi enviada ao Breno para confirmar) e o `20261221190000_md_tennis_e_joao_soares` (as duas confirmadas pelo Breno com prints) e o `20261221200000_md_tennis_unidade_1` (a ficha da Remo Alfonsi vira "MD Tennis Unidade 2"); o `20261221210000_tira_malheiro_tenis` tira a Malheiro Tênis São Bernardo (equipe de professores, não academia: não cadastrar) e o `20261221220000_tira_pro_team_tennis` tira a Pro Team Tennis (fechou). **Regra 375** (no mesmo PR): a cidade escolhida na aba "Academias por cidade" sempre mostra os cartões dela (a regra 270, de não repetir, vale só para a cidade que a inicial escolhe sozinha); teste em `acabamento.js`. **Regra 376**: o nome da academia na barra de pesquisa aparece nas sugestões (até 4, ícone da bola; tocar abre a ficha) e o nome inteiro buscado abre a ficha direto (`sugestoesDeAcademias`, `academiaPeloNome`); teste em `sugestoes-da-busca.js`. SQL `20261221230000_aya_sports` (AYA Sports, Vila Vermelha, pedida pelo Breno) e `20261221240000_mais_academias_em_sp` (Ability Tennis, Sumaré Esportes, Kadima Tênis e Limão Tênis; dúvidas no comentário do SQL, enviadas ao Breno) e `20261221250000_kuadra_gusta_e_limao_repetida` (Kuadra Tennis e Gusta; a "Limão Tênis" sai, porque o banco já tem a "Limão Tennis Club" e a "Limão Tênis Marginal"; Tênis Levi Gomes e Tennis Action ficam de fora). O chat novo começa a branch a partir da do #22 (`git checkout -B <branch>
origin/claude/guiatennis-chat-novo`) enquanto ele não entrar, e se inscreve no #22. Pendente com o Breno (nada sem o
"sim"): incluir o ABC e Campinas na Pesquisa do Google (mesma verba) ou só depois de janeiro; a verba de janeiro
(proposta R$ 300/mês). Google desde 21/12: Pesquisa R$ 9 e PMax R$ 2 por dia até 31/12; troca para o CNPJ feita pelo
Breno. Lembrete agendado para 22/12, 9h: conferir se a Pesquisa passou a ter impressões. Meta: em 21/12 o Breno corrigiu a idade na Meta e aprovou o link: anúncio "Reel 5 motivos" (120261953288760537, `utm_source=meta-reel`) no conjunto 120261756312450537, R$ 15 por dia até 31/12 (os R$ 150), fim da campanha em 01/01; em análise da Meta ao aplicar. Às 19h10 a Meta pausou o anúncio com o mesmo 3858233 (@guiatennis "não qualificado"): sem gasto; o Breno pede a revisão em Qualidade da Conta (business.facebook.com/accountquality) e, liberado, o anúncio volta por link de aprovação.

**PR #20** na `main` em 18/12 (squash `492a2f4`, com o "pode subir"). O PR da branch `claude/guiatennis-chat-novo` traz o contexto compactado e o SQL `20261218120000_academias_pedidas` (18/12: 14 Fast Tennis novas em SP e as 3 de Campinas, pelo site
da rede; a B.Sports Tennis & Fitness; a Arena Ibirapuera ficou de fora (endereço e telefone divergem entre as fontes); o banco de verdade já tinha, pelo admin, as PlayTennis Pompeia, Jardim das Perdizes e Morumbi, a Fast Três
Poderes e Vila Sonia, os Tennis Lounge, o Tennis Court e a Villegas; a Vila Nova Tennis o Breno cadastra
pelo admin). Antes de um SQL de pesquisa, conferir os nomes no banco de verdade (`GET /rest/v1/academias?select=name`).  Os sites da PlayTennis (dados no HTML) e da Fast (`/unidades/<slug>`, com cabeçalho de
navegador; a página traz o pino em dados estruturados, `latitude`/`longitude`) e o Nominatim (uma busca a cada 3 s) abrem no ambiente.

**Mensagens prontas (regra 373, 18/12):** Admin › Mensagens prontas monta o texto de cada academia no tom do Breno
(fichas paradas há 3 meses com o convite ao Parceiros e o selo de Fundadora; o resultado do mês passado, só com ficha
aberta; boas-vindas a quem entrou no Parceiros em 30 dias; desde 20/12, as academias que o GuiaTennis cadastrou há até
30 dias, sem responsável, com a apresentação, o convite ao Parceiros e as vagas de Fundadora), junta as do mesmo WhatsApp (até 8 por mensagem) e abre o
WhatsApp do Breno com o texto (api.whatsapp.com/send: o wa.me trocava os emojis por "?"), para a resposta cair na
mesma conversa. O envio automático de verdade exigiria
a coexistência do (11) 92745-6457 com a API da Meta, modelos aprovados e custo por mensagem: não feito. Textos formais (regra 252: "Poderia conferir", "acesso
gratuito", "Atenciosamente"); o resultado diz "a ficha foi aberta N vezes" (abertura não é pessoa). Na prévia, a ficha
"Academia Teste do GuiaTennis" (SQL `20261220120000_ficha_de_teste_das_mensagens`, só no banco de teste) tem o WhatsApp
do GuiaTennis, 4 meses sem mudar e 12 aberturas e 3 contatos no mês passado. Teste `mensagens-prontas.js` (11);
`painel-admin.js` conta 21 seções.

**Anúncios** (detalhe e histórico no contexto do Supermetrics, tags `plano-de-anuncios`, `verba`, `metas`,
`marketing-semanal`, `historico-semanal`):
- Google Ads 3539986231: R$ 100 por mês (R$ 3,30 por dia): "Performance Max-1" (24441925652) R$ 0,80 com
  `utm_source=google-pmax`; "Pesquisa - Aula de Tênis SP" (24601256799) R$ 2,50 com CPC máximo de R$ 3,50,
  `utm_source=google-pesquisa`. A conta do Google não pede aprovação no Supermetrics: mudar só quando o Breno pedir.
- Meta (22/12, decisão do Breno): **tudo numa conta só, a act_1443579894326047** (em reais: o saldo de R$ 149,99 está nela, e a Meta pede orçamento mínimo de R$ 5,79; o Supermetrics escreve "USD" por engano). Campanha "Tráfego - Reel 5 motivos SP (Facebook e Instagram)" 120251554628690061, conjunto 120251554628800061 (R$ 16/dia até 31/12), anúncio 120251554629150061, **no ar desde 22/12, 9h10** (anúncio aprovado pela Meta, entregando; idade confirmada). 1º dia (até 18h30): 848 impressões, 44 cliques no link, R$ 5,97 (R$ 0,14 por clique). O conjunto de dados 2140888500153354 recebe os eventos do site desde 22/12. A otimização do conjunto não muda depois de publicado (a Meta trava): "Visualizações da página de destino" só num conjunto novo, que zera o aprendizado; decidido manter até 31/12. 26/12 (com o "sim" do Breno): o conjunto atual baixou para R$ 8/dia e entrou o conjunto "SP cidade - 18 a 65 - Instagram" (120251607460650061, anúncio 120251607460800061, `utm_source=meta-reel-ig`), só no Instagram (feed, Stories, Reels, Explorar), otimizado por visualização da página de destino, R$ 8/dia até 31/12 (o promoted_object com o conjunto de dados é recusado nessa otimização: vai sem ele). 28/12 (com o "sim" do Breno, pelo relatório da semana: Google Pesquisa 9 contatos em 37 acessos; Meta só Instagram 3 em 36; Meta Facebook+Instagram 0 em 278; PMax 0 em 285): Instagram R$ 12/dia e Facebook+Instagram R$ 6/dia. Google sem gasto desde a noite de 27/12 (crédito acabou); 28/12, Breno: "muito caro a R$ 11, vamos abaixar": Performance Max pausada e Pesquisa a R$ 5/dia (CPC máximo R$ 3,50), cerca de R$ 95 até 16/01; volta sozinha quando entrar crédito. 28/12 ("o anúncio estava meio feio"): a Pesquisa ganhou 4 sitelinks (Campo Belo, Ipiranga, Morumbi, Santana: /quadras/sao-paulo/<bairro>), 6 frases de destaque, o snippet "Tipos" (aula individual, em grupo, infantil, aluguel de quadra), 2 imagens (og-image.jpg e divulgacao/whatsapp-perfil.png pelo GitHub) e 15 títulos (novos: "Encontre a Academia Ideal", "Mais de 100 Academias em SP", "Aula Experimental Perto", "Tênis no Seu Bairro", "Sem Cadastro e Sem Taxa"). Falta o Breno: nome da empresa e logotipo em Google Ads › Recursos (verificação do anunciante). **Atenção:** no Supermetrics a conta 1443 ficou com aprovação "nenhuma" (a mudança aplica direto): perguntar ao Breno antes de qualquer mudança, sempre. **Regra 378** (PR #24, no ar em 24/12): a busca sem o bairro (o serviço do CEP devolve só a cidade; desde ~10/12 a maioria das buscas gravava "São Paulo, São Paulo") pega o bairro pelo ponto no OpenStreetMap antes de gravar (`semBairro`, `registrarBusca` assíncrona); a página da cidade, aonde os anúncios levam, grava só a cidade. Teste `bairro-da-busca.js`. O "De onde buscaram" junta "Sao Paulo" e "São Paulo"; sem CEP digitado, grava o CEP do ponto (5 primeiros números). O seletor de bairro na página da cidade foi tirado a pedido do Breno (23/12: "não pedi"). **Regra 377** (PR #23, no ar em 22/12): o site manda os eventos também ao conjunto de dados 2140888500153354 (portfólio GuiaTennis, já ligado à 1443), porque o Pixel 2565402353955968 é do portfólio da "Coppini Marinho"; depois da publicação, trocar a otimização da campanha da 1443 para "Visualizações da página de destino" com esse conjunto de dados (link de aprovação). Pendentes dele, no computador: telefone da 1443 (se a Meta ainda pedir), desativar a "Coppini Marinho" (act_1507125546843292, campanha 120261756311940537 pausada em 22/12) e corrigir o nome "BRENO COPPNI" na verificação da empresa.
  Saldo de R$ 150 por Pix (08/12). 18/12: o impulsionamento do Reel "5 motivos" foi aprovado, mas a Meta recusou o
  anúncio: o @guiatennis segue "não qualificado para anúncios" (subcódigo 3858233). Ficaram aplicados só o nome
  "Tráfego - Reel 5 motivos SP (Facebook e Instagram)", o Instagram no conjunto 120261756312450537 e o fim em 25/12;
  sem anúncio ativo, não há gasto. Decisão do Breno (08/12): a Meta só roda com Facebook e Instagram juntos; não
  oferecer só Facebook. Quando o Instagram for liberado, criar de novo o anúncio "Reel 5 motivos" (vídeo
  4626480064282995, `utm_source=meta-reel&utm_medium=paid&utm_campaign=5motivos`) por link de aprovação.
- Supermetrics no plano gratuito (teste vencido em 04/08): poucas consultas por dia, renova às 21h de Brasília.
- Conversão principal no Google: "Chamou uma academia" (toque em "Falar no WhatsApp"); só conta com o "Aceitar"
  dos cookies. Decidir verba pelo Admin › Estatísticas › Percurso (origem `google-*`, `meta-*`).
- Lembrete em 22/12, 9h: impressões da Pesquisa com o lance de R$ 3,50 e a proposta da verba de janeiro (R$ 200,
  só com o "sim").

**Plano de fim de ano** (14/12 a 16/01): o Breno fica fora de SP de 26/12 a 16/01; gráfica depois de 19/01. Metas
semanais: 10 contatos com academias em janeiro; 1 Reel por semana; Stories 3 vezes por semana; mais 3 academias
completas por semana. Os arquivos do banner, das camisetas e dos folhetos ficam guardados (fora do repositório)
até o Breno dizer que estão prontos.

**Ofertas sem resposta (nada sem o "sim"):** (1) a devolução integral encerrar o Premium na hora (`aplicar_estorno`
tira 30 dias do plano mensal; em mês de 31 dias sobra 1 dia, e o teste "plano devolvido por inteiro" do
`banco-emails.py` falha); (2) a lista de links de WhatsApp com texto pronto para as academias sem horário; (3) a
mensagem de venda para as academias com as visitas e os cliques de cada uma (Admin); (4) deixar configuráveis na
aba Planos os itens hoje fixos (selo, Patrocinado, leilão, relatório).

**Pendências do Breno (sem cobrar):** NFS-e Nacional em produção (A1 no site de verdade e Configurar › Ligada ›
Produção; conferir as notas na Contabilizei até o dia 5); verificação da empresa na Meta (não reenviar); Pix
Automático no Mercado Pago (`PIX_AUTOMATICO.real`); a Academia Queiroz Tênis sem número (ele preenche no admin).

**Academias:** 86 no banco de verdade (17/12). Pesquisa só com dados que batem em mais de uma fonte (site da
academia, TotalPass, Wellhub, guias); a TotalPass é a melhor fonte (pino, WhatsApp, Instagram e horário).
Horário: onde as fontes divergem, fica o período em que todas dizem que está aberta. O Instagram não abre no
ambiente; o fasttennis.com.br recusa leitura automática.

**Ambiente do Claude:** GitHub só por `gh api` (REST; `gh pr` não funciona). Merge (só com o "pode subir"):
`gh api -X PUT repos/brenocoppinibc-prog/GuiaTennis/pulls/N/merge -f merge_method=squash -f sha=…`. Disparar o
"Banco de dados": `gh api -X POST …/actions/workflows/banco.yml/dispatches -f ref=<branch> -f 'inputs[destino]=teste'`.
O site real abre em branco no sandbox (o unpkg.com não é liberado): não é defeito. E-mails do banco de teste
pausados (`EMAILS_DO_TESTE: pausados` no `banco.yml`).

## 10. Regras recentes (título de cada uma)

O detalhe de cada regra está em `historico/CONTEXTO-completo-ate-17-12-2026.md`, seção 10 (`grep -n "^- 360 "`).

- 290 (16/11) contatos reais, pagamento e cadastro
- 291 (16/11) a nota com confiança
- 292 (16/11) o logo em pé
- 293 (16/11) os números sem o "1 em cada"
- 294 (17/11) "Também oferece": eventos, ranking e projeto social
- 295 (17/11) o projeto social sem venda
- 296 (17/11) quadras públicas e "Sugerir uma quadra ou academia"
- 297 (17/11) "Você marcou?" mais cedo e sem repetir
- 298 (18/11) o lugar é "academia"; "quadra" onde a pessoa procura
- 299 (19/11) o CNPJ no site, pequeno e só onde a lei pede
- 300 (19/11) razão social e endereço no Parceiros
- 301 (19/11) o cartão dentro do site
- 302 (20/11) prazo na compra, sem esperar para sempre
- 303 (20/11) o motivo do erro do pagamento
- 304 (20/11) vantagem do Pix e o teste com dinheiro de verdade
- 305 (20/11) a vantagem do Pix mais à vista
- 306 (20/11) o rodapé com os dados da empresa, arrumado
- 307 (20/11) o site mais rápido de novo e todo erro no push
- 308 (20/11) a revisão de design
- 309 (21/11) o QR code do Pix no meio
- 310 (21/11) a assinatura do Premium e os gatilhos de venda
- 311 (21/11) a assinatura com o melhor design e o melhor marketing
- 312 (21/11) opinião no chat de ajuda é sugestão
- 313 (21/11) menos informação na compra e nos cartões
- 314 (22/11) a renovação automática no cartão e no Pix Automático
- 315 (22/11) o melhor marketing e design na compra, contatos e português
- 316 (23/11) estornos e pedidos de reembolso
- 317 (23/11) Promover: tudo num pagamento só
- 318 (23/11) a regra de marketing e design nas últimas mudanças
- 319 (23/11) Fundadoras com 15 vagas, metas da semana e "Divulgue a academia"
- 320 (23/11) Fundadoras pela chegada do dono e "Divulgue seu desempenho" numa janela só
- 321 (23/11) a página de cada região para o Google
- 322 (23/11) gramática e marketing em todo o site
- 323 (23/11) revisão visual de todas as telas
- 324 (23/11) os nomes da situação do pagamento
- 325 (23/11) Pagamentos sem lista gigante
- 326 (23/11) as regras nas mudanças 324 e 325
- 327 (23/11) "Também oferece" em partes próprias, sem teclado à toa, Enter avança, "Corrigir" no campo exato, o código…
- 328 (23/11) a revisão na mesma ordem da ficha e a etiqueta do plano (Completo/Premium) no que o plano não mostra
- 329 (24/11) todas as comodidades no Básico (Termos de 24/11)
- 330 (24/11) o resumo do Completo curto e com o que dizem as avaliações
- 331 (25/11) a nota fiscal automática pela Prefeitura de São Paulo (certificado A1 no admin, teste e produção)
- 332 (25/11) "Sugerir uma quadra ou academia" com a cara do GuiaTennis
- 333 (25/11) a nota fiscal automática pela NFS-e Nacional (a Prefeitura respondeu "Erro 1647": CNPJ no CNC emite no…
- 334 (26/11) pré-lançamento: até domingo, 29/11, 18h, o link normal mostra a página do lançamento (refeita para vender,…
- 335 (26/11) a comodidade "Acessibilidade" (`acessibilidade`, ícone `acessivel`, como o grupo do Airbnb e do Booking):…
- 336 (26/11) a busca guarda só a região
- 337 (26/11) Sobre › Compromissos refeito
- 338 (27/11) Promoções (print: "não está fazendo muito sentido, precisamos corrigir para lançar"): com a semana na…
- 339 (27/11) "o tudo preenchido não está funcionando 100%": "Como funciona o estacionamento" (grátis e pago sem…
- 340 (27/11) Promoções como o "Turbinar" do Instagram
- 341 (27/11) "Tudo preenchido" com todas as informações do plano
- 342 (29/11) Promoção na ficha por dia, em pacotes
- 343 (30/11) Falhas do mapa aberto
- 344 (01/12) Aula e locação sem valor no catálogo
- 345 (01/12) Aula sem formato
- 346 (01/12) "Tudo preenchido" detalhe por detalhe
- 347 (01/12) "Para cadastrar"
- 348 (01/12) Repetida só com o nome igual
- 349 (01/12) No admin, obrigatórios só o nome, a localização e o WhatsApp
- 350 (01/12) No admin, uma forma de contato no lugar do WhatsApp
- 351 (01/12) Telefone para ligar
- 352 (01/12) Uma forma de contato obrigatória para todos e o "Telefone para ligar" também no Parceiros e no pedido pelo…
- 353 (03/12) "O que tem por perto" sem falha à toa (print do e-mail da falha 58HMD9: "Nenhum servidor do mapa aberto…
- 354 (08/12) Estatísticas certas em todo período
- 355 (09/12) Um período só para todas as estatísticas
- 356 (10/12) O aparelho do admin fora das estatísticas
- 357 (14/12) A prévia do link guiatennis.com.br/parceiros é das academias
- 358 (14/12) A prévia do link dos jogadores (guiatennis.com.br e todas as páginas, menos /parceiros) no mesmo padrão da…
- 359 (15/12) Os dez testes que falhavam também no `main`
- 360 (15/12) O mapa da TomTom
- 361 (16/12) O que a lei pede com o mapa da TomTom
- 362 (16/12) O ponto no mapa do cadastro pela rua e pelo número escritos, não pelo CEP
- 363 (16/12) A busca do endereço do cadastro sem travar e com a rua certa
- 364 (16/12) A busca de endereço também pela TomTom
- 365 (16/12) O número certo no mapa da ficha
- 366 (16/12) O endereço completo no campo do CEP do cadastro
- 367 (16/12) O mesmo nome em mais de um lugar
- 368 (16/12) A busca pela localização e as sugestões enquanto digita
- 369 (16/12) O "Procurar em" vira ajuda
- 370 (16/12) A lupa no lugar do alvo
- 371 (17/12) A aba Planos do admin
- 372 (17/12) Ficha sem seção vazia
- 374 (21/12) "Busque pelo tipo de quadra" só com a soma das quadras de tênis de cada tipo ("48 quadras de tênis"), academia por academia
- 373 (18/12) Mensagens prontas no admin: academias cadastradas pelo GuiaTennis, fichas paradas, resultado do mês e boas-vindas, com "Abrir no WhatsApp" (wa.me, do número do Breno)

## 11. WhatsApp e mensagem para as academias

- No site, o contato do GuiaTennis aparece só com o nome e o logo pequeno
  ("Chat de ajuda", Instagram, E-mail); o WhatsApp do Breno fica atrás do
  chat de ajuda. Número e e-mail por escrito, só nos Termos e na
  Privacidade. **Sem mensagens automáticas** no WhatsApp Business.
- Mensagem para as academias (pedir horário, preços, cancelamento, como
  chegar, quadras, comodidades e até 5 fotos, oferecendo o QR code da
  ficha): o texto pronto está no histórico, seção 13.
