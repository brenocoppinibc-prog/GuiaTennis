-- Mais academias nas cidades em volta de São Paulo e o pino oficial das unidades da Fast Tennis (21/12/2026, pedido do
-- Breno: "procure melhor as academias nas cidades do arredor de SP, como Osasco também").
-- Mesmas regras dos SQL de pesquisa: sem foto, publicada sem o selo de confirmada, o insert roda sem usuário e não
-- dispara código nem pedido; não entra nome que já existe (comparação sem acento).
--
-- 1. O ponto no mapa das unidades da Fast Tennis cadastradas em 18/12 e 21/12 sem ponto: o pino que a própria rede
--    publica na página de cada unidade (dados estruturados de fasttennis.com.br/unidades/<unidade>). Só onde falta o
--    ponto e a ficha ainda é da pesquisa (sem o selo de confirmada).
-- 2. Academias novas:
--    Fast Tennis Alphaville (Barueri), Centro Osasco (Osasco) e Lago dos Patos (Guarulhos): site da rede, com o pino;
--      WhatsApp central (41) 9171-5208.
--    SM Tênis (Centro, Osasco): Wellhub (tênis, endereço, telefone, horário, vestiário).
--    Q9 Tennis (Vila São João, Guarulhos): Wellhub (aulas e locação em quadra de saibro, Instagram, telefone, horário).
--    Arena TN (Vila Galvão, Guarulhos): TotalPass (tênis, pino, WhatsApp, horário; o estacionamento aparece grátis e
--      pago e fica de fora).
--    Vila do Tennis (Granja Viana, Cotia): Wellhub (4 quadras de tênis, 16 anos na região, Instagram, horário). O
--      telefone da página é de outro estado (82) e fica de fora; contato pelo Instagram.
-- De fora: Tênis Clube de Mogi das Cruzes (clube); Taboão da Serra, Carapicuíba, Diadema e Mauá (nenhuma academia de
--   tênis com fonte); Barueri além da Fast (só beach tennis e professores avulsos).

update public.academias a
set lat = v.lat, lng = v.lng
from (values
  ('Fast Tennis Braz Leme', -23.5063772, -46.6454591),
  ('Fast Tennis Chácara Inglesa', -23.6064112, -46.6304537),
  ('Fast Tennis Chácara Santo Antônio', -23.6289365, -46.7048479),
  ('Fast Tennis General Lecor', -23.5913756, -46.6001297),
  ('Fast Tennis Parque Piqueri', -23.5299, -46.5691445),
  ('Fast Tennis Planalto', -23.6167215, -46.6440253),
  ('Fast Tennis Rio Pequeno', -23.5636288, -46.7518056),
  ('Fast Tennis Rua das Flechas', -23.651471, -46.6706701),
  ('Fast Tennis Verbo Divino', -23.634478, -46.703539),
  ('Fast Tennis Vicente Rao', -23.6297695, -46.6838422),
  ('Fast Tennis Villa-Lobos', -23.5385317, -46.7268014),
  ('Fast Tennis Monte Pascal', -23.521135, -46.7193914),
  ('Fast Tennis Campinas Botafogo', -22.9014211, -47.0681175),
  ('Fast Tennis Campinas Dom Pedro', -22.8441099, -47.0535546),
  ('Fast Tennis Campinas Taquaral', -22.870246, -47.058387),
  ('Fast Tennis Centro São Bernardo', -23.7125763, -46.5481659),
  ('Fast Tennis Campestre', -23.6476601, -46.5532248),
  ('Fast Tennis Jardim Santo André', -23.6485664, -46.5363795),
  ('Fast Tennis São Caetano', -23.6418663, -46.5824156),
  ('Fast Tennis Anhanguera', -23.1770382, -46.9122289)
) as v(name, lat, lng)
where a.name = v.name and a.lat is null and a.confirmada = false and a.source = 'custom';

insert into public.academias (name, address, numero, bairro, cidade, endereco, lat, lng, phone, telefone, instagram,
  site, modalidades, pisos, cobertura, quadras, amenities, catalogo, horario, source, status, plano, confirmada, tipo)
select v.name, v.address, v.numero, v.bairro, v.cidade, v.endereco, v.lat, v.lng, v.phone, null, v.instagram,
  v.site, v.modalidades::jsonb, v.pisos::jsonb, v.cobertura::jsonb, v.quadras::jsonb, v.amenities::jsonb,
  v.catalogo::jsonb, v.horario::jsonb, 'custom', 'published', 'basico', false, 'academia'
