# GuiaTennis — contexto do projeto

Versão enxuta (23/11/2026). Basta ler este arquivo para continuar o
trabalho. O texto completo até 23/11/2026 (com o detalhe das regras 156 a 331) está em
`historico/CONTEXTO-completo-ate-23-11-2026.md`; o anterior (regras 1 a 167, resumos de cada chat,
todas as seções), em `historico/CONTEXTO-completo-ate-28-10-2026.md`;
a descrição completa do PR #5 (seções 1 a 73, passos 1 a 99), em
`historico/PR5-descricao-completa-ate-28-10-2026.md`. **Não ler os históricos
inteiros:** procurar com `grep` só quando precisar de um detalhe
("regra 133", "seção 4" e afins nos comentários do código e do SQL apontam
para o histórico).

**Atualizado em:** 02/12/2026 (troca de chat; ver o começo da seção 9)

| | |
|---|---|
| Dono | Breno (brenocoppini.bc@gmail.com) |
| Repositório | `brenocoppinibc-prog/GuiaTennis` (público) |
| No ar | guiatennis.com.br (Netlify publica a `main` sozinho) |
| PR | **#20** (`claude/relaxed-lovelace-9ixc0t`), aberto em 17/12/2026: mais quadras em SP (4 academias e as 4 primeiras quadras públicas, só SQL). #19 (regras 361 a 370) entrou em 16/12; #13 a #18 antes; #5 (tudo de 30/09 a 27/11) em 27/11 |
| Prévia do PR | https://deploy-preview-<número do PR>--stately-salamander-652f72.netlify.app (banco de teste) |
| Banco de verdade | Supabase `eultezheqwmxyakvgyjy` |
| Banco de teste | Supabase `ohvbengbujdioxdtewsy` (projeto `guiatennis-teste`) |
| Admin | entra com o e-mail `guiatennis1@gmail.com` (`isAdmin` é pelo e-mail) |
| CNPJ | 70.120.796/0001-00 (`CNPJ_DO_GUIA`), BRENO COPPINI MARINHO LTDA (`RAZAO_SOCIAL_DO_GUIA`), Rua José de Jesus, 66, 44B, São Paulo, SP, CEP 05630-090 (`ENDERECO_DO_GUIA`); Simples Nacional, CNAE 6319-4/00, serviço 17.25. Razão social e endereço só no rodapé do Parceiros e nos Termos |
| Contatos | WhatsApp Business (11) 92745-6457 (`WHATSAPP_GUIA`), Instagram @guiatennis, contato@guiatennis.com.br (chega no Gmail do admin) |

## 0. Chat novo: por onde começar

1. `git fetch origin main` e começar a branch do chat a partir dela
   (`git checkout -B <branch> origin/main`). O PR #5 já entrou (27/11/2026):
   trabalho novo vai num PR novo para a `main`, juntando vários pedidos
   (cada publicação gasta 15 créditos da Netlify).
2. Acompanhar o PR novo (inscrição nos eventos do PR).
3. `bash testes/check-js.sh` antes de qualquer outra coisa.
4. Ler a seção 9 (estado e pendências) deste arquivo.

## 1. Como o Breno trabalha (importante)

- Fala português, pelo celular, manda print. **Respostas curtas**, em
  português, sem jargão e **sem narrar** o que está sendo feito: dizer o
  que foi feito e o que depende dele. **Sempre economizar o limite de uso**
  (pedido fixo de 11/11/2026): ler só o trecho necessário, rodar só os testes
  afetados, sem print nem ferramenta extra sem pedido, resposta curta.
- **O site sempre precisa vender, para todos, da melhor maneira** (pedido fixo de
  15/11/2026): para o jogador (achar e chamar a academia) e para a academia (o
  Parceiros e os planos), sem empurrar e sem enfeite; toda decisão de design pesa
  isso.
- **Sempre o melhor marketing e o melhor design de sites** (pedido fixo de 22/11/2026, regra 315):
  em toda tela, gatilhos de venda bem usados (ancoragem com o preço riscado, economia em reais,
  bônus em destaque, prova social como "Mais escolhido", risco zero) e o acabamento dos melhores
  sites (Spotify, Apple, Stripe, Booking, Mercado Livre), com texto formal: nada de "vira R$ …",
  "o normal é…" ou "sai por"; usar "Receba…", "Preço regular", "Economize…".
- **O site sempre leva à tela exata** (pedido fixo de 23/11/2026, regra 327, "muito importante"):
  todo botão, push, link e e-mail leva à tela **e ao campo** em que a pessoa está mexendo, estava ou
  vai mexer ("Corrigir" no campo do erro, o lápis na parte certa, voltar para onde estava).
- **O site sempre facilita e acelera** (pedido fixo de 23/11/2026; não dizer isso no site): completo
  de opções e direto, no celular e no computador. A cada pedido, procurar onde a pessoa trava
  (teclado que abre à toa, Enter que não avança, passo a mais) e resolver junto.
- **Gramática, marketing e design em todo texto novo** (regra 327): também nos slots novos do
  catálogo, nos pushes, nos erros e nos e-mails; passar no verificador (`testes/gramatica/`) antes do
  push.
- Quer **comparação com referências internacionais grandes** (Google,
  Booking, Airbnb, hoteis.com, trivago, Instagram, Nubank, Shopify…) nas
  decisões de site, Instagram e marketing — **na conversa**. No site,
  nenhuma comparação com outros sites.
- **Tudo atualizado no mesmo push:** código, Termos e Privacidade (texto e
  "Última atualização", quando tocam no assunto), chat de ajuda, este
  arquivo e a descrição do PR (seção 2).
- **Nunca fazer o merge sem ele dizer "pode subir"** na hora, depois de ver
  a prévia. Mudança pedida depois disso volta para a prévia. **Não lembrar
  disso no fim das respostas.**
- **Senha e endereço do banco nunca pelo chat:** vão nos segredos do GitHub.
  No código, só chaves públicas.
- SQL entra sozinho pelo GitHub; mesmo assim, contar na conversa o que o
  SQL novo muda. Consulta só de leitura vai em bloco pronto para copiar.
- Testa no celular, muitas vezes logado como admin (admin não grava
  estatística, e o aparelho em que ele entrou também não, mesmo depois de
  sair: regra 356; visitante = aba anônima).
- Só coisa certa e legal ("se não for legal eu não quero").
- Não gosta de mensagem automática no WhatsApp nem de botão em pílula para
  contato. Não gosta de depender de botão para o que o site faz sozinho.
- **Sem a palavra "pôr"** (nem "põe", "ponha", "pôs"): usar adicionar, incluir,
  informar, colocar ou cadastrar.
- **Português formal e natural (regra 252):** "para" (nunca "pra"), "você" sem
  "te", "avaliá-la" (não "avalia ela"), regência certa ("de que você gostou",
  "em que você joga", "responder à verificação"), "Mais bem avaliadas", "Ex.:"
  e "…". Texto novo pode passar pelo LanguageTool local (regra 252).
- Prints de tela só quando o pedido é de visual, e com a fonte de verdade
  (seção 6).
- Mensagem de erro simples, dizendo o que fazer; o técnico vai para o
  `?diagnostico`.

## 2. Como entregar cada pedido (checklist)

1. Código no `index.html` (e SQL novo em `supabase/migrations/`, seção 5).
2. Texto novo (tela, push, erro, slot do catálogo, e-mail): verificador de gramática e as regras de
   marketing e design; botão ou aviso novo leva à tela e ao campo exatos (seção 1).
3. Teste: criar ou ajustar `testes/<tema>.js`; rodar os afetados; no fim,
   a bateria completa (`bash testes/rodar-todos.sh`, seção 6). SQL novo:
   seção nova no `testes/banco-emails.py`.
4. Termos/Privacidade quando o pedido toca no que eles dizem, com a data
   de "Última atualização" nos dois (`ficha-basica.js` e
   `regras-de-conteudo.js` conferem a data). Chat de ajuda (`CHAT_TEMAS`,
   `CHAT_DETALHES*`) e "Como funcionam as avaliações" quando for o caso.
5. **Este arquivo:** trocar o parágrafo da seção 9 (não acumular),
   acrescentar uma linha na seção 10 e os números de teste.
6. **Descrição do PR (curta):** desde 02/11, só as regras e os passos
   novos (a descrição de 05/11 a 16/11, com as regras 212 a 289 e os passos 42 a
   109, está em `historico/PR5-descricao-05-11-a-16-11-2026.md`; o detalhe de 168 a 195 e os passos 1 a 29 estão em
   `historico/PR5-descricao-28-10-a-02-11-2026.md`; o de 193 a 211 e os passos
   27 a 41, em `historico/PR5-descricao-02-11-a-05-11-2026.md`); uma linha por regra
   nova, o SQL novo e um passo em "Para testar". Salvar com
   `update_pull_request` e conferir (ler o PR e comparar o `body` com o
   arquivo local com `jq -r .body` + `diff`).
7. Commit em português, com as linhas finais de autoria pedidas pela
   sessão; push; conferir o "Banco de dados" (Actions) e a prévia do
   Netlify. Sem identificador de modelo em commit, PR ou código.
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
  Leaflet/OpenStreetMap, Nominatim, Overpass e ViaCEP/awesomeapi (as
  fontes do Google saíram na regra 260: nenhuma fonte é baixada).
- Coluna nova no banco **degrada com elegância** (o site funciona com o
  banco antigo: `lerPublico` com a lista de colunas novas, `faltaColunaNova`).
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
- **Último SQL:** `20261217160000_horarios_conferidos` (horários conferidos na TotalPass, no Wellhub, na bio e nas páginas dos parques; muda Ipiranga, Aclimação e Winner Saúde e preenche mais 5). Antes, `20261217150000_sem_academias_inventadas_na_previa` (só no banco de teste: apaga as academias de exemplo e as cadastradas nos testes; ficam as 48 dos SQL de pesquisa, pelo nome). Antes, `20261217140000_planos_no_admin` (regra 371: `planos_config`, `salvar_planos`, `completo_gratis()`, `limite_de_pessoas` e os números pela configuração, `escolher_plano` recusa o Completo pago sem pagamento). Antes, `20261217130000_academias_so_na_totalpass` (HMG, Alver e Split Tennis, só pela TotalPass). Antes, `20261217120000_mais_quadras_em_sp` (4 academias e as 4 primeiras quadras públicas de SP, com o ponto no mapa). Antes, `20261207237000_whatsapp_central_da_fast_tennis` (o WhatsApp da Fast Tennis Brasil, (41) 9171-5208, nas 14 unidades sem número próprio). Antes, `20261207236000_whatsapp_da_ez_tennis` (Wellhub e TotalPass). Antes, `20261207235000_celulares_como_whatsapp` (os 9 celulares publicados pelas academias viram WhatsApp, com o ok do Breno). Antes, `20261207230000_whatsapp_das_academias` (o WhatsApp publicado pela própria unidade: Fast Cidade Jardim, Sumaré, Anália Franco e Radial Leste; o fixo da PlayTennis Santana). Antes, `20261207210000_coordenadas_das_academias_pesquisadas` (o ponto no mapa de 36 das 37 academias pesquisadas, pelo Nominatim; só onde falta a coordenada). Antes, `20261207180000_instagram_das_academias` (o Instagram e o horário da bio da PlayTennis Santana, Ipiranga e Vila Olímpia e da Winner Saúde; entram a PlayTennis Anália Franco e a Aclimação). Antes, `20261207150000_academias_com_site_proprio` (mais 8 academias pelo site próprio: Winner Tennis Saúde, Vila Prudente e Aeroporto, Master Tênis, Aero Tênis Congonhas, PlayTennis Vila Olímpia e Nova Ipiranga, e a Arena Ace de volta; site, telefone e catálogo da PlayTennis Ipiranga e Santana e da Fast Radial Leste). Antes, `20261207120000_dados_das_academias_pesquisadas` (comodidades, pisos, quadras, catálogo sob consulta e horário das academias pesquisadas; tira a Arena Ace e a Fast Tennis Monte Pascal do banco de teste; ver a seção 9). Antes, `20261204150000_academias_pesquisadas_2` (mais 18 academias de SP: 17 unidades da Fast Tennis e a Open Quadra de Tênis). Antes, `20261204120000_academias_pesquisadas` (10 academias de SP pesquisadas, publicadas sem coordenada). Antes, `20261201120000_telefone_para_ligar` (regra 351: a coluna `academias.telefone`). Antes, `20261130120000_falhas_do_mapa_aberto`. Antes, `20261125150000_nota_fiscal_nacional` (regra 333: código nacional 172501, série numérica, a chave de acesso em `codigo_verificacao`, o link da consulta pública e o cancelamento pela chave). Antes, `20261125120000_nota_fiscal_automatica` (regra 331: `nota_configuracao`, `notas_fiscais`, o certificado no cofre e a fila; `avisar_compra_paga` e `minhas_compras` refeitos). Antes, `20261116120000_fechamento_do_leilao` (96 arquivos na pasta; regra 284: o dia e a hora do fechamento do leilão em `leilao_config`, `proximo_fechamento()` pela config e `mudar_fechamento_do_leilao`, só o admin). Antes, `20261113130000_nome_do_logo_nos_emails` ( regra 260: o nome no alto dos e-mails em Arial negrito, "Guia" verde e "Tennis" dourado). Antes, `20261113120000_portugues_dos_emails` (regra 258: as 18 funções de e-mail com o texto revisado). Antes dele, `20261112120000_chat_com_o_guia_e_relatos`; antes, `20261111120000_feedback_so_o_admin_ve` ( `nota_do_guia` só para o admin, sai a `pagina_das_avaliacoes_do_guia` e o `sitemap()` volta sem `/avaliacoes`). Antes dele, `20261110160000_reserva_online` (coluna `reserva_link`, clique `reserva` e as funções dos números refeitas com ele). O `20261110150000_pagina_das_avaliacoes_do_guia` (regra 235) rodou só no banco de teste e saiu da pasta. O `20261105120000` (a mesma coisa com o Completo vendo quantos guardaram) rodou só no banco de teste e saiu da pasta. Os `20261029120000_textos_das_promocoes` (regra 176) e `20261029150000_textos_curtos_das_promocoes` (título 40, regra 177) rodaram só no banco de teste e saíram da pasta.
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
  grátis do guiatennis1@gmail.com em developer.tomtom.com; 50 mil quadros por
  dia, sem cartão; passando disso, só recusa). O projeto "GuiaTennis Mapa" do
  Google Cloud ficou criado, sem faturamento e sem uso.

## 6. Testes

- `bash testes/check-js.sh` (sintaxe do `<script>`): sempre primeiro.
- Navegador: `cd testes && NODE_PATH=$(npm root -g) node <tema>.js`. O
  `harness.js` abre o `index.html` no Chromium com o Supabase trocado pelo
  `mock.js` (sem internet). `abrir({ jogador, jogadorConfirmado, admin,
  academia, avaliacoes, respostas, … })` monta o cenário; `sem*` finge o
  banco antigo. Mudou o banco? Ensinar o mesmo ao `mock.js`.
