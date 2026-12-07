-- O Instagram das academias pesquisadas (07/12/2026, pedido do Breno: "procure pelo Instagram das academias tbm").
-- Só o perfil que é da própria academia (o nome da unidade e o endereço na bio batem com o site); o horário vem da
-- bio. A rede Fast Tennis só tem o perfil da marca (@fasttennisbrasil), não o de cada unidade: fica de fora.
-- Duas academias entram porque o Instagram confirma o site da rede:
--   PlayTennis Anália Franco: Av. Vereador Abel Ferreira, 1070 no site e na bio (o Wellhub dava outra rua, por isso
--   ficou de fora em 04/12); 4 quadras de saibro descobertas e iluminadas no site e no Wellhub.
--   PlayTennis Aclimação: Av. Armando Ferrentini, 671 no site e na bio; 3 quadras rápidas descobertas e 1 de squash.
-- Mesmas regras de 04/12: sem foto, sem coordenada, publicada sem o selo, o insert não dispara código nem pedido.

insert into public.academias (name, address, numero, bairro, cidade, endereco, phone, telefone, instagram, site,
  modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, 'São Paulo', v.endereco, '', v.telefone, v.instagram, v.site,
  '["aulas_proprias", "locacao"]'::jsonb, v.pisos::jsonb, '["descoberta"]'::jsonb, v.quadras::jsonb, v.amenities::jsonb,
  '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}, {"tipo": "ranking", "cobranca": "mensal", "preco": ""}]'::jsonb,
  v.horario::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('PlayTennis Anália Franco', 'Avenida Vereador Abel Ferreira', '1070', 'Jardim Anália Franco',
   'Avenida Vereador Abel Ferreira, 1070 - Jardim Anália Franco, São Paulo', '1125065395', '@playtennis_analiafranco',
   'https://www.playtennis.com.br/academias/analia-franco', '["saibro"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 4, "rapida_coberta": 0, "rapida_descoberta": 0}',
   '["assinatura_fitness"]', '{}'),
  ('PlayTennis Aclimação', 'Avenida Armando Ferrentini', '671', 'Aclimação',
   'Avenida Armando Ferrentini, 671 - Aclimação, São Paulo', '11917729330', '@playtennis_aclimacao',
   'https://www.playtennis.com.br/academias/aclimacao', '["rapida"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 3}', '[]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:30", "ate": "22:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}')
) as v(name, address, numero, bairro, endereco, telefone, instagram, site, pisos, quadras, amenities, horario)
where not exists (
  select 1 from public.academias a where lower(btrim(a.name)) = lower(btrim(v.name))
);

-- O Instagram (e o horário da bio) das fichas de 04/12 e de hoje.
update public.academias a
set instagram = coalesce(v.instagram, a.instagram),
    horario = coalesce(v.horario::jsonb, a.horario),
    modalidades = coalesce(v.modalidades::jsonb, a.modalidades),
    catalogo = coalesce(v.catalogo::jsonb, a.catalogo)
from (values
  -- Bio: Rua Bento de Alvarenga, 15; de segunda a sexta das 7h às 22h; fim de semana e feriados das 8h às 18h.
  ('PlayTennis Santana', '@playtennis_santana',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}',
   null, null),
  -- Bio: Rua Dom Mateus, 45; de segunda a sexta das 7h às 23h; fim de semana e feriados das 8h às 18h.
  ('PlayTennis Ipiranga', '@playtennis_ipiranga',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}',
   null, null),
  -- Bio: Rua Casa do Ator, 501.
  ('PlayTennis Vila Olímpia', '@playtennis_casadoator', null, null, null),
  -- Bio (Winner Tennis & Beach): Rua Caramuru, 1606; locação e aulas para adultos e crianças; de segunda a sexta das
  -- 6h às 23h, sábado e domingo das 6h às 18h.
  ('Winner Tennis Saúde', '@academiawinnertennis',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "06:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "06:00", "ate": "18:00", "fechado": false}}',
   '["aulas_proprias", "locacao"]',
   '[{"tipo": "aula", "cobranca": "", "preco": ""}, {"tipo": "aula", "publico": "crianca", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}]')
) as v(name, instagram, horario, modalidades, catalogo)
where a.name = v.name and a.source = 'custom' and a.confirmada = false;
