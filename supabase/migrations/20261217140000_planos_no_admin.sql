-- Regra 371 (17/12/2026, pedido do Breno: "eu preciso de algum lugar para configurar os planos, preço, vantagens de
-- cada um"; na pergunta, escolheu "Preços e vantagens"): a aba Planos do Admin, como os produtos e as "features" do
-- Stripe (Entitlements): o que a tela diz é o que o site e o banco fazem.
--
--   planos_config        o que cada plano inclui na ficha e na equipe: fotos (1 a 5), pessoas (1 a 50), Instagram,
--                        site e "Reservar online", regra de cancelamento, "Como chegar", a foto de cada opção do
--                        catálogo, o "Sobre a academia" (curto, resumo das avaliações ou o texto da academia), os
--                        números do Desempenho e, no Completo, "grátis por enquanto". Começa igual ao de hoje.
--   pagamento_de_teste() passa a devolver também 'planos' (o site já lê os preços por ela, em toda visita).
--   limite_de_pessoas()  lê planos_config (antes, 1, 5 e 10 fixos).
--   plano_tem_numeros()  os números do Desempenho; numeros_da_academia e numeros_completos_da_academia usam ela.
--   salvar_planos()      só o admin: grava as vantagens e os preços (precos_dos_planos) de uma vez. Para não mudar
--                        o combinado com quem já paga (Termos: aviso com 30 dias), recusa aumentar o preço ou tirar
--                        vantagem de um plano com assinatura paga em andamento.
--   completo_gratis()    o "grátis por enquanto" do Completo. Desligado, escolher_plano recusa o Completo sem
--                        pagamento, e quem sai do Premium sem pagar vai para o Básico (gatilhos em assinaturas).

create table if not exists public.planos_config (
  plano text primary key check (plano in ('basico', 'completo', 'premium')),
  fotos integer not null check (fotos between 1 and 5),
  pessoas integer not null check (pessoas between 1 and 50),
  contatos_extras boolean not null default false,
  cancelamento boolean not null default false,
  chegada boolean not null default false,
  fotos_do_catalogo boolean not null default false,
  sobre text not null default 'curto' check (sobre in ('curto', 'resumo', 'academia')),
  numeros boolean not null default false,
  gratis_por_enquanto boolean not null default false,
  updated_at timestamptz not null default now()
);
insert into public.planos_config (plano, fotos, pessoas, contatos_extras, cancelamento, chegada, fotos_do_catalogo, sobre,
  numeros, gratis_por_enquanto) values
  ('basico', 3, 1, false, false, false, false, 'curto', false, false),
  ('completo', 5, 5, true, true, true, false, 'resumo', false, true),
  ('premium', 5, 10, true, true, true, true, 'academia', true, false)
on conflict (plano) do nothing;
alter table public.planos_config enable row level security;
drop policy if exists "todos leem os planos" on public.planos_config;
create policy "todos leem os planos" on public.planos_config for select to anon, authenticated using (true);
grant select on public.planos_config to anon, authenticated;

create or replace function public.limite_de_pessoas(p_plano text)
returns integer language sql stable set search_path = '' as $$
  select coalesce((select c.pessoas from public.planos_config c where c.plano = coalesce(p_plano, 'basico')),
    case p_plano when 'premium' then 10 when 'completo' then 5 else 1 end);
$$;

create or replace function public.plano_tem_numeros(p_plano text)
returns boolean language sql stable set search_path = '' as $$
  select coalesce((select c.numeros from public.planos_config c where c.plano = coalesce(p_plano, 'basico')),
    p_plano = 'premium');
$$;

create or replace function public.pagamento_de_teste()
returns jsonb language sql stable security definer set search_path = '' as $$
  select jsonb_build_object(
    'ligado', coalesce((select ligado from public.pagamento_de_teste), false),
    'precos', coalesce((select jsonb_object_agg(plano || '_' || periodo, valor) from public.precos_dos_planos), '{}'::jsonb),
    'normais', coalesce((select jsonb_object_agg(plano || '_' || periodo, coalesce(valor_normal, valor)) from public.precos_dos_planos), '{}'::jsonb),
    'planos', coalesce((select jsonb_object_agg(c.plano, to_jsonb(c) - 'plano' - 'updated_at') from public.planos_config c), '{}'::jsonb),
    'planos_em', (select max(c.updated_at) from public.planos_config c));
$$;

-- p_planos: { "basico": { "fotos": 3, "pessoas": 1, ... }, "completo": {...}, "premium": {...} }
-- p_precos: { "completo_mensal": { "valor": 49, "normal": 49 }, "premium_anual": {...}, ... }
create or replace function public.salvar_planos(p_planos jsonb, p_precos jsonb)
returns jsonb language plpgsql security definer set search_path = '' as $$
declare
  k text; v jsonb; c public.planos_config; n integer; antes integer; novo integer; normal integer;
  v_plano text; v_periodo text;
begin
  if not public.eh_admin() then
    raise exception 'Só o admin muda os planos.' using errcode = '42501';
  end if;
  for k, v in select * from jsonb_each(coalesce(p_planos, '{}'::jsonb)) loop
    select * into c from public.planos_config where plano = k;
    if not found then
      raise exception 'Plano desconhecido: %.', k using errcode = '22023';
    end if;
    if coalesce((v->>'fotos')::int, 0) not between 1 and 5 then
      raise exception 'As fotos vão de 1 a 5.' using errcode = '22023';
    end if;
    if coalesce((v->>'pessoas')::int, 0) not between 1 and 50 then
      raise exception 'As pessoas vão de 1 a 50.' using errcode = '22023';
    end if;
    if coalesce(v->>'sobre', '') not in ('curto', 'resumo', 'academia') then
      raise exception 'O "Sobre a academia" é curto, o resumo das avaliações ou o texto da academia.' using errcode = '22023';
    end if;
    -- Tirar vantagem de quem já paga muda o combinado: só com aviso (Termos).
    select count(*) into n from public.assinaturas s
      where s.plano = k and not s.teste and s.encerrada_em is null and s.ate > now();
    if n > 0 and ((v->>'fotos')::int < c.fotos or (v->>'pessoas')::int < c.pessoas
        or (c.contatos_extras and not (v->>'contatos_extras')::boolean)
        or (c.cancelamento and not (v->>'cancelamento')::boolean)
        or (c.chegada and not (v->>'chegada')::boolean)
        or (c.fotos_do_catalogo and not (v->>'fotos_do_catalogo')::boolean)
        or (c.numeros and not (v->>'numeros')::boolean)
        or array_position(array['curto', 'resumo', 'academia'], v->>'sobre') < array_position(array['curto', 'resumo', 'academia'], c.sobre)) then
      raise exception 'O % tem % assinatura(s) paga(s): para tirar uma vantagem, avise as academias com 30 dias de antecedência e mude depois.', public.nome_do_plano(k), n using errcode = '22023';
    end if;
    update public.planos_config set
      fotos = (v->>'fotos')::int, pessoas = (v->>'pessoas')::int,
      contatos_extras = coalesce((v->>'contatos_extras')::boolean, false),
      cancelamento = coalesce((v->>'cancelamento')::boolean, false),
      chegada = coalesce((v->>'chegada')::boolean, false),
      fotos_do_catalogo = coalesce((v->>'fotos_do_catalogo')::boolean, false),
      sobre = v->>'sobre', numeros = coalesce((v->>'numeros')::boolean, false),
      gratis_por_enquanto = k = 'completo' and coalesce((v->>'gratis_por_enquanto')::boolean, false),
      updated_at = now()
    where plano = k;
  end loop;
  for k, v in select * from jsonb_each(coalesce(p_precos, '{}'::jsonb)) loop
    v_plano := split_part(k, '_', 1); v_periodo := split_part(k, '_', 2);
    select valor into antes from public.precos_dos_planos where plano = v_plano and periodo = v_periodo;
    if not found then
      raise exception 'Preço desconhecido: %.', k using errcode = '22023';
    end if;
    novo := (v->>'valor')::int; normal := coalesce((v->>'normal')::int, novo);
    if novo is null or novo < 1 or novo > 10000 or normal < novo or normal > 10000 then
      raise exception 'O preço vai de R$ 1 a R$ 10.000, e o preço normal não fica abaixo do preço de agora.' using errcode = '22023';
    end if;
    if novo > antes then
      select count(*) into n from public.assinaturas s
        where s.plano = v_plano and not s.teste and s.encerrada_em is null and s.ate > now();
      if n > 0 then
        raise exception 'O % tem % assinatura(s) paga(s): para aumentar o preço, avise as academias com 30 dias de antecedência e mude depois.', public.nome_do_plano(v_plano), n using errcode = '22023';
      end if;
    end if;
    update public.precos_dos_planos set valor = novo, valor_normal = normal where plano = v_plano and periodo = v_periodo;
  end loop;
  return public.pagamento_de_teste();
end $$;
revoke all on function public.salvar_planos(jsonb, jsonb) from public, anon;
grant execute on function public.salvar_planos(jsonb, jsonb) to authenticated;

-- Os números do Desempenho pela configuração (antes, só o Premium).
CREATE OR REPLACE FUNCTION public.numeros_da_academia(p_dias integer DEFAULT 30, p_academia uuid DEFAULT NULL::uuid)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
  v_id uuid;
  v_plano text;
  v_hoje date := (now() at time zone 'America/Sao_Paulo')::date;
  v_desde timestamptz;
  v_dias int;
  r jsonb;
begin
  if p_academia is not null and public.eh_admin() then
    v_id := p_academia;
  else
    select academia_id into v_id from public.academia_acessos
      where user_id = auth.uid() limit 1;
  end if;
  if v_id is null then
    raise exception 'Sem acesso aos números dessa academia.' using errcode = '42501';
  end if;
  select coalesce(a.plano, 'basico') into v_plano from public.academias a where a.id = v_id;
  v_desde := (v_hoje - 29) at time zone 'America/Sao_Paulo';
  if not public.plano_tem_numeros(v_plano) then
    return jsonb_build_object('plano', v_plano, 'trancado', true, 'dias', 30,
      'acessos', (select count(*) from public.cliques c
                  where c.academia_id = v_id and c.tipo = 'visualizacao' and c.created_at >= v_desde))
      || case when v_plano = 'completo' then jsonb_build_object('contatos',
           (select count(*) from public.cliques c
            where c.academia_id = v_id and c.tipo in ('whatsapp', 'instagram', 'site', 'reserva') and c.created_at >= v_desde))
         else '{}'::jsonb end;
  end if;
  r := public.numeros_completos_da_academia(p_dias, p_academia);
  v_dias := coalesce((r->>'dias')::int, 30);
  return r || jsonb_build_object('guardaram', public.guardaram_da_academia(v_id,
    case when v_dias = 0 then '-infinity'::timestamptz
      else ((v_hoje - (v_dias - 1)) at time zone 'America/Sao_Paulo') end));
end $function$;

CREATE OR REPLACE FUNCTION public.numeros_completos_da_academia(p_dias integer DEFAULT 30, p_academia uuid DEFAULT NULL::uuid)
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare
  v_id uuid;
  v_plano text;
  v_cidade text;
  v_dias int;
  v_desde timestamptz;
  v_antes timestamptz;
  v_hoje date := (now() at time zone 'America/Sao_Paulo')::date;
  r jsonb;
begin
  -- A academia vê só a dela. O admin pode abrir a de qualquer uma.
  if p_academia is not null and public.eh_admin() then
    v_id := p_academia;
  else
    select academia_id into v_id from public.academia_acessos
      where user_id = auth.uid() limit 1;
  end if;
  if v_id is null then
    raise exception 'Sem acesso aos números dessa academia.' using errcode = '42501';
  end if;
  select coalesce(a.plano, 'basico'), a.cidade into v_plano, v_cidade
    from public.academias a where a.id = v_id;
  -- Regra 371: o plano que tem os números (Admin › Planos) vê o pacote inteiro, como o Premium.
  if public.plano_tem_numeros(v_plano) then v_plano := 'premium'; end if;

  -- Período que o plano libera. 0 = desde o começo (só premium).
  v_dias := case
    when v_plano = 'premium' then case when coalesce(p_dias, 30) <= 0 then 0 else least(p_dias, 3650) end
    when v_plano = 'completo' then least(greatest(coalesce(p_dias, 30), 7), 90)
    else 30 end;
  v_desde := case when v_dias = 0 then '-infinity'::timestamptz
    else ((v_hoje - (v_dias - 1)) at time zone 'America/Sao_Paulo') end;
  v_antes := case when v_dias = 0 then null
    else ((v_hoje - (2 * v_dias - 1)) at time zone 'America/Sao_Paulo') end;

  select jsonb_build_object(
      'plano', v_plano,
      'dias', v_dias,
      'visitas', count(*) filter (where c.tipo = 'visualizacao'),
      'contatos', count(*) filter (where c.tipo in ('whatsapp', 'instagram', 'site', 'reserva')))
    into r
    from public.cliques c
    where c.academia_id = v_id and c.created_at >= v_desde;

  if v_plano in ('completo', 'premium') then
    r := r || jsonb_build_object(
      'canais', (select jsonb_build_object(
          'whatsapp', count(*) filter (where c.tipo = 'whatsapp'),
          'instagram', count(*) filter (where c.tipo = 'instagram'),
          'site', count(*) filter (where c.tipo = 'site'),
          'reserva', count(*) filter (where c.tipo = 'reserva'),
          'compartilhar', count(*) filter (where c.tipo = 'compartilhar'))
        from public.cliques c where c.academia_id = v_id and c.created_at >= v_desde),
      'anterior', case when v_antes is null then null else (select jsonb_build_object(
          'visitas', count(*) filter (where c.tipo = 'visualizacao'),
          'contatos', count(*) filter (where c.tipo in ('whatsapp', 'instagram', 'site', 'reserva')))
        from public.cliques c
        where c.academia_id = v_id and c.created_at >= v_antes and c.created_at < v_desde) end,
      'por_dia', (select coalesce(jsonb_agg(jsonb_build_object(
            'dia', d.dia, 'visitas', coalesce(x.visitas, 0), 'contatos', coalesce(x.contatos, 0))
          order by d.dia), '[]'::jsonb)
        from (select g::date as dia from generate_series(
            (case when v_dias = 0 then coalesce((select min((c.created_at at time zone 'America/Sao_Paulo')::date)
              from public.cliques c where c.academia_id = v_id), v_hoje) else v_hoje - (v_dias - 1) end)::timestamp,
            v_hoje::timestamp, interval '1 day') as g) d
        left join (select (c.created_at at time zone 'America/Sao_Paulo')::date as dia,
            count(*) filter (where c.tipo = 'visualizacao') as visitas,
            count(*) filter (where c.tipo in ('whatsapp', 'instagram', 'site', 'reserva')) as contatos
          from public.cliques c where c.academia_id = v_id and c.created_at >= v_desde
          group by 1) x on x.dia = d.dia),
      'origens', (select coalesce(jsonb_agg(jsonb_build_object('nome', o.nome, 'n', o.n) order by o.n desc, o.nome), '[]'::jsonb)
        from (select coalesce(nullif(c.origem, ''), 'Direto') as nome, count(*) as n
          from public.cliques c
          where c.academia_id = v_id and c.tipo = 'visualizacao' and c.created_at >= v_desde
          group by 1 order by 2 desc limit 8) o),
      'aparelhos', (select coalesce(jsonb_agg(jsonb_build_object('nome', a.nome, 'n', a.n) order by a.n desc, a.nome), '[]'::jsonb)
        from (select coalesce(nullif(c.dispositivo, ''), 'Não informado') as nome, count(*) as n
          from public.cliques c
          where c.academia_id = v_id and c.tipo = 'visualizacao' and c.created_at >= v_desde
          group by 1) a));
  end if;

  if v_plano = 'premium' then
    r := r || jsonb_build_object(
      'regioes', (select coalesce(jsonb_agg(jsonb_build_object('nome', g.nome, 'n', g.n) order by g.n desc, g.nome), '[]'::jsonb)
        from (select c.detalhe as nome, count(*) as n
          from public.cliques c
          where c.academia_id = v_id and c.tipo = 'visualizacao' and c.created_at >= v_desde
            and coalesce(c.detalhe, '') <> ''
          group by 1 order by 2 desc limit 8) g),
      -- Média por academia publicada da mesma cidade, no mesmo período.
      'media_cidade', (select jsonb_build_object(
          'cidade', v_cidade,
          'academias', count(distinct a.id),
          'visitas', round(count(c.*) filter (where c.tipo = 'visualizacao')::numeric / greatest(count(distinct a.id), 1), 1),
          'contatos', round(count(c.*) filter (where c.tipo in ('whatsapp', 'instagram', 'site', 'reserva'))::numeric / greatest(count(distinct a.id), 1), 1))
        from public.academias a
        left join public.cliques c on c.academia_id = a.id and c.created_at >= v_desde
        where a.status = 'published' and v_cidade is not null and a.cidade = v_cidade));
  end if;

  return r;
end $function$;

-- O Completo pago ("grátis por enquanto" desligado em Admin › Planos): ele começa pelo pagamento, em Plano, e quem
-- sai do Premium (ou do mês grátis) sem pagar vai para o Básico. Quem já está no Completo continua nele, sem
-- cobrança, até escolher pagar (Termos: nada é cobrado sem a academia escolher).
create or replace function public.completo_gratis()
returns boolean language sql stable set search_path = '' as $$
  select coalesce((select c.gratis_por_enquanto from public.planos_config c where c.plano = 'completo'), true);
$$;

create or replace function public.depois_sem_completo_gratis()
returns trigger language plpgsql set search_path = '' as $$
begin
  if new.depois = 'completo' and not public.completo_gratis() then
    new.depois := 'basico';
  end if;
  return new;
end $$;
drop trigger if exists depois_sem_completo_gratis on public.assinaturas;
create trigger depois_sem_completo_gratis before insert or update of depois on public.assinaturas
  for each row execute function public.depois_sem_completo_gratis();

create or replace function public.planos_salvos_mudam_o_depois()
returns trigger language plpgsql security definer set search_path = '' as $$
begin
  if new.plano = 'completo' and old.gratis_por_enquanto and not new.gratis_por_enquanto then
    update public.assinaturas set depois = 'basico', updated_at = now()
      where depois = 'completo' and encerrada_em is null;
  end if;
  return new;
end $$;
drop trigger if exists planos_salvos_mudam_o_depois on public.planos_config;
create trigger planos_salvos_mudam_o_depois after update of gratis_por_enquanto on public.planos_config
  for each row execute function public.planos_salvos_mudam_o_depois();

create or replace function public.escolher_plano(p_academia uuid, p_plano text)
returns text
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_antes text;
begin
  if coalesce(p_plano, '') not in ('basico', 'completo', 'premium') then
    raise exception 'Plano inválido.' using errcode = '22023';
  end if;
  if not public.sou_principal_da_academia(p_academia) then
    raise exception 'Só o responsável principal muda o plano da academia.' using errcode = '42501';
  end if;
  select coalesce(plano, 'basico') into v_antes from public.academias where id = p_academia;
  if not found then
    raise exception 'Academia não encontrada.' using errcode = '22023';
  end if;
  if p_plano = 'premium' and v_antes <> 'premium' then
    raise exception 'O Premium começa pelo mês grátis ou pelo pagamento, em Plano.' using errcode = '22023';
  end if;
  if p_plano = 'completo' and v_antes <> 'completo' and not public.completo_gratis() then
    raise exception 'O Completo começa pelo pagamento, em Plano.' using errcode = '22023';
  end if;
  if v_antes <> p_plano then
    update public.assinaturas set encerrada_em = now(), teste = false, updated_at = now()
      where academia_id = p_academia and encerrada_em is null;
    update public.cobrancas_automaticas set desejada = 'cancelada', updated_at = now()
      where academia_id = p_academia and desejada <> 'cancelada';
    perform public.trocar_plano_da_assinatura(p_academia, p_plano);
  end if;
  delete from public.pedidos_de_plano where academia_id = p_academia;
  return p_plano;
end $$;
revoke all on function public.escolher_plano(uuid, text) from public, anon;
grant execute on function public.escolher_plano(uuid, text) to authenticated;
revoke all on function public.depois_sem_completo_gratis() from public, anon, authenticated;
revoke all on function public.planos_salvos_mudam_o_depois() from public, anon, authenticated;
