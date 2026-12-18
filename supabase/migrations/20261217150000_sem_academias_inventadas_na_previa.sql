-- Sem academias inventadas na prévia (17/12/2026, pedido do Breno: "tire as academias fakes da prévia").
-- O banco de teste nasceu com as academias de exemplo do supabase/seed.sql (nomes com "Exemplo", telefones que
-- não existem) e guardou as fichas cadastradas nos testes da prévia. Saem todas: fica só o que os SQL de pesquisa
-- gravaram (as 48 academias e quadras públicas de verdade, pelo nome), como no guiatennis.com.br. As avaliações,
-- os cliques, os acessos e o resto de cada ficha saem junto (on delete cascade).
--
-- Só no banco de teste: o apagamento exige as academias de exemplo (ids 00000000-0000-4000-8000-00000000000_, que o
-- seed.sql se recusa a gravar num banco com academia de verdade) e o pagamento de teste ligado (o aplicar.sh desliga
-- no banco real a cada rodada). No banco real, as duas condições são falsas e nada muda.

do $$
declare
  v_nomes text;
  v_total int;
begin
  if not exists (select 1 from public.academias where id::text like '00000000-0000-4000-8000-00000000000_')
     or not exists (select 1 from public.pagamento_de_teste where ligado) then
    raise notice 'Não é o banco de teste (sem as academias de exemplo ou sem o pagamento de teste ligado): nada apagado.';
    return;
  end if;

  create temporary table de_verdade (nome text primary key) on commit drop;
  insert into de_verdade (nome)
  select distinct lower(btrim(v.nome)) from (values
    -- 20261204120000_academias_pesquisadas
    ('Grand Slam Tennis Academy'),
    ('EZ Tennis'),
    ('PlayTennis Santana'),
    ('PlayTennis Ipiranga'),
    ('Fast Tennis Interlagos'),
    ('Fast Tennis Alto de Pinheiros'),
    ('Fast Tennis Radial Leste'),
    ('A Paulistana Academia de Tênis'),
    ('VTA Villegas Tennis Academy'),
    -- 20261204150000_academias_pesquisadas_2
    ('Fast Tennis Cantareira'),
    ('Fast Tennis Santana'),
    ('Fast Tennis Anália Franco'),
    ('Fast Tennis Mooca'),
    ('Fast Tennis Lapa'),
    ('Fast Tennis Sumaré'),
    ('Fast Tennis Morumbi'),
    ('Fast Tennis Cidade Jardim'),
    ('Fast Tennis Vila Olímpia'),
    ('Fast Tennis Brooklin'),
    ('Fast Tennis Campo Belo'),
    ('Fast Tennis Santo Amaro'),
    ('Fast Tennis Alto da Boa Vista'),
    ('Fast Tennis Moema'),
    ('Fast Tennis Saúde'),
    ('Fast Tennis Ypiranga'),
    ('Fast Tennis Alto do Ipiranga'),
    ('Open Quadra de Tênis'),
    -- 20261207150000_academias_com_site_proprio
    ('Winner Tennis Saúde'),
    ('Winner Tennis Vila Prudente'),
    ('Winner Tennis Aeroporto'),
    ('Master Tênis'),
    ('Aero Tênis Congonhas'),
    ('PlayTennis Vila Olímpia'),
    ('PlayTennis Nova Ipiranga'),
    ('Arena Ace'),
    -- 20261207180000_instagram_das_academias
    ('PlayTennis Anália Franco'),
    ('PlayTennis Aclimação'),
    -- 20261217120000_mais_quadras_em_sp
    ('PlayTennis Ibirapuera'),
    ('PlayTennis Campo Belo'),
    ('Advantage Tennis'),
    ('Davis Tennis Morumbi'),
    ('Parque Villa-Lobos'),
    ('Parque da Juventude'),
    ('Parque das Bicicletas'),
    ('Parque Jacintho Alberto'),
    -- 20261217130000_academias_so_na_totalpass
    ('HMG Academia de Tênis'),
    ('Alver Tênnis'),
    ('Split Tennis SP')
  ) as v(nome);

  select string_agg(a.name, ', ' order by a.name), count(*)
  into v_nomes, v_total
  from public.academias a
  where lower(btrim(a.name)) not in (select nome from de_verdade);

  delete from public.academias a
  where lower(btrim(a.name)) not in (select nome from de_verdade);

  raise notice 'Academias inventadas apagadas do banco de teste (%): %', coalesce(v_total, 0), coalesce(v_nomes, 'nenhuma');
end $$;