from (values
  ('Fast Tennis Alphaville', 'Rua Vicente de Carvalho', '205', 'Melville Empresarial', 'Barueri',
   'Rua Vicente de Carvalho, 205 - Melville Empresarial, Barueri - 06485-360', -23.4825289, -46.8482483,
   '(41) 9171-5208', '', 'https://fasttennis.com.br/unidades/alphaville-sp', '["aulas_proprias"]', '["saibro"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 1, "rapida_coberta": 0, "rapida_descoberta": 0}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Centro Osasco', 'Rua Albino dos Santos', '29', 'Centro', 'Osasco',
   'Rua Albino dos Santos, 29 - Centro, Osasco - 06093-060', -23.5305432, -46.7849994,
   '(41) 9171-5208', '', 'https://fasttennis.com.br/unidades/centro-osasco', '["aulas_proprias"]', '[]', '["descoberta"]',
   '{}', '[]', '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('Fast Tennis Lago dos Patos', 'Avenida São Luiz', '714', 'Vila Rosália', 'Guarulhos',
   'Avenida São Luiz, 714 - Vila Rosália, Guarulhos - 07072-000', -23.4502975, -46.5625285,
   '(41) 9171-5208', '', 'https://fasttennis.com.br/unidades/lago-dos-patos', '["aulas_proprias"]', '["rapida"]', '["descoberta"]',
   '{"saibro_coberta": 0, "saibro_descoberta": 0, "rapida_coberta": 0, "rapida_descoberta": 1}', '[]',
   '[{"tipo": "grupo", "cobranca": "", "preco": ""}]', '{}'),
  ('SM Tênis', 'Rua Doutor Jaime Regalo Pereira', '77', 'Centro', 'Osasco',
   'Rua Doutor Jaime Regalo Pereira, 77 - Centro, Osasco - 06010-040', null, null,
   '(11) 96496-3063', '', '', '["aulas_proprias"]', '[]', '[]', '{}', '["vestiario", "assinatura_fitness"]', '[]',
   '{"modo": "dia", "nota": "", "seg": {"de": "08:00", "ate": "22:00", "fechado": false}, "ter": {"de": "08:00", "ate": "22:00", "fechado": false}, "qua": {"de": "08:00", "ate": "22:00", "fechado": false}, "qui": {"de": "08:00", "ate": "22:00", "fechado": false}, "sex": {"de": "10:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "17:00", "fechado": false}, "domingo": {"de": "", "ate": "", "fechado": true}}'),
  ('Q9 Tennis', 'Rua Doná Olga', '256', 'Vila São João', 'Guarulhos',
   'Rua Doná Olga, 256 - Vila São João, Guarulhos - 07044-010', null, null,
   '(11) 97246-4114', '@espacoq9tennis', '', '["aulas_proprias", "locacao"]', '["saibro"]', '[]', '{}',
   '["vestiario", "loja", "wifi", "acessibilidade", "assinatura_fitness"]',
   '[{"tipo": "locacao", "cobranca": "avulsa", "preco": ""}]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:30", "ate": "23:00", "fechado": false}, "sabado": {"de": "06:30", "ate": "23:00", "fechado": false}, "domingo": {"de": "06:30", "ate": "23:00", "fechado": false}}'),
  ('Arena TN', 'Rua Alberto Ferreira Lopes', '199', 'Vila Galvão', 'Guarulhos',
   'Rua Alberto Ferreira Lopes, 199 - Vila Galvão, Guarulhos - 07056-050', -23.4582867, -46.568643,
   '(11) 96322-9599', '', '', '["aulas_proprias"]', '[]', '[]', '{}',
   '["vestiario", "lanchonete", "wifi", "agua", "acessibilidade", "assinatura_fitness"]', '[]',
   '{"modo": "igual", "nota": "", "semana": {"de": "06:00", "ate": "23:00", "fechado": false}, "sabado": {"de": "06:00", "ate": "17:00", "fechado": false}, "domingo": {"de": "06:00", "ate": "15:00", "fechado": false}}'),
  ('Vila do Tennis', 'Avenida José Giorgi', '1000', 'Granja Viana II', 'Cotia',
   'Avenida José Giorgi, 1000 - Granja Viana II, Cotia - 06707-100', null, null,
   '', '@viladotennisoficial', '', '["aulas_proprias"]', '[]', '[]', '{}',
   '["vestiario", "loja", "wifi", "raquete", "acessibilidade", "assinatura_fitness"]', '[]',
   '{"modo": "igual", "nota": "", "semana": {"de": "07:00", "ate": "22:00", "fechado": false}, "sabado": {"de": "07:00", "ate": "16:00", "fechado": false}, "domingo": {"de": "07:00", "ate": "16:00", "fechado": false}}')
) as v(name, address, numero, bairro, cidade, endereco, lat, lng, phone, instagram, site, modalidades, pisos, cobertura,
  quadras, amenities, catalogo, horario)
where not exists (
  select 1 from public.academias a
  where translate(lower(btrim(a.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
      = translate(lower(btrim(v.name)), 'áàâãéêíóôõúç', 'aaaaeeiooouc')
);
