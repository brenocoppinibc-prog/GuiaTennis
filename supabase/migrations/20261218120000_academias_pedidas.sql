-- Mais unidades da Fast Tennis (18/12/2026, pedido do Breno: "procure a b sports, vila nova tennis, court tennis,
-- villegas tennis academy, a nova tennis lounge, arena ibirapuera, mais fast tennis e mais play tennis como a de
-- campinas"; depois: "confira o resto das academias").
-- Mesmas regras dos SQL de pesquisa: sem foto, publicada sem o selo de confirmada, o insert roda sem usuário e não
-- dispara código nem pedido; não entra nome que já existe.
--
-- Fast Tennis (site da rede, fasttennis.com.br/unidades, 18/12): 14 unidades novas na cidade de São Paulo e as 3 de
--   Campinas, com o piso, o número de quadras e "ao ar livre" da página de cada uma; WhatsApp central da rede,
--   (41) 9171-5208 (o Breno, 07/12). A Monte Pascal volta: o site agora dá um endereço só (Rua Monte Pascal, 32).
--   Estacionamento de fora (a página não diz se é grátis ou pago). Ponto no mapa pelo OpenStreetMap só quando ele
--   acha o número ou a rua no mesmo CEP; as outras ficam sem ponto e o admin localiza na primeira visita.
-- Já estavam no banco de verdade (cadastradas pelo admin): PlayTennis Pompeia, Jardim das Perdizes e Morumbi, Fast
--   Tennis Três Poderes e Vila Sonia, Tennis Lounge JK e Moema, Tennis Court (Campo Belo), VTA Villegas Tennis Academy
--   e, em Campinas, Paulo Carvalho Tennis. A PlayTennis não tem unidade em Campinas (só SP, Rio e Brasília).
-- B.Sports Tennis & Fitness (o Breno: "a b sports tem quadra de tênis sim"): Rua Dona Ana Pimentel, 272, Água Branca,
--   no Wellhub (endereço, celular, vestiário, loja e Wi-Fi), no OpenStreetMap ("B. Sports Tennis", com o ponto) e em
--   guias (Foursquare, EndLista). Horário de fora (o Wellhub dá o da musculação).
-- Arena Ibirapuera (o Breno: "arena Ibirapuera tbm"): Avenida Doutor Dante Pazzanese, 421, em dois guias (São Paulo
--   Secreto, com o telefone (11) 94147-3456, e Locais do Brasil, que cita quadras de tênis, beach tennis, padel e
--   futevôlei); locação de quadra; Instagram @arenaibirapuera (Wellhub). Ponto pela rua no mesmo CEP.
-- Pendente: Vila Nova Tennis (nenhuma fonte pública encontrada; aguarda o Instagram ou o link do Maps do Breno).

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, v.cidade, v.endereco, v.lat, v.lng, v.phone, v.telefone, v.instagram,
  v.site, v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb, v.amenities::jsonb,
  v.catalogo::jsonb, v.horario::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('Fast Tennis Braz Leme', 'Avenida Braz Leme', '1441', 'Casa Verde', 'São Paulo', 'Avenida Braz Leme, 1441 - Casa Verde, São Paulo - 02511-000', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/braz-leme', '["aulas_proprias"]', '["saibro"]', '[]',
   '{}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Chácara Inglesa', 'Rua Juréia', '1024', 'Chácara Inglesa', 'São Paulo', 'Rua Juréia, 1024 - Chácara Inglesa, São Paulo - 04140-110', -23.5979898, -46.6290495,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/chacara-inglesa', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Chácara Santo Antônio', 'Rua Antônio das Chagas', '1263', 'Chácara Santo Antônio', 'São Paulo', 'Rua Antônio das Chagas, 1263 - Chácara Santo Antônio, São Paulo - 04714-002', -23.6287752, -46.7047834,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/chacara-santo-antonio', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 2, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis General Lecor', 'Rua General Lecor', '641', 'Ipiranga', 'São Paulo', 'Rua General Lecor, 641 - Ipiranga, São Paulo - 04213-020', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/general-lecor', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Ibirapuera', 'Avenida Conselheiro Rodrigues Alves', '1289', 'Vila Mariana', 'São Paulo', 'Avenida Conselheiro Rodrigues Alves, 1289 - Vila Mariana, São Paulo - 04014-012', -23.5882253, -46.6481802,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/ibirapuera', '["aulas_proprias"]', '[]', '[]',
   '{}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Parque Piqueri', 'Rua José Tavares Siqueira', '519', 'Parque São Jorge', 'São Paulo', 'Rua José Tavares Siqueira, 519 - Parque São Jorge, São Paulo - 03085-030', -23.5297689, -46.5689742,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/parque-piqueri', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Perdizes', 'Rua Monte Alegre', '', 'Perdizes', 'São Paulo', 'Rua Monte Alegre, s/n - Perdizes, São Paulo - 05014-000', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/perdizes', '["aulas_proprias"]', '[]', '[]',
   '{}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Planalto', 'Avenida Afonso Mariano Fagundes', '645', 'Saúde', 'São Paulo', 'Avenida Afonso Mariano Fagundes, 645 - Saúde, São Paulo - 04054-001', -23.6166812, -46.6440736,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/planalto', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Rio Pequeno', 'Rua Yosoji Yamaguti', '102', 'Rio Pequeno', 'São Paulo', 'Rua Yosoji Yamaguti, 102 - Rio Pequeno, São Paulo - 05379-130', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/rio-pequeno', '["aulas_proprias"]', '["saibro"]', '[]',
   '{}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Rua das Flechas', 'Rua das Flechas', '788', 'Vila Santa Catarina', 'São Paulo', 'Rua das Flechas, 788 - Vila Santa Catarina, São Paulo - 04364-030', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/rua-das-flechas', '["aulas_proprias"]', '["rapida"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 1}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Verbo Divino', 'Rua Verbo Divino', '797', 'Chácara Santo Antônio', 'São Paulo', 'Rua Verbo Divino, 797 - Chácara Santo Antônio, São Paulo - 04719-001', -23.6343664, -46.7037017,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/verbo-divino', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Vicente Rao', 'Rua da Prata', '257', 'Jardim Petrópolis', 'São Paulo', 'Rua da Prata, 257 - Jardim Petrópolis, São Paulo - 04637-041', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/vicente-rao', '["aulas_proprias"]', '[]', '["descoberta"]',
   '{}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Villa-Lobos', 'Avenida Queiroz Filho', '', 'Vila Hamburguesa', 'São Paulo', 'Avenida Queiroz Filho, s/n - Vila Hamburguesa, São Paulo - 05319-000', -23.5399451, -46.7281270,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/villa-lobos', '["aulas_proprias"]', '[]', '["descoberta"]',
   '{}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Monte Pascal', 'Rua Monte Pascal', '32', 'Lapa', 'São Paulo', 'Rua Monte Pascal, 32 - Lapa, São Paulo - 05078-010', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/monte-pascal', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Campinas Botafogo', 'Rua Culto à Ciência', '229', 'Botafogo', 'Campinas', 'Rua Culto à Ciência, 229 - Botafogo, Campinas - 13020-060', -22.9014211, -47.0681175,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/botafogo', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Campinas Dom Pedro', 'Rua Armando Strazzacappa', '470', 'Parque Rural Fazenda Santa Cândida', 'Campinas', 'Rua Armando Strazzacappa, 470 - Parque Rural Fazenda Santa Cândida, Campinas - 13087-605', null, null,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/dom-pedro', '["aulas_proprias"]', '[]', '["descoberta"]',
   '{}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Campinas Taquaral', 'Rua Fernão Lopes', '1110', 'Parque Taquaral', 'Campinas', 'Rua Fernão Lopes, 1110 - Parque Taquaral, Campinas - 13087-051', -22.8712620, -47.0560230,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/taquaral', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('B.Sports Tennis & Fitness', 'Rua Dona Ana Pimentel', '272', 'Água Branca', 'São Paulo',
   'Rua Dona Ana Pimentel, 272 - Água Branca, São Paulo - 05002-040', -23.5278232, -46.6731843,
   '(11) 94791-0006', null, '', 'https://bsports.com.br', '[]', '[]', '[]',
   '{}', '["vestiario", "loja", "wifi"]',
   '[]', '{}'),
  ('Arena Ibirapuera', 'Avenida Doutor Dante Pazzanese', '421', 'Ibirapuera', 'São Paulo',
   'Avenida Doutor Dante Pazzanese, 421 - Ibirapuera, São Paulo - 04012-180', -23.5856824, -46.6501023,
   '(11) 94147-3456', null, '@arenaibirapuera', '', '["locacao"]', '[]', '[]',
   '{}', '[]',
   '[{"tipo": "locacao", "cobranca": "avulsa", "preco": ""}]', '{}')
) as v(name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram, site, modalidades, pisos,
  cobertura, quadras, amenities, catalogo, horario)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
