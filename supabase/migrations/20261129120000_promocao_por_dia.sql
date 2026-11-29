-- Regra 342 (29/11/2026): a promoção na ficha passa a ser por dia, em pacotes
-- ("R$ 1,50 por dia de promoção na ficha. E se vai aumentando os dias,
-- diminui o valor"). Como o desconto semanal e mensal do Airbnb e os
-- destaques da OLX: quanto mais dias, menor o preço do dia.
--   * Pacotes (o admin muda em leilao_config.pacotes_promocao): 10 dias
--     R$ 15, 20 dias R$ 26, 30 dias R$ 33, 60 dias R$ 60 e 90 dias R$ 81.
--   * Premium: 15% a menos em todos ("siga com tudo a 15% e não precisa
--     arredondar; se for arredondar, arredonda para 1 centavo a mais").
--   * A 1ª promoção de cada academia pode ter 7 dias grátis
--     (leilao_config.dias_gratis_promocao; promocoes_gratis_usadas).
--   * Os créditos passam a ter centavos (academias.envios_de_aviso e
--     promocoes.pago em numeric(12,2)).
--   * Encerrar devolve os dias que faltam, pelo preço por dia pago.
-- As funções antigas (salvar_promocao, promover, apagar_promocao) continuam
-- com a mesma assinatura, para o site de antes não quebrar na hora da
-- publicação; as novas são *_por_dias e encerrar_promocao.
-- Pode rodar de novo sem estragar.

-- Créditos com centavos --------------------------------------------------------
alter table public.academias alter column envios_de_aviso type numeric(12,2);
alter table public.promocoes alter column pago type numeric(12,2);
alter table public.promocoes add column if not exists dias integer not null default 0;
alter table public.promocoes add column if not exists dias_gratis integer not null default 0;

-- Os pacotes ------------------------------------------------------------------
alter table public.leilao_config add column if not exists pacotes_promocao jsonb not null
  default '[{"dias": 10, "preco": 15}, {"dias": 20, "preco": 26}, {"dias": 30, "preco": 33}, {"dias": 60, "preco": 60}, {"dias": 90, "preco": 81}]'::jsonb;
alter table public.leilao_config add column if not exists dias_gratis_promocao integer not null default 7;
alter table public.leilao_config drop constraint if exists leilao_config_dias_gratis_ok;
alter table public.leilao_config add constraint leilao_config_dias_gratis_ok check (dias_gratis_promocao between 0 and 30);

create table if not exists public.promocoes_gratis_usadas (
  academia_id uuid primary key references public.academias (id) on delete cascade,
  usada_em timestamptz not null default now()
);
alter table public.promocoes_gratis_usadas enable row level security;
revoke all on public.promocoes_gratis_usadas from anon, authenticated;

-- "R$ 15" ou "R$ 12,75", para as mensagens.
create or replace function public.reais(v numeric)
returns text
language sql
immutable
set search_path = ''
as $$
  select 'R$ ' || case when coalesce(v, 0) = trunc(coalesce(v, 0))
                       then translate(to_char(coalesce(v, 0), 'FM999,999,990'), ',', '.')
                       else translate(to_char(coalesce(v, 0), 'FM999,999,990.00'), ',.', '.,') end;
$$;

-- Os créditos com centavos (a de inteiros continua para quem já a chama).
create or replace function public.mexer_creditos(p_academia uuid, p_delta numeric)
returns void
language plpgsql
security definer
set search_path = ''
as $$
begin
  perform set_config('guiatennis.gastar_envio', p_academia::text, true);
  update public.academias set envios_de_aviso = greatest(envios_de_aviso + coalesce(p_delta, 0), 0) where id = p_academia;
  perform set_config('guiatennis.gastar_envio', '', true);
end $$;
revoke all on function public.mexer_creditos(uuid, numeric) from public, anon, authenticated;

-- O preço do pacote para a academia: o Premium paga 15% a menos, arredondado
-- para o centavo de cima.
create or replace function public.preco_do_pacote(a public.academias, p_dias integer)
returns numeric
language sql
stable
set search_path = ''
as $$
  select case when coalesce(a.plano, 'basico') = 'premium'
              then ceil(x.preco * (1 - c.desconto_premium) * 100) / 100
              else x.preco end
  from public.leilao_config c, jsonb_to_recordset(c.pacotes_promocao) as x(dias integer, preco numeric)
  where c.id = 1 and x.dias = p_dias
  limit 1;
$$;
revoke all on function public.preco_do_pacote(public.academias, integer) from public, anon, authenticated;

-- Os pacotes na tela de Promoções (e, sem academia, para o admin).
create or replace function public.pacotes_da_promocao(p_academia uuid default null)
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  a public.academias;
  c public.leilao_config;
  v_dia numeric;
  v_gratis boolean;
begin
  select * into c from public.leilao_config where id = 1;
  if p_academia is null then
    if not public.eh_admin() then
      raise exception 'Entre na conta da academia.' using errcode = '42501';
    end if;
    return jsonb_build_object('pacotes', c.pacotes_promocao, 'dias_gratis', c.dias_gratis_promocao,
      'desconto_premium', c.desconto_premium);
  end if;
  if not public.posso(p_academia, 'promocoes') then
    raise exception 'Entre na conta da academia.' using errcode = '42501';
  end if;
  select * into a from public.academias where id = p_academia;
  -- O preço regular do dia é o do menor pacote (R$ 1,50).
  select x.preco / x.dias into v_dia
    from jsonb_to_recordset(c.pacotes_promocao) as x(dias integer, preco numeric)
    where x.dias > 0 order by x.dias limit 1;
  v_gratis := c.dias_gratis_promocao > 0
    and not exists (select 1 from public.promocoes_gratis_usadas where academia_id = p_academia);
  return jsonb_build_object(
    'pacotes', coalesce((select jsonb_agg(jsonb_build_object('dias', x.dias, 'preco', public.preco_do_pacote(a, x.dias),
        'cheio', x.preco, 'regular', round(x.dias * coalesce(v_dia, 0), 2)) order by x.dias)
      from jsonb_to_recordset(c.pacotes_promocao) as x(dias integer, preco numeric)), '[]'::jsonb),
    'preco_dia', round(coalesce(v_dia, 0), 2),
    'dias_gratis', case when v_gratis then c.dias_gratis_promocao else 0 end,
    'desconto_premium', c.desconto_premium,
    'premium', coalesce(a.plano, 'basico') = 'premium',
    'limite_dias', 180);
end $$;
revoke all on function public.pacotes_da_promocao(uuid) from public, anon;
grant execute on function public.pacotes_da_promocao(uuid) to authenticated;

-- O admin muda os pacotes e os dias grátis.
create or replace function public.mudar_pacotes_da_promocao(p_pacotes jsonb, p_dias_gratis integer)
returns jsonb
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_lista jsonb;
begin
  if not public.eh_admin() then
    raise exception 'Só o admin muda os pacotes da promoção.' using errcode = '42501';
  end if;
  if jsonb_typeof(p_pacotes) <> 'array' or jsonb_array_length(p_pacotes) < 1 or jsonb_array_length(p_pacotes) > 8 then
    raise exception 'Informe de 1 a 8 pacotes.' using errcode = '22023';
  end if;
  if exists (select 1 from jsonb_to_recordset(p_pacotes) as x(dias integer, preco numeric)
             where x.dias is null or x.dias < 1 or x.dias > 180 or x.preco is null or x.preco < 0 or x.preco > 10000
                or x.preco <> round(x.preco, 2)) then
    raise exception 'Cada pacote vai de 1 a 180 dias, com preço de R$ 0 a R$ 10.000 (até os centavos).' using errcode = '22023';
  end if;
  if (select count(distinct x.dias) from jsonb_to_recordset(p_pacotes) as x(dias integer, preco numeric)) <> jsonb_array_length(p_pacotes) then
    raise exception 'Dois pacotes com os mesmos dias.' using errcode = '22023';
  end if;
  if p_dias_gratis is null or p_dias_gratis < 0 or p_dias_gratis > 30 then
    raise exception 'Os dias grátis da 1ª promoção vão de 0 a 30.' using errcode = '22023';
  end if;
  select jsonb_agg(jsonb_build_object('dias', x.dias, 'preco', x.preco) order by x.dias) into v_lista
    from jsonb_to_recordset(p_pacotes) as x(dias integer, preco numeric);
  update public.leilao_config set pacotes_promocao = v_lista, dias_gratis_promocao = p_dias_gratis, updated_at = now() where id = 1;
  return jsonb_build_object('pacotes', v_lista, 'dias_gratis', p_dias_gratis);
end $$;
revoke all on function public.mudar_pacotes_da_promocao(jsonb, integer) from public, anon;
grant execute on function public.mudar_pacotes_da_promocao(jsonb, integer) to authenticated;

-- Salvar a promoção por dias: nova, reaberta ou somando dias à de agora.
-- p_dias = 0 numa promoção valendo muda só o texto, sem custo.
create or replace function public.salvar_promocao_por_dias(
  p_academia uuid, p_id uuid, p_titulo text, p_detalhes text, p_dias integer, p_gratis boolean default false)
returns jsonb
language plpgsql
security definer
set search_path = ''
as $$
declare
  a public.academias;
  p public.promocoes;
  cfg public.leilao_config;
  v_id uuid := p_id;
  v_hoje date := public.hoje_em_brasilia();
  v_titulo text := btrim(coalesce(p_titulo, ''));
  v_detalhes text := nullif(btrim(coalesce(p_detalhes, '')), '');
  v_dias integer := coalesce(p_dias, 0);
  v_gratis integer := 0;
  v_nova boolean;
  v_preco numeric := 0;
  v_ate date;
begin
  if not exists (select 1 from public.academia_vinculos
                 where user_id = auth.uid() and academia_id = p_academia) then
    raise exception 'A sua conta não administra essa academia.' using errcode = '42501';
  end if;
  perform public.exigir_funcao(p_academia, 'promocoes');
  select * into a from public.academias where id = p_academia;
  if not found then
    raise exception 'Academia não encontrada.' using errcode = '22023';
  end if;
  if not public.promocoes_liberadas(a) then
    raise exception 'As promoções na ficha são dos planos Completo e Premium.' using errcode = '42501';
  end if;
  if a.status <> 'published' then
    raise exception 'A academia ainda está em análise: a promoção pode ser criada quando ela estiver no ar.' using errcode = '22023';
  end if;
  if char_length(v_titulo) < 3 or char_length(v_titulo) > 30 then
    raise exception 'Escreva a promoção em até 30 letras (por exemplo, "Primeira aula grátis").' using errcode = '22023';
  end if;
  if char_length(coalesce(v_detalhes, '')) > 150 then
    raise exception 'Os detalhes cabem em até 150 letras.' using errcode = '22023';
  end if;
  if v_dias < 0 then
    raise exception 'Escolha um dos pacotes.' using errcode = '22023';
  end if;
  if v_id is not null then
    select * into p from public.promocoes where id = v_id and academia_id = p_academia;
    if not found then
      raise exception 'Promoção não encontrada.' using errcode = '22023';
    end if;
  end if;
  v_nova := v_id is null or p.valida_ate < v_hoje;
  if v_nova and v_dias < 1 and not coalesce(p_gratis, false) then
    raise exception 'Escolha um dos pacotes.' using errcode = '22023';
  end if;
  if exists (select 1 from public.promocoes
             where academia_id = p_academia and valida_ate >= v_hoje
               and (v_id is null or id <> v_id))
     and v_nova then
    raise exception 'A academia já tem uma promoção valendo. Altere ou encerre a de agora para publicar outra.' using errcode = '22023';
  end if;
  select * into cfg from public.leilao_config where id = 1;
  if coalesce(p_gratis, false) then
    -- Os dias grátis valem uma vez por academia, para a 1ª promoção.
    if not v_nova or cfg.dias_gratis_promocao < 1
       or exists (select 1 from public.promocoes_gratis_usadas where academia_id = p_academia) then
      raise exception 'Os dias grátis valem só para a 1ª promoção da academia. Escolha um dos pacotes.' using errcode = '22023';
    end if;
    v_dias := cfg.dias_gratis_promocao;
    v_gratis := v_dias;
  elsif v_dias > 0 then
    v_preco := public.preco_do_pacote(a, v_dias);
    if v_preco is null then
      raise exception 'Escolha um dos pacotes.' using errcode = '22023';
    end if;
  end if;
  v_ate := case when v_dias = 0 then p.valida_ate
                when v_nova then v_hoje + v_dias - 1
                else p.valida_ate + v_dias end;
  if v_dias > 0 and v_ate > v_hoje + 179 then
    raise exception 'A promoção vale no máximo 180 dias à frente. Escolha um pacote menor.' using errcode = '22023';
  end if;
  if v_preco > coalesce(a.envios_de_aviso, 0) then
    raise exception 'A academia tem % de créditos. Compre créditos ou escolha um pacote menor.', public.reais(coalesce(a.envios_de_aviso, 0)) using errcode = '22023';
  end if;
  if v_preco > 0 then
    perform public.mexer_creditos(p_academia, -v_preco);
  end if;
  if v_gratis > 0 then
    insert into public.promocoes_gratis_usadas (academia_id) values (p_academia) on conflict (academia_id) do nothing;
  end if;
  if v_id is null then
    insert into public.promocoes (academia_id, titulo, detalhes, valida_ate, criada_por, semanas, dias, dias_gratis, pago)
      values (p_academia, v_titulo, v_detalhes, v_ate, auth.uid(), 0, v_dias, v_gratis, v_preco)
      returning id into v_id;
  elsif v_nova then
    -- Reabrir conta do zero: os dias e o pago de antes já acabaram.
    update public.promocoes
      set titulo = v_titulo, detalhes = v_detalhes, valida_ate = v_ate, semanas = 0, dias = v_dias,
          dias_gratis = v_gratis, pago = v_preco, created_at = now(), updated_at = now()
      where id = v_id;
  else
    -- Somar dias (a de semanas, de antes, passa a contar em dias).
    update public.promocoes
      set titulo = v_titulo, detalhes = v_detalhes, valida_ate = v_ate,
          dias = case when dias = 0 then 7 * semanas else dias end + v_dias,
          pago = pago + v_preco, updated_at = now()
      where id = v_id;
  end if;
  return jsonb_build_object('id', v_id, 'valida_ate', v_ate, 'pago', v_preco, 'dias', v_dias, 'gratis', v_gratis > 0,
    'creditos', (select envios_de_aviso from public.academias where id = p_academia));
end $$;
revoke all on function public.salvar_promocao_por_dias(uuid, uuid, text, text, integer, boolean) from public, anon;
grant execute on function public.salvar_promocao_por_dias(uuid, uuid, text, text, integer, boolean) to authenticated;

-- Promover por dias: a promoção na ficha e o destaque na busca, num
-- pagamento só (o resto é o promover de antes, SQL 20261123130000).
create or replace function public.promover_por_dias(
  p_academia uuid, p_id uuid, p_titulo text, p_detalhes text, p_dias integer, p_alcance integer, p_gratis boolean default false)
returns jsonb
language plpgsql
security definer
set search_path = ''
as $$
declare
  r jsonb;
  v_id uuid;
  v_alcance integer := coalesce(p_alcance, 0);
  v_saldo numeric;
begin
  if v_alcance < 0 or v_alcance > 5000 or (v_alcance > 0 and v_alcance < 10) then
    raise exception 'O alcance vai de R$ 10 a R$ 5.000 (ou nenhum).' using errcode = '22023';
  end if;
  r := public.salvar_promocao_por_dias(p_academia, p_id, p_titulo, p_detalhes, p_dias, p_gratis);
  v_id := (r ->> 'id')::uuid;
  if v_alcance > 0 then
    select coalesce(envios_de_aviso, 0) into v_saldo from public.academias where id = p_academia;
    if v_alcance > v_saldo then
      raise exception 'A academia tem % de créditos. Compre créditos ou escolha um alcance menor.', public.reais(v_saldo) using errcode = '22023';
    end if;
    perform public.mexer_creditos(p_academia, -v_alcance::numeric);
    update public.promocoes set alcance = alcance + v_alcance, alcance_devolvido_em = null, updated_at = now() where id = v_id;
  end if;
  return r || jsonb_build_object('alcance', v_alcance, 'pago', coalesce((r ->> 'pago')::numeric, 0) + v_alcance,
    'creditos', (select envios_de_aviso from public.academias where id = p_academia));
end $$;
revoke all on function public.promover_por_dias(uuid, uuid, text, text, integer, integer, boolean) from public, anon;
grant execute on function public.promover_por_dias(uuid, uuid, text, text, integer, integer, boolean) to authenticated;

-- As de semanas (site de antes): mudar o texto continua; semanas novas pedem
-- para atualizar a página.
create or replace function public.salvar_promocao(
  p_academia uuid, p_id uuid, p_titulo text, p_detalhes text, p_semanas integer)
returns jsonb
language plpgsql
security definer
set search_path = ''
as $$
begin
  if coalesce(p_semanas, 0) <> 0 then
    raise exception 'A promoção agora é por dias. Atualize a página para ver os pacotes.' using errcode = '22023';
  end if;
  return public.salvar_promocao_por_dias(p_academia, p_id, p_titulo, p_detalhes, 0);
end $$;

create or replace function public.promover(p_academia uuid, p_id uuid, p_titulo text, p_detalhes text, p_semanas integer, p_alcance integer)
returns jsonb
language plpgsql
security definer
set search_path = ''
as $$
begin
  if coalesce(p_semanas, 0) <> 0 then
    raise exception 'A promoção agora é por dias. Atualize a página para ver os pacotes.' using errcode = '22023';
  end if;
  return public.promover_por_dias(p_academia, p_id, p_titulo, p_detalhes, 0, p_alcance);
end $$;

-- A estimativa do destaque na busca, no período em dias (o resto é o de
-- antes, SQL 20261123130000).
create or replace function public.estimativa_de_alcance_por_dias(p_academia uuid, p_alcance integer, p_dias integer, p_promocao uuid default null)
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  a public.academias;
  p public.promocoes;
  v_regiao text;
  v_dias integer;
  v_v integer;
  v_outros numeric;
  v_minimo numeric;
  v_d numeric;
  v_fator numeric := 1;
  v_preco numeric;
  v_parte numeric;
  v_por_dia numeric;
  v_sugerido numeric;
begin
  if not public.posso(p_academia, 'promocoes') then
    raise exception 'Entre na conta da academia.' using errcode = '42501';
  end if;
  select * into a from public.academias where id = p_academia;
  v_regiao := public.regiao_da_academia(a);
  if v_regiao is null then
    return jsonb_build_object('sem_bairro', true);
  end if;
  v_dias := case when coalesce(p_dias, 0) > 0 then p_dias else 7 end;
  if p_promocao is not null then
    select * into p from public.promocoes where id = p_promocao and academia_id = p_academia;
    if found and p.valida_ate >= public.hoje_em_brasilia() then
      v_dias := (p.valida_ate - public.hoje_em_brasilia() + 1) + greatest(coalesce(p_dias, 0), 0);
    end if;
  end if;
  if coalesce(a.plano, 'basico') = 'premium' then
    v_fator := 1 - (select desconto_premium from public.leilao_config where id = 1);
  end if;
  v_v := public.exibicoes_do_bairro(v_regiao);
  v_outros := public.orcamentos_do_bairro(v_regiao, p_promocao);
  v_minimo := (select preco_mil_faixa from public.leilao_config where id = 1) / 1000.0;
  v_d := coalesce(p_alcance, 0)::numeric / v_dias;
  v_preco := greatest(v_minimo, v_outros / v_v);
  v_parte := case when v_outros + v_d > 0 then v_d / (v_outros + v_d) else 0 end;
  v_por_dia := least(v_v * v_parte, v_d / (v_preco * v_fator));
  v_sugerido := ceil(greatest(v_outros / 3, 0.25 * v_v * v_minimo) * v_fator * v_dias / 5) * 5;
  return jsonb_build_object('bairro', public.nome_da_regiao(a), 'exibicoes_dia', v_v, 'preco_mil', round(v_preco * v_fator * 1000, 2),
    'dias', v_dias, 'exibicoes_min', floor(v_por_dia * v_dias * 0.8), 'exibicoes_max', ceil(v_por_dia * v_dias * 1.2),
    'parte', round(v_parte, 3), 'sugerido', v_sugerido, 'gasto_estimado', round(least(coalesce(p_alcance, 0), v_por_dia * v_dias * v_preco * v_fator), 2), 'concorrentes', (select count(*) from public.promocoes x join public.academias y on y.id = x.academia_id
      where public.regiao_da_academia(y) = v_regiao and x.alcance > x.alcance_gasto and x.valida_ate >= public.hoje_em_brasilia()
        and (p_promocao is null or x.id <> p_promocao) and x.academia_id <> p_academia));
end $$;
revoke all on function public.estimativa_de_alcance_por_dias(uuid, integer, integer, uuid) from public, anon;
grant execute on function public.estimativa_de_alcance_por_dias(uuid, integer, integer, uuid) to authenticated;

-- Encerrar: devolve os dias pagos que ainda não começaram, pelo preço por dia
-- pago (os grátis vêm primeiro, então o que falta é pago), e o alcance que
-- sobrou, com os centavos (arredondados para o centavo de cima, sem passar do
-- que foi pago).
create or replace function public.encerrar_promocao(p_id uuid)
returns numeric
language plpgsql
security definer
set search_path = ''
as $$
declare
  p public.promocoes;
  v_hoje date := public.hoje_em_brasilia();
  v_volta numeric := 0;
  v_pagos integer;
begin
  select * into p from public.promocoes where id = p_id;
  if not found then
    return 0;
  end if;
  if not public.eh_admin() and not exists (select 1 from public.academia_vinculos
                 where user_id = auth.uid() and academia_id = p.academia_id) then
    raise exception 'A sua conta não administra essa academia.' using errcode = '42501';
  end if;
  if not public.eh_admin() then
    perform public.exigir_funcao(p.academia_id, 'promocoes');
  end if;
  if p.valida_ate >= v_hoje and p.pago > 0 then
    if p.dias > 0 then
      v_pagos := p.dias - p.dias_gratis;
      if v_pagos > 0 then
        v_volta := least(p.pago, ceil(p.pago * least(p.valida_ate - v_hoje, v_pagos) / v_pagos * 100) / 100);
      end if;
    elsif p.semanas > 0 then
      v_volta := least(p.pago, ((p.valida_ate - v_hoje) / 7) * floor(p.pago / p.semanas));
    end if;
  end if;
  if p.alcance_devolvido_em is null and p.alcance > p.alcance_gasto then
    v_volta := v_volta + ceil((p.alcance - p.alcance_gasto) * 100) / 100;
  end if;
  if v_volta > 0 then
    perform public.mexer_creditos(p.academia_id, v_volta);
  end if;
  update public.lances set situacao = 'cancelado', updated_at = now() where promocao_id = p_id and situacao = 'aberto';
  delete from public.promocoes where id = p_id;
  return v_volta;
end $$;
revoke all on function public.encerrar_promocao(uuid) from public, anon;
grant execute on function public.encerrar_promocao(uuid) to authenticated;

-- A de antes (site de antes): a mesma conta, em reais inteiros na resposta.
create or replace function public.apagar_promocao(p_id uuid)
returns integer
language plpgsql
security definer
set search_path = ''
as $$
begin
  return floor(public.encerrar_promocao(p_id))::integer;
end $$;

-- A lista de promoções da academia, com os dias e o pago em centavos.
drop function if exists public.promocoes_da_minha_academia(uuid);
create function public.promocoes_da_minha_academia(p_academia uuid)
returns table (id uuid, titulo text, detalhes text, valida_ate date, valendo boolean,
               avisados integer, avisada_em timestamptz, created_at timestamptz,
               semanas integer, pago numeric, dias integer, dias_gratis integer)
language sql
stable
security definer
set search_path = ''
as $$
  select p.id, p.titulo, p.detalhes, p.valida_ate, p.valida_ate >= public.hoje_em_brasilia(),
         p.avisados, p.avisada_em, p.created_at, p.semanas, p.pago, p.dias, p.dias_gratis
  from public.promocoes p
  where p.academia_id = p_academia
    and (public.eh_admin() or exists (select 1 from public.academia_vinculos v
                                      where v.user_id = auth.uid() and v.academia_id = p_academia))
  order by p.valida_ate >= public.hoje_em_brasilia() desc, p.valida_ate desc, p.created_at desc
  limit 30;
$$;
revoke all on function public.promocoes_da_minha_academia(uuid) from public, anon;
grant execute on function public.promocoes_da_minha_academia(uuid) to authenticated;

-- As promoções no ar para o admin, com os dias.
create or replace function public.promocoes_do_admin()
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $$
begin
  if not public.eh_admin() then
    raise exception 'Só o admin vê as promoções.' using errcode = '42501';
  end if;
  return coalesce((select jsonb_agg(jsonb_build_object('id', p.id, 'academia_id', a.id, 'academia', a.name, 'bairro', a.bairro, 'cidade', a.cidade,
      'plano', coalesce(a.plano, 'basico'), 'instagram', a.instagram, 'titulo', p.titulo, 'detalhes', p.detalhes, 'valida_ate', p.valida_ate,
      'semanas', p.semanas, 'dias', p.dias, 'dias_gratis', p.dias_gratis, 'pago', p.pago, 'alcance', p.alcance, 'gasto', round(p.alcance_gasto, 2),
      'exibicoes', p.exibicoes, 'toques', p.toques,
      'emails', (select coalesce(sum(l.avisados), 0) from public.lances l where l.promocao_id = p.id))
      order by p.alcance + p.pago desc, p.created_at desc)
    from public.promocoes p join public.academias a on a.id = p.academia_id
    where p.valida_ate >= public.hoje_em_brasilia() - 7), '[]'::jsonb);
end $$;

-- O relógio do alcance devolve o que sobrou com os centavos (o resto é o de
-- antes, SQL 20261123130000).
create or replace function public.rodar_alcance()
returns void
language plpgsql
security definer
set search_path = ''
as $$
declare
  p record;
  v_hoje date := public.hoje_em_brasilia();
  v_fecha timestamptz := public.proximo_fechamento();
  v_minimo integer := (select lance_minimo from public.leilao_config where id = 1);
  v_semanas integer;
  v_valor integer;
  v_volta numeric;
begin
  for p in select * from public.promocoes where valida_ate < v_hoje and alcance > alcance_gasto and alcance_devolvido_em is null loop
    v_volta := ceil((p.alcance - p.alcance_gasto) * 100) / 100;
    if v_volta > 0 then
      perform public.mexer_creditos(p.academia_id, v_volta);
    end if;
    update public.promocoes set alcance_devolvido_em = now() where id = p.id;
  end loop;
  for p in select x.*, a.plano as plano_da_academia, public.regiao_da_academia(a) as regiao_da_academia, public.nome_da_regiao(a) as nome_da_regiao
           from public.promocoes x join public.academias a on a.id = x.academia_id
           where x.valida_ate >= v_hoje and x.alcance > x.alcance_gasto and coalesce(a.plano, 'basico') = 'premium'
             and public.academia_no_ar(a) and public.regiao_da_academia(a) is not null
             and not exists (select 1 from public.lances l where l.academia_id = x.academia_id and l.fecha_em = v_fecha) loop
    v_semanas := greatest(1, ceil((p.valida_ate - v_hoje + 1) / 7.0)::integer);
    v_valor := floor((p.alcance - p.alcance_gasto) / v_semanas)::integer;
    if v_valor < v_minimo then
      continue;
    end if;
    begin
      insert into public.lances (academia_id, regiao, regiao_nome, fecha_em, titulo, mensagem, valor, criado_por, promocao_id)
        values (p.academia_id, p.regiao_da_academia, p.nome_da_regiao, v_fecha, p.titulo, coalesce(p.detalhes, p.titulo), v_valor, p.criada_por, p.id);
    exception when others then
      raise warning 'alcance: o lance da promoção % não entrou (%).', p.id, sqlerrm;
    end;
  end loop;
end $$;
revoke all on function public.rodar_alcance() from public, anon, authenticated;

-- A devolução sugerida dos créditos, com os centavos do saldo (o resto é o de
-- antes, SQL 20261123120000).
create or replace function public.estorno_sugerido(p_compra uuid)
returns jsonb
language plpgsql
stable
security definer
set search_path = ''
as $$
declare
  c public.compras_de_creditos;
  v_recebidos integer;
  v_saldo numeric;
  v_nao_usados numeric;
  v_pago numeric;
  v_sugerido numeric := 0;
  v_regra text;
  v_meses integer;
  v_mensal integer;
begin
  select * into c from public.compras_de_creditos where id = p_compra;
  if not found then
    raise exception 'Compra não encontrada.' using errcode = '22023';
  end if;
  if not (public.eh_admin() or public.posso(c.academia_id, 'pagamentos') or coalesce(auth.role(), '') = 'service_role') then
    raise exception 'Entre na conta da academia.' using errcode = '42501';
  end if;
  v_pago := coalesce(c.valor_pago, c.valor) - c.valor_estornado;
  if c.situacao <> 'paga' or v_pago <= 0 then
    return jsonb_build_object('valor_pago', c.valor, 'restante', 0, 'sugerido', 0, 'regra', 'Compra sem valor a devolver.');
  end if;
  if c.tipo = 'plano' then
    if c.paga_em > now() - interval '7 days' then
      v_sugerido := v_pago;
      v_regra := 'Até 7 dias depois do pagamento, a devolução é integral.';
    elsif c.periodo = 'anual' then
      select valor into v_mensal from public.precos_dos_planos where plano = c.plano and periodo = 'mensal';
      v_meses := ceil(extract(epoch from (now() - c.paga_em)) / (30.44 * 86400))::integer;
      v_sugerido := greatest(0, v_pago - v_meses * coalesce(v_mensal, 0));
      v_regra := 'No anual, os meses que faltam, com os ' || v_meses || ' meses usados pelo preço do mensal.';
    else
      v_regra := 'Depois de 7 dias, o mensal não tem devolução: o plano fica até o fim do mês pago.';
    end if;
    return jsonb_build_object('tipo', 'plano', 'valor_pago', c.valor, 'restante', v_pago, 'sugerido', round(v_sugerido, 2), 'regra', v_regra);
  end if;
  v_recebidos := public.creditos_da_compra(c) - c.creditos_tirados;
  select coalesce(envios_de_aviso, 0) into v_saldo from public.academias where id = c.academia_id;
  v_nao_usados := greatest(0, least(v_saldo, v_recebidos));
  if v_recebidos > 0 then
    v_sugerido := floor(v_pago * v_nao_usados / v_recebidos * 100) / 100;
  end if;
  return jsonb_build_object('tipo', 'creditos', 'valor_pago', c.valor, 'restante', v_pago, 'creditos_recebidos', v_recebidos,
    'creditos_nao_usados', v_nao_usados, 'sugerido', v_sugerido,
    'regra', case when v_nao_usados >= v_recebidos then 'Nenhum crédito desta compra foi usado: a devolução é integral.'
                  else 'Devolução dos créditos ainda não usados (' || public.reais(v_nao_usados) || ' de ' || public.reais(v_recebidos) || '). Créditos usados não são devolvidos.' end);
end $$;

-- O lance do Premium com os créditos em reais ("R$ 12,75", não "12.75"); o resto
-- é o de antes, SQL 20261029190000.
create or replace function public.dar_lance(p_academia uuid, p_titulo text, p_mensagem text, p_valor integer)
returns jsonb
language plpgsql
security definer
set search_path = ''
as $$
declare
  a public.academias;
  cfg public.leilao_config;
  v_regiao text;
  v_fecha timestamptz := public.proximo_fechamento();
  v_titulo text := btrim(coalesce(p_titulo, ''));
  v_mensagem text := btrim(coalesce(p_mensagem, ''));
  l public.lances;
begin
  if not exists (select 1 from public.academia_vinculos
                 where user_id = auth.uid() and academia_id = p_academia) then
    raise exception 'A sua conta não administra essa academia.' using errcode = '42501';
  end if;
  perform public.exigir_funcao(p_academia, 'promocoes');
  select * into a from public.academias where id = p_academia;
  if not found then
    raise exception 'Academia não encontrada.' using errcode = '22023';
  end if;
  if coalesce(a.plano, 'basico') <> 'premium' then
    raise exception 'O leilão de promoções é do plano Premium.' using errcode = '42501';
  end if;
  if not public.academia_no_ar(a) then
    raise exception 'A academia precisa estar no ar para entrar no leilão.' using errcode = '22023';
  end if;
  v_regiao := public.regiao_da_academia(a);
  if v_regiao is null then
    raise exception 'Para entrar no leilão, a ficha precisa do bairro e da cidade.' using errcode = '22023';
  end if;
  if char_length(v_titulo) < 3 or char_length(v_titulo) > 30 then
    raise exception 'Escreva a promoção em até 30 letras (por exemplo, "Primeira aula grátis").' using errcode = '22023';
  end if;
  if char_length(v_mensagem) < 10 or char_length(v_mensagem) > 300 then
    raise exception 'A mensagem precisa ter de 10 a 300 letras.' using errcode = '22023';
  end if;
  select * into cfg from public.leilao_config where id = 1;
  if p_valor is null or p_valor < cfg.lance_minimo then
    raise exception 'O lance mínimo é de R$ %.', cfg.lance_minimo using errcode = '22023';
  end if;
  if p_valor > 100000 then
    raise exception 'O lance passa do limite.' using errcode = '22023';
  end if;
  if p_valor > coalesce(a.envios_de_aviso, 0) then
    raise exception 'A academia tem % de créditos. Compre créditos ou dê um lance menor.', public.reais(coalesce(a.envios_de_aviso, 0)) using errcode = '22023';
  end if;
  insert into public.lances (academia_id, regiao, regiao_nome, fecha_em, titulo, mensagem, valor, criado_por)
    values (p_academia, v_regiao, public.nome_da_regiao(a), v_fecha, v_titulo, v_mensagem, p_valor, auth.uid())
    on conflict (academia_id, fecha_em) do update
      set titulo = excluded.titulo, mensagem = excluded.mensagem, valor = excluded.valor,
          regiao = excluded.regiao, regiao_nome = excluded.regiao_nome, updated_at = now()
      where public.lances.situacao = 'aberto'
    returning * into l;
  if l.id is null then
    raise exception 'O leilão desta semana já fechou.' using errcode = '22023';
  end if;
  return public.lance_em_json(l);
end $$;

notify pgrst, 'reload schema';