- **Bateria completa:** `bash testes/rodar-todos.sh` (~15 minutos; em segundo plano). Último
  resultado (17/12/2026, PR #20, regra 372): **3.194 verificações, nenhuma falha**. Antes (17/12/2026, regra 371): 3.186, nenhuma falha. Antes (16/12/2026, PR #19, regras 361 a 370): 3.165, nenhuma falha (as 10 antigas foram corrigidas na regra 359; contêiner novo: `npm install` na raiz para o `leaflet` e o `node-forge`, e depois `git checkout package-lock.json`). Antes (01/12/2026, regra 346): 2.808, 10 falhas antigas. Antes (23/11/2026, regra 327): **2.794 verificações**, nos arquivos do navegador
  mais `onde.mjs`, `pagamento.mjs`, `cnpj.mjs`, `catalogo-meta.mjs` e `regiao.mjs`. O `falhas.txt`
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

## 9. Estado atual e pendências (02/12/2026, troca de chat)

**17/12, troca de chat (vale antes do resto desta seção).** O PR #20 ("Mais quadras em SP, aba Planos, ficha sem seção
vazia e horários conferidos", branch `claude/relaxed-lovelace-9ixc0t`) está aberto e aguarda o "pode subir". Até ele
entrar, o chat novo começa a própria branch a partir dessa (`git checkout -B <branch>
origin/claude/relaxed-lovelace-9ixc0t`), para não brigar com este arquivo nem com o `index.html`, e acompanha o #20. Os
dois lembretes (Reel "5 motivos" e Pesquisa do Google em 22/12) passam para o chat novo. Ofertas sem resposta do Breno
(nada sem o "sim"): (1) a devolução integral encerrar o Premium na hora (o estorno da seção 9 abaixo); (2) a lista de links
de WhatsApp, com o texto pronto, para as academias sem horário; (3) a mensagem de venda para as academias com as visitas e
os cliques de cada uma, tirados do Admin. Os arquivos do banner, das camisetas e dos folhetos não estão no repositório.

**17/12, QR codes conferidos** (pergunta: "Você tem certeza que os QR Codes dos últimos designs eles funcionam?"). O QR
que o Admin gera (`qrSvg`, nível H, com o logo no meio) foi lido por um leitor independente (jsQR) a 150, 300 e 1.200 px:
o do site, os das 86 academias do banco real e o do Pix de teste, sem nenhuma falha. Os endereços batem com o
`sitemap.xml` do site (85; a Arena Chickleball Tennis está pausada até 01/01/2027) e o Netlify responde 200. Para
conferir um arquivo feito fora do Admin, ler o QR da imagem com o jsQR (`npm install jsqr` numa pasta temporária) ou com
a câmera do celular na prova impressa. O site real abre em branco no sandbox porque a biblioteca do Supabase vem do
unpkg.com, que a rede do ambiente não libera; não é defeito do site.

**17/12, prévia sem academias inventadas** (pedido: "tire as academias fakes da prévia"). SQL
`20261217150000_sem_academias_inventadas_na_previa`: só age com as academias de exemplo (ids `00000000-0000-4000-8000-…`,
que o `seed.sql` recusa gravar no banco real) e com o pagamento de teste ligado; apaga tudo o que não é das 48 academias e
quadras dos SQL de pesquisa (pelo nome), com o que depende delas (cascade). No banco real, nada muda. Os testes do
`banco-emails.py` dependem das academias de exemplo no Postgres local: para recriá-las, `set session_replication_role =
replica`, apagar as academias e rodar o `seed.sql`.

**17/12, horários conferidos** (pedido: "confirme melhor os horários das academias"). Os sites da PlayTennis e da Fast
Tennis não publicam horário; a TotalPass e o Wellhub têm uma página por academia com o horário de cada dia (preenchido pela
academia). Regra: onde as fontes batem, fica; onde divergem, fica o período em que todas dizem que está aberta; com uma fonte
só, vale o canal da própria academia. SQL `20261217160000_horarios_conferidos` (só a ficha da pesquisa sem o selo e com o
horário que a pesquisa gravou ou vazio). Sem horário, por falta de fonte ou por divergência: as 17 unidades da Fast Tennis,
PlayTennis Anália Franco (as plataformas dão outro endereço), Advantage, Open Quadra, Grand Slam, Master Tênis, A
Paulistana, PlayTennis Vila Olímpia e Parque da Juventude. Pendente (aguarda o Breno): no `banco-emails.py`, "plano
devolvido por inteiro" falha quando o mês seguinte tem 31 dias, porque `aplicar_estorno` tira 30 dias do plano mensal e
sobra 1 dia de Premium depois da devolução integral.

**17/12, ficha sem seção vazia (regra 372)** (pedido: "na ficha qnd não tiver a informação preenchida não aparecer
a seção vazia vamos fazer um teste de como ficaria"). Como o perfil de empresa do Google, o Booking e o Airbnb, que só
mostram o que o lugar preencheu: o jogador não vê "Opções para jogar" sem valor, modalidade nem promoção, "Cancelamento
e reposição" sem a regra (nem as abas "Preços" e "Cancelamento") e "O que tem por perto" sem lugar achado. O contato,
a barra "Sob consulta" e as dúvidas continuam. A academia com acesso completo e o admin seguem vendo as duas seções,
com "Sem os valores (ou a regra de cancelamento), os jogadores não veem esta seção" e "Preencher agora". A prévia da
ficha no Parceiros não muda. Teste `ficha-sem-secao-vazia.js` (8).

**17/12, aba Planos no admin (regra 371)** (pedido: "eu preciso de algum lugar para configurar os planos, preço,
vantagens de cada um"; escolheu "Preços e vantagens"). Em Admin › Planos: os preços (mensal e anual, o de agora e o
normal riscado), o "grátis por enquanto" do Completo e, por plano, fotos (1 a 5), pessoas (1 a 50), Instagram/site/
reserva, cancelamento, como chegar, fotos do catálogo, "Sobre a academia" e números. Vale na hora para a ficha, o banco
e os textos (Plano, Ajuda, chat, cadastro e Termos). **Fixos por enquanto** (a aba mostra a lista): selo, Patrocinado,
recomendadas, promoções e leilão, quantos chamaram em 30 dias, relatório do mês. SQL `20261217140000_planos_no_admin`.
Próximo passo possível, se o Breno pedir: deixar também esses fixos configuráveis.

**17/12, mais quadras em SP** (pedido: "coloque mais quadras na cidade de sp no site"). SQL
`20261217120000_mais_quadras_em_sp` (já com o ponto no mapa): 4 academias (PlayTennis Ibirapuera e Campo Belo pelo site
da rede, Wellhub e TotalPass; Advantage Tennis e Davis Tennis Morumbi pelo Wellhub e pela TotalPass) e as **4 primeiras
quadras públicas** (`tipo = 'publica'`: Parque Villa-Lobos, Parque da Juventude, Parque das Bicicletas e Parque Jacintho
Alberto, com o "Como usar"). A página da TotalPass traz o pino, o WhatsApp, o Instagram e o horário que a própria
academia preenche (dados estruturados): é a melhor fonte nova; a do Wellhub dá o Instagram e as quadras. Os sites da
TotalPass, do Wellhub e da PlayTennis abrem no ambiente desde 17/12; o Instagram não. Depois, com o "sim" do Breno, o SQL
`20261217130000_academias_so_na_totalpass`: HMG Academia de Tênis (Vila Marieta), Alver Tênnis (Jardim Avelino) e Split
Tennis SP (Tremembé), só na TotalPass, com WhatsApp. De fora (uma fonte só ou fontes que se contradizem): Next Champions (mesmo endereço da Advantage), Celso Tennis, Malheiro Tênis, Q9 Tennis
(Guarulhos) e os Centros Esportivos da Prefeitura (Rede Tênis). Testado num Postgres local montado do zero (roda duas
vezes; 8 fichas) e na ficha do site (selo da pública, "Como usar", horário e WhatsApp).

**16/12, PR #19 na `main`** (regras 361 a 370; squash `df24cb9` às 17h03 de Brasília, com o "pode subir" do Breno):
a Netlify publicou às 17h04 (`/app.8809b6f2f721.js`, com as sugestões, o push do mesmo lugar e a lupa conferidos no
arquivo do ar). Sem SQL, o "Banco de dados" não rodou (normal). Trabalho novo: branch `claude/relaxed-lovelace-9ixc0t`
(a partir da `main`) e PR novo quando houver pedido de site.

**16/12, por que o Google Ads não conta os contatos pelo WhatsApp** (pendência do Breno). O código manda a conversão
certa (`eventoDoPixel("Contact")` → `conversion` com `GOOGLE_ADS.rotuloContato`; `pixel-da-meta.js` confere), e o `gclid`
fica no link durante a visita (`urlDoEstado` guarda o que não é da tela). No Google Ads, "Chamou uma academia" está ativa e
principal, com **0 conversões** de 02 a 16/12; "Contato" segue secundária. No banco de verdade, de 03 a 16/12: só **1
contato pelo WhatsApp veio de anúncio** (`google-pmax`, 14/12, 10h06); os da origem "Google" (04/12 de manhã, 12/12 e
14/12) vieram da busca orgânica, sem clique em anúncio (e os de 04/12 parecem o teste do Breno com "Aceitar"); os 223
acessos do youtube.com (03 a 07/12, o PMax antes do `utm_source`) não abriram nenhuma ficha; **nenhum acesso com
`google-pesquisa`** desde 07/12. Causas: (1) quase não há contato vindo de anúncio; (2) a tag só liga depois do "Aceitar"
do aviso de cookies (promessa da Privacidade), então quem não toca nele não conta. Com menos de ~30 conversões por mês, o
lance automático do Google não aprende de qualquer jeito: decidir pelo Admin › Percurso (origem `google-*`). O Supermetrics
gratuito agora faz **1 consulta por dia** (renova às 21h de Brasília). Lembrete agendado para 22/12, 9h
(trig_01EF88WCQjBYYunapQjU8c7S): impressões da Pesquisa com o lance de R$ 3,50 e a proposta da verba de janeiro (só com o
"sim" do Breno).
**16/12, Reel "5 motivos" e a regra 363.** O Breno mandou um vídeo falado (CapCut, 38 s) para editar "com cara de
influencer, sem logo": cortes nas pausas (33 s), zoom alternado por motivo, legenda palavra a palavra em **verde**
(a cor de sempre dele; verde vivo #3BE477 com contorno, a palavra falada em branco), voz a -14 LUFS, capa "5 motivos
para usar o GuiaTennis" (o logo da camiseta apagado) e as dicas de postagem (música em alta do app, baixa; "Enviar com
a mais alta qualidade"). O anexo pelo app chega recomprimido (624 x 1112): **vídeo vem pelo link do Google Drive**
(drive.google.com e drive.usercontent.google.com liberados no ambiente em 16/12). Sugeridas, sem resposta: inserções
de 2 a 3 s de gravação de tela por motivo. Depois, a regra 363 entrou no PR #19 (seção 10).

**07/12, WhatsApp das academias** (pedido: "é bom pelo menos ter o whatsapp de todas as academias"). SQL
`20261207230000_whatsapp_das_academias`: só o número que a academia publica como WhatsApp. Com WhatsApp: 9 das 37. Sem
número de WhatsApp publicado: 13 unidades da Fast (a página só tem formulário), as 3 da Winner e a EZ Tennis. Com celular
publicado sem dizer WhatsApp (ficam em "telefone"): Master Tênis (11) 99636-8291 no site, PlayTennis Santana 91333-8431,
Ipiranga 97235-9500, Anália Franco 96337-0000, Nova Ipiranga, Aclimação, Open Quadra, Aero Tênis e Arena Ace.
Breno: "pode colocar os celulares como WhatsApp" → SQL `20261207235000_celulares_como_whatsapp`; com WhatsApp: 18 das 37.
Breno: "todas precisam de número ou WhatsApp" → EZ Tennis (11) 98772-2671 (Wellhub e TotalPass). Sem número: 14 unidades
da Fast (o site fasttennis.com.br responde 406 a leitura automática; o host foi liberado no ambiente, sem efeito) e, no
site oficial, o Centro de Tênis Mercado Livre e a Academia Queiroz Tênis.
Breno: "41 9171-5208 esse é o whatsapp da fast tennis Brasil que serve para todas as unidades" → as 14 unidades da Fast
sem número ganham o WhatsApp central; o botão "Chamar no WhatsApp" passa a abrir com "Olá, <academia>! …" (todas as
academias), para a central saber a unidade. O Pacaembu não tem número (fica o site); a Queiroz o Breno preenche no admin.

**07/12, distância de 5.681 km e coordenadas** (pedido: "eu só não entendi porque essas academias estão a 5681km da
minha casa" e "faça você mesmo isso"). Causa: as academias pesquisadas entraram sem coordenada e `haversineKm` lia o null
como 0 (o ponto 0,0, no oceano). Código: `haversineKm` devolve `undefined` sem coordenada e `compararDistancia` põe quem
não tem distância no fim. SQL `20261207210000_coordenadas_das_academias_pesquisadas`: 22 na porta (número da rua no
Nominatim), a PlayTennis Ipiranga pelo número vizinho e 13 pelo trecho da rua no bairro (o mapa não tem o número); a
Fast Tennis Santana fica sem ponto (o mapa não tem a rua). O Nominatim limita as buscas (HTTP 629 quando passa de uma
por segundo).

**07/12, Instagram das academias** (pedido: "procure pelo Instagram das academias tbm"). SQL
`20261207180000_instagram_das_academias`: @playtennis_santana, @playtennis_ipiranga, @playtennis_casadoator e
@academiawinnertennis, com o horário da bio; entram a PlayTennis Anália Franco (site e bio: Av. Vereador Abel Ferreira,
1070) e a PlayTennis Aclimação (site e bio: Av. Armando Ferrentini, 671). A Fast só tem o perfil da marca
(@fasttennisbrasil); a busca de perfis da Supermetrics não funciona (o teste grátis acabou em 04/08). Total: 37 academias.

**07/12, academias com site próprio** (pedido: "muitas academias tem o site próprio tbm, procure melhor isso"). SQL
`20261207150000_academias_com_site_proprio`: Winner Tennis (3 unidades, winnertennis.com.br), Master Tênis, Aero Tênis
Congonhas, PlayTennis Vila Olímpia (Casa do Ator) e Nova Ipiranga, e a **Arena Ace de volta** (Minha Quadra: 7 quadras de
saibro; o Wellhub só vende as aulas de areia de lá). De fora: Kuadra (site com texto de modelo "[PREENCHER…]"), Davis
Tennis Morumbi (sem contato), Tennis Square (pickleball e musculação). Total das pesquisas: 35 academias.

**07/12: dados das academias pesquisadas** (pedido: "tente preencher todos os dados com os produtos comodidades tipo de
quadra em todas as academias que foram adicionadas"). SQL `20261207120000_dados_das_academias_pesquisadas`: comodidades,
pisos, quadras e o catálogo (aula em grupo e, onde há, aula infantil e locação, tudo "Sob consulta": a Fast só mostra preço
da unidade de BH). De fora: o estacionamento "próprio" sem dizer se é grátis ou pago (Fast Morumbi, Campo Belo, Alto da Boa
Vista, Interlagos, Ypiranga, Alto do Ipiranga, Vila Olímpia; PlayTennis Santana) e o piso da Fast Saúde (as páginas
divergem). Saíram a **Arena Ace** (Wellhub e Gympass: só beach tennis, futevôlei e vôlei) e a **Fast Tennis Monte Pascal**
(Rua Monte Pascal, 32 e Rua Acemista, 32 no site da rede): tiradas dos SQL de 04/12 e apagadas do banco de teste. Total das
pesquisas: 27 academias. O Gemini (chave "…EfyQ", Network secret `x-goog-api-key` do ambiente GuiaTennis) não busca no
Google no plano gratuito (erro 429); o Breno não quer pagar: a pesquisa segue pela busca da web.

**04/12, segunda rodada: mais 19 academias** (pedido: "vá atrás de mais"). SQL `20261204150000_academias_pesquisadas_2`:
18 unidades da Fast Tennis pelo site da rede (Cantareira, Santana, Anália Franco, Mooca, Monte Pascal, Lapa, Sumaré,
Morumbi, Cidade Jardim, Vila Olímpia, Brooklin, Campo Belo, Santo Amaro, Alto da Boa Vista, Moema, Saúde, Ypiranga e
Alto do Ipiranga) e a Open Quadra de Tênis (Cambuci, TotalPass e Wellhub). Mesmas regras da primeira rodada. De fora:
"Fast Planalto" e "Fast General Lecor" (aparecem numa busca só), PlayTennis Campo Belo (três endereços diferentes),
Match Point, Abilitytenis e Kuadra (fonte única).

**04/12: 10 academias novas pesquisadas** (pedido: "busque as informações públicas das academias aqui de São Paulo…
certificadas, sem repetir as 41"). SQL `20261204120000_academias_pesquisadas`: Grand Slam Tennis Academy, EZ Tennis,
PlayTennis Santana e Ipiranga, Fast Tennis Interlagos, Alto de Pinheiros e Radial Leste, A Paulistana Academia de
Tênis, VTA Villegas Tennis Academy e Arena Ace; só nome, endereço e contato que batem em mais de uma fonte (site ou
rede da academia, Wellhub, TotalPass, guias), sem foto, publicadas sem o selo de confirmada e **sem coordenada**: o
site do admin localiza na primeira visita do Breno (`completarCoordenadas`). Ficaram de fora por fontes que se
contradizem ou fonte única: PlayTennis Campo Belo, Anália Franco e Ibirapuera, Vergueiro/Malheiro Tênis (Parque
Fongaro), Advantage Tennis, Celso Tennis, Next Champions, Tennis One Academy, Pomme Tênis, Winner Tennis, Leal Tênis,
Tênis Mooca, Pro One Tennis Coach. A pesquisa foi só pela busca da web: a leitura direta das páginas (Wellhub,
TotalPass, PlayTennis) foi negada nesta sessão, mesmo com os endereços liberados na rede do ambiente em 04/12.

**04/12: a campanha do Google começou a rodar em 03/12** (a verificação do anunciante passou): 03/12 com 1.090
impressões, 17 cliques, R$ 3,12 (CPC R$ 0,18, CTR 1,6%) e nenhum contato; a API ainda diz MISCONFIGURED/UNKNOWN.
Diagnóstico no painel (print): (1) "A qualidade do anúncio é baixa": aplicados 15 títulos e 5 descrições (2 de até 60
letras, que a Performance Max exige); faltam imagens (4 de 20, nenhuma vertical): a foto da MesqTenis precisa de
autorização e os carrosséis têm texto demais; pedir fotos próprias ao Breno. (2) "Seu site não tem uma tag do Google":
a tag só liga depois do "Aceitar" (a Privacidade promete nada ao Google no "Recusar"); recomendado manter e o Breno
gerar uma visita com "Aceitar" numa aba anônima (feito em 04/12, de manhã). Modo de consentimento avançado descartado por enquanto (muda a
promessa e o Google só modela a partir de ~700 cliques por semana).

**04/12: e-mails do site de teste pausados** (pedido: "desative por enquanto os emails do site de teste para
economizar no limite de envios"). No `banco.yml`, `EMAILS_DO_TESTE: pausados`: a cada rodada no banco de teste, a
chave do Resend fica vazia no cofre e os avisos das prévias ficam na fila (Admin › Avisos por e-mail mostra; o que
passar de 3 dias não sai mais). O banco de verdade e o e-mail do código (Supabase Auth, para entrar na prévia)
seguem iguais. Para religar: `ligados` e rodar o "Banco de dados" no teste (Run workflow).

**Troca de chat (quarta, 02/12/2026).** Os PRs #9, #10 e #11 entraram na `main` em 01/12 (regras 344 a 352; o SQL
`20261201120000_telefone_para_ligar` rodou nos dois bancos e o `conferir.sh` passou: 31 academias publicadas no
banco de verdade). O **PR #12** (branch `ccr-8a97eceb-9lqkk6`) só traz este contexto e o carrossel 5 (`divulgacao/`,
404 no site): o chat novo continua nele. A branch tem o histórico dos PRs anteriores (o GitHub recusou o force-push;
foi juntado com `git merge -X ours`, sem mudar o conteúdo): o diff do PR é só o novo. Bateria completa de 01/12:
2.828 verificações, as 10 falhas antigas (lista mais abaixo, "Bateria completa em 01/12").
**03/12, regra 353 (no PR #12, muda o site):** "O que tem por perto" deixou de falhar no navegador antigo de dentro do
Instagram (sem o `Promise.any`) e de gerar falha quando a pessoa sai da página no meio da busca (seção 10). O detalhe
da falha 58HMD9 (o motivo de cada espelho) só o admin vê, em Admin › Falhas: "nenhum servidor respondeu" sem motivo
por espelho confirma o navegador antigo.
**Pendências com o Breno (02/12):** (1) Google Ads: o saldo acabou em 17/11; ativar o **pagamento automático no
cartão** com teto mensal e dizer o teto; aí entregar a **planilha da campanha de Pesquisa** para ele subir em
Ferramentas › Ações em massa › Uploads (o Supermetrics pago, US$ 44, "muito caro": não usar; o gratuito lê pouco por
dia, e o acesso de escrita está desligado). (2) Adicionar o conector Supermetrics na tarefa agendada "Relatório
semanal: anúncios e Instagram" pelo claude.ai (criada sem conector; ver "Acompanhamento pelo Supermetrics gratuito" no
fim desta seção). (3) Configurar os alertas grátis: relatório semanal por
e-mail e regras automatizadas no Google Ads; regras no Gerenciador da Meta. (4) Apagar o catálogo do Pinterest
(serviços não entram) e usar pastas e Pins para as páginas de bairro. (5) Postar o carrossel 5, marcando a
@mesqtenis (foto da capa) e convidando para colaboração. **Oferecidos, sem resposta:** o roteiro de um Reel de 20 s
com o Breno; as imagens verticais para Pins por bairro; o pacote de recursos do Performance Max; o "Ligar" contando
como conversão no Google e na Meta (`rastrear`/`GOOGLE_ADS.rotuloContato`, hoje só o WhatsApp conta); o toque em
"Ligar" nos números da academia (precisa do tipo novo em `cliques_tipo_valido`).

**PR #11 (entrou em 01/12/2026), regras 348 a 352:** (1) **repetida só com o nome igual** ("deixe só se o nome for igual para não ser
repetida"): `mesmaAcademia(nome, c)` compara o `nomeComparavel` (sem maiúsculas, acentos e pontuação), na lista "Para
cadastrar" e no aviso do cadastro; saíram o ponto perto (200 m/100 m) e o nome parecido (`nucleoDoNome`,
`nomesParecidos`). (2) **Projeto social sem texto para o admin** ("se coloca projeto, pede para preencher… eu não
consigo"): o admin marca sem o texto (sem o *), e a ficha mostra `PROJETO_SOCIAL_PADRAO` ("Pergunte à academia como
participar.") com o WhatsApp; ao editar, a frase volta como campo vazio; a academia continua tendo que escrever o
dela. Teste `para-cadastrar.js` (18). (3) **Regra 349 — no admin, obrigatórios só o nome, a localização e o
WhatsApp** ("de resto, tudo não precisa preencher"): `temLocalizacao` (o ponto no mapa ou a rua e a cidade; o site acha
o ponto ao salvar) e o WhatsApp (menos na quadra pública), com o * e a legenda, na criação e na edição; o resto segue
opcional. **Regra 350** ("tem uma academia que não tem WhatsApp, reserva só online… alguma forma de contato
obrigatório"): no lugar do WhatsApp, **uma forma de contato** (`FALTA_CONTATO`, `temContato`: WhatsApp, Instagram, site
ou link de reserva), com a nota "* Pelo menos uma forma de contato…" na parte Contato. Telefone fixo só no campo do
WhatsApp se tiver WhatsApp Business (o botão da ficha abre o WhatsApp); um "Telefone para ligar" separado precisaria
de coluna nova (feito na 351). `ficha-basica.js` (42). **Regra 351 — "Telefone para ligar"** ("seria legal uma aba
para telefone fixo"): coluna `academias.telefone` (SQL `20261201120000_telefone_para_ligar`: só os números, 10 ou 11,
com a trava `academias_telefone_valido` e o `grant select`; testado num Postgres temporário, roda duas vezes); campo
só para o admin, na parte Contato (`telefoneParaLigar`, "o telefone com DDD"); conta como contato (`temContato`); na
ficha, "Ligar (11) 3333-4444" (`tel:`, `.bt-ligar`) no cartão, no Contato, na barra do celular (sem o WhatsApp) e nos
cartões das opções; vai para o Google quando não há WhatsApp; o site lê sem a coluna enquanto o SQL não roda. Sem
WhatsApp nem telefone, a ficha mostra o Instagram, o site e a reserva em qualquer plano (`aplicarPlano`). O clique em
"Ligar" ainda não conta nos números. Teste `telefone-para-ligar.js` (9). **Regra 352** ("a opção de deixar algum contato
obrigatório pode valer para todos e o telefone fixo também mostrar para os parceiros"): a forma de contato é
obrigatória para todos (admin, Parceiros e quem pede pelo site), no lugar do WhatsApp obrigatório; o WhatsApp perdeu
o *; o campo "Telefone para ligar" aparece para todos (sem código; o código continua só no WhatsApp). Testes ajustados:
`planos.js` (com o WhatsApp), `plano-ao-finalizar.js` e `voltar.js` (com a localização e o contato),
`ficha-basica.js`. Bateria de 01/12 (depois da 351): 2.828, com as falhas antigas.

**PR #10 (entrou em 01/12/2026), regra 347 — "Para cadastrar":** aba nova no Admin (saiu das Ferramentas) com as academias de
tênis do mapa aberto que não estão no Guia: **"Ver a cidade de São Paulo inteira"** (o retângulo da cidade,
`MAPA_CIDADE`; sem resposta, em 4 partes, avisando a parte que faltou) ou perto de uma região (como antes); 30 por vez
com "Mostrar mais"; o resumo "N academias para cadastrar · M do mapa já estão no Guia"; sem clube, condomínio e
escola; a do parque/praça aparece como "Parece quadra pública". **"Cadastrar"** abre o cadastro do admin já com nome,
endereço (o que falta vem do ponto, pelo Nominatim), WhatsApp (se válido), site, Instagram e o ponto do mapa ("Ponto
do mapa aberto…", `__pontoDoMapa`); saiu o "Adicionar como pendente" (`adicionarDoMapa`). "Não é academia" tira da
lista (no navegador, `guiatennis_mapa_fora_v1`). **Não repetir:** a mesma academia = a menos de 200 m (100 m no
cadastro) ou com o nome parecido (`nucleoDoNome` tira "Academia", "Tennis", "Arena"…) a até 2 km (a mesma rede em
outro bairro é outra); no cadastro novo (admin e Parceiros), o aviso "Já está no GuiaTennis…" embaixo do nome, na hora
(`academiasJaNoGuia`, `#reg-repetida`), e ao salvar "… Cadastrar mesmo assim?". Corrigidos dois nomes de função
repetidos (uma anulava a outra): `mensagemDoBanco` (a do chat virou `mensagemDoChatGuardada`; as regras do banco no
convite e no acesso da academia voltam a aparecer) e `diaCurto` (uma só, que aceita data com hora). Bateria completa: **2.822 verificações**, as mesmas 10 falhas antigas (o `painel-admin.js` passou a contar 19 seções). Testes
`para-cadastrar.js` (14) e `ficha-basica.js` (41). Sem SQL.

**PR #9 (entrou em 01/12/2026), regras 344 e 345 — aula e locação sem valor ou sem formato aparecem "Sob consulta":** o formato
de aula escolhido sem valor nenhum entra "Sob consulta", sem a cobrança (como na regra 169); com um valor, a outra
cobrança em branco não entra (0 ou - continua "Sob consulta"); a locação marcada (avulsa ou mensal) sem valor também.
Adultos ou a faixa das crianças escolhidos **sem formato** entram como "Aula" / "Aula infantil" (com a idade) "Sob
consulta" (tipo `aula`, que ganhou `infantil`). Sem adultos nem crianças escolhidos, o catálogo fica sem a aula e a
ficha mostra a "Aula" da modalidade marcada, "Sob consulta" (`opcoesPreco`, como antes): o Breno chegou a pedir que
não aparecesse, mas a busca por "Aulas" (pelas modalidades) contradizia; escolheu "o que mais facilita aos
parceiros": marcar Aulas já basta, com a dica "Se preferir, complete depois…" (`.cat-pular`) e o botão "Pular". Saiu o aviso "Sem valor" (Alterar/Seguir) ao continuar; o aviso
fica na nota embaixo dos valores ("sem formato escolhido ou sem valor nenhum…") e no chat de ajuda. O admin já
cadastrava só com o nome (`regPedeTudo`). Teste `aula-sem-valor.js` (16); `catalogo.js` (99, com o "Continuar" da
edição, que já falhava, trocado por `irParaPasso`). A "Aula" sem formato não tem cartão de foto: fica fora de "Fotos das
opções" do Premium (`faltasDaFicha`). Prévia: deploy-preview-9. Sem SQL.
**Regra 346 (01/12) — "Tudo preenchido" detalhe por detalhe:** item novo **"Modalidades e formatos"** (para quem são
as aulas, os formatos de cada bloco, a locação avulsa ou mensal); "Preço" conta o valor de cada opção ("Sem valor: Aula
em grupo avulsa e Locação mensal.") e "Fotos das opções" (Premium) a foto de cada opção, que vale para a linha inteira
(antes, a mensal sem a foto repetida contava como faltando); "Fotos" diz quantas faltam. Cada item leva à parte **e ao
campo** (`detalhesDaFicha` → `{ s, passo, campo }`, `data-campo`, `irAoCampoDoCadastro`; no celular, sem abrir o
teclado); o "Completar a ficha" do Painel também (`atributosDoQueFalta`). A dica do Parceiros dos formatos vem antes da do preço. Teste `tudo-preenchido-detalhe.js` (11);
`dicas-do-parceiros.js` ajustado (18).

Bateria completa em 01/12 (depois da 346): **2.808 verificações**, 10 falhas, todas iguais na `main` (de antes da 344): `avaliacao-editada`,
`dados-para-nota` e `pixel-da-meta` (a data da Privacidade), `cadastro` (o * de Modalidades na edição),
`fotos-ponto-e-aviso` (3), `plano-na-ficha` e `cadastro-sair-e-revisao`/`confianca-na-ficha` (a edição aberta pela
revisão tem "Confirmar", sem `register-submit`), `oferece` (Enter em Eventos) e `sem-explicacao` (o texto das
Promoções por dia); `nota-fiscal.mjs` e `pagamento.mjs` pedem o `node-forge` (`npm install` na raiz).

**Troca de chat (segunda, 30/11/2026).** Os PRs #5 a #8 entraram na `main`; o **PR #9** (branch
`ccr-4708b00d-iubilx`) junta este contexto e as regras 344 e 345: o chat novo continua nele. O site foi lançado no domingo, 29/11, às 18h (a página do
pré-lançamento saiu sozinha; a regra 334 pode sair do código). O que entrou depois do #5:
- **PR #6 (29/11), regra 342 — promoção na ficha por dia, em pacotes:** 10/20/30/60/90 dias por R$ 15/26/33/60/81
  (R$ 1,50 por dia no menor; "Recomendado" nos 30, "Melhor preço por dia" nos 90), cartões com o preço regular
  riscado, o preço por dia e "Economize"; Premium 15% a menos, sem arredondar (R$ 12,75 nos 10 dias; "se for
  arredondar, 1 centavo a mais"); a 1ª promoção de cada academia com 7 dias grátis ("Experimente sem custo");
  créditos com centavos (`envios_de_aviso` e `promocoes.pago` em numeric(12,2)); encerrar devolve os dias pagos que
  faltam; o admin muda os pacotes em Admin › Leilões. O site não fala de arredondamento ("não precisa dizer isso no
  site"). As funções de semanas continuam só para mudar o texto (pedem "Atualize a página").
- **PR #7 (30/11) — WhatsApp do código:** funcionando nos dois bancos (o código chegou ao (11) 92745-6457 vindo do
  +55 11 93333-4613, com "Copiar código"; na Meta, número conectado com qualidade verde, modelo
  `codigo_guiatennis` aprovado em Autenticação, conta aprovada; **a verificação da empresa segue em análise**: conta
  "limitada", até 250 pessoas por dia, e a conversa mostra o número em vez do nome). Em Actions › Banco de dados ›
  Run workflow: **"Só o envio de teste do código pelo WhatsApp"** (`supabase/whatsapp-teste.sh`: a situação na Meta,
  enviadas/entregues e a resposta, com o que fazer) e **"Só gravar o perfil do número do WhatsApp"**
  (`supabase/whatsapp-perfil.sh`, com `divulgacao/whatsapp-perfil.json` e `.jpg`; o Gerenciador respondia "Couldn't
  save changes"). O Breno não precisa mais mandar código à mão, salvo ficha sem WhatsApp, número fixo ou o WhatsApp
  do sistema parado (Admin › Avisos por e-mail mostra).
- **PR #8 (30/11), regra 343 — falhas do mapa aberto:** um espelho do Overpass fora do ar não vira falha; só "O que
  tem por perto" quando nenhum responde. As antigas ficaram resolvidas (SQL `20261130120000`).

**Pendências com o Breno:** (1) depois do merge do #5: enviar o A1 no site de verdade e Configurar › Ligada ›
Produção (nota fiscal); Pinterest: **domínio verificado e Instagram associado em 30/11** (publicação automática
ligada, na pasta "Social"; o catálogo `/catalogo.csv?para=pinterest` cadastrado em 30/11; falta conferir se é o @guiatennis;
a metatag `p:domain_verify` fica no `<head>` do `index.html`, linha 17); Search Console: `sitemap.xml` enviado em 01/12 (cobre cidades, bairros e academias; a "Inspeção de URL" é
opcional, só para 3 a 5 páginas principais).
O domínio na Meta já está verificado (confirmado pelo Breno em 30/11). (2) A verificação da
empresa na Meta (Central de Segurança; não reenviar). (3) Oferecido, sem resposta: o **aviso de entrega** do WhatsApp
(webhook da Meta numa função do Netlify, para o Admin mostrar entregue/lido/falhou com o motivo; o Breno cola o
endereço e a senha de verificação no painel da Meta e coloca a "Chave secreta do aplicativo" no Netlify).
**Netlify:** em novembro, as publicações dos merges #5, #6 e #8 (15 créditos cada); o #7 não publicou.

**Ambiente do Claude (30/11):** o servidor MCP do GitHub saiu: usar `gh api` (REST; o GraphQL é recusado, então
`gh pr` não funciona). PR: `gh api repos/brenocoppinibc-prog/GuiaTennis/pulls -f title=… -f head=… -f base=main
-F body=@arquivo`; merge (só com o "pode subir"): `gh api -X PUT …/pulls/N/merge -f merge_method=squash -f sha=…`;
disparar o "Banco de dados": `gh api -X POST …/actions/workflows/banco.yml/dispatches -f ref=<branch> -f
'inputs[destino]=teste'` (e `inputs[whatsapp_teste]=true` ou `inputs[whatsapp_perfil]=true`); logs:
`gh api …/actions/jobs/<id>/logs`. Para esperar uma execução, um `until …; do sleep 5; done` em segundo plano.

O texto abaixo é de antes (27/11); o que mudou está acima.

**Troca de chat (sexta, 27/11, à noite).** O **PR #5** (`ccr-0a610d86-k6plx0` → `main`) tem tudo até a **regra
341**: verde, prévia no ar, descrição em dia (passos até o 181; a descrição foi encurtada: 263 a 330 e os passos
110 a 171 ficam nas versões anteriores do PR). O SQL novo `20261126120000_busca_so_a_regiao` (regra 336) já rodou
no banco de teste (o "Banco de dados" foi disparado à mão em 26/11). **O chat de 26-27/11 deixou de acompanhar o
PR: o chat novo se inscreve com `subscribe_pr_activity`.** O merge espera o **"pode subir"** do Breno, que
precisa ser **antes de domingo, 18h** (o convite às academias com `?acesso=` só funciona no site de verdade depois
do merge). **Pendente com o Breno:** (1) o **preço por dia da promoção na ficha**: estudo entregue na conversa
(Meta/Instagram de R$ 3 a 6 por dia de piso, destaque da OLX € 1,99/dia e € 24,99/30 dias, Doctoralia € 89–129
por mês) e a proposta, ainda **sem resposta**: R$ 1 por dia, R$ 0,85 no Premium (15%), 7 dias R$ 7, 15 dias
R$ 14, 30 dias R$ 25 ("Melhor preço por dia", "Economize R$ 5"), a 1ª promoção com 7 dias grátis no lançamento;
implementar só com o "sim" (a tela de Promoções passa de semanas para dias; SQL novo no preço, no `promover` e na
devolução por dia; Ajuda e Termos). (2) Avisar a MesqTenis (ficha nas telas do pré-lançamento) e a Morumbi Tennis
(busca); os Termos (seção 5) já autorizam o uso da ficha na divulgação. **Código do pré-lançamento:**
`FUNDADORA` (só a conta fica no código). **Ambiente do Claude:** em 26/11, a rede liberou também
`eultezheqwmxyakvgyjy.supabase.co` (o banco de verdade, só para ler e tirar as telas do site; o script das telas
ficou na pasta temporária do chat: refazer com Playwright, o `supabase-js` do npm e a fonte Roboto do
`@fontsource`, bloqueando tudo que não for GET ao banco). **Instagram:** o roteiro em
`divulgacao/lancamento/ROTEIRO.md` está em dia até a legenda do Reels de sexta ("Domingo, às 18h, eu vou acabar com
o problema de encontrar quadra de tênis em São Paulo…"); a série "Testei" saiu (26/11), o "Guia do bairro" só
com 3 fichas completas num bairro, e uma série "Dica do Guia" foi sugerida na conversa, sem resposta.

**Lançamento no domingo, 29/11, e a nova fase (26/11):** o Breno quer "ativar o GuiaTennis no domingo para
todos". O site está pronto; o foco passa a ser **divulgar e trazer academias** (fichas completas com preço e
foto primeiro, como o Airbnb e o iFood). **Regra 334 (pré-lançamento):** até 29/11, 18h, o site no ar e a prévia
mostram só a página do lançamento (`renderPreLancamento`, `LANCAMENTO_EM`; "deixe mais completo": "Achar aula de
tênis vai ficar muito mais fácil.", a contagem em dias, horas e minutos, Instagram, "Lembrar no calendário" com
`lancamento.ics`, os números reais `carregarNumerosDoLancamento` (academias e bairros, só com 5 academias ou mais),
"O novo GuiaTennis, por dentro" com as telas reais do site novo em `lancamento/*.jpg` (`PRE_TELAS`: filtros, ficha,
opções da ficha e chat; "só o que é novo": o Breno lembrou que preço, comparação, mapa etc. já existiam), "E mais"
(`PRE_MAIS`), "Para academias" com o GuiaTennis Parceiros (a tela, o que ganha com o plano de cada item, as vagas de
Fundadora, "Como entrar" e o código), as perguntas `PRE_PERGUNTAS` e "Nos vemos domingo, às 18h."). As telas foram
tiradas do site com o banco de verdade, só lendo (o ambiente do Claude liberou eultezheqwmxyakvgyjy.supabase.co em
26/11), com a letra Roboto; a ficha mostrada é a MesqTenis (pedido do Breno) e a busca, a Morumbi Tennis; revisão de marketing, design e gramática: "Grátis para quem joga · Sem cadastro · Sem taxa" no alto, o plano de cada item como etiqueta, sem o "R$ 0 para quem joga" nos números (repetia o "Grátis" logo acima); "Peça o seu pelo WhatsApp" já com a mensagem escrita (`PRE_PEDIDO_DE_CODIGO`: "Olá! Sou responsável pela academia [nome da academia] e gostaria de receber o código de acesso…"); sem repetições (a data só no alto e no fecho, "Outras novidades", 3 perguntas: cobra alguma coisa, avaliações de verdade, precisa baixar aplicativo), o dourado dos títulos pequenos em #7E6020 (contraste de leitura) e texto formal ("em um lugar só", "A nova ficha da academia"); o código de acesso (no
link `?acesso=`, ou digitado na página; só a conta dele fica no código, `ACESSO_ANTECIPADO_CONTA`; o código
está na conversa com o Breno) libera o site inteiro no navegador; admin logado entra direto; às 18h abre
sozinho. O Breno convida as academias de quinta a sábado (roteiro, "Pré-lançamento"); depois de domingo, a
regra pode sair do código. O Claude vira manutenção semanal (corrigir o que usuários e academias
apontarem e ajustar pelas Metas do admin), sem detalhar o que só o Breno percebe. Antes de domingo: o "pode
subir" do PR #5. Depois do merge: A1 no site de verdade e nota em Produção, Search Console, "Verificar domínio"
na Meta. **Kit do Instagram** em `divulgacao/lancamento/` (`ROTEIRO.md`: estratégia "carrossel explica, Reels
'Guia do bairro' prova, você falando conecta" (26/11: a série "Testei" saiu, o Breno não achou que fazia
sentido; no lugar, "Onde jogar tênis em [bairro]" com as academias de ficha completa marcadas, para repostarem), gatilhos verdadeiros, cronograma de quinta a segunda, legendas, Stories,
destaques com o dia de criar cada um, roteiros dos vídeos e mensagem às academias; imagens por
`gerar-lancamento.js`: 4 carrosséis, 5 Stories, 6 capas de destaque e 5 Stories de "Dúvidas"). Perfil
@guiatennis em 26/11: 83 seguidores, 6 posts; os vídeos com o rosto renderam 1.416 e 627 visualizações, os
carrosséis de 140 a 293. Análise do público de SP feita na conversa (adultos A/B das Zonas Sul e Oeste, pais
de crianças, locação; janeiro é o pico; chuva de dezembro a março vende "Coberta").
O "Banco de dados" desta branch é disparado à mão (`banco.yml`, `destino: teste`,
`actions_run_trigger`); ele também leva o e-mail do código ao Supabase. **Conferir na prévia:** o
assunto do e-mail do código deve chegar como "123456 é o seu código do GuiaTennis"; se chegar escrito
"{{ .Token }}", voltar o assunto para "Seu código do GuiaTennis" no `banco.yml`. Textos de e-mail
corrigidos no próprio arquivo de SQL antigo (regras 323, 324, 326, 328 e 329: `20261013140000`,
`20261121130000`, `20261123120000`, `20261007130000`, `20261015130000`) valem no banco de verdade com o
merge. **Ambiente do Claude:** este chat criou o ambiente "GuiaTennis" (rede liberada para
prefeitura.sp.gov.br, notadomilhao.sf.prefeitura.sp.gov.br, nfe.prefeitura.sp.gov.br,
nfews.prefeitura.sp.gov.br e, na regra 333, www.gov.br, sefin.producaorestrita.nfse.gov.br e
adn.producaorestrita.nfse.gov.br; a Sefin responde 403 sem o certificado). Os esquemas e o manual da
NFS-e Nacional estão em www.gov.br/nfse (documentação atual e produção restrita).

**Nota fiscal automática (regras 331 e 333):** o A1 já está no banco de teste (BRENO COPPINI MARINHO LTDA,
válido até 17/11/2027). O primeiro "Testar com a Prefeitura" conectou, mas a Prefeitura respondeu **Erro 1647**
(o CNPJ está no CNC e deve emitir no ambiente nacional desde 17/11/2026). **Regra 333:** a nota passou para a
**NFS-e Nacional** (Sefin Nacional): a DPS do leiaute 1.01 assinada na infDPS (RSA-SHA1, e de novo com SHA-256
se vier E0714), GZip + base64 num JSON, POST `/nfse` com TLS mútuo; produção restrita no "Teste"
(`sefin.producaorestrita.nfse.gov.br/API/SefinNacional`), produção em `sefin.nfse.gov.br/SefinNacional`;
cancelamento pelo evento 101101. Simples ME/EPP pelo SN sem retenção: sem `pAliq` (E0625), `pTotTribSN` 6, sem
IBS/CBS (só em 2027). A IM (CCM) vai; se vier E0120, manda sem (E0116, o contrário). Manual, anexos e esquemas em
www.gov.br/nfse (documentação atual; os esquemas copiados em `testes/nfse-nacional-v1.01`, com o padrão da série
corrigido para o xmllint). **1º "Testar a emissão" (25/11 12h57):** TLS e certificado ok; a produção restrita
recusou o esquema (E1235: pede `finNFSe` depois do `tpEmit`): ela já usa o **leiaute da reforma (RTC, NT 009)**;
a produção ainda não. Agora o Teste vai com `<finNFSe>0</finNFSe>` (`LEIAUTE_RTC`) e qualquer E1235 que cite o
finNFSe troca de leiaute sozinho; esquemas da produção restrita em `testes/nfse-nacional-rtc`. **2º teste
(13h07):** esquema e assinatura passaram; **E0312** (o 172501 "não está administrado pelo município" na produção
restrita). A consulta aos parâmetros de São Paulo (`/SefinNacional/parametros_municipais/…`) deu 404 nos dois
ambientes (o caminho é outro; a documentação do ADN só abre com o certificado) e saiu. **3º teste (13h39): E0312
de novo.** Próximo passo combinado: o Breno confere no Emissor Nacional (produção) se o 17.25.01 aparece para São
Paulo ao começar uma nota (sem emitir); se aparecer, é limitação da produção restrita e o 1º teste real é na
produção, depois do merge. **Conferido (13h49): na produção, o Emissor Nacional mostra o 17.25.01 para São Paulo
(e já pergunta "Preencher as informações IBS/CBS?" e pede o item da NBS): o E0312 é só da produção restrita.**
Depois do merge: A1 de novo no site de verdade, Configurar › Ligada › Produção; a 1ª compra paga é o teste real
(com erro, a nota fica "com erro", o admin é avisado e emite à mão).
**Contabilizei (25/11, respondeu):** código nacional 17.25.01 + **NBS 114063300** (agora em toda DPS, `CODIGO_NBS`;
antes da descrição no leiaute RTC, depois no 1.01); Simples pelo SN, sem retenção; 6,00% (2,01% ISS + 3,99%
federais), recalculada todo mês em Minhas rotinas › Ver minhas alíquotas; IM = CCM 05930642; IBS/CBS "Não" para o
Simples. Eles importam as notas da API, mas é preciso **conferir até o dia 5** (se faltar, importar o XML) e
**marcar como cancelada lá a nota cancelada fora da Contabilizei** (senão entra no DAS): o lembrete do dia 1 diz
isso e cada cancelamento pelo site manda o aviso `nota_cancelada` ao admin (no `registrar_nota` do SQL 333, que
no banco de teste ficou sem esse aviso: o arquivo mudou depois de aplicado). O Breno já entrou no Emissor
Nacional com o certificado (configuração "Informar alíquota do Simples Nacional", 6%). Se o servidor recusar o TLS
(cadeia ICP-Brasil) ou a produção restrita não tiver o CNPJ, corrigir com a mensagem que aparecer. Até ligar:
nota à mão no Emissor Nacional (nfse.gov.br) ou pela Contabilizei.

**Meta (25/11):** domínio verificado pelo registro TXT no registro.br (e a metatag no site); portfólio
"GuiaTennis" com o Breno entrando pelo Instagram @guiatennis (o perfil "Coppini Marinho" do Facebook não
tinha acesso; aba anônima resolveu); **a verificação da empresa está "Em análise" desde 25/11** (não reenviar;
acompanhar a Central de Segurança). Conta do WhatsApp
"GuiaTenni" com o número novo; o Breno diz que "tudo na Meta está alinhado": os segredos
`WHATSAPP_TOKEN`, `WHATSAPP_NUMERO_ID` (1303308766209946, o número novo **+55 11 93333-4613**, "Inscrito") e
`WHATSAPP_NUMERO_DE_TESTE` **foram salvos em 25/11** e o "Banco de dados" guardou o token no banco de teste.
Falta: o modelo de Autenticação **aprovado com o nome `codigo_guiatennis`** (pt_BR, botão "Copiar código"; é o
nome que o SQL usa em `whatsapp_configuracao.modelo`), a forma de pagamento na conta "GuiaTenni" e o primeiro
código de teste (uma disputa na prévia; Admin › "Avisos por e-mail" mostra "Código da disputa pelo WhatsApp" e o
último erro da Meta).

**Testes:** bateria completa de 23/11 (regra 327): **2.794 verificações** (as 3 falhas de testes com a
ordem antiga, ajustadas); depois, só os afetados de 328 a 333, sem falha (332: `quadras-publicas.js`, `menu-e-home.js`, `jogador.js`, `buscas-e-avisos.js`, `chat-de-ajuda.js`, `links.js`, `sobre.js`, `ficha-basica.js`); `banco-emails.py`: **1.110**,
sem falha (25/11); `nota-fiscal.mjs`: 45 (regra 333; 44 depois de tirar a consulta dos parâmetros); `nota-automatica.js`: 16; `dados-para-nota.js`: 30. **Rodar a bateria completa no começo
do próximo chat** (contêiner novo: montar o banco local, seção 6).

**Mercado Pago:** conta do CNPJ com chave Pix; aplicação "Checkout Pro" (API de Preferences; trocar
para a "API de Orders" quando o Mercado Pago marcar a data); na Netlify, `MERCADOPAGO_ACCESS_TOKEN`,
`SUPABASE_URL` e `SUPABASE_SERVICE_ROLE_KEY` por contexto. **A prévia usa as credenciais de
PRODUÇÃO:** compra na prévia é dinheiro de verdade (devolver pelo "Estornar" do admin). Webhooks
salvos em 22/11 (Pagamentos e Planos e assinaturas).

**Na conversa de 23/11 (sem mudar o site):** como lançar (soft launch numa região, encher a oferta
com as 15 Fundadoras, preço e foto nas fichas e as primeiras avaliações; anúncio pago só depois,
medindo os contatos por semana em Admin › Metas); o leilão continua dentro do alcance (preço do dia
pela concorrência do bairro e o e-mail do Premium em segundo preço, como o Google e o Instagram); o
alcance não usado volta para os créditos e os créditos não usados viram dinheiro pelo "Pedir
reembolso"; o domínio deve passar do CPF para o CNPJ no registro.br antes de divulgar (o Breno
concorda); o aporte de capital no Mercado Pago foi barrado pela trava antifraude ("pode desconhecer a
transação"): Pix comum pelo app do banco, conta do CNPJ confirmada, valor menor primeiro ou o
suporte do Mercado Pago.

**Pendências e ofertas sem resposta:**
1. **"Pode subir" do PR #5** (o Breno confere os passos 135 a 171 na prévia; antes, o "Testar a emissão" da NFS-e Nacional).
2. **Pix Automático:** o Breno confere se a página da assinatura do Mercado Pago oferece o Pix
   Automático; se sim, `PIX_AUTOMATICO.real = true`; se não, suporte do Mercado Pago ou Asaas.
3. **WhatsApp automático do código:** modelo de Autenticação criado no Gerenciador do WhatsApp. Em
   24/11, o portfólio tem 3 contas do WhatsApp: **"GuiaTenni" (1411995697158663), a que tem o número
   "Guia Tennis" conectado: é a que vale**; "GuiaTennis" (2855937403038324, conferir se está vazia) e a
   "Test WhatsApp Business Account" (do app de desenvolvedor). Falta: a forma de pagamento na
   "GuiaTenni" e o modelo aprovado nela (o Breno já criou um modelo). **O número conectado é um número
   novo, comprado só para isso, sem WhatsApp antes** (sem coexistência): ele só manda os códigos; o
   (11) 92745-6457 (WhatsApp Business no celular do Breno) continua o contato do GuiaTennis no site
   (`WHATSAPP_GUIA`), nos Termos e no chat. A coexistência daria para usar o 92745 na API, mas o chip
   novo é mais simples e não limita o aplicativo (decidido em 24/11).
   Faltam os segredos **do GitHub** `WHATSAPP_TOKEN` (token permanente de um usuário do sistema),
   `WHATSAPP_NUMERO_ID` (o ID do número novo) e `WHATSAPP_NUMERO_DE_TESTE` (5511927456457, que recebe
   os códigos do banco de teste), nunca pelo chat; depois, rodar o "Banco de dados".
4. **Catálogo do WhatsApp Business** (preços definidos; fotos quadradas com o logo oferecidas).
5. **Lançamento no Instagram no domingo, 29/11** (25/11): kit em `divulgacao/lancamento/` (`ROTEIRO.md` com o cronograma de quinta a segunda, legendas, Stories, 4 roteiros de Reels com o Breno falando e "Tela verde" — o formato que mais rende no perfil: 1.416 e 627 visualizações contra 140 a 293 dos carrosséis —, o Reels de tela, bio e mensagem às academias; 4 carrosséis — passo a passo, lançamento, academias e "5 funções"; o "A nossa ideia" saiu porque o perfil já apresentou a ideia — e 5 Stories gerados por `gerar-lancamento.js`, com o visual do `gerar-imagens.js`; a pasta dá 404 no site). A plaquinha "Avalie no GuiaTennis" com QR (oferecida).
6. **Nota fiscal automática: regras 331 e 333 (25/11), no PR #5, pela NFS-e Nacional** (código 172501, série 1,
   CCM 05930642 como IM, ISS 2,01%). O A1 já foi enviado na prévia. Falta o Breno: **"Testar a emissão"** na prévia
   (Admin › Compras e notas; uma nota de R$ 1 na produção restrita, sem valor fiscal); depois do merge, enviar o A1
   de novo no site de verdade, testar e **Configurar › Ligada › Produção**. Todo dia 1, o lembrete de baixar as
   notas no Emissor Nacional para a Contabilizei (até o dia 5) e da alíquota. "Baixar planilha do mês" (oferecido).
7. **Domínio na Meta:** verificado (registro TXT e a metatag `facebook-domain-verification` no `<head>`;
   confirmado pelo Breno em 30/11).
   **Empresa:** Mercado Pago no CNPJ regularizado (o Breno confirmou em 24/11) e, segundo ele, "tudo
   funcionando". Faltam: verificação da empresa na Meta (libera o código automático no WhatsApp e os
   anúncios), verificação de anunciante no Google Ads (ao anunciar), e-CNPJ A1 (só para a nota
   automática), CCM e nota na Contabilizei e marca no INPI. Confirmar se o domínio já está no CNPJ no
   registro.br (a mensagem de 24/11 não deixou claro).
8. Quadras públicas: a pergunta no chat de ajuda e a página "Quadras públicas de tênis em <bairro>".
9. Promover: ajustar com os números reais (mínimo de R$ 30 por mil, 3 vezes por dia, qualidade 0,80).
10. Metas do admin: os valores iniciais são palpites; o Breno ajusta em "Editar as metas".
11. Sem print na revisão visual: "Me ajude a decidir", "Como funciona" e o mapa (só o texto foi visto).
12. Search Console (sitemap enviado em 01/12) e Pinterest (domínio, Instagram e catálogo em 30/11): feitos.

**Anúncios e metas (02/12/2026):** Supermetrics ligado só para leitura (time 1125205; Google Ads 3539986231, conta
guiatennis1@gmail.com; Meta act_1507125546843292 "Coppini Marinho" e act_1443579894326047), no plano gratuito (teste
expirado em 04/08: poucas consultas por dia e dados só a partir de 18/11); o acesso de escrita está desligado
(hub.supermetrics.com/write-settings). Google: uma campanha, "Performance Max-1", ativa e sem impressões desde 17-18/11
porque o saldo acabou (de 07 a 17/11: 231 cliques, 5,26 mil impressões, CTR 4,39%, pelo print do Breno). Plano
combinado: pagamento automático no cartão com teto mensal; campanha de Pesquisa (bairros, negativas de calçado,
páginas de bairro) antes do PMax; "Ligar" contando como conversão (a fazer). Metas de 90 dias (até 02/03/2027, 70% já
é sucesso): contatos dos anúncios +20% por semana; custo por contato 40% abaixo da 1ª semana com dados; CTR da
Pesquisa acima de 4%; zerar a lista "Para cadastrar" de SP; 1 Reel por semana com o Breno. Tarefa agendada "Relatório
semanal dos anúncios" (trig_01AChbBhgWL3GwjvuWG6zRnm, segundas 7h58, notificação no celular) criada sem o conector do
Supermetrics: o Breno precisa adicioná-lo pela tela de tarefas agendadas do claude.ai. Pinterest recusou o catálogo
(serviços não entram): usar pastas e Pins para as páginas de bairro.

**Acompanhamento pelo Supermetrics gratuito (02/12/2026, à noite):** o plano gratuito faz **cerca de 4 consultas por
dia** (a 5ª volta `TRIAL_EXPIRED`; renova às 21h de Brasília, 00h UTC) e só devolve **os últimos 14 dias** (o "dados
a partir de 18/11" anda com a data). A tarefa agendada virou **"Relatório semanal: anúncios e Instagram"** (mesmo id),
com as 4 consultas fixas, nesta ordem, de 14 dias com a data (uma consulta dá a semana e a anterior): Google Ads (AW
3539986231), Meta Ads (FA, as duas contas), Instagram por post (IGI 17841434499026541, `AccountMedia`) e Instagram por
dia (`AccountInsightsDaily`: `reach`, que não se soma, e `profile_views`); ela termina com **uma linha para o
histórico**, que o Breno cola no chat para guardar a série (o gratuito não guarda mais que 14 dias). Ainda sem o
conector na tarefa. **1ª leitura (02/12):** Google sem nenhuma impressão de 18/11 a 02/12 (saldo); Meta não lida (a
cota acabou; ler no próximo dia); Instagram: 3 posts desde 18/11, Reel de 27/11 ("Domingo, às 18h…") com 1.205
visualizações, 665 de alcance, 62 interações e 5 compartilhamentos; carrossel de 26/11 com 502, 269, 21 e 3; carrossel
5 (02/12, 15h20, lido 7 h depois) com 192, 89, 13 e 3; **nenhum salvamento** nos três. Alcance da conta por dia:
0 a 2 até 25/11, 260 (26/11), 544 (27/11), 160 (28/11), 28 (29/11, o lançamento, sem post no feed), 12 (30/11) e
12 (01/12). Leitura: o Reel com o rosto do Breno segue o formato que mais alcança; sem post, o alcance cai a quase
zero em 2 dias.
**03/12:** o Breno colocou **R$ 100 no Google Ads para dezembro** (R$ 100 por mês daqui em diante; cerca de R$ 3,40 por
dia) e vai colocar saldo na Meta. Leitura das 10h45: Google sem impressão até 03/12 (o pagamento ainda não tinha caído)
e Meta sem gasto de 20/11 a 03/12. O plano, as metas, a verba e o **histórico semanal** ficam salvos no próprio
Supermetrics (contexto do time, tags `plano-de-anuncios` e `historico-semanal`): a tarefa agendada lê no começo e
acrescenta a semana no fim (o Breno não precisa colar nada). O `create_trigger` recusa o parâmetro `connectors` nesta
organização: **o conector só entra pela tela de tarefas agendadas do claude.ai** (o Breno). A escrita do Supermetrics
continua desligada nas contas da Meta. **Google (03/12, à tarde), pelos links de aprovação do Supermetrics
(`manage_campaign` devolve um link que vale 15 a 30 minutos; aprovar liga a escrita da conta no nível "All live
changes", e cada mudança segue pedindo aprovação):** orçamento do "Performance Max-1" de R$ 8,27 para **R$ 3,30 por
dia** e a meta "Contato" (7894633145, nunca disparada) virou secundária; a principal é "Chamou uma academia"
(`GOOGLE_ADS.rotuloContato`). A conta do Google está **pausada até a verificação do anunciante** (o Breno respondeu o
questionário em 03/12 como BRENO COPPINI MARINHO, sem gerenciar outras contas, anunciando serviços de outras pessoas;
falta a análise ou o documento). **Meta:** a conta certa é a "Coppini Marinho" (act_1507125546843292, com o Pixel
GuiaTennis); as duas contas estão **sem forma de pagamento** (o Breno não conseguiu abrir a Cobrança pelo celular). **Anúncio só com dinheiro do PJ** (o Breno, 03/12):
a Meta espera o Pix do Mercado Pago da empresa ser liberado; o relatório semanal não cobra a Meta sem gasto como falha. **04/12:** o Breno decidiu ficar só no
Google por ora. **Dezembro fica com o Performance Max** (o Planejador de Palavras-chave dá R$ 1,30 a R$ 6 por clique
na Pesquisa de "aula de tênis", 2 a 3 cliques por dia com R$ 3,30; o PMax fez 231 cliques em 10 dias em novembro);
sem contatos em 2 semanas, testar a Pesquisa em janeiro. Aplicadas no PMax (aprovação do Breno) **28 palavras
negativas na campanha** (marcas e lojas de calçado, "masculino", "feminino", "corrida", "calçado", "comprar", "tênis
de mesa", "emprego"…); a lista compartilhada não vale para o PMax.
**07/12: Pesquisa entra, PMax diminui** (o Breno: "sim os dois", "faça você isso"). Motivo: no painel de 7 dias, 331
acessos, 67% do youtube.com e de sites parceiros (o PMax), só 3% buscaram, 21 fichas, 7 contatos. Divisão dos R$ 3,30
por dia: **PMax R$ 0,80** (sufixo `utm_source=google-pmax`) e **Pesquisa R$ 2,50** ("Pesquisa - Aula de Tênis SP",
24601256799: maximizar cliques com CPC máximo de R$ 2,50, só a rede de Pesquisa, cidade de São Paulo por presença,
português, sem expansão de URL, URL final `/quadras/sao-paulo`, sufixo `utm_source=google-pesquisa`, 9 palavras de
frase, 21 negativas, 12 títulos e 4 descrições, caminho `aula-de-tenis/sao-paulo`, não é anúncio político da UE). A
campanha foi criada pausada pelo Supermetrics; a ativação e a mudança do PMax foram por link de aprovação, **aprovados
e aplicados em 07/12** (a Pesquisa em aprendizado, o anúncio em análise pelo Google). O site lê o
`utm_source` como origem e a parte depois do traço como meio ("google-pesquisa · pesquisa" no Percurso). **Em 14/12**
(lembrete agendado nesta sessão, trig_01TfFdzkmm1Xjj8hQwcZ167u): comparar as duas por fichas, contatos e custo por
contato (Admin › Estatísticas › Percurso ou `passos_das_visitas` por `origem`). **Meta:** act_1443579894326047 está em
**dólar** (por isso o "$ 0,00"); a "Coppini Marinho" (act_1507125546843292) está em reais: anunciar só nela (o Pix da
Meta só funciona em conta em reais; a moeda de uma conta não muda).
**Meta, 07-08/12:** o Breno pôs R$ 150 por Pix na "Coppini Marinho". O mínimo da Meta para cliques no link é R$ 5,62
por dia: R$ 6. O @guiatennis foi recusado para anúncios ("não é qualificada", subcódigo 3858233) por **data de
nascimento errada** no Instagram (o Breno ainda não conseguiu corrigir). Campanha criada **pausada, só no Facebook**:
"Tráfego - Carrossel Passo a Passo SP" (120261756311940537; conjunto 120261756312450537; cidade de São Paulo, 18 a
65, cliques no link, `utm_source=meta-carrossel`), com o carrossel 1 (telas 1 a 6, pelas imagens públicas do GitHub);
o Breno não gostou do carrossel como anúncio. Ele quer o Reel "Olá, eu sou o Breno Coppini, professor de tênis": é o
de 27/11 (media_id 17956252194307810), datado ("Domingo, 18h" na legenda, na tela e na fala, pelo roteiro), então
não foi postado no Facebook; recomendado gravar a versão de 20 s sem data, começando igual. Para postar na página
pelo Supermetrics, falta conectar o Facebook (FB) no time 1125205.
**Vídeo no lugar do carrossel (08/12):** o anúncio passou a ser o vídeo de apresentação do site (16/09), pelo Google
Drive. A primeira versão tinha a marca do Instagram; o Breno mandou a versão **sem marca**: anúncio
120261775335160537 "Vídeo Breno - apresentação do site (sem marca)" (vídeo 2833407987057012, "Aula de tênis em São
Paulo", botão Saiba mais, `utm_source=meta-video`), pausado e em análise. O anúncio com a marca (120261773899240537)
não deve ser ligado. A Meta travou a conta com **"Autentique sua conta"** (3858385): ninguém liga nem muda anúncio até
o Breno autenticar no Gerenciador de Anúncios. Depois disso, um link só: campanha renomeada "Tráfego - Vídeo Breno SP
(Facebook)", conjunto e o anúncio sem marca ligados, e o anúncio com marca removido.
**Ligado em 08/12, 13h40:** o Breno autenticou pelo app e aprovou o link. Campanha "Tráfego - Vídeo Breno SP
(Facebook)" ativa, R$ 6 por dia (cerca de 25 dias com os R$ 150); o anúncio sem marca entrou em nova análise da Meta
ao ligar; o anúncio com marca foi removido; o carrossel segue pausado de propósito. Conferência em 10/12, junto com a
Pesquisa do Google; `meta-video` entra na comparação de 14/12.
**Correção, 08/12 à tarde:** o anúncio **não** está rodando: a Meta o devolveu para pausado, com o "Autentique sua
conta" ainda ativo (a autenticação pelo app não bastou). Campanha e conjunto ligados, sem gasto. Falta autenticar pelo
navegador em adsmanager.facebook.com e ligar o anúncio de novo.
**Decisão, 08/12 à noite:** a Meta só roda com **Instagram e Facebook juntos**; não rodar por agora (não oferecer só
Facebook de novo). Fica como está, sem gasto. Para voltar: o @guiatennis liberado para anúncios (data de nascimento),
a conta autenticada pelo navegador, o Instagram incluído no conjunto e o anúncio ligado por link de aprovação.

## 10. Regras recentes (uma linha cada)

O detalhe de cada regra (pedido do Breno, o que mudou, funções, SQL e testes) está em
`historico/CONTEXTO-completo-ate-23-11-2026.md`, seção 10 (procurar com `grep -n "^- \*\*318 "`);
as regras 1 a 167, em `historico/CONTEXTO-completo-ate-28-10-2026.md`. As regras 168 a 289 estão no
mesmo histórico de 23/11 e nas descrições antigas do PR (`historico/PR5-descricao-*`).

- 290 (16/11) — contatos reais, pagamento e cadastro.
- 291 (16/11) — a nota com confiança.
- 292 (16/11) — o logo em pé.
- 293 (16/11) — os números sem o "1 em cada".
- 294 (17/11) — "Também oferece": eventos, ranking e projeto social.
- 295 (17/11) — o projeto social sem venda.
- 296 (17/11) — quadras públicas e "Sugerir uma quadra ou academia".
- 297 (17/11) — "Você marcou?" mais cedo e sem repetir.
- 298 (18/11) — o lugar é "academia"; "quadra" onde a pessoa procura.
- 299 (19/11) — o CNPJ no site, pequeno e só onde a lei pede.
- 300 (19/11) — razão social e endereço no Parceiros.
- 301 (19/11) — o cartão dentro do site.
- 302 (20/11) — prazo na compra, sem esperar para sempre.
- 303 (20/11) — o motivo do erro do pagamento.
- 304 (20/11) — vantagem do Pix e o teste com dinheiro de verdade.
- 305 (20/11) — a vantagem do Pix mais à vista.
- 306 (20/11) — o rodapé com os dados da empresa, arrumado.
- 307 (20/11) — o site mais rápido de novo e todo erro no push.
- 308 (20/11) — a revisão de design.
- 309 (21/11) — o QR code do Pix no meio.
- 310 (21/11) — a assinatura do Premium e os gatilhos de venda.
- 311 (21/11) — a assinatura com o melhor design e o melhor marketing.
- 312 (21/11) — opinião no chat de ajuda é sugestão.
- 313 (21/11) — menos informação na compra e nos cartões.
- 314 (22/11) — a renovação automática no cartão e no Pix Automático.
- 315 (22/11) — o melhor marketing e design na compra, contatos e português.
- 316 (23/11) — estornos e pedidos de reembolso.
- 317 (23/11) — Promover: tudo num pagamento só.
- 318 (23/11) — a regra de marketing e design nas últimas mudanças.
- 319 (23/11) — Fundadoras com 15 vagas, metas da semana e "Divulgue a academia".
- 320 (23/11) — Fundadoras pela chegada do dono e "Divulgue seu desempenho" numa janela só.
- 321 (23/11) — a página de cada região para o Google.
- 322 (23/11) — gramática e marketing em todo o site.
- 323 (23/11) — revisão visual de todas as telas.
- 324 (23/11) — os nomes da situação do pagamento.
- 325 (23/11) — Pagamentos sem lista gigante.
- 326 (23/11) — as regras nas mudanças 324 e 325.
- 327 (23/11) — "Também oferece" em partes próprias, sem teclado à toa, Enter avança, "Corrigir" no campo exato, o código confirma sozinho e vai no assunto do e-mail; a regra da tela exata.
- 328 (23/11) — a revisão na mesma ordem da ficha e a etiqueta do plano (Completo/Premium) no que o plano não mostra.
- 329 (24/11) — todas as comodidades no Básico (Termos de 24/11).
- 330 (24/11) — o resumo do Completo curto e com o que dizem as avaliações.
- 331 (25/11) — a nota fiscal automática pela Prefeitura de São Paulo (certificado A1 no admin, teste e produção).
- 332 (25/11) — "Sugerir uma quadra ou academia" com a cara do GuiaTennis ("não está em uma posição tão legal… muito básica e informal"): sai do topo do menu para o Suporte (antes do GuiaTennis Parceiros) e entra no rodapé, em Suporte, depois do Feedback (como o "Adicionar uma empresa" do Yelp); no fim da lista da busca, "Conhece uma quadra ou academia que não está nesta lista?" (`fimDaBusca`, como o "Adicionar um lugar" do Google Maps), que abre com o bairro e a cidade procurados; a tela com o tipo em cartões (Academia/Quadra pública), "Endereço" com "Usar minha localização" (`sugerirComMinhaLocalizacao`, pelo `enderecoDoPonto`; o ponto não é guardado), Enter avança, erro leva ao campo e texto formal. Sem SQL.
- 333 (25/11) — a nota fiscal automática pela NFS-e Nacional (a Prefeitura respondeu "Erro 1647": CNPJ no CNC emite no ambiente nacional desde 17/11/2026): DPS 1.01 assinada, Sefin Nacional com TLS mútuo, produção restrita no Teste, cancelamento pelo evento 101101, código 172501 e série numérica; textos do admin, da ajuda, da Privacidade e dos e-mails do admin. SQL `20261125150000_nota_fiscal_nacional`.
- 334 (26/11) — pré-lançamento: até domingo, 29/11, 18h, o link normal mostra a página do lançamento (refeita para vender, com as telas reais do que é novo: filtros, ficha, chat e o Parceiros) e o código de acesso das academias libera o site inteiro (`testes/pre-lancamento.js`, 28).
- 335 (26/11) — a comodidade "Acessibilidade" (`acessibilidade`, ícone `acessivel`, como o grupo do Airbnb e do Booking): cadastro, Filtros, "Com acessibilidade" na inicial e destaque na ficha (`testes/comodidade-acessibilidade.js`); no pré-lançamento, "Reservar online" nas novidades e para as academias (Completo) e sem "preço sempre à vista" (há "Sob consulta").
- 336 (26/11) — a busca guarda só a região ("dizer que não guardamos o endereço digitado é uma ilusão… temos o nome da rua"): na estatística (`cliques`), os 5 primeiros números do CEP e o ponto em ~1 km (`pontoDaBusca`; a `pontoAproximado` de ~100 m segue só na conta, nas buscas salvas e na última busca, que a Política explica); SQL `20261126120000_busca_so_a_regiao` deixa as linhas antigas assim (conferido num Postgres local; a seção nova do `banco-emails.py` não rodou: este contêiner não tem o banco local); "Sobre" e Política (26/11/2026) dizem isso, com a conta à parte; Admin: "CEPs buscados, pelos 5 primeiros números".
- 337 (26/11) — Sobre › Compromissos refeito ("compromisso com veracidade, autenticidade, realidade e entregar sempre o melhor ao cliente", com o processo de verificação): "O que você vê no GuiaTennis é o que você encontra na quadra." e 5 compromissos com o que o site faz de verdade (Veracidade: declaração, código e aprovação do WhatsApp, selo de confirmada, "informar um problema", 2 contas tiram o botão; Autenticidade: avaliações; Realidade: preço da academia ou "Sob consulta", distância em linha reta, "Mais bem avaliadas", "Patrocinado", números para baixo; O melhor para você: chat e sugestões; Privacidade: só a região); o "Patrocinado" saiu do "Grátis para quem joga" (repetia). Revisão de marketing, design e gramática: a Veracidade em 4 passos numerados, textos de 2 frases, sem "melhor/melhora/melhorar" juntos nem "região" três vezes na Política; no pré-lançamento, "Quando a academia usa um sistema de reservas, você escolhe o horário pela própria ficha.". `testes/sobre.js`.
- 338 (27/11) — Promoções (print: "não está fazendo muito sentido, precisamos corrigir para lançar"): com a semana na ficha sem custo, "4 semanas na ficha · Grátis" (sem "Por semana R$ 0"); a estimativa do alcance em destaque e em números redondos, nas semanas escolhidas ("Cerca de 530 a 800 aparições em 4 semanas"), o preço de hoje numa frase, o sugerido só quando o valor está abaixo dele (acima: "✓ Acima do sugerido para o bairro") e a nota do preço que muda (`blocoDoAlcance`, `precoNaPromocao`; `testes/promocoes-por-email.js`).
- 339 (27/11) — "o tudo preenchido não está funcionando 100%": "Como funciona o estacionamento" (grátis e pago sem explicação) não era item da lista e a conta dizia "6 de 7" com os 7 marcados; agora conta como "Comodidades" (`itensQueFaltam`, `porcentoDaFicha`, a mesma conta no Painel e em Minha ficha), e cada item pendente é um botão que abre o cadastro na parte certa (`data-passo`, regra 327). `testes/ficha-completa.js`.
- 340 (27/11) — Promoções como o "Turbinar" do Instagram ("faça no estilo que o WhatsApp, Instagram, Google usam… mostrando o alcance de público com base no preço e não usando alcance com o valor… não precisamos explicar como funciona o valor"): "Destaque na busca", o orçamento em chips ("Só na ficha", R$ 20, R$ 50, R$ 100, "Outro valor"; "Recomendado" no menor valor que chega ao sugerido do bairro) e, em destaque, "Visualizações estimadas: 530 a 800 em 4 semanas, de jogadores perto de [bairro]"; sem preço por mil, preço do dia ou sugerido escrito. "Alcance" virou "Destaque na busca"/"orçamento" na tela, na revisão, nos avisos, nas dicas, em Pagamentos e na Ajuda (os Termos seguem com "alcance de Promover"). `testes/promocoes-por-email.js`, `testes/promocoes.js`.
- 341 (27/11) — "Tudo preenchido" com todas as informações do plano ("com horário, a apresentação, se estiver no Premium, tudo mais"): além de endereço, WhatsApp, horário, preço, quadras, comodidades e fotos, entram o Instagram (Completo e Premium), pelo menos 3 fotos (`FOTOS_MINIMAS_DA_FICHA`), a foto de cada opção do catálogo e a Apresentação (Premium); cancelamento e como chegar seguem do Completo; site e link de reserva ficam de fora (nem toda academia tem). Cada item novo tem a dica e leva à sua parte (`DICAS_DA_FICHA`). `testes/ficha-completa.js`, `testes/dicas-do-parceiros.js`.

- 342 (29/11) — Promoção na ficha por dia, em pacotes ("R$ 1,50 por dia… se vai aumentando os dias, diminui o valor"; "siga com tudo a 15% e não precisa arredondar; se for arredondar, 1 centavo a mais"): 10/20/30/60/90 dias por R$ 15/26/33/60/81 em cartões como os planos do Spotify (preço regular riscado, por dia, "Economize", "Recomendado" nos 30 e "Melhor preço por dia" nos 90), Premium 15% a menos (R$ 12,75/22,10/28,05/51/68,85), a 1ª promoção com 7 dias grátis (`promocoes_gratis_usadas`), até 180 dias à frente, créditos com centavos, encerrar devolve os dias pagos que faltam; admin edita os pacotes (`mudar_pacotes_da_promocao`); funções novas `pacotes_da_promocao`, `promover_por_dias`, `salvar_promocao_por_dias`, `estimativa_de_alcance_por_dias`, `encerrar_promocao`, `reais()`; Ajuda, chat, planos e Termos (29/11/2026). SQL `20261129120000`. Testes: `promocoes.js` (58), `banco-emails.py` (seção "Promoção por dia").

- 343 (30/11) — Falhas do mapa aberto ("corrija esses erros"): os espelhos do Overpass (kumi, overpass-api.de, private.coffee, maps.mail.ru) não viram falha um por um; só "O que tem por perto" quando nenhum responde, com a academia e os motivos no detalhe (admin logado não grava); `maps.mail.ru` entra como "Mapa aberto"; SQL `20261130120000` resolve as antigas. Teste `falhas-do-mapa-aberto.js`.

- 344 (01/12) — Aula e locação sem valor no catálogo ("como admin, não deixe algumas informações serem obrigatórias… ao selecionar a aula de adulto ou criança, mesmo sem colocar valor, aparecer no catálogo"): o formato sem valor nenhum entra "Sob consulta", sem a cobrança; com um valor, a outra em branco não entra; a locação marcada sem valor, "Sob consulta"; sem o aviso "Sem valor" (`valoresEmBranco`, `irAoPrimeiroValorVazio` e o "Seguir assim" saíram); `itensDaGrade` e `gradeDosItens` (a aula sem cobrança volta em branco). Teste `aula-sem-valor.js`.

- 345 (01/12) — Aula sem formato ("como eu só vou preencher se tem aula para adulto ou para criança, mesmo não preenchendo os formatos deve aparecer… sob consulta. Mas avisar"): adultos ou a faixa das crianças sem formato entram como "Aula" / "Aula infantil" "Sob consulta" (`itensDaGrade`; `gradeDosItens` lê de volta sem o cartão do preço antigo); o aviso vai na nota dos valores e no chat de ajuda. Sem nada escolhido ("sim, mas facilita aos parceiros"), a ficha mostra a "Aula" da modalidade marcada, "Sob consulta", com a dica de completar depois; a "Aula" sem formato fica fora de "Fotos das opções". Teste `aula-sem-valor.js` (16).

- 346 (01/12) — "Tudo preenchido" detalhe por detalhe ("usa as regras de marketing e design para fazer o tudo preenchido e funcionar detalhe por detalhe, até dos formatos e fotos"): "Modalidades e formatos" na lista; "Preço" e "Fotos das opções" opção por opção, com o nome do que falta; "Fotos" com quantas faltam; cada item leva ao campo (`detalhesDaFicha`, `irAoCampoDoCadastro`); a foto vale para a linha. Teste `tudo-preenchido-detalhe.js`.

- 347 (01/12) — "Para cadastrar" ("preciso que funcione uma lista de academias de SP que não estão no site e não preencher igual"): aba no Admin com a cidade de São Paulo inteira pelo mapa aberto, sem o que já está no Guia, "Cadastrar" já preenchido, "Não é academia"; no cadastro novo, o aviso de academia repetida e a pergunta ao salvar; corrigidos `mensagemDoBanco` e `diaCurto` repetidos. Teste `para-cadastrar.js`.

- 348 (01/12) — Repetida só com o nome igual ("deixe só se o nome for igual para não ser repetida") e o projeto social sem texto para o admin ("se coloca projeto, pede para preencher… eu não consigo preencher"): `mesmaAcademia` pelo nome; `PROJETO_SOCIAL_PADRAO` na ficha até a academia escrever. Teste `para-cadastrar.js`.

- 349 (01/12) — No admin, obrigatórios só o nome, a localização e o WhatsApp ("de resto, tudo não precisa preencher"): `FALTA_LOCALIZACAO`, `temLocalizacao`; a quadra pública sem o WhatsApp. Teste `ficha-basica.js`.

- 350 (01/12) — No admin, uma forma de contato no lugar do WhatsApp ("reserva só online… Instagram, site, WhatsApp ou número fixo"): `FALTA_CONTATO`, `temContato`. Teste `ficha-basica.js`.

- 351 (01/12) — Telefone para ligar ("seria legal uma aba para telefone fixo"): coluna `telefone`, campo do admin, botão "Ligar" na ficha; sem WhatsApp nem telefone, o Instagram, o site e a reserva aparecem em qualquer plano. SQL `20261201120000`. Teste `telefone-para-ligar.js`.

- 352 (01/12) — Uma forma de contato obrigatória para todos e o "Telefone para ligar" também no Parceiros e no pedido pelo site. Teste `telefone-para-ligar.js`.

- 353 (03/12) — "O que tem por perto" sem falha à toa (print do e-mail da falha 58HMD9: "Nenhum servidor do mapa aberto respondeu", visitante pelo Instagram, Android 10, ficha da Reinaldo Junqueira Tennis): `primeiraResposta` no lugar do `Promise.any` (que só existe do Chrome 85 em diante; o site roda desde o 80, e o navegador do Instagram usa o WebView do aparelho); quem sai da página no meio da busca (vai ao WhatsApp) não gera falha e a busca recomeça na volta (`tentarDeNovoNaVolta`); a falha no navegador do Instagram e do Facebook leva a versão do Chrome por baixo ("Instagram 83"; a Privacidade já fala de "nome e versão principal"). Teste `falhas-do-mapa-aberto.js` (9).

- 354 (08/12) — Estatísticas certas em todo período ("as estatísticas do site não estão 100% corretas, em funções específicas de tempo"): o Supabase entrega no máximo 1.000 linhas por pedido e o admin lia só os 1.000 eventos mais recentes (o site já tinha mais de 1.600): 30 e 90 dias, "Tudo", "vs 30 dias antes" (quase zero) e as 12 semanas (7 zeradas) saíam errados, e o Percurso de 7 dias também (cada visita grava vários passos). `lerEmPaginas` lê de 1.000 em 1.000 até acabar (id tira a repetida); os períodos das Estatísticas, da Visão geral e do Percurso contam dias inteiros em Brasília (`meiaNoiteEmBrasilia`), como o Google Analytics; `dataCurta` em Brasília. Teste `estatisticas-paginas.js` (10; o mock ganhou `order`, `range` e `__maxLinhas`). Bateria completa: **2.851 verificações**, as mesmas 10 falhas antigas.
- 355 (09/12) — Um período só para todas as estatísticas ("eu quero que todas as estatísticas siga o tempo que está selecionado, desde de acessos ao contatos gerados"), como o seletor de datas do Google Analytics e da Shopify: Hoje, 7, 30, 90 dias e Tudo valem juntos na Visão geral (título, cartões, comparação e linha), nas Estatísticas, no Percurso (sem botões próprios; lê o banco de novo ao trocar), na lista das Academias e nas fichas paradas; a escolha fica guardada no aparelho. A comparação é com o mesmo tanto de tempo logo antes (Hoje: ontem até esta hora); Tudo mostra "desde" a primeira data. A linha vai hora a hora (Hoje), dia a dia (7, 30, 90) ou semana a semana (Tudo). Contatos iguais em todo lugar: WhatsApp, Instagram, site e reserva, de todos os eventos do período (antes, as Estatísticas somavam o compartilhar e só as academias no ar); compartilhamentos à parte. Teste `periodo-unico.js` (33). Bateria completa: **2.884 verificações**, as mesmas 10 falhas antigas.

- 356 (10/12) — O aparelho do admin fora das estatísticas ("eu quero que o meu celular não conte como acesso nas estatísticas"), como o "excluir o tráfego interno" do Google Analytics e o "ignorar este navegador" do Plausible: ao entrar como admin, o aparelho ganha `guiatennis_aparelho_fora_v1` = "1" no localStorage e, mesmo depois de sair, não grava acesso, busca, ficha, contato, percurso nem tags de anúncio, e não vê o aviso de cookies (`aparelhoFora`, dentro de `naoConta`). Admin › Ferramentas › "Este aparelho nas estatísticas" mostra e desfaz ("Voltar a contar este aparelho" grava "0", que o login do admin respeita). A aba anônima continua contando. Sem SQL. Teste `aparelho-fora.js` (8).
- 357 (14/12) — A prévia do link guiatennis.com.br/parceiros é das academias ("eu quero que a prévia e a escrita que aparece embaixo ao enviar guiatennis.com.br/parceiros seja sobre os parceiros"), como o Booking para parceiros e o iFood para restaurantes: o WhatsApp, o Facebook e o Google não rodam o JavaScript, então o `scripts/montar.mjs` grava o `parceiros.html` (o mesmo site, com o cabeçalho de `scripts/previa-parceiros.mjs`) e o `netlify.toml` entrega esse arquivo em /parceiros e /parceiros/*. Título "GuiaTennis Parceiros — mais jogadores para a sua academia de tênis"; descrição "Cadastre grátis a sua academia de tênis: apareça para quem procura aula e quadra na região e receba o contato direto no WhatsApp, sem comissão." (a mesma do `seoDaPagina`); imagem `og-parceiros.jpg` (1200 x 630, 61 KB, fundo verde, ícone, nome e selo "Parceiros", "Mais jogadores para a sua academia de tênis" e "Cadastro grátis · Contato direto no WhatsApp · Sem comissão"). O index.html ganhou `og:image:type`, largura, altura, texto alternativo, `og:site_name` e `og:locale`. Se uma etiqueta sumir do index.html, a montagem para (a Netlify mantém o site anterior). Na prévia de teste da Netlify, a imagem vem do endereço da própria prévia (`siteDaImagem`, pelo `CONTEXT` e o `DEPLOY_PRIME_URL` da montagem), porque a imagem só chega ao guiatennis.com.br depois de publicar ("não está com foto"); no ar, é https://guiatennis.com.br/og-parceiros.jpg, e o `og:url` é sempre guiatennis.com.br/parceiros. O WhatsApp guarda a prévia antiga de quem já mandou o link; links novos saem com a prévia nova. Sem SQL. Teste `previa-parceiros.mjs` (14).
- 358 (14/12) — A prévia do link dos jogadores (guiatennis.com.br e todas as páginas, menos /parceiros) no mesmo padrão da das academias ("agora podemos atualizar a dos jogadores que fica com as laterais em branco"): a `og-image.png` (o ícone quadrado no meio, laterais creme) deu lugar à `og-image.jpg` (1200 x 630, 56 KB, fundo verde inteiro, ícone e nome, "Aula e quadra de tênis perto de você", a frase do início do site, e "Compare preço e estrutura · Fale direto no WhatsApp"). Título no WhatsApp e no X igual ao da aba, "GuiaTennis — quadras e academias de tênis perto de você" (antes só "GuiaTennis"); descrição "Compare preço, estrutura e avaliações e fale direto com a academia no WhatsApp. Grátis e sem cadastro." As páginas das regiões (/quadras) trocam título e descrição e usam a mesma imagem. As duas imagens saem de `divulgacao/previas/gerar-previas.js` (Inter; o `gerar-imagens.js` não gera mais a prévia). Na prévia de teste da Netlify, a imagem dos jogadores também vem da própria prévia. Sem SQL. Teste `previa-parceiros.mjs` (17).
- 359 (15/12) — Os dez testes que falhavam também no `main` ("seria bom corrigir os erros sim"), todos por teste desatualizado, sem erro no site: (1) `cadastro.js`, `plano-na-ficha.js`, `fotos-ponto-e-aviso.js`, `oferece.js`, `cadastro-sair-e-revisao.js` e `confianca-na-ficha.js` (estes dois paravam no meio, sem "FALHA") clicavam em `.editar-academia`, que agora acha primeiro a lista do que falta (`.pc-check-falta`, que abre a parte que falta com o "Confirmar"); passam a clicar no botão "Editar a ficha" (`.cta-btn.editar-academia`). (2) `sem-explicacao.js`: a promoção é por dias desde o PR #6 ("durante os dias escolhidos"). (3) `avaliacao-editada.js`, `dados-para-nota.js` e `pixel-da-meta.js` exigiam a data de 25/11/2026 na Privacidade e nos Termos, que passaram a 29/11; agora aceitam essa data ou uma mais nova (`dataDoTexto`), sem quebrar a cada atualização. Sem mudança no site nem SQL.
- 360 (15/12) — O mapa da TomTom ("esse mapa não é muito bom, conseguimos acesso a um mais atualizado em SP"), com os dados dos GPS de carro da própria TomTom. Primeiro foi feito com o Google (Map Tiles API); o Breno perguntou pela cobrança ("não tem outro mais barato?") e escolheu a TomTom ("seria bom o tomtom mesmo"): 50 mil quadros grátis por dia, sem cartão, e, passando disso, a TomTom só recusa (HTTP 429), nunca cobra; o Google dá 100 mil por mês e exige cartão; o MapTiler grátis não permite uso comercial. Os quadros são os do Orbis (`/maps/orbis/display/raster/tile`, `apiVersion=2`, estilo `street-light`: poucos ícones de comércio e os bairros em destaque, como no Airbnb; o `basic` antigo enchia o mapa de hospital, cartório e loja), com os nomes na língua do navegador e de 512 pontos na tela de alta definição, no mesmo Leaflet: alfinetes, cartão, busca e os quatro mapas (busca, ficha, ponto do cadastro e estatísticas) seguem iguais. A chave é a `TOMTOM_KEY` da Netlify, que o `scripts/montar.mjs` grava no código (sem ela, o mapa fica no OpenStreetMap). Crédito "© TomTom · © colaboradores do OpenStreetMap" no canto (o que a TomTom pede para o Orbis); no mapa da busca, ele sobe acima do "Ver lista". Se os quadros falharem três vezes (passou dos 50 mil do dia, chave errada), o mapa vai para a CARTO. Sem SQL. Teste `mapa-da-tomtom.js`, com o Leaflet de verdade (`leaflet` 1.9.4 só para os testes; opções `leafletDeVerdade`, `tomtom` e `chaveDoMapa` no `harness.js`).
- 361 (16/12) — O que a lei pede com o mapa da TomTom ("faça o que for necessário para estarmos na lei, nd a mais"). (1) O crédito do OpenStreetMap continua (o Orbis usa dados dele, de licença ODbL; a TomTom pede "©TomTom, ©OpenStreetMap") e "colaboradores do OpenStreetMap" passa a ser link para openstreetmap.org/copyright, que diz a licença (o OpenStreetMap exige deixar a licença clara; o link é o jeito indicado): nos quatro mapas (`LINK_OSM` em `CREDITO_OSM`, `CREDITO_RESERVA` e `CREDITO_TOMTOM`) e na faixa do rodapé ("Dados de localização ©", na cor do texto). (2) Privacidade, parágrafo "Mapa" (LGPD, art. 9º: dizer com quem os dados são compartilhados): o mapa vem da TomTom ou, quando ela não responde, da CARTO, que recebem o IP do aparelho ao desenhar o mapa; o GuiaTennis não manda outro dado. "Última atualização" da Privacidade: 16/12/2026 (os Termos não mudaram e seguem com 29/11). Editar o OpenStreetMap ficou de fora: as regras de lá proíbem copiar de outros mapas e editar em massa sem a comunidade. Sem SQL. Testes `mapa-da-tomtom.js` (11), `ficha-basica.js` e `regras-de-conteudo.js` (datas).
- 362 (16/12) — O ponto no mapa do cadastro pela rua e pelo número escritos, não pelo CEP ("quando eu coloco o CEP, ele fica calculando o endereço pelo CEP, mas para o mesmo CEP pode ter diferentes ruas com diferentes números… E ele não consegue achar por esse endereço"; exemplo: Av do Jangadeiro, 770A, CEP 04815-160). (1) O CEP (ViaCEP, ao sair do campo) só completa a rua, o bairro e a cidade vazios ou que vieram do CEP de antes (`f.__doCep`); o que a pessoa escreveu fica. (2) `geocodeFormAddress`: a abreviação do tipo da rua por extenso (`ruaPorExtenso`: Av, R., Al., Pça, Est., Rod., Tv., Lgo, Vl) e o número sem a letra (`numeroDaPorta`: 770A → 770; "s/n" sem número); primeiro a busca por campos do Nominatim (`buscaDaRua`: rua com o número e a cidade à parte), que dá a porta quando o mapa tem o número e, quando não tem, os trechos da rua (avenida longa vem em pedaços, cada um com o seu CEP): fica o trecho do CEP mais parecido com o digitado (`melhorTrecho`/`pertoDoCep`) e, empatando, o do bairro; depois a busca pelo texto, só na mesma rua e cidade (o 770 da "Rua Jangadeiro" de Ribeirão Pires não vale); o centro do CEP (AwesomeAPI) só quando a rua não está no mapa. No exemplo, o alfinete foi de ~700 m para ~180 m da porta (o OpenStreetMap não tem o 770). O TomTom acha a porta, mas os termos dele não deixam guardar o ponto no banco: não usado. Sem SQL. Teste `ponto-pela-rua.js` (11).
- 363 (16/12) — A busca do endereço do cadastro sem travar e com a rua certa ("não está funcionando ainda a busca pelo endereço e ele não encontra a rua certa com o cep e número o site fica travado, é burro"). Causas: até 11 pedidos seguidos ao Nominatim sem prazo (passava do limite de um por segundo, e ele demorava ou recusava) e a rua do mapa descartada quando escrita de outro jeito ("Av Jangadeiro" x "Avenida do Jangadeiro"). (1) `pedirComPrazo` (6 s; ViaCEP e AwesomeAPI 5 s) em todo pedido de fora, também na busca dos jogadores; `vezDoNominatim` (um por segundo) no cadastro; `geocodeFormAddress` com no máximo 4 pedidos ao Nominatim e até ~15 s (`TEMPO_DA_BUSCA_DO_PONTO_MS`); ao salvar sem ponto, até 8 s. (2) `mesmaRua` por palavras (`palavrasDaRua`: títulos por extenso, `ABREVIACOES_DA_RUA`, sem "de/do/da"); com `comTipo`, Rua x Avenida no mapa são ruas diferentes; `deOutraCidade` tira o resultado de outro município; com o CEP, a busca usa o nome oficial da rua (ViaCEP) quando é a mesma rua. (3) Sem a rua no mapa, o mapa abre no bairro (zoom 15, `__pontoPerto`) com "O mapa não achou essa rua. Toque na entrada da academia."; o centro do bairro só é gravado se a pessoa tocar. Este ambiente não alcança o Nominatim nem o Overpass (403): conferir na prévia. (4) Nome igual vale mesmo curto ("Rua A", "Rua 10"). Nos testes, o Nominatim simulado do `harness.js` devolve a rua (`road`) para a busca de uma rua, como o de verdade, e os testes de envio e do admin esperam o resultado (`waitForFunction`) em vez de um tempo fixo, por causa do um pedido por segundo. Sem SQL. Teste `ponto-pela-rua.js` (17).
- 364 (16/12) — A busca de endereço também pela TomTom ("faça que onde procura academias seja pelo tom tom tbm e todas as outras opções tbm"): o Geocoding do Orbis (`/maps/orbis/places/geocode`, `countryCodesIso2=BR`; a versão 2 só aceita a chave e a versão nos cabeçalhos `TomTom-Api-Key`, `TomTom-Api-Version: 2` e `Attributes: results`: a chave na URL dá 401, o erro da primeira versão, que fazia tudo cair no OpenStreetMap; conferido com a chave da prévia em 16/12, "Avenida do Jangadeiro, 770" volta com a porta), com a mesma `TOMTOM_KEY` do mapa. Termos lidos em 16/12 (docs.tomtom.com/legal/terms-and-conditions e docs.tomtom.com/pricing): a cota grátis vale para uso comercial nas APIs que têm cota grátis por mês, sem cartão, e, passando dela, a TomTom bloqueia até o mês seguinte, sem cobrar; as cotas agora são **por mês**: 20 mil buscas de endereço, 20 mil de "ponto → endereço" e 200 mil quadros do mapa (não mais 50 mil por dia, como na regra 360). Cláusula 11.4: é proibido guardar o que a TomTom devolve (só cache no navegador pelo tempo do cabeçalho). Por isso: (1) `buscaNaTomTom`, `lugarNaTomTom` (busca dos jogadores: endereço, rua, bairro ou cidade; só vale se as palavras da rua digitada estiverem na rua achada, `ruaDigitadaEm`, ou se o nome do bairro ou da cidade for o digitado: "Shopping Morumbi" não vira a Rua Morumbi e segue o OpenStreetMap, que acha lugares) e `enderecoNaTomTom` (cadastro: rua da mesma cidade, `mesmaRua` com tipo; a porta do mesmo número primeiro). (2) Na busca dos jogadores, a TomTom vem primeiro (também no CEP, depois da AwesomeAPI, com a rua do ViaCEP, e na região do "Mapa aberto" do painel); o bairro, a cidade e o CEP continuam do OpenStreetMap (`reverseGeocode`), e a última busca e a contagem guardam o ponto do OpenStreetMap (`osmLat`/`osmLng`), nunca o da TomTom. (3) No cadastro, "Ver no mapa" pergunta aos dois ao mesmo tempo: até 150 m entre eles, fica o ponto do OpenStreetMap (gravado como antes); senão, o mapa abre no ponto da TomTom (`__pontoTomTom`) com "Achamos o endereço. Toque na entrada da academia para confirmar o ponto.", e só o toque da pessoa é gravado (sem o toque, vai o ponto do OpenStreetMap se ficou a até 500 m, `__pontoGuardavel`, senão nenhum). (4) Continuam só no OpenStreetMap, porque o ponto é guardado: "minha localização" (o CEP e o bairro vão para a última busca), a localização das academias pelo admin, o "onde vai ficar" da viagem e a cidade das preferências. (5) Privacidade: "Localização" cita a TomTom, e "Mapa" diz que o texto buscado e o endereço do cadastro vão à TomTom com o IP e que o ponto dela não é guardado. Sem chave, recusada (cota, chave sem a API) ou sem resultado: o OpenStreetMap, como antes. Sem SQL. Teste `busca-pela-tomtom.js` (15; 21 com a regra 365).
- 365 (16/12) — O número certo no mapa da ficha ("o mapa nas academias nunca acha o número certo da localização"). Causa: o ponto guardado vem do OpenStreetMap, que em São Paulo quase nunca tem o número das casas, e cai no meio da rua; o "Como chegar" mandava esse ponto ao aplicativo de mapas. (1) `linkComoChegar`: com a rua e o número escritos, o destino é o endereço ("Rua, número, bairro, cidade"): o Google Maps, o Mapas do iPhone e o Waze acham a porta com os dados deles; sem o número, o ponto, como antes (no Android, `geo:0,0?q=endereço`). (2) `portaDaFicha`: no mapinha da ficha, o alfinete vai para a porta achada pela TomTom (`enderecoNaTomTom`, só a do mesmo número, na mesma cidade e a até 2 km do ponto guardado), com zoom 17; o ponto fica só na memória da aba (`__portaPronta`, uma busca por academia por visita), nunca no banco (termos da TomTom, regra 364). Academia sem ponto guardado também ganha o mapinha quando a TomTom acha a porta. A TomTom responde `cache-control: no-cache`: o ponto dela vale só enquanto a ficha fica aberta (sair apaga; abrir de novo busca de novo), e o rascunho da aba (`guardarRascunho`) não guarda o ponto da TomTom do cadastro. (3) Cadastro ("ainda não está no ponto certo e o número tem nesse mapa"): a porta do número na TomTom vence o trecho da rua do OpenStreetMap, mesmo perto; sem o toque, vai o trecho (a até 500 m). Volume: 84 fichas abertas de 16/11 a 16/12, longe das 20 mil buscas grátis por mês. Sem SQL. Testes: `busca-pela-tomtom.js` (24; a TomTom de mentira recusa sem a chave no cabeçalho, como a de verdade) e `ver-no-mapa.js` (24).
- 366 (16/12) — O endereço completo no campo do CEP do cadastro ("eu quero também que o site seja inteligente. Se colocar o endereço completo na hora do CEP, já preencher inteiro"), como o campo único de endereço do checkout da Shopify e do Airbnb. O campo diz "CEP ou o endereço completo", com o teclado de letras. Ao sair do campo, com letras (`/[a-z]{3}/i`), `preencherPeloEnderecoCompleto`; só números, o `autoFillFromCep` de antes. `lerEnderecoCompleto` lê no aparelho: o CEP em qualquer lugar; "Brasil", "Endereço:" e "CEP" saem; a UF no fim ("SP", "São Paulo/SP", "São Paulo SP"); a rua é a primeira parte que começa pelo tipo (o que vem antes é o nome do lugar, como no texto colado do Google Maps, e vai para o nome da academia se ele estiver vazio); o número solto ("770", "nº 455", "s/n") ou junto da rua ("Rua Augusta 1500"), mas não o do nome ("Rua 25 de Março"); o complemento (sala, bloco, loja…); depois, o bairro e a cidade (um lugar só: a cidade, ou o bairro quando o CEP diz). O ViaCEP completa o bairro e a cidade pelo CEP e, sem CEP escrito, `cepPelaRua` acha o CEP pela rua (`/ws/UF/cidade/rua/json/`, SP quando não tem UF), pelo número (`numeroNaFaixa`: "até 600", "de 601 a 1199", "lado par") e pelo bairro, só quando sobra um. Preenche por cima do que estava (a pessoa escreveu o endereço inteiro), menos o nome já escrito e o ponto arrastado; aviso "Endereço preenchido. Confira a rua, o número, o bairro e a cidade." A TomTom fica de fora (o que ela devolve não pode ser guardado, regra 364). Sem SQL. Teste `endereco-completo.js` (14).
- 367 (16/12) — O mesmo nome em mais de um lugar ("pesquisaram escrito Moema, só que era Moema aqui na cidade de São Paulo, e foi uma Moema lá em Lagoa da Prata"). No banco: duas buscas de 16/12 (13h51 e 13h56) ficaram em "São Vicente" (-19.84, -45.41), a cidade de Moema (MG); em 22/11, uma em Poços de Caldas. Como o Google Maps e o Booking: a busca puxa para perto de onde a pessoa está e de onde há academia, e o outro lugar fica a um toque ("Procurar em Moema - MG", o "Pesquisar em vez disso" do Google). `buscaNaTomTom` manda `position` (longitude,latitude): a cidade aproximada da conexão (`lerOndeAproximado`) quando tem academia a até 50 km, senão o centro de São Paulo (`pontoParaOMesmoNome`; o `pontoDeReferencia` de antes é outro e fica como estava). Um nome solto (sem número e sem tipo de rua) pede junto, em dois pedidos, os bairros e as cidades (`types=area`, 10) e as ruas: com tudo misturado, "Campinas" virava a Alameda Campinas. Vale só o nome igual ("Vila Moema" não é "Moema"); `escolherPeloGuia` fica com o primeiro a até 30 km de uma academia (`kmAteAcademia`), senão o primeiro da lista; o "Procurar em" é uma cidade (municipality) com o mesmo nome a mais de 50 km. Com o estado digitado (`ufDoTermo`: "Moema - MG", "Moema/MG", "Moema, MG") só vale esse estado e não oferece outro; com a cidade digitada ("Moema, São Paulo"), também não. Sem a TomTom, o `geocodeAddress` da busca faz a mesma escolha com o OpenStreetMap (`name`, `addresstype` e `ISO3166-2-lvl4`), e "Moema - MG" vai como "Moema, MG". A linha "A partir de …" ganha o botão `#buscar-outro-lugar`, que busca "Moema - MG". O "Procurar em" é só o nome (fica na tela, não vai para a última busca nem para o banco). Se a TomTom recusa o pedido dos bairros e das cidades (a chave grátis aceita uns 5 pedidos por segundo; `buscaNaTomTom` marca a lista com `falhou`), a rua não decide e segue o OpenStreetMap. Conferido com a TomTom de verdade: "Moema" com a posição de São Paulo traz o bairro primeiro e Moema (MG) em segundo; "Campinas", a cidade; "Pinheiros" e "Vila Mariana", os bairros de São Paulo; "Lagoa da Prata", só a cidade. Sem SQL. Teste `mesmo-nome.js` (19); `busca-pela-tomtom.js` conta dois pedidos para "Shopping Morumbi".
- 368 (16/12) — A busca pela localização e as sugestões enquanto digita ("e se o site for um pouco inteligente e não errar realmente, tipo, não dar a chance de digitar o erro, porque vai buscar a localização… se tá em São Paulo, [Moema] é de São Paulo. Se tá no Rio, é Moema do Rio"), como o Google Maps, o Airbnb e o Booking. (1) De onde a pessoa busca, sem pedir permissão: `ondeAPessoaEsta` = a cidade aproximada da conexão (`lerOndeAproximado`, função `onde` do Netlify; o campo de busca chama `buscarOndeAproximado` ao receber o foco), senão a cidade das preferências da conta; `pontoParaOMesmoNome` usa esse ponto (sem ele, o centro de São Paulo) no `position` da TomTom e no `lat/lon` das sugestões. `escolherPeloGuia`: primeiro o lugar com o nome a até 50 km da pessoa; senão, o primeiro a até 30 km de uma academia; senão, o primeiro da lista. Em Lagoa da Prata, "Moema" é a de Minas, com "Procurar em Moema, São Paulo - SP"; em São Paulo ou no Rio (sem Moema perto), a de São Paulo, com "Procurar em Moema - MG". O "Procurar em" agora pode ser uma cidade ou um bairro com academia perto (`rotuloDoLugar`: "Moema - MG" ou "Moema, São Paulo - SP"). (2) As sugestões (`#sc-sugestoes`, logo abaixo do campo, dentro do cartão da busca): na hora, os bairros e as cidades com academia no Guia (`regioesDoGuia`, `sugestoesDoGuia`: o nome ou uma palavra começa pelo digitado; as mais perto da pessoa primeiro; "Moema · São Paulo · 1 academia no Guia"); com a chave do mapa, depois de 250 ms sem digitar, os lugares da TomTom pela Search API com `typeahead=true&idxSet=Geo&countrySet=BR` (a chave vai no endereço, como pede essa API; só cidade, subdivisão e bairro, sem estado inteiro; sem repetir os do Guia; até 7 no total; resposta atrasada de um texto velho não aparece). Sem sugestão com número (CEP, endereço). Tocar num bairro busca "Moema, São Paulo"; numa cidade do Guia, abre a página da cidade (`abrirRegiao`); numa da TomTom, busca o rótulo ("Moema - MG", "Vila Olímpia, São Paulo - SP"). Teclado: setas, Enter e Esc; `role="combobox"`, `aria-expanded` e `aria-activedescendant`. O fechamento ao perder o foco confere o campo de agora (depois de um render o campo é outro). O texto de uma sugestão da TomTom fica só na tela: `state.termoDaTomTom` guarda o texto exato escolhido e, enquanto a caixa tiver esse texto, a última busca do aparelho e a busca salva levam o bairro e a cidade do OpenStreetMap (regra 364). A Política de Privacidade ("Mapa") diz que o texto vai à TomTom já enquanto se digita, com o ponto aproximado da cidade. Conferido com a TomTom de verdade: "Moema" sugere Moema (SP, com academia), Moema (MG), Parque Moema (Franca) e Vila Moema (Tubarão); "Vila Ol", Vila Olímpia de São Paulo; "Campin", Campinas - SP. Uso: 61 buscas nos últimos 30 dias, muito abaixo da cota grátis. Sem SQL. Testes `sugestoes-da-busca.js` (20) e `mesmo-nome.js` (21, com São Paulo, Lagoa da Prata, Rio e a cidade das preferências).
- 369 (16/12) — O "Procurar em" vira ajuda ("deixa ele um pouquinho secundário, não logo de cara, para ser como uma ajuda… se a pessoa pesquisar 2 vezes no mesmo lugar, aparecer um push, está com dificuldade de encontrar localização"), como a ajuda do Booking e do Airbnb a quem repete a busca. A linha da busca mostra só "A partir de …" (sem o botão da regra 367). `conferirMesmoLugar` (no fim do `doSearch` achado): a mesma busca duas vezes seguidas — o mesmo texto (`nomeDeLugar(state.termoBuscado)`), o mesmo ponto (menos de 1 km) e os mesmos filtros (`filtrosDaBusca`) — liga `state.pushMesmoLugar`; mudou o filtro (refinar), buscou outro lugar ou saiu da busca (ficha ou outra página: `zerarBuscasSemFicha` limpa `lugarDaBuscaAnterior`), a conta recomeça. O push `#push-mesmo-lugar` (no alto, como o da regra 181, que espera enquanto ele está aberto): "Está com dificuldade para achar o lugar?", "A busca está em Moema, São Paulo. Existe também Moema - MG." e os botões "Procurar em Moema - MG" (`#buscar-outro-lugar`) e "Usar minha localização"; sem outro lugar com o nome, "Use a localização do celular ou escreva o bairro com a cidade.", com "Usar minha localização" e "Falar com o chat de ajuda". Usado ou fechado, não volta nesta aba (`guiatennis_mesmo_lugar_v1` no sessionStorage). `ufDoTermo` também aceita o estado em maiúsculas depois de um espaço ("Moema MG"), sem valer para minúsculas ("Praca da Se" não é Sergipe). Sem SQL. `mesmo-nome.js` (30).
- 370 (16/12) — A lupa no lugar do alvo ("ao digitar algo na pesquisa o botão de localização mudar para a lupa que confirma a busca"), como o botão de buscar ao lado do campo no Google Maps e no Booking. `state.digitouNaBusca` liga no `oninput` do campo e desliga no começo do `doSearch` e do `useMyLocation`; com ele e texto no campo (`campoParaBuscar`), o `#locate-btn` (`botaoDoCampo`) vira a lupa branca no círculo verde (`.sc-locate-buscar`, `data-modo="buscar"`, "Buscar"), que busca como o "Buscar academias" (`cliqueNoBotaoDoCampo` fecha as sugestões e toca no `#search-btn`); sem texto, depois de buscar ou com o campo preenchido pela localização (o CEP do lugar, regra 279), volta o alvo ("Usar minha localização"). `trocarBotaoDoCampo` troca só o botão, sem redesenhar a página, e o campo segue com o foco. Sem SQL. Teste `botao-do-campo.js` (10).
- 371 (17/12) — A aba Planos do admin ("eu preciso de algum lugar para configurar os planos, preço, vantagens de cada um"), como os "entitlements" do Stripe e os planos do admin da Shopify. `planos_config` (basico, completo, premium: fotos, pessoas, contatos_extras, cancelamento, chegada, fotos_do_catalogo, sobre, numeros, gratis_por_enquanto) chega ao site pela `pagamento_de_teste()` (`state.precosDosPlanos.planos`); `configDoPlano` (com `PLANOS_PADRAO` sem o banco) alimenta `limitesDoPlano`, `PC_PLANOS` (getters), `PLANO_OPTS`, `completoGratis`, `pcRecursos()` (antes `PC_RECURSOS`), `doresDosPlanos` (as dores com `campo` vão para o plano de cima que melhora a vantagem), a Ajuda, o chat (`get r()`), o fim do cadastro e os Termos (`termosDeUso()` troca `<!--planos-->` e `<!--precos-->`; "Última atualização" 17/12/2026). A aba (`admPlanosHtml`, rascunho em `state.admPlanos`) valida, mostra o que muda num `confirm` e chama `salvar_planos` (só o admin; recusa aumentar o preço ou tirar vantagem de plano com assinatura paga, pelo aviso de 30 dias dos Termos); depois, `loadEverything()` corta as fichas de novo. Completo pago: `escolher_plano` recusa o Completo sem pagamento, e os gatilhos em `assinaturas` levam quem sai do Premium para o Básico; quem já está no Completo continua sem cobrança. Teste `planos-no-admin.js` (21) e a seção "Planos no admin" do `banco-emails.py`.
- 372 (17/12) — Ficha sem seção vazia ("na ficha qnd não tiver a informação preenchida não aparecer a seção vazia"), como o perfil de empresa do Google e o Booking: `fichaMostraOpcoes`/`fichaTemOpcoes` (valor, modalidade ou promoção) e `fichaMostraPolitica` (`temPolitica`) decidem a seção e a aba em `renderCourtPage` e `htSecoesDisponiveis`; `htPertoConteudo` sem lugar achado volta vazio para quem não é admin. Quem pode editar (`podeEditar`) vê `avisoDaSecaoVazia` com "Preencher agora". `htPolitica` segue com o aviso antigo na prévia do Parceiros. Teste `ficha-sem-secao-vazia.js` (8).

## 11. WhatsApp e mensagem para as academias

- No site, o contato do GuiaTennis aparece só com o nome e o logo pequeno
  ("Chat de ajuda", Instagram, E-mail); o WhatsApp do Breno fica atrás do
  chat de ajuda. Número e e-mail por escrito, só nos Termos e na
  Privacidade. **Sem mensagens automáticas** no WhatsApp Business.
- Mensagem para as academias (pedir horário, preços, cancelamento, como
  chegar, quadras, comodidades e até 5 fotos, oferecendo o QR code da
  ficha): o texto pronto está no histórico, seção 13.
