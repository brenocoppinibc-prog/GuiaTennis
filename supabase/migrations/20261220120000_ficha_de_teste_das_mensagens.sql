-- Uma ficha de teste para as Mensagens prontas (regra 373), só na prévia (20/12/2026, pedido do Breno: "deixe alguma
-- ficha no site de teste para eu testar a mensagem"). A "Academia Teste do GuiaTennis" fica no ar, sem mudar há 4 meses
-- e com o WhatsApp do próprio GuiaTennis, (11) 92745-6457: aparece em "Fichas paradas há 3 meses" e, com 12 fichas
-- abertas e 3 contatos no mês passado, em "Resultado do mês". O botão abre a conversa do Breno com ele mesmo.
--
-- Só no banco de teste: exige o pagamento de teste ligado (o aplicar.sh desliga no banco real a cada rodada) e a
-- ausência da MesqTenis, que só existe no banco real. Roda de novo sem duplicar (pelo nome).

do $$
declare
  v_id uuid;
  v_mes date := (date_trunc('month', now() at time zone 'America/Sao_Paulo') - interval '1 month')::date;
begin
  if not exists (select 1 from public.pagamento_de_teste where ligado)
     or exists (select 1 from public.academias where lower(name) = 'mesqtenis') then
    raise notice 'Não é o banco de teste: nada feito.';
    return;
  end if;

  select id into v_id from public.academias where name = 'Academia Teste do GuiaTennis';
  if v_id is null then
    insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, instagram, site,
      modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
    values ('Academia Teste do GuiaTennis', 'Rua José de Jesus', '66', 'Vila Leopoldina', 'São Paulo',
      'Rua José de Jesus, 66 - Vila Leopoldina, São Paulo', -23.5336, -46.7290, '(11) 92745-6457', '', '',
      '["aulas_proprias", "locacao"]'::jsonb, '["saibro"]'::jsonb, '["descoberta"]'::jsonb,
      '{"saibro_coberta": 0, "saibro_descoberta": 2, "rapida_coberta": 0, "rapida_descoberta": 0}'::jsonb,
      '["vestiario"]'::jsonb, '[{"tipo": "grupo", "cobranca": "", "preco": ""}]'::jsonb, '{}'::jsonb,
      'custom', 'published', 'basico', false, 'academia')
    returning id into v_id;
  end if;

  -- A data da última mudança, 4 meses atrás (o gatilho grava a data de hoje em qualquer mudança).
  alter table public.academias disable trigger user;
  update public.academias set dados_atualizados_em = now() - interval '4 months', created_at = now() - interval '4 months'
  where id = v_id;
  alter table public.academias enable trigger user;

  -- 12 fichas abertas e 3 contatos pelo WhatsApp no mês passado, uma vez só.
  if not exists (select 1 from public.cliques where academia_id = v_id) then
    insert into public.cliques (academia_id, tipo, created_at)
    select v_id, 'visualizacao', (v_mes + (g || ' days')::interval + interval '15 hours') from generate_series(1, 12) g;
    insert into public.cliques (academia_id, tipo, created_at)
    select v_id, 'whatsapp', (v_mes + (g * 4 || ' days')::interval + interval '16 hours') from generate_series(1, 3) g;
  end if;
end $$;
