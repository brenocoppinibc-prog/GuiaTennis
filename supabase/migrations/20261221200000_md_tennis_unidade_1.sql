-- MD Tennis, Unidade 1 (21/12/2026, pedido do Breno: "inclua a unidade 1 da MD Tennis também"). Endereço dos anúncios da
-- própria academia no WhatsApp Business (11) 94080-4706: Avenida Lucas de Siqueira Franco, 130, Atibaia. O bairro e o
-- CEP não aparecem nas fontes e ficam para a academia preencher; sem ponto no mapa (o admin localiza). Quadras de
-- saibro nas fotos da unidade. Horário igual ao da ficha do Google da MD Tennis.
-- Para as duas unidades não se confundirem na busca, a ficha "MD Tennis" (Rua Remo Alfonsi, 101) passa a se chamar
-- "MD Tennis Unidade 2", como a academia a chama nos anúncios (só enquanto for a ficha da pesquisa, sem o selo).

update public.academias
set name = 'MD Tennis Unidade 2'
where name = 'MD Tennis' and cidade = 'Atibaia' and source = 'custom' and confirmada = false;

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select 'MD Tennis Unidade 1', 'Avenida Lucas de Siqueira Franco', '130', '', 'Atibaia',
  'Avenida Lucas de Siqueira Franco, 130, Atibaia', null, null, '(11) 94080-4706', null, '', '',
  '["aulas_proprias"]'::jsonb, '["saibro"]'::jsonb, '[]'::jsonb, '{}'::jsonb, '[]'::jsonb, '[]'::jsonb,
  '{"modo": "igual", "nota": "De segunda a sexta, fecha das 11h às 14h.", "semana": {"de": "07:00", "ate": "20:30", "fechado": false}, "sabado": {"de": "07:00", "ate": "12:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "12:00", "fechado": false}}'::jsonb,
  'custom', 'published', 'basico', false, 'academia'
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc') = 'md tennis unidade 1'
);
