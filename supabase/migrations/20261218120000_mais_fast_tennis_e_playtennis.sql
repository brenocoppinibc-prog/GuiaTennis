-- Mais academias pedidas pelo Breno (18/12/2026: "procure a b sports, vila nova tennis, court tennis, villegas tennis
-- academy, a nova tennis lounge, arena ibirapuera, mais fast tennis e mais play tennis como a de campinas").
-- Mesmas regras dos SQL de pesquisa: sem foto, publicada sem o selo de confirmada, o insert roda sem usuário e não
-- dispara código nem pedido; não entra nome que já existe.
--
-- PlayTennis (site da rede, playtennis.com.br, com o pino de cada unidade): Pompeia (nova: 3 de saibro cobertas e 3
--   rápidas descobertas), Jardim das Perdizes (nova: 6 de saibro, 5 cobertas; o telefone da página está com um
--   dígito a mais, então vai o WhatsApp da rede, 11 94811-8000) e Morumbi (10 quadras; o Wellhub confirma endereço,
--   telefone, estacionamento pago e o horário). A rede não tem unidade em Campinas (só SP, Rio e Brasília).
-- Fast Tennis (site da rede, fasttennis.com.br/unidades, 18/12): 16 unidades novas na cidade de São Paulo e as 3 de
--   Campinas, com o piso, o número de quadras e "ao ar livre" da página de cada uma; WhatsApp central da rede,
--   (41) 9171-5208 (o Breno, 07/12). A Monte Pascal volta: o site agora dá um endereço só (Rua Monte Pascal, 32).
--   Estacionamento de fora (a página não diz se é grátis ou pago). Ponto no mapa pelo OpenStreetMap só quando ele
--   acha o número ou a rua no mesmo CEP; as outras ficam sem ponto e o admin localiza na primeira visita.
-- De fora: Villegas Tennis Academy (já está no Guia desde 04/12, como VTA Villegas Tennis Academy); B Sports (a única
--   com esse nome é academia de musculação na Água Branca); Squash Tennis Lounge (o Wellhub só lista squash);
--   Arena Ibirapuera (beach tennis); Vila Nova Tennis e Court Tennis (nenhuma fonte encontrada).

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, v.cidade, v.endereco, v.lat, v.lng, v.phone, v.telefone, v.instagram,
  v.site, v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb, v.amenities::jsonb,
  v.catalogo::jsonb, v.horario::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('PlayTennis Pompeia', 'Avenida Marquês de São Vicente', '2477', 'Pompeia', 'São Paulo', 'Avenida Marquês de São Vicente, 2477 - Pompeia, São Paulo', -23.517566, -46.6847121,
   '(11) 97460-6763', null, '', 'https://www.playtennis.com.br/academias/pompeia', '["aulas_proprias", "locacao"]', '["saibro", "rapida"]', '["coberta", "descoberta"]',
   '{"saibro_coberta": 3, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 3}', '["estacionamento_pago", "lanchonete", "loja"]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}]', '{}'),
  ('PlayTennis Jardim das Perdizes', 'Rua B', '500', 'Jardim das Perdizes', 'São Paulo', 'Rua B, 500 - Jardim das Perdizes, São Paulo', -23.520806, -46.675194,
   '(11) 94811-8000', null, '', 'https://www.playtennis.com.br/academias/jardim-das-perdizes', '["aulas_proprias", "locacao"]', '["saibro"]', '["coberta", "descoberta"]',
   '{"saibro_coberta": 5, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '["vestiario", "estacionamento_pago", "lanchonete", "loja"]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}]', '{}'),
  ('PlayTennis Morumbi', 'Avenida Giovanni Gronchi', '3399', 'Morumbi', 'São Paulo', 'Avenida Giovanni Gronchi, 3399 - Morumbi, São Paulo', -23.61060607162206, -46.72725278762807,
   '(11) 97540-9685', null, '', 'https://www.playtennis.com.br/academias/morumbi', '["aulas_proprias", "locacao"]', '["saibro", "rapida"]', '["coberta", "descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 2, "rapida_coberta": 3, "rapida_descoberta": 5}', '["vestiario", "estacionamento_pago", "lanchonete", "loja", "wifi", "assinatura_fitness"]',
   '[{"tipo": "individual", "cobranca": "", "preco": ""}, {"tipo": "grupo", "cobranca": "", "preco": ""}, {"tipo": "locacao", "cobranca": "avulsa", "preco": ""}]', '{"modo": "igual", "nota": "", "semana": {"de": "06:30", "ate": "22:30", "fechado": false}, "sabado": {"de": "08:00", "ate": "18:00", "fechado": false}, "domingo": {"de": "08:00", "ate": "18:00", "fechado": false}}'),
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
  ('Fast Tennis Três Poderes', 'Rua Hugo Cacuri', '175', 'Instituto de Previdência', 'São Paulo', 'Rua Hugo Cacuri, 175 - Instituto de Previdência, São Paulo - 05578-030', -23.5767588, -46.7128759,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/tres-poderes', '["aulas_proprias"]', '["rapida"]', '["descoberta"]',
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
  ('Fast Tennis Vila Sônia', 'Rua Domingos Olímpio', '227', 'Vila Sônia', 'São Paulo', 'Rua Domingos Olímpio, 227 - Vila Sônia, São Paulo - 05625-060', -23.5922150, -46.7288628,
   '(41) 9171-5208', null, '', 'https://fasttennis.com.br/unidades/vila-sonia', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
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
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}')
) as v(name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram, site, modalidades, pisos,
  cobertura, quadras, amenities, catalogo, horario)
where not exists (
  select 1 from public.academias a where lower(btrim(a.name)) = lower(btrim(v.name))
);
