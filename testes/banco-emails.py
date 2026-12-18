#!/usr/bin/env python3
"""Confere os avisos por e-mail e as buscas salvas num Postgres local
(SQL 20261005150000_buscas_salvas e 20261005160000_avisos_por_email) e as
consultas do painel do admin (20261006120000_painel_do_admin) e a declaração
de quem pede uma academia (20261006130000_declaracao_ao_pedir) e a academia
nova que vai ao ar sozinha (20261006140000_academia_nova_no_ar) e a exclusão de
conta pelo admin (20261006150000_excluir_conta), a conta de jogador que vira
Parceiros (20261006160000), a data em que a ficha foi atualizada
(20261007120000_ficha_atualizada_em), o código só em disputa
(20261007130000_codigo_so_em_disputa), o código da disputa pelo WhatsApp
(20261007140000_codigo_pelo_whatsapp), a logo nos e-mails
(20261007150000_logo_nos_emails) e os acessos em todo plano
(20261007160000_acessos_em_todo_plano), os guardados na conta
(20261008130000_guardados_na_conta), as promoções (20261008140000_promocoes)
o pedido para tirar do guia (20261008150000_pedido_para_sair_do_guia), as
conversas do chat guardadas na conta (20261009120000_conversas_do_chat), o
lembrete de conferir a ficha (20261009130000_lembrete_de_conferir_a_ficha), o
lembrete do jogador que não entra há 3 meses (20261009140000_lembrete_de_volta),
o resumo do mês do Parceiros (20261009150000_resumo_do_mes), as falhas do
site (20261011120000_falhas_do_site) e os avisos para toda a equipe da
academia (20261013120000_avisos_para_toda_a_equipe,
20261013130000_cargo_no_aviso_de_pessoa_nova e 20261013140000_acessos_nos_emails)
o Premium nas recomendadas (20261014120000_premium_nas_recomendadas) a
última busca na conta (20261014130000_ultima_busca_na_conta) e o adicional de
Promoções (20261014140000_adicional_de_promocoes).

Não roda com os outros testes: precisa de um Postgres com a pasta
supabase/ aplicada (GUIATENNIS-CONTEXTO.md, seção 6, "Banco e login
locais" — aqui não precisa do GoTrue). O teste cria um cofre (vault), um
pg_net (net) e um relógio (cron) de mentira, que anotam o que o banco
pediu. Nunca aponte para o banco de verdade.

  BANCO_URL=postgresql://postgres@127.0.0.1:5433/postgres python3 testes/banco-emails.py

Cada consulta do site roda como o PostgREST: papel anon ou authenticated,
com os dados do login em request.jwt.claims.
"""
import json, os, subprocess, sys, uuid

BANCO = os.environ["BANCO_URL"]
if "supabase" in BANCO:
    sys.exit("Este teste é só para o Postgres local.")
ADMIN = "guiatennis1@gmail.com"
PINHEIROS = "00000000-0000-4000-8000-000000000001"   # aulas e locação, saibro
MOEMA = "00000000-0000-4000-8000-000000000002"       # locação, rápida
falhas = 0


def ok(cond, msg):
    global falhas
    if not cond:
        falhas += 1
    print(("OK    " if cond else "FALHA ") + msg)


def sql(texto, papel=None, user=None, email=None, amr=None):
    """Devolve (ok, saída). Com papel, roda como o site."""
    prefixo = ""
    if papel:
        c = {"role": papel}
        if user:
            c["sub"] = user
        if email:
            c["email"] = email
        if amr:
            c["amr"] = [{"method": amr}]
        prefixo = f"set local role {papel}; set local request.jwt.claims = '{json.dumps(c)}'; "
    r = subprocess.run(["psql", BANCO, "-X", "-q", "-At", "-v", "ON_ERROR_STOP=1", "-1", "-c", prefixo + texto],
                       capture_output=True, text=True)
    saida = (r.stdout + r.stderr).strip()
    return r.returncode == 0, "\n".join(l for l in saida.splitlines() if l and not l.startswith("WARNING") and not l.startswith("NOTICE"))


def um(texto, **kw):
    certo, saida = sql(texto, **kw)
    if not certo:
        print("      erro: " + saida)
    return saida.splitlines()[-1] if certo and saida else ("" if certo else None)


def fila(where="true"):
    return um(f"select count(*) from public.emails_a_enviar where {where}")


# Cofre, pg_net e relógio de mentira ---------------------------------------
sql("""
create schema if not exists vault;
create table if not exists vault.secrets (id uuid primary key default gen_random_uuid(), name text unique, secret text, description text);
create or replace view vault.decrypted_secrets as select id, name, secret as decrypted_secret from vault.secrets;
create or replace function vault.create_secret(new_secret text, new_name text default null, new_description text default '', new_key_id uuid default null)
  returns uuid language sql as $$ insert into vault.secrets (name, secret, description) values (new_name, new_secret, new_description) returning id $$;
create or replace function vault.update_secret(secret_id uuid, new_secret text default null, new_name text default null, new_description text default null, new_key_id uuid default null)
  returns void language sql as $$ update vault.secrets set secret = coalesce(new_secret, secret) where id = secret_id $$;
create schema if not exists net;
create table if not exists net.pedidos (id bigserial primary key, url text, body jsonb, headers jsonb);
create table if not exists net._http_response (id bigint primary key, status_code int, content text, error_msg text, timed_out boolean, created timestamptz default now());
create or replace function net.http_post(url text, body jsonb default '{}', params jsonb default '{}', headers jsonb default '{}', timeout_milliseconds integer default 5000)
  returns bigint language sql as $$ insert into net.pedidos (url, body, headers) values (url, body, headers) returning id $$;
""")
# O que uma rodada anterior deixou: contas, academias e avaliações do teste.
sql("delete from public.avaliacoes where contato_autor like '%@exemplo.com' or (user_id is null and autor_oculto);"
    "delete from auth.users where email like '%@exemplo.com';"
    "delete from public.academias where id::text not like '00000000-0000-4000-8000-%';")
sql("delete from vault.secrets; truncate net.pedidos, net._http_response; truncate public.emails_a_enviar;"
    "update public.academias set publicada_em = coalesce(created_at, now()) - interval '60 days' where status = 'published';"
    "update public.emails_configuracao set site = 'https://guiatennis.com.br', prefixo = '';")


# Contas ---------------------------------------------------------------------
def login(email):
    uid = str(uuid.uuid4())
    sql(f"insert into auth.users (id, email, aud, role) values ('{uid}', '{email}', 'authenticated', 'authenticated')")
    return uid


def jogador(nome, email, confirmado=True, **colunas):
    uid = login(email)
    extra = "".join(f", {k}" for k in colunas)
    valores = "".join(f", {v}" for v in colunas.values())
    sql(f"insert into public.jogadores (user_id, nome, email, email_confirmado_em{extra}) values "
        f"('{uid}', '{nome}', '{email}', {'now()' if confirmado else 'null'}{valores})")
    return uid


def parceiro(nome, email, academia=None, papel="principal", confirmado=True):
    uid = login(email)
    sql(f"insert into public.academia_acessos (user_id, usuario, nome_responsavel, cargo, email, whatsapp, email_confirmado_em, academia_id, papel) values "
        f"('{uid}', '{email}', '{nome}', 'Dono(a)', '{email}', '11999990000', {'now()' if confirmado else 'null'}, "
        f"{repr(academia) if academia else 'null'}, '{papel}')")
    if academia:
        sql(f"insert into public.academia_vinculos (user_id, academia_id, papel) values ('{uid}', '{academia}', '{papel}') on conflict do nothing")
    return uid


sufixo = uuid.uuid4().hex[:6]
dono = parceiro("Ana Dona", f"ana{sufixo}@exemplo.com", PINHEIROS)
equipe_sem = parceiro("Beto Sem", f"beto{sufixo}@exemplo.com", PINHEIROS, "equipe", confirmado=False)
carla = jogador("Carla Jogadora", f"carla{sufixo}@exemplo.com")

# 1. Avaliação nova ----------------------------------------------------------
print("\n# Avaliação nova")
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{PINHEIROS}', 2, 'Quadra boa, mas <b>demorou</b> & atrasou')",
                   papel="authenticated", user=carla, email=f"carla{sufixo}@exemplo.com")
ok(certo, "jogadora avalia normalmente (o aviso não atrapalha)" + ("" if certo else ": " + saida))
ok(fila("tipo = 'avaliacao'") == "1", "um aviso de avaliação: só para quem confirmou o e-mail")
linha = um(f"select para || '|' || assunto from public.emails_a_enviar where tipo = 'avaliacao'")
ok(linha == f"ana{sufixo}@exemplo.com|Academia Exemplo Pinheiros recebeu uma avaliação nova (2 de 5)", "vai para a dona, com a nota no assunto: " + str(linha))
html = um("select html from public.emails_a_enviar where tipo = 'avaliacao'") or ""
ok("&lt;b&gt;demorou&lt;/b&gt; &amp; atrasou" in html and "<b>demorou" not in html, "comentário escapado no HTML")
ok("Pedir análise" in html, "nota baixa lembra o Pedir análise")
ok("/parceiros/painel?utm_source=Email-avaliacao" in html, "botão leva ao painel, com a etiqueta do e-mail")
ok("parar-avisos=" in html and "aviso=parceiros" in html, "rodapé com o link para parar os avisos")
ok(um("select texto like '%★★☆☆☆ (2 de 5)%' and texto not like '%&lt;%' from public.emails_a_enviar where tipo = 'avaliacao'") == "t",
   "versão em texto com as estrelas, sem HTML")

# Sem a fila, a avaliação continua entrando.
sql("alter table public.emails_a_enviar rename to emails_a_enviar_x")
outro = jogador("Davi Jogador", f"davi{sufixo}@exemplo.com")
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars) values ('{PINHEIROS}', 5)",
                   papel="authenticated", user=outro, email=f"davi{sufixo}@exemplo.com")
sql("alter table public.emails_a_enviar_x rename to emails_a_enviar")
ok(certo, "sem a fila, avaliar continua funcionando" + ("" if certo else ": " + saida))

# 2. Pedido de acesso -------------------------------------------------------
print("\n# Pedido de acesso")
novo = parceiro("Edu Novo", f"edu{sufixo}@exemplo.com")
certo, saida = sql(f"select public.pedir_para_administrar('{PINHEIROS}')", papel="authenticated", user=novo, email=f"edu{sufixo}@exemplo.com")
ok(certo, "pedido para academia com responsável" + ("" if certo else ": " + saida))
ok(um(f"select para from public.emails_a_enviar where tipo = 'pedido_responsavel'") == f"ana{sufixo}@exemplo.com", "o responsável recebe o pedido")
ok(um("select assunto from public.emails_a_enviar where tipo = 'pedido_responsavel'") == "Edu Novo pediu acesso à Academia Exemplo Pinheiros", "assunto com quem pediu")
ok("/parceiros/acessos" in (um("select html from public.emails_a_enviar where tipo = 'pedido_responsavel'") or ""), "botão leva a Acessos (antes Pessoas, SQL 20261013140000)")
sql(f"select public.cancelar_meu_pedido('{PINHEIROS}')", papel="authenticated", user=novo)
sql(f"select public.pedir_para_administrar('{PINHEIROS}')", papel="authenticated", user=novo)
ok(fila("tipo = 'pedido_responsavel'") == "1", "cancelar e pedir de novo no mesmo dia não manda outro e-mail")

certo, saida = sql(f"select public.pedir_para_administrar('{MOEMA}')", papel="authenticated", user=novo)
ok(um(f"select para from public.emails_a_enviar where tipo = 'pedido_guiatennis'") == ADMIN, "academia sem responsável: o aviso vai para o GuiaTennis")
ok(um("select texto like '%WhatsApp 11999990000%' from public.emails_a_enviar where tipo = 'pedido_guiatennis'") == "t", "com o WhatsApp de quem pediu")

# 3. Pedido aceito ------------------------------------------------------------
print("\n# Pedido aceito")
sql(f"update public.academia_acessos set academia_id = '{PINHEIROS}' where user_id = '{dono}'")
certo, saida = sql(f"select public.responder_pedido_de_acesso('{novo}', true)", papel="authenticated", user=dono)
ok(certo, "responsável aceita" + ("" if certo else ": " + saida))
ok(um("select para || '|' || assunto from public.emails_a_enviar where tipo = 'pedido_aceito'") == f"edu{sufixo}@exemplo.com|Pronto: você já administra a Academia Exemplo Pinheiros",
   "quem pediu recebe o \"Pronto\"")
# Quem confirma pelo próprio código não recebe (já viu na tela).
codigo = um(f"select public.gerar_codigo_do_pedido('{novo}', '{MOEMA}')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
ok(um(f"select public.confirmar_meu_codigo('{codigo}', '{MOEMA}')", papel="authenticated", user=novo) == "ok", "quem pediu digita o código")
ok(fila("tipo = 'pedido_aceito'") == "1", "quem digitou o código não recebe o \"Pronto\" (já viu na tela)")

# 4. Vou viajar ---------------------------------------------------------------
print("\n# Vou viajar")
fabi = jogador("Fabi Viajante", f"fabi{sufixo}@exemplo.com")
sql(f"update public.jogadores set avisos_viagem = true, viagem_uf = 'SP', viagem_cidade = 'São Paulo', viagem_ida = current_date + 20, viagem_volta = current_date + 23 where user_id = '{fabi}'",
    papel="authenticated", user=fabi)
ok(fila("tipo = 'viagem'") == "0", "viagem daqui a 20 dias: ainda não")
sql(f"update public.jogadores set viagem_ida = current_date + 5, viagem_volta = current_date + 8 where user_id = '{fabi}'", papel="authenticated", user=fabi)
ok(fila("tipo = 'viagem'") == "1", "viagem daqui a 5 dias: o aviso sai ao salvar")
assunto = um("select assunto from public.emails_a_enviar where tipo = 'viagem'")
ok(assunto == "Sua viagem para São Paulo: 3 academias de tênis para jogar", "assunto com quantas academias (sem a pausada nem a pendente): " + str(assunto))
html = um("select html from public.emails_a_enviar where tipo = 'viagem'") or ""
ok("/academia/academia-exemplo-pinheiros-" in html and "utm_source=Email-viagem" in html, "cada academia com link para a ficha")
ok("Pausada" not in html and "Pendente" not in html, "sem a academia pausada e sem a pendente")
ok("/quadras/sao-paulo?utm_source=Email-viagem" in html, "botão para a página da cidade")
ok(" a " in (um("select public.datas_da_viagem(current_date + 5, current_date + 8)") or ""), "datas por extenso")
sql(f"update public.jogadores set viagem_volta = current_date + 9 where user_id = '{fabi}'", papel="authenticated", user=fabi)
sql("select public.preparar_aviso_de_viagem(null)")
ok(fila("tipo = 'viagem'") == "1", "a mesma viagem não recebe de novo")
sql(f"update public.jogadores set viagem_cidade = 'Ubatuba', viagem_ida = null, viagem_volta = null where user_id = '{fabi}'", papel="authenticated", user=fabi)
ok(fila("tipo = 'viagem'") == "1", "cidade sem academia no guia: espera")
gabi = jogador("Gabi Sem Confirmar", f"gabi{sufixo}@exemplo.com", confirmado=False)
sql(f"update public.jogadores set avisos_viagem = true, viagem_uf = 'SP', viagem_cidade = 'São Paulo' where user_id = '{gabi}'", papel="authenticated", user=gabi)
ok(fila(f"para = 'gabi{sufixo}@exemplo.com'") == "0", "e-mail não confirmado não recebe")
sql(f"select public.confirmar_meu_email()", papel="authenticated", user=gabi, amr="otp")
ok(fila(f"para = 'gabi{sufixo}@exemplo.com' and tipo = 'viagem'") == "1", "ao confirmar o e-mail, a viagem sem data recebe na hora")

# 5. Buscas salvas ---------------------------------------------------------------
print("\n# Buscas salvas")
hugo = jogador("Hugo Buscador", f"hugo{sufixo}@exemplo.com")
busca = ("insert into public.buscas_salvas (user_id, termo, bairro, cidade, lat, lng, filtros, link, avisar) values "
         f"('{hugo}', 'Moema, São Paulo', 'Moema', 'São Paulo', -23.60123456, -46.66543210, "
         "'{\"piso\": [\"rapida\"], \"distancia\": 5}', '/busca?q=Moema,+S%C3%A3o+Paulo&piso=rapida&distancia=5', true) returning id")
id_busca = um(busca, papel="authenticated", user=hugo)
ok(bool(id_busca), "jogador salva a busca")
ok(um(f"select lat || ',' || lng from public.buscas_salvas where id = '{id_busca}'") == "-23.601,-46.665", "o ponto fica arredondado (~100 m)")
certo, _ = sql(busca, papel="authenticated", user=hugo)
ok(not certo, "a mesma busca não entra duas vezes")
certo, _ = sql(busca.replace("'/busca?q=Moema", "'https://golpe.com/?q=Moema"), papel="authenticated", user=hugo)
ok(not certo, "link que não é busca do site é recusado")
ok(um(f"select count(*) from public.buscas_salvas", papel="authenticated", user=carla) == "0", "outra conta não vê as buscas")
certo, _ = sql(busca.replace(f"('{hugo}'", f"('{carla}'"), papel="authenticated", user=hugo)
ok(not certo, "não salva busca em nome de outra conta")
certo, _ = sql(busca.replace(f"('{hugo}'", f"('{dono}'"), papel="authenticated", user=dono)
ok(not certo, "conta de academia não salva busca")
certo, _ = sql(f"update public.buscas_salvas set avisada_ate = now() where id = '{id_busca}'", papel="authenticated", user=hugo)
ok(not certo, "o site só muda o aviso da busca, mais nada")
for i in range(19):
    sql(busca.replace("distancia=5'", f"distancia=5&n={i}'"), papel="authenticated", user=hugo)
certo, saida = sql(busca.replace("distancia=5'", "distancia=5&n=x'"), papel="authenticated", user=hugo)
ok(not certo and "20 buscas" in saida, "até 20 buscas por conta")
sql(f"delete from public.buscas_salvas where user_id = '{hugo}' and id <> '{id_busca}'", papel="authenticated", user=hugo)
ok(um(f"select count(*) from public.buscas_salvas where user_id = '{hugo}'") == "1", "a própria conta apaga as buscas")

# 6. Academias novas -----------------------------------------------------------
print("\n# Academias novas")
iara = jogador("Iara Cidade", f"iara{sufixo}@exemplo.com", avisos_academias="true", cidade="'Sao Paulo'",
               avisos_mudados_em="now() - interval '2 days'")
sql("update public.buscas_salvas set avisar_desde = now() - interval '2 days' where id = '%s'" % id_busca)


def academia_nova(nome, lat, lng, pisos, cidade="São Paulo"):
    i = um(f"insert into public.academias (name, cidade, bairro, lat, lng, pisos, modalidades, cobertura, status) values "
           f"('{nome}', '{cidade}', 'Moema', {lat}, {lng}, '{json.dumps(pisos)}', '[\"locacao\"]', '[\"coberta\"]', 'pending') returning id",
           papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
    sql(f"update public.academias set status = 'published' where id = '{i}'", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
    return i


perto = academia_nova("Arena Nova <Moema>", -23.603, -46.664, ["rapida"])
ok(um(f"select publicada_em is not null from public.academias where id = '{perto}'") == "t", "publicar marca quando a academia entrou")
academia_nova("Saibro Novo Moema", -23.602, -46.666, ["saibro"])
academia_nova("Rápida Longe", -23.40, -46.40, ["rapida"], cidade="Guarulhos")
sql("select public.preparar_avisos_de_academias_novas()")
ok(fila(f"para = 'iara{sufixo}@exemplo.com' and tipo = 'academias_novas'") == "1", "cidade da conta (sem acento): recebe")
assunto = um(f"select assunto from public.emails_a_enviar where para = 'iara{sufixo}@exemplo.com' and tipo = 'academias_novas'")
ok(assunto == "2 academias novas no GuiaTennis", "as duas de São Paulo, não a de Guarulhos: " + str(assunto))
html = um(f"select html from public.emails_a_enviar where para = 'hugo{sufixo}@exemplo.com' and tipo = 'academias_novas'") or ""
ok("Arena Nova &lt;Moema&gt;" in html, "busca salva: a academia nova perto, com piso rápido (nome escapado)")
ok("Saibro Novo" not in html and "Longe" not in html, "busca salva: sem a de saibro e sem a de longe")
ok("Na sua busca" in html and "/busca?q=Moema" in html, "seção da busca com o link dela")
ok(um(f"select assunto from public.emails_a_enviar where para = 'hugo{sufixo}@exemplo.com' and tipo = 'academias_novas'") == "Academia nova no GuiaTennis: Arena Nova <Moema>",
   "uma só: o nome no assunto")
ok(fila(f"para = 'carla{sufixo}@exemplo.com' and tipo = 'academias_novas'") == "0", "sem o aviso ligado, nada")
# A página da cidade salva (sem ponto) vale a cidade inteira.
leo = jogador("Leo Cidade", f"leo{sufixo}@exemplo.com")
certo, saida = sql("insert into public.buscas_salvas (user_id, termo, cidade, link, avisar) values "
                   f"('{leo}', 'São Paulo', 'São Paulo', '/quadras/sao-paulo', true)", papel="authenticated", user=leo)
ok(certo, "a página da cidade se salva como busca" + ("" if certo else ": " + saida))
sql(f"update public.buscas_salvas set avisar_desde = now() - interval '2 days' where user_id = '{leo}'")
sql(f"update public.emails_a_enviar set chave = chave || ':antes' where tipo = 'academias_novas'")
sql(f"update public.jogadores set academias_avisadas_ate = null where user_id in ('{iara}')")
sql("select public.preparar_avisos_de_academias_novas()")
ok(um(f"select assunto from public.emails_a_enviar where para = 'leo{sufixo}@exemplo.com'") == "2 academias novas no GuiaTennis",
   "busca da cidade: as academias novas da cidade inteira")
ok("/quadras/sao-paulo?utm_source=Email-academias-novas" in (um(f"select html from public.emails_a_enviar where para = 'leo{sufixo}@exemplo.com'") or ""),
   "com o link da página da cidade")
sql(f"delete from public.emails_a_enviar where para in ('leo{sufixo}@exemplo.com', 'iara{sufixo}@exemplo.com') and chave not like '%:antes'")
sql("update public.emails_a_enviar set chave = replace(chave, ':antes', '') where tipo = 'academias_novas'")
sql("select public.preparar_avisos_de_academias_novas()")
ok(fila("tipo = 'academias_novas'") == "2", "rodar de novo não repete")
sql(f"update public.academias set publicada_em = now() - interval '1 hour' where id = '{perto}'")
sql("update public.emails_a_enviar set chave = chave || ':ontem' where tipo = 'academias_novas'")
sql("select public.preparar_avisos_de_academias_novas()")
ok(fila("tipo = 'academias_novas'") == "2", "academia já avisada não volta no dia seguinte")

# 7. Envio -----------------------------------------------------------------------
print("\n# Envio pelo Resend")
ok(um("select public.enviar_emails()") == "0", "sem a chave: nada sai, tudo fica na fila")
ok(um("select public.configurar_emails('re_teste_123', 'https://deploy-preview-5--exemplo.netlify.app/')") == "chave do Resend guardada", "o GitHub guarda a chave")
ok(um("select public.configurar_emails('re_teste_456', null)") == "chave do Resend guardada", "trocar a chave")
ok(um("select count(*) from vault.secrets where name = 'resend_api_key' and secret = 're_teste_456'") == "1", "uma chave só no cofre")
ok(um("select prefixo = '[Teste] ' from public.emails_configuracao") == "t", "banco de teste: assunto com [Teste]")
ok(um("select public.site_dos_emails()") == "https://deploy-preview-5--exemplo.netlify.app", "banco de teste: os links novos apontam para a prévia")
certo, _ = sql("select public.configurar_emails('x', null)", papel="authenticated", user=hugo)
ok(not certo, "o site não mexe na chave")
certo, _ = sql("select public.enviar_emails()", papel="anon")
ok(not certo, "o visitante não dispara o envio")
certo, _ = sql("select count(*) from public.emails_a_enviar", papel="authenticated", user=dono)
ok(not certo, "ninguém de fora lê a fila")
total = int(fila("enviado_em is null"))
ok(um("select public.enviar_emails()") == "2", "manda dois por vez")
pedido = um("select body::text || '|' || headers::text from net.pedidos order by id limit 1") or ""
corpo, cab = pedido.split("|", 1)
corpo, cab = json.loads(corpo), json.loads(cab)
ok(cab.get("Authorization") == "Bearer re_teste_456" and cab.get("Idempotency-Key", "").startswith("guiatennis-"), "chave e idempotência no cabeçalho")
ok(corpo["from"] == "GuiaTennis <nao-responda@guiatennis.com.br>" and corpo["subject"].startswith("[Teste] "), "remetente e assunto")
ok("List-Unsubscribe" in json.dumps(corpo.get("headers", {})), "cabeçalho para descadastrar")
ids = um("select string_agg(pedido_id::text, ',' order by pedido_id) from public.emails_a_enviar where pedido_id is not null").split(",")
sql(f"insert into net._http_response (id, status_code, content) values ({ids[0]}, 200, '{{\"id\":\"abc-123\"}}'), ({ids[1]}, 429, 'rate limit')")
ok(um("select public.enviar_emails()") == "2", "lê as respostas e manda os próximos")
ok(um("select resend_id from public.emails_a_enviar where enviado_em is not null") == "abc-123", "o que deu certo fica como enviado")
ok(um(f"select tentativas || ' ' || erro from public.emails_a_enviar where pedido_id is null and erro like '429%'") is not None, "429 volta para a fila")
ok(um("select tentativas from public.emails_a_enviar where erro like '429%'") == "1", "429 não conta como tentativa (só a nova)")
sql("update public.emails_a_enviar set pedido_id = null, tentativas = 5, erro = '422 e-mail inválido' where enviado_em is null and erro like '429%'")
ok(um("select count(*) from public.emails_a_enviar where tentativas >= 5 and enviado_em is null") == "1", "depois de 5 tentativas, desiste")

# 8. Parar os avisos pelo link ---------------------------------------------------
print("\n# Parar os avisos")
token = um(f"select token_avisos from public.jogadores where user_id = '{hugo}'")
ok(um(f"select public.parar_avisos('{token}', 'novas')", papel="anon") == "novas", "o link do e-mail para os avisos de academias novas, sem entrar")
ok(um(f"select count(*) from public.buscas_salvas where user_id = '{hugo}' and avisar") == "0", "as buscas salvas param de avisar (e continuam salvas)")
ok(um(f"select public.parar_avisos('{uuid.uuid4()}', 'novas')", papel="anon") == "", "link inventado não faz nada")
token = um(f"select token_avisos from public.jogadores where user_id = '{fabi}'")
ok(um(f"select public.parar_avisos('{token}', 'viagem')", papel="anon") == "viagem", "parar os avisos de viagem")
ok(um(f"select avisos_viagem from public.jogadores where user_id = '{fabi}'") == "f", "aviso de viagem desligado")
token = um(f"select token_avisos from public.academia_acessos where user_id = '{dono}'")
ok(um(f"select public.parar_avisos('{token}', 'parceiros')", papel="anon") == "parceiros", "a academia para os avisos pelo link")
antes = fila(f"tipo = 'avaliacao' and para = 'ana{sufixo}@exemplo.com'")
jota = jogador("Jota Jogador", f"jota{sufixo}@exemplo.com")
sql(f"insert into public.avaliacoes (academia_id, stars) values ('{PINHEIROS}', 4)", papel="authenticated", user=jota)
ok(fila(f"tipo = 'avaliacao' and para = 'ana{sufixo}@exemplo.com'") == antes, "quem parou não recebe mais")
ok(fila(f"tipo = 'avaliacao' and para = 'edu{sufixo}@exemplo.com'") == "1", "quem entrou na equipe e tem o e-mail confirmado recebe")
certo, _ = sql("select public.mudar_avisos_dos_parceiros(true)", papel="authenticated", user=dono)
ok(certo and um(f"select avisos_por_email from public.academia_acessos where user_id = '{dono}'") == "t", "no Perfil dos Parceiros, liga de novo")
certo, _ = sql("select public.mudar_avisos_dos_parceiros(true)", papel="authenticated", user=hugo)
ok(not certo, "jogador não mexe nos avisos dos Parceiros")

# 9. Situação para o admin -------------------------------------------------------
print("\n# Situação no painel do admin")
s = um("select public.situacao_dos_emails()::text", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
s = json.loads(s) if s else {}
ok(s.get("chave") is True and s.get("envio") is True and s.get("relogio") is False, "admin vê a chave, o envio e o relógio (desligado aqui)")
ok(s.get("enviados_7_dias") == 1 and s.get("falharam") == 1, "e quantos saíram e quantos falharam")
certo, _ = sql("select public.situacao_dos_emails()", papel="authenticated", user=hugo)
ok(not certo, "só o admin vê")

# 10. Conta do Parceiros também joga ---------------------------------------------
print("\n# Conta do GuiaTennis Parceiros no site dos jogadores")
certo, _ = sql(f"insert into public.avaliacoes (academia_id, stars) values ('{MOEMA}', 5)", papel="authenticated", user=dono)
ok(not certo, "antes de ativar a parte de jogador, não avalia")
ok(um("select nome || '|' || email || '|' || (email_confirmado_em is not null) from public.ativar_conta_de_jogador()", papel="authenticated", user=dono)
   == f"Ana Dona|ana{sufixo}@exemplo.com|true", "o site ativa a parte de jogador com o nome e o e-mail do Parceiros")
ok(um("select count(*) from public.ativar_conta_de_jogador()", papel="authenticated", user=dono) == "1"
   and um(f"select count(*) from public.jogadores where user_id = '{dono}'") == "1", "ativar de novo não duplica")
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{MOEMA}', 5, 'Ótima')", papel="authenticated", user=dono)
ok(certo, "avalia outra academia normalmente" + ("" if certo else ": " + saida))
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars) values ('{PINHEIROS}', 5)", papel="authenticated", user=dono)
ok(not certo and "administra essa academia" in saida, "não avalia a academia que administra")
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars, contato_autor) values ('{PINHEIROS}', 5, 'ana{sufixo}@exemplo.com')",
                   papel="authenticated", user=jogador("Kiko Jogador", f"kiko{sufixo}@exemplo.com"))
ok(not certo and "própria academia" in saida, "o contato de quem administra a academia também não avalia ela")
certo, _ = sql(busca.replace(f"('{hugo}'", f"('{dono}'"), papel="authenticated", user=dono)
ok(certo, "salva busca como qualquer jogador")
# Desde 23/10/2026 (SQL 20261023120000), excluir pelo site dos jogadores
# exclui a conta inteira, também no Parceiros (seção 23). Aqui a parte de
# jogador sai direto no banco, para os testes seguintes seguirem com a dona.
sql(f"delete from public.buscas_salvas where user_id = '{dono}'; delete from public.jogadores where user_id = '{dono}'")

# 11. Painel do admin (SQL 20261006120000) --------------------------------------
print("\n# Painel do admin")
n = um("select public.numeros_das_contas_admin()", papel="authenticated", user="00000000-0000-4000-8000-0000000000ad", email=ADMIN)
n = json.loads(n) if n else {}
ok(n.get("jogadores") == int(um("select count(*) from public.jogadores")) and n.get("buscas_salvas") == int(um("select count(*) from public.buscas_salvas"))
   and n.get("contas_parceiros") == int(um("select count(*) from public.academia_acessos")), "admin: os números das contas batem com as tabelas — " + json.dumps(n))
certo, _ = sql("select public.numeros_das_contas_admin()", papel="authenticated", user=hugo)
ok(not certo, "os números das contas são só do admin")
ok(um("select count(*) from public.emails_recentes_admin(500)", papel="authenticated", user="00000000-0000-4000-8000-0000000000ad", email=ADMIN)
   == um("select count(*) from public.emails_a_enviar"), "admin vê os últimos e-mails da fila")
ok(um("select count(*) from public.emails_recentes_admin()", papel="authenticated", user=hugo) == "0", "quem não é admin não vê nenhum")
certo, _ = sql("select * from public.emails_recentes_admin()", papel="anon")
ok(not certo, "visitante nem chama")
falhou = um("select id from public.emails_a_enviar where enviado_em is null and erro is not null limit 1")
if falhou:
    certo, _ = sql(f"select public.reenviar_email_admin('{falhou}')", papel="authenticated", user=hugo)
    ok(not certo, "só o admin manda de novo")
    certo, _ = sql(f"select public.reenviar_email_admin('{falhou}')", papel="authenticated", user="00000000-0000-4000-8000-0000000000ad", email=ADMIN)
    ok(certo and um(f"select tentativas || '|' || coalesce(erro, '') from public.emails_a_enviar where id = '{falhou}'") == "0|", "admin: o e-mail que não saiu volta para a fila")
else:
    ok(False, "faltou um e-mail que não saiu para testar o reenviar")

# 12. Declaração ao pedir (SQL 20261006130000) -----------------------------------
print("\n# Declaração de quem pede uma academia")
decl = parceiro("Dora Declara", f"dora{sufixo}@exemplo.com")
certo, saida = sql(f"select public.pedir_para_administrar('{MOEMA}', false)", papel="authenticated", user=decl)
ok(not certo and "marque a declaração" in saida, "sem marcar a declaração, o pedido não vai")
certo, saida = sql(f"select public.pedir_para_administrar('{MOEMA}', true)", papel="authenticated", user=decl)
ok(certo and um(f"select declarou_em is not null from public.pedidos_de_acesso where user_id = '{decl}' and academia_id = '{MOEMA}'") == "t",
   "com a declaração marcada, o banco guarda quando" + ("" if certo else ": " + saida))
certo, _ = sql(f"select public.pedir_para_administrar('{MOEMA}')", papel="authenticated", user=decl)
ok(certo and um(f"select declarou_em is not null from public.pedidos_de_acesso where user_id = '{decl}' and academia_id = '{MOEMA}'") == "t",
   "o site antigo (sem a caixinha) ainda pede, e a hora da declaração fica")
certo, saida = sql("insert into public.academias (name, cidade, bairro, status, source) values ('Quadra Dora', 'São Paulo', 'Lapa', 'pending', 'custom')", papel="authenticated", user=decl)
nova = um("select id from public.academias where name = 'Quadra Dora' order by created_at desc limit 1")
ok(certo and nova and um(f"select declarou_em is not null from public.pedidos_de_acesso where user_id = '{decl}' and academia_id = '{nova}'") == "t",
   "academia nova da conta: o pedido sai com a hora da declaração" + ("" if certo else ": " + saida))

# 13. Academia nova da conta vai ao ar sozinha (SQL 20261006140000) --------------
print("\n# Academia nova da conta vai ao ar sozinha")
eva = parceiro("Eva Nova", f"eva{sufixo}@exemplo.com")
sql(f"update public.academia_acessos set dados_completos_em = now() where user_id = '{eva}'")
nova_sql = "insert into public.academias (name, cidade, bairro, status, source) values ('{n}', 'São Paulo', 'Lapa', 'pending', 'custom')"
certo, saida = sql(nova_sql.format(n="Quadra Eva 1"), papel="authenticated", user=eva)
e1 = um("select id from public.academias where name = 'Quadra Eva 1'")
ok(certo and um(f"select status || '|' || confirmada || '|' || (revisar_desde is not null) || '|' || (publicada_em is not null) from public.academias where id = '{e1}'") == "published|true|true|true",
   "conta com e-mail confirmado: a academia nova vai ao ar na hora, confirmada e para o admin revisar" + ("" if certo else ": " + saida))
ok(um(f"select papel || '|' || (declarou_em is not null) from public.academia_vinculos where user_id = '{eva}' and academia_id = '{e1}'") == "principal|true"
   and um(f"select count(*) from public.pedidos_de_acesso where user_id = '{eva}'") == "0"
   and um(f"select academia_id from public.academia_acessos where user_id = '{eva}'") == e1,
   "a conta já administra a academia, como responsável, com a hora da declaração, sem pedido")
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'academia_no_ar' and chave = 'no-ar:{e1}' and assunto like 'Academia nova no ar: Quadra Eva 1'") == "1",
   "o admin recebe o e-mail \"Academia nova no ar\"")
admin_jwt = dict(papel="authenticated", user="00000000-0000-4000-8000-0000000000ad", email=ADMIN)
ok(um(f"select nome || '|' || quem || '|' || (declarou_em is not null) from public.academias_para_revisar_admin() where id = '{e1}'", **admin_jwt) == "Quadra Eva 1|Eva Nova|true",
   "o painel do admin lista a academia para revisar, com quem cadastrou")
ok(um("select count(*) from public.academias_para_revisar_admin()", papel="authenticated", user=eva) == "0", "quem não é admin não vê a lista")
certo, _ = sql(f"select public.marcar_academia_revisada('{e1}')", papel="authenticated", user=eva)
ok(not certo, "só o admin marca como revisada")
certo, _ = sql(f"select public.marcar_academia_revisada('{e1}')", **admin_jwt)
ok(certo and um(f"select revisar_desde is null from public.academias where id = '{e1}'") == "t", "admin marca como revisada e ela sai da lista")
certo, _ = sql(f"update public.academias set status = 'pending', revisar_desde = now() where id = '{e1}'", papel="authenticated", user=eva)
ok(um(f"select status || '|' || (revisar_desde is null) from public.academias where id = '{e1}'") == "published|true", "a academia continua sem mexer na situação nem na revisão da própria ficha")
for i in (2, 3):
    sql(nova_sql.format(n=f"Quadra Eva {i}"), papel="authenticated", user=eva)
certo, _ = sql(nova_sql.format(n="Quadra Eva 4"), papel="authenticated", user=eva)
e4 = um("select id from public.academias where name = 'Quadra Eva 4'")
# Sem o limite de 3 em 24 horas (SQL 20261007130000).
ok(certo and um(f"select status from public.academias where id = '{e4}'") == "published"
   and um(f"select count(*) from public.pedidos_de_acesso where user_id = '{eva}' and academia_id = '{e4}'") == "0",
   "a 4ª academia nova em 24 horas também vai ao ar (sem limite)")
semconf = parceiro("Ivo Sem Confirmar", f"ivo{sufixo}@exemplo.com", confirmado=False)
sql(f"update public.academia_acessos set dados_completos_em = now() where user_id = '{semconf}'")
sql(nova_sql.format(n="Quadra Ivo"), papel="authenticated", user=semconf)
ok(um("select status from public.academias where name = 'Quadra Ivo'") == "pending", "sem o e-mail confirmado, a academia nova espera o GuiaTennis")

# 14. O admin exclui a conta de quem descumprir os Termos (SQL 20261006150000) --
print("\n# Admin exclui conta")
zeca_email = f"zeca{sufixo}@exemplo.com"
zeca = jogador("Zeca Viola", zeca_email)
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{MOEMA}', 1, 'Ofensa')", papel="authenticated", user=zeca)
ok(certo, "o jogador avalia" + ("" if certo else ": " + saida))
certo, _ = sql(f"select public.excluir_conta_admin('{zeca}', 'Avaliação ofensiva', false)", papel="authenticated", user=hugo)
ok(not certo, "só o admin exclui conta")
certo, saida = sql(f"select public.excluir_conta_admin('{zeca}', 'x', false)", **admin_jwt)
ok(not certo and "motivo" in saida, "sem motivo, não exclui")
certo, saida = sql(f"select public.excluir_conta_admin('{zeca}', 'Avaliação ofensiva', false)", **admin_jwt)
ok(certo and um(f"select count(*) from auth.users where id = '{zeca}'") == "0" and um(f"select count(*) from public.jogadores where user_id = '{zeca}'") == "0",
   "admin exclui a conta do jogador" + ("" if certo else ": " + saida))
ok(um("select count(*) from public.avaliacoes where comment = 'Ofensa' and user_id is null and autor_oculto and nome_autor is null and contato_autor is null") == "1",
   "sem marcar, a avaliação fica, sem a ligação, sem o nome e sem o e-mail: \"Usuário do GuiaTennis\" (SQL 20261027120000)")
ok(um(f"select tipo || '|' || motivo from public.contas_excluidas_admin() where email = '{zeca_email}'", **admin_jwt) == "jogador|Avaliação ofensiva",
   "fica guardado o e-mail, o tipo e o motivo (só o admin vê)")
certo, saida = sql(f"select public.criar_conta_jogador('{zeca_email}', 'senha boa 123', 'Zeca de Novo', true)", papel="anon")
ok(not certo and "não pode criar conta" in saida, "o mesmo e-mail não cria outra conta" + ("" if not certo else ""))
certo, _ = sql(f"select public.liberar_email_admin('{zeca_email}')", **admin_jwt)
ok(certo and um(f"select count(*) from public.contas_excluidas where email = '{zeca_email}'") == "0", "admin libera o e-mail")
dono2 = parceiro("Rex Parceiro", f"rex{sufixo}@exemplo.com", academia=PINHEIROS)
sql(f"select public.ativar_conta_de_jogador()", papel="authenticated", user=dono2)
sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{MOEMA}', 1, 'Spam do Rex')", papel="authenticated", user=dono2)
certo, saida = sql(f"select public.excluir_conta_admin('{dono2}', 'Pediu academia que não representa', true)", **admin_jwt)
ok(certo and um("select count(*) from public.avaliacoes where comment = 'Spam do Rex'") == "0"
   and um(f"select count(*) from public.academia_acessos where user_id = '{dono2}'") == "0"
   and um(f"select status from public.academias where id = '{PINHEIROS}'") == "published",
   "conta do Parceiros: sai, com as avaliações (marcado), e a academia continua no guia" + ("" if certo else ": " + saida))
ok(um(f"select tipo from public.contas_excluidas where email = 'rex{sufixo}@exemplo.com'") == "jogador e GuiaTennis Parceiros", "o tipo diz que era jogador e Parceiros")

# 15. Conta de jogador vira conta do Parceiros (SQL 20261006160000) -------------
print("\n# Jogador vira Parceiros com o mesmo e-mail")
lia = jogador("Lia Jogadora", f"lia{sufixo}@exemplo.com")
certo, saida = sql("select public.ativar_conta_do_parceiros('Lia Jogadora', '11 98888-7777', false)", papel="authenticated", user=lia)
ok(not certo and "Termos" in saida, "sem o aceite dos Termos, não ativa")
certo, saida = sql("select public.ativar_conta_do_parceiros('Lia Jogadora', '11 98888-7777', true, 'Sra.', 'Dono(a)')", papel="authenticated", user=lia)
ok(certo and um(f"select usuario || '|' || email || '|' || whatsapp || '|' || (email_confirmado_em is not null) from public.academia_acessos where user_id = '{lia}'")
   == f"lia{sufixo}@exemplo.com|lia{sufixo}@exemplo.com|11988887777|true", "a conta de jogador passa a valer no Parceiros, com o e-mail confirmado" + ("" if certo else ": " + saida))
ok(um(f"select count(*) from public.jogadores where user_id = '{lia}'") == "1", "e continua jogadora")
certo, _ = sql("select public.ativar_conta_do_parceiros('Lia Jogadora', '11 98888-7777', true)", papel="authenticated", user=lia)
ok(certo and um(f"select count(*) from public.academia_acessos where user_id = '{lia}'") == "1", "ativar de novo não duplica")
certo, saida = sql("select public.ativar_conta_do_parceiros('Ninguém', '11 98888-7777', true)", papel="authenticated", user=str(uuid.uuid4()))
ok(not certo and "não é de jogador" in saida, "quem não tem conta de jogador não ativa")

# 16. "Atualizada há 4 dias" na ficha (SQL 20261007120000) ----------------------
print("\n# Quando a ficha foi atualizada")
velha = "2026-01-01 12:00:00+00"
def envelhecer(academia):
    sql(f"set local session_replication_role = replica; update public.academias set dados_atualizados_em = '{velha}' where id = '{academia}'")
def data_de(academia):
    return um(f"select dados_atualizados_em = '{velha}' from public.academias where id = '{academia}'")
envelhecer(MOEMA)
ok(um(f"select dados_atualizados_em is not null from public.academias where id = '{MOEMA}'", papel="anon") == "t", "o visitante lê a data")
sql(f"update public.academias set pausada = true, plano = 'completo', confirmada = true, lat = lat + 0.001 where id = '{MOEMA}'", **admin_jwt)
ok(data_de(MOEMA) == "t", "pausar, mudar o plano, o selo ou a coordenada não conta como atualizar")
sql(f"update public.academias set pausada = false, plano = 'basico' where id = '{MOEMA}'", **admin_jwt)
sql(f"update public.academias set price_locacao = '130-{sufixo}' where id = '{MOEMA}'", **admin_jwt)
ok(data_de(MOEMA) == "f", "mudar o preço atualiza a data")
envelhecer(MOEMA)
sql(f"update public.academias set price_locacao = '130-{sufixo}' where id = '{MOEMA}'", **admin_jwt)
ok(data_de(MOEMA) == "t", "o admin salvar sem mudar nada não atualiza")
dona3 = parceiro("Iris Dona", f"iris{sufixo}@exemplo.com", MOEMA)
certo, saida = sql(f"update public.academias set name = name where id = '{MOEMA}'", papel="authenticated", user=dona3)
ok(certo and data_de(MOEMA) == "f", "a academia salvar a ficha, mesmo sem mudar nada, confirma que está tudo certo" + ("" if certo else ": " + saida))
sql(f"update public.academias set dados_atualizados_em = '2020-01-01' where id = '{MOEMA}'", papel="authenticated", user=dona3)
ok(um(f"select dados_atualizados_em > now() - interval '1 minute' from public.academias where id = '{MOEMA}'") == "t", "a academia não escreve a data à mão")
envelhecer(MOEMA)
sql(f"update public.academias set dados_atualizados_em = now() where id = '{MOEMA}'", **admin_jwt)
ok(data_de(MOEMA) == "t", "nem o admin")
envelhecer(MOEMA)
certo, saida = sql(f"select public.pausar_minha_academia('{MOEMA}', true)", papel="authenticated", user=dona3)
ok(certo and data_de(MOEMA) == "t", "a academia pausar a ficha não conta como atualizar" + ("" if certo else ": " + saida))
sql(f"select public.pausar_minha_academia('{MOEMA}', false)", papel="authenticated", user=dona3)
certo, saida = sql("insert into public.academias (name, status) values ('Academia Recém Chegada', 'pending') returning dados_atualizados_em > now() - interval '1 minute'")
ok(certo and saida.splitlines()[-1] == "t", "academia nova entra com a data de hoje" + ("" if certo else ": " + saida))
sql("delete from public.academias where name = 'Academia Recém Chegada'")

# 17. O código só em disputa (SQL 20261007130000) --------------------------------
print("\n# Código só em disputa")
livre = um(f"insert into public.academias (name, cidade, bairro, phone, status, source, confirmada) values ('Quadra Livre {sufixo}', 'São Paulo', 'Lapa', '11977776666', 'published', 'custom', true) returning id")
envelhecer(livre)
fabio = parceiro("Fábio Primeiro", f"fabio{sufixo}@exemplo.com")
gil = parceiro("Gil Segundo", f"gil{sufixo}@exemplo.com")
sql(f"update public.academia_acessos set dados_completos_em = now() where user_id in ('{fabio}', '{gil}')")
certo, saida = sql(f"select public.pedir_para_administrar('{livre}', true)", papel="authenticated", user=fabio)
ok(certo and saida.splitlines()[-1] == "assumiu", "academia do guia sem responsável: a conta com e-mail confirmado assume na hora, sem código" + ("" if certo else ": " + saida))
ok(um(f"select papel || '|' || telefone_da_ficha || '|' || (declarou_em is not null) from public.academia_vinculos where user_id = '{fabio}' and academia_id = '{livre}'") == "principal|11977776666|true",
   "vira o responsável, com o WhatsApp que a ficha tinha e a hora da declaração")
ok(um(f"select (revisar_desde is not null) || '|' || (dados_atualizados_em = '{velha}') from public.academias where id = '{livre}'") == "true|true",
   "vai para o admin revisar, e a data da ficha não muda")
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'academia_assumida' and assunto = 'Academia assumida: Quadra Livre {sufixo}'") == "1", "o admin recebe o e-mail \"Academia assumida\"")
ok(um(f"select count(*) from public.academias_para_revisar_admin() where id = '{livre}'", **admin_jwt) == "1", "e a vê em Pendências")
certo, saida = sql(f"select public.pedir_para_administrar('{livre}', true)", papel="authenticated", user=gil)
ok(certo and saida.splitlines()[-1] == "pedido" and um(f"select destino from public.pedidos_de_acesso where user_id = '{gil}' and academia_id = '{livre}'") == "responsavel",
   "com responsável, o pedido vai para ele, como antes")
sql(f"update public.academias set phone = '11900001111' where id = '{livre}'", papel="authenticated", user=fabio)
certo, saida = sql(f"select public.contestar_academia('{livre}')", papel="authenticated", user=gil)
ok(not certo and "Informe o WhatsApp da academia" in saida, "regra 222: contestar sem o WhatsApp da academia não vale")
certo, saida = sql(f"select public.contestar_academia('{livre}', '(11) 98888-0000')", papel="authenticated", user=gil)
ok(certo and um(f"select destino from public.pedidos_de_acesso where user_id = '{gil}' and academia_id = '{livre}'") == "disputa", "quem pediu contesta: vira disputa" + ("" if certo else ": " + saida))
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'disputa' and assunto = 'Disputa: Quadra Livre {sufixo}'") == "1", "o admin recebe o e-mail da disputa")
ok(um(f"select count(*) from public.pedidos_para_minha_academia() where user_id = '{gil}'", papel="authenticated", user=fabio) == "0", "o responsável não vê a disputa")
certo, _ = sql(f"select public.responder_pedido_de_acesso('{gil}', false)", papel="authenticated", user=fabio)
ok(not certo and um(f"select count(*) from public.pedidos_de_acesso where user_id = '{gil}' and academia_id = '{livre}'") == "1", "nem recusa a disputa")
ok(um(f"select telefone_antes from public.pedidos_de_acesso_admin() where user_id = '{gil}' and academia_id = '{livre}'", **admin_jwt) == "11977776666",
   "o admin vê o WhatsApp que a ficha tinha antes (o número mudou depois)")
certo, saida = sql(f"select public.contestar_academia('{PINHEIROS}')", papel="authenticated", user=gil)
ok(not certo and "Peça para administrar" in saida, "sem pedido, não contesta")
codigo = um(f"select public.gerar_codigo_do_pedido('{gil}', '{livre}')", **admin_jwt)
ok(codigo and len(codigo) == 6, "na disputa, o admin gera o código mesmo com responsável")
certo, saida = sql(f"select public.confirmar_meu_codigo('{codigo}', '{livre}')", papel="authenticated", user=gil)
ok(certo and saida.splitlines()[-1] == "analise", "regra 221: o código certo na disputa vai para a análise do admin" + ("" if certo else ": " + saida))
ok(um(f"select string_agg(user_id::text || ':' || papel, ',') from public.academia_vinculos where academia_id = '{livre}'") == f"{fabio}:principal",
   "a academia não muda sozinha: quem administra continua")
ok(um(f"select codigo_ok_em is not null from public.pedidos_de_acesso where user_id = '{gil}' and academia_id = '{livre}'") == "t"
   and um(f"select codigo_ok_em is not null from public.meus_pedidos_de_acesso() where academia_id = '{livre}'", papel="authenticated", user=gil) == "t"
   and um(f"select codigo_ok_em is not null from public.pedidos_de_acesso_admin() where user_id = '{gil}' and academia_id = '{livre}'", **admin_jwt) == "t",
   "guarda quando o código foi confirmado, e a conta e o admin veem")
ok(um("select count(*) from public.emails_a_enviar where tipo = 'disputa' and assunto like 'Disputa: código confirmado%'") == "1", "o admin recebe o aviso para decidir")
ok(um(f"select public.confirmar_meu_codigo('{codigo}', '{livre}')", papel="authenticated", user=gil) == "analise", "digitar de novo continua em análise")
certo, saida = sql(f"select public.aprovar_pedido_de_acesso('{gil}', '{livre}')", **admin_jwt)
ok(certo and um(f"select string_agg(user_id::text || ':' || papel, ',') from public.academia_vinculos where academia_id = '{livre}'") == f"{gil}:principal",
   "o admin dá a academia a quem contestou: vira o responsável; quem administrava sai da academia" + ("" if certo else ": " + saida))
ok(um(f"select count(*) from public.academia_acessos where user_id = '{fabio}'") == "1", "a conta de quem perdeu continua")
sql(f"select public.pedir_para_administrar('{livre}', true)", papel="authenticated", user=fabio)
sql(f"select public.contestar_academia('{livre}', '11988880001')", papel="authenticated", user=fabio)
certo, saida = sql(f"select public.aprovar_pedido_de_acesso('{fabio}', '{livre}')", **admin_jwt)
ok(certo and um(f"select string_agg(user_id::text || ':' || papel, ',') from public.academia_vinculos where academia_id = '{livre}'") == f"{fabio}:principal",
   "o admin também decide a disputa (por documento): quem pediu vira o responsável" + ("" if certo else ": " + saida))
# Sem o e-mail confirmado, o pedido espera; confirmou, vai em frente sozinho.
livre2 = um(f"insert into public.academias (name, cidade, bairro, phone, status, source) values ('Quadra Livre Dois {sufixo}', 'São Paulo', 'Lapa', '11966665555', 'published', 'custom') returning id")
jade = parceiro("Jade Espera", f"jade{sufixo}@exemplo.com", confirmado=False)
sql(f"update public.academia_acessos set dados_completos_em = now() where user_id = '{jade}'")
certo, saida = sql(f"select public.pedir_para_administrar('{livre2}', true)", papel="authenticated", user=jade)
ok(certo and saida.splitlines()[-1] == "pedido" and um(f"select destino from public.pedidos_de_acesso where user_id = '{jade}'") == "guiatennis",
   "sem o e-mail confirmado, vira pedido ao GuiaTennis")
sql(nova_sql.format(n=f"Quadra Jade {sufixo}"), papel="authenticated", user=jade)
certo, saida = sql("select public.confirmar_meu_email()", papel="authenticated", user=jade, amr="otp")
ok(certo and um(f"select papel from public.academia_vinculos where user_id = '{jade}' and academia_id = '{livre2}'") == "principal",
   "confirmou o e-mail: a academia do guia passa a ser dela" + ("" if certo else ": " + saida))
ok(um(f"select status from public.academias where name = 'Quadra Jade {sufixo}'") == "published"
   and um(f"select count(*) from public.academia_vinculos v join public.academias a on a.id = v.academia_id where v.user_id = '{jade}' and a.name = 'Quadra Jade {sufixo}'") == "1"
   and um(f"select count(*) from public.pedidos_de_acesso where user_id = '{jade}'") == "0",
   "e a academia nova dela vai ao ar, já administrada por ela")

# 18. O código da disputa sai sozinho pelo WhatsApp (SQL 20261007140000) -------
print("\n# Código da disputa pelo WhatsApp")
sql("truncate public.whatsapp_a_enviar; truncate net.pedidos;"
    "update public.whatsapp_configuracao set numero_id = null, real = false, numero_de_teste = null;")


def ultimo_whatsapp():
    linha = um("select url || '|' || body::text || '|' || headers::text from net.pedidos where url like '%graph.facebook.com%' order by id desc limit 1") or "||"
    url, corpo, cab = linha.split("|", 2)
    return url, json.loads(corpo or "{}"), json.loads(cab or "{}")


def whatsapp_para(numero):
    return json.loads(um(f"select body::text from net.pedidos where url like '%graph.facebook.com%' and body::jsonb->>'to' = '{numero}' order by id desc limit 1") or "{}")


def codigo_de(corpo):
    return corpo["template"]["components"][0]["parameters"][0]["text"]


def contas_completas(*uids):
    sql(f"update public.academia_acessos set dados_completos_em = now() where user_id in ({', '.join(repr(u) for u in uids)})")


def resposta(texto, **kw):
    certo, saida = sql(texto, **kw)
    return saida.splitlines()[-1] if certo and saida else ("ERRO " + saida if not certo else "")


livre3 = um(f"insert into public.academias (name, cidade, bairro, phone, status, source, confirmada) values ('Quadra Zap {sufixo}', 'São Paulo', 'Lapa', '(11) 95555-4444', 'published', 'custom', true) returning id")
kaio = parceiro("Kaio Dono", f"kaio{sufixo}@exemplo.com")
luna = parceiro("Luna Contesta", f"luna{sufixo}@exemplo.com")
contas_completas(kaio, luna)
sql(f"select public.pedir_para_administrar('{livre3}', true)", papel="authenticated", user=kaio)
sql(f"update public.academias set phone = '11911112222' where id = '{livre3}'", papel="authenticated", user=kaio)
sql(f"select public.pedir_para_administrar('{livre3}', true)", papel="authenticated", user=luna)
saida = resposta(f"select public.contestar_academia('{livre3}', '(11) 94444-3333')", papel="authenticated", user=luna)
ok(saida == "desligado", "sem o WhatsApp ligado, contestar continua como antes: " + saida)
ok(um(f"select position('mande um código para o número' in texto) > 0 and position('(11) 94444-3333' in texto) > 0 from public.emails_a_enviar where tipo = 'disputa' and texto like 'Luna Contesta%'") == "t",
   "e o e-mail da disputa pede ao admin para mandar o código")
ok(um(f"select public.mandar_codigo_admin('{luna}', '{livre3}')", **admin_jwt) == "desligado", "o admin também ouve \"desligado\" (o painel gera o código como antes)")
ok(um("select public.configurar_whatsapp('', '', null, false)") == "sem WhatsApp: o código da disputa continua pelo admin", "sem os segredos, o GitHub só avisa")
ok("não manda nada" in (um("select public.configurar_whatsapp('tok_teste', '1234567890', null, false)") or ""),
   "banco de teste sem o número de teste: guarda o token e avisa")
ok(resposta(f"select public.pedir_codigo_da_disputa('{livre3}')", papel="authenticated", user=luna) == "desligado",
   "e não manda para o WhatsApp das fichas de teste")
ok(um("select public.configurar_whatsapp('tok_teste', '123 456', '(11) 98888-7777', false)") == "token do WhatsApp guardado", "com o número de teste, liga")
ok(um("select count(*) from vault.secrets where name = 'whatsapp_token' and secret = 'tok_teste'") == "1", "o token fica no cofre, uma vez só")
saida = resposta(f"select public.pedir_codigo_da_disputa('{livre3}')", papel="authenticated", user=luna)
ok(saida == "mandado", "\"Mandar outro código\": sai na hora: " + saida)
url, corpo, cab = ultimo_whatsapp()
ok(url == "https://graph.facebook.com/v23.0/123456/messages" and cab.get("Authorization") == "Bearer tok_teste", "pela API oficial da Meta, com o token")
ok(corpo.get("to") == "5511988887777", "no banco de teste, vai só para o número de teste")
ok(corpo.get("template", {}).get("name") == "codigo_guiatennis" and corpo["template"]["language"]["code"] == "pt_BR", "no modelo de autenticação do GuiaTennis")
cod = codigo_de(corpo)
ok(len(cod) == 6 and cod.isdigit() and corpo["template"]["components"][1]["parameters"][0]["text"] == cod, "código de 6 números, também no botão \"Copiar código\"")
ok(um(f"select count(*) from public.codigos_de_verificacao where user_id = '{luna}' and academia_id = '{livre3}' and codigo_hash <> '{cod}'") == "1", "o banco guarda o código só cifrado")
ok(resposta(f"select public.pedir_codigo_da_disputa('{livre3}')", papel="authenticated", user=luna) == "espere", "outro código só depois de uma hora")
for _ in range(2):
    sql(f"update public.whatsapp_a_enviar set criado_em = criado_em - interval '2 hours' where user_id = '{luna}'")
    sql(f"select public.pedir_codigo_da_disputa('{livre3}')", papel="authenticated", user=luna)
sql(f"update public.whatsapp_a_enviar set criado_em = criado_em - interval '2 hours' where user_id = '{luna}'")
ok(resposta(f"select public.pedir_codigo_da_disputa('{livre3}')", papel="authenticated", user=luna) == "limite", "até 3 códigos em 3 dias")
sql("select public.enviar_whatsapps()")
ok(um("select count(*) from public.whatsapp_a_enviar where corpo is not null and criado_em < now() - interval '2 hours'") == "0",
   "código com mais de 2 horas não sai mais (e some da fila)")
ok(um(f"select public.mandar_codigo_admin('{luna}', '{livre3}')", **admin_jwt) == "mandado", "o admin manda mesmo depois do limite")
# A resposta da Meta, para três mensagens novas do admin.
for _ in range(2):
    sql(f"select public.mandar_codigo_admin('{luna}', '{livre3}')", **admin_jwt)
ids = (um("select string_agg(pedido_id::text, ',' order by pedido_id) from (select pedido_id from public.whatsapp_a_enviar where pedido_id is not null order by pedido_id desc limit 3) x") or "").split(",")
sql(f"insert into net._http_response (id, status_code, content) values ({ids[0]}, 200, '{{\"messages\":[{{\"id\":\"wamid.ABC\"}}]}}'), "
    f"({ids[1]}, 400, '{{\"error\":{{\"message\":\"Template name does not exist in the translation\",\"code\":132001}}}}'), ({ids[2]}, 503, 'fora do ar')")
sql("select public.enviar_whatsapps()")
ok(um("select mensagem_id || '|' || (corpo is null) from public.whatsapp_a_enviar where enviado_em is not null") == "wamid.ABC|true", "o que saiu fica como enviado, sem o código guardado")
ok(um("select (corpo is null) || '|' || erro from public.whatsapp_a_enviar where erro like '400%'") == "true|400 Template name does not exist in the translation",
   "erro da Meta (modelo errado): não tenta de novo e mostra o motivo")
ok(um("select (corpo is not null) || '|' || tentativas from public.whatsapp_a_enviar where erro like '503%'") == "true|2", "fora do ar: tenta de novo")
ok(um(f"select whatsapp_origem || '|' || (whatsapp_em is not null) from public.pedidos_de_acesso_admin() where user_id = '{luna}' and academia_id = '{livre3}'", **admin_jwt) == "admin|true",
   "o admin vê a última mensagem do pedido")
sit = json.loads(um("select public.situacao_do_whatsapp()::text", **admin_jwt) or "{}")
ok(sit.get("ligado") is True and sit.get("real") is False and sit.get("enviados_30_dias") == 1 and sit.get("ultimo_erro"), "situação do WhatsApp para o admin")
certo, _ = sql("select public.situacao_do_whatsapp()", papel="authenticated", user=luna)
ok(not certo, "só o admin vê a situação")
certo, _ = sql(f"select public.pedir_codigo_da_disputa('{livre3}')", papel="anon")
ok(not certo, "o visitante não pede código")
certo, _ = sql("select count(*) from public.whatsapp_a_enviar", papel="authenticated", user=luna)
ok(not certo, "ninguém de fora lê a fila do WhatsApp")
certo, _ = sql("select public.configurar_whatsapp('x', '1', null, true)", papel="authenticated", user=luna)
ok(not certo, "o site não mexe no token")
certo, _ = sql("select public.enviar_whatsapps()", papel="authenticated", user=luna)
ok(not certo, "nem dispara o envio")
certo, _ = sql(f"select public.mandar_codigo_admin('{luna}', '{livre3}')", papel="authenticated", user=luna)
ok(not certo, "só o admin usa o \"mandar o código\" do admin")
# Banco de verdade: vai para o WhatsApp que a ficha tinha quando o responsável
# assumiu (o número mudou depois).
sql("select public.configurar_whatsapp('tok_real', '123456', null, true)")
sql(f"select public.mandar_codigo_admin('{luna}', '{livre3}')", **admin_jwt)
ok(ultimo_whatsapp()[1].get("to") == "5511944443333", "no banco de verdade, vai para o WhatsApp que quem contestou informou (regra 222)")
# Quem contesta com o e-mail confirmado recebe o código na hora; digitou, vence.
mel = parceiro("Mel Na Hora", f"mel{sufixo}@exemplo.com")
contas_completas(mel)
sql(f"select public.pedir_para_administrar('{livre3}', true)", papel="authenticated", user=mel)
saida = resposta(f"select public.contestar_academia('{livre3}', '11922221111')", papel="authenticated", user=mel)
ok(saida == "mandado", "contestar manda o código na hora: " + saida)
ok(um(f"select position('já saíram' in texto) > 0 from public.emails_a_enviar where tipo = 'disputa' and texto like 'Mel Na Hora%'") == "t",
   "o e-mail ao admin diz que os códigos já saíram")
cod_mel = codigo_de(whatsapp_para("5511922221111"))
cod_kaio = codigo_de(whatsapp_para("5511955554444"))
ok(len(cod_mel) == 6 and len(cod_kaio) == 6 and cod_mel != cod_kaio, "regra 222: um código para o número de quem contestou e outro para o WhatsApp da ficha")
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'disputa_responsavel' and assunto like 'Confirme o WhatsApp da Quadra Zap%'") == "1",
   "quem administra recebe o e-mail para confirmar o WhatsApp da ficha")
ok(um(f"select numero || '|' || (codigo_em is not null) || '|' || (codigo_ok_em is null) from public.disputas_das_minhas_academias() where academia_id = '{livre3}'", papel="authenticated", user=kaio)
   == "(11) 95555-4444|true|true", "o cartão de quem administra mostra o WhatsApp da ficha e que o código saiu")
ok(um(f"select count(*) from public.disputas_das_minhas_academias()", papel="authenticated", user=mel) == "0", "quem contestou não vê o cartão de quem administra")
ok(resposta(f"select public.confirmar_codigo_do_responsavel('{livre3}', '{cod_mel}')", papel="authenticated", user=mel).startswith("ERRO"), "só o responsável principal digita o código da ficha")
ok(resposta(f"select public.confirmar_codigo_do_responsavel('{livre3}', '000000')", papel="authenticated", user=kaio) == "errado", "código errado conta a tentativa")
ok(resposta(f"select public.confirmar_codigo_do_responsavel('{livre3}', '{cod_kaio}')", papel="authenticated", user=kaio) == "analise", "quem administra confirma o WhatsApp da ficha")
ok(um(f"select (responsavel_codigo_ok_em is not null) || '|' || responsavel_numero || '|' || numero_contestado from public.pedidos_de_acesso_admin() where user_id = '{mel}' and academia_id = '{livre3}'", **admin_jwt)
   == "true|(11) 95555-4444|11922221111", "o admin vê os dois lados: o número de quem contestou e o da ficha confirmado")
ok(um("select count(*) from public.emails_a_enviar where tipo = 'disputa' and assunto like 'Disputa: quem administra confirmou%'") == "1", "o admin recebe o aviso de quem administra")
ok(um(f"select codigo_em is not null from public.meus_pedidos_de_acesso() where academia_id = '{livre3}'", papel="authenticated", user=mel) == "t",
   "o cartão de quem pediu sabe que o código saiu")
saida = resposta(f"select public.confirmar_meu_codigo('{cod_mel}', '{livre3}')", papel="authenticated", user=mel)
ok(saida == "analise" and mel not in (um(f"select string_agg(user_id::text, ',') from public.academia_vinculos where academia_id = '{livre3}'") or ""),
   "o código do WhatsApp na disputa vai para a análise (regra 221): " + saida)
sql(f"select public.aprovar_pedido_de_acesso('{mel}', '{livre3}')", **admin_jwt)
ok(um(f"select string_agg(user_id::text || ':' || papel, ',') from public.academia_vinculos where academia_id = '{livre3}'") == f"{mel}:principal",
   "o admin decide a favor de quem contestou")
ok(um(f"select phone || '|' || (whatsapp_confirmado_em is not null) from public.academias where id = '{livre3}'") == "11922221111|true",
   "regra 222: o WhatsApp que quem contestou confirmou vai para a ficha")
# Sem o e-mail confirmado: espera; confirmou, o código sai sozinho.
nina = parceiro("Nina Depois", f"nina{sufixo}@exemplo.com", confirmado=False)
contas_completas(nina)
sql(f"select public.pedir_para_administrar('{livre3}', true)", papel="authenticated", user=nina)
ok(resposta(f"select public.contestar_academia('{livre3}', '11922223333')", papel="authenticated", user=nina) == "confirme_email", "sem o e-mail confirmado, o código espera")
sql("select public.confirmar_meu_email()", papel="authenticated", user=nina, amr="otp")
ok(um(f"select origem from public.whatsapp_a_enviar where user_id = '{nina}'") == "conta", "confirmou o e-mail: o código sai sozinho")
# Ficha sem WhatsApp.
sem_zap = um(f"insert into public.academias (name, cidade, bairro, status, source) values ('Quadra Sem Zap {sufixo}', 'São Paulo', 'Lapa', 'published', 'custom') returning id")
otto = parceiro("Otto Dono", f"otto{sufixo}@exemplo.com")
paula = parceiro("Paula Contesta", f"paula{sufixo}@exemplo.com")
contas_completas(otto, paula)
sql(f"select public.pedir_para_administrar('{sem_zap}', true)", papel="authenticated", user=otto)
sql(f"select public.pedir_para_administrar('{sem_zap}', true)", papel="authenticated", user=paula)
ok(resposta(f"select public.contestar_academia('{sem_zap}', '11933335555')", papel="authenticated", user=paula) == "mandado", "ficha sem WhatsApp: o código vai para o número que a pessoa informou (regra 222)")
ok(um("select public.numero_do_whatsapp('+55 (11) 98765-4321') || '|' || coalesce(public.numero_do_whatsapp('98765-4321'), 'nada')") == "5511987654321|nada",
   "número com ou sem 55 vira 55 + DDD; sem DDD, nada")
sql("delete from vault.secrets where name = 'whatsapp_token'; update public.whatsapp_configuracao set numero_id = null, real = false, numero_de_teste = null;")

# 19. A logo nos e-mails (SQL 20261007150000) -----------------------------------
print("\n# Logo nos e-mails")
html_logo = um("select html from public.emails_a_enviar where tipo = 'avaliacao' order by criado_em desc limit 1") or ""
ok('/email-logo.png"' in html_logo and '/email-nome.png" width="142" height="20" alt="GuiaTennis"' in html_logo and 'bgcolor="#1F4D3D"' in html_logo, "todo aviso tem no alto a faixa verde com a raquete e o nome em Poppins (regra 286)")
ok(um("select public.email_montado('t', '', null, null, '')").count(um("select public.site_dos_emails()") + '/email-logo.png') == 1,
   "o ícone do e-mail (com os riscos fortes) vem do site dos e-mails: a prévia no teste, o site de verdade no real")

# 20. Os acessos da ficha em todo plano (SQL 20261007160000) ---------------------
print("\n# Acessos em todo plano")
sql(f"delete from public.cliques where academia_id = '{PINHEIROS}';"
    f"insert into public.cliques (academia_id, tipo, created_at) values ('{PINHEIROS}', 'visualizacao', now()), ('{PINHEIROS}', 'visualizacao', now() - interval '3 days'),"
    f"('{PINHEIROS}', 'visualizacao', now() - interval '29 days'), ('{PINHEIROS}', 'visualizacao', now() - interval '40 days'), ('{PINHEIROS}', 'whatsapp', now());"
    f"update public.academias set plano = 'basico' where id = '{PINHEIROS}';")
plano_antes = "completo"  # o do seed.sql; volta no fim
num = json.loads(um("select public.numeros_da_academia(30)::text", papel="authenticated", user=dono) or "{}")
ok(num.get("trancado") is True and num.get("acessos") == 3 and num.get("dias") == 30, "Básico vê os acessos dos últimos 30 dias — " + json.dumps(num))
ok("contatos" not in num and "origens" not in num and "visitas" not in num, "e só isso: quem chamou e de onde vieram continuam no Premium")
sql(f"update public.academias set plano = 'completo' where id = '{PINHEIROS}'")
num = json.loads(um("select public.numeros_da_academia(30)::text", papel="authenticated", user=dono) or "{}")
ok(num.get("trancado") is True and num.get("acessos") == 3 and num.get("contatos") == 1 and "origens" not in num and "visitas" not in num,
   "Completo vê também quantos chamaram (regra 196), sem o resto do Premium — " + json.dumps(num))
sql(f"update public.academias set plano = 'premium' where id = '{PINHEIROS}'")
num = json.loads(um("select public.numeros_da_academia(30)::text", papel="authenticated", user=dono) or "{}")
ok(num.get("visitas") == 3 and num.get("contatos") == 1 and not num.get("trancado"), "Premium continua vendo tudo, com os mesmos acessos")
sql(f"update public.academias set plano = '{plano_antes}' where id = '{PINHEIROS}'; delete from public.cliques where academia_id = '{PINHEIROS}';")

# 21. O que a pessoa guarda fica na conta (SQL 20261008130000) -------------------
print("\n# Guardados na conta")
gui = jogador("Gui Guarda", f"gui{sufixo}@exemplo.com")
certo, saida = sql(f"select public.guardar_na_conta('favoritas', '[\"{PINHEIROS}\"]'::jsonb)", papel="authenticated", user=gui)
ok(certo and um(f"select guardados->'favoritas'->>0 from public.jogadores where user_id = '{gui}'") == PINHEIROS, "a favorita vai para a conta" + ("" if certo else ": " + saida))
sql("""select public.guardar_na_conta('preferencias', '{"uf": "SP", "cidade": "São Paulo"}'::jsonb)""", papel="authenticated", user=gui)
ok(um(f"select (guardados->'favoritas'->>0) || '|' || (guardados->'preferencias'->>'cidade') from public.jogadores where user_id = '{gui}'") == f"{PINHEIROS}|São Paulo",
   "guardar uma lista não apaga as outras")
ok(um(f"select guardados->'preferencias'->>'cidade' from public.jogadores where user_id = '{gui}'", papel="authenticated", user=gui) == "São Paulo", "a conta lê o que guardou")
# 14/10/2026 (SQL 20261014130000): a última busca também vai para a conta, como objeto.
certo, saida = sql("""select public.guardar_na_conta('ultima_busca', '{"cidade": "São Paulo", "lat": -23.56, "lng": -46.68, "em": 1}'::jsonb)""", papel="authenticated", user=gui)
ok(certo and um(f"select guardados->'ultima_busca'->>'cidade' from public.jogadores where user_id = '{gui}'") == "São Paulo", "a última busca vai para a conta" + ("" if certo else ": " + saida))
certo, saida = sql("select public.guardar_na_conta('ultima_busca', '[]'::jsonb)", papel="authenticated", user=gui)
ok(not certo and "Formato" in saida, "a última busca é um objeto")
certo, saida = sql("select public.guardar_na_conta('senha', '[]'::jsonb)", papel="authenticated", user=gui)
ok(not certo and "Não sei guardar" in saida, "só as listas conhecidas")
certo, saida = sql("""select public.guardar_na_conta('favoritas', '{"a": 1}'::jsonb)""", papel="authenticated", user=gui)
ok(not certo and "Formato" in saida, "cada lista no formato dela")
certo, saida = sql(f"select public.guardar_na_conta('chamadas', (select jsonb_agg(repeat('x', 100)) from generate_series(1, 300)))", papel="authenticated", user=gui)
ok(not certo and "Grande demais" in saida, "nada grande demais")
certo, _ = sql("select public.guardar_na_conta('favoritas', '[]'::jsonb)", papel="anon")
ok(not certo, "o visitante não guarda nada no banco")
certo, saida = sql(f"select public.guardar_na_conta('favoritas', '[]'::jsonb)", papel="authenticated", user=hugo)
ok(um(f"select guardados->'favoritas'->>0 from public.jogadores where user_id = '{gui}'") == PINHEIROS, "cada um guarda só na própria conta")
certo, _ = sql(f"update public.jogadores set guardados = '{{}}'::jsonb where user_id = '{gui}'", papel="authenticated", user=gui)
ok(not certo or um(f"select guardados->'favoritas'->>0 from public.jogadores where user_id = '{gui}'") == PINHEIROS, "a coluna não se troca direto, só pela função")

# Excluir a conta apaga as buscas.
sql(f"delete from auth.users where id = '{hugo}'")
ok(um(f"select count(*) from public.buscas_salvas where user_id = '{hugo}'") == "0", "excluir a conta apaga as buscas salvas")

# 22. Promoções das academias Premium (SQL 20261008140000) -----------------------
print("\n# Promoções")
sql(f"delete from public.promocoes where academia_id in ('{PINHEIROS}', '{MOEMA}'); delete from public.emails_a_enviar where tipo = 'promocao';"
    f"update public.academias set plano = 'completo' where id = '{PINHEIROS}';")
# Desde 22/10/2026 (SQL 20261022120000): Completo e Premium, de 1 a 12 semanas,
# pagas com os créditos; o e-mail é à parte (avisar_minha_promocao).
sql("update public.leilao_config set preco_promocao_semana = 0, desconto_premium = 0.20")
dia_br = lambda n: um(f"select (public.hoje_em_brasilia() + {n})::text")
# Desde 29/11/2026 (regra 342, SQL 20261129120000) a promoção é por dias, e a de
# semanas só muda o texto. Estas seções conferem as regras de antes: até a seção da
# promoção por dia (no fim), valem as funções por semana do SQL 20261029190000.
def legado_por_semanas():
    texto = open("supabase/migrations/20261029190000_funcoes_e_pagamentos.sql", encoding="utf-8").read()
    for nome in ("salvar_promocao", "apagar_promocao"):
        i = texto.index(f"create or replace function public.{nome}(")
        certo, saida = sql(texto[i:texto.index("end $$;", i) + len("end $$;")])
        ok(certo, f"a {nome} por semanas, de antes, volta para conferir as regras antigas " + ("" if certo else saida[-200:]))
legado_por_semanas()

salvar = lambda titulo, user=dono, academia=PINHEIROS, pid="null", detalhes="Na primeira aula, sem custo.", semanas=2: sql(
    f"select public.salvar_promocao('{academia}', {pid}, '{titulo}', '{detalhes}', {semanas})::text", papel="authenticated", user=user)
sql(f"update public.academias set plano = 'basico' where id = '{PINHEIROS}'")
certo, saida = salvar("Primeira aula grátis")
ok(not certo and "Completo e Premium" in saida, "no Básico, não cria promoção")
# Desde 14/10/2026 (SQL 20261015120000), cada aviso por e-mail gasta 1 envio comprado.
sql(f"update public.academias set plano = 'premium', envios_de_aviso = 3 where id = '{PINHEIROS}'")
fa = jogador("Fabi Fã", f"fabi{sufixo}@exemplo.com", promocoes="true")
sem_promo = jogador("Gil Sem Promo", f"gil{sufixo}@exemplo.com")
nao_conf = jogador("Ivo Não Confirmou", f"ivo{sufixo}@exemplo.com", confirmado=False, promocoes="true")
outra_fav = jogador("Juli Outra", f"juli{sufixo}@exemplo.com", promocoes="true")
for uid, fav in ((fa, PINHEIROS), (sem_promo, PINHEIROS), (nao_conf, PINHEIROS), (outra_fav, MOEMA)):
    sql(f"select public.guardar_na_conta('favoritas', '[\"{fav}\"]'::jsonb)", papel="authenticated", user=uid)
# Quem administra a academia e também favoritou não recebe.
sql(f"insert into public.jogadores (user_id, nome, email, email_confirmado_em, promocoes, guardados) values "
    f"('{dono}', 'Ana Dona', 'ana{sufixo}@exemplo.com', now(), true, jsonb_build_object('favoritas', jsonb_build_array('{PINHEIROS}'))) on conflict (user_id) do update set promocoes = true, guardados = excluded.guardados")
certo, saida = salvar("Primeira aula grátis")
r = json.loads(saida.splitlines()[-1]) if certo else {}
ok(certo and r.get("pago") == 0 and r.get("valida_ate") == dia_br(13) and r.get("creditos") == 3 and fila("tipo = 'promocao'") == "0",
   "Premium cria a promoção por 2 semanas (até hoje + 13), sem custo com o preço em R$ 0, e sem mandar e-mail — " + saida)
certo, saida = sql(f"select public.avisar_minha_promocao('{r.get('id')}')::text", papel="authenticated", user=dono)
r2 = json.loads(saida.splitlines()[-1]) if certo else {}
ok(certo and r2.get("aviso") == "enviado" and r2.get("avisados") == 1, "mandar por e-mail avisa quem favoritou e quer promoções — " + saida)
ok(um("select string_agg(para, ',') from public.emails_a_enviar where tipo = 'promocao'") == f"fabi{sufixo}@exemplo.com",
   "só quem favoritou, ligou promoções e confirmou o e-mail; nunca quem administra a academia")
html = um("select html from public.emails_a_enviar where tipo = 'promocao'") or ""
ok(um("select assunto from public.emails_a_enviar where tipo = 'promocao'") == "Promoção na Academia Exemplo Pinheiros: Primeira aula grátis"
   and "Primeira aula grátis" in html and "Válida até" in html and "utm_source=Email-promocao" in html and "aviso=promocoes" in html,
   "o e-mail traz a promoção, a validade, o link da ficha e o link para parar")
pid = r.get("id")
ok(um(f"select count(*) from public.promocoes where id = '{pid}'", papel="anon") == "1", "o visitante vê a promoção valendo")
ok(um(f"select count(*) from public.promocoes", papel="anon") == "1", "e só as valendo, de academia Premium no ar")
certo, _ = sql(f"select avisados from public.promocoes", papel="anon")
ok(not certo, "o visitante não vê quantas pessoas foram avisadas")
# Uma promoção por vez (SQL 20261016130000; eram 3).
certo, saida = salvar("Aula dupla com desconto")
ok(not certo and "uma promoção valendo" in saida and fila("tipo = 'promocao'") == "1", "uma promoção por vez: a segunda não entra enquanto a primeira vale")
certo, saida = salvar("Primeira aula grátis (mudou)", pid=f"'{pid}'", semanas=0)
ok(certo and um(f"select titulo || '|' || valida_ate from public.promocoes where id = '{pid}'") == f"Primeira aula grátis (mudou)|{dia_br(13)}" and fila("tipo = 'promocao'") == "1",
   "mudar o texto (0 semanas) mantém a validade e não manda e-mail de novo")
velha = um(f"insert into public.promocoes (academia_id, titulo, valida_ate) values ('{PINHEIROS}', 'Velha', public.hoje_em_brasilia() - 5) returning id")
certo, saida = salvar("Velha de volta", pid=f"'{velha}'")
ok(not certo and "uma promoção valendo" in saida, "trazer de volta uma vencida também respeita a uma por vez")
sql(f"delete from public.promocoes where id = '{velha}'")
certo, saida = salvar("Longa demais", semanas=13)
ok(not certo and "de 1 a 12 semanas" in saida, "de 1 a 12 semanas")
certo, saida = salvar("Longa demais", pid=f"'{pid}'", semanas=11)
ok(not certo and "12 semanas à frente" in saida, "somar semanas: no máximo 12 semanas à frente")
certo, saida = salvar("Sem semanas", semanas=0)
ok(not certo and "de 1 a 12 semanas" in saida, "a nova precisa de pelo menos 1 semana")
certo, saida = salvar("x", pid=f"'{pid}'")
ok(not certo and "30 letras" in saida, "título curto demais é recusado")
certo, saida = salvar("De outra academia", user=carla)
ok(not certo and "não administra" in saida, "quem não administra a academia não cria promoção")
lista = um(f"select count(*) || '|' || sum(avisados) || '|' || max(semanas) || '|' || trim_scale(max(pago)) from public.promocoes_da_minha_academia('{PINHEIROS}')", papel="authenticated", user=dono)
ok(lista == "1|1|2|0", "a academia vê as suas promoções, quantos o e-mail avisou, as semanas e o pago — " + str(lista))
ok(um(f"select count(*) from public.promocoes_da_minha_academia('{PINHEIROS}')", papel="authenticated", user=carla) == "0", "outra conta não vê as promoções da academia")
sql(f"update public.promocoes set valida_ate = public.hoje_em_brasilia() - 1 where id = '{pid}'")
ok(um(f"select count(*) from public.promocoes where id = '{pid}'", papel="anon") == "0", "promoção vencida sai do site")
ok(um(f"select valendo::text from public.promocoes_da_minha_academia('{PINHEIROS}') where id = '{pid}'", papel="authenticated", user=dono) == "false",
   "e continua na lista da academia, como encerrada")
sql(f"update public.promocoes set valida_ate = public.hoje_em_brasilia() + 3 where id = '{pid}'; update public.academias set plano = 'completo' where id = '{PINHEIROS}'")
ok(um(f"select count(*) from public.promocoes where id = '{pid}'", papel="anon") == "1", "no Completo, a promoção continua no site (22/10/2026)")
sql(f"update public.academias set plano = 'basico' where id = '{PINHEIROS}'")
ok(um("select count(*) from public.promocoes", papel="anon") == "0", "academia que volta ao Básico: as promoções somem do site")
sql(f"update public.academias set plano = 'premium' where id = '{PINHEIROS}'")
certo, _ = sql(f"select public.apagar_promocao('{pid}')", papel="authenticated", user=carla)
ok(not certo, "outra conta não apaga a promoção")
certo, saida = sql(f"select public.apagar_promocao('{pid}')", papel="authenticated", user=dono)
ok(certo and um(f"select count(*) from public.promocoes where id = '{pid}'") == "0", "a academia encerra a promoção")
token = um(f"select token_avisos from public.jogadores where user_id = '{fa}'")
ok(um(f"select public.parar_avisos('{token}', 'promocoes')", papel="anon") == "promocoes"
   and um(f"select promocoes::text || avisos_academias::text from public.jogadores where user_id = '{fa}'") == "falsefalse",
   "o link do e-mail desliga só as promoções")
# 14/10/2026 (SQL 20261015120000): envios de aviso pagos no Completo e no
# Premium; só o Premium publica promoções; o aviso vai também para quem está perto.
sql(f"delete from public.promocoes where academia_id = '{PINHEIROS}'; delete from public.emails_a_enviar where tipo in ('promocao', 'aviso_da_academia');"
    f"delete from public.avisos_das_academias where academia_id = '{PINHEIROS}';"
    f"update public.academias set plano = 'completo', envios_de_aviso = 0 where id = '{PINHEIROS}'")
saldo = lambda: um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'")
# A promoção na ficha paga por semana (SQL 20261022120000): R$ 10 no Completo,
# 20% menos no Premium; encerrar devolve as semanas que não começaram.
sql(f"update public.leilao_config set preco_promocao_semana = 10; update public.academias set envios_de_aviso = 25 where id = '{PINHEIROS}'")
certo, saida = salvar("Aula paga", semanas=4)
ok(not certo and "tem R$ 25" in saida and "menos semanas" in saida and saldo() == "25", "Completo: 4 semanas (R$ 40) não cabem em R$ 25 de créditos, e nada é cobrado")
certo, saida = salvar("Aula paga", semanas=2)
rp = json.loads(saida.splitlines()[-1]) if certo else {}
ok(certo and rp.get("pago") == 20 and rp.get("creditos") == 5 and saldo() == "5"
   and um(f"select semanas || '|' || trim_scale(pago) || '|' || valida_ate from public.promocoes where id = '{rp.get('id')}'") == f"2|20|{dia_br(13)}",
   "Completo publica 2 semanas: R$ 20 saem dos créditos — " + saida)
ok(um(f"select count(*) from public.promocoes where id = '{rp.get('id')}'", papel="anon") == "1", "e a promoção do Completo aparece no site")
certo, saida = salvar("Aula paga", pid=f"'{rp.get('id')}'", semanas=1)
ok(not certo and "tem R$ 5" in saida, "somar 1 semana sem créditos é recusado")
certo, saida = salvar("Aula paga (texto novo)", pid=f"'{rp.get('id')}'", semanas=0)
ok(certo and saldo() == "5", "mudar só o texto não custa nada")
sql(f"select public.somar_envios('{PINHEIROS}', 10)", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
certo, saida = salvar("Aula paga (texto novo)", pid=f"'{rp.get('id')}'", semanas=1)
ok(certo and saldo() == "5" and um(f"select semanas || '|' || trim_scale(pago) || '|' || valida_ate from public.promocoes where id = '{rp.get('id')}'") == f"3|30|{dia_br(20)}",
   "somar 1 semana: R$ 10, a validade anda 7 dias")
certo, saida = sql(f"select public.apagar_promocao('{rp.get('id')}')", papel="authenticated", user=dono)
ok(certo and saida.strip().splitlines()[-1] == "20" and saldo() == "25", "encerrar devolve as 2 semanas que ainda não começaram (R$ 20) — " + saida)
sql(f"update public.academias set plano = 'premium' where id = '{PINHEIROS}'")
meu = json.loads(um(f"select public.meu_leilao('{PINHEIROS}')::text", papel="authenticated", user=dono) or "{}")
ok(meu.get("preco_promocao") == 8 and meu.get("preco_promocao_semana") == 10, "o Parceiros lê o preço da semana: R$ 10, e R$ 8 no Premium — " + str({k: meu.get(k) for k in ("preco_promocao", "preco_promocao_semana")}))
certo, saida = salvar("Aula Premium", semanas=1)
ok(certo and json.loads(saida.splitlines()[-1]).get("pago") == 8 and saldo() == "17", "o Premium paga 20% menos: R$ 8 a semana")
certo, saida = sql("select public.mudar_preco_da_promocao(5)", papel="authenticated", user=dono)
ok(not certo and "Só o admin" in saida, "só o admin muda o preço da semana")
certo, saida = sql("select public.mudar_preco_da_promocao(-1)", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
ok(not certo and "R$ 0 a R$ 10.000" in saida, "o preço vai de R$ 0 a R$ 10.000")
ok(um("select public.mudar_preco_da_promocao(0)", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN) == "0"
   and um("select preco_promocao_semana from public.leilao_config") == "0", "o admin volta o preço a R$ 0")
sql(f"delete from public.promocoes where academia_id = '{PINHEIROS}'; update public.academias set plano = 'completo', envios_de_aviso = 0 where id = '{PINHEIROS}'")
enviar = lambda titulo="Turma nova aos sábados", msg="Abrimos uma turma para iniciantes aos sábados, às 9h.", user=dono: sql(
    f"select public.enviar_aviso_da_academia('{PINHEIROS}', '{titulo}', '{msg}')::text", papel="authenticated", user=user)
certo, saida = enviar()
ok(not certo and "não tem envios" in saida, "sem envios, a academia não manda aviso")
sql(f"update public.academias set envios_de_aviso = 5 where id = '{PINHEIROS}'", papel="authenticated", user=dono)
ok(saldo() == "0", "a academia não muda o próprio saldo de envios")
certo, saida = sql(f"select public.somar_envios('{PINHEIROS}', 2)", papel="authenticated", user=dono)
ok(not certo and "Só o admin" in saida, "só o admin soma envios")
data_antes = um(f"select dados_atualizados_em from public.academias where id = '{PINHEIROS}'")
ok(um(f"select public.somar_envios('{PINHEIROS}', 2)", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN) == "2"
   and um(f"select dados_atualizados_em from public.academias where id = '{PINHEIROS}'") == data_antes,
   "o admin soma 2 envios, e a ficha não muda a data de atualizada")
cidade_pin = um(f"select cidade from public.academias where id = '{PINHEIROS}'")
perto = jogador("Paula Perto", f"paulaperto{sufixo}@exemplo.com", promocoes="true", cidade=f"'{cidade_pin}'")
longe = jogador("Lia Longe", f"lialonge{sufixo}@exemplo.com", promocoes="true", cidade="'Fortaleza'")
buscou = jogador("Beto Buscou", f"betobuscou{sufixo}@exemplo.com", promocoes="true", cidade="'Fortaleza'")
lat_lng = um(f"select lat || ',' || lng from public.academias where id = '{PINHEIROS}'").split(",")
sql(f"select public.guardar_na_conta('ultima_busca', jsonb_build_object('cidade', 'X', 'lat', {float(lat_lng[0]) + 0.05}, 'lng', {lat_lng[1]}, 'em', 1))", papel="authenticated", user=buscou)
certo, saida = enviar(user=carla)
ok(not certo and "não administra" in saida, "outra conta não manda aviso pela academia")
certo, saida = enviar(msg="curta")
ok(not certo and "10 a 500" in saida, "mensagem curta demais é recusada")
certo, saida = enviar()
r4 = json.loads(saida.splitlines()[-1]) if certo else {}
paras = um("select string_agg(para, ',' order by para) from public.emails_a_enviar where tipo = 'aviso_da_academia'") or ""
ok(certo and r4.get("aviso") == "enviado" and r4.get("saldo") == 1 and saldo() == "1", "o Completo manda o aviso e gasta 1 envio — " + saida)
ok(f"paulaperto{sufixo}" in paras and f"betobuscou{sufixo}" in paras and f"lialonge{sufixo}" not in paras and f"ana{sufixo}" not in paras,
   "vai para quem é da cidade da academia e para quem buscou perto; não para quem é de longe nem para quem administra — " + paras)
htmla = um(f"select html from public.emails_a_enviar where tipo = 'aviso_da_academia' and para = 'paulaperto{sufixo}@exemplo.com'") or ""
ok("Turma nova aos sábados" in htmla and "perto de você" in htmla and "mandou uma promoção" in htmla and "aviso=promocoes" in htmla
   and "pediu, na sua conta do GuiaTennis, promoções das academias" in htmla and "mandou um aviso" not in htmla,
   "o e-mail traz a promoção (sem \"aviso\", 16/10/2026), diz \"perto de você\" e tem o link para parar")
certo, saida = enviar("Outro aviso")
r5 = json.loads(saida.splitlines()[-1]) if certo else {}
ok(certo and r5.get("aviso") == "semana" and saldo() == "1", "no máximo 1 aviso por semana: o segundo não sai nem gasta envio")
lista = json.loads(um(f"select public.avisos_da_minha_academia('{PINHEIROS}')::text", papel="authenticated", user=dono) or "{}")
ok(lista.get("saldo") == 1 and len(lista.get("avisos", [])) == 1 and lista["avisos"][0]["avisados"] >= 2 and lista.get("semana") is True,
   "a academia vê o saldo, os avisos mandados e que já avisou nesta semana")
ok(um(f"select public.avisos_da_minha_academia('{PINHEIROS}')::text", papel="authenticated", user=carla) in (None, "", "null"), "outra conta não vê os avisos da academia")
# Desde 16/10/2026 (SQL 20261016120000), tudo o que sai por e-mail é promoção.
ok(um(f"select string_agg(distinct tipo, ',') from public.avisos_das_academias where academia_id = '{PINHEIROS}'") == "promocao",
   "sem dizer o tipo, sai como promoção")
certo, saida = sql(f"select public.enviar_aviso_da_academia('{PINHEIROS}', 'Aula grátis', 'Primeira aula grátis para iniciantes.', 'aviso')::text", papel="authenticated", user=dono)
ok(certo and json.loads(saida.splitlines()[-1]).get("aviso") == "semana", "o tipo antigo (\"aviso\") não muda nada nem dá erro")
sql(f"delete from public.avisos_das_academias where academia_id = '{PINHEIROS}'; delete from public.emails_a_enviar where tipo = 'aviso_da_academia';"
    f"update public.academias set envios_de_aviso = 1, phone = '11977776666' where id = '{PINHEIROS}'")
certo, saida = sql(f"select public.enviar_aviso_da_academia('{PINHEIROS}', 'Aula grátis', 'Primeira aula grátis para iniciantes.', 'promocao')::text", papel="authenticated", user=dono)
email_promo = um(f"select assunto || '|' || html from public.emails_a_enviar where tipo = 'aviso_da_academia' and para = 'paulaperto{sufixo}@exemplo.com'") or ""
lista = json.loads(um(f"select public.avisos_da_minha_academia('{PINHEIROS}')::text", papel="authenticated", user=dono) or "{}")
ok(certo and email_promo.startswith("Promoção da ") and "mandou uma promoção" in email_promo and ">Promoção</p>" in email_promo
   and lista.get("avisos", [{}])[0].get("tipo") == "promocao", "o aviso como promoção: assunto, etiqueta e tipo na lista — " + email_promo[:60])
texto_promo = um(f"select replace(texto, E'\\n', ' ') from public.emails_a_enviar where tipo = 'aviso_da_academia' and para = 'paulaperto{sufixo}@exemplo.com'") or ""
ok("?chamar=whatsapp&amp;assunto=a%20promo%C3%A7%C3%A3o%20%22Aula%20gr%C3%A1tis%22&amp;utm_source=Email-promocao-da-academia" in email_promo
   and ">Chamar no WhatsApp</a>" in email_promo and "veja a ficha da academia" in email_promo and "Chamar no WhatsApp: " in texto_promo,
   "o botão do e-mail chama a academia no WhatsApp, com o assunto, passando pela ficha (SQL 20261015150000) — " + texto_promo[:80])
sql(f"update public.academias set envios_de_aviso = 1 where id = '{PINHEIROS}'")
# Premium: a promoção também gasta 1 envio (com desconto no preço, combinado à parte).
sql(f"delete from public.avisos_das_academias where academia_id = '{PINHEIROS}'; delete from public.emails_a_enviar where tipo in ('promocao', 'aviso_da_academia');"
    f"update public.academias set plano = 'premium' where id = '{PINHEIROS}'")
certo, saida = salvar("Aula experimental", detalhes="Grátis")
r6 = json.loads(saida.splitlines()[-1]) if certo else {}
certo, saida = sql(f"select public.avisar_minha_promocao('{r6.get('id')}')::text", papel="authenticated", user=dono)
ok(certo and json.loads(saida.splitlines()[-1]).get("aviso") == "enviado" and saldo() == "0", "Premium: mandar a promoção por e-mail gasta o último envio — " + saida)
sql(f"delete from public.promocoes where id = '{r6.get('id')}'")  # uma por vez: encerra antes da outra
certo, saida = salvar("Outra", detalhes="Sem envio")
r7 = json.loads(saida.splitlines()[-1]) if certo else {}
certo, saida = sql(f"select public.avisar_minha_promocao('{r7.get('id')}')::text", papel="authenticated", user=dono)
ok(not certo and "não tem envios" in saida, "sem envios, avisar depois pede para comprar um pacote")
sql(f"delete from public.promocoes where academia_id = '{PINHEIROS}'; update public.academias set plano = '{plano_antes}' where id = '{PINHEIROS}';")

# 23. A conta sai, a academia fica (SQL 20261020130000; antes, o pedido para
# tirar do guia, SQL 20261008150000, que saiu do site) --------------------------
print("\n# A conta sai, a academia fica")
admin_kw = admin_jwt
sql("truncate public.emails_a_enviar")
sair = um("insert into public.academias (name, status, cidade, bairro, plano) values ('Academia Que Fica', 'published', 'São Paulo', 'Lapa', 'premium') returning id")
resp_sai = parceiro("Rui Sai", f"rui{sufixo}@exemplo.com", sair)
equipe_sai = parceiro("Tati Equipe", f"tati{sufixo}@exemplo.com", sair, "equipe")
sql(f"update public.academia_vinculos set created_at = now() - interval '1 day' where user_id = '{equipe_sai}'")
outra_eq = parceiro("Ugo Equipe", f"ugo{sufixo}@exemplo.com", sair, "equipe")
certo, saida = sql(f"delete from public.academias where id = '{sair}'", **admin_kw)
ok(um(f"select count(*) from public.academias where id = '{sair}'") == "1", "nem o admin apaga a ficha publicada pelo site")
pend = um("insert into public.academias (name, status, cidade) values ('Cadastro Em Análise', 'pending', 'São Paulo') returning id")
sql(f"delete from public.academias where id = '{pend}'", **admin_kw)
ok(um(f"select count(*) from public.academias where id = '{pend}'") == "0", "o admin ainda recusa o cadastro em análise")
certo, saida = sql("select public.excluir_minha_conta_parceiros()", papel="authenticated", user=carla)
ok(not certo and "não é do GuiaTennis Parceiros" in saida, "conta só de jogador não usa a exclusão do Parceiros")
sql(f"select public.ativar_conta_de_jogador()", papel="authenticated", user=resp_sai)
sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{MOEMA}', 4, 'Boa do Rui')", papel="authenticated", user=resp_sai)
certo, saida = sql("select public.excluir_minha_conta_parceiros()", papel="authenticated", user=resp_sai)
ok(certo and um(f"select count(*) from auth.users where id = '{resp_sai}'") == "0" and um(f"select count(*) from public.academia_acessos where user_id = '{resp_sai}'") == "0",
   "o responsável exclui a própria conta" + ("" if certo else ": " + saida))
ok(um(f"select status || '|' || plano from public.academias where id = '{sair}'") == "published|premium", "com outro acesso, a academia fica no guia e o plano continua")
ok(um(f"select string_agg(papel, ',' order by created_at) from public.academia_vinculos where academia_id = '{sair}'") == "principal,equipe"
   and um(f"select papel from public.academia_vinculos where academia_id = '{sair}' and user_id = '{equipe_sai}'") == "principal",
   "o acesso mais antigo vira o responsável principal (e o plano passa a ser dele)")
mail = um(f"select assunto || '|' || para || '|' || (texto like '%Rui Sai excluiu a conta%' and texto like '%O plano Premium continua, agora em seu nome%')::text from public.emails_a_enviar where tipo = 'novo_responsavel'")
ok(mail == f"Agora você é o(a) responsável pela Academia Que Fica|tati{sufixo}@exemplo.com|true", "quem vira responsável recebe o e-mail, com o plano que passa a ser dele — " + str(mail))
ok(um("select count(*) from public.emails_a_enviar where tipo = 'plano'") == "0", "o plano não muda (sem e-mail de plano novo)")
ok(um("select count(*) from public.avaliacoes where comment = 'Boa do Rui' and user_id is null and autor_oculto and nome_autor is null") == "1", "as avaliações ficam, como \"Usuário do GuiaTennis\"")
ok(um(f"select count(*) from public.contas_excluidas where email = 'rui{sufixo}@exemplo.com'") == "0", "o e-mail não fica bloqueado: pode voltar")
# O último a sair: a academia volta ao Básico, sem responsável.
sql(f"delete from public.academia_vinculos where user_id = '{outra_eq}'")
sql("truncate public.emails_a_enviar")
certo, saida = sql("select public.excluir_minha_conta_parceiros()", papel="authenticated", user=equipe_sai)
ok(certo and um(f"select status || '|' || plano from public.academias where id = '{sair}'") == "published|basico"
   and um(f"select count(*) from public.academia_vinculos where academia_id = '{sair}'") == "0",
   "sem outro acesso, a academia fica no guia, no Básico e sem responsável" + ("" if certo else ": " + saida))
# A equipe sai sem mexer no plano.
sql(f"update public.academias set plano = 'completo' where id = '{sair}'")
dono_novo = parceiro("Vera Dona", f"vera{sufixo}@exemplo.com", sair)
eq2 = parceiro("Wil Equipe", f"wil{sufixo}@exemplo.com", sair, "equipe")
sql("select public.excluir_minha_conta_parceiros()", papel="authenticated", user=eq2)
ok(um(f"select plano from public.academias where id = '{sair}'") == "completo"
   and um(f"select papel from public.academia_vinculos where academia_id = '{sair}' and user_id = '{dono_novo}'") == "principal",
   "quem é da equipe sai e o plano e o responsável continuam")
# Desde 23/10/2026 (SQL 20261023120000), excluir pelo site dos jogadores
# exclui a mesma conta do Parceiros: o login sai e a academia fica.
eq_jog = parceiro("Yara Equipe", f"yara{sufixo}@exemplo.com", sair, "equipe")
sql("select public.ativar_conta_de_jogador()", papel="authenticated", user=eq_jog)
certo, saida = sql("select public.excluir_minha_conta_jogador()", papel="authenticated", user=eq_jog)
ok(certo and um(f"select count(*) from auth.users where id = '{eq_jog}'") == "0" and um(f"select count(*) from public.academia_acessos where user_id = '{eq_jog}'") == "0"
   and um(f"select count(*) from public.academia_vinculos where user_id = '{eq_jog}'") == "0" and um(f"select plano from public.academias where id = '{sair}'") == "completo",
   "excluir pelo site dos jogadores exclui também o Parceiros (o login inteiro); a academia e o plano ficam" + ("" if certo else ": " + saida))
# O admin exclui o responsável: a academia também fica (e vai para quem sobrar).
eq3 = parceiro("Xis Equipe", f"xis{sufixo}@exemplo.com", sair, "equipe")
certo, saida = sql(f"select public.excluir_conta_admin('{dono_novo}', 'Pediu academia que não representa')", **admin_kw)
ok(certo and um(f"select plano from public.academias where id = '{sair}'") == "completo"
   and um(f"select papel from public.academia_vinculos where academia_id = '{sair}' and user_id = '{eq3}'") == "principal",
   "o admin exclui o responsável: a academia fica, com quem sobrou como responsável" + ("" if certo else ": " + saida))
sql(f"delete from public.academia_vinculos where academia_id = '{sair}'; update public.academias set status = 'pending' where id = '{sair}';")
sql(f"delete from public.academias where id = '{sair}'", **admin_kw)
sql("truncate public.emails_a_enviar")

# 24. O chat de ajuda guardado na conta (SQL 20261009120000) ----------------------
print("\n# Conversas do chat na conta")
ana_chat = parceiro("Ana Chat", f"anachat{sufixo}@exemplo.com")
bia_chat = parceiro("Bia Chat", f"biachat{sufixo}@exemplo.com")
conversa = json.dumps([{"de": "gt", "texto": "Oi! Escreva a sua dúvida."}, {"de": "eu", "texto": "esqueci minha senha"},
                       {"de": "gt", "texto": "Na tela de entrar...", "acoes": [{"t": "Entrar", "ir": "entrar"}]}]).replace("'", "''")
certo, saida = sql(f"select public.guardar_conversa_de_ajuda(null, 'parceiros', null, '{conversa}'::jsonb)", papel="anon")
ok(not certo, "sem conta, nada é guardado")
certo, saida = sql("insert into public.conversas_de_ajuda (user_id, titulo) values (auth.uid(), 'x')", papel="authenticated", user=ana_chat)
ok(not certo, "a tabela não recebe gravação direta: só pela função")
cid = um(f"select public.guardar_conversa_de_ajuda(null, 'parceiros', null, '{conversa}'::jsonb)", papel="authenticated", user=ana_chat)
ok(bool(cid) and um(f"select titulo || '|' || jsonb_array_length(mensagens) from public.conversas_de_ajuda where id = '{cid}'") == "esqueci minha senha|3",
   "a primeira dúvida cria a conversa, com ela de título")
mais = json.dumps(json.loads(conversa.replace("''", "'")) + [{"de": "eu", "texto": "Ainda preciso de ajuda"}, {"de": "gt", "texto": "Tudo bem."}]).replace("'", "''")
outra = um(f"select public.guardar_conversa_de_ajuda('{cid}', 'parceiros', 'esqueci minha senha', '{mais}'::jsonb)", papel="authenticated", user=ana_chat)
ok(outra == cid and um(f"select jsonb_array_length(mensagens) from public.conversas_de_ajuda where id = '{cid}'") == "5", "a mesma conversa é atualizada")
ok(um("select count(*) from public.conversas_de_ajuda", papel="authenticated", user=ana_chat) == "1"
   and um("select count(*) from public.conversas_de_ajuda", papel="authenticated", user=bia_chat) == "0", "cada conta só lê as próprias conversas")
da_bia = um(f"select public.guardar_conversa_de_ajuda('{cid}', 'parceiros', null, '{conversa}'::jsonb)", papel="authenticated", user=bia_chat)
ok(da_bia and da_bia != cid and um(f"select jsonb_array_length(mensagens) from public.conversas_de_ajuda where id = '{cid}'") == "5",
   "o id de outra conta não mexe na conversa dela: vira uma conversa nova de quem mandou")
sql("delete from public.conversas_de_ajuda", papel="authenticated", user=bia_chat)
ok(um(f"select count(*) from public.conversas_de_ajuda where id = '{cid}'") == "1", "outra conta não apaga")
for ruim, porque in [("[]", "conversa vazia"), ('[{"de": "x", "texto": "oi"}]', "quem fala só pode ser a pessoa ou o chat"),
                     (json.dumps([{"de": "eu", "texto": "a" * 301}]), "o que a pessoa escreve tem até 300 letras"),
                     ('[{"de": "gt", "texto": "Oi!"}]', "sem nenhuma dúvida, não guarda")]:
    certo, _ = sql(f"select public.guardar_conversa_de_ajuda(null, 'parceiros', null, '{ruim}'::jsonb)", papel="authenticated", user=ana_chat)
    ok(not certo, "recusa: " + porque)
certo, _ = sql(f"select public.guardar_conversa_de_ajuda(null, 'outro', null, '{conversa}'::jsonb)", papel="authenticated", user=ana_chat)
ok(not certo, "recusa chat de site que não existe")
um(f"select public.guardar_conversa_de_ajuda(null, 'parceiros', null, '{conversa}'::jsonb) from generate_series(1, 51)", papel="authenticated", user=ana_chat)
ok(um(f"select count(*) from public.conversas_de_ajuda where user_id = '{ana_chat}'") == "50", "ficam as 50 conversas mais recentes")
certo, _ = sql(f"delete from public.conversas_de_ajuda where id in (select id from public.conversas_de_ajuda limit 3)", papel="authenticated", user=ana_chat)
ok(certo and um(f"select count(*) from public.conversas_de_ajuda where user_id = '{ana_chat}'") == "47", "a própria conta apaga as conversas")
# Site dos jogadores e "Resolvida" (SQL 20261015130000).
rid = um(f"select public.guardar_conversa_de_ajuda(null, 'jogadores', null, '{conversa}'::jsonb, true)", papel="authenticated", user=ana_chat)
ok(um(f"select site || '|' || resolvida from public.conversas_de_ajuda where id = '{rid}'") == "jogadores|true", "a conversa do site dos jogadores vai para a conta, marcada como resolvida")
um(f"select public.guardar_conversa_de_ajuda('{rid}', 'jogadores', null, '{mais}'::jsonb)", papel="authenticated", user=ana_chat)
ok(um(f"select resolvida from public.conversas_de_ajuda where id = '{rid}'") == "t", "sem dizer, o \"resolvida\" não muda (o site antigo continua guardando)")
um(f"select public.guardar_conversa_de_ajuda('{rid}', 'jogadores', null, '{mais}'::jsonb, false)", papel="authenticated", user=ana_chat)
ok(um(f"select resolvida from public.conversas_de_ajuda where id = '{rid}'") == "f", "pergunta nova reabre a conversa")
ok(um(f"select count(*) from public.conversas_de_ajuda where user_id = '{ana_chat}' and site = 'parceiros'") == "47",
   "as 50 mais recentes contam por site: a do site dos jogadores não apaga a do Parceiros")
sql(f"delete from auth.users where id = '{ana_chat}'")
ok(um(f"select count(*) from public.conversas_de_ajuda where user_id = '{ana_chat}'") == "0", "excluir a conta apaga as conversas")

# 25. Lembrete de conferir a ficha parada há 3 meses (SQL 20261009130000) ---------
print("\n# Lembrete de conferir a ficha")
sql("set local session_replication_role = replica; update public.academias set dados_atualizados_em = now();"
    "delete from public.lembretes_de_ficha; delete from public.emails_a_enviar where tipo = 'ficha_parada';")
parada = um("insert into public.academias (name, status, bairro, cidade) values ('Academia Parada', 'published', 'Lapa', 'São Paulo') returning id")
sql(f"update public.academias set plano = 'completo' where id = '{parada}'")  # o Básico tem 1 pessoa só
lia = parceiro("Lia Parada", f"liaparada{sufixo}@exemplo.com", parada)
teo = parceiro("Teo Equipe", f"teoparada{sufixo}@exemplo.com", parada, papel="equipe")
parceiro("Rui Sem Confirmar", f"ruiparada{sufixo}@exemplo.com", parada, papel="equipe", confirmado=False)
def parar_a_ficha(dias=100):
    sql(f"set local session_replication_role = replica; update public.academias set dados_atualizados_em = now() - interval '{dias} days' where id = '{parada}'")
lembrar = lambda: um("select public.preparar_lembretes_de_ficha()")
parar_a_ficha(80)
ok(lembrar() == "0" and fila("tipo = 'ficha_parada'") == "0", "ficha com menos de 3 meses: nada")
parar_a_ficha()
ok(lembrar() == "1", "ficha parada há 3 meses: lembra a academia")
ok(um("select string_agg(para, ',' order by para) from public.emails_a_enviar where tipo = 'ficha_parada'") == f"liaparada{sufixo}@exemplo.com,teoparada{sufixo}@exemplo.com",
   "vai para quem administra com o e-mail confirmado (responsável e equipe)")
html = um("select html from public.emails_a_enviar where tipo = 'ficha_parada' limit 1") or ""
curto = parada.replace("-", "")[-8:]
ok(um("select assunto from public.emails_a_enviar where tipo = 'ficha_parada' limit 1") == "Confira a ficha da Academia Parada no GuiaTennis"
   and "Conferir a ficha" in html and f"/parceiros/ficha?abrir={curto}&amp;utm_source=Email-ficha" in html
   and "há 3 meses" in html and "atualizada hoje" in html and "aviso=parceiros" in html,
   "o e-mail diz desde quando, pede para conferir e salvar, abre a ficha da academia e tem o link para parar")
texto = sql("select texto from public.emails_a_enviar where tipo = 'ficha_parada' limit 1")[1]  # várias linhas
ok(f"/parceiros/ficha?abrir={curto}&utm_source=Email-ficha" in texto, "a versão em texto tem o link")
ok(lembrar() == "0" and fila("tipo = 'ficha_parada'") == "2", "no dia seguinte, não repete")
# Três meses depois, ainda parada (a fila já foi limpa): lembra de novo.
sql(f"update public.lembretes_de_ficha set lembrada_em = now() - interval '100 days' where academia_id = '{parada}';"
    "delete from public.emails_a_enviar where tipo = 'ficha_parada';")
sql(f"update public.academia_acessos set avisos_por_email = false where user_id = '{teo}'")
parar_a_ficha(190)
ok(lembrar() == "1" and um("select string_agg(para, ',') from public.emails_a_enviar where tipo = 'ficha_parada'") == f"liaparada{sufixo}@exemplo.com",
   "continua parada 3 meses depois: lembra de novo, menos quem desligou os avisos")
ok("há 6 meses" in (um("select html from public.emails_a_enviar where tipo = 'ficha_parada'") or ""), "o e-mail conta os meses")
# A academia salvou a ficha: a data volta a hoje e o lembrete para.
sql(f"update public.lembretes_de_ficha set lembrada_em = now() - interval '100 days' where academia_id = '{parada}';"
    "delete from public.emails_a_enviar where tipo = 'ficha_parada';")
certo, saida = sql(f"update public.academias set name = name where id = '{parada}'", papel="authenticated", user=lia)
ok(certo and lembrar() == "0", "salvou a ficha: não lembra" + ("" if certo else ": " + saida))
parar_a_ficha()
sql(f"update public.academias set pausada = true where id = '{parada}'")
ok(lembrar() == "0", "academia pausada não recebe")
sql(f"update public.academias set pausada = false where id = '{parada}'")
sql(f"update public.academia_acessos set email_confirmado_em = null where user_id = '{lia}'")
ok(lembrar() == "0" and um(f"select lembrada_em < now() - interval '90 days' from public.lembretes_de_ficha where academia_id = '{parada}'") == "t",
   "sem ninguém para receber, não anota (tenta de novo no dia seguinte)")
sql(f"update public.academia_acessos set email_confirmado_em = now() where user_id = '{lia}'")
sql("select public.preparar_avisos_do_dia()")
ok(fila("tipo = 'ficha_parada'") == "1", "sai junto com os avisos do dia (10h de Brasília)")
sem_dono = um("insert into public.academias (name, status) values ('Academia Sem Dono', 'published') returning id")
sql(f"set local session_replication_role = replica; update public.academias set dados_atualizados_em = now() - interval '200 days' where id = '{sem_dono}'")
ok(lembrar() == "0", "academia sem ninguém no Parceiros: nada")
certo, _ = sql("select public.preparar_lembretes_de_ficha()", papel="anon")
ok(not certo, "o visitante não dispara o lembrete")
certo, _ = sql("select * from public.lembretes_de_ficha", papel="authenticated", user=lia)
ok(not certo, "a tabela dos lembretes não é lida pelo site")
sql(f"delete from public.academias where id in ('{parada}', '{sem_dono}')")
ok(um(f"select count(*) from public.lembretes_de_ficha where academia_id = '{parada}'") == "0", "apagar a academia apaga o lembrete")

# 26. Lembrete para o jogador que não entra há 3 meses (SQL 20261009140000) -------
print("\n# Lembrete de volta do jogador")
sql("delete from public.emails_a_enviar where tipo = 'volta';"
    "update public.jogadores set visto_em = now();"  # as contas das outras seções: ativas
    "set local session_replication_role = replica; update public.academias set publicada_em = now() - interval '200 days';")
def sumir(uid, dias=120):
    sql(f"update public.jogadores set visto_em = null, created_at = now() - interval '{dias} days' where user_id = '{uid}';"
        f"update auth.users set last_sign_in_at = now() - interval '{dias} days' where id = '{uid}'")
vera = jogador("Vera Volta", f"veravolta{sufixo}@exemplo.com", cidade="'Sao Paulo'")
sumir(vera)
sem_cidade = jogador("Caio Sem Cidade", f"caiovolta{sufixo}@exemplo.com")
sumir(sem_cidade)
nao_conf_v = jogador("Nina Não Confirmou", f"ninavolta{sufixo}@exemplo.com", confirmado=False)
sumir(nao_conf_v)
desligou = jogador("Otto Desligou", f"ottovolta{sufixo}@exemplo.com", lembrete_de_volta="false")
sumir(desligou)
ativa = jogador("Pia Ativa", f"piavolta{sufixo}@exemplo.com")
sumir(ativa, 30)
sql(f"update public.jogadores set visto_em = now() - interval '120 days' where user_id = '{dono}'")
nova_sp = academia_nova("Quadra Recém Aberta", -23.55, -46.63, ["saibro"])
sql(f"set local session_replication_role = replica; update public.academias set publicada_em = now() - interval '10 days' where id = '{nova_sp}'")
sql("select public.preparar_lembretes_de_volta()")
para = um("select string_agg(para, ',' order by para) from public.emails_a_enviar where tipo = 'volta'") or ""
ok(para == f"caiovolta{sufixo}@exemplo.com,veravolta{sufixo}@exemplo.com",
   "vai para quem não entra há 3 meses, com o e-mail confirmado, mesmo sem ter ligado avisos — " + para)
ok(f"ana{sufixo}@" not in para, "quem administra academia não recebe (já recebe o resumo do mês)")
ok(um(f"select assunto from public.emails_a_enviar where para = 'veravolta{sufixo}@exemplo.com'") == "1 academia nova em Sao Paulo desde a sua última visita",
   "com cidade: o assunto conta as academias novas desde a última visita")
html = um(f"select html from public.emails_a_enviar where para = 'veravolta{sufixo}@exemplo.com'") or ""
ok("Quadra Recém Aberta" in html and "Faz 3 meses que você não entra" in html and "Vera" in html
   and "/quadras/sao-paulo?utm_source=Email-volta" in html and "aviso=volta" in html and "Ver academias em Sao Paulo" in html,
   "o e-mail traz o nome, há quantos meses, as academias novas, o botão da cidade e o link para parar")
ok(um(f"select assunto from public.emails_a_enviar where para = 'caiovolta{sufixo}@exemplo.com'") == "Faz tempo que você não passa no GuiaTennis"
   and "Buscar academias" in (um(f"select html from public.emails_a_enviar where para = 'caiovolta{sufixo}@exemplo.com'") or ""),
   "sem cidade: o lembrete simples, com \"Buscar academias\"")
ok(um("select public.preparar_lembretes_de_volta()") == "0" and fila("tipo = 'volta'") == "2", "não repete enquanto a pessoa não voltar")
certo, _ = sql("select public.marcar_visita_da_conta()", papel="authenticated", user=vera)
ok(certo and um(f"select visto_em > now() - interval '1 minute' from public.jogadores where user_id = '{vera}'") == "t", "abrir o site com a conta anota a visita")
sql(f"update public.jogadores set visto_em = now() - interval '1 hour' where user_id = '{vera}'")
sql("select public.marcar_visita_da_conta()", papel="authenticated", user=vera)
ok(um(f"select visto_em < now() - interval '50 minutes' from public.jogadores where user_id = '{vera}'") == "t", "no máximo uma anotação a cada 12 horas")
# Voltou e sumiu de novo: depois de mais 3 meses, um lembrete novo.
sql(f"update public.jogadores set lembrado_de_volta_em = now() - interval '200 days', visto_em = now() - interval '100 days' where user_id = '{vera}'")
ok(um("select public.preparar_lembretes_de_volta()") == "1" and fila(f"tipo = 'volta' and para = 'veravolta{sufixo}@exemplo.com'") == "2",
   "voltou e ficou mais 3 meses sem entrar: um lembrete novo")
certo, _ = sql("update public.jogadores set visto_em = '2020-01-01' where user_id = auth.uid()", papel="authenticated", user=vera)
ok(not certo, "a conta não escreve a data da visita à mão")
certo, _ = sql("update public.jogadores set lembrete_de_volta = false where user_id = auth.uid()", papel="authenticated", user=sem_cidade)
ok(certo and um(f"select lembrete_de_volta::text from public.jogadores where user_id = '{sem_cidade}'") == "false", "a conta desliga o lembrete em Minha conta")
token = um(f"select token_avisos from public.jogadores where user_id = '{vera}'")
sql(f"update public.jogadores set avisos_academias = true where user_id = '{vera}'")
ok(um(f"select public.parar_avisos('{token}', 'volta')", papel="anon") == "volta"
   and um(f"select lembrete_de_volta::text || avisos_academias::text from public.jogadores where user_id = '{vera}'") == "falsetrue",
   "o link do e-mail desliga só o lembrete")
sql(f"update public.jogadores set lembrete_de_volta = true where user_id = '{vera}'")
um(f"select public.parar_avisos('{token}', 'todos')", papel="anon")
ok(um(f"select lembrete_de_volta::text from public.jogadores where user_id = '{vera}'") == "false", "\"todos\" também desliga o lembrete")
certo, _ = sql("select public.preparar_lembretes_de_volta()", papel="anon")
ok(not certo, "o visitante não dispara o lembrete")
sql(f"delete from public.academias where id = '{nova_sp}'")

# 27. Resumo do mês para quem administra a academia (SQL 20261009150000) ---------
print("\n# Resumo do mês do Parceiros")
sql("delete from public.emails_a_enviar where tipo = 'resumo_do_mes'")
resumo = um("insert into public.academias (name, status, bairro, cidade) values ('Academia do Resumo', 'published', 'Lapa', 'São Paulo') returning id")
sql(f"set local session_replication_role = replica; update public.academias set plano = 'completo', publicada_em = '2026-08-01' where id = '{resumo}'")
rita = parceiro("Rita Resumo", f"ritaresumo{sufixo}@exemplo.com", resumo)
saulo = parceiro("Saulo Equipe", f"sauloresumo{sufixo}@exemplo.com", resumo, papel="equipe")
cliques = [("visualizacao", "2026-09-10 15:00+00", "Instagram"), ("visualizacao", "2026-09-11 15:00+00", "Instagram"),
           ("visualizacao", "2026-09-30 23:00+00", "Google"),  # 20h de 30/09 em Brasília: setembro
           ("visualizacao", "2026-10-01 02:00+00", "Google"),  # 23h de 30/09 em Brasília: setembro
           ("visualizacao", "2026-10-01 04:00+00", "Google"),  # 1h de 01/10 em Brasília: outubro, fora
           ("visualizacao", "2026-08-05 15:00+00", "Direto"), ("visualizacao", "2026-08-06 15:00+00", "Direto"),
           ("whatsapp", "2026-09-12 15:00+00", ""), ("compartilhar", "2026-09-12 16:00+00", "")]
sql("insert into public.cliques (academia_id, tipo, created_at, origem) values "
    + ", ".join(f"('{resumo}', '{t}', '{d}', '{o}')" for t, d, o in cliques))
sql(f"set local session_replication_role = replica; insert into public.avaliacoes (academia_id, stars, comment, nome_autor, created_at) values "
    f"('{resumo}', 5, 'Ótima', 'Joana', '2026-09-15 12:00+00'), ('{resumo}', 4, 'Boa', 'Lúcio', '2026-09-20 12:00+00')")
mes = lambda dia="2026-10-02": um(f"select public.preparar_resumos_do_mes('{dia}')")
ok(mes("2026-10-08") == "0", "depois do dia 7, não sai")
mes()
deles = f"tipo = 'resumo_do_mes' and para in ('ritaresumo{sufixo}@exemplo.com', 'sauloresumo{sufixo}@exemplo.com')"
ok(fila(deles) == "2", "sai para cada pessoa da academia")
ok(um(f"select assunto from public.emails_a_enviar where para = 'ritaresumo{sufixo}@exemplo.com' and tipo = 'resumo_do_mes'")
   == "Setembro na Academia do Resumo: 4 acessos à ficha", "o assunto traz o mês e os acessos (o mês contado no horário de Brasília)")
html = um(f"select html from public.emails_a_enviar where para = 'ritaresumo{sufixo}@exemplo.com' and tipo = 'resumo_do_mes'") or ""
curto = resumo.replace("-", "")[-8:]
ok("100% a mais que em agosto (2)" in html and "avaliações novas" in html and "média 4,5 ★" in html and "2 avaliações esperam resposta" in html,
   "acessos com o mês anterior, avaliações novas com a média e as que esperam resposta")
ok("Quem chamou" not in html and "De onde vieram" not in html, "fora do Premium, só o que o plano mostra no painel")
ok(f"/parceiros/painel?abrir={curto}&amp;utm_source=Email-resumo" in html and "Abrir o GuiaTennis Parceiros" in html and "aviso=parceiros" in html,
   "o botão abre o painel da academia e há o link para parar")
mes()
ok(fila(deles) == "2", "uma vez por mês")
sql(f"update public.academias set plano = 'premium' where id = '{resumo}'; delete from public.emails_a_enviar where {deles}")
sql(f"update public.academia_acessos set avisos_por_email = false where user_id = '{saulo}'")
mes()
ok(fila(deles) == "1", "quem desligou os avisos não recebe")
html = um(f"select html from public.emails_a_enviar where {deles}") or ""
ok("WhatsApp 1 · Instagram 0 · site 0" in html and "1 pessoa compartilhou" in html and "Google (2), Instagram (2)" in html
   and f"/parceiros/desempenho?abrir={curto}" in html and "Ver o desempenho" in html,
   "Premium: também quem chamou, quem compartilhou e de onde vieram")
texto = sql(f"select texto from public.emails_a_enviar where {deles}")[1]
ok("• 4 acessos à ficha" in texto and "Quem chamou: WhatsApp 1" in texto, "a versão em texto tem os mesmos números")
sql(f"delete from public.emails_a_enviar where {deles}; update public.academias set pausada = true where id = '{resumo}'")
mes()
ok(fila(deles) == "0", "academia pausada não recebe")
sql(f"update public.academias set pausada = false where id = '{resumo}'")
sql(f"set local session_replication_role = replica; update public.academias set publicada_em = '2026-10-01 12:00+00' where id = '{resumo}'")
mes()
ok(fila(deles) == "0", "academia que entrou depois do mês: nada")
sql(f"set local session_replication_role = replica; update public.academias set publicada_em = '2026-08-01' where id = '{resumo}'")
sql("select public.preparar_avisos_do_dia()")
ok(um("select count(*) from public.emails_a_enviar where tipo in ('volta', 'ficha_parada')") is not None, "os avisos do dia rodam com os lembretes e o resumo sem erro")
certo, _ = sql("select public.preparar_resumos_do_mes()", papel="authenticated", user=rita)
ok(not certo, "quem administra não dispara o resumo")
sql(f"delete from public.academias where id = '{resumo}'")

# 28. Falhas do site (SQL 20261011120000) ------------------------------------------
print("\n# Falhas do site")
sql("truncate public.falhas_do_site; truncate public.emails_a_enviar")


def falha(papel="anon", user=None, email=None, **campos):
    f = {"codigo": "K7Q2MX", "visita": "visita" + sufixo, "site": "jogadores", "acao": "Enviar a avaliação", "tipo": "banco",
         "mensagem": "Could not find the function public.x", "tela": "/academia/so-aula-1?abrir=2", "dispositivo": "Celular",
         "navegador": "Safari 17", "sistema": "iOS 17", "aviso": True}
    f.update(campos)
    return um(f"select public.registrar_falha('{json.dumps(f).replace(chr(39), chr(39) * 2)}'::jsonb)", papel=papel, user=user, email=email)


ok(falha() == "t", "o visitante registra a falha")
linha = um("select codigo || '|' || quem || '|' || tela || '|' || tipo || '|' || aviso_na_tela from public.falhas_do_site")
ok(linha == "K7Q2MX|visitante|/academia/so-aula-1|banco|true", "guarda o código, quem (pelo login), a tela sem o \"?\" e se a pessoa viu o aviso")
certo, _ = sql("select count(*) from public.falhas_do_site", papel="anon")
ok(not certo, "o visitante não lê as falhas")
certo, _ = sql("insert into public.falhas_do_site (codigo, grupo, acao) values ('AAAAAA', 'x', 'y')", papel="anon")
ok(not certo, "ninguém grava direto na tabela, só pela função")
ok(um("select count(*) from public.falhas_do_site", papel="authenticated", user=carla, email=f"carla{sufixo}@exemplo.com") == "0",
   "um jogador não lê as falhas")
ok(fila("tipo = 'falha_no_site'") == "1" and "Enviar a avaliação" in (um("select assunto from public.emails_a_enviar where tipo = 'falha_no_site'") or ""),
   "falha nova manda e-mail ao admin")
corpo = um("select html from public.emails_a_enviar where tipo = 'falha_no_site'") or ""
ok("K7Q2MX" in corpo and "/admin/falhas" in corpo and "Safari 17" in corpo, "o e-mail traz o código, o aparelho e o link para Falhas no painel")
ok(falha(codigo="ABC234", mensagem="Could not find the function public.x") == "t" and fila("tipo = 'falha_no_site'") == "1",
   "a mesma falha de novo não manda outro e-mail")
ok(falha(codigo="DEF567", acao="Salvar a busca", mensagem="timeout") == "t" and fila("tipo = 'falha_no_site'") == "1",
   "outra falha nova nas mesmas 3 horas fica só no painel")
sql("truncate public.emails_a_enviar")
ok(falha(codigo="DEF568", acao="Abrir a ficha", tipo="rede", mensagem="Failed to fetch") == "t" and fila("tipo = 'falha_no_site'") == "0",
   "falha de conexão (a internet de quem usa) fica no painel, sem e-mail")
ok(um("select count(distinct grupo) from public.falhas_do_site") == "3" and um("select count(*) from public.falhas_do_site where acao = 'Enviar a avaliação'") == "2"
   and um("select count(distinct grupo) from public.falhas_do_site where acao = 'Enviar a avaliação'") == "1", "as iguais ficam no mesmo grupo")
ok(falha(codigo="GHJ789", mensagem="Erro 503 em 12345 ms") == "t" and falha(codigo="GHJ78A".replace("A", "2"), mensagem="Erro 503 em 9 ms") == "t"
   and um("select count(distinct grupo) from public.falhas_do_site where mensagem like 'Erro 503%'") == "1",
   "números diferentes na mensagem não separam a falha")
falha(codigo="LMN234", mensagem=f"duplicate key (email)=(maria{sufixo}@exemplo.com) whatsapp (11) 98765-4321 cpf 12345678901",
      detalhe="Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.x")
gravada = um("select mensagem || '|' || detalhe from public.falhas_do_site where codigo = 'LMN234'") or ""
ok("@" not in gravada and "98765" not in gravada and "12345678901" not in gravada and "eyJ" not in gravada and "[e-mail]" in gravada,
   "e-mail, telefone, números longos e chaves saem da mensagem")
for ruim, porque in [({"codigo": "abc"}, "código fora do formato"), ({"codigo": "OOOOOO"}, "código com letra que confunde (O)"), ({"acao": ""}, "sem a ação")]:
    ok(falha(**ruim) == "f", "ignora: " + porque)
ok(falha(codigo="PQR234", tipo="inventado", site="outro", visita="NÃO VALE") == "t"
   and um("select tipo || '|' || site || '|' || coalesce(visita, '-') from public.falhas_do_site where codigo = 'PQR234'") == "codigo|jogadores|-",
   "tipo, site e visita estranhos viram o padrão, sem dar erro")
ok(falha(codigo="STU234", academia=PINHEIROS) == "t" and um(f"select academia_id from public.falhas_do_site where codigo = 'STU234'") == PINHEIROS
   and falha(codigo="STU235", academia="00000000-0000-4000-8000-999999999999") == "t"
   and um("select coalesce(academia_id::text, '-') from public.falhas_do_site where codigo = 'STU235'") == "-",
   "a academia entra só se existir")
ok(falha(codigo="VWX234", papel="authenticated", user=carla, email=f"carla{sufixo}@exemplo.com") == "t"
   and um("select quem from public.falhas_do_site where codigo = 'VWX234'") == "jogador", "o banco sabe que foi um jogador com conta")
ok(falha(codigo="VWX235", papel="authenticated", user=dono, email=f"ana{sufixo}@exemplo.com") == "t"
   and um("select quem from public.falhas_do_site where codigo = 'VWX235'") == "academia", "e que foi uma conta do Parceiros")
admin_uid = um(f"select id from auth.users where email = '{ADMIN}'") or login(ADMIN)
sql("truncate public.emails_a_enviar")
ok(falha(codigo="YZA234", acao="Excluir a avaliação", papel="authenticated", user=admin_uid, email=ADMIN) == "t"
   and um("select quem from public.falhas_do_site where codigo = 'YZA234'") == "admin" and fila("tipo = 'falha_no_site'") == "0",
   "a falha do admin fica marcada como dele e não manda e-mail")
# Limite por visita: 30 por hora.
sql("truncate public.falhas_do_site")
for i in range(32):
    falha(codigo="Q" + "23456789ABCDEFGHJKLMNPQRSTUVWXYZ"[i] + "2345", visita="enchendo" + sufixo)
ok(um(f"select count(*) from public.falhas_do_site where visita = 'enchendo{sufixo}'") == "30", "até 30 falhas por visita a cada hora")
# O admin lê, procura pelo código e resolve.
lista = um("select count(*) from public.falhas_admin(30)", papel="authenticated", user=admin_uid, email=ADMIN)
ok(lista == "30", "o admin vê as falhas dos últimos dias")
ok(um("select count(*) from public.falhas_admin(30)", papel="authenticated", user=carla, email=f"carla{sufixo}@exemplo.com") == "0",
   "a função do admin não devolve nada para os outros")
sql("set local session_replication_role = replica; update public.falhas_do_site set created_at = now() - interval '40 days' where codigo = 'Q22345'")
ok(um("select count(*) from public.falhas_admin(30, 'q2-2345')", papel="authenticated", user=admin_uid, email=ADMIN) == "1",
   "pelo código acha a falha de qualquer dia, com letra minúscula e traço")
grupo = um("select grupo from public.falhas_do_site limit 1")
ok(um(f"select public.resolver_falhas_admin('{grupo}')", papel="authenticated", user=admin_uid, email=ADMIN) == "30",
   "\"Marcar como resolvida\" fecha todas as do grupo")
certo, _ = sql(f"select public.resolver_falhas_admin('{grupo}')", papel="authenticated", user=carla, email=f"carla{sufixo}@exemplo.com")
ok(not certo, "só o admin marca como resolvida")
sql("truncate public.emails_a_enviar")
ok(falha(codigo="BCD234", visita="outra" + sufixo) == "t" and fila("tipo = 'falha_no_site'") == "1"
   and "voltou" in (um("select lower(assunto) from public.emails_a_enviar where tipo = 'falha_no_site'") or ""),
   "a falha que volta depois de resolvida manda e-mail de novo (\"Falha voltou\")")
# Passou de 90 dias, sai.
sql("set local session_replication_role = replica; update public.falhas_do_site set created_at = now() - interval '91 days' where codigo = 'Q22345'")
falha(codigo="EFG234", visita="limpa" + sufixo)
ok(um("select count(*) from public.falhas_do_site where codigo = 'Q22345'") == "0", "o que passou de 90 dias sai")
sql("truncate public.falhas_do_site; truncate public.emails_a_enviar")

# 29. Avisos para toda a equipe (SQL 20261013120000) ------------------------------
print("\n# Avisos para toda a equipe")
sql("truncate public.emails_a_enviar")
eq = um("insert into public.academias (name, status, cidade, bairro, plano) values ('Academia da Equipe', 'published', 'São Paulo', 'Lapa', 'basico') returning id")
resp_eq = parceiro("Paula Responsável", f"paulaeq{sufixo}@exemplo.com", eq)
ok(fila() == "0", "a primeira pessoa da academia não gera aviso (não há quem avisar)")
equipe_eq = parceiro("Edu Equipe", f"edueq{sufixo}@exemplo.com", eq, "equipe")
novo = um(f"select html || '|' || assunto || '|' || para from public.emails_a_enviar where tipo = 'pessoa_nova'") or ""
ok(fila("tipo = 'pessoa_nova'") == "1" and f"paulaeq{sufixo}@exemplo.com" in novo and "Edu Equipe agora administra a Academia da Equipe com você" in novo
   and f"<strong>Edu Equipe</strong>, Dono(a) · edueq{sufixo}@exemplo.com, agora" in novo.split("|")[0] and "Tire o acesso dela em <strong>Acessos</strong>" in novo and "Acesso novo na academia" in novo and "/parceiros/acessos?abrir=" in novo and "Ver os acessos" in novo,
   "pessoa nova: quem já administrava recebe, com o nome, o cargo e o e-mail dela e como tirar o acesso (SQL 20261013130000) — " + novo[-120:])
sem_conf = parceiro("Sid Sem", f"sideq{sufixo}@exemplo.com", eq, "equipe", confirmado=False)
equipe_html = um(f"select html from public.emails_a_enviar where tipo = 'pessoa_nova' and para = 'edueq{sufixo}@exemplo.com'") or ""
ok(fila("tipo = 'pessoa_nova'") == "3" and fila(f"para = 'sideq{sufixo}@exemplo.com'") == "0" and "Fale com o responsável principal" in equipe_html,
   "a terceira pessoa avisa as duas de antes (a equipe com o texto dela); quem entrou não recebe sobre si")
# Quem inclui a pessoa não recebe o aviso dela.
sql("truncate public.emails_a_enviar")
sql(f"update public.academias set plano = 'premium' where id = '{eq}'; truncate public.emails_a_enviar")
outra = parceiro("Olga Outra", f"olgaeq{sufixo}@exemplo.com")
certo, saida = sql(f"select public.adicionar_pessoa('olgaeq{sufixo}@exemplo.com', 'Olga Outra', null)", papel="authenticated", user=resp_eq)
ok(certo and fila(f"tipo = 'pessoa_nova' and para = 'paulaeq{sufixo}@exemplo.com'") == "0"
   and fila(f"tipo = 'pessoa_nova' and para = 'edueq{sufixo}@exemplo.com'") == "1",
   "quem incluiu a pessoa (a responsável) não recebe; o resto da equipe sim" + ("" if certo else ": " + saida))

# O plano mudou.
sql(f"delete from public.academia_vinculos where user_id = '{outra}' and academia_id = '{eq}'; update public.academias set plano = 'basico' where id = '{eq}'; truncate public.emails_a_enviar")
sql(f"update public.academias set plano = 'premium' where id = '{eq}'")
ok(fila("tipo = 'plano'") == "2" and fila(f"tipo = 'plano' and para = 'sideq{sufixo}@exemplo.com'") == "0",
   "plano novo: todos que administram com o e-mail confirmado recebem")
plano = um(f"select assunto || '|' || html || '|' || replace(texto, E'\\n', ' ¶ ') from public.emails_a_enviar where tipo = 'plano' and para = 'paulaeq{sufixo}@exemplo.com'") or ""
ok(plano.startswith("A Academia da Equipe agora está no plano Premium|") and "Olá, Paula!" in plano and "do <strong>Básico</strong> para o <strong>Premium</strong>" in plano
   and "O selo dourado ao lado do nome" in plano and "Instagram e site" in plano and "Pessoas com acesso: até 10 (antes, até 1)" in plano
   and "Ver o plano" in plano and "/parceiros/plano?abrir=" in plano and "Não quero mais receber" in plano and "• Promoções na ficha e na busca" in plano
   and "• Entre as “Academias recomendadas” da página inicial, quanto mais completa a ficha" in plano
   and "• Primeiro entre as recomendadas, marcada como “Patrocinado”" in plano,
   "o e-mail diz o plano de antes e o novo e o que a academia passa a ter, no nosso visual — " + plano[:80])
# O admin muda de ideia antes de o e-mail sair: vai um só, do plano de antes.
sql(f"update public.academias set plano = 'completo' where id = '{eq}'")
plano = um(f"select assunto || '|' || html from public.emails_a_enviar where tipo = 'plano' and para = 'paulaeq{sufixo}@exemplo.com'") or ""
ok(fila("tipo = 'plano'") == "2" and plano.startswith("A Academia da Equipe agora está no plano Completo|") and "do <strong>Básico</strong> para o <strong>Completo</strong>" in plano
   and "selo dourado" not in plano,
   "trocou de novo antes de sair: o e-mail que esperava é trocado pelo novo, contando do plano de antes")
sql(f"update public.academias set plano = 'basico' where id = '{eq}'")
ok(fila("tipo = 'plano'") == "0", "voltou ao mesmo plano antes de sair: nenhum e-mail")
# Descendo, com mais pessoas do que o plano permite.
sql(f"update public.academias set plano = 'premium' where id = '{eq}'; update public.emails_a_enviar set enviado_em = now() where tipo = 'plano'")
sql(f"update public.academias set plano = 'basico' where id = '{eq}'")
plano = um(f"select assunto || '|' || html from public.emails_a_enviar where tipo = 'plano' and enviado_em is null and para = 'edueq{sufixo}@exemplo.com'") or ""
ok(plano.startswith("O plano da Academia da Equipe mudou para o Básico|") and "Com o Básico, a academia deixa de ter:" in plano
   and "Nada é apagado" in plano and "Hoje 3 pessoas têm acesso à academia, e o Básico permite até 1: o responsável principal tira quem passar do limite em <strong>Acessos</strong>" in plano and "Olá, Edu!" in plano,
   "descendo: o que a academia deixa de ter, que nada é apagado e quem passa do limite de pessoas — " + plano[:70])
sql(f"update public.academia_acessos set avisos_por_email = false where user_id = '{equipe_eq}'; truncate public.emails_a_enviar")
sql(f"update public.academias set plano = 'completo' where id = '{eq}'")
ok(fila("tipo = 'plano'") == "1" and fila(f"para = 'edueq{sufixo}@exemplo.com'") == "0", "quem desligou os avisos não recebe")
sql(f"update public.academia_acessos set avisos_por_email = true where user_id = '{equipe_eq}'; truncate public.emails_a_enviar")
sql(f"update public.academias set name = 'Academia da Equipe' where id = '{eq}'")
ok(fila() == "0", "mudar outra coisa da academia não manda o e-mail do plano")

# Pedido de acesso: o responsável decide, a equipe fica sabendo.
pede = parceiro("Rafa Pede", f"rafaeq{sufixo}@exemplo.com")
certo, saida = sql(f"select public.pedir_para_administrar('{eq}', true)", papel="authenticated", user=pede)
resp_html = um(f"select tipo || '|' || html from public.emails_a_enviar where para = 'paulaeq{sufixo}@exemplo.com'") or ""
eq_html = um(f"select tipo || '|' || html from public.emails_a_enviar where para = 'edueq{sufixo}@exemplo.com'") or ""
ok(certo and resp_html.startswith("pedido_responsavel|") and "aceite em <strong>Acessos</strong>" in resp_html and "/parceiros/acessos" in resp_html and "Ver o pedido" in resp_html,
   "pedido de acesso: o responsável recebe, com \"Ver o pedido\"" + ("" if certo else ": " + saida))
ok(eq_html.startswith("pedido_equipe|") and "Quem aceita ou recusa é o responsável principal (Paula Responsável)" in eq_html,
   "e a equipe também, dizendo que quem decide é o responsável — " + eq_html[:60])
ok(fila(f"para = 'sideq{sufixo}@exemplo.com'") == "0" and fila(f"para = 'rafaeq{sufixo}@exemplo.com'") == "0", "sem o e-mail confirmado não recebe; quem pediu não recebe o próprio pedido")
sql(f"delete from public.academias where id = '{eq}'; truncate public.emails_a_enviar")

# 31. Leilão das notificações por região (SQL 20261019120000) ------------------
print("\n# Leilão das notificações")
sql("truncate public.emails_a_enviar; delete from public.lances; update public.leilao_config set lance_minimo = 10, desconto_premium = 0.20, raio_km = 4")
# Três academias no mesmo bairro, cada uma com o seu responsável.
la = dono
# Desde 22/10/2026 (SQL 20261022120000), o leilão é só do Premium, sem desconto.
sql(f"update public.academias set plano = 'premium', envios_de_aviso = 100, bairro = 'Pinheiros', cidade = 'São Paulo', status = 'published', pausada = false where id = '{PINHEIROS}'")
lat, lng = um(f"select lat || ',' || lng from public.academias where id = '{PINHEIROS}'").split(",")
outras = []
for i, (nome, plano, saldo) in enumerate([("Academia Leilão B", "premium", 100), ("Academia Leilão C", "premium", 5), ("Academia Leilão D", "completo", 100)]):
    aid = um(f"insert into public.academias (name, bairro, cidade, lat, lng, status, plano, envios_de_aviso, phone) values "
             f"('{nome}', 'Pinheiros', 'São Paulo', {float(lat) + 0.002 * (i + 1)}, {lng}, 'published', '{plano}', {saldo}, '1197777000{i}') returning id")
    resp = parceiro(f"Resp {i}", f"resp{i}{sufixo}@exemplo.com", aid)
    outras.append((aid, resp))
(b_id, b_resp), (c_id, c_resp), (d_id, d_resp) = outras
meu = json.loads(um(f"select public.meu_leilao('{PINHEIROS}')::text", papel="authenticated", user=la) or "{}")
ok(meu.get("regiao") == "sao-paulo/pinheiros" and meu.get("regiao_nome") == "Pinheiros, São Paulo" and meu.get("lance_minimo") == 10 and meu.get("creditos") == 100 and len(meu.get("envios", [])) == 2,
   "meu_leilao: a região é o bairro, com o lance mínimo, os créditos e os dois envios da semana — " + str({k: meu.get(k) for k in ("regiao", "lance_minimo", "creditos")}))
ok(um(f"select public.meu_leilao('{PINHEIROS}')::text", papel="authenticated", user=carla) in (None, "", "null"), "outra conta não vê o leilão da academia")
lance = lambda user, aid, valor, msg="Para quem nunca fez aula aqui, de segunda a sexta até as 17h.": sql(
    f"select public.dar_lance('{aid}', 'Primeira aula grátis', '{msg}', {valor})::text", papel="authenticated", user=user)
certo, saida = lance(d_resp, d_id, 20)
ok(not certo and "plano Premium" in saida, "o Completo não entra no leilão: só o Premium")
sql(f"update public.academias set plano = 'basico' where id = '{d_id}'")
certo, saida = lance(d_resp, d_id, 20)
ok(not certo and "plano Premium" in saida, "nem o Básico")
certo, saida = lance(la, PINHEIROS, 5)
ok(not certo and "lance mínimo é de R$ 10" in saida, "lance abaixo do mínimo é recusado")
certo, saida = lance(c_resp, c_id, 20)
ok(not certo and "tem R$ 5 de créditos" in saida, "lance maior que os créditos é recusado (pré-pago)")
certo, saida = lance(la, PINHEIROS, 30, "Curta.")
ok(not certo and "10 a 300" in saida, "mensagem curta é recusada")
certo, saida = lance(la, PINHEIROS, 30)
ok(certo and json.loads(saida.splitlines()[-1]).get("valor") == 30, "Premium dá o lance de R$ 30")
certo, saida = lance(la, PINHEIROS, 25)
ok(certo and um(f"select count(*) || '|' || max(valor) from public.lances where academia_id = '{PINHEIROS}'") == "1|25", "um lance por semana: dar outro muda o mesmo")
lance(b_resp, b_id, 20, "Curta mas ok.")
sql(f"update public.academias set envios_de_aviso = 20 where id = '{c_id}'")
lance(c_resp, c_id, 12)
# Quem recebe: pediu promoções e favoritou uma academia do bairro, salvou uma busca nele ou buscou perto.
fav = jogador("Fê Favoritou", f"fe{sufixo}@exemplo.com", promocoes="true", guardados=f"jsonb_build_object('favoritas', jsonb_build_array('{c_id}'))")
perto = jogador("Pê Perto", f"pe{sufixo}@exemplo.com", promocoes="true", guardados=f"jsonb_build_object('ultima_busca', jsonb_build_object('lat', {float(lat) + 0.01}, 'lng', {lng}))")
longe = jogador("Lu Longe", f"lu{sufixo}@exemplo.com", promocoes="true", guardados=f"jsonb_build_object('ultima_busca', jsonb_build_object('lat', {float(lat) + 0.5}, 'lng', {lng}))")
salvou = jogador("Sá Salvou", f"sa{sufixo}@exemplo.com", promocoes="true")
sql(f"insert into public.buscas_salvas (user_id, termo, bairro, cidade, link) values ('{salvou}', 'pinheiros', 'Pinheiros', 'São Paulo', '/quadras/sao-paulo/pinheiros')")
nao = jogador("Nô Não Quer", f"no{sufixo}@exemplo.com", guardados=f"jsonb_build_object('favoritas', jsonb_build_array('{c_id}'))")
dest = um(f"select string_agg(split_part(email, '@', 1), ',' order by email) from public.destinatarios_da_regiao('sao-paulo/pinheiros', '{PINHEIROS}')") or ""
ok(dest == ",".join(sorted([f"fe{sufixo}", f"pe{sufixo}", f"sa{sufixo}"])), "recebe quem favoritou uma academia do bairro, buscou perto ou salvou a busca do bairro; não quem está longe nem quem não pediu — " + dest)
ok(json.loads(um(f"select public.meu_leilao('{PINHEIROS}')::text", papel="authenticated", user=la)).get("alcance") == 3, "a academia vê o alcance (quantos jogadores), sem saber quem")
# Antes da hora, não fecha.
ok(um("select public.fechar_leiloes()") == "0" and um("select count(*) from public.lances where situacao = 'aberto'") == "3", "antes do domingo 20h, o leilão continua aberto")
fecha = um("select public.proximo_fechamento()::text")
ok(um(f"select public.fechar_leiloes('{fecha}'::timestamptz + interval '1 minute')") == "1", "no domingo 20h, o leilão do bairro fecha")
res = {r.split("|")[0]: r.split("|")[1:] for r in (um("select string_agg(academia_id || '|' || situacao || '|' || coalesce(posicao::text, '') || '|' || coalesce(preco::text, '') || '|' || qualidade::text, ';') from public.lances") or "").split(";")}
# Notas: A 25 × 0,95 = 23,75 (fotos? sem) …  o que importa: a ordem e o preço.
q = {k: float(v[3]) for k, v in res.items()}
ok(res[PINHEIROS][0] == "ganhou" and res[PINHEIROS][1] == "1" and res[b_id][0] == "ganhou" and res[b_id][1] == "2" and res[c_id][0] == "perdeu",
   "as duas maiores notas (lance × qualidade) ganham; a terceira perde — " + str({k[-4:]: v[:2] for k, v in res.items()}))
preco_a = int(res[PINHEIROS][2]); preco_b = int(res[b_id][2])
import math
esperado_a = min(25, max(10, math.ceil(20 * q[b_id] / q[PINHEIROS]) + 1))
esperado_b = min(20, max(10, math.ceil(12 * q[c_id] / q[b_id]) + 1))
ok(preco_a == esperado_a and preco_b == esperado_b, f"cada um paga o necessário para passar o seguinte + R$ 1, no máximo o lance, sem desconto (só o Premium entra) — A {preco_a} (esperado {esperado_a}), B {preco_b} (esperado {esperado_b})")
ok(um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == str(100 - preco_a) and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{c_id}'") == "20",
   "quem ganhou paga dos créditos; quem perdeu não paga")
envio1, envio2 = um(f"select (envio_em at time zone 'America/Sao_Paulo')::text from public.lances where academia_id = '{PINHEIROS}'"), um(f"select (envio_em at time zone 'America/Sao_Paulo')::text from public.lances where academia_id = '{b_id}'")
ok(envio1.endswith("10:00:00") and envio2.endswith("10:00:00") and um(f"select extract(dow from '{envio1}'::timestamp)::int || ',' || extract(dow from '{envio2}'::timestamp)::int") == "2,5",
   "o 1º sai na terça às 10h e o 2º na sexta às 10h — " + envio1 + " / " + envio2)
ok(um(f"select public.enviar_notificacoes_do_leilao('{envio1}'::timestamp at time zone 'America/Sao_Paulo' - interval '1 hour')") == "0", "antes da hora, não manda")
ok(um(f"select public.enviar_notificacoes_do_leilao('{envio1}'::timestamp at time zone 'America/Sao_Paulo' + interval '1 minute')") == "1", "na terça às 10h, manda a do 1º lugar")
html = um(f"select assunto || '|' || html from public.emails_a_enviar where tipo = 'notificacao_do_leilao' and para = 'fe{sufixo}@exemplo.com'") or ""
ok(html.startswith("Promoção em Pinheiros: Primeira aula grátis|") and "Novidade em Pinheiros" in html and "Patrocinado · Academia Exemplo Pinheiros" in html and "Promoção patrocinada" in html and "aviso=promocoes" in html and "utm_source=Email-leilao" in html,
   "o e-mail do GuiaTennis: assunto com o bairro, \"Patrocinado\" com o nome da academia e o link para parar — " + html[:70])
ok(fila("tipo = 'notificacao_do_leilao'") == "3" and um(f"select avisados || '|' || situacao from public.lances where academia_id = '{PINHEIROS}'") == "3|enviado", "vai para os 3 do bairro e fica marcada como enviada")
ok(um(f"select public.enviar_notificacoes_do_leilao('{envio1}'::timestamp at time zone 'America/Sao_Paulo' + interval '2 hours')") == "0", "não manda duas vezes")
# Ninguém para receber: devolve o que pagou.
# (a dona da Pinheiros também favoritou e pede promoções: para a B, ela recebe; aqui, desliga também)
sql(f"update public.jogadores set promocoes = false where user_id in ('{fav}', '{perto}', '{salvou}', '{dono}')")
antes_b = int(um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{b_id}'"))
um(f"select public.enviar_notificacoes_do_leilao('{envio2}'::timestamp at time zone 'America/Sao_Paulo' + interval '1 minute')")
ok(um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{b_id}'") == str(antes_b + preco_b) and um(f"select avisados || '|' || preco from public.lances where academia_id = '{b_id}'") == "0|0",
   "se ninguém recebe, o valor volta para os créditos — " + str((antes_b, preco_b, um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{b_id}'"), um(f"select avisados || '|' || preco || '|' || situacao from public.lances where academia_id = '{b_id}'"))))
# Admin: vê os lances, cancela um envio marcado (devolve) e muda o lance mínimo.
certo, _ = sql("select public.leiloes_do_admin()", papel="authenticated", user=carla)
ok(not certo, "só o admin vê os leilões")
adm = json.loads(um("select public.leiloes_do_admin()::text", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN) or "{}")
ok(len(adm.get("lances", [])) == 3 and adm.get("config", {}).get("lance_minimo") == 10 and all("academia" in x and "qualidade" in x for x in adm["lances"]), "o admin vê os lances com a academia e a qualidade")
sql("delete from public.lances")
sql(f"update public.jogadores set promocoes = true where user_id in ('{fav}', '{perto}', '{salvou}')")
lance(la, PINHEIROS, 20)
um(f"select public.fechar_leiloes('{fecha}'::timestamptz + interval '1 minute')")
lid = um(f"select id from public.lances where academia_id = '{PINHEIROS}'")
saldo_antes = int(um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'"))
ok(um(f"select situacao || '|' || preco from public.lances where id = '{lid}'") == "ganhou|10", "sozinho no bairro, ganha pelo lance mínimo")
ok(um(f"select public.cancelar_envio_do_lance('{lid}')::text", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN) == "true"
   and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == str(saldo_antes + 10) and um(f"select situacao from public.lances where id = '{lid}'") == "cancelado",
   "\"Não enviar\" do admin cancela e devolve os créditos")
ok(um("select public.mudar_lance_minimo(15)", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN) == "15" and not sql("select public.mudar_lance_minimo(5)", papel="authenticated", user=la)[0],
   "só o admin muda o lance mínimo")
sql("update public.leilao_config set lance_minimo = 10; delete from public.lances")
ok(um(f"select public.cancelar_lance('{PINHEIROS}')::text", papel="authenticated", user=la) == "false", "cancelar sem lance aberto não faz nada")
lance(la, PINHEIROS, 20)
ok(um(f"select public.cancelar_lance('{PINHEIROS}')::text", papel="authenticated", user=la) == "true" and um(f"select count(*) from public.lances where situacao = 'aberto'") == "0", "a academia cancela o próprio lance antes de fechar")
lance(la, PINHEIROS, 20)
saldo_antes = um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'")
sql(f"update public.academias set plano = 'completo' where id = '{PINHEIROS}'")
um(f"select public.fechar_leiloes('{fecha}'::timestamptz + interval '1 minute')")
ok(um(f"select situacao from public.lances where academia_id = '{PINHEIROS}'") == "cancelado" and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == saldo_antes,
   "quem sai do Premium antes de fechar sai do leilão, sem pagar")
sql(f"delete from public.lances; delete from public.academias where id in ('{b_id}', '{c_id}', '{d_id}'); truncate public.emails_a_enviar")

# 32. Plano e créditos pelo site (SQL 20261019130000) ------------------------------
print("\n# Plano e créditos pelo site")
sql("truncate public.emails_a_enviar; delete from public.compras_de_creditos")
plano_antes = um(f"select coalesce(plano, 'basico') from public.academias where id = '{PINHEIROS}'")
sql(f"update public.academias set plano = 'completo', envios_de_aviso = 0 where id = '{PINHEIROS}'")
eva = parceiro("Eva Equipe", f"evaeq{sufixo}@exemplo.com", PINHEIROS, papel="equipe")  # o Básico só deixa 1 pessoa
certo, saida = sql(f"select public.escolher_plano('{PINHEIROS}', 'premium')", papel="authenticated", user=eva)
ok(not certo and "Só o responsável principal" in saida, "só o responsável principal muda o plano")
certo, saida = sql(f"select public.escolher_plano('{PINHEIROS}', 'ouro')", papel="authenticated", user=dono)
ok(not certo and "Plano inválido" in saida, "plano que não existe é recusado")
sql(f"insert into public.pedidos_de_plano (academia_id, plano, user_id, onde) values ('{PINHEIROS}', 'completo', '{dono}', 'painel') on conflict (academia_id) do nothing")
sql(f"set local session_replication_role = replica; update public.academias set plano = 'basico' where id = '{PINHEIROS}'")
datas = um(f"select dados_atualizados_em::text from public.academias where id = '{PINHEIROS}'")
ok(um(f"select public.escolher_plano('{PINHEIROS}', 'completo')", papel="authenticated", user=dono) == "completo"
   and um(f"select plano from public.academias where id = '{PINHEIROS}'") == "completo"
   and um(f"select count(*) from public.pedidos_de_plano where academia_id = '{PINHEIROS}'") == "0",
   "o responsável escolhe o Completo: muda na hora e o pedido para o admin some (o Premium, desde a regra 310, é pelo mês grátis ou pelo pagamento)")
ok(um(f"select dados_atualizados_em::text from public.academias where id = '{PINHEIROS}'") == datas, "mudar o plano não mexe na data \"atualizada há…\"")
ok(fila("tipo = 'plano'") != "0", "quem administra recebe o e-mail do plano novo")
# A academia não muda o plano nem os créditos por fora da função.
sql(f"update public.academias set plano = 'basico', envios_de_aviso = 999 where id = '{PINHEIROS}'", papel="authenticated", user=dono)
ok(um(f"select plano || '|' || trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "completo|0", "por fora da função, o plano e os créditos não mudam")
# Compra de créditos. Desde a regra 231 (SQL 20261110120000), a compra pede os dados para a nota.
sql(f"insert into public.dados_para_nota (academia_id, documento, nome, email) values ('{PINHEIROS}', '11222333000181', 'Pinheiros Tênis Ltda', 'nota@exemplo.com') on conflict (academia_id) do nothing")
certo, saida = sql(f"select public.criar_compra_de_creditos('{PINHEIROS}', 10, 'pix')", papel="authenticated", user=dono)
ok(not certo and "R$ 20 a R$ 5.000" in saida, "valor abaixo de R$ 20 é recusado")
certo, saida = sql(f"select public.criar_compra_de_creditos('{PINHEIROS}', 100, 'boleto')", papel="authenticated", user=dono)
ok(not certo and "Pix ou cartão" in saida, "só Pix ou cartão")
certo, saida = sql(f"select public.criar_compra_de_creditos('{PINHEIROS}', 100, 'pix')", papel="authenticated", user=carla)
ok(not certo and "não administra" in saida, "quem não administra a academia não compra")
# Desde a regra 180 (SQL 20261029190000), a equipe só compra com a função Pagamentos.
certo, saida = sql(f"select public.criar_compra_de_creditos('{PINHEIROS}', 100, 'pix')", papel="authenticated", user=eva)
ok(not certo and '"Pagamentos" não está liberado' in saida, "a equipe sem a função Pagamentos não compra")
sql(f"update public.academia_vinculos set funcoes = array['ficha', 'avaliacoes', 'promocoes', 'pagamentos'] where user_id = '{eva}' and academia_id = '{PINHEIROS}'")
compra = um(f"select public.criar_compra_de_creditos('{PINHEIROS}', 100, 'pix')", papel="authenticated", user=eva)
ok(bool(compra) and um(f"select situacao || '|' || valor from public.compras_de_creditos where id = '{compra}'") == "aberta|100", "a equipe com Pagamentos também compra créditos: a compra fica aberta")
certo, _ = sql(f"select public.compra_para_cobrar('{compra}')", papel="authenticated", user=dono)
ok(not certo, "o site não lê a compra para cobrar (só a função do Netlify)")
certo, _ = sql(f"select public.confirmar_compra('{compra}', 'mp1', 100, 'approved')", papel="authenticated", user=dono)
ok(not certo, "o site não confirma o pagamento")
cob = json.loads(um(f"select public.compra_para_cobrar('{compra}')::text", papel="service_role") or "{}")
ok(cob.get("valor") == 100 and cob.get("forma") == "pix" and cob.get("email") == f"evaeq{sufixo}@exemplo.com" and cob.get("academia") == "Academia Exemplo Pinheiros",
   "a função lê o valor do banco e o e-mail de quem comprou — " + str(cob))
ok(um(f"select public.registrar_cobranca('{compra}', 'mp1')::text", papel="service_role") == "true", "anota a cobrança do Mercado Pago")
ok(um(f"select public.confirmar_compra('{compra}', 'mp1', 100, 'pending')", papel="service_role") == "aberta" and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "0", "pendente: ainda não entra crédito")
ok(um(f"select public.confirmar_compra('{compra}', 'mp1', 50, 'approved')", papel="service_role") == "aberta" and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "0", "pagou menos que a compra: não entra crédito")
ok(um(f"select public.confirmar_compra('{compra}', 'mp1', 100, 'approved')", papel="service_role") == "paga" and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "105", "pago no Pix: os R$ 100 entram nos créditos, com os 5% (R$ 105, regra 304)")
ok(um(f"select public.confirmar_compra('{compra}', 'mp1', 100, 'approved')", papel="service_role") == "paga" and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "105", "o mesmo aviso de novo não soma duas vezes")
outra = um(f"select public.criar_compra_de_creditos('{PINHEIROS}', 50, 'cartao')", papel="authenticated", user=dono)
ok(um(f"select public.confirmar_compra('{outra}', 'mp2', 50, 'rejected')", papel="service_role") == "recusada" and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "105", "cartão recusado: a compra fica recusada, sem crédito")
lista = json.loads(um(f"select public.minhas_compras('{PINHEIROS}')::text", papel="authenticated", user=dono) or "[]")
ok([x["situacao"] for x in lista] == ["recusada", "paga"], "a academia vê as últimas compras")
ok(um(f"select public.minhas_compras('{PINHEIROS}')::text", papel="authenticated", user=carla) in (None, "", "null"), "outra conta não vê as compras")
ok(len(json.loads(um("select public.compras_do_admin()::text", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN) or "[]")) == 2, "o admin vê as compras dos últimos 30 dias")
sql(f"update public.academias set plano = 'basico' where id = '{PINHEIROS}'")
certo, saida = sql(f"select public.criar_compra_de_creditos('{PINHEIROS}', 100, 'pix')", papel="authenticated", user=dono)
ok(not certo and "Completo e do Premium" in saida, "no Básico não compra créditos (o leilão é do Completo e do Premium)")
sql(f"delete from public.compras_de_creditos; delete from public.academia_vinculos where user_id = '{eva}';"
    f"update public.academias set envios_de_aviso = 0, plano = '{plano_antes}' where id = '{PINHEIROS}'; truncate public.emails_a_enviar")

# 33. Pagamento de teste (SQL 20261020120000, regra 118) -----------------------------
print("\n# Pagamento de teste")
sql("truncate public.emails_a_enviar; delete from public.compras_de_creditos")
plano_antes = um(f"select coalesce(plano, 'basico') from public.academias where id = '{PINHEIROS}'")
sql(f"update public.academias set plano = 'basico', envios_de_aviso = 0 where id = '{PINHEIROS}'")
eva = parceiro("Eva Teste", f"evateste{sufixo}@exemplo.com", PINHEIROS, papel="equipe")
# A função Pagamentos (regra 180): sem ela, a equipe não compra.
sql(f"update public.academia_vinculos set funcoes = array['ficha', 'avaliacoes', 'promocoes', 'pagamentos'] where user_id = '{eva}' and academia_id = '{PINHEIROS}'")
ok(um("select ligado::text from public.pagamento_de_teste") == "true", "o aplicar.sh teste liga o pagamento de teste")
t = json.loads(um("select public.pagamento_de_teste()::text", papel="anon") or "{}")
ok(t.get("ligado") is True and t.get("precos", {}).get("completo_mensal") == 49 and t.get("precos", {}).get("premium_anual") == 490 and t.get("normais", {}).get("premium_mensal") == 89, "o site lê o interruptor e os preços de teste — " + str(t))
certo, saida = sql(f"select public.criar_compra_de_plano('{PINHEIROS}', 'completo', 'mensal', 'pix')", papel="authenticated", user=eva)
ok(not certo and "Só o responsável principal" in saida, "só o responsável principal compra o plano")
certo, saida = sql(f"select public.criar_compra_de_plano('{PINHEIROS}', 'basico', 'mensal', 'pix')", papel="authenticated", user=dono)
ok(not certo and "Plano inválido" in saida, "o Básico não se compra")
plano = um(f"select public.criar_compra_de_plano('{PINHEIROS}', 'completo', 'anual', 'pix')", papel="authenticated", user=dono)
ok(um(f"select tipo || '|' || plano || '|' || periodo || '|' || valor || '|' || situacao from public.compras_de_creditos where id = '{plano}'") == "plano|completo|anual|465|aberta", "a compra do plano sai com o preço do banco (R$ 490 no anual, R$ 465 no Pix, regra 304)")
cob = json.loads(um(f"select public.compra_para_cobrar('{plano}')::text", papel="service_role") or "{}")
ok(cob.get("tipo") == "plano" and cob.get("plano") == "completo" and cob.get("periodo") == "anual", "a função do Netlify sabe que é plano")
certo, saida = sql(f"select public.simular_pagamento('{plano}', 'aprovado')", papel="authenticated", user=carla)
ok(not certo and "não administra" in saida, "outra conta não simula o pagamento")
certo, saida = sql(f"select public.simular_pagamento('{plano}', 'aprovado')", papel="authenticated", user=eva)
ok(not certo and "não administra" in saida, "a equipe não simula o pagamento do plano")
ok(um(f"select public.simular_pagamento('{plano}', 'aprovado')", papel="authenticated", user=dono) == "paga"
   and um(f"select plano from public.academias where id = '{PINHEIROS}'") == "completo"
   and um(f"select de_teste::text || '|' || gateway from public.compras_de_creditos where id = '{plano}'") == "true|teste",
   "aprovado: o plano vira Completo e a compra fica marcada como de teste")
ok(fila("tipo = 'plano'") != "0", "quem administra recebe o e-mail do plano novo")
ok(um(f"select public.simular_pagamento('{plano}', 'aprovado')", papel="authenticated", user=dono) == "paga", "simular de novo não muda nada")
certo, saida = sql(f"select public.criar_compra_de_plano('{PINHEIROS}', 'completo', 'mensal', 'pix')", papel="authenticated", user=dono)
ok(certo, "com a assinatura do Completo ativa, comprar o Completo de novo é pagar o próximo período (regra 310)")
sql(f"update public.assinaturas set encerrada_em = now() where academia_id = '{PINHEIROS}'")
certo, saida = sql(f"select public.criar_compra_de_plano('{PINHEIROS}', 'completo', 'mensal', 'pix')", papel="authenticated", user=dono)
ok(not certo and "já está nesse plano" in saida, "sem assinatura, não compra o plano que já tem")
cred = um(f"select public.criar_compra_de_creditos('{PINHEIROS}', 200, 'cartao')", papel="authenticated", user=eva)
ok(um(f"select public.simular_pagamento('{cred}', 'recusado')", papel="authenticated", user=eva) == "recusada"
   and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "0", "créditos recusados: nada entra")
cred = um(f"select public.criar_compra_de_creditos('{PINHEIROS}', 200, 'cartao')", papel="authenticated", user=eva)
ok(um(f"select public.simular_pagamento('{cred}', 'aprovado')", papel="authenticated", user=eva) == "paga"
   and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "200", "créditos aprovados (a equipe também): os R$ 200 entram")
lista = json.loads(um(f"select public.minhas_compras('{PINHEIROS}')::text", papel="authenticated", user=dono) or "[]")
ok(any(x.get("tipo") == "plano" and x.get("de_teste") for x in lista), "a academia vê a compra do plano, marcada como de teste")
adm = json.loads(um("select public.compras_do_admin()::text", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN) or "[]")
ok(sum(1 for x in adm if x.get("de_teste")) == 3, "o admin vê as compras de teste marcadas")
# Interruptor desligado (o banco de verdade): o gateway fingido recusa.
sql("update public.pagamento_de_teste set ligado = false")
outra = um(f"select public.criar_compra_de_creditos('{PINHEIROS}', 50, 'pix')", papel="authenticated", user=dono)
certo, saida = sql(f"select public.simular_pagamento('{outra}', 'aprovado')", papel="authenticated", user=dono)
ok(not certo and "só funciona no banco de teste" in saida and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "200", "desligado: o pagamento de teste recusa e nada entra")
certo, _ = sql("update public.pagamento_de_teste set ligado = true", papel="authenticated", user=dono)
ok(um("select ligado::text from public.pagamento_de_teste") == "false", "a academia não liga o interruptor")
sql("update public.pagamento_de_teste set ligado = true")
sql(f"delete from public.compras_de_creditos; delete from public.academia_vinculos where user_id = '{eva}';"
    f"update public.academias set envios_de_aviso = 0, plano = '{plano_antes}' where id = '{PINHEIROS}'; truncate public.emails_a_enviar")

# 34. Academia nova direto no ar só pelo Parceiros (SQL 20261020150000) ----------
print("\n# Academia nova: só o Parceiros publica na hora")
nome_j = f"Arena do Jogador {sufixo}"
jog_ok = jogador("Gil Jogador", f"gil{sufixo}@exemplo.com")
sql(f"insert into public.academias (name, cidade, bairro, status) values ('{nome_j}', 'São Paulo', 'Lapa', 'pending')", papel="authenticated", user=jog_ok)
ok(um(f"select status from public.academias where name = '{nome_j}'") == "pending", "conta de jogador, mesmo com o e-mail confirmado, não publica academia na hora")
sql(f"delete from public.academias where name = '{nome_j}'")

# 35. A ficha só sai do Guia quando a academia fecha as portas (SQL 20261020170000)
print("\n# Academia que fechou")
sql("truncate public.emails_a_enviar; delete from public.pedidos_para_sair")
fechou = um("insert into public.academias (name, status, cidade, bairro) values ('Academia Que Fechou', 'published', 'São Paulo', 'Lapa') returning id")
resp_f = parceiro("Rita Fecha", f"rita{sufixo}@exemplo.com", fechou)
eq_f = parceiro("Saulo Equipe", f"saulo{sufixo}@exemplo.com", fechou, "equipe")
certo, saida = sql(f"select public.pedir_para_sair_do_guia('{fechou}', 'fechou')", papel="authenticated", user=eq_f)
ok(not certo and "responsável principal" in saida, "quem avisa que a academia fechou é o responsável principal")
certo, saida = sql(f"select public.pedir_para_sair_do_guia('{fechou}', 'nao_quer')", papel="authenticated", user=resp_f)
ok(not certo and "Só a academia que fechou as portas sai do Guia" in saida, "academia aberta não sai do Guia (outro motivo é recusado)")
certo, saida = sql(f"select public.pedir_para_sair_do_guia('{fechou}', 'fechou', 'Fechamos em setembro.')", papel="authenticated", user=resp_f)
ok(certo and um("select assunto from public.emails_a_enviar where tipo = 'pedido_para_sair'") == "A academia fechou: Academia Que Fechou",
   "o responsável avisa que fechou e o admin recebe o e-mail" + ("" if certo else ": " + saida))
pid = um("select id from public.pedidos_para_sair_admin()", **admin_jwt)
certo, saida = sql(f"select public.resolver_pedido_para_sair('{pid}', false, 'Ainda aparece aberta no Google.')", **admin_jwt)
ok(certo and um(f"select status from public.academias where id = '{fechou}'") == "published"
   and um(f"select replace(texto, E'\\n', ' ') from public.emails_a_enviar where tipo = 'pedido_para_sair_resposta' and para = 'rita{sufixo}@exemplo.com'").startswith("A Academia Que Fechou continua no GuiaTennis"),
   "\"Continua aberta\": a ficha fica e quem avisou recebe a resposta" + ("" if certo else ": " + saida))
certo, saida = sql(f"select public.tirar_academia_que_fechou('{fechou}')", papel="authenticated", user=resp_f)
ok(not certo and "Só o GuiaTennis" in saida, "só o admin tira direto a academia que fechou")
sql("truncate public.emails_a_enviar")
certo, saida = sql(f"select public.tirar_academia_que_fechou('{fechou}', 'Google: fechado permanentemente')", **admin_jwt)
# Regra 158: a ficha sai do site, mas o cadastro fica guardado como fechado.
ok(certo and um(f"select status from public.academias where id = '{fechou}'") == "fechada"
   and um(f"select count(*) from public.academias where id = '{fechou}'", papel="anon") == "0"
   and um("select resolucao || '|' || motivo from public.pedidos_para_sair where academia_nome = 'Academia Que Fechou' order by pedido_em desc limit 1") == "removida|fechou",
   "o admin tira a academia que fechou: a ficha sai do site, o cadastro fica guardado e fica registrado" + ("" if certo else ": " + saida))
aviso_eq = um(f"select replace(texto, E'\\n', ' ') from public.emails_a_enviar where tipo = 'pedido_para_sair_resposta' and para = 'saulo{sufixo}@exemplo.com'") or ""
ok(aviso_eq.startswith("O GuiaTennis confirmou que a Academia Que Fechou fechou as portas"), "quem administrava recebe o e-mail de que ela saiu — " + aviso_eq[:80])
sql("truncate public.emails_a_enviar; delete from public.pedidos_para_sair")

# 36. Veracidade como os grandes (SQL 20261026120000) -------------------------------
print("\n# WhatsApp da ficha confirmado por código")
sql("truncate public.emails_a_enviar; delete from public.whatsapp_a_enviar; delete from vault.secrets where name = 'whatsapp_token';"
    "update public.whatsapp_configuracao set numero_id = null, real = false, numero_de_teste = null;")
vera = parceiro("Vera Verdade", f"verdade{sufixo}@exemplo.com")
sql(f"update public.academia_acessos set dados_completos_em = now() where user_id = '{vera}'")
nome_v = f"Arena Verdade {sufixo}"
# O site manda sem pedir a linha de volta (em análise, ela ainda não é da conta).
sql(f"insert into public.academias (name, cidade, bairro, phone, status) values ('{nome_v}', 'São Paulo', 'Lapa', '(11) 97777-1111', 'pending')",
    papel="authenticated", user=vera, email=f"verdade{sufixo}@exemplo.com")
av = um(f"select id from public.academias where name = '{nome_v}'")
ok(bool(av) and um(f"select status || '|' || coalesce(phone, '-') || '|' || whatsapp_a_confirmar from public.academias where id = '{av}'")
   == "published|-|(11) 97777-1111",
   "academia nova vai ao ar, mas o WhatsApp espera o código (fora da ficha)")
# Regra 157: nada de "em confirmação" para o visitante (a coluna saiu).
ok(um("select count(*) from information_schema.columns where table_schema = 'public' and table_name = 'academias' and column_name = 'whatsapp_situacao'") == "0",
   "o visitante não sabe que há um número esperando")
certo, _ = sql(f"select whatsapp_a_confirmar from public.academias where id = '{av}'", papel="anon")
ok(not certo, "o visitante não lê o número que espera o código")
ok(um("select assunto from public.emails_a_enviar where tipo = 'whatsapp_para_confirmar'") == f"WhatsApp para confirmar: {nome_v}",
   "sem o WhatsApp da Meta, o admin recebe o aviso para mandar o código")
ok(um(f"select numero || '|' || troca from public.whatsapp_das_minhas_academias()", papel="authenticated", user=vera) == "(11) 97777-1111|false",
   "o Parceiros vê o número que espera o código")
ok(um("select count(*) from public.whatsapp_das_minhas_academias()", papel="authenticated", user=carla) == "0", "outra conta não vê")
ok(um(f"select public.confirmar_whatsapp_da_ficha('{av}', '123456')", papel="authenticated", user=vera) == "sem_codigo", "sem código gerado: 'sem_codigo'")
certo, saida = sql(f"select public.confirmar_whatsapp_da_ficha('{av}', '123456')", papel="authenticated", user=carla)
ok(not certo and "Só quem administra" in saida, "só quem administra confirma")
certo, _ = sql(f"select public.gerar_codigo_do_whatsapp_admin('{av}')", papel="authenticated", user=vera)
ok(not certo, "só o admin gera o código")
cod = um(f"select public.gerar_codigo_do_whatsapp_admin('{av}')", **admin_jwt)
ok(cod is not None and len(cod) == 6 and um(f"select codigo_em is not null from public.whatsapps_para_confirmar_admin() where academia_id = '{av}'", **admin_jwt) == "t",
   "o admin gera o código de 6 números e vê que foi gerado")
errado = "000000" if cod != "000000" else "111111"
ok(um(f"select public.confirmar_whatsapp_da_ficha('{av}', '{errado}')", papel="authenticated", user=vera) == "errado", "código errado conta a tentativa")
sql(f"set local session_replication_role = replica; update public.academias set dados_atualizados_em = now() - interval '10 days' where id = '{av}'")
# Regra 157: o primeiro número também espera o GuiaTennis (o código prova que
# a pessoa tem o número, não que ele é da academia).
ok(um(f"select public.confirmar_whatsapp_da_ficha('{av}', '{cod}')", papel="authenticated", user=vera) == "publicado", "regra 222: código certo, o número entra na ficha ('publicado')")
ok(um(f"select coalesce(phone, '-') || '|' || (whatsapp_codigo_ok_em is not null) from public.academias where id = '{av}'") == "(11) 97777-1111|true",
   "a ficha já mostra o WhatsApp, esperando a conferência do GuiaTennis")
ok(um(f"select whatsapp_em_confirmacao from public.academias where id = '{av}'", papel="anon") == "t", "o visitante lê que o WhatsApp está em confirmação")
ok(um("select assunto from public.emails_a_enviar where tipo = 'whatsapp_para_aprovar'") == f"WhatsApp em confirmação: {nome_v}",
   "o admin recebe o número para confirmar")
ok(um("select position('já está na ficha' in texto) > 0 from public.emails_a_enviar where tipo = 'whatsapp_para_aprovar'") == "t",
   "o e-mail diz que o número já está na ficha")
certo, saida = sql(f"select public.aprovar_whatsapp_admin('{av}')", **admin_jwt)
ok(certo and um(f"select phone || '|' || coalesce(whatsapp_a_confirmar, '-') || '|' || (whatsapp_confirmado_em is not null) || '|' || (dados_atualizados_em > now() - interval '1 minute') from public.academias where id = '{av}'")
   == "(11) 97777-1111|-|true|true", "o admin confirma: o número fica, confirmado, e a ficha fica atualizada hoje" + ("" if certo else ": " + saida))
ok(um(f"select whatsapp_em_confirmacao from public.academias where id = '{av}'", papel="anon") == "f", "confirmado, o aviso sai")

print("\n# Troca do WhatsApp")
sql("truncate public.emails_a_enviar")
sql(f"update public.academias set phone = '(11) 96666-2222', name = '{nome_v}' where id = '{av}'", papel="authenticated", user=vera)
ok(um(f"select phone || '|' || whatsapp_a_confirmar || '|' || whatsapp_antes from public.academias where id = '{av}'")
   == "(11) 97777-1111|(11) 96666-2222|(11) 97777-1111", "trocar o número: a ficha continua com o de antes até confirmar")
ok(fila("tipo = 'whatsapp_para_confirmar'") == "1", "o admin fica sabendo da troca")
sql(f"update public.academias set phone = '11966662222', price_aula = '100' where id = '{av}'", papel="authenticated", user=vera)
cod1 = um(f"select public.gerar_codigo_do_whatsapp_admin('{av}')", **admin_jwt)
sql(f"update public.academias set phone = '(11) 96666-2222', price_aula = '120' where id = '{av}'", papel="authenticated", user=vera)
ok(um(f"select codigo_em is not null from public.whatsapp_das_minhas_academias() where academia_id = '{av}'", papel="authenticated", user=vera) == "t",
   "salvar a ficha de novo com o mesmo número (escrito de outro jeito) não perde o código")
certo, _ = sql(f"update public.academias set whatsapp_a_confirmar = null, whatsapp_confirmado_em = null, whatsapp_em_revisao_desde = now() where id = '{av}'",
               papel="authenticated", user=vera)
ok(um(f"select whatsapp_a_confirmar || '|' || (whatsapp_confirmado_em is not null) || '|' || (whatsapp_em_revisao_desde is null) from public.academias where id = '{av}'")
   == "(11) 96666-2222|true|true", "a academia não mexe nas colunas do WhatsApp por fora das funções")
ok(um(f"select public.confirmar_whatsapp_da_ficha('{av}', '{cod1}')", papel="authenticated", user=vera) == "publicado", "na troca, o código certo devolve 'publicado'")
ok(um(f"select phone || '|' || (whatsapp_codigo_ok_em is not null) || '|' || whatsapp_antes || '|' || whatsapp_em_confirmacao from public.academias where id = '{av}'") == "(11) 96666-2222|true|(11) 97777-1111|true",
   "o número novo já está na ficha, em confirmação, e o de antes fica guardado")
ok(um("select assunto from public.emails_a_enviar where tipo = 'whatsapp_para_aprovar'") == f"WhatsApp em confirmação: {nome_v}", "o admin recebe a troca para confirmar")
certo, _ = sql(f"select public.aprovar_whatsapp_admin('{av}')", papel="authenticated", user=vera)
ok(not certo, "só o admin aprova a troca")
certo, saida = sql(f"select public.aprovar_whatsapp_admin('{av}')", **admin_jwt)
ok(certo and um(f"select phone || '|' || coalesce(whatsapp_a_confirmar, '-') from public.academias where id = '{av}'") == "(11) 96666-2222|-",
   "o admin aprova: o número novo entra" + ("" if certo else ": " + saida))
ok(um(f"select assunto from public.emails_a_enviar where tipo = 'whatsapp_aprovado' and para = 'verdade{sufixo}@exemplo.com'") == f"O WhatsApp novo está na ficha da {nome_v}",
   "quem administra recebe o e-mail")
sql(f"update public.academias set phone = '(21) 95555-3333' where id = '{av}'", papel="authenticated", user=vera)
sql(f"select public.recusar_whatsapp_admin('{av}', 'O número é de outra empresa.')", **admin_jwt)
ok(um(f"select phone || '|' || coalesce(whatsapp_a_confirmar, '-') from public.academias where id = '{av}'") == "(11) 96666-2222|-",
   "recusado: o número novo sai e a ficha fica como estava")
ok(um("select position('O número é de outra empresa.' in texto) > 0 and position('O número é de outra empresa.' in html) > 0 from public.emails_a_enviar where tipo = 'whatsapp_recusado'") == "t",
   "o e-mail da recusa leva o motivo")
sql(f"update public.academias set phone = '(21) 93333-1212' where id = '{av}'", papel="authenticated", user=vera)
cod2 = um(f"select public.gerar_codigo_do_whatsapp_admin('{av}')", **admin_jwt)
ok(um(f"select public.confirmar_whatsapp_da_ficha('{av}', '{cod2}')", papel="authenticated", user=vera) == "publicado"
   and um(f"select phone from public.academias where id = '{av}'") == "(21) 93333-1212", "outra troca: o código coloca o número na ficha")
sql("delete from public.emails_a_enviar where tipo = 'whatsapp_recusado'")
sql(f"select public.recusar_whatsapp_admin('{av}', null)", **admin_jwt)
ok(um(f"select phone || '|' || coalesce(whatsapp_a_confirmar, '-') || '|' || whatsapp_em_confirmacao from public.academias where id = '{av}'") == "(11) 96666-2222|-|false",
   "recusado depois de entrar: o número sai da ficha e volta o de antes")
ok(um(f"select position('saiu da ficha' in texto) > 0 from public.emails_a_enviar where tipo = 'whatsapp_recusado' order by criado_em desc limit 1") == "t", "o e-mail diz que o número saiu da ficha")
sql(f"update public.academias set phone = '(21) 94444-4444' where id = '{av}'", papel="authenticated", user=vera)
sql(f"select public.desistir_do_whatsapp_novo('{av}')", papel="authenticated", user=vera)
ok(um(f"select coalesce(whatsapp_a_confirmar, '-') from public.academias where id = '{av}'") == "-", "\"Cancelar\": o número novo sai")
certo, saida = sql(f"update public.academias set phone = '1234' where id = '{av}'", papel="authenticated", user=vera)
ok(not certo and "DDD e número" in saida, "número sem DDD é recusado")
sql(f"update public.academias set phone = '' where id = '{av}'", papel="authenticated", user=vera)
ok(um(f"select coalesce(phone, '-') || '|' || (whatsapp_confirmado_em is null) from public.academias where id = '{av}'") == "-|true", "tirar o WhatsApp vale na hora")
sql(f"update public.academias set phone = '(11) 93333-5555' where id = '{av}'", **admin_jwt)
ok(um(f"select phone || '|' || coalesce(whatsapp_a_confirmar, '-') from public.academias where id = '{av}'") == "(11) 93333-5555|-",
   "o admin escreve o número direto, sem código")
# Com o WhatsApp da Meta ligado (banco de teste: só o número de teste recebe).
sql("select public.configurar_whatsapp('tok_teste', '123456', '(11) 98888-7777', false)")
sql(f"update public.academias set phone = '(11) 92222-6666' where id = '{av}'", papel="authenticated", user=vera)
ok(um(f"select para || '|' || origem from public.whatsapp_a_enviar where academia_id = '{av}' and tipo = 'whatsapp_da_ficha'") == "5511988887777|automatico",
   "com o WhatsApp ligado, o código sai sozinho (no teste, para o número de teste)")
ok(um(f"select public.pedir_codigo_do_whatsapp('{av}')", papel="authenticated", user=vera) == "espere", "\"Mandar outro código\": um por hora")
ok(um(f"select ligado from public.whatsapp_das_minhas_academias() where academia_id = '{av}'", papel="authenticated", user=vera) == "t", "o Parceiros sabe que o envio está ligado")
sql("delete from vault.secrets where name = 'whatsapp_token'; update public.whatsapp_configuracao set numero_id = null, real = false, numero_de_teste = null; delete from public.whatsapp_a_enviar")
ok(um(f"select public.pedir_codigo_do_whatsapp('{av}')", papel="authenticated", user=vera) == "desligado", "desligado: 'desligado' (o admin manda)")
sql(f"select public.desistir_do_whatsapp_novo('{av}')", papel="authenticated", user=vera)

print("\n# Informar um problema")
sql("truncate public.emails_a_enviar")
certo, saida = sql(f"select public.informar_problema('{av}', 'preco_horario')", papel="anon")
ok(not certo, "sem conta, não informa")
nina = jogador("Nina Sem Confirmar", f"nina{sufixo}@exemplo.com", confirmado=False)
certo, saida = sql(f"select public.informar_problema('{av}', 'preco_horario')", papel="authenticated", user=nina)
ok(not certo and "Confirme o seu e-mail" in saida, "sem o e-mail confirmado, não informa")
certo, saida = sql(f"select public.informar_problema('{av}', 'preco_horario')", papel="authenticated", user=vera)
ok(not certo and "Vocês administram esta academia" in saida, "quem administra corrige em Minha ficha")
certo, saida = sql(f"select public.informar_problema('{av}', 'outro')", papel="authenticated", user=carla)
ok(not certo and "Conte o que está errado" in saida, "\"Outro problema\" pede o texto")
ok(um(f"select public.informar_problema('{av}', 'preco_horario', 'A aula custa R$ 150, não R$ 120.')", papel="authenticated", user=carla) == "ok",
   "o jogador informa o problema")
ok(um("select assunto from public.emails_a_enviar where tipo = 'problema_na_ficha' and para = 'guiatennis1@gmail.com'") == f"Problema informado: {nome_v}", "o admin recebe")
ok(um(f"select assunto from public.emails_a_enviar where tipo = 'problema_na_ficha' and para = 'verdade{sufixo}@exemplo.com'")
   == f"Um jogador informou um problema na ficha da {nome_v}", "quem administra também recebe, sem saber quem informou")
ok(um(f"select motivo || '|' || detalhes from public.problemas_da_minha_academia('{av}')", papel="authenticated", user=vera)
   == "preco_horario|A aula custa R$ 150, não R$ 120.", "o Parceiros vê o que foi informado")
ok(um(f"select count(*) from public.problemas_da_minha_academia('{av}')", papel="authenticated", user=carla) == "0", "outra conta não vê")
ok(um(f"select quem from public.problemas_admin() where academia_id = '{av}'", **admin_jwt) == "Carla Jogadora", "o admin vê quem informou")
sql(f"update public.academias set price_aula = '150' where id = '{av}'", papel="authenticated", user=vera)
ok(um(f"select resolucao from public.problemas_na_ficha where academia_id = '{av}' and motivo = 'preco_horario'") == "academia_salvou",
   "salvar a ficha resolve o aviso de dados")
davi_v = jogador("Davi Avisa", f"daviv{sufixo}@exemplo.com")
sql(f"update public.academias set phone = '(11) 91111-7777' where id = '{av}'", **admin_jwt)
sql(f"set local session_replication_role = replica; update public.academias set dados_atualizados_em = now() - interval '10 days' where id = '{av}'")
ok(um(f"select public.informar_problema('{av}', 'whatsapp')", papel="authenticated", user=carla) == "ok", "um aviso de WhatsApp: o botão continua")
ok(um(f"select phone from public.academias where id = '{av}'") == "(11) 91111-7777", "com um aviso só, o número fica")
ok(um(f"select public.informar_problema('{av}', 'whatsapp', 'Atendeu outra empresa.')", papel="authenticated", user=davi_v) == "whatsapp_em_revisao",
   "dois avisos de contas diferentes: o botão sai")
ok(um(f"select coalesce(phone, '-') || '|' || (whatsapp_em_revisao_desde is not null) || '|' || whatsapp_em_revisao_numero || '|' || (dados_atualizados_em < now() - interval '9 days') from public.academias where id = '{av}'")
   == "-|true|(11) 91111-7777|true", "o número fica guardado fora da ficha (em revisão) e a data não muda")
ok(um("select assunto from public.emails_a_enviar where tipo = 'whatsapp_em_revisao' and para = 'guiatennis1@gmail.com'") == f"WhatsApp em revisão: {nome_v}", "o admin recebe")
ok(um(f"select assunto from public.emails_a_enviar where tipo = 'whatsapp_em_revisao' and para = 'verdade{sufixo}@exemplo.com'") == f"O WhatsApp da {nome_v} está em revisão",
   "quem administra também")
sql(f"update public.academias set phone = '(11) 91111-7777', price_aula = '160' where id = '{av}'", papel="authenticated", user=vera)
ok(um(f"select coalesce(phone, '-') || '|' || whatsapp_antes from public.academias where id = '{av}'") == "-|(11) 91111-7777",
   "em revisão, a academia escrever o número de novo vira troca (código e conferência)")
ok(um(f"select count(*) from public.problemas_na_ficha where academia_id = '{av}' and motivo = 'whatsapp' and resolvido_em is null") == "2",
   "salvar a ficha não resolve o aviso do WhatsApp")
sql(f"select public.desistir_do_whatsapp_novo('{av}')", papel="authenticated", user=vera)
certo, _ = sql(f"select public.manter_whatsapp_admin('{av}')", papel="authenticated", user=vera)
ok(not certo, "só o admin decide")
sql(f"select public.manter_whatsapp_admin('{av}')", **admin_jwt)
ok(um(f"select phone || '|' || (whatsapp_em_revisao_desde is null) from public.academias where id = '{av}'") == "(11) 91111-7777|true", "\"Manter\": o número volta")
ok(um(f"select count(*) from public.problemas_na_ficha where academia_id = '{av}' and motivo = 'whatsapp' and resolvido_em is null") == "0", "e os avisos se resolvem")
sql(f"select public.informar_problema('{av}', 'whatsapp')", papel="authenticated", user=carla)
sql(f"select public.informar_problema('{av}', 'whatsapp')", papel="authenticated", user=davi_v)
sql(f"select public.tirar_whatsapp_admin('{av}')", **admin_jwt)
ok(um(f"select coalesce(phone, '-') || '|' || (whatsapp_em_revisao_desde is null) || '|' || coalesce(whatsapp_em_revisao_numero, '-') from public.academias where id = '{av}'") == "-|true|-",
   "\"Tirar da ficha\": o número sai de vez")
certo, saida = sql(f"select public.informar_problema('{av}', 'whatsapp')", papel="authenticated", user=carla)
ok(not certo and "não tem WhatsApp" in saida, "sem WhatsApp na ficha, não há o que informar dele")
pid = um(f"select public.informar_problema('{av}', 'endereco', 'O número é 120.')", papel="authenticated", user=carla)
pid = um(f"select id from public.problemas_admin() where academia_id = '{av}' and motivo = 'endereco'", **admin_jwt)
sql(f"select public.resolver_problema_admin('{pid}', 'corrigido')", **admin_jwt)
ok(um(f"select resolucao from public.problemas_na_ficha where id = '{pid}'") == "corrigido", "o admin resolve")

print("\n# Avaliar só com o e-mail confirmado")
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars) values ('{av}', 5)", papel="authenticated", user=nina)
ok(not certo and "Confirme o seu e-mail para avaliar" in saida, "sem o e-mail confirmado, não avalia")
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{av}', 1, 'Péssimo, não vão!')", papel="authenticated", user=carla)
ok(certo, "com o e-mail confirmado, avalia" + ("" if certo else ": " + saida))

print("\n# Denunciar avaliação")
sql("truncate public.emails_a_enviar")
rid = um(f"select id from public.avaliacoes where academia_id = '{av}' and user_id = '{carla}'")
certo, saida = sql(f"select public.denunciar_avaliacao('{rid}', 'falsa')", papel="authenticated", user=carla)
ok(not certo and "é sua" in saida, "não denuncia a própria avaliação")
certo, saida = sql(f"select public.denunciar_avaliacao('{rid}', 'falsa')", papel="anon")
ok(not certo, "sem conta, não denuncia")
ok(um(f"select public.denunciar_avaliacao('{rid}', 'conflito')", papel="authenticated", user=davi_v) == "ok", "outra conta denuncia")
# Regra 224 (20261109150000_denunciar_conta): a conta de quem escreveu.
certo, saida = sql(f"select public.denunciar_conta('{rid}', 'nome', null)", papel="authenticated", user=carla)
ok(not certo and "é sua" in saida, "não denuncia a própria conta")
certo, _ = sql(f"select public.denunciar_conta('{rid}', 'nome', null)", papel="anon")
ok(not certo, "o visitante sem conta não denuncia conta")
certo, saida = sql(f"select public.denunciar_conta('{rid}', 'outro', '  ')", papel="authenticated", user=davi_v)
ok(not certo and "Conte o que está errado" in saida, "\"outro\" pede o que está errado")
ok(um(f"select public.denunciar_conta('{rid}', 'nome', 'É um xingamento.')", papel="authenticated", user=davi_v) == "enviada", "outra conta denuncia a conta de quem escreveu")
ok(um(f"select public.denunciar_conta('{rid}', 'falsa', null)", papel="authenticated", user=davi_v) == "ja_enviada", "a mesma conta não denuncia duas vezes")
ok(um("select count(*) from public.emails_a_enviar where tipo = 'conta_denunciada'") == "1", "o admin recebe o e-mail da conta denunciada")
certo, _ = sql("select count(*) from public.denuncias_de_conta", papel="authenticated", user=davi_v)
ok(not certo, "ninguém lê as denúncias de conta direto")
ok(um(f"select denuncias || '|' || array_to_string(motivos, ',') || '|' || array_to_string(detalhes, ',') from public.denuncias_de_conta_admin() where denunciado = '{carla}'", **admin_jwt)
   == "1|nome|É um xingamento.", "o admin vê a conta, os motivos e o que escreveram")
ok(um("select count(*) from public.denuncias_de_conta_admin()", papel="authenticated", user=davi_v) == "0", "só o admin vê a lista")
certo, _ = sql(f"select public.resolver_denuncia_de_conta('{carla}', false, null)", papel="authenticated", user=davi_v)
ok(not certo, "só o admin decide")
sql(f"select public.resolver_denuncia_de_conta('{carla}', false, null)", **admin_jwt)
ok(um(f"select resolucao from public.denuncias_de_conta where denunciado = '{carla}'") == "manteve", "manter fecha a denúncia")
ok(um(f"select public.denunciar_avaliacao('{rid}', 'falsa')", papel="authenticated", user=davi_v) == "ok", "denunciar de novo troca o motivo (uma por conta)")
ok(um("select assunto from public.emails_a_enviar where tipo = 'avaliacao_denunciada'") == f"Avaliação denunciada: {nome_v}", "o admin recebe")
ok(um(f"select denuncias || '|' || array_to_string(motivos, ',') from public.denuncias_admin() where avaliacao_id = '{rid}'", **admin_jwt) == "1|falsa",
   "o admin vê a avaliação com as denúncias")
sql(f"select public.resolver_denuncia_admin('{rid}', false)", **admin_jwt)
ok(um(f"select count(*) from public.denuncias_admin() where avaliacao_id = '{rid}'", **admin_jwt) == "0"
   and um(f"select count(*) from public.avaliacoes where id = '{rid}'") == "1", "\"Manter\": a avaliação fica")
sql(f"select public.denunciar_avaliacao('{rid}', 'ofensiva')", papel="authenticated", user=nina)
sql(f"select public.resolver_denuncia_admin('{rid}', true)", **admin_jwt)
ok(um(f"select count(*) from public.avaliacoes where id = '{rid}'") == "0", "\"Remover\": a avaliação sai")

print("\n# A academia que avisou que fechou sai do site na hora (regra 157)")
sql(f"update public.academia_acessos set academia_id = '{av}' where user_id = '{vera}'")
# Antes do aviso, a academia tinha pausado por uns dias (a pausa de antes volta depois).
sql(f"select public.pausar_minha_academia('{av}', true, now() + interval '10 days')", papel="authenticated", user=vera)
sql(f"select public.pausar_minha_academia('{av}', false)", papel="authenticated", user=vera)
ok(um(f"select count(*) from public.academias where id = '{av}'", papel="anon") == "1", "no ar antes do aviso")
sql(f"select public.pausar_minha_academia('{av}', true, now() + interval '10 days')", papel="authenticated", user=vera)
sql(f"select public.pedir_para_sair_do_guia('{av}', 'fechou')", papel="authenticated", user=vera)
ok(um(f"select (avisou_que_fechou_em is not null) || '|' || pausada || '|' || pausada_pela_academia || '|' || (pausada_ate is null) from public.academias where id = '{av}'")
   == "true|true|false|true", "o aviso pausa a ficha pelo GuiaTennis, sem data")
ok(um(f"select count(*) from public.academias where id = '{av}'", papel="anon") == "0", "o jogador não vê mais a academia (nem pelo link)")
ok(um(f"select (pausa_antes->>'pausada') || '|' || (pausa_antes->>'pela_academia') || '|' || (pausa_antes->>'ate' is not null) from public.pedidos_para_sair where academia_id = '{av}' and resolvido_em is null")
   == "true|true|true", "a pausa de antes fica guardada no aviso")
certo, saida = sql(f"select public.pausar_minha_academia('{av}', false)", papel="authenticated", user=vera)
ok(not certo and "avisaram que a academia fechou" in saida, "a academia não volta sozinha enquanto o GuiaTennis confere")
certo, saida = sql(f"select public.pausar_minha_academia('{av}', true, now() + interval '3 days')", papel="authenticated", user=vera)
ok(not certo and "avisaram que a academia fechou" in saida, "nem pausa de novo (pausar e voltar desfaria)")
certo, _ = sql(f"update public.academias set pausada = false, pausada_ate = null where id = '{av}'", papel="authenticated", user=vera)
ok(um(f"select pausada from public.academias where id = '{av}'") == "t", "nem tira a pausa pela ficha")
ok(um(f"select avisou_que_fechou_em is not null from public.academias where id = '{av}'", papel="authenticated", user=vera) == "t", "quem administra ainda vê a ficha")
pid = um(f"select id from public.pedidos_para_sair where academia_id = '{av}' and resolvido_em is null")
sql(f"select public.resolver_pedido_para_sair('{pid}', false, null)", **admin_jwt)
ok(um(f"select (avisou_que_fechou_em is null) || '|' || pausada || '|' || pausada_pela_academia || '|' || (pausada_ate > now() + interval '9 days') from public.academias where id = '{av}'")
   == "true|true|true|true", "\"Continua aberta\": volta a pausa de antes (da academia, com a data)")
sql(f"select public.pausar_minha_academia('{av}', false)", papel="authenticated", user=vera)
sql(f"select public.pedir_para_sair_do_guia('{av}', 'fechou')", papel="authenticated", user=vera)
ok(um(f"select count(*) from public.academias where id = '{av}'", papel="anon") == "0", "avisou de novo: sai do site")
sql(f"select public.cancelar_pedido_para_sair('{av}')", papel="authenticated", user=vera)
ok(um(f"select count(*) from public.academias where id = '{av}'", papel="anon") == "1"
   and um(f"select (avisou_que_fechou_em is null) || '|' || pausada from public.academias where id = '{av}'") == "true|false",
   "cancelou o aviso: a ficha volta ao site como estava")
sql(f"select public.pedir_para_sair_do_guia('{av}', 'fechou')", papel="authenticated", user=vera)
pid = um(f"select id from public.pedidos_para_sair where academia_id = '{av}' and resolvido_em is null")
certo, saida = sql(f"select public.resolver_pedido_para_sair('{pid}', true, null)", **admin_jwt)
ok(certo and um(f"select status from public.academias where id = '{av}'") == "fechada"
   and um(f"select count(*) from public.academias where id = '{av}'", papel="anon") == "0",
   "\"Fechou: tirar do Guia\": a ficha sai do site e o cadastro fica guardado (regra 158)" + ("" if certo else ": " + saida))
sql("truncate public.emails_a_enviar; delete from public.pedidos_para_sair")

# 37. O controle das fichas paradas no admin (regra 157) ----------------------------
print("\n# Fichas paradas há 3 meses")
parada = um(f"insert into public.academias (name, status, cidade, bairro) values ('Arena Parada {sufixo}', 'published', 'São Paulo', 'Lapa') returning id")
basica = um(f"insert into public.academias (name, status, cidade, bairro) values ('Quadra Básica {sufixo}', 'published', 'São Paulo', 'Lapa') returning id")
nova = um(f"insert into public.academias (name, status, cidade, bairro) values ('Quadra Nova {sufixo}', 'published', 'São Paulo', 'Lapa') returning id")
fora = um(f"insert into public.academias (name, status, cidade, bairro, pausada) values ('Quadra Pausada {sufixo}', 'published', 'São Paulo', 'Lapa', true) returning id")
paulo = parceiro("Paulo Parado", f"paulo{sufixo}@exemplo.com", parada)
sql(f"set local session_replication_role = replica; update public.academias set dados_atualizados_em = now() - interval '4 months' where id in ('{parada}', '{fora}');"
    f" update public.academias set dados_atualizados_em = now() - interval '5 months' where id = '{basica}'")
lista = um(f"select string_agg(nome || ':' || com_responsavel || ':' || recebem, ',' order by atualizada_em) from public.fichas_paradas_admin() where academia_id in ('{parada}', '{basica}', '{nova}', '{fora}')", **admin_jwt)
ok(lista == f"Quadra Básica {sufixo}:false:0,Arena Parada {sufixo}:true:1", "o admin vê as fichas no ar paradas há 3 meses, a mais parada primeiro — " + str(lista))
ok(um("select count(*) from public.fichas_paradas_admin()", papel="authenticated", user=carla) == "0", "quem não é admin não vê")
certo, _ = sql(f"select public.lembrar_ficha_admin('{parada}')", papel="authenticated", user=paulo)
ok(not certo, "só o admin manda o lembrete")
sql("truncate public.emails_a_enviar")
ok(um(f"select public.lembrar_ficha_admin('{parada}')", **admin_jwt) == "1", "\"Lembrar agora\": 1 pessoa recebe")
ok(um(f"select assunto from public.emails_a_enviar where tipo = 'ficha_parada' and para = 'paulo{sufixo}@exemplo.com'") == f"Confira a ficha da Arena Parada {sufixo} no GuiaTennis",
   "o e-mail \"Está tudo certo na ficha?\" sai para a academia")
ok(um(f"select lembrada_em is not null from public.fichas_paradas_admin() where academia_id = '{parada}'", **admin_jwt) == "t", "a lista mostra quando foi o lembrete")
certo, saida = sql(f"select public.lembrar_ficha_admin('{parada}')", **admin_jwt)
ok(not certo and "já recebeu o lembrete hoje" in saida, "um lembrete por dia")
ok(um("select public.preparar_lembretes_de_ficha()") == "0", "o lembrete automático não repete no mesmo dia")
certo, saida = sql(f"select public.lembrar_ficha_admin('{basica}')", **admin_jwt)
ok(not certo and "Ninguém da academia recebe" in saida, "sem ninguém para receber, o admin fica sabendo")
certo, _ = sql(f"select public.ficha_conferida_admin('{basica}')", papel="authenticated", user=paulo)
ok(not certo, "só o admin marca como conferida")
sql(f"select public.ficha_conferida_admin('{basica}')", **admin_jwt)
ok(um(f"select count(*) from public.fichas_paradas_admin() where academia_id = '{basica}'", **admin_jwt) == "0"
   and um(f"select dados_atualizados_em < now() - interval '4 months' from public.academias where id = '{basica}'") == "t",
   "\"Conferi: está certo\": sai da lista, sem mudar a data que o jogador vê")
sql(f"update public.academias set price_aula = '90' where id = '{parada}'", papel="authenticated", user=paulo)
ok(um(f"select count(*) from public.fichas_paradas_admin() where academia_id = '{parada}'", **admin_jwt) == "0", "a academia salvou a ficha: sai da lista")
sql(f"delete from public.academias where id in ('{parada}', '{basica}', '{nova}', '{fora}'); truncate public.emails_a_enviar")

# 38. A academia fechada fica guardada e pode reabrir; tudo no painel (regra 158) --
print("\n# Academia fechada fica guardada")
sql("truncate public.emails_a_enviar; delete from public.pedidos_para_sair")
nome_r = f"Arena Reabre {sufixo}"
reab = um(f"insert into public.academias (name, status, cidade, bairro, phone, plano) values ('{nome_r}', 'published', 'São Paulo', 'Lapa', '(11) 95555-0000', 'premium') returning id")
email_rita2 = f"ritar{sufixo}@exemplo.com"
rita2 = parceiro("Rita Reabre", email_rita2, reab)
jog_r = jogador("Jonas Joga", f"jonas{sufixo}@exemplo.com")
sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{reab}', 5, 'Ótimas quadras')", papel="authenticated", user=jog_r, email=f"jonas{sufixo}@exemplo.com")
sql(f"select public.pedir_para_sair_do_guia('{reab}', 'fechou', 'Fechamos em outubro.')", papel="authenticated", user=rita2)
pid = um(f"select id from public.pedidos_para_sair where academia_id = '{reab}' and resolvido_em is null")
sql(f"select public.resolver_pedido_para_sair('{pid}', true, null)", **admin_jwt)
ok(um(f"select status || '|' || plano || '|' || (fechada_em is not null) || '|' || array_to_string(fechada_emails, ',') || '|' || pausada from public.academias where id = '{reab}'")
   == f"fechada|basico|true|{email_rita2}|false", "\"Fechou\": cadastro guardado como fechado, no Básico, com o e-mail de quem administrava")
ok(um(f"select count(*) from public.avaliacoes where academia_id = '{reab}'") == "1", "as avaliações ficam guardadas")
ok(um(f"select count(*) from public.academia_vinculos where academia_id = '{reab}'") == "0"
   and um(f"select coalesce(academia_id::text, '-') from public.academia_acessos where user_id = '{rita2}'") == "-", "quem administrava sai da academia")
ok(um(f"select count(*) from public.academias where id = '{reab}'", papel="anon") == "0", "o jogador não vê a academia fechada")
certo, _ = sql(f"select fechada_emails from public.academias where id = '{reab}'", **admin_jwt)
ok(not certo, "nem o admin lê os e-mails pela tabela (só pelas funções)")
email_resp = um(f"select replace(texto, E'\\n', ' ') from public.emails_a_enviar where tipo = 'pedido_para_sair_resposta' and para = '{email_rita2}'") or ""
ok("O cadastro fica guardado" in email_resp and "apagada" not in email_resp, "o e-mail de quem avisou diz que o cadastro fica guardado")
ok(um(f"select fechada_em is not null from public.academias where id = '{reab}'", **admin_jwt) == "t"
   and um(f"select emails[1] || '|' || avaliacoes from public.academias_fechadas_admin() where academia_id = '{reab}'", **admin_jwt) == f"{email_rita2}|1",
   "o admin vê as fechadas, com quem administrava e as avaliações")
ok(um("select count(*) from public.academias_fechadas_admin()", papel="authenticated", user=jog_r) == "0", "quem não é admin não vê essa lista")

print("\n# O mesmo e-mail reabre")
ok(um(f"select minha || '|' || nome from public.academias_fechadas() where academia_id = '{reab}'", papel="authenticated", user=rita2, email=email_rita2) == f"true|{nome_r}",
   "a conta que administrava vê a academia fechada como dela")
certo, saida = sql(f"select public.reabrir_academia('{reab}', null, false)", papel="authenticated", user=rita2, email=email_rita2)
ok(not certo and "declaração" in saida, "reabrir pede a declaração")
sql("truncate public.emails_a_enviar")
ok(um(f"select public.reabrir_academia('{reab}', 'Reabrimos em novembro.', true)", papel="authenticated", user=rita2, email=email_rita2) == "reaberta",
   "o mesmo e-mail reabre na hora ('reaberta')")
ok(um(f"select status || '|' || (reaberta_em is not null) || '|' || (revisar_desde is not null) || '|' || coalesce(array_to_string(fechada_emails, ','), '-') from public.academias where id = '{reab}'")
   == "published|true|true|-", "a academia volta ao site, para o admin revisar")
ok(um(f"select papel from public.academia_vinculos where academia_id = '{reab}' and user_id = '{rita2}'") == "principal"
   and um(f"select academia_id from public.academia_acessos where user_id = '{rita2}'") == reab, "e a conta volta a administrar, como responsável")
ok(um("select assunto from public.emails_a_enviar where tipo = 'academia_reaberta'") == f"Academia reaberta: {nome_r}", "o admin recebe")
ok(um(f"select reaberta_em is not null from public.academias_para_revisar_admin() where id = '{reab}'", **admin_jwt) == "t", "e vê em \"Foram ao ar\", como reaberta")
ok(um(f"select count(*) from public.avaliacoes where academia_id = '{reab}'", papel="anon") == "1", "as avaliações voltam junto")

print("\n# Outro e-mail pede para reabrir")
sql(f"select public.tirar_academia_que_fechou('{reab}')", **admin_jwt)
email_nova = f"nina{sufixo}nova@exemplo.com"
nova_conta = parceiro("Nina Nova", email_nova)
ok(um(f"select minha from public.academias_fechadas() where academia_id = '{reab}'", papel="authenticated", user=nova_conta, email=email_nova) == "f",
   "outra conta vê a academia como fechada (cadastro inativo), não como dela")
certo, _ = sql("select count(*) from public.academias_fechadas()", papel="anon")
ok(not certo, "sem conta, a lista não sai")
certo, saida = sql(f"select public.pedir_para_administrar('{reab}', true)", papel="authenticated", user=nova_conta, email=email_nova)
ok(not certo or um(f"select count(*) from public.academia_vinculos where academia_id = '{reab}'") == "0", "\"Administrar esta academia\" não pega a academia fechada")
sql("truncate public.emails_a_enviar")
ok(um(f"select public.reabrir_academia('{reab}', 'Somos os novos donos.', true)", papel="authenticated", user=nova_conta, email=email_nova) == "pedido",
   "outra conta pede ao GuiaTennis ('pedido')")
ok(um(f"select status from public.academias where id = '{reab}'") == "fechada", "a academia continua fechada até o admin decidir")
ok(um("select assunto from public.emails_a_enviar where tipo = 'pedido_de_reabertura'") == f"Pedido para reabrir: {nome_r}", "o admin recebe o pedido")
ok(um(f"select pedido_em is not null from public.academias_fechadas() where academia_id = '{reab}'", papel="authenticated", user=nova_conta, email=email_nova) == "t",
   "a conta vê que o pedido está em andamento")
rid = um(f"select id from public.pedidos_de_reabertura_admin() where academia_id = '{reab}'", **admin_jwt)
ok(bool(rid) and um(f"select email || '|' || detalhes || '|' || emails_antes[1] from public.pedidos_de_reabertura_admin() where id = '{rid}'", **admin_jwt)
   == f"{email_nova}|Somos os novos donos.|{email_rita2}", "o admin vê o pedido, os detalhes e quem administrava antes")
certo, _ = sql(f"select public.resolver_reabertura_admin('{rid}', true)", papel="authenticated", user=nova_conta, email=email_nova)
ok(not certo, "só o admin decide")
sql(f"select public.resolver_reabertura_admin('{rid}', true, null)", **admin_jwt)
ok(um(f"select status || '|' || (revisar_desde is null) from public.academias where id = '{reab}'") == "published|true"
   and um(f"select papel from public.academia_vinculos where academia_id = '{reab}' and user_id = '{nova_conta}'") == "principal",
   "aprovado: a academia volta e a conta nova administra")
ok(um(f"select assunto from public.emails_a_enviar where tipo = 'reabertura_resposta' and para = '{email_nova}'") == f"A {nome_r} voltou ao GuiaTennis", "quem pediu recebe o e-mail")
sql(f"select public.tirar_academia_que_fechou('{reab}')", **admin_jwt)
sql(f"select public.reabrir_academia_admin('{reab}')", **admin_jwt)
ok(um(f"select status || '|' || (select count(*) from public.academia_vinculos where academia_id = '{reab}')::text from public.academias where id = '{reab}'") == "published|0",
   "o admin também reabre direto (sem responsável)")

print("\n# Tudo o que chega ao admin, no painel")
ok(int(um("select count(*) from public.avisos_do_admin(30)", **admin_jwt) or 0) >= 1
   and um("select count(*) from public.avisos_do_admin(30) where tipo = 'pedido_de_reabertura'", **admin_jwt) == "1",
   "os e-mails mandados ao admin aparecem como avisos no painel")
ok(um("select count(*) from public.avisos_do_admin(30)", papel="authenticated", user=jog_r) == "0", "quem não é admin não vê")
rev = um(f"select id from public.avaliacoes where academia_id = '{reab}' limit 1")
certo, saida = sql(f"select public.pedir_analise_da_avaliacao('{rev}', 'falsa')", papel="authenticated", user=jog_r)
ok(not certo and "Só quem administra" in saida, "só quem administra a academia pede análise")
sql(f"insert into public.academia_vinculos (user_id, academia_id, papel) values ('{nova_conta}', '{reab}', 'principal') on conflict do nothing")
sql("truncate public.emails_a_enviar")
ok(um(f"select public.pedir_analise_da_avaliacao('{rev}', 'conflito', 'Quem escreveu é de outra academia.')", papel="authenticated", user=nova_conta, email=email_nova) == "ok",
   "a academia pede análise pelo site (não mais pelo WhatsApp)")
ok(um(f"select da_academia || '|' || detalhes[1] from public.denuncias_admin() where avaliacao_id = '{rev}'", **admin_jwt) == "true|Quem escreveu é de outra academia.",
   "o admin vê em Avaliações denunciadas, como pedido da academia, com o motivo")
ok(um("select assunto from public.emails_a_enviar where tipo = 'analise_pedida'") == f"A academia pediu análise de uma avaliação: {nome_r}", "e recebe o aviso")
sql(f"delete from public.academias where id = '{reab}'; truncate public.emails_a_enviar")

# 39. Nome suspenso por 15 dias e "Usuário do GuiaTennis" (regra 165) ---------------
print("\n# Nome suspenso por 15 dias")
sql("truncate public.emails_a_enviar")
xs_email = f"xingo{sufixo}@exemplo.com"
xs = jogador("Nome Feio", xs_email)
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{MOEMA}', 4, 'Quadra boa do Feio')", papel="authenticated", user=xs, email=xs_email)
ok(certo, "o jogador avalia" + ("" if certo else ": " + saida))
AV_XS = "select coalesce(nome_autor, '-') || '|' || autor_oculto from public.avaliacoes where comment = 'Quadra boa do Feio'"
ok(um(AV_XS) == "Nome Feio|false", "a avaliação com o nome")
certo, _ = sql(f"select public.suspender_nome_admin('{xs}', 'Palavrão no nome')", papel="authenticated", user=carla)
ok(not certo, "só o admin suspende o nome")
certo, saida = sql(f"select public.suspender_nome_admin('{xs}', 'x')", **admin_jwt)
ok(not certo and "motivo" in saida, "sem motivo, não suspende")
rev_xs = um("select id from public.avaliacoes where comment = 'Quadra boa do Feio'")
sid = um(f"select public.suspender_nome_pela_avaliacao_admin('{rev_xs}', 'Palavrão no nome')", **admin_jwt)
ok(bool(sid) and len(sid) == 36, "o admin suspende pela avaliação")
ok(um(AV_XS) == "-|true", "na hora, a avaliação fica sem o nome (\"Usuário do GuiaTennis\")")
ok(um(AV_XS, papel="anon") == "-|true", "o visitante lê a avaliação sem o nome, com a marca")
ok(um("select para || '|' || assunto from public.emails_a_enviar where tipo = 'nome_suspenso'") == f"{xs_email}|O seu nome no GuiaTennis foi suspenso", "a pessoa recebe o e-mail")
texto = um("select replace(texto, E'\\n', ' ') from public.emails_a_enviar where tipo = 'nome_suspenso'") or ""
ok("Nome Feio" in texto and "Motivo: Palavrão no nome." in texto and "(15 dias)" in texto and "a conta será excluída" in texto
   and "Usuário do GuiaTennis" in texto and "/perfil?utm_source=Email-nome" in texto,
   "o e-mail diz o nome, o motivo, o prazo de 15 dias, o que acontece e onde trocar — " + texto[:90])
ok("Trocar o nome" in (um("select html from public.emails_a_enviar where tipo = 'nome_suspenso'") or ""), "com o botão \"Trocar o nome\"")
ok(um("select nome || '|' || trocar_em[1] || '|' || (prazo::date - suspenso_em::date) from public.meu_nome_suspenso()", papel="authenticated", user=xs) == "Nome Feio|minha_conta|15",
   "a conta vê o nome suspenso, onde trocar e o prazo")
ok(um("select count(*) from public.meu_nome_suspenso()", papel="authenticated", user=carla) == "0", "as outras contas, não")
certo, saida = sql(f"select public.suspender_nome_admin('{xs}', 'De novo o nome')", **admin_jwt)
ok(not certo and "já está suspenso" in saida, "não suspende duas vezes")
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{PINHEIROS}', 5, 'Outra do Feio')", papel="authenticated", user=xs, email=xs_email)
ok(not certo and "suspenso" in saida, "com o nome suspenso, não avalia")
sql(f"update public.jogadores set nome = 'nome  FEIO' where user_id = '{xs}'", papel="authenticated", user=xs)
ok(um("select count(*) from public.meu_nome_suspenso()", papel="authenticated", user=xs) == "1" and um(AV_XS) == "-|true",
   "o mesmo nome com outras maiúsculas e espaços continua suspenso")
sql("truncate public.emails_a_enviar")
certo, saida = sql(f"update public.jogadores set nome = 'Nome Bom' where user_id = '{xs}'", papel="authenticated", user=xs)
ok(certo and um("select count(*) from public.meu_nome_suspenso()", papel="authenticated", user=xs) == "0", "trocou: a suspensão acaba na hora" + ("" if certo else ": " + saida))
ok(um(AV_XS) == "Nome Bom|false", "e a avaliação volta, com o nome novo")
ok(um("select para || '|' || assunto from public.emails_a_enviar where tipo = 'nome_trocado'") == f"{xs_email}|O seu nome voltou a aparecer no GuiaTennis", "a pessoa recebe a confirmação")
ok(um("select assunto from public.emails_a_enviar where tipo = 'nome_para_conferir'") == "Nome trocado: de Nome Feio para Nome Bom", "o admin recebe o nome novo para conferir")
ok(um(f"select resolucao || '|' || nome_novo || '|' || (conferido_em is null) from public.nomes_suspensos_admin() where id = '{sid}'", **admin_jwt) == "trocou|Nome Bom|true",
   "no painel, o nome trocado espera o admin")
sql(f"select public.nome_trocado_conferido_admin('{sid}')", **admin_jwt)
ok(um(f"select conferido_em is not null from public.nomes_suspensos where id = '{sid}'") == "t", "\"Está certo\" tira o nome de Pendências")
sql(f"update public.jogadores set nome = 'Nome Bom Silva' where user_id = '{xs}'", papel="authenticated", user=xs)
ok(um(AV_XS) == "Nome Bom Silva|false", "trocar o nome muda o nome nas avaliações, como o perfil nos comentários do Instagram")

print("\n# Cancelar a suspensão e o nome do Parceiros")
sql("truncate public.emails_a_enviar")
sid2 = um(f"select public.suspender_nome_admin('{xs}', 'Engano do admin')", **admin_jwt)
certo, _ = sql(f"select public.cancelar_suspensao_admin('{sid2}')", papel="authenticated", user=carla)
ok(not certo, "só o admin cancela")
certo, saida = sql(f"select public.cancelar_suspensao_admin('{sid2}')", **admin_jwt)
ok(certo and um(AV_XS) == "Nome Bom Silva|false" and um("select count(*) from public.meu_nome_suspenso()", papel="authenticated", user=xs) == "0",
   "cancelar devolve o nome às avaliações" + ("" if certo else ": " + saida))
ok(um("select assunto from public.emails_a_enviar where tipo = 'nome_suspensao_cancelada'") == "A suspensão do seu nome no GuiaTennis foi cancelada", "e avisa a pessoa")
certo, saida = sql(f"select public.cancelar_suspensao_admin('{sid2}')", **admin_jwt)
ok(not certo and "já terminou" in saida, "não cancela o que já terminou")
pz_email = f"pz{sufixo}@exemplo.com"
pz = parceiro("Dono Feio", pz_email)
sql("truncate public.emails_a_enviar")
sid3 = um(f"select public.suspender_nome_admin('{pz}', 'Ofensa no nome', 'Dono Feio')", **admin_jwt)
ok(um("select trocar_em[1] from public.meu_nome_suspenso()", papel="authenticated", user=pz) == "parceiros", "o nome do Parceiros: trocar no Perfil")
ok("/parceiros/perfil?utm_source=Email-nome" in (um("select replace(texto, E'\\n', ' ') from public.emails_a_enviar where tipo = 'nome_suspenso'") or ""), "o e-mail leva ao Perfil do Parceiros")
sql(f"update public.academia_acessos set nome_responsavel = 'Dono Bom' where user_id = '{pz}'")
ok(um("select count(*) from public.meu_nome_suspenso()", papel="authenticated", user=pz) == "0", "trocar o nome no Perfil do Parceiros acaba a suspensão")
# A mesma conta nos dois sites, com o mesmo nome: uma troca basta.
dz_email = f"dz{sufixo}@exemplo.com"
dz = parceiro("Dupla Feia", dz_email)
sql(f"insert into public.jogadores (user_id, nome, email, email_confirmado_em) values ('{dz}', 'Dupla Feia', '{dz_email}', now())")
sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{MOEMA}', 4, 'Da Dupla')", papel="authenticated", user=dz, email=dz_email)
sql(f"select public.suspender_nome_admin('{dz}', 'Nome ofensivo', 'Dupla Feia')", **admin_jwt)
ok(um("select array_to_string(trocar_em, ',') from public.meu_nome_suspenso()", papel="authenticated", user=dz) == "minha_conta,parceiros", "o nome está em Minha conta e no Perfil do Parceiros")
sql(f"update public.academia_acessos set nome_responsavel = 'Dupla Boa' where user_id = '{dz}'")
ok(um("select count(*) from public.meu_nome_suspenso()", papel="authenticated", user=dz) == "0"
   and um(f"select nome from public.jogadores where user_id = '{dz}'") == "Dupla Boa"
   and um("select nome_autor || '|' || autor_oculto from public.avaliacoes where comment = 'Da Dupla'") == "Dupla Boa|false",
   "trocar num lugar troca no outro: a suspensão acaba, e a avaliação volta com o nome novo")
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'nome_trocado' and para = '{dz_email}'") == "1", "uma confirmação só")

print("\n# O lembrete e o fim do prazo")
fe_email = f"fe{sufixo}@exemplo.com"
fe = jogador("Feio Final", fe_email)
sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{MOEMA}', 3, 'Avaliação do Final')", papel="authenticated", user=fe, email=fe_email)
sid4 = um(f"select public.suspender_nome_admin('{fe}', 'Nome racista')", **admin_jwt)
sql("truncate public.emails_a_enviar")
sql("select public.aplicar_suspensoes_de_nome()")
ok(fila("tipo in ('nome_lembrete', 'conta_excluida_nome')") == "0", "no começo do prazo, nada acontece")
sql(f"update public.nomes_suspensos set prazo = now() + interval '2 days 12 hours' where id = '{sid4}'")
sql("select public.aplicar_suspensoes_de_nome()")
ok(um("select para || '|' || assunto from public.emails_a_enviar where tipo = 'nome_lembrete'") == f"{fe_email}|Faltam 3 dias para trocar o seu nome no GuiaTennis", "a 3 dias do fim, o lembrete")
sql("select public.aplicar_suspensoes_de_nome()")
ok(fila("tipo = 'nome_lembrete'") == "1", "o lembrete vai uma vez só")
sql(f"update public.nomes_suspensos set prazo = now() - interval '1 minute' where id = '{sid4}'")
sql("truncate public.emails_a_enviar")
sql("select public.aplicar_suspensoes_de_nome()")
ok(um(f"select count(*) from auth.users where id = '{fe}'") == "0" and um(f"select count(*) from public.jogadores where user_id = '{fe}'") == "0", "no fim do prazo, a conta é excluída")
ok(um("select coalesce(nome_autor, '-') || '|' || coalesce(contato_autor, '-') || '|' || autor_oculto || '|' || (user_id is null) from public.avaliacoes where comment = 'Avaliação do Final'") == "-|-|true|true",
   "a avaliação fica, como \"Usuário do GuiaTennis\": sem o nome e sem o e-mail")
ok(um("select para || '|' || assunto from public.emails_a_enviar where tipo = 'conta_excluida_nome' and para not like 'guiatennis%'") == f"{fe_email}|A sua conta do GuiaTennis foi excluída", "a pessoa recebe o aviso da exclusão")
ok(um("select count(*) from public.emails_a_enviar where tipo = 'conta_excluida_nome' and assunto = 'Conta excluída: o nome Feio Final não foi trocado'") == "1", "o admin também")
ok((um(f"select motivo from public.contas_excluidas where email = '{fe_email}'") or "").startswith("Nome suspenso e não trocado em 15 dias: Nome racista"), "o e-mail fica em Contas excluídas, com o motivo")
ok(um(f"select resolucao from public.nomes_suspensos where id = '{sid4}'") == "excluida", "a suspensão termina como excluída")
certo, saida = sql(f"select public.criar_conta_jogador('{fe_email}', 'senha boa 123', 'Feio de Novo', true)", papel="anon")
ok(not certo, "esse e-mail não cria outra conta até o admin liberar")

print("\n# A conta que sai: \"Usuário do GuiaTennis\"")
so_email = f"so{sufixo}@exemplo.com"
so = jogador("Saiu Sozinho", so_email)
sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{MOEMA}', 5, 'Do que saiu')", papel="authenticated", user=so, email=so_email)
sql("select public.excluir_minha_conta_jogador()", papel="authenticated", user=so)
ok(um("select coalesce(nome_autor, '-') || '|' || coalesce(contato_autor, '-') || '|' || autor_oculto from public.avaliacoes where comment = 'Do que saiu'") == "-|-|true",
   "quem exclui a própria conta: a avaliação fica, sem o nome e sem o e-mail")
sb_email = f"sb{sufixo}@exemplo.com"
sb = jogador("Saiu Pelo Supabase", sb_email)
sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{MOEMA}', 2, 'Do Supabase')", papel="authenticated", user=sb, email=sb_email)
sql(f"delete from auth.users where id = '{sb}'")
ok(um("select coalesce(nome_autor, '-') || '|' || autor_oculto || '|' || (user_id is null) from public.avaliacoes where comment = 'Do Supabase'") == "-|true|true",
   "conta apagada direto no Supabase: a avaliação também fica oculta")
sql(f"set local session_replication_role = replica; insert into public.avaliacoes (academia_id, stars, comment, nome_autor, contato_autor) values ('{MOEMA}', 1, 'Antiga do Zeca', 'Zeca Viola', '{zeca_email}'), ('{MOEMA}', 4, 'Antiga sem conta', 'Lia', 'lia antiga');")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261027120000_nome_suspenso.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
ok(um("select coalesce(nome_autor, '-') || '|' || autor_oculto from public.avaliacoes where comment = 'Antiga do Zeca'") == "-|true"
   and um("select nome_autor || '|' || autor_oculto from public.avaliacoes where comment = 'Antiga sem conta'") == "Lia|false",
   "as avaliações antigas de contas excluídas também ficam ocultas; as de antes das contas, não")

print("\n# O nome da academia, trocado pelo admin")
sql("truncate public.emails_a_enviar")
nome_antes = um(f"select name from public.academias where id = '{PINHEIROS}'")
certo, saida = sql(f"update public.academias set name = 'Academia Exemplo Pinheiros Nova' where id = '{PINHEIROS}'", **admin_jwt)
ok(certo, "o admin troca o nome da academia" + ("" if certo else ": " + saida))
mail = um(f"select assunto from public.emails_a_enviar where tipo = 'academia_nome_alterado' and para = 'ana{sufixo}@exemplo.com'")
ok(mail == "O GuiaTennis alterou o nome da Academia Exemplo Pinheiros Nova", "quem administra (com o e-mail confirmado) recebe o e-mail — " + str(mail))
ok(fila(f"tipo = 'academia_nome_alterado' and para = 'beto{sufixo}@exemplo.com'") == "0", "quem não confirmou o e-mail, não")
ok(f"de {nome_antes} para Academia Exemplo Pinheiros Nova" in (um(f"select replace(texto, E'\\n', ' ') from public.emails_a_enviar where tipo = 'academia_nome_alterado' and para = 'ana{sufixo}@exemplo.com'") or ""), "com o nome de antes e o novo")
sql("truncate public.emails_a_enviar")
sql(f"update public.academias set name = '{nome_antes}' where id = '{PINHEIROS}'")
ok(fila("tipo = 'academia_nome_alterado'") == "0", "quem não é o admin (a academia, o banco) trocando o nome não manda o e-mail")
sql("truncate public.emails_a_enviar")

# 40. Avaliação editada e resposta editada (regra 167) -----------------------------
print("\n# Avaliação editada")
sql("truncate public.emails_a_enviar")
ed_email = f"ed{sufixo}@exemplo.com"
ed = jogador("Edu Editor", ed_email)
certo, saida = sql(f"insert into public.avaliacoes (academia_id, stars, comment) values ('{PINHEIROS}', 3, 'Primeira versão do Edu')", papel="authenticated", user=ed, email=ed_email)
ok(certo, "o jogador avalia" + ("" if certo else ": " + saida))
rev_ed = um("select id from public.avaliacoes where comment = 'Primeira versão do Edu'")
criada = um(f"select created_at from public.avaliacoes where id = '{rev_ed}'")
ok(um("select academia_id || '|' || stars || '|' || comment || '|' || (editada_em is null) from public.minhas_avaliacoes()", papel="authenticated", user=ed) == f"{PINHEIROS}|3|Primeira versão do Edu|true",
   "minhas_avaliacoes() devolve a avaliação da conta, sem \"editada\"")
ok(um("select count(*) from public.minhas_avaliacoes()", papel="authenticated", user=carla) == "1", "cada conta vê só as dela (a Carla tem a dela)")
certo, saida = sql("select count(*) from public.minhas_avaliacoes()", papel="anon")
ok(not certo, "o visitante não chama minhas_avaliacoes()")
ok(um(f"select editada_em is null from public.avaliacoes where id = '{rev_ed}'", papel="anon") == "t", "o visitante lê a coluna editada_em")
EDITAR = "select stars || '|' || comment || '|' || (editada_em is not null) from public.editar_minha_avaliacao('{id}', {n}, '{t}')"
certo, saida = sql(EDITAR.format(id=rev_ed, n=1, t="Da Carla"), papel="authenticated", user=carla)
ok(not certo and "não é da sua conta" in saida, "outra conta não edita a avaliação")
certo, saida = sql(EDITAR.format(id=rev_ed, n=1, t="Do visitante"), papel="anon")
ok(not certo, "o visitante não edita")
certo, saida = sql(f"update public.avaliacoes set stars = 1 where id = '{rev_ed}'", papel="authenticated", user=ed)
ok(um(f"select stars from public.avaliacoes where id = '{rev_ed}'") == "3", "mudar a linha direto não passa (só pela função)")
ok(um(EDITAR.format(id=rev_ed, n=3, t="  Primeira versão do Edu  "), papel="authenticated", user=ed) == "3|Primeira versão do Edu|false",
   "salvar sem mudar nada não marca \"editada\"")
ok(fila("tipo = 'avaliacao_editada'") == "0", "e não manda e-mail")
certo, saida = sql(EDITAR.format(id=rev_ed, n=0, t="x"), papel="authenticated", user=ed)
ok(not certo and "1 a 5" in saida, "sem estrela, não salva")
certo, saida = sql(EDITAR.format(id=rev_ed, n=4, t="x" * 2001), papel="authenticated", user=ed)
ok(not certo and "2.000" in saida, "texto acima de 2.000 letras, não salva")
ok(um(EDITAR.format(id=rev_ed, n=5, t="Segunda versão: <b>melhorou</b> & muito"), papel="authenticated", user=ed) == "5|Segunda versão: <b>melhorou</b> & muito|true",
   "o autor muda a nota e o texto, e fica \"editada\"")
ok(um(f"select created_at = '{criada}'::timestamptz and user_id = '{ed}' and nome_autor = 'Edu Editor' from public.avaliacoes where id = '{rev_ed}'") == "t",
   "a data, a conta e o nome continuam os mesmos")
mail = um(f"select assunto from public.emails_a_enviar where tipo = 'avaliacao_editada' and para = 'ana{sufixo}@exemplo.com'")
ok(mail == "Academia Exemplo Pinheiros: uma avaliação foi editada (5 de 5)", "quem administra a academia recebe o e-mail — " + str(mail))
ok(fila(f"tipo = 'avaliacao_editada' and para = 'beto{sufixo}@exemplo.com'") == "0", "quem não confirmou o e-mail, não")
texto = um(f"select replace(texto, E'\\n', ' ') from public.emails_a_enviar where tipo = 'avaliacao_editada'") or ""
ok("Edu Editor editou a avaliação" in texto and "★★★★★ (5 de 5) (antes, 3 de 5)" in texto and "Segunda versão" in texto and "aparece como editada" in texto,
   "o e-mail diz quem editou, a nota nova, a de antes e o texto — " + texto[:100])
html = um("select html from public.emails_a_enviar where tipo = 'avaliacao_editada'") or ""
ok("&lt;b&gt;melhorou&lt;/b&gt; &amp; muito" in html and "<b>melhorou" not in html, "o texto vai escapado no HTML")
ok("Responder à avaliação" in html and "utm_source=Email-avaliacao-editada" in html, "sem resposta, o botão é \"Responder à avaliação\"")
antes = fila("tipo = 'avaliacao_editada'")
um(EDITAR.format(id=rev_ed, n=4, t="Terceira versão"), papel="authenticated", user=ed)
ok(um(f"select stars || '|' || comment from public.avaliacoes where id = '{rev_ed}'") == "4|Terceira versão" and fila("tipo = 'avaliacao_editada'") == antes,
   "editar de novo no mesmo dia muda a avaliação, sem outro e-mail")
sql(f"update public.jogadores set nome = 'Edu Editor Silva' where user_id = '{ed}'", papel="authenticated", user=ed)
editada = um(f"select editada_em from public.avaliacoes where id = '{rev_ed}'")
sql("truncate public.emails_a_enviar")
sql(f"update public.jogadores set nome = 'Edu Editor' where user_id = '{ed}'", papel="authenticated", user=ed)
ok(um(f"select editada_em = '{editada}'::timestamptz from public.avaliacoes where id = '{rev_ed}'") == "t" and fila("tipo = 'avaliacao_editada'") == "0",
   "trocar o nome da conta não marca a avaliação como editada")

print("\n# Resposta da academia editada")
certo, saida = sql(f"insert into public.respostas (avaliacao_id, texto) values ('{rev_ed}', 'Obrigado, Edu!')", papel="authenticated", user=dono, email=f"ana{sufixo}@exemplo.com")
ok(certo, "a academia responde" + ("" if certo else ": " + saida))
RESP = f"select '[' || texto || ']' || (editada_em is not null) from public.respostas where avaliacao_id = '{rev_ed}'"
ok(um(RESP, papel="anon") == "[Obrigado, Edu!]false", "a resposta nova, sem \"editada\" (o visitante lê editada_em)")
certo, saida = sql(f"insert into public.respostas (avaliacao_id, texto) values ('{rev_ed}', 'Outra resposta')", papel="authenticated", user=dono, email=f"ana{sufixo}@exemplo.com")
ok(not certo, "uma resposta por avaliação")
sql(f"update public.respostas set texto = ' Obrigado, Edu! ' where avaliacao_id = '{rev_ed}'", papel="authenticated", user=dono, email=f"ana{sufixo}@exemplo.com")
ok(um(RESP) == "[ Obrigado, Edu! ]false", "salvar o mesmo texto não marca \"editada\"")
sql(f"update public.respostas set texto = 'Obrigado, Edu! Volte sempre.' where avaliacao_id = '{rev_ed}'", papel="authenticated", user=dono, email=f"ana{sufixo}@exemplo.com")
ok(um(RESP) == "[Obrigado, Edu! Volte sempre.]true", "mudar o texto marca \"editada\"")
certo, saida = sql(f"update public.respostas set editada_em = null where avaliacao_id = '{rev_ed}'", papel="authenticated", user=dono, email=f"ana{sufixo}@exemplo.com")
ok(not certo and um(RESP) == "[Obrigado, Edu! Volte sempre.]true", "a academia não apaga a marca")
sql("truncate public.emails_a_enviar")
um(EDITAR.format(id=rev_ed, n=2, t="Quarta versão"), papel="authenticated", user=ed)
html = um("select html from public.emails_a_enviar where tipo = 'avaliacao_editada'") or ""
ok("A resposta da academia continua embaixo dela" in html and "Ver a avaliação" in html and "(antes, 4 de 5)" in html,
   "respondida, o e-mail lembra que a resposta continua e o botão é \"Ver a avaliação\"")

print("\n# Quem não edita")
sid5 = um(f"select public.suspender_nome_admin('{ed}', 'Nome a revisar')", **admin_jwt)
certo, saida = sql(EDITAR.format(id=rev_ed, n=5, t="Com o nome suspenso"), papel="authenticated", user=ed)
ok(not certo and "nome está suspenso" in saida, "com o nome suspenso, não edita")
sql(f"select public.cancelar_suspensao_admin('{sid5}')", **admin_jwt)
sql(f"set local session_replication_role = replica; insert into public.avaliacoes (academia_id, stars, comment, nome_autor, contato_autor, user_id) values ('{PINHEIROS}', 5, 'Antes de administrar', 'Ana Dona', 'ana{sufixo}@exemplo.com', '{dono}')")
rev_ana = um("select id from public.avaliacoes where comment = 'Antes de administrar'")
certo, saida = sql(EDITAR.format(id=rev_ana, n=5, t="Agora administro"), papel="authenticated", user=dono)
ok(not certo and "administra essa academia" in saida, "quem passou a administrar a academia não edita a avaliação dela")
sql(f"delete from public.avaliacoes where id = '{rev_ana}'")
sql(f"set local session_replication_role = replica; update public.respostas set texto = 'Antiga editada', created_at = now() - interval '2 days', updated_at = now() - interval '1 day', editada_em = null where avaliacao_id = '{rev_ed}'")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261028120000_avaliacao_editada.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
ok(um(RESP) == "[Antiga editada]true", "as respostas que o site já mostrava como editadas continuam editadas")
sql("truncate public.emails_a_enviar")

# Os textos das promoções curtos (regras 176 a 178, SQL 20261029170000): o
# título até 30 letras; os detalhes da ficha até 150; a mensagem do e-mail do
# leilão até 300. A tabela segue com o teto antigo (60 e 280).
print("\n# Textos das promoções")
sql(f"delete from public.promocoes where academia_id = '{PINHEIROS}'; delete from public.lances where academia_id = '{PINHEIROS}';"
    f"update public.academias set plano = 'premium', status = 'published', pausada = false, envios_de_aviso = 100 where id = '{PINHEIROS}'")
# O banco tira os espaços das pontas: cada texto termina com ponto.
t30 = ("Primeira aula grátis para iniciantes " * 2)[:29] + "."
d150 = ("Para quem nunca fez aula aqui, de segunda a sexta até 17h. " * 3)[:149] + "."
certo, saida = salvar(t30, detalhes=d150)
ok(certo, "a promoção da ficha aceita o título com 30 letras e os detalhes com 150" + ("" if certo else ": " + saida[-160:]))
pid = json.loads(saida.splitlines()[-1]).get("id") if certo else None
certo, saida = salvar(t30 + "x", pid=f"'{pid}'", detalhes=d150, semanas=0)
ok(not certo and "até 30 letras" in saida, "o título com 31 letras não passa e diz o limite")
certo, saida = salvar(t30, pid=f"'{pid}'", detalhes=d150 + "x", semanas=0)
ok(not certo and "até 150 letras" in saida, "os detalhes com 151 letras não passam e dizem o limite")
ok(um("select pg_get_constraintdef(oid) from pg_constraint where conname = 'promocoes_texto_ok'").count("280") == 1, "a tabela segue com o teto antigo (as promoções já publicadas continuam)")
m300 = ("Para quem nunca fez aula aqui, de segunda a sexta até as 17h. " * 5)[:299] + "."
certo, saida = sql(f"select public.dar_lance('{PINHEIROS}', '{t30}', '{m300}', 30)::text", papel="authenticated", user=la)
ok(certo and um(f"select char_length(titulo) || '|' || char_length(mensagem) from public.lances where academia_id = '{PINHEIROS}'") == "30|300", "o lance aceita o título com 30 letras e a mensagem com 300" + ("" if certo else ": " + saida[-160:]))
certo, saida = lance(la, PINHEIROS, 30, m300 + "x")
ok(not certo and "10 a 300" in saida, "a mensagem com 301 letras não passa e diz o limite")
certo, saida = sql(f"select public.dar_lance('{PINHEIROS}', '{t30}x', '{m300}', 30)::text", papel="authenticated", user=la)
ok(not certo and "até 30 letras" in saida, "no lance, o título com 31 letras também não passa")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261029170000_textos_curtos_das_promocoes.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
sql(f"delete from public.promocoes where academia_id = '{PINHEIROS}'; delete from public.lances where academia_id = '{PINHEIROS}'")

# As funções de cada pessoa, mais de um responsável principal e o e-mail de
# cada compra (regra 180, SQL 20261029190000).
print("\n# Funções da equipe e responsáveis principais")
# A seção dos textos das promoções rodou de novo o SQL 20261029170000, que
# veio antes: o deste pedido volta a valer.
subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261029190000_funcoes_e_pagamentos.sql"], capture_output=True, text=True)
F = um("insert into public.academias (name, bairro, cidade, status, plano, envios_de_aviso, phone) values "
       "('Academia Funções', 'Pinheiros', 'São Paulo', 'published', 'premium', 50, '11966660000') returning id")
p1 = parceiro("Paula Principal", f"paulafuncoes{sufixo}@exemplo.com", F)
e1 = parceiro("Edu Equipe", f"edufuncoes{sufixo}@exemplo.com", F, "equipe")
FUNCOES = lambda uid: um(f"select papel || '|' || array_to_string(funcoes, ',') from public.academia_vinculos where user_id = '{uid}' and academia_id = '{F}'")
ok(FUNCOES(e1) == "equipe|ficha,avaliacoes,promocoes", "quem entra na equipe começa com ficha, avaliações e promoções, sem pagamentos — " + str(FUNCOES(e1)))
certo, saida = sql(f"select public.criar_compra_de_creditos('{F}', 50, 'pix')", papel="authenticated", user=e1)
ok(not certo and '"Pagamentos" não está liberado' in saida and "responsável principal" in saida, "sem Pagamentos, a equipe não compra créditos e o banco diz com quem falar")
certo, saida = sql(f"select array_to_string(public.mudar_funcoes_da_pessoa('{e1}', array['pagamentos', 'ficha', 'pagamentos', 'x']), ',')", papel="authenticated", user=p1)
ok(certo and saida.splitlines()[-1] == "ficha,pagamentos", "o principal escolhe as funções: na ordem, sem repetir e só as que existem — " + saida[-80:])
certo, saida = sql(f"select public.mudar_funcoes_da_pessoa('{e1}', array['ficha'])", papel="authenticated", user=e1)
ok(not certo and "Só o responsável principal" in saida, "a equipe não muda as funções")
certo, saida = sql(f"select public.mudar_funcoes_da_pessoa('{p1}', array['ficha'])", papel="authenticated", user=p1)
ok(not certo and "pode tudo" in saida, "o responsável principal não tem funções para escolher")
compra = um(f"select public.criar_compra_de_creditos('{F}', 50, 'pix')", papel="authenticated", user=e1)
ok(bool(compra), "com Pagamentos liberado, a equipe compra créditos")
certo, saida = sql(f"select public.salvar_promocao('{F}', null, 'Aula grátis', 'Só hoje.', 1)::text", papel="authenticated", user=e1)
ok(not certo and '"Promoções e leilão" não está liberado' in saida, "sem Promoções e leilão, não publica promoção — " + saida[-160:])
certo, saida = sql(f"select public.dar_lance('{F}', 'Aula grátis', 'Para quem nunca fez aula aqui.', 20)::text", papel="authenticated", user=e1)
ok(not certo and "Promoções e leilão" in saida, "nem dá lance")
sql(f"update public.academias set instagram = 'pela_equipe' where id = '{F}'", papel="authenticated", user=e1)
ok(um(f"select coalesce(instagram, '') from public.academias where id = '{F}'") == "pela_equipe", "com Editar a ficha, a equipe muda a ficha")
sql(f"select public.mudar_funcoes_da_pessoa('{e1}', array['pagamentos'])", papel="authenticated", user=p1)
sql(f"update public.academias set instagram = 'sem_permissao' where id = '{F}'", papel="authenticated", user=e1)
ok(um(f"select coalesce(instagram, '') from public.academias where id = '{F}'") == "pela_equipe", "sem Editar a ficha, a ficha não muda")
rev_f = um(f"set local session_replication_role = replica; insert into public.avaliacoes (academia_id, stars, comment, nome_autor) values ('{F}', 4, 'Boa academia', 'Gil') returning id")
certo, saida = sql(f"insert into public.respostas (avaliacao_id, texto) values ('{rev_f}', 'Obrigado!')", papel="authenticated", user=e1)
ok(not certo, "sem Responder avaliações, a equipe não responde")
certo, saida = sql(f"select public.pedir_analise_da_avaliacao('{rev_f}', 'falsa', null)", papel="authenticated", user=e1)
ok(not certo and "Responder avaliações" in saida, "nem pede análise")
sql(f"select public.mudar_funcoes_da_pessoa('{e1}', array['avaliacoes', 'pagamentos'])", papel="authenticated", user=p1)
certo, saida = sql(f"insert into public.respostas (avaliacao_id, texto) values ('{rev_f}', 'Obrigado!')", papel="authenticated", user=e1)
ok(certo, "com Responder avaliações, responde" + ("" if certo else ": " + saida[-120:]))
pessoas = um("select string_agg(nome || ':' || papel || ':' || array_to_string(funcoes, ','), ' | ' order by nome) from public.pessoas_da_minha_academia()", papel="authenticated", user=p1)
ok(pessoas == "Edu Equipe:equipe:avaliacoes,pagamentos | Paula Principal:principal:ficha,avaliacoes,promocoes", "a lista de pessoas traz as funções — " + str(pessoas))
conta = um("select papel || '|' || array_to_string(funcoes, ',') from public.academias_da_minha_conta()", papel="authenticated", user=e1)
ok(conta == "equipe|avaliacoes,pagamentos", "e as academias da conta também — " + str(conta))

sql("truncate public.emails_a_enviar")
certo, saida = sql(f"select public.tornar_principal('{e1}')", papel="authenticated", user=e1)
ok(not certo and "Só o responsável principal" in saida, "a equipe não torna ninguém principal")
certo, saida = sql(f"select public.tornar_principal('{e1}')", papel="authenticated", user=p1)
ok(certo and FUNCOES(e1).startswith("principal|") and um(f"select papel from public.academia_acessos where user_id = '{e1}'") == "principal",
   "o principal torna alguém da equipe responsável principal — " + str(FUNCOES(e1)))
avisos = um("select string_agg(para || ':' || assunto, ' | ' order by para) from public.emails_a_enviar where tipo = 'principal_novo'")
ok(avisos == f"edufuncoes{sufixo}@exemplo.com:Você é responsável principal da Academia Funções | paulafuncoes{sufixo}@exemplo.com:Edu Equipe é responsável principal da Academia Funções",
   "os dois responsáveis principais recebem o e-mail — " + str(avisos))
certo, saida = sql(f"select public.tornar_principal('{e1}')", papel="authenticated", user=p1)
ok(not certo and "já é responsável principal" in saida, "quem já é principal não vira de novo")
certo, saida = sql(f"select public.remover_pessoa('{p1}')", papel="authenticated", user=e1)
ok(not certo and "só o GuiaTennis remove" in saida, "um principal não tira o outro: só o GuiaTennis")
certo, saida = sql("select public.deixar_de_ser_principal()", papel="authenticated", user=p1)
ok(certo and FUNCOES(p1) == "equipe|ficha,avaliacoes,promocoes,pagamentos", "o principal volta para a equipe, com todas as funções — " + str(FUNCOES(p1)))
certo, saida = sql("select public.deixar_de_ser_principal()", papel="authenticated", user=e1)
ok(not certo and "precisa de um responsável principal" in saida, "o último responsável principal não deixa de ser")

sql("truncate public.emails_a_enviar")
ok(um(f"select public.confirmar_compra('{compra}', 'mp-funcoes', 50, 'approved')") == "paga", "a compra é paga")
email = um("select para || '|' || assunto || '|' || replace(texto, E'\n', ' ') from public.emails_a_enviar where tipo = 'compra_paga'") or ""
ok(email.startswith(f"edufuncoes{sufixo}@exemplo.com|Compra na Academia Funções: R$ 50|Você comprou créditos de promoções para a Academia Funções: R$ 50, com Pix.")
   and um("select count(*) from public.emails_a_enviar where tipo = 'compra_paga'") == "1",
   "a compra paga vai por e-mail ao responsável principal (agora só o Edu) — " + email[:160])
um(f"select public.confirmar_compra('{compra}', 'mp-funcoes', 50, 'approved')")
ok(um("select count(*) from public.emails_a_enviar where tipo = 'compra_paga'") == "1", "confirmar de novo não repete o e-mail")
lista = json.loads(um(f"select public.minhas_compras('{F}')::text", papel="authenticated", user=p1) or "[]")
ok(lista and lista[0].get("quem") == "Edu Equipe" and lista[0].get("situacao") == "paga", "em Pagamentos, a compra mostra quem comprou — " + str(lista[:1]))
sql(f"select public.mudar_funcoes_da_pessoa('{p1}', array['ficha'])", papel="authenticated", user=e1)
ok(um(f"select public.minhas_compras('{F}')::text", papel="authenticated", user=p1) in (None, "", "null"), "sem Pagamentos, não vê as compras")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261029190000_funcoes_e_pagamentos.sql"], capture_output=True, text=True)
ok(r.returncode == 0 and FUNCOES(p1) == "equipe|ficha", "a migração roda de novo sem erro e sem mexer nas funções" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
sql("truncate public.emails_a_enviar")

# Acompanhamento depois de chamar a academia (regra 193) ---------------------
print("\n# Acompanhamento depois de chamar a academia")
sql("truncate public.emails_a_enviar")


def as_hora(h, dias=0):
    """Um horário de Brasília, hoje + dias, como timestamptz."""
    return f"((((now() at time zone 'America/Sao_Paulo')::date + {dias}) + time '{h}') at time zone 'America/Sao_Paulo')"


NOME_P = um(f"select name from public.academias where id = '{PINHEIROS}'")
rui = jogador("Rui Raquete", f"rui{sufixo}@exemplo.com")
sil = jogador("Sil Semconf", f"sil{sufixo}@exemplo.com", confirmado=False)
vera = jogador("Vera Dona", f"vera{sufixo}@exemplo.com")
sql(f"insert into public.academia_vinculos (user_id, academia_id, papel) values ('{vera}', '{MOEMA}', 'principal') on conflict do nothing")
a1 = um(f"select public.registrar_chamada('{PINHEIROS}')", papel="authenticated", user=rui)
ok(bool(a1) and len(a1) == 36, "a conta com o e-mail confirmado chama a academia: o acompanhamento começa — " + str(a1))
ok(um(f"select public.registrar_chamada('{PINHEIROS}')", papel="authenticated", user=rui) == a1, "chamar de novo na mesma semana não abre outro")
ok(um(f"select public.registrar_chamada('{PINHEIROS}')", papel="authenticated", user=sil) == "", "conta sem o e-mail confirmado fica de fora")
ok(um(f"select public.registrar_chamada('{MOEMA}')", papel="authenticated", user=vera) == "", "quem administra a academia fica de fora")
ok(um(f"select public.registrar_chamada('{MOEMA}')", papel="authenticated", user=rui, email=ADMIN) == "", "o admin fica de fora")
ok(um(f"select public.registrar_chamada('{PINHEIROS}')", papel="anon") in ("", None), "sem conta, nada")
chave = um(f"select chave from public.acompanhamentos where id = '{a1}'")
# Regra 297: duas horas depois da chamada, das 9h às 21h (banco de verdade).
sql("update public.emails_configuracao set site = 'https://guiatennis.com.br'")
sql(f"update public.acompanhamentos set criado_em = {as_hora('19:30', -1)} where id = '{a1}'")
um(f"select public.rodar_acompanhamentos({as_hora('20:30', -1)})")
ok(fila("tipo = 'acompanhamento'") == "0", "menos de duas horas depois da chamada, a pergunta espera")
um(f"select public.rodar_acompanhamentos({as_hora('21:40', -1)})")
ok(fila("tipo = 'acompanhamento'") == "0", "duas horas depois, mas depois das 21h: espera")
um(f"select public.rodar_acompanhamentos({as_hora('08:50')})")
ok(fila("tipo = 'acompanhamento'") == "0", "antes das 9h, espera")
um(f"select public.rodar_acompanhamentos({as_hora('09:00')})")
email = um("select assunto || '|' || replace(html, E'\\n', ' ') from public.emails_a_enviar where tipo = 'acompanhamento'") or ""
ok(email.startswith(f"Você marcou na {NOME_P}?|") and f"?marquei={chave}&amp;r=aula" in email and f"?marquei={chave}&amp;r=locacao" in email
   and f"?marquei={chave}&amp;r=nao" in email and "aviso=acompanhamento" in email and "Ainda não" in email,
   "às 9h do dia seguinte, o e-mail \"Você marcou na …?\" com aula, locação, ainda não e o link para parar — " + email[:120])
ok("Receba como chegar duas horas antes" in email and email.count("Você marcou na") == 1,
   "\"Você marcou na …?\" só no assunto; o título do e-mail é outro (o aviso do celular não repete a frase)")
um(f"select public.rodar_acompanhamentos({as_hora('15:00')})")
ok(fila("tipo = 'acompanhamento'") == "1", "a pergunta sai uma vez só")
sql("update public.emails_configuracao set site = 'https://deploy-preview-5--exemplo.netlify.app'")
info = um(f"select academia || '|' || status from public.acompanhamento_por_chave('{chave}')", papel="anon")
ok(info == f"{NOME_P}|aguardando", "o link do e-mail mostra a academia, sem entrar na conta — " + str(info))
certo, saida = sql(f"select public.responder_acompanhamento('{chave}', 'aula', (now() at time zone 'America/Sao_Paulo')::date + 1, '25:00')", papel="anon")
ok(not certo and "dia e a hora" in saida, "hora que não existe não passa")
certo, saida = sql(f"select public.responder_acompanhamento('{chave}', 'aula', (now() at time zone 'America/Sao_Paulo')::date - 2, '18:30')", papel="anon")
ok(not certo and "já passou" in saida, "horário que já passou não passa")
certo, saida = sql(f"select public.responder_acompanhamento('{chave}', 'aula', (now() at time zone 'America/Sao_Paulo')::date + 1, '18:30', '{{}}', '11988887777', false)", papel="anon")
ok(not certo and "aceita receber" in saida, "WhatsApp sem o aceite não é guardado")
inst = json.dumps({"endereco": "Rua A, 1 - Pinheiros", "chegada": "Portão azul <b>ao lado</b> da padaria.", "estacionamento": "Na rua, livre.", "cancelamento": "Desmarcando até 24h antes, tem reposição.", "outro": "x"})
r = um(f"select public.responder_acompanhamento('{chave}', 'aula', (now() at time zone 'America/Sao_Paulo')::date + 1, '18:30', '{inst}'::jsonb, '(11) 98888-7777', true)", papel="anon")
ok(r == "marcou", "\"Marquei aula\" com o dia, a hora e o WhatsApp com o aceite — " + str(r))
ok(um(f"select tipo || '|' || to_char(quando at time zone 'America/Sao_Paulo', 'HH24:MI') || '|' || (instrucoes ? 'outro')::text from public.acompanhamentos where id = '{a1}'") == "aula|18:30|false",
   "guarda aula, a hora de Brasília e só as instruções conhecidas")
ok(um(f"select whatsapp || '|' || (whatsapp_aceite_em is not null)::text from public.jogadores where user_id = '{rui}'") == "11988887777|true", "o WhatsApp opcional fica na conta, com a hora do aceite")
sql("truncate public.emails_a_enviar")
um(f"select public.rodar_acompanhamentos({as_hora('16:00', 1)})")
ok(fila("tipo = 'acompanhamento'") == "0", "mais de duas horas antes, o lembrete espera")
um(f"select public.rodar_acompanhamentos({as_hora('16:35', 1)})")
lembrete = um("select assunto || '|' || replace(html, E'\\n', ' ') from public.emails_a_enviar where tipo = 'acompanhamento'") or ""
ok(lembrete.startswith(f"Aula hoje às 18h30: {NOME_P}|") and "Rua A, 1 - Pinheiros" in lembrete and "Na chegada:" in lembrete and "&lt;b&gt;ao lado&lt;/b&gt;" in lembrete
   and "Estacionamento:</strong> Na rua, livre." in lembrete and "Cancelamento e reposição:</strong> Desmarcando até 24h antes" in lembrete
   and "google.com/maps/dir/?api=1&amp;destination=" in lembrete and "Como chegar" in lembrete and f"marquei={chave}&amp;r=cancelar" in lembrete,
   "duas horas antes, o lembrete: endereço, chegada, estacionamento, cancelamento e reposição, \"Como chegar\" e \"Tirar o lembrete\" (o texto vai escapado) — " + lembrete[:110])
um(f"select public.rodar_acompanhamentos({as_hora('17:00', 1)})")
ok(fila("tipo = 'acompanhamento'") == "1", "o lembrete sai uma vez só")
sql("truncate public.emails_a_enviar")
um(f"select public.rodar_acompanhamentos({as_hora('22:30', 1)})")
ok(fila("tipo = 'acompanhamento'") == "0", "à noite, o \"Como foi?\" espera")
um(f"select public.rodar_acompanhamentos({as_hora('10:30', 2)})")
comofoi = um("select assunto || '|' || replace(html, E'\\n', ' ') from public.emails_a_enviar where tipo = 'acompanhamento'") or ""
ok(comofoi.startswith(f"Como foi na {NOME_P}?|") and "#avaliacoes" in comofoi and "Avaliar a academia" in comofoi, "no dia seguinte, \"Como foi?\" com o convite para avaliar — " + comofoi[:80])
# Quem já avaliou não recebe o "Como foi?".
a2 = um(f"select public.registrar_chamada('{MOEMA}')", papel="authenticated", user=carla)
c2 = um(f"select chave from public.acompanhamentos where id = '{a2}'")
sql(f"update public.acompanhamentos set status = 'marcou', tipo = 'locacao', quando = {as_hora('08:00', 1)} where id = '{a2}'")
sql(f"insert into public.avaliacoes (academia_id, stars) values ('{MOEMA}', 5)", papel="authenticated", user=carla)
sql("truncate public.emails_a_enviar")
um(f"select public.rodar_acompanhamentos({as_hora('14:00', 1)})")
ok(a2 and um(f"select count(*) from public.avaliacoes where user_id = '{carla}' and academia_id = '{MOEMA}'") == "1" and fila(f"para = 'carla{sufixo}@exemplo.com'") == "0", "quem já avaliou a academia não recebe o \"Como foi?\"")
# "Não vou mais" tira o lembrete.
a3 = um(f"select public.registrar_chamada('{MOEMA}')", papel="authenticated", user=rui)
c3 = um(f"select chave from public.acompanhamentos where id = '{a3}'")
um(f"select public.responder_acompanhamento('{c3}', 'locacao', (now() at time zone 'America/Sao_Paulo')::date + 3, '09:00')", papel="anon")
ok(um(f"select public.responder_acompanhamento('{c3}', 'cancelar')", papel="anon") == "cancelado", "\"Tirar o lembrete\" cancela")
sql("truncate public.emails_a_enviar")
um(f"select public.rodar_acompanhamentos({as_hora('07:30', 3)})")
ok(fila("tipo = 'acompanhamento'") == "0", "cancelado, o lembrete não sai")
ok(um(f"select public.responder_acompanhamento('00000000-0000-4000-8000-0000000000ff', 'nao')", papel="anon") is None, "link que não existe não vale")
# A conta vê só os dela; o visitante não lê a tabela.
ok(um("select count(*) from public.acompanhamentos", papel="authenticated", user=rui) == "2", "a conta vê os próprios acompanhamentos")
ok(um("select count(*) from public.acompanhamentos", papel="authenticated", user=sil) == "0", "e não os dos outros")
certo, _ = sql("select count(*) from public.acompanhamentos", papel="anon")
ok(not certo, "o visitante não lê a tabela")
certo, _ = sql("select instrucoes from public.acompanhamentos", papel="authenticated", user=rui)
ok(not certo, "as instruções não saem pela leitura da tabela")
# O WhatsApp na conta.
ok(um("select public.salvar_whatsapp_do_jogador('(21) 3333-4444', true)", papel="authenticated", user=sil) == "2133334444", "na conta, o WhatsApp opcional com o aceite")
certo, saida = sql("select public.salvar_whatsapp_do_jogador('(21) 3333-4444', false)", papel="authenticated", user=sil)
ok(not certo and "aceita receber" in saida, "sem o aceite, não guarda")
certo, saida = sql("select public.salvar_whatsapp_do_jogador('123', true)", papel="authenticated", user=sil)
ok(not certo and "DDD" in saida, "número curto não passa")
ok(um("select public.salvar_whatsapp_do_jogador('', false)", papel="authenticated", user=sil) == "" and um(f"select coalesce(whatsapp, 'vazio') from public.jogadores where user_id = '{sil}'") == "vazio", "apagar o WhatsApp tira o número e o aceite")
# Parar pelo link.
tok = um(f"select token_avisos from public.jogadores where user_id = '{rui}'")
ok(um(f"select public.parar_avisos('{tok}', 'acompanhamento')", papel="anon") == "acompanhamento" and um(f"select acompanhamento::text from public.jogadores where user_id = '{rui}'") == "false", "\"Não quero mais esse acompanhamento\" desliga")
sql(f"delete from public.acompanhamentos where user_id = '{rui}'")
ok(um(f"select public.registrar_chamada('{PINHEIROS}')", papel="authenticated", user=rui) == "", "desligado, chamar não abre acompanhamento")
sql(f"update public.jogadores set acompanhamento = true where user_id = '{rui}'")
um(f"select public.parar_avisos('{tok}', 'todos')", papel="anon")
ok(um(f"select acompanhamento::text from public.jogadores where user_id = '{rui}'") == "false", "\"todos\" desliga também o acompanhamento")
# Nada fica depois de 60 dias.
sql(f"update public.acompanhamentos set criado_em = now() - interval '61 days' where id = '{a2}'")
um(f"select public.rodar_acompanhamentos({as_hora('12:00')})")
ok(um(f"select count(*) from public.acompanhamentos where id = '{a2}'") == "0", "depois de 60 dias, o acompanhamento é apagado")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261101120000_acompanhamento.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração do acompanhamento roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
sql("truncate public.emails_a_enviar")

# Avisos do Parceiros um por um (regra 201, 20261104120000_avisos_um_por_um) --
print("\nAvisos do Parceiros um por um")
ana = parceiro("Ana Avisos", f"anaavisos{sufixo}@exemplo.com")
def na_fila(tipo, para=None, n=[0]):
    n[0] += 1
    return um(f"select public.por_na_fila('um-por-um:{sufixo}:{n[0]}', '{tipo}', '{para or f'anaavisos{sufixo}@exemplo.com'}', 'a', '<p>a</p>', 'a')")
ok(um(f"select array_length(avisos_desligados, 1) is null from public.academia_acessos where user_id = '{ana}'") == "t", "conta nova começa com todos os avisos ligados")
ok(na_fila("resumo_do_mes") == "t" and na_fila("avaliacao") == "t", "ligados: o resumo e a avaliação entram na fila")
um("select public.mudar_aviso_dos_parceiros('resumo_do_mes', false)", papel="authenticated", user=ana)
ok(um(f"select array_to_string(avisos_desligados, ',') || ':' || avisos_por_email from public.academia_acessos where user_id = '{ana}'") == "resumo_do_mes:true", "desligar o resumo guarda só ele")
ok(na_fila("resumo_do_mes") == "f" and na_fila("resumo_do_mes", f"AnaAvisos{sufixo}@Exemplo.com ") == "f", "o resumo desligado não entra na fila (nem com o e-mail em outra caixa)")
ok(na_fila("avaliacao") == "t" and na_fila("avaliacao_editada") == "t" and na_fila("ficha_parada") == "t", "os outros avisos continuam")
ok(na_fila("pedido_para_sair_resposta") == "t" and na_fila("convite") == "t", "e-mail de serviço não depende dos avisos")
um("select public.mudar_aviso_dos_parceiros('resumo_do_mes', false)", papel="authenticated", user=ana)
ok(um(f"select array_to_string(avisos_desligados, ',') from public.academia_acessos where user_id = '{ana}'") == "resumo_do_mes", "desligar de novo não repete")
um("select public.mudar_aviso_dos_parceiros('avaliacoes', false)", papel="authenticated", user=ana)
ok(na_fila("avaliacao") == "f" and na_fila("avaliacao_editada") == "f", "\"Avaliação nova ou editada\" desliga as duas")
um("select public.mudar_aviso_dos_parceiros('resumo_do_mes', true)", papel="authenticated", user=ana)
ok(na_fila("resumo_do_mes") == "t" and na_fila("avaliacao") == "f", "ligar de novo volta só ele")
# Parado pelo link do e-mail: nada da academia; ligar um liga só ele.
sql(f"update public.academia_acessos set avisos_por_email = false where user_id = '{ana}'")
ok(na_fila("compra_paga") == "f" and na_fila("plano") == "f", "parado pelo link: nenhum aviso da academia")
um("select public.mudar_aviso_dos_parceiros('pagamentos', true)", papel="authenticated", user=ana)
ok(na_fila("compra_paga") == "t" and na_fila("plano") == "f" and na_fila("resumo_do_mes") == "f", "depois do link, ligar \"Compras pagas\" volta só ele")
# Um jogador com o mesmo tipo de e-mail não é afetado; quem não tem conta do Parceiros também não.
ok(na_fila("resumo_do_mes", f"outra{sufixo}@exemplo.com") == "t", "e-mail sem conta do Parceiros: sem filtro")
certo, saida = sql("select public.mudar_aviso_dos_parceiros('inventado', false)", papel="authenticated", user=ana)
ok(not certo and "desconhecido" in saida, "aviso inventado não passa")
certo, saida = sql("select public.mudar_aviso_dos_parceiros('plano', false)", papel="anon")
ok(not certo, "o visitante não muda os avisos")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261104120000_avisos_um_por_um.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração dos avisos um por um roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
sql("truncate public.emails_a_enviar")

# Os cliques da lista e do contato salvo (regras 209 e 210, 20261105130000_lista_e_contato_salvo)
print("\nLista no WhatsApp e contato salvo")
sql(f"delete from public.cliques where academia_id = '{PINHEIROS}'")
certo, _ = sql(f"insert into public.cliques (academia_id, tipo) values ('{PINHEIROS}', 'lista_whatsapp'), ('{PINHEIROS}', 'lista_whatsapp'), ('{PINHEIROS}', 'contato_salvo')", papel="anon")
ok(certo, "o visitante grava 'lista_whatsapp' e 'contato_salvo'")
certo, _ = sql(f"insert into public.cliques (academia_id, tipo) values ('{PINHEIROS}', 'inventado')", papel="anon")
ok(not certo, "tipo inventado continua barrado")
sql(f"update public.academias set plano = 'basico' where id = '{PINHEIROS}'")
num = json.loads(um("select public.numeros_da_academia(30)::text", papel="authenticated", user=dono) or "{}")
ok("guardaram" not in num, "Básico não vê quantos guardaram")
sql(f"update public.academias set plano = 'completo' where id = '{PINHEIROS}'")
num = json.loads(um("select public.numeros_da_academia(30)::text", papel="authenticated", user=dono) or "{}")
ok("guardaram" not in num and num.get("contatos") == 0 and num.get("trancado") is True, "Completo fica com o comum: sem quantos guardaram (regra 210) — " + json.dumps(num))
sql(f"update public.academias set plano = 'premium' where id = '{PINHEIROS}'")
num = json.loads(um("select public.numeros_da_academia(0)::text", papel="authenticated", user=dono) or "{}")
ok(num.get("guardaram") == {"lista": 2, "contato": 1} and "canais" in num, "Premium também, no período escolhido, com o resto dos números")
certo, _ = sql(f"select public.guardaram_da_academia('{PINHEIROS}', now() - interval '1 day')", papel="authenticated", user=dono)
ok(not certo, "a conta não chama a função de dentro direto")
sql(f"update public.academias set plano = 'completo' where id = '{PINHEIROS}'; delete from public.cliques where academia_id = '{PINHEIROS}';")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261105130000_lista_e_contato_salvo.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração da lista e do contato salvo roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))

r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261109120000_disputa_decidida_pelo_admin.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração da disputa decidida pelo admin roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261109130000_whatsapp_em_confirmacao_e_disputa_com_dois_codigos.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração do WhatsApp em confirmação e da disputa com dois códigos roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))

# Contestar o acesso de outra pessoa (regra 223, 20261109140000_contestar_acesso)
print("\n# Contestar o acesso de outra pessoa")
ca_ac = um(f"insert into public.academias (name, cidade, bairro, phone, status, source, confirmada) values ('Quadra Equipe {sufixo}', 'São Paulo', 'Lapa', '(11) 95555-0000', 'published', 'custom', true) returning id")
ca_dono = parceiro("Caio Contesta", f"caioca{sufixo}@exemplo.com", ca_ac)
ca_eq = parceiro("Ema Contestada", f"emaca{sufixo}@exemplo.com", ca_ac, "equipe")
ca_fora = parceiro("Fora Daqui", f"foraca{sufixo}@exemplo.com")
contas_completas(ca_dono, ca_eq, ca_fora)
ok(um(f"select count(*) from public.academia_vinculos where academia_id = '{ca_ac}'") == "2", "a academia tem o responsável e uma pessoa na equipe")
args = f"'{ca_ac}', '{ca_eq}', 'socio', 'Sou o dono', 'mais_2a', true, 'ex', 'Recepção', 'ficha', 'saiu', 'Ainda mexe na ficha.'"
certo, _ = sql(f"select public.contestar_acesso({args})", papel="authenticated", user=ca_fora)
ok(not certo, "quem não tem acesso à academia não contesta")
certo, saida = sql(f"select public.contestar_acesso('{ca_ac}', '{ca_dono}', 'socio', 'Sou o dono', 'mais_2a', true, 'ex', 'Recepção', 'ficha', 'saiu', null)", papel="authenticated", user=ca_dono)
ok(not certo and "próprio acesso" in saida, "ninguém contesta o próprio acesso")
certo, saida = sql(f"select public.contestar_acesso('{ca_ac}', '{ca_eq}', 'socio', '', 'mais_2a', true, 'ex', 'Recepção', 'ficha', 'saiu', null)", papel="authenticated", user=ca_dono)
ok(not certo and "quem você é na academia" in saida, "regra 225: primeiro quem contesta conta quem é, o que faz e há quanto tempo")
certo, saida = sql(f"select public.contestar_acesso('{ca_ac}', '{ca_eq}', 'socio', 'Sou o dono', 'mais_2a', true, 'funcionario', '', 'ficha', 'saiu', null)", papel="authenticated", user=ca_dono)
ok(not certo and "o que essa pessoa faz" in saida, "sabendo quem é, precisa dizer o que ela faz")
ok(resposta(f"select public.contestar_acesso({args})", papel="authenticated", user=ca_dono) == "enviada", "quem tem acesso contesta o acesso de outra pessoa")
ok(resposta(f"select public.contestar_acesso({args})", papel="authenticated", user=ca_dono) == "ja_enviada", "a mesma contestação não duplica")
ok(um("select count(*) from public.emails_a_enviar where tipo = 'acesso_contestado'") == "1", "o admin recebe o e-mail com as respostas")
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'acesso_em_verificacao' and para = 'emaca{sufixo}@exemplo.com'") == "1", "a pessoa contestada recebe o e-mail para responder")
ok(um("select position('Caio' in texto) = 0 from public.emails_a_enviar where tipo = 'acesso_em_verificacao'") == "t", "o e-mail não diz quem contestou")
ok(um("select count(*) from public.verificacoes_do_meu_acesso()", papel="authenticated", user=ca_eq) == "1", "a pessoa contestada vê a verificação")
certo, saida = sql(f"select public.responder_verificacao_de_acesso('{ca_ac}', 'funcionario', '', '6m_2a', null)", papel="authenticated", user=ca_eq)
ok(not certo and "quem você é na academia" in saida, "a resposta pede quem é, o que faz e há quanto tempo")
ok(um(f"select public.responder_verificacao_de_acesso('{ca_ac}', 'funcionario', 'Recepção', '6m_2a', 'Continuo aqui.')", papel="authenticated", user=ca_eq) == "respondida", "a pessoa contestada responde")
ok(um(f"select public.responder_verificacao_de_acesso('{ca_ac}', 'funcionario', 'Recepção', '6m_2a', null)", papel="authenticated", user=ca_fora) == "sem_verificacao", "quem não foi contestado não responde")
ok(um(f"select count(*) from public.academia_vinculos where user_id = '{ca_eq}' and academia_id = '{ca_ac}'") == "1", "nada muda na hora")
ok(um(f"select count(*) from public.minhas_contestacoes_de_acesso('{ca_ac}')", papel="authenticated", user=ca_dono) == "1", "quem contestou vê que está em verificação")
ok(um(f"select count(*) from public.minhas_contestacoes_de_acesso('{ca_ac}')", papel="authenticated", user=ca_eq) == "0", "a pessoa contestada não vê a contestação")
certo, _ = sql("select count(*) from public.contestacoes_de_acesso", papel="authenticated", user=ca_eq)
ok(not certo, "ninguém lê a tabela direto")
ok(um(f"select contestado_nome || '|' || contestou_nome || '|' || quem_e || '|' || motivo || '|' || o_que_faz from public.contestacoes_de_acesso_admin() where academia_id = '{ca_ac}'", **admin_jwt)
   == "Ema Contestada|Caio Contesta|ex|saiu|Recepção", "o admin vê os dois lados e as respostas")
ok(um(f"select contestou_quem_e || '|' || contestou_desde || '|' || suspeita || '|' || resposta_quem_e || '|' || resposta_o_que_faz from public.contestacoes_de_acesso_admin() where academia_id = '{ca_ac}'", **admin_jwt)
   == "socio|mais_2a|ficha|funcionario|Recepção", "o admin vê quem contestou, a suspeita e a resposta da pessoa contestada")
ca_id = um(f"select id from public.contestacoes_de_acesso where academia_id = '{ca_ac}'")
certo, _ = sql(f"select public.resolver_contestacao_de_acesso('{ca_id}', true)", papel="authenticated", user=ca_dono)
ok(not certo, "só o admin decide")
sql(f"select public.resolver_contestacao_de_acesso('{ca_id}', true)", **admin_jwt)
ok(um(f"select count(*) from public.academia_vinculos where user_id = '{ca_eq}' and academia_id = '{ca_ac}'") == "0"
   and um(f"select resolucao from public.contestacoes_de_acesso where id = '{ca_id}'") == "tirou", "tirar o acesso: a pessoa sai da academia")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261109150000_denunciar_conta.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração da denúncia de conta roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261109160000_contestar_acesso_questionario.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração do questionário da contestação roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))

print("\n# Dados para a nota fiscal (regra 231)")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261110120000_dados_para_a_nota.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração dos dados para a nota roda (de novo) sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
for doc, esperado, msg in [("11.222.333/0001-81", "11222333000181", "CNPJ com pontos e barra vale"),
                           ("11.222.333/0001-82", "", "CNPJ com o dígito errado não vale"),
                           ("12ABC34501DE35", "12ABC34501DE35", "CNPJ com letras (julho de 2026) vale"),
                           ("12abc34501de36", "", "CNPJ com letras e o dígito errado não vale"),
                           ("529.982.247-25", "52998224725", "CPF vale"),
                           ("111.111.111-11", "", "CPF de números repetidos não vale"),
                           ("123", "", "número curto não vale")]:
    ok(um(f"select coalesce(public.documento_valido('{doc}'), '')") == esperado, msg)
N = um("insert into public.academias (name, bairro, cidade, status, plano, phone) values "
       "('Academia Nota', 'Pinheiros', 'São Paulo', 'published', 'completo', '11955550000') returning id")
n_dono = parceiro("Nina Nota", f"ninanota{sufixo}@exemplo.com", N)
n_eq = parceiro("Ivo Equipe", f"ivonota{sufixo}@exemplo.com", N, "equipe")
n_fora = parceiro("Olga Fora", f"olganota{sufixo}@exemplo.com", MOEMA)
certo, saida = sql(f"select public.criar_compra_de_creditos('{N}', 50, 'pix')", papel="authenticated", user=n_dono)
ok(not certo and "dados para a nota fiscal" in saida, "sem os dados para a nota, a compra de créditos é recusada")
certo, saida = sql(f"select public.criar_compra_de_plano('{N}', 'premium', 'mensal', 'pix')", papel="authenticated", user=n_dono)
ok(not certo and ("dados para a nota fiscal" in saida or "sem preço" in saida), "e a de plano também — " + saida[-80:])
certo, saida = sql(f"select public.salvar_dados_para_nota('{N}', '11.222.333/0001-82', 'Academia Nota Ltda', 'fin@nota.com')", papel="authenticated", user=n_dono)
ok(not certo and "CNPJ ou o CPF" in saida, "CNPJ errado é recusado")
certo, saida = sql(f"select public.salvar_dados_para_nota('{N}', '11222333000181', ' ', 'fin@nota.com')", papel="authenticated", user=n_dono)
ok(not certo and "razão social" in saida, "sem a razão social é recusado")
certo, saida = sql(f"select public.salvar_dados_para_nota('{N}', '11222333000181', 'Academia Nota Ltda', 'fin@')", papel="authenticated", user=n_dono)
ok(not certo and "e-mail" in saida, "e-mail errado é recusado")
certo, saida = sql(f"select public.salvar_dados_para_nota('{N}', '11222333000181', 'Academia Nota Ltda', 'fin@nota.com')", papel="authenticated", user=n_fora)
ok(not certo and "não administra" in saida, "quem não administra a academia não grava")
certo, saida = sql(f"select public.salvar_dados_para_nota('{N}', '11222333000181', 'Academia Nota Ltda', 'fin@nota.com')", papel="authenticated", user=n_eq)
ok(not certo and '"Pagamentos" não está liberado' in saida, "a equipe sem Pagamentos não grava")
ok(um(f"select public.dados_para_nota_da_academia('{N}')::text", papel="authenticated", user=n_eq) == "", "nem lê")
ok(um(f"select public.salvar_dados_para_nota('{N}', '11.222.333/0001-81', '  Academia   Nota Ltda ', 'Fin@Nota.com')->>'documento'", papel="authenticated", user=n_dono) == "11222333000181",
   "o responsável grava: só os números, o nome sem espaços sobrando e o e-mail em minúsculas")
d = json.loads(um(f"select public.dados_para_nota_da_academia('{N}')::text", papel="authenticated", user=n_dono) or "{}")
ok(d.get("nome") == "Academia Nota Ltda" and d.get("email") == "fin@nota.com", "e lê os dados — " + str(d))
certo, _ = sql("select count(*) from public.dados_para_nota", papel="authenticated", user=n_dono)
ok(not certo, "ninguém lê a tabela direto")
compra = um(f"select public.criar_compra_de_creditos('{N}', 50, 'pix')", papel="authenticated", user=n_dono)
ok(um(f"select nota_documento || '|' || nota_nome || '|' || nota_email from public.compras_de_creditos where id = '{compra}'") == "11222333000181|Academia Nota Ltda|fin@nota.com",
   "a compra guarda uma cópia dos dados")
sql(f"select public.salvar_dados_para_nota('{N}', '529.982.247-25', 'Nina Nota', 'nina@nota.com')", papel="authenticated", user=n_dono)
ok(um(f"select nota_documento from public.compras_de_creditos where id = '{compra}'") == "11222333000181", "mudar os dados depois não muda a compra feita")
sql("truncate public.emails_a_enviar")
ok(um(f"select public.confirmar_compra('{compra}', 'mpn1', 50, 'approved')", papel="service_role") == "paga", "a compra é paga")
ok(um("select count(*) from public.emails_a_enviar where tipo = 'nota_a_emitir'") == "1", "o admin recebe o aviso da nota para emitir")
ok(um("select (position('11222333000181' in texto) > 0 and position('Academia Nota Ltda' in texto) > 0 and position('/admin/compras' in texto) > 0)::text from public.emails_a_enviar where tipo = 'nota_a_emitir'") == "true",
   "com o CNPJ, a razão social e o link para Compras e notas")
lista = json.loads(um("select public.compras_do_admin()::text", **admin_jwt) or "[]")
x = next((y for y in lista if y.get("id") == compra), {})
ok(x.get("nota_documento") == "11222333000181" and x.get("nota_email") == "fin@nota.com" and x.get("nota_emitida_em") is None, "o admin vê os dados para copiar — " + str(x)[:160])
certo, _ = sql(f"select public.marcar_nota_emitida('{compra}', true)", papel="authenticated", user=n_dono)
ok(not certo, "só o admin marca a nota")
ok(um(f"select public.marcar_nota_emitida('{compra}', true) is not null", **admin_jwt) == "t", "o admin marca \"Nota emitida\"")
ok(json.loads(um(f"select public.minhas_compras('{N}')::text", papel="authenticated", user=n_dono) or "[]")[0].get("nota_emitida_em") is not None, "a academia vê que a nota foi emitida")
ok(um(f"select public.marcar_nota_emitida('{compra}', false) is null", **admin_jwt) == "t", "e desmarca, se marcou errado")
sql(f"update public.compras_de_creditos set created_at = now() - interval '40 days', paga_em = now() - interval '40 days' where id = '{compra}'")
ok(any(y.get("id") == compra for y in json.loads(um("select public.compras_do_admin()::text", **admin_jwt) or "[]")), "paga e sem nota, continua na lista depois de 30 dias")
sql(f"update public.compras_de_creditos set nota_emitida_em = now() where id = '{compra}'")
ok(not any(y.get("id") == compra for y in json.loads(um("select public.compras_do_admin()::text", **admin_jwt) or "[]")), "com a nota emitida, sai da lista depois de 30 dias")
aberta = um(f"select public.criar_compra_de_creditos('{N}', 60, 'pix')", papel="authenticated", user=n_dono)
certo, saida = sql(f"select public.marcar_nota_emitida('{aberta}', true)", **admin_jwt)
ok(not certo and "Compra paga" in saida, "compra que não foi paga não tem nota")
sql("truncate public.emails_a_enviar")
ok(um(f"select public.simular_pagamento('{aberta}', 'aprovado')", papel="authenticated", user=n_dono) == "paga", "o pagamento de teste paga a compra")
ok(um("select assunto from public.emails_a_enviar where tipo = 'nota_a_emitir'").startswith("Teste: "), "a compra de teste também avisa o admin, com \"Teste:\" no assunto (para testar na prévia)")

print("\n# O comprador no pagamento (regra 232)")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261110130000_comprador_no_pagamento.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração do comprador no pagamento roda (de novo) sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
cob = json.loads(um(f"select public.compra_para_cobrar('{aberta}')::text", papel="service_role") or "{}")
ok(cob.get("nota_documento") == "52998224725" and cob.get("nota_nome") == "Nina Nota" and cob.get("nota_email") == "nina@nota.com" and cob.get("valor") == 60,
   "a função do Netlify lê o CPF ou CNPJ, o nome e o e-mail do comprador — " + str(cob)[:140])
certo, _ = sql(f"select public.compra_para_cobrar('{aberta}')", papel="authenticated", user=n_dono)
ok(not certo, "o site continua sem ler a compra para cobrar")

print("\n# A nota do GuiaTennis (regra 234)")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261110140000_nota_do_guiatennis.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração da nota do GuiaTennis roda (de novo) sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
sql("truncate public.avaliacoes_do_guia; truncate public.emails_a_enviar")
gj1 = jogador("Gabi Lima Souza", f"gabi{sufixo}@exemplo.com")
gj2 = jogador("Hugo Prado", f"hugo{sufixo}@exemplo.com")
gj3 = jogador("Iara Sem Conf", f"iara{sufixo}@exemplo.com", confirmado=False)
G = um("insert into public.academias (name, bairro, cidade, status, plano, phone) values ('Academia Nota Guia', 'Moema', 'São Paulo', 'published', 'completo', '11944440000') returning id")
gp = parceiro("Pedro Parceiro", f"pedroguia{sufixo}@exemplo.com", G)
certo, saida = sql("select public.avaliar_o_guia('jogador', 5, null, 'Ótimo', true, false, 'perfil')", papel="anon")
ok(not certo, "sem conta, não avalia")
certo, saida = sql("select public.avaliar_o_guia('jogador', 5, null, 'Ótimo', true, false, 'perfil')", papel="authenticated", user=gj3)
ok(not certo and "Confirme o seu e-mail" in saida, "sem o e-mail confirmado, não avalia")
certo, saida = sql("select public.avaliar_o_guia('jogador', 6, null, null, false, false, 'perfil')", papel="authenticated", user=gj1)
ok(not certo and "1 a 5" in saida, "nota fora de 1 a 5 é recusada")
certo, saida = sql(f"select public.avaliar_o_guia('parceiro', 5, null, null, false, false, 'painel', '{PINHEIROS}')", papel="authenticated", user=gp)
ok(not certo and "não administra" in saida, "parceiro só avalia pela academia que administra")
certo, saida = sql("select public.avaliar_o_guia('jogador', 5, null, null, false, false, 'perfil')", **admin_jwt)
ok(not certo and "admin" in saida, "o admin não avalia")
d = json.loads(um("select public.avaliar_o_guia('jogador', 5, array['achar_perto','precos','achar_perto','X!'], '  Achei   quadra perto de casa  ', true, true, 'perfil')::text", papel="authenticated", user=gj1) or "{}")
ok(d.get("nota") == 5 and d.get("nome_publico") == "Gabi L." and d.get("comentario") == "Achei quadra perto de casa" and sorted(d.get("pontos") or []) == ["achar_perto", "precos"] and d.get("quer_contato") is False and "user_id" not in d,
   "jogador avalia: \"Gabi L.\", texto limpo, pontos válidos sem repetir e sem pedir contato com nota alta — " + str(d)[:160])
ok(um("select count(*) from public.emails_a_enviar where tipo = 'avaliacao_do_guia'") == "1" and "/admin/nota" in (um("select texto from public.emails_a_enviar where tipo = 'avaliacao_do_guia'") or ""),
   "o admin recebe o aviso, com o link para Nota do GuiaTennis")
sql("select public.avaliar_o_guia('jogador', 2, array['mais_academias'], 'Faltam academias no meu bairro', false, true, 'perfil')", papel="authenticated", user=gj2)
d2 = json.loads(um("select public.minha_avaliacao_do_guia('jogador')::text", papel="authenticated", user=gj2) or "{}")
ok(d2.get("nota") == 2 and d2.get("quer_contato") is True and d2.get("pode_mostrar") is False, "nota baixa pode pedir contato; a pessoa lê a própria avaliação")
sql(f"select public.avaliar_o_guia('parceiro', 4, array['contatos'], 'Chegaram alunos novos', true, false, 'painel', '{G}')", papel="authenticated", user=gp)
n = json.loads(um("select public.nota_do_guia()::text", **admin_jwt) or "{}")
ok(n.get("jogador", {}).get("total") == 2 and float(n["jogador"]["media"]) == 3.5 and len(n["jogador"]["comentarios"]) == 1 and n["jogador"]["comentarios"][0]["nome"] == "Gabi L.",
   "a nota pública: média de todas (3,5), só o comentário liberado aparece — " + str(n.get("jogador"))[:160])
ok(n.get("parceiro", {}).get("total") == 1 and n["parceiro"]["comentarios"][0]["nome"] == "Academia Nota Guia", "o comentário do parceiro aparece com o nome da academia")
certo, _ = sql("select count(*) from public.avaliacoes_do_guia", papel="authenticated", user=gj1)
ok(not certo, "ninguém lê a tabela direto")
sql("select public.avaliar_o_guia('jogador', 4, null, 'Mudei de ideia', true, false, 'perfil')", papel="authenticated", user=gj1)
ok(um(f"select count(*) || '|' || max(nota) from public.avaliacoes_do_guia where user_id = '{gj1}'") == "1|4", "avaliar de novo muda a mesma avaliação")
aid = um(f"select id from public.avaliacoes_do_guia where user_id = '{gj2}'")
certo, _ = sql(f"select public.responder_avaliacao_do_guia('{aid}', 'Obrigado!', null, null)", papel="authenticated", user=gj1)
ok(not certo, "só o admin responde")
sql(f"select public.responder_avaliacao_do_guia('{aid}', 'Obrigado, Hugo! Já estamos cadastrando academias no seu bairro.', null, null)", **admin_jwt)
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'resposta_do_guia' and para = 'hugo{sufixo}@exemplo.com'") == "1", "a resposta chega por e-mail a quem avaliou")
sql(f"select public.responder_avaliacao_do_guia('{aid}', 'Obrigado, Hugo! Já estamos cadastrando academias no seu bairro.', null, null)", **admin_jwt)
ok(um("select count(*) from public.emails_a_enviar where tipo = 'resposta_do_guia'") == "1", "a mesma resposta não manda outro e-mail")
sql(f"select public.responder_avaliacao_do_guia('{aid}', null, '12 academias novas em Moema e Vila Mariana.', null)", **admin_jwt)
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'feito_do_guia' and para = 'hugo{sufixo}@exemplo.com'") == "1"
   and json.loads(um("select public.minha_avaliacao_do_guia('jogador')::text", papel="authenticated", user=gj2) or "{}").get("feito_texto") == "12 academias novas em Moema e Vila Mariana.",
   "\"Você pediu, nós fizemos\": e-mail e o texto na avaliação de quem pediu")
gid = um(f"select id from public.avaliacoes_do_guia where user_id = '{gj1}'")
sql(f"select public.responder_avaliacao_do_guia('{gid}', null, null, true)", **admin_jwt)
n = json.loads(um("select public.nota_do_guia()::text", **admin_jwt) or "{}")
ok(n["jogador"]["total"] == 2 and len(n["jogador"]["comentarios"]) == 0, "comentário tirado do site sai da lista, mas a nota continua contando")
lista = json.loads(um("select public.avaliacoes_do_guia_admin()::text", **admin_jwt) or "[]")
ok(len(lista) == 3 and any(x.get("email") == f"pedroguia{sufixo}@exemplo.com" and x.get("academia") == "Academia Nota Guia" for x in lista), "o admin vê todas, com o e-mail e a academia")

# ---- Feedback (regra 238, 20261111120000_feedback_so_o_admin_ve): a nota só para o admin ----
print("\nFeedback: a nota só para o admin")
# A seção da regra 234 roda de novo o SQL dela (a nota aberta a todos): o do feedback vem depois, como no banco de verdade.
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261111120000_feedback_so_o_admin_ve.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL do feedback roda de novo sem estragar — " + r.stderr[-200:])
ok(um("select coalesce(public.nota_do_guia()::text, 'nada')", papel="anon") == "nada", "o visitante não lê a nota do GuiaTennis")
ok(um("select coalesce(public.nota_do_guia()::text, 'nada')", papel="authenticated", user=gj1) == "nada", "quem tem conta também não")
ok(json.loads(um("select public.nota_do_guia()::text", **admin_jwt) or "{}").get("jogador", {}).get("total") == 2, "o admin lê a nota de cada lado")
ok(um("select count(*) from pg_proc where proname = 'pagina_das_avaliacoes_do_guia'") == "0", "a consulta pública da página de avaliações saiu")
ok("/avaliacoes" not in (um("select convert_from(public.sitemap()::bytea, 'UTF8')", papel="anon") or "x/avaliacoes"), "o sitemap volta sem /avaliacoes")
minha = json.loads(um("select public.minha_avaliacao_do_guia('jogador')::text", papel="authenticated", user=gj2) or "{}")
ok(minha.get("resposta", "").startswith("Obrigado, Hugo!") and minha.get("feito_texto"), "na página Feedback, a conta vê o próprio feedback com a resposta e o \"Você pediu, nós fizemos\"")

# ---- Reserva online na ficha (regra 237, 20261110160000_reserva_online) ----
print("\nReserva online")
# O teste roda de novo SQLs antigos (o 20261105130000 recoloca a trava dos cliques de antes): o da reserva vem por último, como no banco de verdade.
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261110160000_reserva_online.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL da reserva online roda de novo sem estragar — " + r.stderr[-200:])
certo, _ = sql(f"update public.academias set reserva_link = 'https://calendly.com/arena/quadra' where id = '{PINHEIROS}'")
ok(certo and um(f"select reserva_link from public.academias where id = '{PINHEIROS}'") == "https://calendly.com/arena/quadra", "a ficha guarda o link de reserva")
certo, _ = sql("select count(reserva_link) from public.academias", papel="anon")
ok(certo, "o visitante lê a coluna do link")
ruins = ["http://sem-https.com/a", "javascript:alert(1)", "https://com espaco.com", "https://a.com/" + "x" * 300]
ok(not any(sql(f"update public.academias set reserva_link = '{r}' where id = '{PINHEIROS}'")[0] for r in ruins), "só link https, sem espaço e até 300 letras")
sql(f"update public.academias set reserva_link = 'https://playtomic.io/arena' where id = '{PINHEIROS}'", papel="authenticated", user=dono)
ok(um(f"select reserva_link from public.academias where id = '{PINHEIROS}'") == "https://playtomic.io/arena", "quem administra a academia troca o link")
antes = int(um("select contatos_total from public.estatisticas_publicas()") or 0)
sql(f"delete from public.cliques where academia_id = '{PINHEIROS}'")
certo, _ = sql(f"insert into public.cliques (academia_id, tipo) values ('{PINHEIROS}', 'reserva'), ('{PINHEIROS}', 'reserva'), ('{PINHEIROS}', 'whatsapp'), ('{PINHEIROS}', 'visualizacao')", papel="anon")
ok(certo, "o visitante grava o clique 'reserva'")
sql(f"update public.academias set plano = 'completo' where id = '{PINHEIROS}'")
num = json.loads(um("select public.numeros_da_academia(30)::text", papel="authenticated", user=dono) or "{}")
ok(num.get("contatos") == 3, "no Completo, a reserva entra nos contatos — " + json.dumps(num))
sql(f"update public.academias set plano = 'premium' where id = '{PINHEIROS}'")
num = json.loads(um("select public.numeros_da_academia(30)::text", papel="authenticated", user=dono) or "{}")
ok(num.get("contatos") == 3 and num.get("canais", {}).get("reserva") == 2 and num["canais"].get("whatsapp") == 1 and sum(d["contatos"] for d in num.get("por_dia", [])) == 3,
   "no Premium, a reserva é um canal próprio e entra no total e no dia a dia — " + json.dumps(num.get("canais")))
ok(int(um("select contatos_total from public.estatisticas_publicas()") or 0) >= antes + 2, "os totais do site contam a reserva como contato")
# O resumo do mês (datas fixas, para o teste não depender do dia em que roda).
sql(f"insert into public.cliques (academia_id, tipo, created_at) values ('{PINHEIROS}', 'visualizacao', '2027-03-05 15:00+00'), ('{PINHEIROS}', 'reserva', '2027-03-05 15:10+00'), ('{PINHEIROS}', 'reserva', '2027-03-06 15:10+00'), ('{PINHEIROS}', 'site', '2027-03-06 15:20+00')")
mes("2027-04-02")
html = um(f"select replace(html, E'\\n', ' ') from public.emails_a_enviar where para = 'ana{sufixo}@exemplo.com' and tipo = 'resumo_do_mes' and assunto like 'Março%'") or ""
ok("site 1 · reserva online 2" in html, "o resumo do mês do Premium diz quantos abriram a reserva — " + html[html.find("Quem chamou"):][:110])
sql(f"update public.academias set plano = 'completo', reserva_link = null where id = '{PINHEIROS}'; delete from public.cliques where academia_id = '{PINHEIROS}';")

# ---- O chat com o GuiaTennis e os relatos (regra 251, 20261112120000_chat_com_o_guia_e_relatos) ----
print("\nChat com o GuiaTennis e relatos")
# Seções antigas rodam de novo SQLs de antes (o da conversa e o do sitemap): este vem por último, como no banco de verdade.
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261112120000_chat_com_o_guia_e_relatos.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL do chat roda de novo sem estragar — " + r.stderr[-200:])
ok("https://guiatennis.com.br/sobre" in (um("select convert_from(public.sitemap()::bytea, 'UTF8')", papel="anon") or ""), "o sitemap tem /sobre")
cj = jogador("Lia Chat", f"lia{sufixo}@exemplo.com")
outro = jogador("Rui Chat", f"rui{sufixo}@exemplo.com")
msgs = json.dumps([{"de": "eu", "texto": "O mapa não abre"}, {"de": "gt", "texto": "Tente recarregar a página."}])
conv = um(f"select public.guardar_conversa_de_ajuda(null, 'jogadores', null, '{msgs}'::jsonb)", papel="authenticated", user=cj)
ok(bool(conv), "a conversa fica guardada na conta")
falsa = json.dumps([{"de": "eu", "texto": "O mapa não abre"}, {"de": "equipe", "id": str(uuid.uuid4()), "texto": "Mensagem falsa do GuiaTennis"}])
sql(f"select public.guardar_conversa_de_ajuda('{conv}', 'jogadores', null, '{falsa}'::jsonb)", papel="authenticated", user=cj)
ok("Mensagem falsa" not in (um(f"select mensagens::text from public.conversas_de_ajuda where id = '{conv}'") or "Mensagem falsa"), "ninguém escreve no nome do GuiaTennis: a resposta inventada sai")
ok(um(f"select public.responder_no_chat('{conv}', 'Oi')::text", papel="authenticated", user=cj) is None, "só o admin responde no chat")
ok(um("select public.conversas_do_chat_admin()::text", papel="authenticated", user=cj) is None, "só o admin lê as conversas")
lista = json.loads(um("select public.conversas_do_chat_admin()::text", **admin_jwt) or "[]")
ok(any(x["id"] == conv and x["nome"] == "Lia Chat" and x["email"] == f"lia{sufixo}@exemplo.com" for x in lista), "o admin vê a conversa, com o nome e o e-mail")
resp = json.loads(um(f"select public.responder_no_chat('{conv}', 'Oi, Lia! Já corrigimos o mapa.')::text", **admin_jwt) or "{}")
ok(resp.get("texto") == "Oi, Lia! Já corrigimos o mapa.", "o admin responde na conversa")
ok("?chat=" + conv in (um(f"select replace(texto, E'\\n', ' ') from public.emails_a_enviar where tipo = 'resposta_no_chat' and para = 'lia{sufixo}@exemplo.com'") or ""), "a resposta vai por e-mail, com o link que abre a conversa")
ok(um(f"select count(*) from public.respostas_no_chat where user_id = '{cj}'", papel="authenticated", user=cj) == "1"
   and um(f"select count(*) from public.respostas_no_chat where user_id = '{cj}'", papel="authenticated", user=outro) == "0", "a resposta, só a dona da conversa lê")
certa = json.dumps([{"de": "eu", "texto": "O mapa não abre"}, {"de": "equipe", "id": resp["id"], "texto": "texto trocado"}, {"de": "eu", "texto": "Obrigada!"}])
sql(f"select public.guardar_conversa_de_ajuda('{conv}', 'jogadores', null, '{certa}'::jsonb)", papel="authenticated", user=cj)
guardada = um(f"select mensagens::text from public.conversas_de_ajuda where id = '{conv}'") or ""
ok("Já corrigimos o mapa" in guardada and "texto trocado" not in guardada and "Obrigada!" in guardada, "a resposta de verdade fica na conversa, com o texto do banco")
sql(f"select public.marcar_respostas_lidas('{conv}')", papel="authenticated", user=cj)
ok(um(f"select count(*) from public.respostas_no_chat where conversa_id = '{conv}' and lida_em is not null") == "1", "abrir a conversa marca a resposta como lida")
ok(um("select public.enviar_relato_do_chat('jogadores', 'erro', 'O mapa não abre no celular', '/busca', null)::text", papel="anon") is None, "sem conta, não manda relato")
ok(um("select public.enviar_relato_do_chat('jogadores', 'erro', 'abc', '/busca', null)::text", papel="authenticated", user=cj) is None, "relato curto demais é recusado")
rel = json.loads(um(f"select public.enviar_relato_do_chat('jogadores', 'erro', 'O mapa não abre no celular', '/busca', '{conv}')::text", papel="authenticated", user=cj) or "{}")
ok(rel.get("situacao") == "recebido" and rel.get("conversa_id") == conv, "o relato chega como Recebido, ligado à conversa")
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'relato_do_chat' and chave = 'relato-do-chat:{rel.get('id')}'") == "1", "o admin recebe o aviso do erro informado")
ok(um(f"select count(*) from public.relatos_do_chat", papel="authenticated", user=outro) == "0" and um(f"select count(*) from public.relatos_do_chat", papel="authenticated", user=cj) == "1", "cada conta lê só os próprios relatos")
ok(um(f"select public.mudar_situacao_do_relato('{rel.get('id')}', 'concluido')::text", papel="authenticated", user=cj) is None, "só o admin muda a situação")
sql(f"select public.mudar_situacao_do_relato('{rel.get('id')}', 'em_andamento')", **admin_jwt)
sql(f"select public.mudar_situacao_do_relato('{rel.get('id')}', 'concluido')", **admin_jwt)
sql(f"select public.mudar_situacao_do_relato('{rel.get('id')}', 'concluido')", **admin_jwt)
assuntos = um(f"select string_agg(assunto, ' | ' order by criado_em) from public.emails_a_enviar where tipo = 'relato_situacao' and para = 'lia{sufixo}@exemplo.com'") or ""
ok(assuntos == "O erro que você informou: em correção | O erro que você informou: corrigido", "cada mudança vai por e-mail, sem repetir — " + assuntos)
ok(json.loads(um("select public.relatos_do_chat_admin()::text", **admin_jwt) or "[]")[-1:] != [] , "o admin lê os relatos")
for i in range(10):
    sql(f"select public.enviar_relato_do_chat('parceiros', 'sugestao', 'Sugestão número {i} para o site', null, null)", papel="authenticated", user=outro)
ok(um("select public.enviar_relato_do_chat('parceiros', 'sugestao', 'Mais uma sugestão para o site', null, null)::text", papel="authenticated", user=outro) is None, "até 10 relatos por dia por conta")
sql(f"delete from auth.users where id = '{cj}'")
ok(um(f"select count(*) from public.relatos_do_chat where user_id = '{cj}'") == "0" and um(f"select count(*) from public.respostas_no_chat where user_id = '{cj}'") == "0", "excluir a conta apaga os relatos e as respostas")

# ---- Regra 258: o português dos e-mails (20261113120000_portugues_dos_emails) ----
print("\n== Português dos e-mails ==")
# As seções de cima rodam de novo SQLs antigos, que trazem os textos de antes; aqui o SQL novo volta a valer (e roda duas vezes sem estragar).
for _ in range(2):
    r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261113120000_portugues_dos_emails.sql"], capture_output=True, text=True)
    ok(r.returncode == 0, "o SQL do português dos e-mails roda (e roda de novo) sem erro " + r.stderr[-200:])
def corpo_da_funcao(nome):
    return um(f"select string_agg(replace(pg_get_functiondef(p.oid), E'\\n', ' '), ' ') from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.proname = '{nome}'") or ""
trocas = [
  ("aviso_de_avaliacao_nova", "Responder a avaliação", "Responder à avaliação"),
  ("aviso_de_avaliacao_nova", "de quem jogou aí?", "de quem jogou na academia?"),
  ("aviso_de_avaliacao_editada", "Responder a avaliação", "Responder à avaliação"),
  ("aviso_de_pedido_de_acesso", "Se não conhece, recuse", "Se não a conhece, recuse"),
  ("aviso_de_disputa", "confirmado, o código dele", "assim que confirmar, o código sai"),
  ("pedir_para_sair_do_guia", "fechou mesmo", "fechou de fato"),
  ("resolver_pedido_para_sair", "ele pergunta se você", "o site pergunta se você"),
  ("preparar_lembretes_de_volta", "volta a sair", "volta a ser enviado"),
  ("preparar_resumos_do_mes", "todo começo de mês", "no começo de cada mês"),
  ("aviso_de_whatsapp_para_confirmar", "pôs o WhatsApp", "informou o WhatsApp"),
  ("confirmar_whatsapp_da_ficha", "recusar. Recusado,", "recusar. Se for recusado,"),
  ("suspender_nome_admin", "Trocou, ele volta", "Depois da troca, ele volta"),
  ("suspender_nome_admin", "ou nada que a lei", "nem nada que a lei"),
  ("aviso_de_nome_da_academia", "Responda pelo chat", "Fale com o GuiaTennis pelo chat"),
  ("avisar_convite", "academia, ignore.'", "ignore este e-mail."),
  ("rodar_acompanhamentos", "esse acompanhamento", "este acompanhamento"),
  ("avaliar_o_guia", "fale com ele", "entre em contato"),
  ("responder_avaliacao_do_guia", "podia melhorar", "poderia melhorar"),
  ("responder_no_chat", "conversou com o chat", "conversou pelo chat"),
  ("avisar_principal_novo", "/parceiros/pessoas", "/parceiros/acessos"),
]
for fn, velho, novo_txt in trocas:
    c = corpo_da_funcao(fn)
    ok(velho not in c and novo_txt in c, f"{fn}: \"{novo_txt}\" no lugar de \"{velho}\"")
ok(um("select count(*) from pg_proc p join pg_namespace n on n.oid = p.pronamespace where n.nspname = 'public' and p.prokind = 'f' and pg_get_functiondef(p.oid) ~ '[^a-z](pôs|põe|ponha) '") == "0",
   "nenhuma função do banco usa \"pôs\", \"põe\" ou \"ponha\"")

print("\n# Fechamento do leilão (regra 284)")
ok(um("select public.proximo_fechamento('2026-11-16 12:00-03')") == "2026-11-22 23:00:00+00",
   "sem mudar nada: o próximo domingo às 20h de Brasília")
ok(um("select public.proximo_fechamento('2026-11-15 19:00-03')") == "2026-11-15 23:00:00+00" and
   um("select public.proximo_fechamento('2026-11-15 20:00-03')") == "2026-11-22 23:00:00+00",
   "no domingo, antes das 20h fecha no mesmo dia; às 20h passa para o seguinte")
ac_leilao = um("select id from public.academias order by created_at limit 1")
sql("delete from public.lances where titulo = 'Teste do fechamento'")
sql(f"insert into public.lances (academia_id, regiao, regiao_nome, fecha_em, titulo, mensagem, valor) "
    f"values ('{ac_leilao}', 'sao-paulo/teste', 'Teste', public.proximo_fechamento(), 'Teste do fechamento', 'Mensagem', 10)")
certo, _ = sql("select public.mudar_fechamento_do_leilao(3, 18)", papel="authenticated", user="00000000-0000-4000-8000-0000000000f1", email="qualquer@exemplo.com")
ok(not certo, "só o admin muda o fechamento")
certo, _ = sql("select public.mudar_fechamento_do_leilao(7, 18)", **admin_jwt)
ok(not certo, "dia fora de domingo a sábado é recusado")
certo, _ = sql("select public.mudar_fechamento_do_leilao(3, 24)", **admin_jwt)
ok(not certo, "hora fora de 0 a 23 é recusada")
certo, _ = sql("select public.mudar_fechamento_do_leilao(3, 18)", **admin_jwt)
ok(certo and um("select dia_fechamento || '|' || hora_fechamento from public.leilao_config where id = 1") == "3|18",
   "o admin muda para quarta às 18h")
ok(um("select public.proximo_fechamento('2026-11-16 12:00-03')") == "2026-11-18 21:00:00+00",
   "o próximo fechamento passa a ser quarta às 18h de Brasília")
ok(um("select (fecha_em = public.proximo_fechamento()) from public.lances where titulo = 'Teste do fechamento'") == "t",
   "o lance aberto da semana passa para o fechamento novo")
ok(um("select (config->>'dia_fechamento') || '|' || (config->>'hora_fechamento') from (select public.leiloes_do_admin() as j) x, lateral (select j->'config' as config) y",
      **admin_jwt) == "3|18", "o painel do admin lê o dia e a hora")
sql("select public.mudar_fechamento_do_leilao(0, 20)", **admin_jwt)
sql("delete from public.lances where titulo = 'Teste do fechamento'")
ok(um("select public.proximo_fechamento('2026-11-16 12:00-03')") == "2026-11-22 23:00:00+00", "de volta ao domingo às 20h")

# ---- /como-funciona no sitemap (regra 285, 20261116130000_como_funciona_no_sitemap) ----
print("\nComo funciona no sitemap")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261116130000_como_funciona_no_sitemap.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL do sitemap roda — " + r.stderr[-200:])
mapa = um("select convert_from(public.sitemap()::bytea, 'UTF8')", papel="anon") or ""
ok("https://guiatennis.com.br/como-funciona" in mapa and "https://guiatennis.com.br/sobre" in mapa and "/avaliacoes" not in mapa, "o sitemap tem /sobre e /como-funciona, sem /avaliacoes")

# ---- A faixa verde no alto dos e-mails (regra 286, 20261116140000_faixa_verde_nos_emails) ----
print("\nFaixa verde nos e-mails")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261116140000_faixa_verde_nos_emails.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL da faixa verde roda de novo — " + r.stderr[-200:])
faixa = um("select public.email_montado('Título', '<p>corpo</p>', 'Abrir', 'https://x', 'rodapé')") or ""
site = um("select public.site_dos_emails()")
ok(faixa.count(site + '/email-nome.png') == 1 and faixa.count(site + '/email-logo.png') == 1 and 'alt="GuiaTennis"' in faixa and ">Guia<span" not in faixa,
   "a faixa verde com a raquete e o nome (imagem com o texto GuiaTennis), sem o nome em Arial")

# ---- Projeto social (regra 294, 20261117120000_projeto_social) ----
print("\nProjeto social")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261117120000_projeto_social.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL roda (de novo) sem erro — " + r.stderr[-200:])
certo, saida = sql("update public.academias set projeto_social = 'Aulas gratuitas para crianças.' where id = (select id from public.academias limit 1)")
ok(certo, "o texto entra — " + saida[-120:])
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261117130000_projeto_social_sem_venda.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL da regra 295 roda (de novo) sem erro — " + r.stderr[-200:])
certo, saida = sql("update public.academias set projeto_social = repeat('a', 101) where id = (select id from public.academias limit 1)")
ok(not certo, "mais de 100 letras não entra (regra 295)")
certo, saida = sql("update public.academias set projeto_social = 'Matrícula com desconto' where id = (select id from public.academias limit 1)")
ok(not certo, "palavra de venda não entra (regra 295)")
certo, saida = sql("update public.academias set projeto_social = 'Valorizamos o esporte na comunidade' where id = (select id from public.academias limit 1)")
ok(certo, "palavra parecida, sem venda, entra — " + saida[-120:])
ok(um("select count(*) from public.academias where projeto_social is not null", papel="anon") is not None, "o visitante lê a coluna")

# "Você marcou?" mais cedo (regra 297, 20261117150000_voce_marcou_mais_cedo) --
print("\n\"Você marcou?\" mais cedo")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261117150000_voce_marcou_mais_cedo.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
sql("truncate public.emails_a_enviar; update public.emails_configuracao set site = 'https://guiatennis.com.br'")
tina = jogador("Tina Tarde", f"tina{sufixo}@exemplo.com", acompanhamento="true")
t1 = um(f"select public.registrar_chamada('{PINHEIROS}')", papel="authenticated", user=tina)
sql(f"update public.acompanhamentos set criado_em = {as_hora('10:00')} where id = '{t1}'")
um(f"select public.rodar_acompanhamentos({as_hora('11:59')})")
ok(fila("tipo = 'acompanhamento'") == "0", "chamou às 10h: às 11h59 ainda espera")
um(f"select public.rodar_acompanhamentos({as_hora('12:00')})")
ok(fila("tipo = 'acompanhamento'") == "1", "ao meio-dia (duas horas depois), no mesmo dia, sai")
sql("truncate public.emails_a_enviar; update public.emails_configuracao set site = 'https://deploy-preview-5--exemplo.netlify.app'")
t2 = um(f"select public.registrar_chamada('{MOEMA}')", papel="authenticated", user=tina)
sql(f"update public.acompanhamentos set criado_em = {as_hora('23:00')} where id = '{t2}'")
um(f"select public.rodar_acompanhamentos({as_hora('23:09')})")
ok(fila("tipo = 'acompanhamento'") == "0", "banco de teste: 9 minutos depois, espera")
um(f"select public.rodar_acompanhamentos({as_hora('23:10')})")
ok(fila("tipo = 'acompanhamento'") == "1", "banco de teste: 10 minutos depois sai, mesmo de noite")
sql("truncate public.emails_a_enviar")

# Vantagem do Pix (regra 304, 20261120120000_vantagem_do_pix) --------------------
print("\nVantagem do Pix")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261120120000_vantagem_do_pix.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
ok(um("select public.bonus_do_pix(50) || ',' || public.bonus_do_pix(100) || ',' || public.bonus_do_pix(60) || ',' || public.preco_no_pix(49) || ',' || public.preco_no_pix(490) || ',' || public.preco_no_pix(99)") == "3,5,3,46,465,94",
   "bônus de pelo menos 5% (para cima) e preço com pelo menos 5% de desconto (para baixo)")
def compra_teste(forma, valor=100):
    return um(f"insert into public.compras_de_creditos (academia_id, valor, forma) values ('{PINHEIROS}', {valor}, '{forma}') returning id")
sql(f"update public.academias set envios_de_aviso = 0 where id = '{PINHEIROS}'")
ok(um(f"select public.confirmar_compra('{compra_teste('pix')}', 'mp1', 100, 'approved')") == "paga" and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "105",
   "créditos de R$ 100 pagos com Pix: entram R$ 105")
ok(um(f"select public.confirmar_compra('{compra_teste('cartao')}', 'mp2', 100, 'approved')") == "paga" and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "205",
   "no cartão: entram os R$ 100, sem bônus")
ok(um(f"select public.confirmar_compra('{compra_teste('pix', 50)}', 'mp3', 50, 'approved')") == "paga" and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{PINHEIROS}'") == "258",
   "R$ 50 no Pix: entram R$ 53")

# Assinatura do Premium (regra 310, 20261121120000_assinatura_do_premium) ---------
print("\nAssinatura do Premium")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261121120000_assinatura_do_premium.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
ok(um("select (public.pagamento_de_teste()->'precos'->>'premium_mensal') || ',' || (public.pagamento_de_teste()->'normais'->>'premium_mensal') || ',' || (public.pagamento_de_teste()->'normais'->>'completo_mensal')", papel="anon") == "49,89,49",
   "o visitante lê o preço de lançamento do Premium (R$ 49) e os normais riscados (R$ 89 e R$ 49)")
assin = academia_nova("Assinatura Tênis", -23.61, -46.67, ["saibro"])
zeca = parceiro("Zeca Dono", f"zeca{sufixo}@exemplo.com", assin)
equipe_z = parceiro("Lia Equipe", f"liaz{sufixo}@exemplo.com", assin, "equipe")
def plano_de(a): return um(f"select coalesce(plano, 'basico') from public.academias where id = '{a}'")
def erro(texto, **kw):
    certo, saida = sql(texto, **kw)
    return "" if certo else saida
ok("mês grátis ou pelo pagamento" in erro(f"select public.escolher_plano('{assin}', 'premium')", papel="authenticated", user=zeca),
   "escolher o Premium direto não vale: é pelo mês grátis ou pelo pagamento")
ok("responsável principal" in erro(f"select public.comecar_mes_gratis('{assin}')", papel="authenticated", user=equipe_z), "a equipe não começa o mês grátis")
um(f"select public.comecar_mes_gratis('{assin}')", papel="authenticated", user=zeca)
ok(plano_de(assin) == "premium" and um(f"select (ate - now() between interval '27 days' and interval '32 days') || ',' || teste || ',' || depois from public.assinaturas where academia_id = '{assin}'") == "true,true,completo",
   "o mês grátis: Premium por um mês, depois o Completo")
ok("já foi usado" in erro(f"select public.comecar_mes_gratis('{assin}')", papel="authenticated", user=zeca), "um mês grátis por academia")
m = json.loads(um(f"select public.minha_assinatura('{assin}')", papel="authenticated", user=equipe_z))
ok(m["ativa"] and m["teste"] and m["teste_usado"] and not m["cancelada"] and m["depois"] == "completo", "a equipe vê a assinatura")
# Cinco dias antes: o e-mail, uma vez só.
sql(f"update public.assinaturas set ate = now() + interval '4 days' where academia_id = '{assin}'")
sql("select public.rodar_assinaturas()"); sql("select public.rodar_assinaturas()")
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'assinatura' and para = 'zeca{sufixo}@exemplo.com'") == "1"
   and "mês grátis do Premium acaba em" in um(f"select assunto from public.emails_a_enviar where tipo = 'assinatura' and para = 'zeca{sufixo}@exemplo.com'"),
   "cinco dias antes, o e-mail do fim do mês grátis (uma vez só, e só para o responsável principal)")
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'assinatura' and para = 'liaz{sufixo}@exemplo.com'") == "0", "a equipe não recebe o e-mail da cobrança")
# Cancelar: fica até o fim e depois vira o escolhido.
ok("Escolha o Completo ou o Básico" in erro(f"select public.cancelar_assinatura('{assin}', 'premium')", papel="authenticated", user=zeca), "cancelar pede Completo ou Básico")
um(f"select public.cancelar_assinatura('{assin}', 'basico')", papel="authenticated", user=zeca)
ok(plano_de(assin) == "premium" and json.loads(um(f"select public.minha_assinatura('{assin}')", papel="authenticated", user=zeca))["cancelada"], "cancelada, o Premium continua até o fim do prazo")
um(f"select public.continuar_assinatura('{assin}')", papel="authenticated", user=zeca)
ok(not json.loads(um(f"select public.minha_assinatura('{assin}')", papel="authenticated", user=zeca))["cancelada"], "\"Continuar no Premium\" desfaz o cancelamento")
um(f"select public.cancelar_assinatura('{assin}', 'basico')", papel="authenticated", user=zeca)
sql(f"update public.assinaturas set ate = now() - interval '1 minute' where academia_id = '{assin}'")
sql("select public.rodar_assinaturas()")
ok(plano_de(assin) == "basico" and um(f"select (encerrada_em is not null) || ',' || teste from public.assinaturas where academia_id = '{assin}'") == "true,false",
   "no fim do prazo, a academia passa para o plano escolhido (Básico)")
# Pagar o Premium: um mês a partir de hoje; pagar de novo soma.
def compra_plano(periodo="mensal", valor=49):
    return um(f"insert into public.compras_de_creditos (academia_id, valor, forma, tipo, plano, periodo) values ('{assin}', {valor}, 'pix', 'plano', 'premium', '{periodo}') returning id")
ok(um(f"select public.confirmar_compra('{compra_plano()}', 'mp-a1', 49, 'approved')") == "paga" and plano_de(assin) == "premium"
   and um(f"select (ate - now() between interval '27 days' and interval '32 days') || ',' || teste || ',' || depois || ',' || (encerrada_em is null) from public.assinaturas where academia_id = '{assin}'") == "true,false,completo,true",
   "pagou o Premium: um mês, sem o teste, depois o Completo")
um(f"select public.confirmar_compra('{compra_plano()}', 'mp-a2', 49, 'approved')")
ok(um(f"select ate - now() > interval '56 days' from public.assinaturas where academia_id = '{assin}'") == "t", "pagar de novo soma mais um mês ao prazo")
sql(f"insert into public.dados_para_nota (academia_id, documento, nome, email) values ('{assin}', '11222333000181', 'Assinatura Ltda', 'nota@exemplo.com') on conflict (academia_id) do nothing")
cid = um(f"select public.criar_compra_de_plano('{assin}', 'premium', 'mensal', 'pix')", papel="authenticated", user=zeca)
ok(um(f"select valor from public.compras_de_creditos where id = '{cid}'") == "46",
   "no Premium, \"Pagar o próximo mês\" cria a compra (R$ 49, R$ 46 no Pix)")
um(f"select public.confirmar_compra('{compra_plano('anual', 490)}', 'mp-a3', 490, 'approved')")
ok(um(f"select ate - now() > interval '420 days' from public.assinaturas where academia_id = '{assin}'") == "t", "o anual soma um ano")
# Descer de plano direto encerra a assinatura na hora.
um(f"select public.escolher_plano('{assin}', 'completo')", papel="authenticated", user=zeca)
sql("select public.rodar_assinaturas()")
ok(plano_de(assin) == "completo" and um(f"select encerrada_em is not null from public.assinaturas where academia_id = '{assin}'") == "t", "escolher o Completo encerra a assinatura na hora")
# Fundadoras e as vistas do mês.
ok(um("select count(*) from public.academias_fundadoras() x", papel="anon") == um("select count(*) from public.academias_fundadoras"),
   "o visitante lê a lista das fundadoras")
ok("permission denied" in erro("select * from public.academias_fundadoras", papel="anon"), "a tabela das fundadoras é fechada; só a função lê")
sql(f"insert into public.cliques (academia_id, tipo) values ('{assin}', 'visualizacao'), ('{assin}', 'visualizacao'), ('{assin}', 'whatsapp')")
ok(um(f"select public.vistas_do_mes('{assin}')", papel="authenticated", user=equipe_z) == "2", "as vistas do mês: só as fichas abertas")
ok("conta da academia" in erro(f"select public.vistas_do_mes('{assin}')", papel="authenticated", user=carla), "quem não é da academia não vê as vistas")

# Renovação automática (regra 314, 20261121130000_cobranca_automatica) ---------
print("\nRenovação automática")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261121130000_cobranca_automatica.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
reno = academia_nova("Renova Tênis", -23.62, -46.68, ["saibro"])
rita = parceiro("Rita Dona", f"rdona{sufixo}@exemplo.com", reno)
leo = parceiro("Leo Equipe", f"renovaleo{sufixo}@exemplo.com", reno, "equipe")
def liga(forma="cartao", periodo="mensal", user=None):
    return f"select public.criar_cobranca_automatica('{reno}', 'premium', '{periodo}', '{forma}')"
ok("responsável principal" in erro(liga(), papel="authenticated", user=leo), "a equipe não liga a renovação automática")
ok("dados para a nota" in erro(liga(), papel="authenticated", user=rita), "sem os dados do comprador, não liga")
sql(f"insert into public.dados_para_nota (academia_id, documento, nome, email) values ('{reno}', '11222333000181', 'Renova Ltda', 'nota@renova.com') on conflict (academia_id) do nothing")
um(f"select public.comecar_mes_gratis('{reno}')", papel="authenticated", user=rita)
cob = um(liga(), papel="authenticated", user=rita)
ok(um(f"select valor || ',' || situacao || ',' || desejada || ',' || (abs(extract(epoch from comeca_em - (select ate from public.assinaturas where academia_id = '{reno}'))) < 1) from public.cobrancas_automaticas where id = '{cob}'") == "49,aguardando,ativa,true",
   "no mês grátis, a renovação no cartão (R$ 49) começa no fim dele")
pix = um(liga("pix"), papel="authenticated", user=rita)
ok(um(f"select valor from public.cobrancas_automaticas where id = '{pix}'") == "46" and um(f"select desejada from public.cobrancas_automaticas where id = '{cob}'") == "cancelada",
   "no Pix Automático, 5% de desconto (R$ 46); a tentativa anterior sai do caminho")
cob = um(liga(), papel="authenticated", user=rita)
ok("permission denied" in erro(f"select public.cobranca_automatica_para_assinar('{cob}')", papel="authenticated", user=rita)
   and "permission denied" in erro(f"select public.pagamento_automatico('{cob}', 'x', 49, 'approved')", papel="authenticated", user=rita)
   and "permission denied" in erro(f"select * from public.cobrancas_automaticas", papel="authenticated", user=rita),
   "só a função do Netlify lê a assinatura e confirma as cobranças; a tabela é fechada")
ok(um(f"select public.registrar_cobranca_automatica('{cob}', 'pre-9', 'authorized', 'visa', '4242')") == "ativa", "o Mercado Pago autorizou: ativa")
m = json.loads(um(f"select public.minha_assinatura('{reno}')", papel="authenticated", user=rita))
ok(m["automatica"]["situacao"] == "ativa" and m["automatica"]["final"] == "4242" and m["automatica"]["id"] == cob and not m["automatica"]["conferir"], "Plano mostra a renovação ligada, com o cartão")
ok(json.loads(um(f"select public.minha_assinatura('{reno}')", papel="authenticated", user=leo))["automatica"]["id"] is None, "a equipe vê a renovação, sem o id")
ok("já está ligada" in erro(liga(), papel="authenticated", user=rita), "não liga duas vezes")
ok("já está ligada" in erro(f"select public.criar_compra_de_plano('{reno}', 'premium', 'mensal', 'pix')", papel="authenticated", user=rita), "com a renovação ligada, não paga o mesmo período à parte")
# Cinco dias antes: o e-mail diz quando e onde.
sql(f"update public.assinaturas set ate = now() + interval '4 days' where academia_id = '{reno}'")
sql("select public.rodar_assinaturas()")
ok("a renovação automática cobra R$ 49 no cartão Visa final 4242" in um(f"select replace(texto, E'\\n', ' ') from public.emails_a_enviar where tipo = 'assinatura' and para = 'rdona{sufixo}@exemplo.com' order by criado_em desc limit 1"),
   "cinco dias antes do fim do mês grátis, o e-mail diz o valor, o dia e o cartão")
# A cobrança aprovada: compra paga, prazo somado, uma vez só.
antes = um(f"select ate from public.assinaturas where academia_id = '{reno}'")
ok(um(f"select public.pagamento_automatico('{cob}', 'pay-1', 49, 'approved')") == "paga" and um(f"select public.pagamento_automatico('{cob}', 'pay-1', 49, 'approved')") == "paga"
   and um(f"select count(*) || ',' || min(forma) || ',' || min(nota_email) from public.compras_de_creditos where academia_id = '{reno}' and gateway_id = 'pay-1' and situacao = 'paga'") == "1,cartao,nota@renova.com",
   "a cobrança aprovada vira uma compra paga (com os dados da nota), uma vez só")
ok(um(f"select (ate > '{antes}'::timestamptz + interval '27 days') || ',' || teste from public.assinaturas where academia_id = '{reno}'") == "true,false", "soma um mês ao prazo e sai do mês grátis")
ok(um(f"select public.pagamento_automatico('{cob}', 'pay-2', 49, 'rejected')") == "recusada"
   and um(f"select count(*) from public.emails_a_enviar where tipo = 'assinatura' and para = 'rdona{sufixo}@exemplo.com' and assunto like 'Pagamento recusado: renovação do%' and html like '%foi recusado no cartão%'") == "1",
   "a cobrança recusada avisa o responsável principal")
sql(f"update public.assinaturas set ate = now() - interval '1 day' where academia_id = '{reno}'")
sql("select public.rodar_assinaturas()")
ok(plano_de(reno) == "premium" and um(f"select encerrada_em is null from public.assinaturas where academia_id = '{reno}'") == "t", "com a renovação ligada, 3 dias de folga para a cobrança passar")
# Cancelar pausa; a cobrança depois disso é devolvida; continuar volta.
um(f"select public.cancelar_assinatura('{reno}', 'completo')", papel="authenticated", user=rita)
ok(json.loads(um(f"select public.cobrancas_para_sincronizar('{reno}')")) == [{"id": cob, "gateway_id": "pre-9", "status": "paused"}], "cancelar pausa a renovação (a função pausa no Mercado Pago)")
ok(um(f"select public.pagamento_automatico('{cob}', 'pay-3', 49, 'approved')") == "nao_quer", "a cobrança que chega depois de cancelar não vale (a função devolve)")
um(f"select public.registrar_cobranca_automatica('{cob}', 'pre-9', 'paused')")
um(f"select public.continuar_assinatura('{reno}')", papel="authenticated", user=rita)
ok(json.loads(um(f"select public.cobrancas_para_sincronizar('{reno}')"))[0]["status"] == "authorized", "\"Continuar no Premium\" volta a ligar a renovação")
um(f"select public.registrar_cobranca_automatica('{cob}', 'pre-9', 'authorized')")
sql(f"update public.assinaturas set ate = now() - interval '4 days' where academia_id = '{reno}'")
sql("select public.rodar_assinaturas()")
ok(plano_de(reno) == "completo" and um(f"select desejada from public.cobrancas_automaticas where id = '{cob}'") == "cancelada", "sem a cobrança depois da folga, a academia passa para o Completo e a renovação é cancelada")

# Estornos e reembolsos (regra 316, 20261123120000_estornos_e_reembolsos) ---------
print("\nEstornos e reembolsos")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261123120000_estornos_e_reembolsos.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
estac = academia_nova("Estorno Tênis", -23.63, -46.69, ["saibro"])
edona = parceiro("Eva Dona", f"evaest{sufixo}@exemplo.com", estac)
ecarla = parceiro("Caio Equipe", f"caioest{sufixo}@exemplo.com", estac, "equipe")
sql(f"update public.academias set plano = 'completo', envios_de_aviso = 0 where id = '{estac}'")
cpix = um(f"insert into public.compras_de_creditos (academia_id, user_id, valor, forma, tipo, gateway_id) values ('{estac}', '{edona}', 100, 'pix', 'creditos', 'pay-e1') returning id")
um(f"select public.confirmar_compra('{cpix}', 'pay-e1', 100, 'approved')")
ok(um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{estac}'") == "105", "a compra de R$ 100 no Pix deu R$ 105 em créditos")
sql(f"update public.academias set envios_de_aviso = 60 where id = '{estac}'")
sug = json.loads(um(f"select public.estorno_sugerido('{cpix}')", papel="authenticated", user=edona))
ok(sug["creditos_nao_usados"] == 60 and abs(float(sug["sugerido"]) - 57.14) < 0.01, "a sugestão: só os créditos não usados (R$ 60 de 105 → R$ 57,14)")
ok("Entre na conta" in erro(f"select public.estorno_sugerido('{cpix}')", papel="authenticated", user=carla), "quem não é da academia não vê a sugestão")
ok("motivo" in erro(f"select public.pedir_reembolso('{cpix}', 'oi')", papel="authenticated", user=edona), "o pedido de reembolso pede o motivo")
ped = um(f"select public.pedir_reembolso('{cpix}', 'Comprei o valor errado.')", papel="authenticated", user=edona)
ok(ped and "em análise" in erro(f"select public.pedir_reembolso('{cpix}', 'De novo, por favor.')", papel="authenticated", user=edona), "um pedido em análise por compra")
ok(um(f"select count(*) from public.emails_a_enviar where tipo = 'nota_a_emitir' and assunto like 'Pedido de reembolso: Estorno Tênis%'") == "1", "o admin recebe o aviso do pedido")
m = json.loads(um(f"select public.minhas_compras('{estac}')", papel="authenticated", user=edona))
ok(m[0]["reembolso"]["situacao"] == "aberto", "Pagamentos mostra o pedido em análise")
ok("Só o admin" in erro(f"select public.pedir_estorno('{cpix}', 57.14, 'x')", papel="authenticated", user=edona), "só o admin estorna")
ok("no máximo" in erro(f"select public.pedir_estorno('{cpix}', 150, 'x')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN), "não estorna mais do que foi pago")
ok(um(f"select public.pedir_estorno('{cpix}', 57.14, 'Pedido da academia')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN) == "mercadopago",
   "a compra de verdade vai à função do Mercado Pago")
ok("permission denied" in erro(f"select public.registrar_estorno('pay-e1', 57.14, 'admin')", papel="authenticated", user=edona), "só a função do Netlify registra o estorno")
ok(um(f"select public.registrar_estorno('pay-e1', 57.14, 'admin')") == "parcial"
   and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{estac}'") == "0"
   and um(f"select situacao || ',' || valor_estornado || ',' || creditos_tirados from public.compras_de_creditos where id = '{cpix}'") == "paga,57.14,60",
   "estorno parcial: tira os R$ 60 em créditos não usados e a compra segue paga, com o valor devolvido")
ok(um(f"select public.registrar_estorno('pay-e1', 57.14, 'mercadopago')") == "sem_mudanca", "o mesmo estorno de novo não muda nada")
ok(um(f"select situacao from public.pedidos_de_reembolso where id = '{ped}'") == "reembolsado"
   and um(f"select count(*) from public.emails_a_enviar where para = 'evaest{sufixo}@exemplo.com' and assunto like 'Reembolso na Estorno Tênis%'") == "1",
   "o pedido fica reembolsado e a academia recebe o e-mail")
# Contestação no cartão: devolução integral, os créditos saem (o saldo não fica negativo).
sql(f"update public.academias set envios_de_aviso = 30 where id = '{estac}'")
ccar = um(f"insert into public.compras_de_creditos (academia_id, user_id, valor, forma, tipo) values ('{estac}', '{edona}', 50, 'cartao', 'creditos') returning id")
um(f"select public.confirmar_compra('{ccar}', 'pay-e2', 50, 'approved')")
ok(um("select public.registrar_estorno('pay-e2', 50, 'contestacao')") == "estornada"
   and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{estac}'") == "30"
   and um(f"select situacao from public.compras_de_creditos where id = '{ccar}'") == "estornada",
   "contestação no cartão: a compra fica estornada e os R$ 50 saem do saldo")
ok(um("select count(*) from public.emails_a_enviar where tipo = 'nota_a_emitir' and assunto like 'Contestação no cartão: Estorno Tênis%'") == "1", "o admin é avisado da contestação")
# Plano: a devolução integral encerra o Premium e a renovação automática.
cpl = um(f"insert into public.compras_de_creditos (academia_id, user_id, valor, forma, tipo, plano, periodo) values ('{estac}', '{edona}', 49, 'cartao', 'plano', 'premium', 'mensal') returning id")
um(f"select public.confirmar_compra('{cpl}', 'pay-e3', 49, 'approved')")
ok(plano_de(estac) == "premium", "pagou o Premium")
ped2 = um(f"select public.pedir_reembolso('{cpl}', 'Não vou usar o Premium.')", papel="authenticated", user=edona)
ok("resposta" in erro(f"select public.recusar_reembolso('{ped2}', 'x')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN), "recusar pede a resposta")
um(f"select public.recusar_reembolso('{ped2}', 'O plano mensal não tem devolução depois de 7 dias.')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
ok(json.loads(um(f"select public.minhas_compras('{estac}')", papel="authenticated", user=edona))[0]["reembolso"]["situacao"] == "recusado"
   and um(f"select count(*) from public.emails_a_enviar where para = 'evaest{sufixo}@exemplo.com' and assunto like 'Pedido de reembolso da%'") == "1",
   "recusado: a academia vê a resposta e recebe o e-mail")
ok(um("select public.registrar_estorno('pay-e3', 49, 'mercadopago')") == "estornada" and plano_de(estac) == "completo"
   and um(f"select encerrada_em is not null from public.assinaturas where academia_id = '{estac}'") == "t",
   "plano devolvido por inteiro: o Premium termina e a academia volta ao plano de antes")
ok(json.loads(um("select public.compras_para_conferir()"))[0]["gateway_id"].isdigit() if um("select jsonb_array_length(public.compras_para_conferir())") != "0" else True,
   "a conferência só leva pagamentos do Mercado Pago (id numérico)")

# Promover (regra 317, 20261123130000_promover) ---------------------------------
print("\nPromover")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261123130000_promover.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
sql("update public.leilao_config set preco_promocao_semana = 10, desconto_premium = 0.15, preco_mil_faixa = 30")
prom = academia_nova("Promove Tênis", -23.64, -46.70, ["saibro"])
pdona = parceiro("Pia Dona", f"piaprom{sufixo}@exemplo.com", prom)
sql(f"update public.academias set plano = 'premium', envios_de_aviso = 200, photos = '[\"a.jpg\"]'::jsonb, status = 'published' where id = '{prom}'")
est = json.loads(um(f"select public.estimativa_de_alcance('{prom}', 50, 2)", papel="authenticated", user=pdona))
ok(est["exibicoes_dia"] >= 30 and float(est["preco_mil"]) == 25.5 and est["exibicoes_max"] > est["exibicoes_min"] > 0 and est["sugerido"] >= 5,
   "a estimativa: as aparições do bairro, o preço de hoje com os 15% do Premium (R$ 25,50 a cada mil) e o sugerido")
ok("Entre na conta" in erro(f"select public.estimativa_de_alcance('{prom}', 50, 2)", papel="authenticated", user=carla), "quem não é da academia não vê a estimativa")
ok("alcance vai de R$ 10" in erro(f"select public.promover('{prom}', null, 'Primeira aula grátis', '', 2, 5)", papel="authenticated", user=pdona), "alcance abaixo de R$ 10 não vale")
pr = json.loads(um(f"select public.promover('{prom}', null, 'Primeira aula grátis', 'Para quem nunca fez aula aqui, de segunda a sexta.', 2, 50)", papel="authenticated", user=pdona))
pid = pr["id"]
ok(um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{prom}'") == "134" and pr["pago"] == 66
   and um(f"select alcance || ',' || semanas from public.promocoes where id = '{pid}'") == "50,2",
   "Promover: 2 semanas (R$ 8 cada, com os 15% do Premium) e R$ 50 de alcance num pagamento só (R$ 66)")
ok("permission denied" in erro("select * from public.exibicoes_da_faixa", papel="anon"), "as aparições da faixa são fechadas; só as funções mexem")
v = "visitante" + sufixo + "abc"
f1 = json.loads(um(f"select public.faixa_patrocinada(-23.64, -46.70, '{v}')", papel="anon") or "null")
ok(f1 and f1["promocao"] == pid and f1["academia"] == "Promove Tênis" and f1["titulo"] == "Primeira aula grátis", "a faixa patrocinada aparece perto da academia, com o nome e a promoção")
ok(um(f"select (alcance_gasto > 0) || ',' || exibicoes from public.promocoes where id = '{pid}'") == "true,1", "cada aparição sai do alcance e é contada")
um(f"select public.faixa_patrocinada(-23.64, -46.70, '{v}')", papel="anon"); um(f"select public.faixa_patrocinada(-23.64, -46.70, '{v}')", papel="anon")
ok(um(f"select public.faixa_patrocinada(-23.64, -46.70, '{v}')", papel="anon") in ("", None), "a mesma pessoa vê a mesma faixa no máximo 3 vezes por dia")
ok(um("select public.faixa_patrocinada(-10.0, -40.0, 'outrovisitante123')", papel="anon") in ("", None), "longe da academia, a faixa não aparece")
um(f"select public.tocar_na_faixa('{pid}', '{v}')", papel="anon"); um(f"select public.tocar_na_faixa('{pid}', 'ninguemviu12345')", papel="anon")
ok(um(f"select toques from public.promocoes where id = '{pid}'") == "1", "o toque conta só de quem viu a faixa")
a = json.loads(um(f"select public.alcance_das_promocoes('{prom}')", papel="authenticated", user=pdona))
ok(a[0]["exibicoes"] == 3 and a[0]["toques"] == 1, "a academia vê as aparições e os toques")
# O e-mail da semana vem do alcance (Premium), sem lance separado, e sai do alcance.
sql("select public.rodar_alcance()")
lid = um(f"select id from public.lances where promocao_id = '{pid}' and situacao = 'aberto'")
ok(lid not in ("", None), "o Premium entra sozinho no e-mail da semana do bairro, com o alcance")
antes_cred = um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{prom}'")
antes_gasto = float(um(f"select alcance_gasto from public.promocoes where id = '{pid}'"))
sql(f"update public.lances set fecha_em = now() - interval '1 minute' where id = '{lid}'")
sql("select public.fechar_leiloes(now())")
ok(um(f"select situacao from public.lances where id = '{lid}'") == "ganhou" and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{prom}'") == antes_cred
   and float(um(f"select alcance_gasto from public.promocoes where id = '{pid}'")) > antes_gasto,
   "ganhou o e-mail: o valor sai do alcance, não dos créditos (sem pagar duas vezes)")
# Encerrar devolve o alcance que sobrou.
sobra = float(um(f"select alcance - alcance_gasto from public.promocoes where id = '{pid}'"))
cred = int(um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{prom}'"))
volta = int(um(f"select public.apagar_promocao('{pid}')", papel="authenticated", user=pdona))
ok(volta >= int(sobra) and int(um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{prom}'")) == cred + volta, "encerrar devolve as semanas que faltam e o alcance que sobrou")
sql("update public.leilao_config set preco_promocao_semana = 0")

# Regra 319: as 15 fundadoras sem os acessos do admin, as metas da semana e
# os números para a academia divulgar ------------------------------------------
print("\n# Fundadoras, metas e divulgar")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261123140000_fundadoras_metas_e_divulgar.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL 20261123140000 roda de novo sem erro " + r.stderr[-300:])
ok(um("select count(*) <= 15 from public.academias_fundadoras") == "t", "no máximo 15 fundadoras, refeitas pela data da conta da academia")
f1 = academia_nova("Fundadora Um", -23.61, -46.67, ["rapida"])
f2 = academia_nova("Fundadora Dois", -23.62, -46.67, ["rapida"])
provisorio = login(f"prov{sufixo}@acesso.guiatennis.com.br")
com_meta = login(f"meta{sufixo}@exemplo.com")
sql(f"update auth.users set raw_user_meta_data = jsonb_build_object('academia_id', '{f1}') where id = '{com_meta}'")
dona_f = parceiro("Fá Dona", f"fa{sufixo}@exemplo.com")
ok(um(f"select public.conta_de_fundadora('{provisorio}')") == "f" and um(f"select public.conta_de_fundadora('{com_meta}')") == "f"
   and um(f"select public.conta_de_fundadora('{dona_f}')") == "t", "acesso criado pelo admin não conta como fundadora; a conta da academia conta")
sql(f"delete from public.academias_fundadoras; insert into public.academia_vinculos (user_id, academia_id, papel) values ('{dona_f}', '{f2}', 'principal')")
sql(f"insert into public.academia_acessos (user_id, usuario, academia_id) values ('{provisorio}', 'prov{sufixo}', '{f1}') on conflict do nothing; "
    f"insert into public.academia_vinculos (user_id, academia_id, papel) values ('{provisorio}', '{f1}', 'principal')")
ok(um(f"select count(*) from public.academias_fundadoras where academia_id = '{f1}'") == "0" and um(f"select count(*) from public.academias_fundadoras where academia_id = '{f2}'") == "1",
   "o selo vai para quem o dono assumiu, não para o acesso provisório do admin")
sql(f"insert into public.academias_fundadoras (academia_id) select id from public.academias where id <> '{f1}' on conflict do nothing")
sql(f"delete from public.academias_fundadoras where academia_id not in (select academia_id from public.academias_fundadoras order by desde limit 15)")
f3 = academia_nova("Fundadora Três", -23.63, -46.67, ["rapida"])
dona_3 = parceiro("Lia Dona", f"lia{sufixo}@exemplo.com", f3)
ok(um("select count(*) from public.academias_fundadoras") == "15" and um(f"select count(*) from public.academias_fundadoras where academia_id = '{f3}'") == "0",
   "com 15 fundadoras, a 16ª não ganha o selo")
# Metas da semana.
ok("Só o GuiaTennis" in erro("select public.metas_da_semana(8)", papel="authenticated", user=dona_f), "só o admin vê as metas")
m = json.loads(um("select public.metas_da_semana(8)", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN))
ok(len(m["semanas"]) == 8 and m["metas"]["contatos"] > 0 and m["semanas"][0]["retrato"]["fundadoras"] == 15 and "contatos" in m["semanas"][1],
   "as metas: 8 semanas, a meta de contatos e o retrato da semana com as fundadoras")
sql(f"insert into public.cliques (academia_id, tipo) values ('{f2}', 'whatsapp'), ('{f2}', 'acesso_site')")
m = json.loads(um("select public.metas_da_semana(2)", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN))
ok(m["semanas"][0]["contatos"] >= 1 and m["semanas"][0]["visitas"] >= 1, "os contatos e as visitas da semana entram na conta")
um("select public.salvar_metas('{\"contatos\": 80, \"receita\": 400}')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
ok(um("select valor from public.metas_do_guia where chave = 'contatos'") == "80", "o admin muda a meta")
ok("desconhecida" in erro("select public.salvar_metas('{\"vendas\": 1}')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
   and "maior que zero" in erro("select public.salvar_metas('{\"contatos\": -1}')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
   and "Só o GuiaTennis" in erro("select public.salvar_metas('{\"contatos\": 1}')", papel="authenticated", user=dona_f),
   "meta desconhecida, negativa ou de quem não é admin é recusada")
ok("permission denied" in erro("select * from public.metas_do_guia", papel="authenticated", user=dona_f), "a tabela das metas é fechada")
# Regra 320: as fundadoras pela chegada do dono (ficha confirmada ou conta no
# Parceiros), os números do período escolhido e a devolução do alcance -------
print("\n# Fundadoras confirmadas, período e devolução")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261123150000_fundadoras_confirmadas_e_periodo.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL 20261123150000 roda de novo sem erro " + r.stderr[-300:])
ok(um("select count(*) <= 15 from public.academias_fundadoras") == "t", "no máximo 15 fundadoras, pela chegada do dono")
sql("delete from public.academias_fundadoras")
f4 = academia_nova("Fundadora Quatro", -23.64, -46.67, ["rapida"])
ok(um(f"select count(*) from public.academias_fundadoras where academia_id = '{f4}'") == "0", "a ficha que o admin cadastrou sem confirmar não ganha o selo")
sql(f"update public.academias set confirmada = true where id = '{f4}'")
ok(um(f"select count(*) from public.academias_fundadoras where academia_id = '{f4}'") == "1", "a ficha confirmada pela academia ganha o selo")
sql(f"update public.academias set plano = 'completo' where id = '{f2}'")
n = json.loads(um(f"select public.numeros_para_divulgar('{f2}', 7)", papel="authenticated", user=dona_f))
ok(n["dias"] == 7 and n["plano"] == "completo" and n["contatos"] >= 1 and n["acessos"] >= 0 and "avaliacoes" in n and n["inicio"], "os números dos últimos 7 dias, com os contatos no Completo")
n0 = json.loads(um(f"select public.numeros_para_divulgar('{f2}', 0)", papel="authenticated", user=dona_f))
ok(n0["dias"] == 0 and n0["acessos"] == n0["acessos_total"], "desde o início: todos os acessos")
sql(f"update public.academias set plano = 'basico' where id = '{f2}'")
n = json.loads(um(f"select public.numeros_para_divulgar('{f2}')", papel="authenticated", user=dona_f))
ok(n["dias"] == 30 and n["contatos"] is None, "no Básico, sem os contatos; 30 dias quando não escolhe")
ok("Entre na conta" in erro(f"select public.numeros_para_divulgar('{f2}', 30)", papel="authenticated", user=dona_3), "só quem é da academia vê os números dela")
ok(um("select prosrc like '%devolvido_em%' from pg_proc where proname = 'alcance_das_promocoes'") == "t"
   and um(f"select public.alcance_das_promocoes('{prom}') is not null", papel="authenticated", user=pdona) == "t",
   "cada promoção diz quando o alcance que sobrou voltou para os créditos")

# Regra 331: a nota fiscal automática (20261125120000_nota_fiscal_automatica) ----
print("\n# Nota fiscal automática")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261125120000_nota_fiscal_automatica.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL 20261125120000 roda de novo sem erro " + r.stderr[-300:])
# Regra 333: a NFS-e Nacional (20261125150000_nota_fiscal_nacional) por cima.
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261125150000_nota_fiscal_nacional.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL 20261125150000 (NFS-e Nacional) roda de novo sem erro " + r.stderr[-300:])
sql("update public.nota_configuracao set ligada = false, ambiente = 'teste', proximo_rps = 1 where id = 1")
ok(um("select ligada || ',' || ambiente || ',' || ccm || ',' || codigo_servico || ',' || aliquota || ',' || serie from public.nota_configuracao") == "false,teste,05930642,172501,0.0201,1",
   "começa desligada, em teste, com o CCM 05930642, o código nacional 172501 (17.25), ISS de 2,01% e a série 1")
nac = academia_nova("Fiscal Tênis", -23.62, -46.68, ["saibro"])
ndona = parceiro("Nara Fiscal", f"narafiscal{sufixo}@exemplo.com", nac)
sql(f"update public.academias set plano = 'completo' where id = '{nac}'")
def compra_paga(valor=100, de_teste=False, gid=None):
    gid = gid or "pay-" + uuid.uuid4().hex[:8]
    c = um(f"insert into public.compras_de_creditos (academia_id, user_id, valor, forma, tipo, gateway_id, nota_documento, nota_nome, nota_email, de_teste) "
           f"values ('{nac}', '{ndona}', {valor}, 'pix', 'creditos', '{gid}', '12345678000195', 'NOTA TENIS LTDA', 'fin@notatenis.com.br', {'true' if de_teste else 'false'}) returning id")
    um(f"select public.confirmar_compra('{c}', '{gid}', {valor}, 'approved')")
    return c
c0 = compra_paga()
ok(um(f"select count(*) from public.notas_fiscais where compra_id = '{c0}'") == "0"
   and um(f"select count(*) from public.emails_a_enviar where chave like '%nota-a-emitir:{c0}%' and html like '%Emissor Nacional da NFS-e%'") == "1",
   "desligada: a compra paga não entra na fila e o admin recebe o aviso para emitir no Emissor Nacional")
ok("Só o GuiaTennis" in erro("select public.salvar_nota_configuracao(true, 'producao', '172501', 0.0201, '1', 'Descrição longa o bastante')", papel="authenticated", user=ndona),
   "só o admin liga a nota")
ok("6 números" in erro("select public.salvar_nota_configuracao(true, 'producao', '02917', 0.0201, '1', 'Descrição longa o bastante')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
   and "alíquota" in erro("select public.salvar_nota_configuracao(true, 'producao', '172501', 0.2, '1', 'Descrição longa o bastante')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
   and "1 a 49999" in erro("select public.salvar_nota_configuracao(true, 'producao', '172501', 0.0201, 'GT', 'Descrição longa o bastante')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
   and "1 a 49999" in erro("select public.salvar_nota_configuracao(true, 'producao', '172501', 0.0201, '60000', 'Descrição longa o bastante')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN),
   "código (o antigo de São Paulo), alíquota e série (letra ou fora de 1 a 49999) errados são recusados")
cfg = json.loads(um("select public.salvar_nota_configuracao(true, 'producao', '17.25.01', 0.0201, '00001', 'Prestação de serviços na plataforma GuiaTennis.')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN))
ok(cfg["ligada"] and cfg["ambiente"] == "producao" and cfg["codigo_servico"] == "172501" and cfg["serie"] == "1", "o admin liga em produção (código nacional sem pontos, série sem zeros à esquerda)")
c1 = compra_paga(100)
c2 = compra_paga(50)
ok(um(f"select situacao from public.notas_fiscais where compra_id = '{c1}'") == "pendente"
   and um(f"select count(*) from public.emails_a_enviar where chave like '%nota-a-emitir:{c1}%'") == "0",
   "ligada: a compra paga entra na fila e o admin não recebe mais o aviso para emitir à mão")
ok("permission denied" in erro(f"select public.nota_para_emitir('{c1}')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
   and "permission denied" in erro("select public.certificado_da_nota()", papel="authenticated", user=ndona),
   "o que a função da Netlify usa não abre para conta nenhuma (nem para o admin no site)")
d1 = json.loads(um(f"select public.nota_para_emitir('{c1}')"))
d2 = json.loads(um(f"select public.nota_para_emitir('{c2}')"))
ok(d1["numero_rps"] == 1 and d2["numero_rps"] == 2 and d1["ambiente"] == "producao" and d1["codigo_servico"] == "172501" and float(d1["aliquota"]) == 0.0201
   and d1["tomador"]["documento"] == "12345678000195" and float(d1["valor"]) == 100 and d1["data"] == um("select to_char(now() at time zone 'America/Sao_Paulo', 'YYYY-MM-DD')"),
   "produção: cada compra reserva o seu RPS (1, 2), com o tomador, o valor pago e a data do pagamento")
d1b = json.loads(um(f"select public.nota_para_emitir('{c1}')"))
ok(d1b["numero_rps"] == 1 and um("select proximo_rps from public.nota_configuracao") == "3", "mandar de novo usa o mesmo RPS (a Prefeitura nunca faz duas notas)")
um(f"select public.registrar_nota('{c1}', 'emitida', 17, '35503082270120796000100000000000000012260000000012', '')")
ok(um(f"select situacao || ',' || numero_nfe from public.notas_fiscais where compra_id = '{c1}'") == "emitida,17"
   and um(f"select nota_emitida_em is not null from public.compras_de_creditos where id = '{c1}'") == "t"
   and um(f"select count(*) from public.emails_a_enviar where chave = 'nota-emitida:{c1}' and para = 'fin@notatenis.com.br' and html like '%nfse.gov.br/ConsultaPublica/?tpc=1&amp;chave=35503082270120796000100000000000000012260000000012%' and texto like '%nota n.º 17. Chave de acesso: 35503082270120796000100000000000000012260000000012.%'") == "1",
   "emitida: a compra fica com a nota e o link da consulta pública da NFS-e Nacional vai para o e-mail da nota")
mc = json.loads(um(f"select public.minhas_compras('{nac}')::text", papel="authenticated", user=ndona) or "[]")
ok(any(x["id"] == c1 and x["nota_link"] == "https://www.nfse.gov.br/ConsultaPublica/?tpc=1&chave=35503082270120796000100000000000000012260000000012" for x in mc), "Pagamentos: a compra traz o link da nota")
um(f"select public.registrar_nota('{c2}', 'erro', null, null, 'Erro 1057: Código de serviço inválido')")
ok(um(f"select count(*) from public.emails_a_enviar where chave like '%nota-erro:{c2}%' and texto like '%Erro 1057%'") == "1", "erro: o admin recebe o aviso com a mensagem da Prefeitura")
fila = um("select string_agg(compra_id::text || ':' || acao, ',') from public.notas_para_processar()") or ""
ok(c2 not in fila, "o erro só volta para a fila depois de meia hora")
sql(f"update public.notas_fiscais set atualizada_em = now() - interval '31 minutes' where compra_id = '{c2}'")
ok(f"{c2}:emitir" in (um("select string_agg(compra_id::text || ':' || acao, ',') from public.notas_para_processar()") or ""), "depois de meia hora, tenta de novo")
sql(f"update public.compras_de_creditos set situacao = 'estornada', valor_estornado = valor where id = '{c1}'")
ok(um(f"select situacao from public.notas_fiscais where compra_id = '{c1}'") == "cancelar"
   and f"{c1}:cancelar" in (um("select string_agg(compra_id::text || ':' || acao, ',') from public.notas_para_processar()") or "")
   and json.loads(um(f"select public.nota_para_cancelar('{c1}')"))["chave"] == "35503082270120796000100000000000000012260000000012",
   "estorno total: a nota emitida vai para o cancelamento pela chave de acesso")
um(f"select public.registrar_nota('{c1}', 'cancelada', null, null, 'Cancelada na NFS-e Nacional devido ao estorno.')")
ok(um(f"select situacao from public.notas_fiscais where compra_id = '{c1}'") == "cancelada"
   and um(f"select count(*) from public.emails_a_enviar where chave like '%nota-cancelada:{c1}%' and texto like '%nota fiscal n.º 17%cancelada na NFS-e Nacional%' and texto like '%Marque a nota como cancelada na Contabilizei%'") == "1",
   "cancelada pelo site: o admin recebe o aviso para marcar a nota como cancelada na Contabilizei (para não entrar no DAS)")
ct = compra_paga(20, de_teste=True)
ok(um(f"select public.nota_para_emitir('{ct}') is null") == "t" and um(f"select situacao from public.notas_fiscais where compra_id = '{ct}'") == "cancelada",
   "compra de teste (prévia) nunca vira nota de verdade em produção")
sql("update public.nota_configuracao set ambiente = 'teste' where id = 1")
c3 = compra_paga(30)
d3 = json.loads(um(f"select public.nota_para_emitir('{c3}')"))
ok(d3["ambiente"] == "teste" and um(f"select numero_rps is null from public.notas_fiscais where compra_id = '{c3}'") == "t" and um("select proximo_rps from public.nota_configuracao") == "3",
   "em teste: nenhum RPS é reservado")
ok("Só compra paga" in erro(f"select public.pedir_nota('{um(chr(32).join(['select id from public.compras_de_creditos where situacao <> ' + chr(39) + 'paga' + chr(39) + ' limit 1']))}')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN)
   and um(f"select public.pedir_nota('{c2}')", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN) == "pendente",
   "o admin pede a nota de novo (só de compra paga)")
cfgadm = json.loads(um("select public.nota_configuracao_do_admin()", papel="authenticated", user=str(uuid.uuid4()), email=ADMIN))
ok("certificado_valido_ate" in cfgadm and "chavePem" not in json.dumps(cfgadm) and cfgadm["pendentes"] >= 1, "a configuração do admin traz o certificado (sem a chave) e a fila")
ok("permission denied" in erro("select * from public.notas_fiscais", papel="authenticated", user=ndona)
   and "permission denied" in erro("select * from public.nota_configuracao", papel="authenticated", user=ndona),
   "as tabelas da nota são fechadas")
sql("update public.nota_configuracao set ligada = false, ambiente = 'teste' where id = 1")

# ---- Regra 336 (26/11/2026): a estatística da busca guarda só a região (SQL 20261126120000_busca_so_a_regiao) ----
sql("insert into public.cliques (tipo, detalhe, cep, lat, lng) values ('busca', 'Jardim Guedala, São Paulo', '05630-090', -23.60712, -46.72138)")
for _ in range(2):
    r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261126120000_busca_so_a_regiao.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL da busca só com a região roda (e de novo, sem estragar) " + r.stderr[:200])
ok(um("select cep || '|' || lat || '|' || lng from public.cliques where detalhe = 'Jardim Guedala, São Paulo' and tipo = 'busca'") == "05630|-23.61|-46.72",
   "a busca antiga fica só com a região: os 5 primeiros números do CEP e o ponto em ~1 km")
ok(um("select count(*) from public.cliques where cep ~ '[^0-9]' or length(cep) > 5 or lat <> round(lat, 2) or lng <> round(lng, 2)") == "0",
   "nenhuma linha fica com o CEP inteiro ou o ponto de ~100 m")

# ---- Regra 342 (29/11/2026): a promoção na ficha por dia, em pacotes, e os créditos com centavos
# (SQL 20261129120000_promocao_por_dia) ----
print("\n# Promoção por dia")
for _ in range(2):
    r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261129120000_promocao_por_dia.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "o SQL da promoção por dia roda (e de novo, sem estragar) " + r.stderr[-300:])
ok(um("select data_type from information_schema.columns where table_name = 'academias' and column_name = 'envios_de_aviso'") == "numeric"
   and um("select public.reais(12.75) || '|' || public.reais(1234.5) || '|' || public.reais(15)") == "R$ 12,75|R$ 1.234,50|R$ 15",
   "os créditos têm centavos, e as mensagens mostram os reais como no site")
sql("""update public.leilao_config set desconto_premium = 0.15, dias_gratis_promocao = 7,
  pacotes_promocao = '[{"dias":10,"preco":15},{"dias":20,"preco":26},{"dias":30,"preco":33},{"dias":60,"preco":60},{"dias":90,"preco":81}]'""")
pdc = academia_nova("Dia Completo Tênis", -23.64, -46.71, ["saibro"])
pdp = academia_nova("Dia Premium Tênis", -23.65, -46.72, ["saibro"])
udc = parceiro("Duda Completo", f"diacompleto{sufixo}@exemplo.com", pdc)
udp = parceiro("Dora Premium", f"diapremium{sufixo}@exemplo.com", pdp)
sql(f"update public.academias set plano = 'completo', envios_de_aviso = 100 where id = '{pdc}'")
sql(f"update public.academias set plano = 'premium', envios_de_aviso = 100 where id = '{pdp}'")
pc = json.loads(um(f"select public.pacotes_da_promocao('{pdc}')", papel="authenticated", user=udc))
ok([(x["dias"], float(x["preco"]), float(x["regular"])) for x in pc["pacotes"]] == [(10, 15, 15), (20, 26, 30), (30, 33, 45), (60, 60, 90), (90, 81, 135)]
   and float(pc["preco_dia"]) == 1.5 and pc["dias_gratis"] == 7 and not pc["premium"],
   "os pacotes do Completo: R$ 1,50 por dia nos 10 dias e o dia mais barato nos maiores, com o preço regular para riscar")
pp = json.loads(um(f"select public.pacotes_da_promocao('{pdp}')", papel="authenticated", user=udp))
ok([float(x["preco"]) for x in pp["pacotes"]] == [12.75, 22.1, 28.05, 51, 68.85] and pp["premium"],
   "o Premium paga 15% a menos em todos os pacotes, sem arredondar (R$ 12,75 nos 10 dias)")
ok("Entre na conta" in erro(f"select public.pacotes_da_promocao('{pdc}')", papel="authenticated", user=carla), "quem não é da academia não vê os pacotes")
# A 1ª promoção com 7 dias grátis; depois, somar um pacote pago.
g = json.loads(um(f"select public.promover_por_dias('{pdc}', null, 'Primeira aula grátis', '', 0, 0, true)", papel="authenticated", user=udc))
gid = g["id"]
ok(g["gratis"] and float(g["pago"]) == 0 and g["valida_ate"] == dia_br(6) and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{pdc}'") == "100"
   and um(f"select dias || '|' || dias_gratis || '|' || trim_scale(pago) from public.promocoes where id = '{gid}'") == "7|7|0",
   "a 1ª promoção tem 7 dias grátis: vale até daqui a 6 dias, sem tirar créditos")
ok(json.loads(um(f"select public.pacotes_da_promocao('{pdc}')", papel="authenticated", user=udc))["dias_gratis"] == 0, "depois de usados, os dias grátis somem dos pacotes")
s = json.loads(um(f"select public.promover_por_dias('{pdc}', '{gid}', 'Primeira aula grátis', '', 30, 0)", papel="authenticated", user=udc))
ok(float(s["pago"]) == 33 and s["valida_ate"] == dia_br(36) and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{pdc}'") == "67"
   and um(f"select dias || '|' || dias_gratis || '|' || trim_scale(pago) from public.promocoes where id = '{gid}'") == "37|7|33",
   "somar 30 dias à promoção valendo: R$ 33 dos créditos e a validade 30 dias depois")
ok("Escolha um dos pacotes" in erro(f"select public.promover_por_dias('{pdc}', '{gid}', 'Primeira aula grátis', '', 15, 0)", papel="authenticated", user=udc),
   "só os dias dos pacotes valem")
sql(f"update public.academias set envios_de_aviso = 500 where id = '{pdc}'")
mais90 = json.loads(um(f"select public.promover_por_dias('{pdc}', '{gid}', 'Primeira aula grátis', '', 90, 0)", papel="authenticated", user=udc))
ok(mais90["valida_ate"] == dia_br(126) and "180 dias" in erro(f"select public.promover_por_dias('{pdc}', '{gid}', 'Primeira aula grátis', '', 60, 0)", papel="authenticated", user=udc),
   "somar 90 dias leva a validade a 126 dias; mais 60 passaria de 180 dias à frente e não vale")
sql(f"update public.academias set envios_de_aviso = 67 where id = '{pdc}'")
sql(f"update public.promocoes set dias = 37, pago = 33, valida_ate = (public.hoje_em_brasilia() + 36) where id = '{gid}'")
ok("Atualize a página" in erro(f"select public.promover('{pdc}', '{gid}', 'Primeira aula grátis', '', 2, 0)", papel="authenticated", user=udc)
   and "Atualize a página" in erro(f"select public.salvar_promocao('{pdc}', '{gid}', 'Primeira aula grátis', '', 2)", papel="authenticated", user=udc),
   "o site de antes (por semanas) pede para atualizar a página, sem cobrar nada")
um(f"select public.salvar_promocao('{pdc}', '{gid}', 'Segunda aula grátis', '', 0)", papel="authenticated", user=udc)
ok(um(f"select titulo || '|' || trim_scale(pago) from public.promocoes where id = '{gid}'") == "Segunda aula grátis|33", "no site de antes, mudar só o texto continua de graça")
v = um(f"select public.encerrar_promocao('{gid}')", papel="authenticated", user=udc)
ok(float(v) == 33 and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{pdc}'") == "100",
   "encerrar devolve os 30 dias pagos que ainda não começaram (os grátis vêm primeiro): R$ 33")
ok("só para a 1ª promoção" in erro(f"select public.promover_por_dias('{pdc}', null, 'Aula grátis', '', 0, 0, true)", papel="authenticated", user=udc),
   "os dias grátis valem uma vez por academia")
# Premium: centavos no preço e na devolução.
q = json.loads(um(f"select public.promover_por_dias('{pdp}', null, 'Locação com desconto', '', 10, 0)", papel="authenticated", user=udp))
ok(float(q["pago"]) == 12.75 and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{pdp}'") == "87.25",
   "o Premium paga R$ 12,75 pelos 10 dias, e os centavos saem dos créditos")
lista = json.loads(um(f"select json_agg(x) from public.promocoes_da_minha_academia('{pdp}') x", papel="authenticated", user=udp))
ok(float(lista[0]["pago"]) == 12.75 and lista[0]["dias"] == 10 and lista[0]["dias_gratis"] == 0, "a lista da academia mostra os dias e o pago com centavos")
v = um(f"select public.encerrar_promocao('{q['id']}')", papel="authenticated", user=udp)
ok(float(v) == 11.48 and um(f"select trim_scale(envios_de_aviso) from public.academias where id = '{pdp}'") == "98.73",
   "encerrar no 1º dia devolve 9 dos 10 dias: R$ 11,48 (R$ 11,475, arredondado para o centavo de cima)")
sql(f"update public.academias set envios_de_aviso = 5 where id = '{pdp}'")
ok("A academia tem R$ 5 de créditos" in erro(f"select public.promover_por_dias('{pdp}', null, 'Locação com desconto', '', 10, 0)", papel="authenticated", user=udp),
   "sem créditos para o pacote, a mensagem diz quanto a academia tem")
est = json.loads(um(f"select public.estimativa_de_alcance_por_dias('{pdp}', 50, 30)", papel="authenticated", user=udp))
ok(est["dias"] == 30 and est["exibicoes_max"] >= est["exibicoes_min"], "a estimativa do destaque na busca usa os dias do pacote")
# O admin muda os pacotes.
adm = str(uuid.uuid4())
ok("Só o admin" in erro("select public.mudar_pacotes_da_promocao('[{\"dias\":10,\"preco\":15}]', 7)", papel="authenticated", user=udc)
   and "1 a 180 dias" in erro("select public.mudar_pacotes_da_promocao('[{\"dias\":0,\"preco\":15}]', 7)", papel="authenticated", user=adm, email=ADMIN)
   and "mesmos dias" in erro("select public.mudar_pacotes_da_promocao('[{\"dias\":10,\"preco\":15},{\"dias\":10,\"preco\":12}]', 7)", papel="authenticated", user=adm, email=ADMIN),
   "só o admin muda os pacotes, e pacote sem dias ou repetido não vale")
m = json.loads(um("select public.mudar_pacotes_da_promocao('[{\"dias\":30,\"preco\":33},{\"dias\":7,\"preco\":10.5}]', 5)", papel="authenticated", user=adm, email=ADMIN))
ok([x["dias"] for x in m["pacotes"]] == [7, 30] and json.loads(um("select public.pacotes_da_promocao()", papel="authenticated", user=adm, email=ADMIN))["dias_gratis"] == 5,
   "o admin troca os pacotes (em ordem de dias, com centavos) e os dias grátis")
sql("""update public.leilao_config set dias_gratis_promocao = 7,
  pacotes_promocao = '[{"dias":10,"preco":15},{"dias":20,"preco":26},{"dias":30,"preco":33},{"dias":60,"preco":60},{"dias":90,"preco":81}]'""")

# ---- Regra 371 (17/12/2026): a aba Planos do admin (SQL 20261217140000_planos_no_admin) ----
print("\nPlanos no admin")
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1", "-f", "supabase/migrations/20261217140000_planos_no_admin.sql"], capture_output=True, text=True)
ok(r.returncode == 0, "a migração roda de novo sem erro" + ("" if r.returncode == 0 else ": " + r.stderr[-200:]))
pl = json.loads(um("select public.pagamento_de_teste()", papel="anon"))
ok(pl["planos"]["basico"]["fotos"] == 3 and pl["planos"]["completo"]["pessoas"] == 5 and pl["planos"]["premium"]["numeros"] and pl["planos"]["completo"]["gratis_por_enquanto"],
   "o visitante lê a configuração dos planos, igual à de antes (3 fotos no Básico, 5 pessoas no Completo, números no Premium, Completo grátis)")
ok(um("select public.limite_de_pessoas('basico') || ',' || public.limite_de_pessoas('completo') || ',' || public.limite_de_pessoas('premium') || ',' || public.plano_tem_numeros('completo') || ',' || public.plano_tem_numeros('premium')") == "1,5,10,false,true",
   "limite_de_pessoas e plano_tem_numeros seguem a configuração")
cfg = lambda k: json.loads(um(f"select to_jsonb(c) - 'plano' - 'updated_at' from public.planos_config c where plano = '{k}'"))
def salvar(planos, precos=None, **kw):
    return sql(f"select public.salvar_planos('{json.dumps(planos)}'::jsonb, '{json.dumps(precos or {})}'::jsonb)", papel="authenticated", **kw)
adm_p = str(uuid.uuid4())
precos_antes = um("select json_agg(json_build_object('plano', plano, 'periodo', periodo, 'valor', valor, 'valor_normal', valor_normal)) from public.precos_dos_planos")
ok("Só o admin" in salvar({"basico": cfg("basico")}, user=dono)[1], "só o admin salva os planos")
ok("fotos vão de 1 a 5" in salvar({"basico": {**cfg("basico"), "fotos": 9}}, user=adm_p, email=ADMIN)[1]
   and "pessoas vão de 1 a 50" in salvar({"basico": {**cfg("basico"), "pessoas": 0}}, user=adm_p, email=ADMIN)[1]
   and "preço normal" in salvar({}, {"premium_mensal": {"valor": 59, "normal": 50}}, user=adm_p, email=ADMIN)[1],
   "fotos, pessoas e preço fora do limite não valem")
certo, saida = salvar({"completo": {**cfg("completo"), "pessoas": 6, "numeros": True}}, {"completo_mensal": {"valor": 39, "normal": 49}}, user=adm_p, email=ADMIN)
d = json.loads(saida.splitlines()[-1]) if certo else {}
ok(certo and d["planos"]["completo"]["pessoas"] == 6 and d["precos"]["completo_mensal"] == 39 and d["normais"]["completo_mensal"] == 49
   and um("select public.limite_de_pessoas('completo') || ',' || public.plano_tem_numeros('completo')") == "6,true",
   "o admin salva: o Completo com 6 pessoas e os números, a R$ 39 (normal R$ 49); o banco passa a valer na hora")
# Com assinatura paga, aumentar o preço ou tirar vantagem precisa do aviso de 30 dias.
pago = academia_nova("Planos Pagos Tênis", -23.62, -46.68, ["saibro"])
sql(f"update public.academias set plano = 'premium' where id = '{pago}'")
sql(f"insert into public.assinaturas (academia_id, plano, ate, depois, teste) values ('{pago}', 'premium', now() + interval '20 days', 'completo', false) on conflict (academia_id) do update set plano = 'premium', ate = excluded.ate, depois = 'completo', teste = false, encerrada_em = null, cancelada_em = null")
ok("aumentar o preço" in salvar({}, {"premium_mensal": {"valor": 59, "normal": 89}}, user=adm_p, email=ADMIN)[1]
   and "tirar uma vantagem" in salvar({"premium": {**cfg("premium"), "numeros": False}}, user=adm_p, email=ADMIN)[1],
   "com assinatura paga do Premium, aumentar o preço ou tirar os números é recusado (aviso de 30 dias)")
ok(salvar({"premium": {**cfg("premium"), "pessoas": 12}}, {"premium_mensal": {"valor": 45, "normal": 89}}, user=adm_p, email=ADMIN)[0]
   and um("select public.limite_de_pessoas('premium')") == "12",
   "dar mais (12 pessoas) e baixar o preço (R$ 45) vale mesmo com assinatura paga")
# O Completo pago: o Completo começa pelo pagamento, e o fim do Premium leva ao Básico.
dono_p = parceiro("Paula Dona", f"pauladona{sufixo}@exemplo.com", pago)
salvar({"completo": {**cfg("completo"), "gratis_por_enquanto": False}}, user=adm_p, email=ADMIN)
ok(um("select public.completo_gratis()") == "f" and um(f"select depois from public.assinaturas where academia_id = '{pago}'") == "basico",
   "desligar o Completo grátis: quem sairia do Premium para o Completo passa a ir para o Básico")
ok("começa pelo pagamento" in erro(f"select public.escolher_plano('{pago}', 'completo')", papel="authenticated", user=dono_p),
   "com o Completo pago, escolher o Completo sem pagar não vale")
sql(f"update public.assinaturas set depois = 'completo' where academia_id = '{pago}'")
ok(um(f"select depois from public.assinaturas where academia_id = '{pago}'") == "basico", "e o Completo não volta como destino enquanto não for grátis")
# Volta ao de antes. Encerra as assinaturas pagas que o teste abriu (a do estorno fica aberta mais 1 dia
# quando o mês seguinte tem 31 dias) para o aviso de 30 dias não barrar a volta.
sql("update public.assinaturas set encerrada_em = now() where encerrada_em is null and academia_id::text not like '00000000-0000-4000-8000-%'")
salvar({"basico": {"fotos": 3, "pessoas": 1, "contatos_extras": False, "cancelamento": False, "chegada": False, "fotos_do_catalogo": False, "sobre": "curto", "numeros": False},
        "completo": {"fotos": 5, "pessoas": 5, "contatos_extras": True, "cancelamento": True, "chegada": True, "fotos_do_catalogo": False, "sobre": "resumo", "numeros": False, "gratis_por_enquanto": True},
        "premium": {"fotos": 5, "pessoas": 10, "contatos_extras": True, "cancelamento": True, "chegada": True, "fotos_do_catalogo": True, "sobre": "academia", "numeros": True}}, user=adm_p, email=ADMIN)
sql(f"update public.precos_dos_planos p set valor = x.valor, valor_normal = x.valor_normal from json_to_recordset('{precos_antes}') as x(plano text, periodo text, valor numeric, valor_normal numeric) where p.plano = x.plano and p.periodo = x.periodo")
ok(um("select public.limite_de_pessoas('premium') || ',' || public.completo_gratis()") == "10,true", "a configuração volta à de antes")

# ---- 17/12/2026: sem academias inventadas na prévia (SQL 20261217150000_sem_academias_inventadas_na_previa) ----
print("\nSem academias inventadas na prévia")
def limpeza(exemplo, ligado):
    """Roda o SQL numa transação desfeita no fim e diz quais das três academias ficaram."""
    roteiro = f"""
begin;
set client_min_messages = warning;
insert into public.academias (id, name, cidade, status) values
  ('00000000-0000-4000-8000-000000000001', 'Academia Exemplo Pinheiros', 'São Paulo', 'published') on conflict (id) do nothing;
{'' if exemplo else "delete from public.academias where id::text like '00000000-0000-4000-8000-00000000000_';"}
insert into public.academias (name, cidade, status) values ('Fast Tennis Mooca', 'São Paulo', 'published'), ('Academia Cadastrada no Teste', 'São Paulo', 'published');
update public.pagamento_de_teste set ligado = {'true' if ligado else 'false'};
\\i supabase/migrations/20261217150000_sem_academias_inventadas_na_previa.sql
\\pset tuples_only on
\\pset format unaligned
select string_agg(distinct name, '|' order by name) from public.academias where name in ('Academia Exemplo Pinheiros', 'Fast Tennis Mooca', 'Academia Cadastrada no Teste');
rollback;
"""
    r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1"], input=roteiro, capture_output=True, text=True)
    return r.returncode, (r.stdout.strip().splitlines() or [""])[-1], r.stderr
cod, ficou, err = limpeza(True, True)
ok(cod == 0 and ficou == "Fast Tennis Mooca", "no banco de teste (com as de exemplo e o pagamento de teste ligado), saem a de exemplo e a cadastrada no teste; a pesquisada fica — " + repr(ficou) + err[-200:])
cod, ficou, err = limpeza(False, False)
ok(cod == 0 and ficou == "Academia Cadastrada no Teste|Fast Tennis Mooca", "no banco real (sem as de exemplo, pagamento de teste desligado), nada sai — " + repr(ficou) + err[-200:])
cod, ficou, err = limpeza(False, True)
ok(cod == 0 and ficou == "Academia Cadastrada no Teste|Fast Tennis Mooca", "sem as academias de exemplo, nada sai, mesmo com o pagamento de teste ligado")
cod, ficou, err = limpeza(True, False)
ok(cod == 0 and "Academia Cadastrada no Teste" in ficou, "com o pagamento de teste desligado, nada sai, mesmo com as de exemplo")

# ---- 17/12/2026: horários conferidos (SQL 20261217160000_horarios_conferidos) ----
print("\nHorários conferidos")
roteiro = """
begin;
set client_min_messages = warning;
delete from public.academias where name in ('PlayTennis Ipiranga', 'EZ Tennis', 'Winner Tennis Aeroporto', 'PlayTennis Nova Ipiranga');
insert into public.academias (name, cidade, status, source, confirmada, horario) values
  ('PlayTennis Ipiranga', 'São Paulo', 'published', 'custom', false,
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}'),
  ('EZ Tennis', 'São Paulo', 'published', 'custom', false,
   '{"modo": "igual", "nota": "Editado", "semana": {"de": "08:00", "ate": "20:00", "fechado": false}}'),
  ('Winner Tennis Aeroporto', 'São Paulo', 'published', 'custom', true, '{}'),
  ('PlayTennis Nova Ipiranga', 'São Paulo', 'published', 'custom', false, '{}');
\\i supabase/migrations/20261217160000_horarios_conferidos.sql
\\pset tuples_only on
\\pset format unaligned
select string_agg(name || '=' || coalesce(horario->'semana'->>'de', '') || '-' || coalesce(horario->'semana'->>'ate', ''), '|' order by name)
from public.academias where name in ('PlayTennis Ipiranga', 'EZ Tennis', 'Winner Tennis Aeroporto', 'PlayTennis Nova Ipiranga');
rollback;
"""
r = subprocess.run(["psql", BANCO, "-X", "-q", "-v", "ON_ERROR_STOP=1"], input=roteiro, capture_output=True, text=True)
ficou = (r.stdout.strip().splitlines() or [""])[-1]
ok(r.returncode == 0 and ficou == "EZ Tennis=08:00-20:00|PlayTennis Ipiranga=07:00-22:00|PlayTennis Nova Ipiranga=07:00-22:00|Winner Tennis Aeroporto=-",
   "o horário da pesquisa vira o conferido; o editado e o da academia com o selo ficam como estão — " + repr(ficou) + r.stderr[-200:])

print(f"\n{'Tudo certo' if not falhas else str(falhas) + ' falha(s)'}")
sys.exit(1 if falhas else 0)
